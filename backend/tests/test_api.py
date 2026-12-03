def test_health_and_model_unavailable(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    model = client.get("/api/v1/model/status")
    assert model.status_code == 200
    assert model.json()["available"] is False
    assert model.json()["prediction_mode"] == "UNAVAILABLE"


def test_prediction_refuses_without_model(client):
    response = client.post("/api/v1/predict", json={"features": {"Amount": 25.0}})
    assert response.status_code == 503
    assert "not configured" in response.json()["detail"].lower()


def test_threshold_update_and_dashboard_empty_state(client):
    response = client.put("/api/v1/threshold", json={"threshold": 0.65})
    assert response.status_code == 200
    assert response.json()["threshold"] == 0.65
    metrics = client.get("/api/v1/dashboard/metrics").json()
    assert metrics["total_transactions"] == 0
    assert metrics["estimated_fraud_loss"] is None


def test_validation_data_and_cost_optimizer(client):
    payload = {"dataset_type": "validation", "rows": [
        {"actual_label": 0, "fraud_probability": 0.10},
        {"actual_label": 0, "fraud_probability": 0.20},
        {"actual_label": 1, "fraud_probability": 0.90},
        {"actual_label": 1, "fraud_probability": 0.80},
    ]}
    upload = client.post("/api/v1/threshold/validation-data", json=payload)
    assert upload.status_code == 200
    result = client.post("/api/v1/threshold/optimize", json={"cost_matrix": {"cost_fn": 100, "cost_fp": 10, "cost_tp": 0, "cost_tn": 0}})
    assert result.status_code == 200
    data = result.json()
    assert data["available"] is True
    assert data["validation_rows"] == 4
    assert 0 <= data["recommended_threshold"] <= 1


def test_threshold_validation_rejects_out_of_range(client):
    response = client.put("/api/v1/threshold", json={"threshold": 1.5})
    assert response.status_code == 422


def test_demo_data_is_explicitly_marked(client):
    response = client.get("/api/v1/demo/transactions")
    assert response.status_code == 200
    assert response.json()["demo"] is True
    assert response.json()["items"][0]["id"].startswith("DEMO-")
