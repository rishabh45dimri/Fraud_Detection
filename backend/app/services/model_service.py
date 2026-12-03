from app.ml.model_registry import model_registry


def get_model_status() -> dict:
    return model_registry.status()
