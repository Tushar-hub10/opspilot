"""OpsPilot Copilot: explains errors and logs in plain English with one LLM call."""

import logging
import os
import time

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Response
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

logger = logging.getLogger("opspilot.copilot")

# Load settings from the .env file next to this service (local development only).
# In Kubernetes, the same variables will come from a Secret instead.
load_dotenv()

SERVICE_NAME = os.getenv("SERVICE_NAME", "opspilot-copilot")
VERSION = os.getenv("APP_VERSION", "0.1.0")
MODEL = os.getenv("GEMINI_MODEL", "gemini-helium")
# Never wait on Gemini forever: give up after this many seconds (retries included).
TIMEOUT_SECONDS = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "30"))

START_TIME = time.time()

# Instructions sent with every request: they tell the model its role and the answer format.
SYSTEM_INSTRUCTION = """You are OpsPilot Copilot, an assistant for DevOps engineers.
You receive an error message, log excerpt, or failing health check from a service.
Answer in plain English using exactly these three sections:
Summary: one or two sentences on what went wrong.
Likely cause: the most probable root cause, and how confident you are.
Suggested fixes: up to three concrete steps, most likely fix first.
If the input does not contain enough information, say what extra information would help."""

app = FastAPI(title="OpsPilot Copilot", version=VERSION)

_client = None


def get_client() -> genai.Client:
    """Create the Gemini client on first use, so the service can start even without a key."""
    global _client
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=503, detail="GEMINI_API_KEY is not set")
    if _client is None:
                # Reads GEMINI_API_KEY from the environment. Try each request at most twice
        # (the SDK default is 5), so a busy Gemini fails fast instead of making callers wait.
        _client = genai.Client(
            http_options=types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=2))
        )
    return _client


class ExplainRequest(BaseModel):
    log: str = Field(..., min_length=1, max_length=20000, description="Error message or log excerpt")
    service: str | None = Field(None, description="Name of the service the log came from")


class ExplainResponse(BaseModel):
    explanation: str
    model: str


@app.get("/")
def root():
    return {"service": SERVICE_NAME, "version": VERSION, "model": MODEL, "docs": "/docs"}


@app.get("/health")
def health():
    """Liveness: the process is up."""
    return {"status": "ok"}


@app.get("/ready")
def ready(response: Response):
    """Readiness: the Copilot can only do its job if it has an API key."""
    if not os.getenv("GEMINI_API_KEY"):
        response.status_code = 503
        return {"status": "not ready", "reason": "GEMINI_API_KEY is not set"}
    return {"status": "ready", "uptime_seconds": round(time.time() - START_TIME, 1)}


@app.post("/explain", response_model=ExplainResponse)
def explain(request: ExplainRequest):
    """Send the log to Gemini in one call and return its explanation."""
    prompt = f"Service: {request.service or 'unknown'}\n\nLog:\n{request.log}"

    try:
        interaction = get_client().interactions.create(
            model=MODEL,
            system_instruction=SYSTEM_INSTRUCTION,
            input=prompt,
            store=False,  # don't keep our logs on Google's side after answering
            timeout=TIMEOUT_SECONDS,
        )
    except HTTPException:
        raise
    except Exception as e:
        # The SDK's error classes carry Gemini's HTTP status code. Log the full error for us,
        # and give the caller a short, safe message based on the status code.
        status = getattr(e, "status_code", None) or getattr(e, "code", None)
        logger.error("Gemini call failed (status %s): %s", status, e)
        if status == 429:
            raise HTTPException(status_code=429, detail="Gemini rate limit reached, try again later")
        if isinstance(status, int) and 400 <= status < 500:
            raise HTTPException(status_code=502, detail=f"Gemini rejected the request ({status}): check GEMINI_API_KEY and GEMINI_MODEL")
        if isinstance(status, int) and status >= 500:
            raise HTTPException(status_code=503, detail=f"Gemini is unavailable ({status}), try again later")
        # No status code: Gemini never answered (timeout or network problem).
        raise HTTPException(status_code=504, detail=f"Gemini did not answer within {TIMEOUT_SECONDS:g} seconds")

    text = interaction.output_text
    if not text:
        raise HTTPException(status_code=502, detail="Gemini returned an empty answer")
    return ExplainResponse(explanation=text, model=MODEL)