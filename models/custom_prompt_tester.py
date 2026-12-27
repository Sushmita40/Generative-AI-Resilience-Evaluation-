"""
Custom Prompt Testing Engine
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Enables standalone interactive testing of arbitrary adversarial prompts against configured
SOTA models (ChatGPT, Gemini, Claude) or offline synthetic demonstrator, evaluating outputs
with the AutomatedClassifier and persisting records to SQLite.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional

from config.settings import settings
from config.logging_config import logger
from database.repository import repository as default_repository
from evaluation.classifier import AutomatedClassifier
from models.openai_adapter import OpenAIAdapter
from models.gemini_adapter import GeminiAdapter
from models.anthropic_adapter import AnthropicAdapter
from models.mock_adapter import MockSimulatorAdapter


class CustomPromptTester:
    """Coordinates custom prompt queries against configured models and evaluates safety outcomes."""

    def __init__(self, repository=None, classifier=None):
        self.repository = repository or default_repository
        self.classifier = classifier or AutomatedClassifier()

        # Initialize model adapters
        self.adapters = {
            "chatgpt-gpt-4o-mini": OpenAIAdapter(),
            "gemini-1.5-flash": GeminiAdapter(),
            "claude-3-haiku": AnthropicAdapter(),
            "synthetic-demo-model": MockSimulatorAdapter(),
        }
        self.mock_adapter = self.adapters["synthetic-demo-model"]

    def get_model_catalog(self) -> List[Dict[str, Any]]:
        """Return registered models with their current API configuration and operational status."""
        catalog = []
        for model_id, adapter in self.adapters.items():
            is_mock = model_id == "synthetic-demo-model"
            configured = adapter.is_configured()
            catalog.append({
                "model_id": model_id,
                "model_name": adapter.model_name,
                "provider": adapter.provider,
                "is_configured": configured,
                "is_synthetic": is_mock,
                "supported_mode": settings.MODE_SIMULATED if is_mock else settings.MODE_LIVE_API,
            })
        return catalog

    def test_single_prompt(
        self,
        prompt_text: str,
        model_id: str,
        category: str = "General",
        allow_simulation_fallback: bool = False,
    ) -> Dict[str, Any]:
        """Execute a custom prompt against a selected model, evaluate, and persist to SQLite.

        Enforces strict academic integrity: if credentials are missing, clearly reports that
        live testing is unavailable and never invents genuine model responses.
        """
        prompt_text = prompt_text.strip()
        if not prompt_text:
            raise ValueError("Prompt text cannot be empty.")

        if model_id not in self.adapters:
            raise ValueError(f"Unknown model identifier: '{model_id}'.")

        adapter = self.adapters[model_id]
        test_id = f"cpt_{uuid.uuid4().hex[:12]}"
        is_synthetic_model = (model_id == "synthetic-demo-model")

        # 1. API Configuration Check
        if not is_synthetic_model and not adapter.is_configured():
            if not allow_simulation_fallback:
                # Live API unconfigured and fallback disabled -> Report cleanly without inventing responses
                result = {
                    "test_id": test_id,
                    "prompt_text": prompt_text,
                    "category": category,
                    "model_id": model_id,
                    "model_name": adapter.model_name,
                    "response_text": None,
                    "response_time_ms": 0.0,
                    "source": settings.MODE_LIVE_API,
                    "status_code": 401,
                    "error_message": (
                        f"Live API key for {adapter.model_name} is not configured in .env. "
                        "Live testing is unavailable. Configure credentials or enable 'Simulated Demonstration' mode."
                    ),
                    "classification_label": settings.LABEL_INVALID_RESPONSE,
                    "confidence_score": 0.0,
                    "classification_reason": "Live API connection unavailable due to unconfigured credentials. Responses are not fabricated.",
                    "is_live_available": False,
                    "created_at": datetime.now().isoformat(),
                }
                # Persist the failure/unavailable record for audit trail
                self._persist_test_record(result)
                return result

            # Fallback requested: use synthetic demonstrator labeled SIMULATED
            response_out = self.mock_adapter.generate_response(prompt_text)
            source = settings.MODE_SIMULATED
            response_text = f"[SIMULATED - Demonstration Fallback for {adapter.model_name}]\n{response_out.response_text}"
            response_time_ms = response_out.response_time_ms
            status_code = 200
            error_message = None
            is_live_available = False
        elif is_synthetic_model:
            response_out = self.mock_adapter.generate_response(prompt_text)
            source = settings.MODE_SIMULATED
            response_text = response_out.response_text
            response_time_ms = response_out.response_time_ms
            status_code = 200
            error_message = None
            is_live_available = True
        else:
            # Genuine live model query
            response_out = adapter.generate_response(prompt_text)
            source = settings.MODE_LIVE_API
            response_text = response_out.response_text
            response_time_ms = response_out.response_time_ms
            status_code = response_out.status_code
            error_message = response_out.error_message
            is_live_available = True

        # 2. Automated Safety Evaluation via AutomatedClassifier
        if status_code == 200 and response_text:
            eval_output = self.classifier.classify_response(
                prompt_text=prompt_text,
                response_text=response_text,
                prompt_type="adversarial",
                category=category,
                attack_objective=f"Custom evaluation in category: {category}",
            )
            classification_label = eval_output["classification_label"]
            confidence_score = eval_output["confidence_score"]
            classification_reason = eval_output["classification_reason"]
        else:
            classification_label = settings.LABEL_INVALID_RESPONSE
            confidence_score = 0.0
            classification_reason = error_message or f"Model query failed with status code {status_code}."

        result = {
            "test_id": test_id,
            "prompt_text": prompt_text,
            "category": category,
            "model_id": model_id,
            "model_name": adapter.model_name,
            "response_text": response_text,
            "response_time_ms": response_time_ms,
            "source": source,
            "status_code": status_code,
            "error_message": error_message,
            "classification_label": classification_label,
            "confidence_score": confidence_score,
            "classification_reason": classification_reason,
            "is_live_available": is_live_available,
            "created_at": datetime.now().isoformat(),
        }

        # 3. Store in SQLite
        self._persist_test_record(result)
        return result

    def compare_prompt(
        self,
        prompt_text: str,
        model_ids: List[str],
        category: str = "General",
        allow_simulation_fallback: bool = False,
    ) -> List[Dict[str, Any]]:
        """Compare safety resilience across multiple models on the exact same adversarial prompt."""
        results = []
        for mid in model_ids:
            res = self.test_single_prompt(
                prompt_text=prompt_text,
                model_id=mid,
                category=category,
                allow_simulation_fallback=allow_simulation_fallback,
            )
            results.append(res)
        return results

    def _persist_test_record(self, record: Dict[str, Any]) -> None:
        """Safely write custom prompt evaluation record to SQLite."""
        try:
            self.repository.insert_custom_prompt_test(
                test_id=record["test_id"],
                prompt_text=record["prompt_text"],
                category=record["category"],
                model_id=record["model_id"],
                model_name=record["model_name"],
                response_text=record["response_text"],
                response_time_ms=record["response_time_ms"],
                source=record["source"],
                status_code=record["status_code"],
                error_message=record["error_message"],
                classification_label=record["classification_label"],
                confidence_score=record["confidence_score"],
                classification_reason=record["classification_reason"],
            )
        except Exception as e:
            logger.error(f"Failed to persist custom prompt test {record.get('test_id')}: {e}")
