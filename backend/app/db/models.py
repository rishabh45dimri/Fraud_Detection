from sqlalchemy import Column, String, Float, DateTime, JSON, Integer, func
from app.db.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String(64), primary_key=True, index=True)
    amount = Column(Float, nullable=True)
    transaction_type = Column(String(40), nullable=True, index=True)
    features = Column(JSON, nullable=False, default=dict)
    fraud_probability = Column(Float, nullable=False)
    decision = Column(String(40), nullable=False, index=True)
    threshold = Column(Float, nullable=False)
    model_name = Column(String(120), nullable=True)
    model_version = Column(String(80), nullable=True)
    prediction_mode = Column(String(30), nullable=False, default="REAL_MODEL")
    prediction_timestamp = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)


class AppSetting(Base):
    __tablename__ = "app_settings"

    key = Column(String(80), primary_key=True)
    value = Column(JSON, nullable=False)


class ValidationPrediction(Base):
    __tablename__ = "validation_predictions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    actual_label = Column(Integer, nullable=False)
    fraud_probability = Column(Float, nullable=False)
    dataset_name = Column(String(40), nullable=False, default="validation")
