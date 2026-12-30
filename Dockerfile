# syntax=docker/dockerfile:1

FROM python:3.12-slim

# Prevent Python from writing .pyc files and enable unbuffered logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_ENV=production \
    PORT=5000 \
    DATABASE_URL=sqlite:////app/data/taskflow.db

WORKDIR /app

# Create a non-root user and group for runtime security
RUN groupadd --system taskflow \
    && useradd --system --gid taskflow --create-home --home-dir /home/taskflow taskflow

# Install dependencies first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy application source and ensure persistent data directory exists
COPY app.py ./
COPY app ./app
RUN mkdir -p /app/data && chown -R taskflow:taskflow /app

USER taskflow

EXPOSE 5000

# Container health check against the Flask /health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.environ.get('PORT', '5000'); urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=3)" || exit 1

# Start with Gunicorn bound to 0.0.0.0:$PORT
# Default to 1 worker with 4 threads for safe SQLite concurrency and session consistency
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-5000} --workers ${GUNICORN_WORKERS:-1} --threads ${GUNICORN_THREADS:-4} --timeout 60 --access-logfile - --error-logfile - 'app:create_app()'"]
