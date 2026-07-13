# House Price Prediction API

[![CI](https://github.com/felimonj958-droid/house_price_api/actions/workflows/ci.yml/badge.svg)](https://github.com/felimonj958-droid/house_price_api/actions/workflows/ci.yml)

A FastAPI service that serves a trained Random Forest regression model to predict US apartment/house prices from property features.

## Overview

The API loads a pre-trained `RandomForestRegressor` at startup and exposes REST endpoints for health checks, model metadata, and single-property price predictions.

- **Framework:** FastAPI + Uvicorn
- **Model:** scikit-learn `RandomForestRegressor` (serialized with `joblib`)
- **Model version:** 1.0.0, trained 2025-11-17
- **Validation RMSE:** 15,928.86
- **scikit-learn (training):** 1.5.1 — pin this version to load `model.pkl` without a version-mismatch warning

## Project Structure

```
house_price_api/
├── main.py                 # FastAPI app + route definitions
├── api.py                  # model loading, inference, and health-check logic
├── schemas.py              # Pydantic request/response models
├── model.pkl               # trained RandomForestRegressor (joblib)
├── model_metadata.json     # feature list, model type, version, RMSE
├── requirements.txt        # pinned dependencies
├── Dockerfile              # container image (python:3.12-slim, non-root)
├── .dockerignore           # keeps build context lean
├── .github/workflows/      # GitHub Actions CI (pytest on push/PR)
└── tests/                  # pytest endpoint + inference tests
    ├── conftest.py         # TestClient + payload fixtures
    └── test_api.py         # root/health/model-info/predict coverage
```

## Features Used by the Model (13 total)

`total_images, beds, baths, area, latitude, longitude, garden, garage, new_construction, pool, terrace, air_conditioning, parking`

Feature order and names are read directly from `model_metadata.json` at inference time, so the API and the trained model stay in sync even if the feature set changes.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | API name, version, and endpoint list |
| GET | `/health` | Service health — reports whether model + metadata loaded successfully |
| GET | `/model/info` | Returns model metadata (type, version, features, RMSE, training date) |
| POST | `/predict` | Accepts the 13 property features and returns a predicted price |
| GET | `/docs` | Auto-generated interactive Swagger UI (from FastAPI) |

### Example request

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "total_images": 12,
    "beds": 3,
    "baths": 2,
    "area": 1450,
    "latitude": 34.05,
    "longitude": -118.25,
    "garden": 0,
    "garage": 1,
    "new_construction": 0,
    "pool": 0,
    "terrace": 1,
    "air_conditioning": 1,
    "parking": 1
  }'
```

### Example response

```json
{
  "predicted_price": 412500.00,
  "currency": "USD",
  "model_version": "1.0.0"
}
```

## Design Notes

- The model and metadata are loaded once at startup (via a FastAPI `lifespan` handler) rather than per-request, so inference stays fast.
- `/health` distinguishes between `healthy`, `degraded` (only one of model/metadata loaded), and `unhealthy` — useful for container orchestration liveness checks.
- Feature values are pulled from the request in the exact order defined by `model_metadata.json["features"]`, which avoids silent misalignment if the schema is reordered.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

uvicorn main:app --reload
# API available at http://localhost:8000, interactive docs at http://localhost:8000/docs
```

## Testing

```bash
pip install -r requirements.txt   # includes pytest + httpx
pytest -q
```

The suite (`tests/test_api.py`) covers the root, `/health`, `/model/info`, and
`/predict` endpoints, verifies metadata consistency (13 features, RMSE, model
type), checks prediction determinism, and exercises Pydantic validation
(missing fields, out-of-range values, wrong types → HTTP 422).

## Docker

```bash
# Build
docker build -t house-price-api .

# Run (maps container port 8000 to host 8000)
docker run --rm -p 8000:8000 house-price-api
# API at http://localhost:8000, docs at http://localhost:8000/docs
```

The image is based on `python:3.12-slim` (matching the scikit-learn 1.5.1 pin),
runs as a non-root user, and includes a `HEALTHCHECK` that polls `/health`.
`docker ps` will show the container as `healthy` once the model has loaded.

## Housekeeping

Resolved during the 2026-07 finalization pass:

- Removed the stray virtual environments (`venv/`, `venve/`, `source/`), `__pycache__/`, `.DS_Store` files, and the nested `house_price_api_submit_v1.zip`; `.gitignore` now covers all of these.
- Added `requirements.txt` with pinned versions (note: `scikit-learn==1.5.1`, matching the version `model.pkl` was trained with).
- Added input-validation and integration tests under `tests/`.
- Initialized git version control.

## Next Steps

- Log prediction requests for drift monitoring (ties in well with the monitoring approach used in `adult-census-mlops`)
- Publish the image to a registry (GHCR / Docker Hub) and add a build-and-push CI job
