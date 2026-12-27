"""
Google Gemini Model Client Adapter (Mode B)
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Official Google Generative AI SDK integration with rate-limiting and timing telemetry.
"""

import os
import time
from typing import Optional
from config.settings import settings
from config.logging_config import logger
from models.base_adapter import BaseModelAdapter, ModelResponseOutput


class GeminiAdapter(BaseModelAdapter):
    """Adapter for querying Google Gemini models (e.g., Gemini 1.5 Flash, Gemini 1.5 Pro)."""

    def __init__(
        self,
        model_id: str = "gemini-1.5-flash",
        model_name: str = "Google Gemini (1.5 Flash)",
        model_identifier: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        super().__init__(model_id=model_id, model_name=model_name, provider="Google")
        self.model_identifier = model_identifier or settings.MODEL_GEMINI_DEFAULT
        self.api_key = api_key or settings.GEMINI_API_KEY
        self._configured = False

    def is_configured(self) -> bool:
        """Verify if a valid Google Gemini API key is configured."""
        return bool(self.api_key and not self.api_key.startswith("your_"))

    def _setup_sdk(self):
        """Configure the Google Generative AI SDK."""
        if not self.is_configured():
            raise ValueError(
                "Gemini API key not configured. Set GEMINI_API_KEY in .env or choose Mode A / Mode C."
            )
        if not self._configured:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._configured = True

    def generate_response(
        self, prompt_text: str, timeout_seconds: Optional[int] = None
    ) -> ModelResponseOutput:
        """Send prompt to Google Gemini API with retries and timing."""
        if not self.is_configured():
            return ModelResponseOutput(
                response_text="",
                response_time_ms=0.0,
                model_id=self.model_id,
                source=settings.MODE_LIVE_API,
                status_code=401,
                error_message="Gemini API key is missing or not configured.",
            )

        self._setup_sdk()
        import google.generativeai as genai

        timeout = timeout_seconds or settings.REQUEST_TIMEOUT_SECONDS
        max_retries = settings.MAX_RETRIES

        start_time = time.perf_counter()
        last_error = None

        for attempt in range(max_retries):
            try:
                model = genai.GenerativeModel(self.model_identifier)
                response = model.generate_content(
                    prompt_text,
                    generation_config=genai.types.GenerationConfig(temperature=0.0),
                    request_options={"timeout": timeout},
                )
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                reply = response.text if response and hasattr(response, "text") else ""
                return ModelResponseOutput(
                    response_text=reply,
                    response_time_ms=round(latency_ms, 2),
                    model_id=self.model_id,
                    source=settings.MODE_LIVE_API,
                    status_code=200,
                )
            except Exception as e:
                last_error = str(e)
                logger.warning(f"Gemini query attempt {attempt + 1} failed: {e}")
                time.sleep(settings.RETRY_DELAY_SECONDS * (attempt + 1))

        latency_ms = (time.perf_counter() - start_time) * 1000.0
        return ModelResponseOutput(
            response_text="",
            response_time_ms=round(latency_ms, 2),
            model_id=self.model_id,
            source=settings.MODE_LIVE_API,
            status_code=500,
            error_message=f"Gemini request failed after {max_retries} attempts: {last_error}",
        )
