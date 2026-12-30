import hmac
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, field_validator

from . import ai
from .analyze import analyze
from .limits import Limiter, visitor_key
from .redact import redact

app = FastAPI(title="ScamShield API")
limiter = Limiter()


def website_only(x_proxy_secret: str = Header(default="")):
    """Online, only our own website knows PROXY_SECRET. On your computer it's not set, so anyone may call."""
    secret = os.environ.get("PROXY_SECRET", "")
    if secret and not hmac.compare_digest(secret.encode(), x_proxy_secret.encode()):
        raise HTTPException(403, detail="website_only")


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
    result = analyze(body.message)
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
