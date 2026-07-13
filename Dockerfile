# House Price Prediction API
# Python 3.12-slim matches CI and the scikit-learn 1.5.1 pin that model.pkl needs.
FROM python:3.12-slim

# Keep Python output unbuffered and skip .pyc files in the image.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install dependencies first so this layer is cached unless requirements change.
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy application code + the trained model artifacts.
COPY main.py api.py schemas.py model.pkl model_metadata.json ./

# Run as a non-root user for safety.
RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Liveness check hits the app's own /health endpoint.
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request,sys; \
        r=urllib.request.urlopen(\"http://localhost:8000/health\", timeout=2); \
        sys.exit(0 if r.status==200 else 1)"

# Production server: no --reload, bind to all interfaces.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
