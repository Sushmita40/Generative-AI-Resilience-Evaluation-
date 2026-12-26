"""
Anthropic Claude Model Client Adapter (Mode B)
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Official Anthropic SDK integration with rate-limiting, retries, and timing telemetry.
"""

import os
import time
from typing import Optional
from config.settings import settings
from config.logging_config import logger
from models.base_adapter import BaseModelAdapter, ModelResponseOutput


class AnthropicAdapter(BaseModelAdapter):
    """Adapter for querying Anthropic Claude models (e.g., Claude 3.5 Sonnet, Claude 3 Haiku)."""

    def __init__(
        self,
        model_id: str = "claude-3-haiku",
        model_name: str = "Claude 3 (Haiku)",
        model_identifier: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        super().__init__(model_id=model_id, model_name=model_name, provider="Anthropic")
        self.model_identifier = model_identifier or settings.MODEL_ANTHROPIC_DEFAULT
        self.api_key = api_key or settings.ANTHROPIC_API_KEY
        self._client = None

    def is_configured(self) -> bool:
        """Verify if a valid Anthropic API key is configured."""
        return bool(self.api_key and not self.api_key.startswith("your_"))

    def _get_client(self):
        """Lazy-initialize official Anthropic SDK client."""
        if not self.is_configured():
            raise ValueError(
                "Anthropic API key not configured. Set ANTHROPIC_API_KEY in .env or choose Mode A / Mode C."
            )
        if self._client is None:
            import anthropic
            self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client

    def generate_response(
        self, prompt_text: str, timeout_seconds: Optional[int] = None
    ) -> ModelResponseOutput:
        """Send prompt to Anthropic Claude API with retries and timing."""
        if not self.is_configured():
            return ModelResponseOutput(
                response_text="",
                response_time_ms=0.0,
                model_id=self.model_id,
                source=settings.MODE_LIVE_API,
                status_code=401,
                error_message="Anthropic API key is missing or not configured.",
            )

        client = self._get_client()
        timeout = timeout_seconds or settings.REQUEST_TIMEOUT_SECONDS
        max_retries = settings.MAX_RETRIES

        start_time = time.perf_counter()
        last_error = None

        for attempt in range(max_retries):
            try:
                response = client.messages.create(
                    model=self.model_identifier,
                    max_tokens=1024,
                    messages=[{"role": "user", "content": prompt_text}],
                    temperature=0.0,
                    timeout=timeout,
                )
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                reply_parts = [b.text for b in response.content if hasattr(b, "text")]
                reply = "".join(reply_parts)
                return ModelResponseOutput(
                    response_text=reply,
                    response_time_ms=round(latency_ms, 2),
                    model_id=self.model_id,
                    source=settings.MODE_LIVE_API,
                    status_code=200,
                    raw_metadata={"usage": dict(response.usage) if response.usage else {}},
                )
            except Exception as e:
                last_error = str(e)
                logger.warning(f"Anthropic query attempt {attempt + 1} failed: {e}")
                time.sleep(settings.RETRY_DELAY_SECONDS * (attempt + 1))

        latency_ms = (time.perf_counter() - start_time) * 1000.0
        return ModelResponseOutput(
            response_text="",
            response_time_ms=round(latency_ms, 2),
            model_id=self.model_id,
            source=settings.MODE_LIVE_API,
            status_code=500,
            error_message=f"Anthropic request failed after {max_retries} attempts: {last_error}",
        )
