# Beginner guide: connect your trained fraud model

This application is deliberately shipped without a trained model. You train and evaluate the model separately, then connect its artifacts to the backend.

## 1. Decide what your estimator expects

Your trained pipeline may expect columns such as `Time`, `V1`...`V28`, `Amount` for a credit-card dataset, or a different schema for a UPI dataset. Do not pass UPI fields to a model trained on a credit-card dataset unless your training process explicitly created that mapping.

The input schema in metadata must match the exact data used during training, including names, data types, order and transformations.

## 2. Save artifacts

Put the files in `backend/ml_artifacts/`:

- `fraud_model.joblib`: trained estimator or complete sklearn Pipeline that implements `predict_proba()`.
- `preprocessor.joblib`: optional saved transformer. Include it only if preprocessing was trained/saved separately. The same preprocessing used during training must be used at inference time.
- `metadata.json`: model identity and feature schema.
- `evaluation_metrics.json`: optional evaluation metrics from your evaluation pipeline.

Do not save a model trained on your test set and do not use test data to choose the threshold.

## 3. Example metadata.json

Replace the sample names below with your actual feature names and types. This is a schema example, not a trained model:

```json
{
  "model_name": "My Fraud Classifier",
  "model_version": "1.0.0",
  "model_type": "RandomForestClassifier",
  "feature_schema": {
    "features": [
      {"name": "Time", "type": "number", "required": true, "minimum": 0},
      {"name": "Amount", "type": "number", "required": true, "minimum": 0},
      {"name": "V1", "type": "number", "required": true},
      {"name": "V2", "type": "number", "required": true}
    ]
  }
}
```

Supported feature types: `number`, `float`, `integer`, `string`, `category`, and `boolean`. A category feature may also define `allowed_values`. Numeric definitions may include `minimum` and `maximum`. `required` defaults to true. If `required` is false, also provide a `default_value` in metadata so the model still receives its complete, fixed-width input row.

## 4. Configure artifact paths

Open `backend/.env`. Defaults are:

```env
MODEL_ARTIFACT_PATH=ml_artifacts/fraud_model.joblib
PREPROCESSOR_ARTIFACT_PATH=ml_artifacts/preprocessor.joblib
MODEL_METADATA_PATH=ml_artifacts/metadata.json
```

Paths are resolved relative to the backend folder unless absolute paths are supplied. If your estimator is already a complete preprocessing pipeline, you can omit `preprocessor.joblib`; the adapter passes the ordered feature DataFrame directly to the estimator.

## 5. Restart and verify

Restart FastAPI, then open:

- http://localhost:8000/api/v1/model/status
- http://localhost:8000/docs

The status must show `available: true`, `loaded: true`, your model name/version, and the feature schema. If it does not, read `load_error` and the backend terminal logs.

## 6. Send a prediction

The frontend builds fields from the returned schema. The API expects this shape:

```json
{
  "features": {"Time": 12.0, "Amount": 72.5, "V1": 0.1, "V2": -0.2},
  "amount": 72.5,
  "transaction_type": "Card"
}
```

Only provide the feature names your model actually expects. Optional `amount` and `transaction_type` are display metadata; they do not replace required model features.

The adapter uses the schema's declared order, applies the optional saved preprocessor, and reads the positive-class probability from `predict_proba()`.

## 7. Evaluation and threshold optimization

Keep a validation set separate from your final test set. Export the model's fraud probabilities for validation examples and pair each probability with the actual label (`0` genuine, `1` fraud). Upload those rows through `POST /api/v1/threshold/validation-data` or the Cost Optimizer UI. Then optimize the threshold using the cost matrix.

Example request:

```json
{
  "dataset_type": "validation",
  "rows": [
    {"actual_label": 0, "fraud_probability": 0.08},
    {"actual_label": 1, "fraud_probability": 0.91}
  ]
}
```

Uploading replaces the currently stored validation rows. Do not upload test rows for threshold selection. The app computes an empirical cost at candidate thresholds; it does not claim that cost is a realized saving.

## 8.1 Optional evaluation metrics artifact

If you create `evaluation_metrics.json`, use genuine results from your evaluation pipeline. The frontend understands fields such as `precision`, `recall`, `f1`, `average_precision`, `pr_auc`, `roc_auc`, and `accuracy`. Optional chart data can be supplied as `precision_recall_curve: {"recall": [...], "precision": [...]}` and `roc_curve: {"fpr": [...], "tpr": [...]}`. An optional `confusion_matrix` should use the row/column order `[[TN, FP], [FN, TP]]`. Do not include made-up values.

## 9. Troubleshooting

- **Model unavailable:** check filenames and configured paths.
- **Metadata invalid:** ensure `feature_schema.features` is a non-empty list.
- **No predict_proba:** use an estimator that provides class probabilities or wrap your model in a compatible calibrated estimator.
- **Unknown/missing feature:** submit all required names and no undeclared names.
- **Wrong predictions:** verify class `1` is your fraud class, preprocessing is identical to training, feature order/names match, and the model was trained with the same units and transformations.
- **No metrics:** create the evaluation pipeline and provide a genuine `evaluation_metrics.json` artifact.

Never create a fake artifact just to make the status turn green.
