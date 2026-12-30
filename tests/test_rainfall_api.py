"""Integration tests for the saved Australian rainfall model."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app, load_custom

ROOT = Path(__file__).resolve().parents[1]
client = TestClient(app)


def test_rainfall_custom_model_valid_request():
    load_custom.cache_clear()
    row = json.loads((ROOT / "api_examples" / "rainfall_valid_request.json").read_text())
    response = client.post("/predict/custom/classification", json=row)
    assert response.status_code == 200
    body = response.json()
    assert body["predicted_RainTomorrow"] in {"Yes", "No"}
    assert 0 <= body["confidence"] <= 1


def test_rainfall_custom_model_rejects_wrong_numeric_type():
    load_custom.cache_clear()
    row = json.loads((ROOT / "api_examples" / "rainfall_valid_request.json").read_text())
    row["Month"] = "not-a-number"
    response = client.post("/predict/custom/classification", json=row)
    assert response.status_code == 422
    assert response.json()["details"][0]["field"] == "Month"
