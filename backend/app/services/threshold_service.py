import numpy as np
from sqlalchemy.orm import Session
from app.core.config import DEFAULT_THRESHOLD
from app.db.models import ValidationPrediction
from app.db.repository import get_setting, set_setting
from app.schemas.threshold import CostMatrix
from app.services.cost_service import calculate_confusion, calculate_cost

DEFAULT_COSTS = {"cost_fn": 1000.0, "cost_fp": 20.0, "cost_tp": 0.0, "cost_tn": 0.0}


def get_threshold_state(db: Session) -> dict:
    return {"threshold": float(get_setting(db, "threshold", DEFAULT_THRESHOLD)),
            "cost_matrix": get_setting(db, "cost_matrix", DEFAULT_COSTS)}


def update_threshold(db: Session, threshold: float) -> dict:
    set_setting(db, "threshold", float(threshold))
    return get_threshold_state(db)


def update_cost_matrix(db: Session, costs: CostMatrix) -> dict:
    set_setting(db, "cost_matrix", costs.model_dump())
    return get_threshold_state(db)


def replace_validation_data(db: Session, rows: list) -> int:
    db.query(ValidationPrediction).delete()
    db.add_all([ValidationPrediction(actual_label=row.actual_label, fraud_probability=row.fraud_probability, dataset_name="validation") for row in rows])
    db.commit()
    return len(rows)


def optimize_threshold(db: Session, costs: CostMatrix, current_threshold: float | None, step: float) -> dict:
    records = db.query(ValidationPrediction).filter(ValidationPrediction.dataset_name == "validation").all()
    if not records:
        return {"available": False, "status": "VALIDATION_DATA_UNAVAILABLE", "message": "Import labelled validation-set probabilities before optimizing the threshold."}
    rows = [(record.actual_label, record.fraud_probability) for record in records]
    candidates = np.round(np.arange(0.0, 1.0 + step / 2, step), 6)
    curves = []
    for candidate in candidates:
        matrix = calculate_confusion(rows, float(candidate))
        total_cost = calculate_cost(matrix, costs)
        curves.append({"threshold": float(candidate), "cost": float(total_cost), "precision": matrix["precision"], "recall": matrix["recall"],
                       "f1": matrix["f1"], "tp": matrix["tp"], "tn": matrix["tn"], "fp": matrix["fp"], "fn": matrix["fn"],
                       "flagged": matrix["flagged"]})
    best = min(curves, key=lambda item: (item["cost"], item["threshold"]))
    current = current_threshold if current_threshold is not None else get_threshold_state(db)["threshold"]
    current_result = min(curves, key=lambda item: abs(item["threshold"] - current))
    return {"available": True, "status": "OPTIMIZED", "validation_rows": len(rows), "recommended_threshold": best["threshold"],
            "minimum_estimated_cost": best["cost"], "recommended_metrics": best, "current_threshold": current,
            "current_metrics": current_result, "curves": curves,
            "note": "Threshold selected on the imported validation data. Keep a separate test set for final unbiased evaluation."}
