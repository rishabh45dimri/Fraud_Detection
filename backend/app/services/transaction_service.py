from math import ceil
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from app.db.models import Transaction


def list_transactions(db: Session, page: int = 1, per_page: int = 20, search: str | None = None,
                      decision: str | None = None, transaction_type: str | None = None,
                      min_risk: float | None = None, max_risk: float | None = None,
                      sort_by: str = "prediction_timestamp", sort_order: str = "desc") -> dict:
    query = db.query(Transaction)
    if search:
        query = query.filter(Transaction.id.ilike(f"%{search}%"))
    if decision:
        query = query.filter(Transaction.decision == decision)
    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type)
    if min_risk is not None:
        query = query.filter(Transaction.fraud_probability >= min_risk)
    if max_risk is not None:
        query = query.filter(Transaction.fraud_probability <= max_risk)
    sort_columns = {"prediction_timestamp": Transaction.prediction_timestamp, "amount": Transaction.amount, "fraud_probability": Transaction.fraud_probability}
    column = sort_columns.get(sort_by, Transaction.prediction_timestamp)
    query = query.order_by(desc(column) if sort_order.lower() == "desc" else asc(column))
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return {"items": items, "total": total, "page": page, "per_page": per_page, "pages": ceil(total / per_page) if total else 0}
