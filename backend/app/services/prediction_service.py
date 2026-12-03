from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy.orm import Session
from app.db.models import Transaction
from app.db.repository import get_setting
from app.core.config import DEFAULT_THRESHOLD
from app.ml.model_registry import model_registry
from app.ml.feature_schema import validate_feature_payload


class ModelUnavailableError(RuntimeError):
    pass


class FeatureValidationError(ValueError):
    pass


def predict_and_store(db: Session, payload) -> dict:
    status = model_registry.status()
    if not status["available"]:
        raise ModelUnavailableError(status["status_message"])
    schema = status.get("feature_schema") or {}
    errors = validate_feature_payload(payload.features, schema)
    if errors:
        raise FeatureValidationError(errors)
    probability = model_registry.predict_probability(payload.features)
    threshold = float(get_setting(db, "threshold", DEFAULT_THRESHOLD))
    decision = "FLAG_FOR_REVIEW" if probability >= threshold else "ALLOW"
    transaction_id = f"TX-{uuid4().hex[:12].upper()}"
    metadata = model_registry.metadata
    raw_amount = payload.amount if payload.amount is not None else payload.features.get("amount")
    resolved_amount = float(raw_amount) if raw_amount is not None else None
    raw_type = payload.transaction_type if payload.transaction_type is not None else payload.features.get("type")
    resolved_type = str(raw_type) if raw_type is not None else None
    row = Transaction(id=transaction_id, amount=resolved_amount, transaction_type=resolved_type,
                      features=payload.features, fraud_probability=probability, decision=decision,
                      threshold=threshold, model_name=metadata.get("model_name"),
                      model_version=metadata.get("model_version"), prediction_mode="REAL_MODEL",
                      prediction_timestamp=datetime.now(timezone.utc))
    db.add(row)
    db.commit()
    return {"transaction_id": transaction_id, "amount": resolved_amount, "transaction_type": resolved_type,
            "fraud_probability": probability, "risk_score": probability * 100,
            "threshold": threshold, "decision": decision, "model_name": row.model_name,
            "model_version": row.model_version, "prediction_mode": "REAL_MODEL",
            "timestamp": row.prediction_timestamp.isoformat()}
