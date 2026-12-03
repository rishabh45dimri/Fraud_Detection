from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.metrics_service import dashboard_metrics

router = APIRouter(tags=["Dashboard"])

@router.get("/dashboard/metrics")
def get_dashboard_metrics(db: Session = Depends(get_db)):
    return dashboard_metrics(db)
