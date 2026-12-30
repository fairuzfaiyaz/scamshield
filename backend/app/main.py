from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from . import ai
from .analyze import analyze
from .redact import redact

app = FastAPI(title="ScamShield API")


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


@app.post("/check")
def check(body: CheckRequest):
    """Check one message with the rules. It is never saved, logged or sent anywhere else."""
    result = analyze(body.message)
    # What the AI would be sent, so people can read it before they agree.
    result["ai_preview"] = redact(body.message) if ai.enabled() else None
    return result


@app.post("/ai-check")
async def ai_check(body: CheckRequest):
    """Send the redacted message to Gemini. Only called when someone presses the button."""
    try:
        return await ai.second_opinion(redact(body.message))
    except ai.AIError as e:
        raise HTTPException(503, detail=e.code) from e
