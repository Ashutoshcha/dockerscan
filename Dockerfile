# ── Base image ─────────────────────────────────────────────────────────────────
# Using slim Python image to keep container size small (~50MB vs ~900MB full)
FROM python:3.11-slim

# ── Metadata ───────────────────────────────────────────────────────────────────
LABEL maintainer="YourName"
LABEL description="Dockerized Port Scanner - Educational Use Only"
LABEL version="1.0"

# ── Set working directory inside container ─────────────────────────────────────
WORKDIR /app

# ── Copy files ─────────────────────────────────────────────────────────────────
COPY scanner.py .

# ── No external dependencies needed (only stdlib) ─────────────────────────────
# If you later add requirements.txt, uncomment these:
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# ── Environment variable defaults (can be overridden at docker run) ────────────
ENV TARGET=""
ENV START_PORT="1"
ENV END_PORT="1024"
ENV THREADS="100"
ENV GRAB_BANNERS="true"
ENV TIMEOUT="1.0"

# ── Run the scanner ────────────────────────────────────────────────────────────
CMD ["python", "scanner.py"]
