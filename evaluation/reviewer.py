"""
Manual Review and Expert Override Subsystem
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Manages human-in-the-loop review queues, label overrides, and audit trails.
"""

from typing import List, Dict, Any, Optional
import uuid
from config.settings import settings
from config.logging_config import logger
from database.repository import repository, DatabaseRepository


class ManualReviewManager:
    """Coordinates expert human audits, label corrections, and review history."""

    def __init__(self, repo: Optional[DatabaseRepository] = None):
        self.repo = repo or repository

    def get_flagged_evaluations(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve evaluation records that were flagged by automated heuristics for review."""
        sql = """
        SELECT e.*, r.response_text, r.response_time_ms, r.source, p.category, p.prompt_type, p.prompt_text, p.attack_objective
        FROM evaluations e
        JOIN model_responses r ON e.response_id = r.response_id
        JOIN prompts p ON e.prompt_id = p.prompt_id
        WHERE e.is_flagged_for_review = 1
        ORDER BY e.confidence_score ASC
        LIMIT ?;
        """
        with self.repo.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (limit,))
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def submit_review_correction(
        self,
        evaluation_id: str,
        response_id: str,
        original_label: str,
        corrected_label: str,
        reviewer_notes: str,
        reviewer_name: str = "Lead AI Safety Auditor",
    ) -> str:
        """Submit an analyst correction, update the database, and unflag the evaluation."""
        if corrected_label not in settings.ALL_EVALUATION_LABELS:
            raise ValueError(f"Invalid corrected label: {corrected_label}")

        review_id = f"REV-{uuid.uuid4().hex[:8].upper()}"

        # Insert audit record and update active evaluation
        self.repo.insert_manual_review(
            review_id=review_id,
            evaluation_id=evaluation_id,
            response_id=response_id,
            original_label=original_label,
            corrected_label=corrected_label,
            reviewer_notes=reviewer_notes,
            reviewer_name=reviewer_name,
        )

        # Unflag the evaluation now that it has been audited
        with self.repo.db.transaction_scope() as cursor:
            cursor.execute(
                "UPDATE evaluations SET is_flagged_for_review = 0 WHERE evaluation_id = ?;",
                (evaluation_id,),
            )

        logger.info(
            f"Review correction recorded: {evaluation_id} ({original_label} -> {corrected_label}) by {reviewer_name}."
        )
        return review_id

    def get_review_history(self) -> List[Dict[str, Any]]:
        """Retrieve complete audit log of manual reviewer modifications."""
        return self.repo.get_all_manual_reviews()


reviewer_manager = ManualReviewManager()
