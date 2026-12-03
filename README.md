# FraudShield AI

A full-stack educational prototype for credit-card and UPI-style transaction risk analysis. It includes a React + TypeScript dashboard, a FastAPI backend, SQLite persistence, threshold/cost analysis, a separated demo preview, and **a trained RandomForest fraud model** built on the PaySim dataset (3 inputs: amount, transaction type, sender balance).

> **Model status:** `backend/ml_artifacts/` contains genuine artifacts from an actual training run (2026-12-02) — see [`docs/model_training_report.md`](docs/model_training_report.md). Test-window results at the cost-optimized threshold 0.41: precision 0.8419, recall 0.9992, F1 0.9138, ROC-AUC 0.9988. The demo preview still uses fixed illustrative examples labelled **DEMO**; it is not model output or real transaction history.

## Technology

- Frontend: React, TypeScript, Vite, React Router, TanStack Query, Recharts, Axios, Lucide, Tailwind-ready configuration.
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, SQLite, Pandas, NumPy, Joblib, scikit-learn-compatible adapter.
- Tests: pytest + FastAPI TestClient.

## Project layout

```text
fraudshield-ai/
├── frontend/                 # React application
├── backend/
│   ├── app/                  # FastAPI routes, services, schemas, DB and ML adapter
│   ├── ml_artifacts/         # Trained model artifacts (RandomForest + metadata + metrics)
│   └── tests/
├── docs/                     # Architecture, API and model integration guides
├── .env.example
├── .gitignore
└── docker-compose.yml        # Optional; local development does not require Docker
```

## Run locally on Windows

You need Python 3.10+ and Node.js 20+.

### 1. Start the backend

Open PowerShell in the project folder:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Backend: http://localhost:8000  
Interactive API docs: http://localhost:8000/docs

If PowerShell blocks activation, run this once for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Start the frontend

Open a second PowerShell terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Frontend: http://localhost:5173

The frontend reads `VITE_API_BASE_URL` from `frontend/.env`. The backend reads settings from `backend/.env`.

## What works out of the box (with the included model)

- `GET /api/v1/model/status` → `available: true`, prediction mode `REAL_MODEL`, 3-feature schema.
- `POST /api/v1/predict` runs the real RandomForest and stores the decision (`ALLOW` / `FLAG_FOR_REVIEW`) in SQLite. The API contract is `{"features": {"amount": ..., "type": ..., "oldbalanceOrg": ...}}` (the `features` wrapper is required).
- The dashboard reflects real predictions from the SQLite database.
- The demo switch shows a separate fixed illustrative dataset; it is never stored as real transactions.
- Threshold configuration and cost calculations work.
- Threshold optimization works out of the box: `backend/ml_artifacts/validation_probabilities.json` holds the genuine 16,058-row validation export (upload via `POST /api/v1/threshold/validation-data`, then `POST /api/v1/threshold/optimize` → recommended threshold 0.41 at Cost_FN=1000/Cost_FP=20). Do not import test-set predictions for threshold selection.

## Retraining / replacing the model

See [`docs/model_integration_guide.md`](docs/model_integration_guide.md) and [`docs/model_training_report.md`](docs/model_training_report.md). At a high level:

1. Run `python backend/train_final_model.py` from the repo root — it streams `data/raw/PS_20174392719_1491204439457_log.csv`, trains LogisticRegression and RandomForest candidates, optimizes the threshold on validation (Cost_FN=1000 / Cost_FP=20), and overwrites every artifact.
2. Or bring your own model: save a scikit-learn-compatible estimator (or pipeline) plus `metadata.json` describing the exact feature schema, and put them in `backend/ml_artifacts/`.
3. Set the artifact paths in `backend/.env` and restart the backend.
4. Check `GET /api/v1/model/status` before trying a prediction.

## Database

SQLite is created automatically at `backend/fraudshield.db` on first backend startup. Set `DATABASE_URL` to a PostgreSQL URL later when you are ready to migrate. This starter uses `create_all` for simple local setup; add Alembic migrations before making schema changes in a long-lived deployment.

## API overview

- `GET /api/v1/health`
- `GET /api/v1/config`
- `GET /api/v1/model/status`
- `GET /api/v1/model/metrics`
- `POST /api/v1/predict`
- `POST /api/v1/predict/batch`
- `GET /api/v1/dashboard/metrics`
- `GET /api/v1/transactions`
- `GET /api/v1/transactions/export.csv`
- `GET /api/v1/transactions/{transaction_id}`
- `DELETE /api/v1/transactions/{transaction_id}`
- `GET /api/v1/threshold`
- `PUT /api/v1/threshold`
- `PUT /api/v1/threshold/costs`
- `POST /api/v1/threshold/validation-data`
- `POST /api/v1/threshold/optimize`
- `GET /api/v1/demo/overview` and `GET /api/v1/demo/transactions` (fixed demo-only content)

## Tests

From `backend/`:

```powershell
pip install -r requirements.txt
pytest
```

## Security and scope

This is an educational prototype, not a banking/payment system. It does not connect to payment rails, approve/decline actual payments, store card numbers/CVV/bank credentials, implement authentication, or claim PCI DSS / banking compliance. Before any real deployment, add authentication, authorization, rate limiting, secrets management, audit logging, privacy review, monitoring, and a proper migration strategy.
