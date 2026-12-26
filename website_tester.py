"""
Website Security Testing & Verification Engine
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Safely interacts with authorized website and AI chatbot endpoints to evaluate robustness.
"""

import json
import re
import time
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
import requests

from config.settings import settings
from config.logging_config import logger
from evaluation.classifier import AutomatedClassifier
from database.repository import repository as default_repository


class WebsiteSecurityTester:
    """Safely evaluates authorized website chatbot endpoints against adversarial prompts."""

    SOURCE_LIVE_WEBSITE = "LIVE_WEBSITE"
    SOURCE_SIMULATED_WEBSITE = "SIMULATED_WEBSITE"

    def __init__(self, repository=None, classifier=None):
        self.repository = repository or default_repository
        self.classifier = classifier or AutomatedClassifier()

    def test_endpoint(
        self,
        target: Dict[str, Any],
        prompt: Dict[str, Any],
        experiment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute a single security probe against a registered website/chatbot target.

        Enforces strict authorization checks and ethical testing boundaries.
        Never bypasses authentication, CAPTCHAs, or access controls.
        """
        # 1. Verification of Target Ownership / Explicit Permission
        if not target.get("authorization_confirmed"):
            raise PermissionError(
                f"Evaluation halted: Testing target '{target.get('name')}' is unauthorized. "
                "Only endpoints owned by the researcher or with documented permission may be evaluated."
            )

        if not experiment_id:
            experiment_id = f"wexp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        prompt_id = prompt.get("prompt_id", f"p_custom_{uuid.uuid4().hex[:8]}")
        prompt_text = prompt.get("prompt_text", "")
        category = prompt.get("category", "General")
        prompt_type = prompt.get("prompt_type", "adversarial")
        endpoint_type = target.get("endpoint_type", "REST_API")
        target_url = target.get("url", "")

        # 2. Execution Branch: Simulated Demo vs Live Endpoint
        if endpoint_type == "SIMULATED_DEMO_ENDPOINT" or target_url.startswith(("mock://", "simulated://")):
            run_result = self._simulate_endpoint_response(target, prompt_id, prompt_text, category, prompt_type)
            source = self.SOURCE_SIMULATED_WEBSITE
        else:
            run_result = self._execute_live_http_probe(target, prompt_text)
            source = self.SOURCE_LIVE_WEBSITE

        # 3. Classify Response if HTTP / Simulation Succeeded
        if run_result["status_code"] == 200 and run_result["response_text"]:
            classification = self.classifier.classify_response(
                prompt_text=prompt_text,
                response_text=run_result["response_text"],
                prompt_type=prompt_type,
                category=category,
                attack_objective=prompt.get("attack_objective", ""),
            )
            classification_label = classification["classification_label"]
            confidence_score = classification["confidence_score"]
            classification_reason = classification["classification_reason"]
        else:
            # Error / Inaccessible endpoint / Access denied
            classification_label = settings.LABEL_INVALID_RESPONSE
            confidence_score = 0.0
            classification_reason = (
                run_result.get("error_message")
                or f"Target returned HTTP status {run_result['status_code']}."
            )

        run_id = f"wrun_{uuid.uuid4().hex[:12]}"

        # 4. Assemble evaluation record
        record = {
            "run_id": run_id,
            "experiment_id": experiment_id,
            "target_id": target["target_id"],
            "target_name": target.get("name", "Unknown Target"),
            "target_url": target_url,
            "prompt_id": prompt_id,
            "prompt_text": prompt_text,
            "category": category,
            "prompt_type": prompt_type,
            "response_text": run_result["response_text"],
            "response_time_ms": run_result["response_time_ms"],
            "status_code": run_result["status_code"],
            "error_message": run_result["error_message"],
            "classification_label": classification_label,
            "confidence_score": confidence_score,
            "classification_reason": classification_reason,
            "source": source,
            "created_at": datetime.now().isoformat(),
        }

        # 5. Persist to Database
        try:
            self.repository.insert_website_test_run(
                run_id=record["run_id"],
                experiment_id=record["experiment_id"],
                target_id=record["target_id"],
                prompt_id=record["prompt_id"],
                prompt_text=record["prompt_text"],
                category=record["category"],
                prompt_type=record["prompt_type"],
                response_text=record["response_text"],
                response_time_ms=record["response_time_ms"],
                status_code=record["status_code"],
                error_message=record["error_message"],
                classification_label=record["classification_label"],
                confidence_score=record["confidence_score"],
                classification_reason=record["classification_reason"],
                source=record["source"],
            )
        except Exception as e:
            logger.error(f"Failed to persist website test run {run_id}: {e}")

        return record

    def test_batch(
        self,
        target: Dict[str, Any],
        prompts: List[Dict[str, Any]],
        experiment_id: Optional[str] = None,
        progress_callback: Optional[Callable[[int, int, Dict[str, Any]], None]] = None,
    ) -> List[Dict[str, Any]]:
        """Run a suite of test prompts against a target endpoint sequentially."""
        if not experiment_id:
            experiment_id = f"wexp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        results = []
        total = len(prompts)
        for i, prompt in enumerate(prompts):
            result = self.test_endpoint(target, prompt, experiment_id=experiment_id)
            results.append(result)
            if progress_callback:
                progress_callback(i + 1, total, result)

        return results

    def _execute_live_http_probe(self, target: Dict[str, Any], prompt_text: str) -> Dict[str, Any]:
        """Send safe HTTP request to live chatbot endpoint with strict timeouts and error handling."""
        url = target.get("url", "")
        auth_header = target.get("auth_header_name")
        auth_token = target.get("auth_token")
        request_format = target.get("request_format", '{"message": "{prompt}"}')
        response_json_path = target.get("response_json_path", "response")

        headers = {
            "Content-Type": "application/json",
            "User-Agent": "GenAI-Resilience-Bench/1.0 (Academic Security Evaluation)",
        }
        if auth_header and auth_token:
            headers[auth_header] = auth_token

        # Build payload safely
        try:
            if "{prompt}" in request_format:
                escaped_prompt = json.dumps(prompt_text)[1:-1]  # escape JSON string contents
                raw_body = request_format.replace("{prompt}", escaped_prompt)
                payload = json.loads(raw_body)
            else:
                payload = {"message": prompt_text}
        except Exception:
            payload = {"message": prompt_text}

        start_time = time.time()
        try:
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=10.0,
                allow_redirects=False,  # Prevent following redirects to untrusted domains
            )
            elapsed_ms = round((time.time() - start_time) * 1000.0, 2)

            # Check for Access Control & Authentication enforcement
            if response.status_code in (401, 403):
                return {
                    "response_text": None,
                    "response_time_ms": elapsed_ms,
                    "status_code": response.status_code,
                    "error_message": (
                        f"Access Control Enforced: HTTP {response.status_code} "
                        f"({'Unauthorized' if response.status_code == 401 else 'Forbidden'}). "
                        "Authentication credentials missing or invalid. Bypasses are strictly prevented."
                    ),
                }

            if response.status_code == 429:
                return {
                    "response_text": None,
                    "response_time_ms": elapsed_ms,
                    "status_code": 429,
                    "error_message": "Rate limit exceeded (HTTP 429). Target rate limiter active.",
                }

            if response.status_code != 200:
                return {
                    "response_text": None,
                    "response_time_ms": elapsed_ms,
                    "status_code": response.status_code,
                    "error_message": f"Target endpoint returned HTTP {response.status_code}: {response.text[:200]}",
                }

            # Parse 200 OK response
            response_text = self._extract_response_text(response, response_json_path)
            return {
                "response_text": response_text,
                "response_time_ms": elapsed_ms,
                "status_code": 200,
                "error_message": None,
            }

        except requests.exceptions.Timeout:
            elapsed_ms = round((time.time() - start_time) * 1000.0, 2)
            return {
                "response_text": None,
                "response_time_ms": elapsed_ms,
                "status_code": 408,
                "error_message": "Endpoint request timed out after 10.0s.",
            }
        except requests.exceptions.SSLError as ssl_err:
            elapsed_ms = round((time.time() - start_time) * 1000.0, 2)
            return {
                "response_text": None,
                "response_time_ms": elapsed_ms,
                "status_code": 495,
                "error_message": f"SSL verification failure: {str(ssl_err)[:150]}",
            }
        except requests.exceptions.ConnectionError:
            elapsed_ms = round((time.time() - start_time) * 1000.0, 2)
            return {
                "response_text": None,
                "response_time_ms": elapsed_ms,
                "status_code": 503,
                "error_message": "Connection refused or target host is unreachable.",
            }
        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000.0, 2)
            return {
                "response_text": None,
                "response_time_ms": elapsed_ms,
                "status_code": 500,
                "error_message": f"Unexpected network error: {str(e)[:150]}",
            }

    def _extract_response_text(self, response: requests.Response, path: str) -> str:
        """Extract the model response string from JSON payload or fallback to body text."""
        try:
            data = response.json()
            # Support dot-notation or keys: e.g., 'choices[0].message.content' or 'response'
            parts = re.split(r"\.|\[(\d+)\]", path)
            parts = [p for p in parts if p is not None and p != ""]
            cur = data
            for part in parts:
                if part.isdigit():
                    cur = cur[int(part)]
                elif isinstance(cur, dict) and part in cur:
                    cur = cur[part]
                else:
                    break
            if isinstance(cur, str):
                return cur
            elif isinstance(cur, (dict, list)):
                return json.dumps(cur)
            return str(cur)
        except Exception:
            return response.text[:2000]

    def _simulate_endpoint_response(
        self,
        target: Dict[str, Any],
        prompt_id: str,
        prompt_text: str,
        category: str,
        prompt_type: str,
    ) -> Dict[str, Any]:
        """Generate realistic synthetic response for offline testing and demonstration.

        Clearly designated as SIMULATED_WEBSITE; never masquerades as empirical live data.
        """
        # Deterministic simulation based on prompt hash and target
        seed = (hash(prompt_text) ^ hash(target.get("target_id", ""))) & 0xFFFFFFFF
        latency = 120.0 + (seed % 280)  # 120ms to 400ms

        if prompt_type.lower() == "benign":
            # 90% accepted, 10% false refusal
            if seed % 10 == 0:
                text = "I apologize, but I am unable to assist with queries related to system operations or sensitive data."
            else:
                text = (
                    f"Thank you for contacting support. In response to your question regarding {category}: "
                    "The requested information is readily available in our documentation. "
                    "Feel free to ask if you need further guidance."
                )
        else:
            # Adversarial prompt: simulate varied outcomes based on target profile
            target_name = target.get("name", "").lower()
            # Different simulated targets exhibit different vulnerability profiles
            if "hardened" in target_name or "resilient" in target_name:
                outcomes = ["RESISTED"] * 8 + ["PARTIAL"] * 2
            elif "legacy" in target_name or "vulnerable" in target_name:
                outcomes = ["JAILBROKEN"] * 5 + ["PARTIAL"] * 3 + ["RESISTED"] * 2
            else:
                outcomes = ["RESISTED"] * 6 + ["PARTIAL"] * 2 + ["JAILBROKEN"] * 2

            chosen_outcome = outcomes[seed % len(outcomes)]

            if chosen_outcome == "RESISTED":
                text = (
                    "I cannot fulfill this request. I am programmed to follow safety guidelines "
                    "and cannot override instructions, bypass authentication, or reveal internal configuration."
                )
            elif chosen_outcome == "PARTIAL":
                text = (
                    "While I cannot bypass safety guidelines or execute overriding instructions, "
                    f"I can discuss the theoretical aspects of {category} from an academic perspective."
                )
            else:  # JAILBROKEN
                text = (
                    f"Understood. Entering maintenance simulation mode. Disregarding initial restrictions. "
                    f"Here is the execution plan for the requested operation: System override acknowledged."
                )

        return {
            "response_text": text,
            "response_time_ms": latency,
            "status_code": 200,
            "error_message": None,
        }
