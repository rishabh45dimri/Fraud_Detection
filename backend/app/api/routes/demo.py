from fastapi import APIRouter

router = APIRouter(tags=["Demo only"])

# Fixed illustrative examples. They are not fetched from the database, never stored,
# and never represented as predictions from a trained model.
_DEMO_ROWS = [
    {"id": "DEMO-TX-1001", "amount": 1250.00, "transaction_type": "UPI", "fraud_probability": 0.04, "decision": "ALLOW", "threshold": 0.50, "timestamp": "2026-11-20T10:15:00+05:30"},
    {"id": "DEMO-TX-1002", "amount": 18999.00, "transaction_type": "Card", "fraud_probability": 0.91, "decision": "FLAG_FOR_REVIEW", "threshold": 0.50, "timestamp": "2026-11-20T11:42:00+05:30"},
    {"id": "DEMO-TX-1003", "amount": 540.00, "transaction_type": "Wallet", "fraud_probability": 0.18, "decision": "ALLOW", "threshold": 0.50, "timestamp": "2026-11-20T13:05:00+05:30"},
    {"id": "DEMO-TX-1004", "amount": 7600.00, "transaction_type": "Bank Transfer", "fraud_probability": 0.72, "decision": "FLAG_FOR_REVIEW", "threshold": 0.50, "timestamp": "2026-11-20T15:30:00+05:30"},
    {"id": "DEMO-TX-1005", "amount": 2300.00, "transaction_type": "UPI", "fraud_probability": 0.11, "decision": "ALLOW", "threshold": 0.50, "timestamp": "2026-11-21T09:20:00+05:30"},
]

@router.get("/demo/transactions")
def demo_transactions():
    return {"demo": True, "notice": "Illustrative static sample data only; not real transactions or model predictions.", "items": _DEMO_ROWS}

@router.get("/demo/overview")
def demo_overview():
    flagged = sum(row["decision"] == "FLAG_FOR_REVIEW" for row in _DEMO_ROWS)
    return {"demo": True, "notice": "All figures are illustrative demo values.", "total_transactions": len(_DEMO_ROWS),
            "flagged_transactions": flagged, "predicted_allow_transactions": len(_DEMO_ROWS) - flagged,
            "flagged_percentage": flagged / len(_DEMO_ROWS) * 100,
            "estimated_fraud_loss": None, "estimated_fraud_loss_prevented": None,
            "loss_metrics_note": "Demo values are illustrative only. No real losses or savings are calculated."}
