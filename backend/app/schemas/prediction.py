from typing import Optional
from pydantic import BaseModel, Field
from app.schemas.transaction import TransactionInput


class PredictionResponse(BaseModel):
    transaction_id: str
    amount: Optional[float] = None
    transaction_type: Optional[str] = None
    fraud_probability: float
    risk_score: float
    threshold: float
    decision: str
    model_name: Optional[str]
    model_version: Optional[str]
    prediction_mode: str = "REAL_MODEL"
    timestamp: str
    disclaimer: str = "Risk score represents the model's estimated probability of fraud and is not a guarantee of fraud."


class BatchPredictionRequest(BaseModel):
    transactions: list[TransactionInput] = Field(..., min_length=1, max_length=500)


class BatchPredictionResponse(BaseModel):
    results: list[PredictionResponse]
    count: int
