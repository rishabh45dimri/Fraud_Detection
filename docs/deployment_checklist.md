# FraudShield AI Deployment Checklist

## Pre-Deployment Verification

### Model Artifacts
- [ ] `backend/ml_artifacts/fraud_model.joblib` exists and is a valid sklearn Pipeline
- [ ] `backend/ml_artifacts/metadata.json` contains valid feature schema
- [ ] `backend/ml_artifacts/evaluation_metrics.json` contains genuine evaluation metrics
- [ ] Model has `predict_proba()` method
- [ ] Feature schema matches training features exactly

### Backend Configuration
- [ ] `.env` file created from `.env.example`
- [ ] `MODEL_ARTIFACT_PATH=ml_artifacts/fraud_model.joblib`
- [ ] `PREPROCESSOR_ARTIFACT_PATH=ml_artifacts/preprocessor.joblib` (or omitted if pipeline includes preprocessing)
- [ ] `MODEL_METADATA_PATH=ml_artifacts/metadata.json`
- [ ] `EVALUATION_METRICS_PATH=ml_artifacts/evaluation_metrics.json`
- [ ] `DATABASE_URL` configured (SQLite for dev, PostgreSQL for prod)
- [ ] `CORS_ORIGINS` includes frontend URL

### Backend Startup
- [ ] `uvicorn app.main:app --reload` starts without errors
- [ ] `GET /api/v1/health` returns 200 OK
- [ ] `GET /api/v1/model/status` returns:
  - `available: true`
  - `loaded: true`
  - `model_name: "FraudShield RandomForest"`
  - `model_version: "1.0.0"`
  - `feature_schema` matches metadata.json
  - `prediction_mode: "REAL_MODEL"`

### API Endpoints
- [ ] `POST /api/v1/predict` accepts features matching schema
- [ ] Returns `fraud_probability`, `risk_score`, `decision`, `threshold`
- [ ] Validates required features
- [ ] Rejects unknown features
- [ ] Stores prediction in SQLite database

### Frontend Configuration
- [ ] `.env` file created from `.env.example`
- [ ] `VITE_API_BASE_URL=http://localhost:8000/api/v1`
- [ ] `npm run dev` starts without errors
- [ ] Frontend loads at `http://localhost:5173`

### Frontend Integration
- [ ] "Analyze Transaction" page shows 3 model feature fields:
  - amount (number)
  - type (dropdown: CASH_IN, CASH_OUT, PAYMENT, DEBIT, TRANSFER)
  - oldbalanceOrg (number)
- [ ] Form validates required fields
- [ ] Submits to backend and displays results
- [ ] Shows risk score, decision, fraud probability, threshold
- [ ] Model status badge shows "REAL MODEL READY"

### Dashboard & History
- [ ] Dashboard shows metrics (total, flagged, allowed, flag rate)
- [ ] Transactions page lists predictions with pagination
- [ ] Export CSV works
- [ ] Cost Optimizer page accessible

### Threshold Configuration
- [ ] `GET /api/v1/threshold` returns current threshold
- [ ] `PUT /api/v1/threshold` updates threshold
- [ ] Cost matrix configurable via `PUT /api/v1/threshold/costs`
- [ ] Default costs: FN=$1000, FP=$20

### Testing
- [ ] Backend tests pass: `cd backend && pytest`
- [ ] Predict valid transaction → returns probability
- [ ] Predict with missing feature → returns 422 validation error
- [ ] Predict with unknown feature → returns 422 validation error
- [ ] Predict without model → returns 503 with clear message
- [ ] Batch prediction works

### Documentation
- [ ] `docs/dataset_analysis.md` exists
- [ ] `docs/model_training_report.md` exists
- [ ] `docs/model_integration_guide.md` exists
- [ ] `docs/api_documentation.md` exists
- [ ] `docs/architecture.md` exists
- [ ] `reports/feature_configuration_comparison.csv` exists

## Production Readiness

### Security
- [ ] HTTPS/TLS configured
- [ ] Authentication/Authorization implemented
- [ ] Rate limiting enabled
- [ ] Input validation on all endpoints
- [ ] No secrets in code (use environment variables)
- [ ] CORS restricted to known origins

### Monitoring
- [ ] Application logs structured (JSON)
- [ ] Metrics endpoint exposed (/metrics for Prometheus)
- [ ] Health checks configured
- [ ] Alerting on model unavailability
- [ ] Alerting on prediction latency spikes
- [ ] Alerting on feature drift

### Database
- [ ] PostgreSQL configured for production
- [ ] Alembic migrations set up
- [ ] Backup strategy defined
- [ ] Connection pooling configured

### Model Operations
- [ ] Model versioning strategy defined
- [ ] Retraining pipeline documented
- [ ] Canary deployment process for model updates
- [ ] Rollback procedure documented
- [ ] Performance monitoring dashboard

### Compliance
- [ ] Data privacy review completed
- [ ] No PII stored in predictions
- [ ] Audit logging enabled
- [ ] Regulatory requirements documented

## Rollback Plan

If issues detected post-deployment:
1. Revert to previous model artifact version
2. Restart backend service
3. Verify `/api/v1/model/status` shows previous version
4. Monitor error rates and latency
5. Document incident and root cause

## Sign-Off

| Role | Name | Date | Signature |
|------|------|------|-----------|
| ML Engineer | | | |
| Backend Engineer | | | |
| Frontend Engineer | | | |
| QA Lead | | | |
| Product Owner | | | |

---

*Checklist Version: 1.0*
*Last Updated: 2024*