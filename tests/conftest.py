"""Shared pytest fixtures for the House Price Prediction API tests."""
import os
import sys

import pytest
from fastapi.testclient import TestClient

# Ensure the project root is importable when pytest is run from anywhere.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    """TestClient that triggers FastAPI startup/shutdown events.

    Using the client as a context manager runs the @app.on_event(\"startup\")
    hook, so the model and metadata are loaded before any request is made.
    """
    with TestClient(app) as c:
        yield c


@pytest.fixture
def valid_payload():
    """A well-formed request body covering all 13 model features."""
    return {
        "total_images": 12,
        "beds": 3,
        "baths": 2.0,
        "area": 1450.0,
        "latitude": 34.05,
        "longitude": -118.25,
        "garden": 0,
        "garage": 1,
        "new_construction": 0,
        "pool": 0,
        "terrace": 1,
        "air_conditioning": 1,
        "parking": 1,
    }
