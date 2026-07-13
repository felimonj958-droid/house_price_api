"""Endpoint and inference tests for the House Price Prediction API."""
import json
import os

import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
with open(os.path.join(BASE_DIR, "model_metadata.json")) as f:
    METADATA = json.load(f)
EXPECTED_FEATURES = METADATA["features"]


# --- Root & discovery -------------------------------------------------------

def test_root_lists_endpoints(client):
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.json()
    assert body["name"] == "House Price Prediction API"
    assert body["version"] == "1.0.0"
    assert any("/predict" in e for e in body["endpoints"])


# --- Health -----------------------------------------------------------------

def test_health_is_healthy(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert body["model_loaded"] is True
    assert body["metadata_loaded"] is True


# --- Model info -------------------------------------------------------------

def test_model_info_matches_metadata(client):
    resp = client.get("/model/info")
    assert resp.status_code == 200
    body = resp.json()
    assert body["model_type"] == "RandomForestRegressor"
    assert body["version"] == "1.0.0"
    assert body["features"] == EXPECTED_FEATURES
    assert body["rmse"] == pytest.approx(15928.86)


def test_metadata_has_13_features():
    assert len(EXPECTED_FEATURES) == 13


# --- Prediction: happy path -------------------------------------------------

def test_predict_returns_price(client, valid_payload):
    resp = client.post("/predict", json=valid_payload)
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["predicted_price"], (int, float))
    assert body["predicted_price"] > 0
    assert body["currency"] == "USD"
    assert body["model_version"] == "1.0.0"


def test_predict_is_deterministic(client, valid_payload):
    r1 = client.post("/predict", json=valid_payload).json()
    r2 = client.post("/predict", json=valid_payload).json()
    assert r1["predicted_price"] == r2["predicted_price"]


# --- Prediction: validation errors ------------------------------------------

def test_predict_missing_feature_returns_422(client, valid_payload):
    payload = dict(valid_payload)
    del payload["beds"]
    resp = client.post("/predict", json=payload)
    assert resp.status_code == 422


@pytest.mark.parametrize("field,bad_value", [
    ("total_images", -1),   # ge=0
    ("total_images", 51),   # le=50
    ("beds", 11),           # le=10
    ("area", 0),            # gt=0
    ("area", 10001),        # le=10000
    ("latitude", 91),       # le=90
    ("longitude", -181),    # ge=-180
    ("pool", 2),            # le=1 binary
])
def test_predict_rejects_out_of_range(client, valid_payload, field, bad_value):
    payload = dict(valid_payload)
    payload[field] = bad_value
    resp = client.post("/predict", json=payload)
    assert resp.status_code == 422


def test_predict_rejects_wrong_type(client, valid_payload):
    payload = dict(valid_payload)
    payload["beds"] = "three"
    resp = client.post("/predict", json=payload)
    assert resp.status_code == 422
