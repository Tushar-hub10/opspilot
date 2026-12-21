# Start from an official, small Python image (Debian-based, no extras)
FROM python:3.12-slim

# Don't write .pyc files; print logs immediately instead of buffering them
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencies first (cached layer), code second
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# Don't run as root inside the container
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000

# The Gemini key is NOT in the image: it's passed in at run time (docker run --env-file / Kubernetes Secret)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]