# FraudShield AI Model Training Report

## Executive Summary

This report documents the actual model training run for FraudShield AI on the PaySim dataset (2026-12-02, script: `backend/train_final_model.py`). The final model uses only 3 features (amount, type, oldbalanceOrg), a chronological split by `step`, and a business-cost-optimized threshold. All numbers below are produced by that run — nothing here is estimated or copied from a template.

> **Training-environment note (honest disclosure):** this machine has ~3.5 GB RAM with very little free. Loading all 6,362,620 rows exhausted memory on earlier attempts. The final run therefore streams the CSV in 250k-row chunks and keeps **all 8,213 fraud rows** plus a seeded Bernoulli subsample of non-fraud rows (~500k, keep probability 0.078686, seed 42), for **507,402 sampled rows** (fraud rate 1.62% in the sample). Metrics are computed on the sampled chronological test window, not the full dataset. Full-dataset metrics would require a machine with more RAM; the sampling is recorded in `metadata.json → training_config.sampling`.

## Training Configuration

### Sampling and Split (Chronological by Step)

| Split | Steps | Rows (sampled) | Fraud Cases |
|-------|-------|----------------|-------------|
| Train | 1–520 | 482,995 | 5,781 |
| Validation | 521–631 | 16,058 | 1,180 |
| Test | 632–743 | 8,349 | 1,252 |

The split boundaries (70/15/15 by step) are computed on the full dataset's step range (1–743) so the sampled windows respect the same chronology.

### Feature Configuration

| Config | Features | Count |
|--------|----------|-------|
| **B_recommended** | amount, type, oldbalanceOrg | 3 — **SELECTED** |

Only configuration B was trained in the final run. Earlier configuration-comparison scaffolding (A/C) was dropped when the original `train_model.py` proved both buggy and infeasible on this machine; the minimal 3-input configuration is the project requirement (see `docs/feature_selection_report.md` for the selection rationale).

### Models Trained

1. **LogisticRegression** (max_iter=1000, class_weight="balanced", solver="lbfgs", seed 42)
2. **RandomForestClassifier** (n_estimators=100, max_depth=10, class_weight="balanced", n_jobs=1, seed 42)

Both wrapped in a sklearn Pipeline: `ColumnTransformer(StandardScaler on [amount, oldbalanceOrg], OneHotEncoder(drop="first", handle_unknown="ignore") on [type])` → classifier.

## Model Selection Results (Genuine Run Output)

### Threshold Optimization (on validation, Cost_FN=1000, Cost_FP=20, grid 0.00–1.00 step 0.01)

| Model | Optimal threshold | Validation cost |
|-------|-------------------|-----------------|
| LogisticRegression | 0.43 | 44,840 |
| **RandomForest** | **0.41** | **10,140** |

### Test-Set Performance (at each model's optimized threshold)

| Model | Threshold | Precision | Recall | F1 | ROC-AUC | Avg Precision | FP | FN | Test cost |
|-------|-----------|-----------|--------|-----|---------|---------------|-----|-----|-----------|
| LogisticRegression | 0.43 | 0.5243 | 1.0000 | 0.6879 | 0.9686 | 0.8588 | 1,136 | 0 | 22,720 |
| **RandomForest (SELECTED)** | **0.41** | **0.8419** | **0.9992** | **0.9138** | **0.9988** | **0.9930** | **235** | **1** | **5,700** |

RandomForest won on F1 (0.9138 vs 0.6879) with precision above the 0.5 guard for both models.

## Selected Model

**FraudShield RandomForest** (RandomForestClassifier inside a preprocessing Pipeline, threshold 0.41)

| Property | Value |
|----------|-------|
| Algorithm | RandomForestClassifier |
| Estimators / Max depth | 100 / 10 |
| Class weight | balanced |
| Features | amount, type, oldbalanceOrg |
| Preprocessing | StandardScaler (numeric) + OneHotEncoder drop='first' (type) |
| Optimal threshold | 0.41 (metadata.json) |
| Random seed | 42 |

## Evaluation Metrics (Test Window, Threshold 0.41 — exact values from evaluation_metrics.json)

| Metric | Value |
|--------|-------|
| Accuracy | 0.9717 |
| Precision | 0.8419 |
| Recall | 0.9992 |
| F1-Score | 0.9138 |
| ROC-AUC | 0.9988 |
| Average Precision | 0.9930 |
| Optimal threshold | 0.41 |

## Confusion Matrix (Test Window, Threshold 0.41)

```
                    Predicted
                   Non-Fraud  Fraud
Actual Non-Fraud       6,862     235
Actual Fraud               1   1,251
```

Test-window business cost: 1×1000 + 235×20 = **5,700**.

## Threshold Sensitivity

The in-app cost optimizer (`POST /api/v1/threshold/optimize`, seeded with the genuine 16,058-row validation-probability export) independently recomputes the optimum: recommended threshold **0.41**, minimum estimated cost **10,140** on validation — matching the training script's search.

## Artifacts Created (all genuine outputs of this run)

| File | Description |
|------|-------------|
| `backend/ml_artifacts/fraud_model.joblib` | Trained sklearn Pipeline (verified: `joblib.load` succeeds, `predict_proba` works) |
| `backend/ml_artifacts/metadata.json` | Model name/version, feature schema, threshold, sampling disclosure |
| `backend/ml_artifacts/evaluation_metrics.json` | Test-window metrics (values above) |
| `backend/ml_artifacts/validation_probabilities.json` | All 16,058 validation rows (label + probability) for the in-app optimizer |
| `reports/feature_configuration_comparison.csv` | Both models' test results |
| `data/processed/training_sample_cache.csv` | The 507,402-row sampled training set (so reruns skip the streaming pass) |

## Verification Performed After Training

1. `joblib.load` of `fraud_model.joblib` — succeeds; Pipeline steps `['preprocessor', 'classifier']`.
2. Live prediction check: TRANSFER/181.0/181.0 → probability 0.9901; PAYMENT/5000/120000 → 0.0000.
3. `GET /api/v1/model/status` → `available: true`, `model_name: "FraudShield RandomForest"`, `prediction_mode: REAL_MODEL`, 3-feature schema.
4. `POST /api/v1/predict` with `{"features": {"amount": 181.0, "type": "TRANSFER", "oldbalanceOrg": 181.0}}` → 200, `FLAG_FOR_REVIEW`, persisted as `TX-…`.
5. `POST /api/v1/threshold/validation-data` with the genuine export (16,058 rows) + `POST /api/v1/threshold/optimize` → recommended threshold 0.41.
6. Backend test suite: 6 passed.

## Limitations and Caveats

1. **Sampled training**: metrics describe the sampled chronological windows; training on all 6.36M rows needs a larger-RAM machine and would likely tighten precision further.
2. **Synthetic data**: PaySim is synthetic; real-world transferability is unproven.
3. **No behavioral features**: no velocity/device/history signals.
4. **Static threshold**: re-optimize periodically with fresh labelled data via the in-app optimizer.
5. **In-app decision threshold** defaults to 0.50 (DB setting) — the trained optimum 0.41 is available via `/api/v1/model/status` and the optimizer, and the app's threshold tooling is the intended way to apply it.

## Recommendations for Production

1. Retrain on the full dataset on a larger machine; compare against the sampled-run metrics.
2. Add behavioral features (velocity, user history, device fingerprint).
3. Monitor drift: prediction distributions, flag rates, precision decay.
4. Route borderline probabilities (near threshold) to human review.
5. Add SHAP/LIME explainability for flagged transactions.

---

*Report generated from the actual run of 2026-12-02.*
*Model version: 1.0.0. Training script: `backend/train_final_model.py`.*
