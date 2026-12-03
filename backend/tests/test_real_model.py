"""Tests for the model-available path against the genuine trained artifacts.

These tests point the model registry at the real backend/ml_artifacts files.
They are skipped when the artifacts are absent (e.g. a fresh clone without
training), so the rest of the suite still runs in model-unavailable mode.
"""
import json
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS = BACKEND_DIR / "ml_artifacts"
REAL_MODEL = ARTIFACTS / "fraud_model.joblib"
REAL_METADATA = ARTIFACTS / "metadata.json"

pytestmark = pytest.mark.skipif(
    not (REAL_MODEL.is_file() and REAL_METADATA.is_file()),
    reason="trained model artifacts not present; run backend/train_final_model.py first",
)


@pytest.fixture()
def real_model_client(client):
    """Reuse the isolated-DB client but load the REAL artifacts into the registry."""
    from app.ml.model_registry import model_registry

    # Preserve whatever the conftest pointed the registry at, then load real files.
    saved = (model_registry.model_path, model_registry.metadata_path)
    model_registry.model_path = REAL_MODEL
    model_registry.metadata_path = REAL_METADATA
    model_registry.load()
    try:
        yield client
    finally:
        model_registry.model_path, model_registry.metadata_path = saved
        model_registry.load()


def test_real_model_status(real_model_client):
    response = real_model_client.get("/api/v1/model/status")
    assert response.status_code == 200
    data = response.json()
    assert data["available"] is True
    assert data["prediction_mode"] == "REAL_MODEL"
    names = [f["name"] for f in data["feature_schema"]["features"]]
    assert names == ["amount", "type", "oldbalanceOrg"]


def test_real_model_predict_flag_and_allow(real_model_client):
    fraud_like = real_model_client.post(
        "/api/v1/predict",
        json={"features": {"amount": 181.0, "type": "TRANSFER", "oldbalanceOrg": 181.0},
              "transaction_type": "Bank Transfer"},
    )
    assert fraud_like.status_code == 200
    data = fraud_like.json()
    assert data["decision"] == "FLAG_FOR_REVIEW"
    assert data["fraud_probability"] > 0.5
    assert data["transaction_id"].startswith("TX-")

    normal = real_model_client.post(
        "/api/v1/predict",
        json={"features": {"amount": 5000.0, "type": "PAYMENT", "oldbalanceOrg": 120000.0},
              "transaction_type": "Wallet"},
    )
    assert normal.status_code == 200
    data = normal.json()
    assert data["decision"] == "ALLOW"
    assert data["fraud_probability"] < 0.5


def test_real_model_metrics_endpoint(real_model_client):
    response = real_model_client.get("/api/v1/model/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["available"] is True
    metrics = data["metrics"]
    for key in ("precision", "recall", "f1_score", "roc_auc"):
        assert 0.0 <= metrics[key] <= 1.0
    cm = metrics["confusion_matrix"]
    assert sum(sum(row) for row in cm) > 0


def test_real_model_rejects_unknown_type(real_model_client):
    response = real_model_client.post(
        "/api/v1/predict",
        json={"features": {"amount": 10.0, "type": "NOT_A_TYPE", "oldbalanceOrg": 5.0}},
    )
    # Schema validation is fail-closed: a category outside the metadata's
    # allowed_values is rejected before it ever reaches the model.
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert "feature schema" in detail["message"].lower()
    assert any("type" in err.lower() for err in detail["errors"])


def test_metadata_threshold_matches_evaluation(real_model_client):
    metadata = json.loads(REAL_METADATA.read_text(encoding="utf-8"))
    evaluation = json.loads((ARTIFACTS / "evaluation_metrics.json").read_text(encoding="utf-8"))
    assert metadata["threshold"] == pytest.approx(evaluation["optimal_threshold"])
    assert metadata["model_name"] == "FraudShield RandomForest"
