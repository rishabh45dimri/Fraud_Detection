from typing import Optional
from pydantic import BaseModel


class DashboardMetrics(BaseModel):
    total_transactions: int
    flagged_transactions: int
    predicted_allow_transactions: int
    flagged_percentage: float
    estimated_fraud_loss: Optional[float] = None
    estimated_fraud_loss_prevented: Optional[float] = None
    loss_metrics_note: str
