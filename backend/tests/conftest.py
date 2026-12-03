import os
import tempfile
import sys
from pathlib import Path

# Ensure the backend package is importable when pytest is launched from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Use an isolated SQLite file for the test process.
_TEST_DB = Path(tempfile.gettempdir()) / "fraudshield_test_suite.db"
if _TEST_DB.exists():
    _TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB.as_posix()}"
os.environ["MODEL_ARTIFACT_PATH"] = "ml_artifacts/definitely_missing_test_model.joblib"
os.environ["MODEL_METADATA_PATH"] = "ml_artifacts/definitely_missing_test_metadata.json"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import Base, engine

@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
