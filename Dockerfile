# Universal AI Software Factory — Control Plane & AI Runtime Production Dockerfile
FROM python:3.11-slim

# Prevent Python from writing bytecode and set unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
ENV MODE=mock

# Set PYTHONPATH for factory runtime and generation modules
ENV PYTHONPATH="/app/factory-runtime:/app/factory-generation:/app/factory-production:/app/factory-workspace:/app/factory-engineering:/app/factory-devops:/app/factory-saas:/app/factory-control-plane:/app/factory-corporation:/app/factory-company"

WORKDIR /app

# Install system dependencies if required
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy factory application code
COPY . /app

# Create non-root application user for security
RUN useradd -m -u 10001 factoryuser && \
    chown -R factoryuser:factoryuser /app

USER factoryuser

EXPOSE 8000

# Healthcheck hitting /health endpoint cleanly via python urllib
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Production FastAPI Uvicorn Entrypoint
CMD ["python", "-m", "uvicorn", "factory-runtime.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
