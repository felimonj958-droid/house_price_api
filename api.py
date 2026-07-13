import joblib
import numpy as np
import json
from typing import Dict, Any
import os

# Global variable to store the loaded model
model = None
metadata = None


def load_model_and_metadata():
    """
    Load the trained model and metadata from disk.
    This function should:
    1. Load model.pkl using joblib.load()
    2. Load model_metadata.json using json.load()
    3. Store them in the global variables
    4. Return True if successful, False if there's an error
    """
    global model, metadata

    try:
        # Resolve paths relative to this file
        base_dir = os.path.dirname(__file__)

        # 1. Load the model
        model_path = os.path.join(base_dir, "model.pkl")
        model = joblib.load(model_path)

        # 2. Load the metadata
        metadata_path = os.path.join(base_dir, "model_metadata.json")
        with open(metadata_path, "r") as f:
            metadata = json.load(f)

        print("Model and metadata loaded successfully!")
        return True

    except Exception as e:
        print(f"Error loading model or meta {e}")
        return False


def make_prediction(house_features: Dict[str, Any]) -> float:
    """
    Make a price prediction for a single house.

    Args:
        house_features: Dictionary containing all 13 features

    Returns:
        Predicted price as a float
    """
    global model, metadata

    if model is None:
        raise ValueError("Model not loaded")
    if metadata is None:
        raise ValueError("Model metadata not loaded")

    # 1. Extract features in the correct order
    feature_names = metadata["features"]
    feature_values = [house_features[name] for name in feature_names]

    # 2. Convert to numpy array with correct shape (1, 13)
    X = np.array(feature_values, dtype=float).reshape(1, -1)

    # 3. Make prediction and extract single value
    prediction = model.predict(X)[0]

    # Round to 2 decimal places for currency
    return round(float(prediction), 2)


def get_model_info() -> Dict[str, Any]:
    """
    Get information about the loaded model.

    Returns:
        Dictionary containing model metadata
    """
    global metadata

    if metadata is None:
        raise ValueError("Model metadata not loaded")
    return metadata


def check_health() -> Dict[str, Any]:
    """
    Check the health status of the service.

    Returns:
        Dictionary with health status information
    """
    global model, metadata

    model_loaded = model is not None
    metadata_loaded = metadata is not None

    if model_loaded and metadata_loaded:
        status = "healthy"
        message = "Model and metadata loaded"
    elif model_loaded or metadata_loaded:
        status = "degraded"
        message = f"Partially loaded: model_loaded={model_loaded}, metadata_loaded={metadata_loaded}"
    else:
        status = "unhealthy"
        message = "Model and metadata not loaded"

    return {
        "status": status,
        "model_loaded": model_loaded,
        "metadata_loaded": metadata_loaded,
        "message": message,
    }
