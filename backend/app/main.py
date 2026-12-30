import hmac
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
import psycopg
from pydantic import BaseModel, Field, field_validator

from . import ai, store
from .analyze import analyze
from .links import hosts_to_block
from .limits import Limiter, visitor_key
from .redact import redact

app = FastAPI(title="ScamShield API")
limiter = Limiter()
report_limiter = Limiter(per_hour=5, everyone_per_day=1000)


def website_only(x_proxy_secret: str = Header(default="")):
    """Online, only our own website knows PROXY_SECRET. On your computer it's not set, so anyone may call."""
    secret = os.environ.get("PROXY_SECRET", "")
    if secret and not hmac.compare_digest(secret.encode(), x_proxy_secret.encode()):
        raise HTTPException(403, detail="website_only")


def automation_only(x_automation_secret: str = Header(default="")):
    """For n8n. Always needs a secret, so it stays closed until one is set."""
    secret = os.environ.get("AUTOMATION_SECRET", "").strip()
    if not secret or not hmac.compare_digest(secret.encode(), x_automation_secret.strip().encode()):
        raise HTTPException(403, detail="automation_only")


def reports_ready():
    if not store.enabled():
        raise HTTPException(503, detail="off")


@app.exception_handler(psycopg.Error)
def database_problem(request, error):
    print(f"Database problem: {type(error).__name__}", flush=True)  # the text could hold the address
    return JSONResponse({"detail": "failed"}, status_code=503)


class CheckRequest(BaseModel):
    message: str = Field(max_length=5000)

    @field_validator("message")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Message is empty")
        return value


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/check", dependencies=[Depends(website_only)])
def check(body: CheckRequest):
    """Check one message with the rules. It is never saved, logged or sent anywhere else."""
    result = analyze(body.message, store.bad_sites())
    if not store.enabled():
        result["report"] = None
    # What the AI would be sent, so people can read it before they agree.
    result["ai_preview"] = redact(body.message) if ai.enabled() else None
    return result


@app.post("/ai-check", dependencies=[Depends(website_only)])
async def ai_check(body: CheckRequest, x_visitor_ip: str = Header(default="")):
    """Send the redacted message to Gemini. Only called when someone presses the button."""
    if not ai.enabled():
        raise HTTPException(503, detail="off")
    if not limiter.allow(visitor_key(x_visitor_ip)):
        raise HTTPException(429, detail="limit")
    try:
        return await ai.second_opinion(redact(body.message))
    except ai.AIError as e:
        raise HTTPException(503, detail=e.code) from e


@app.post("/report", dependencies=[Depends(website_only), Depends(reports_ready)])
def report(body: CheckRequest, x_visitor_ip: str = Header(default="")):
    """Save the kind of scam and the flagged site. We work both out here, so nobody can publish their own text."""
    if not report_limiter.allow(visitor_key(x_visitor_ip)):
        raise HTTPException(429, detail="limit")
    details = analyze(body.message, store.bad_sites())["report"]
    store.save_report(details["kind"], details["site"])
    return details


@app.get("/reports", dependencies=[Depends(website_only), Depends(reports_ready)])
def reports():
    return store.summary(30)


class BadLinks(BaseModel):
    urls: list[str] = Field(max_length=20000)


@app.post("/automation/bad-links", dependencies=[Depends(automation_only), Depends(reports_ready)])
def update_bad_links(body: BadLinks):
    """n8n sends the newest scam links here every day."""
    hosts = hosts_to_block(body.urls)
    if not hosts:
        raise HTTPException(422, detail="no_links")
    return {"received": len(body.urls), "saved": len(hosts), "total": store.save_bad_sites(hosts)}


@app.get("/automation/weekly", dependencies=[Depends(automation_only), Depends(reports_ready)])
def weekly():
    """n8n turns this into the Monday email."""
    return store.summary(7)
