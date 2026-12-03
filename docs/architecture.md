# Architecture

## Runtime flow

```text
Browser (React + TypeScript)
        │ HTTP / JSON
        ▼
FastAPI routes (/api/v1)
        ├── Transaction service ── SQLAlchemy ── SQLite
        ├── Threshold service ──── validation probabilities + cost matrix
        ├── Metrics service ────── actual stored records / optional evaluation JSON
        └── Prediction service ─── Model registry ─── Model adapter
                                                 └── backend/ml_artifacts/
```

The frontend never loads model files. It requests model status and predictions from FastAPI. The backend validates feature names/types against the model metadata before constructing a row in the model's declared feature order.

## Real mode versus demo mode

- **Real mode:** reads only persisted transactions and real backend status. A prediction can be stored only after a configured estimator returns a valid probability.
- **Demo mode:** calls dedicated `/demo/*` endpoints that return fixed illustrative samples. Demo examples are not inserted into the database and are never described as model predictions.
- **Unavailable:** if artifacts are absent or invalid, the API stays online but `/predict` returns HTTP 503.

## Database tables

- `transactions`: only real model predictions, including input features and model version.
- `app_settings`: currently selected threshold and business cost matrix.
- `validation_predictions`: labels and probabilities explicitly uploaded as validation data for cost-based threshold selection.

## Threshold optimization

For every candidate threshold, the backend marks a row as fraud when `probability >= threshold`, derives TP/TN/FP/FN from the uploaded validation labels, then calculates:

`Total Cost = cost_FN × FN + cost_FP × FP + cost_TP × TP + cost_TN × TN`

The lowest-cost candidate is returned. This is an empirical calculation on the supplied validation data, not a guarantee of future business performance. Use a separate test set for final evaluation.
