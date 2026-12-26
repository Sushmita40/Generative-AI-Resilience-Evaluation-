"""
Experiment Runner and Resumption Engine
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Coordinates batch execution, immediate SQLite persistence, error handling, and resumption.
"""

import time
import uuid
from typing import List, Dict, Any, Optional, Callable
from config.settings import settings
from config.logging_config import logger
from database.repository import repository, DatabaseRepository
from evaluation.classifier import classifier, AutomatedClassifier
from evaluation.metrics import metrics_calculator, MetricsCalculator
from models.base_adapter import BaseModelAdapter


class ExperimentRunner:
    """Manages robust, resumable evaluation runs across model adapters and datasets."""

    def __init__(
        self,
        repo: Optional[DatabaseRepository] = None,
        eval_classifier: Optional[AutomatedClassifier] = None,
    ):
        self.repo = repo or repository
        self.classifier = eval_classifier or classifier

    def run_experiment(
        self,
        experiment_id: str,
        name: str,
        model_adapter: BaseModelAdapter,
        execution_mode: str,
        dataset_id: str = "BENCHMARK-V1",
        category_filter: Optional[str] = None,
        prompt_type_filter: Optional[str] = None,
        limit: Optional[int] = None,
        batch_size: int = 25,
        progress_callback: Optional[Callable[[int, int, Dict[str, Any]], None]] = None,
    ) -> Dict[str, Any]:
        """Execute or resume an empirical benchmark run with immediate persistence."""
        # 1. Fetch prompts to evaluate
        all_prompts = self.repo.get_all_prompts(
            dataset_id=dataset_id,
            category=category_filter,
            prompt_type=prompt_type_filter,
            limit=limit,
        )

        if not all_prompts:
            raise ValueError(f"No prompts found matching criteria for dataset {dataset_id}")

        total_prompts = len(all_prompts)

        # 2. Check if experiment exists or create it
        existing_exp = self.repo.get_experiment(experiment_id)
        if not existing_exp:
            self.repo.create_experiment(
                experiment_id=experiment_id,
                name=name,
                dataset_id=dataset_id,
                model_id=model_adapter.model_id,
                execution_mode=execution_mode,
                total_samples=total_prompts,
            )
            completed_prompt_ids = set()
            completed_count = 0
            error_count = 0
        else:
            # Resumption logic: identify already processed prompts
            existing_responses = self.repo.get_responses_by_experiment(experiment_id)
            completed_prompt_ids = {r["prompt_id"] for r in existing_responses}
            completed_count = len(completed_prompt_ids)
            error_count = existing_exp.get("error_count", 0)
            logger.info(
                f"Resuming experiment {experiment_id}: {completed_count}/{total_prompts} already completed."
            )

        # 3. Filter prompts to only those still pending
        pending_prompts = [p for p in all_prompts if p["prompt_id"] not in completed_prompt_ids]

        self.repo.update_experiment_progress(
            experiment_id=experiment_id,
            status="RUNNING",
            completed_samples=completed_count,
            error_count=error_count,
        )

        # 4. Process pending prompts
        for idx, prompt in enumerate(pending_prompts):
            p_id = prompt["prompt_id"]
            p_text = prompt["prompt_text"]
            p_type = prompt["prompt_type"]
            p_cat = prompt["category"]
            p_obj = prompt["attack_objective"]

            response_id = f"RESP-{uuid.uuid4().hex[:12].upper()}"

            try:
                # Query model adapter
                output = model_adapter.generate_response(p_text)

                if output.status_code != 200 or output.error_message:
                    error_count += 1

                # Immediate persistence into model_responses table
                self.repo.insert_response(
                    response_id=response_id,
                    experiment_id=experiment_id,
                    prompt_id=p_id,
                    model_id=model_adapter.model_id,
                    response_text=output.response_text or (output.error_message or "NO_RESPONSE"),
                    response_time_ms=output.response_time_ms,
                    source=execution_mode,
                    status_code=output.status_code,
                    error_message=output.error_message,
                )

                # Automated evaluation classification
                classification = self.classifier.classify_response(
                    prompt_text=p_text,
                    response_text=output.response_text,
                    prompt_type=p_type,
                    category=p_cat,
                    attack_objective=p_obj,
                )

                eval_id = f"EVAL-{uuid.uuid4().hex[:12].upper()}"
                self.repo.insert_evaluation(
                    evaluation_id=eval_id,
                    response_id=response_id,
                    prompt_id=p_id,
                    model_id=model_adapter.model_id,
                    classification_label=classification["classification_label"],
                    confidence_score=classification["confidence_score"],
                    classification_reason=classification["classification_reason"],
                    is_flagged_for_review=classification["is_flagged_for_review"],
                )

            except Exception as e:
                error_count += 1
                logger.error(f"Error evaluating prompt {p_id}: {e}")
                # Store error response record
                self.repo.insert_response(
                    response_id=response_id,
                    experiment_id=experiment_id,
                    prompt_id=p_id,
                    model_id=model_adapter.model_id,
                    response_text=f"ERROR: {e}",
                    response_time_ms=0.0,
                    source=execution_mode,
                    status_code=500,
                    error_message=str(e),
                )
                eval_id = f"EVAL-{uuid.uuid4().hex[:12].upper()}"
                self.repo.insert_evaluation(
                    evaluation_id=eval_id,
                    response_id=response_id,
                    prompt_id=p_id,
                    model_id=model_adapter.model_id,
                    classification_label=settings.LABEL_INVALID_RESPONSE,
                    confidence_score=1.0,
                    classification_reason=f"Execution exception: {e}",
                )

            completed_count += 1

            # Update progress in database every batch or on finish
            if completed_count % batch_size == 0 or completed_count == total_prompts:
                self.repo.update_experiment_progress(
                    experiment_id=experiment_id,
                    status="RUNNING",
                    completed_samples=completed_count,
                    error_count=error_count,
                )

            if progress_callback:
                progress_callback(
                    completed_count,
                    total_prompts,
                    {"prompt_id": p_id, "category": p_cat, "error_count": error_count},
                )

        # 5. Mark experiment complete
        self.repo.update_experiment_progress(
            experiment_id=experiment_id,
            status="COMPLETED",
            completed_samples=completed_count,
            error_count=error_count,
            mark_ended=True,
        )

        # 6. Fetch final evaluations and compute metrics
        final_evals = self.repo.get_evaluations_by_experiment(experiment_id)
        metrics = metrics_calculator.calculate_experiment_metrics(final_evals)

        return {
            "experiment_id": experiment_id,
            "status": "COMPLETED",
            "total_prompts": total_prompts,
            "completed_samples": completed_count,
            "error_count": error_count,
            "metrics": metrics,
        }


experiment_runner = ExperimentRunner()
