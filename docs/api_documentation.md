# API reference

Base URL: `http://localhost:8000/api/v1`

Interactive Swagger documentation: `http://localhost:8000/docs`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API/database health |
| GET | `/config` | Safe app configuration only |
| GET | `/model/status` | Model loaded state and required feature schema |
| GET | `/model/metrics` | Optional evaluation metrics artifact or unavailable state |
| POST | `/predict` | Predict and persist one transaction; 503 without model |
| POST | `/predict/batch` | Validate and predict a batch; 503 without model |
| GET | `/dashboard/metrics` | Aggregates persisted real predictions |
| GET | `/transactions` | Paginated and filterable real transaction history |
| GET | `/transactions/{id}` | One stored transaction |
| DELETE | `/transactions/{id}` | Delete one stored transaction |
| GET | `/transactions/export.csv` | CSV of persisted transactions |
| GET | `/threshold` | Current threshold and cost matrix |
| PUT | `/threshold` | Update threshold (`{"threshold": 0.65}`) |
| PUT | `/threshold/costs` | Update cost matrix |
| POST | `/threshold/validation-data` | Replace stored validation labels/probabilities |
| POST | `/threshold/optimize` | Find lowest-cost validation threshold |
| GET | `/demo/overview` | Fixed, clearly labelled demo metrics |
| GET | `/demo/transactions` | Fixed, clearly labelled demo rows |

## Prediction input

```json
{
  "features": {"feature_a": 1.25, "feature_b": 0.0},
  "amount": 125.0,
  "transaction_type": "Card"
}
```

`features` must exactly match the configured model schema. `amount` and `transaction_type` are optional descriptive metadata and are not injected into model features automatically.

## Threshold cost matrix

```json
{
  "cost_fn": 1000,
  "cost_fp": 20,
  "cost_tp": 0,
  "cost_tn": 0
}
```

All costs must be non-negative. The values are business assumptions chosen by the application operator.
