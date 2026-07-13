from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from schemas import (
    HousePredictionRequest,
    PredictionResponse,
    ModelInfoResponse,
    HealthCheckResponse,
)
from api import (
    load_model_and_metadata,
    make_prediction,
    get_model_info,
    check_health,
)

# Load the model + metadata once at startup, using the modern lifespan API
# (replaces the deprecated @app.on_event("startup") hook).
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up, loading model and metadata...")
    success = load_model_and_metadata()
    if not success:
        print("WARNING: Failed to load model at startup")
    yield
    # (no shutdown logic needed)


# Create FastAPI application
app = FastAPI(
    title="House Price Prediction API",
    description="Machine learning service for predicting US apartment prices based on 13 features",
    version="1.0.0",
    lifespan=lifespan,
)


# Health check endpoint
@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Check if the service is healthy and model is loaded.
    """
    status = check_health()
    return HealthCheckResponse(**status)


# Model info endpoint
@app.get("/model/info", response_model=ModelInfoResponse)
async def model_info():
    """
    Get information about the loaded model.
    """
    try:
        info = get_model_info()
        return ModelInfoResponse(**info)
    except ValueError as e:
        # Metadata not loaded
        raise HTTPException(status_code=503, detail=str(e))


# Prediction endpoint
@app.post("/predict", response_model=PredictionResponse)
async def predict(request: HousePredictionRequest):
    """
    Predict house price based on property features.
    """
    try:
        # Convert request to dictionary (Pydantic v2: model_dump replaces .dict())
        features_dict = request.model_dump()

        # Make prediction
        predicted_price = make_prediction(features_dict)

        # Get model version from metadata
        info = get_model_info()
        model_version = info.get("version", "unknown")

        # Return response
        return PredictionResponse(
            predicted_price=predicted_price,
            currency="USD",
            model_version=model_version,
        )

    except ValueError as e:
        # Model not loaded or metadata not loaded
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        # Other errors
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "House Price Prediction API",
        "version": "1.0.0",
        "endpoints": [
            "/health - Check service health",
            "/model/info - Get model information",
            "/predict - Make price prediction",
            "/docs - Interactive API documentation",
        ],
    }
