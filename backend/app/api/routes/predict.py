from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.transaction import TransactionInput
from app.schemas.prediction import PredictionResponse, BatchPredictionRequest, BatchPredictionResponse
from app.services.prediction_service import predict_and_store, ModelUnavailableError, FeatureValidationError

router = APIRouter(tags=["Prediction"])


def _predict(db: Session, payload: TransactionInput):
    try:
        result = predict_and_store(db, payload)
        return PredictionResponse(**result)
    except ModelUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except FeatureValidationError as exc:
        raise HTTPException(status_code=422, detail={"message": "Input does not match the configured model feature schema.", "errors": exc.args[0]})
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Prediction failed. Check backend logs for details.") from exc


@router.post("/predict", response_model=PredictionResponse)
def predict(payload: TransactionInput, db: Session = Depends(get_db)):
    return _predict(db, payload)


@router.post("/predict/batch", response_model=BatchPredictionResponse)
def predict_batch(payload: BatchPredictionRequest, db: Session = Depends(get_db)):
    # Validate availability and all feature payloads before writing any batch results.
    from app.ml.model_registry import model_registry
    from app.ml.feature_schema import validate_feature_payload
    status = model_registry.status()
    if not status["available"]:
        raise HTTPException(status_code=503, detail=status["status_message"])
    errors = []
    for index, item in enumerate(payload.transactions):
        item_errors = validate_feature_payload(item.features, status.get("feature_schema") or {})
        if item_errors:
            errors.append({"index": index, "errors": item_errors})
    if errors:
        raise HTTPException(status_code=422, detail={"message": "One or more rows failed feature validation; no predictions were stored.", "rows": errors})
    results = [_predict(db, item) for item in payload.transactions]
    return BatchPredictionResponse(results=results, count=len(results))
