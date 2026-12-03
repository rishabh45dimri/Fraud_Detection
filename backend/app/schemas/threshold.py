from typing import Literal
from pydantic import BaseModel, Field


class CostMatrix(BaseModel):
    cost_fn: float = Field(default=1000, ge=0)
    cost_fp: float = Field(default=20, ge=0)
    cost_tp: float = Field(default=0, ge=0)
    cost_tn: float = Field(default=0, ge=0)


class ThresholdUpdate(BaseModel):
    threshold: float = Field(..., ge=0, le=1)


class ThresholdState(BaseModel):
    threshold: float
    cost_matrix: CostMatrix


class ValidationRow(BaseModel):
    actual_label: int = Field(..., ge=0, le=1)
    fraud_probability: float = Field(..., ge=0, le=1)


class ValidationUpload(BaseModel):
    dataset_type: Literal["validation"] = "validation"
    rows: list[ValidationRow] = Field(..., min_length=1, max_length=1_000_000)


class OptimizeRequest(BaseModel):
    cost_matrix: CostMatrix
    current_threshold: float | None = Field(default=None, ge=0, le=1)
    step: float = Field(default=0.01, gt=0, le=0.1)
