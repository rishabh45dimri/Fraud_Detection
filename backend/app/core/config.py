import os
from pathlib import Path
from dotenv import load_dotenv

# Load backend/.env when started from the backend directory, while allowing real
# environment variables (e.g. Docker) to take precedence.
load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
APP_NAME = os.getenv("APP_NAME", "FraudShield AI API")
API_V1_PREFIX = os.getenv("API_V1_PREFIX", "/api/v1")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./fraudshield.db")
CORS_ORIGINS = [value.strip() for value in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if value.strip()]
DEFAULT_THRESHOLD = float(os.getenv("DEFAULT_THRESHOLD", "0.50"))
MODEL_ARTIFACT_PATH = Path(os.getenv("MODEL_ARTIFACT_PATH", "ml_artifacts/fraud_model.joblib"))
PREPROCESSOR_ARTIFACT_PATH = Path(os.getenv("PREPROCESSOR_ARTIFACT_PATH", "ml_artifacts/preprocessor.joblib"))
MODEL_METADATA_PATH = Path(os.getenv("MODEL_METADATA_PATH", "ml_artifacts/metadata.json"))
EVALUATION_METRICS_PATH = Path(os.getenv("EVALUATION_METRICS_PATH", "ml_artifacts/evaluation_metrics.json"))


def resolve_backend_path(path: Path) -> Path:
    """Resolve relative artifact paths against the backend directory."""
    return path if path.is_absolute() else (BASE_DIR / path).resolve()
