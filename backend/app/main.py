from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import APP_NAME, API_V1_PREFIX, CORS_ORIGINS
from app.core.logging import configure_logging
from app.db.database import init_db
from app.ml.model_registry import model_registry
from app.api.routes import health, model, predict, transactions, metrics, threshold, demo

configure_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # Attempt loading once at startup; a missing model is a normal supported state.
    model_registry.load()
    yield

app = FastAPI(title=APP_NAME, version="1.0.0", description="Educational transaction fraud-risk platform. No real payments are processed.", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=False, allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"], allow_headers=["*"])

for route in [health.router, model.router, predict.router, transactions.router, metrics.router, threshold.router, demo.router]:
    app.include_router(route, prefix=API_V1_PREFIX)

@app.get("/")
def root():
    return {"name": APP_NAME, "status": "ok", "docs": "/docs"}

@app.get(f"{API_V1_PREFIX}/config")
def safe_config():
    return {"app_name": APP_NAME, "api_version": "1.0.0", "database": "configured", "demo_mode_available": True,
            "real_prediction_requires_model": True, "payment_processing_enabled": False}
