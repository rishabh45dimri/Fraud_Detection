import json
import logging
from pathlib import Path
from typing import Any
import joblib
import pandas as pd
from app.core.config import MODEL_ARTIFACT_PATH, PREPROCESSOR_ARTIFACT_PATH, MODEL_METADATA_PATH, resolve_backend_path
from app.ml.feature_schema import feature_order

logger = logging.getLogger(__name__)


class SklearnModelAdapter:
    """Loads a user-supplied sklearn-compatible estimator; never fabricates one."""

    def __init__(self):
        self.model = None
        self.preprocessor = None
        self.metadata: dict[str, Any] = {}
        self.error: str | None = None
        self.model_path = resolve_backend_path(MODEL_ARTIFACT_PATH)
        self.preprocessor_path = resolve_backend_path(PREPROCESSOR_ARTIFACT_PATH)
        self.metadata_path = resolve_backend_path(MODEL_METADATA_PATH)

    def load(self) -> None:
        self.model = None
        self.preprocessor = None
        self.error = None
        required = [self.model_path, self.metadata_path]
        missing = [str(path.name) for path in required if not path.is_file()]
        if missing:
            self.error = "Missing required model artifact(s): " + ", ".join(missing)
            return
        try:
            metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            schema = metadata.get("feature_schema")
            if not isinstance(schema, dict) or not schema.get("features"):
                raise ValueError("metadata.json must define feature_schema.features.")
            pipeline = joblib.load(self.model_path)
            if not hasattr(pipeline, "predict_proba"):
                raise ValueError("The loaded estimator must implement predict_proba().")
            self.preprocessor = pipeline.named_steps["preprocessor"] if "preprocessor" in pipeline.named_steps else None
            self.model = pipeline.named_steps["classifier"]
            self.metadata = metadata
        except Exception as exc:  # fail closed; the API remains available
            logger.exception("Could not load model artifacts")
            self.error = f"Model artifacts could not be loaded: {type(exc).__name__}: {exc}"
            self.model = None
            self.preprocessor = None

    @property
    def available(self) -> bool:
        return self.model is not None

    def status(self) -> dict:
        schema = self.metadata.get("feature_schema") if self.available else None
        return {
            "available": self.available,
            "loaded": self.available,
            "model_name": self.metadata.get("model_name") if self.available else None,
            "model_version": self.metadata.get("model_version") if self.available else None,
            "model_type": self.metadata.get("model_type", "scikit-learn compatible") if self.available else None,
            "feature_schema": schema,
            "prediction_mode": "REAL_MODEL" if self.available else "UNAVAILABLE",
            "status_message": "Model loaded and ready." if self.available else "ML model is not configured. Predictions are unavailable until the trained model and required preprocessing artifacts are integrated.",
            "load_error": "Model artifacts could not be loaded. Check backend logs for details." if self.error else None,
        }

    def predict_probability(self, features: dict[str, Any]) -> float:
        if not self.available:
            raise RuntimeError("No trained model is loaded.")
        schema = self.metadata["feature_schema"]
        order = feature_order(schema)
        defaults = {item["name"]: item.get("default_value") for item in schema.get("features", [])}
        frame = pd.DataFrame([[features.get(name, defaults.get(name)) for name in order]], columns=order)
        transformed = self.preprocessor.transform(frame) if self.preprocessor is not None else frame
        probabilities = self.model.predict_proba(transformed)
        classes = list(getattr(self.model, "classes_", [0, 1]))
        positive_index = classes.index(1) if 1 in classes else -1
        probability = float(probabilities[0][positive_index])
        if not 0 <= probability <= 1:
            raise ValueError("Model returned a probability outside [0, 1].")
        return probability


model_registry = SklearnModelAdapter()
