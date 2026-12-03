from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.models import Transaction
from app.core.config import EVALUATION_METRICS_PATH, resolve_backend_path
import json


def dashboard_metrics(db: Session) -> dict:
    total = db.query(func.count(Transaction.id)).scalar() or 0
    flagged = db.query(func.count(Transaction.id)).filter(Transaction.decision == "FLAG_FOR_REVIEW").scalar() or 0
    allowed = db.query(func.count(Transaction.id)).filter(Transaction.decision == "ALLOW").scalar() or 0
    return {"total_transactions": total, "flagged_transactions": flagged,
            "predicted_allow_transactions": allowed,
            "flagged_percentage": (flagged / total * 100) if total else 0.0,
            "estimated_fraud_loss": None, "estimated_fraud_loss_prevented": None,
            "loss_metrics_note": "Actual fraud outcomes and realized losses are not recorded by this prototype. Flagged and allowed counts are model decisions, not verified ground truth."}


def model_metrics() -> dict:
    path = resolve_backend_path(EVALUATION_METRICS_PATH)
    if not path.is_file():
        return {"available": False, "message": "Model evaluation data is unavailable. Metrics will be displayed after the model evaluation pipeline is configured.", "metrics": None}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {"available": True, "message": "Loaded evaluation metrics from the configured evaluation artifact.", "metrics": data}
    except Exception as exc:
        return {"available": False, "message": f"Evaluation metrics could not be read ({type(exc).__name__}).", "metrics": None}
