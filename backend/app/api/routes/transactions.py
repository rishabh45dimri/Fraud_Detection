import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import Transaction
from app.schemas.transaction import TransactionPage, TransactionOut
from app.services.transaction_service import list_transactions

router = APIRouter(tags=["Transactions"])


def serialize(row: Transaction) -> dict:
    timestamp = row.prediction_timestamp.isoformat() if row.prediction_timestamp else ""
    return {"id": row.id, "amount": row.amount, "transaction_type": row.transaction_type,
            "features": row.features or {}, "fraud_probability": row.fraud_probability,
            "decision": row.decision, "threshold": row.threshold, "model_name": row.model_name,
            "model_version": row.model_version, "prediction_mode": row.prediction_mode,
            "prediction_timestamp": timestamp}


@router.get("/transactions", response_model=TransactionPage)
def get_transactions(page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=200),
                     search: str | None = None, decision: str | None = None,
                     transaction_type: str | None = None, min_risk: float | None = Query(None, ge=0, le=1),
                     max_risk: float | None = Query(None, ge=0, le=1), sort_by: str = "prediction_timestamp",
                     sort_order: str = "desc", db: Session = Depends(get_db)):
    if min_risk is not None and max_risk is not None and min_risk > max_risk:
        raise HTTPException(status_code=422, detail="min_risk cannot be greater than max_risk")
    result = list_transactions(db, page, per_page, search, decision, transaction_type, min_risk, max_risk, sort_by, sort_order)
    result["items"] = [serialize(row) for row in result["items"]]
    return result


@router.get("/transactions/export.csv")
def export_transactions(db: Session = Depends(get_db)):
    rows = db.query(Transaction).order_by(Transaction.prediction_timestamp.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["transaction_id", "amount", "transaction_type", "fraud_probability", "decision", "threshold", "model_name", "model_version", "timestamp"])
    for row in rows:
        writer.writerow([row.id, row.amount, row.transaction_type, row.fraud_probability, row.decision, row.threshold, row.model_name, row.model_version, row.prediction_timestamp.isoformat() if row.prediction_timestamp else ""])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=fraudshield-transactions.csv"})


@router.get("/transactions/{transaction_id}", response_model=TransactionOut)
def get_transaction(transaction_id: str, db: Session = Depends(get_db)):
    row = db.get(Transaction, transaction_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return serialize(row)


@router.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: str, db: Session = Depends(get_db)):
    row = db.get(Transaction, transaction_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(row)
    db.commit()
    return {"deleted": True, "transaction_id": transaction_id}
