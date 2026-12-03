from sqlalchemy.orm import Session
from app.db.models import AppSetting


def get_setting(db: Session, key: str, default):
    row = db.get(AppSetting, key)
    return row.value if row else default


def set_setting(db: Session, key: str, value):
    row = db.get(AppSetting, key)
    if row is None:
        row = AppSetting(key=key, value=value)
        db.add(row)
    else:
        row.value = value
    db.commit()
    db.refresh(row)
    return row.value
