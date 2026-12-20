"""OpsPilot API: the first service. Everything else (Docker, Kubernetes, monitoring, the AI Copilot) is built around it."""

import os
import time

from fastapi import FastAPI

# Settings come from environment variables, with safe defaults for running locally.
# In Kubernetes, these will be set by the Helm chart instead of hard-coded.
SERVICE_NAME = os.getenv("SERVICE_NAME", "opspilot-api")
VERSION = os.getenv("APP_VERSION", "0.1.0")

START_TIME = time.time()

app = FastAPI(title="OpsPilot API", version=VERSION)


@app.get("/")
def root():
    """Basic info about the service."""
    return {"service": SERVICE_NAME, "version": VERSION, "docs": "/docs"}


@app.get("/health")
def health():
    """Liveness: "is the process alive?" Kubernetes restarts the container if this stops answering."""
    return {"status": "ok"}


@app.get("/ready")
def ready():
    """Readiness: "can I take traffic right now?" Kubernetes stops sending requests while this fails."""
    return {"status": "ready", "uptime_seconds": round(time.time() - START_TIME, 1)}