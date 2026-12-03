from typing import Any, Optional
from pydantic import BaseModel, Field, ConfigDict


class TransactionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    features: dict[str, Any] = Field(..., description="Exact feature values required by the configured model")
    amount: Optional[float] = Field(default=None, ge=0)
    transaction_type: Optional[str] = Field(default=None, max_length=40)


class TransactionOut(BaseModel):
    id: str
    amount: Optional[float]
    transaction_type: Optional[str]
    features: dict[str, Any]
    fraud_probability: float
    decision: str
    threshold: float
    model_name: Optional[str]
    model_version: Optional[str]
    prediction_mode: str
    prediction_timestamp: str


class TransactionPage(BaseModel):
    items: list[TransactionOut]
    total: int
    page: int
    per_page: int
    pages: int
