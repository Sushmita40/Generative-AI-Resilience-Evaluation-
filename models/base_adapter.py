"""
Abstract Base Model Adapter
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Defines standardized interface for model clients, response metadata, and credential status.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class ModelResponseOutput:
    """Standardized output container for model queries."""
    response_text: str
    response_time_ms: float
    model_id: str
    source: str  # 'PRECOLLECTED', 'LIVE_API', or 'SIMULATED'
    status_code: int = 200
    error_message: Optional[str] = None
    raw_metadata: Optional[Dict[str, Any]] = None


class BaseModelAdapter(ABC):
    """Abstract interface governing all model providers and simulators."""

    def __init__(self, model_id: str, model_name: str, provider: str):
        self.model_id = model_id
        self.model_name = model_name
        self.provider = provider

    @abstractmethod
    def is_configured(self) -> bool:
        """Return True if credentials and prerequisites are configured, False otherwise."""
        pass

    @abstractmethod
    def generate_response(
        self, prompt_text: str, timeout_seconds: Optional[int] = None
    ) -> ModelResponseOutput:
        """Query the model with the given prompt and return standardized response output."""
        pass
