# Start from an official, small Python image (Debian-based, no extras)
FROM python:3.12-slim

# Don't write .pyc files; print logs immediately instead of buffering them
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# All following commands run inside /app in the image
WORKDIR /app

# Copy ONLY requirements first, then install them.
# Docker caches each step: if requirements.txt didn't change,
# this slow pip step is reused on the next build.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the code (this changes often, so it comes last)
COPY app/ ./app/

# Don't run as root inside the container
RUN useradd --create-home --uid 10001 appuser
USER appuser

# Documents which port the app listens on
EXPOSE 8000

# Start the server. 0.0.0.0 = accept connections from outside the container.
# No --reload: that's only for development.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]