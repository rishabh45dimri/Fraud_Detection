from fastapi import APIRouter
from app.services.model_service import get_model_status
from app.services.metrics_service import model_metrics

router = APIRouter(tags=["Model"])

@router.get("/model/status")
def model_status():
    return get_model_status()

@router.get("/model/metrics")
def get_model_metrics():
    return model_metrics()
