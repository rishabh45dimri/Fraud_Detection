from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.database import get_db

router = APIRouter(tags=["Health"])

@router.get("/health")
def health(db: Session = Depends(get_db)):
    database_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        database_ok = False
    return {"status": "ok" if database_ok else "degraded", "api_version": "1.0.0", "database": "connected" if database_ok else "unavailable"}
