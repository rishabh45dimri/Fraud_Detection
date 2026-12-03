from abc import ABC, abstractmethod
from typing import Any


class ModelAdapter(ABC):
    """Interface implemented by a concrete estimator adapter."""

    @abstractmethod
    def load(self) -> None: ...

    @abstractmethod
    def predict_probability(self, features: dict[str, Any]) -> float: ...

    @abstractmethod
    def status(self) -> dict: ...
