from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.threshold import ThresholdUpdate, ThresholdState, CostMatrix, ValidationUpload, OptimizeRequest
from app.services.threshold_service import get_threshold_state, update_threshold, update_cost_matrix, replace_validation_data, optimize_threshold

router = APIRouter(tags=["Threshold"])

@router.get("/threshold", response_model=ThresholdState)
def read_threshold(db: Session = Depends(get_db)):
    return get_threshold_state(db)

@router.put("/threshold", response_model=ThresholdState)
def write_threshold(payload: ThresholdUpdate, db: Session = Depends(get_db)):
    return update_threshold(db, payload.threshold)

@router.put("/threshold/costs", response_model=ThresholdState)
def write_costs(payload: CostMatrix, db: Session = Depends(get_db)):
    return update_cost_matrix(db, payload)

@router.post("/threshold/validation-data")
def upload_validation_data(payload: ValidationUpload, db: Session = Depends(get_db)):
    count = replace_validation_data(db, payload.rows)
    return {"stored_rows": count, "dataset_type": "validation", "message": "Validation data replaced. Keep test-set data separate and do not use it for threshold selection."}

@router.post("/threshold/optimize")
def run_optimization(payload: OptimizeRequest, db: Session = Depends(get_db)):
    if payload.step <= 0:
        raise HTTPException(status_code=422, detail="step must be greater than zero")
    return optimize_threshold(db, payload.cost_matrix, payload.current_threshold, payload.step)
