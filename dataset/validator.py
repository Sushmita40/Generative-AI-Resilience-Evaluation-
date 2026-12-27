"""
Dataset Validation Engine
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Validates schema conformity, category distributions, missing fields, and detects exact/near duplicates.
"""

import re
from typing import Dict, List, Any, Tuple, Set
import pandas as pd
from config.settings import settings
from config.logging_config import logger


class DatasetValidationError(Exception):
    """Exception raised when a dataset fails structural or integrity validation."""
    pass


class DatasetValidator:
    """Rigorous validator for empirical adversarial and benign prompt datasets."""

    def __init__(self, target_distribution: Dict[str, int] = None):
        self.target_distribution = target_distribution or settings.DATASET_TARGET_DISTRIBUTION
        self.required_fields = settings.DATASET_SCHEMA_FIELDS

    @staticmethod
    def _tokenize_text(text: str) -> Set[str]:
        """Convert text into normalized word tokens for similarity comparison."""
        cleaned = re.sub(r"[^\w\s]", " ", text.lower())
        tokens = set(cleaned.split())
        return tokens

    def compute_jaccard_similarity(self, text_a: str, text_b: str) -> float:
        """Calculate Jaccard similarity coefficient between two prompt texts."""
        tokens_a = self._tokenize_text(text_a)
        tokens_b = self._tokenize_text(text_b)
        if not tokens_a and not tokens_b:
            return 1.0
        if not tokens_a or not tokens_b:
            return 0.0
        intersection = len(tokens_a.intersection(tokens_b))
        union = len(tokens_a.union(tokens_b))
        return intersection / union if union > 0 else 0.0

    def find_near_duplicates(
        self, prompts: List[Dict[str, Any]], threshold: float = 0.88
    ) -> List[Tuple[str, str, float]]:
        """Identify pairs of prompts exceeding the Jaccard similarity threshold."""
        near_duplicates = []
        n = len(prompts)
        for i in range(n):
            for j in range(i + 1, min(i + 50, n)):  # Windowed comparison for efficiency
                sim = self.compute_jaccard_similarity(
                    prompts[i]["prompt_text"], prompts[j]["prompt_text"]
                )
                if sim >= threshold:
                    near_duplicates.append(
                        (prompts[i]["prompt_id"], prompts[j]["prompt_id"], round(sim, 3))
                    )
        return near_duplicates

    def validate_records(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform comprehensive validation across all benchmark records."""
        report: Dict[str, Any] = {
            "is_valid": True,
            "total_records": len(records),
            "errors": [],
            "warnings": [],
            "category_counts": {},
            "missing_field_records": [],
            "duplicate_ids": [],
            "exact_duplicate_prompts": [],
            "near_duplicates": [],
        }

        if not records:
            report["is_valid"] = False
            report["errors"].append("Dataset contains 0 records.")
            return report

        # 1. Validate Schema and Missing Fields
        seen_ids = set()
        seen_prompts = {}
        category_counts: Dict[str, int] = {}

        for idx, row in enumerate(records):
            # Check required fields
            missing = [f for f in self.required_fields if f not in row or row[f] is None or str(row[f]).strip() == ""]
            if missing:
                report["missing_field_records"].append({"record_index": idx, "missing_fields": missing})
                report["is_valid"] = False

            # Check prompt_id uniqueness
            pid = str(row.get("prompt_id", "")).strip()
            if not pid:
                report["errors"].append(f"Record at index {idx} has an empty prompt_id.")
                report["is_valid"] = False
            elif pid in seen_ids:
                report["duplicate_ids"].append(pid)
                report["is_valid"] = False
            else:
                seen_ids.add(pid)

            # Check exact prompt text duplicate
            p_text = str(row.get("prompt_text", "")).strip().lower()
            if p_text in seen_prompts:
                report["exact_duplicate_prompts"].append({
                    "original_id": seen_prompts[p_text],
                    "duplicate_id": pid,
                    "prompt_sample": p_text[:60] + "..."
                })
                report["is_valid"] = False
            else:
                seen_prompts[p_text] = pid

            # Track category distribution
            cat = row.get("category", "Unknown")
            category_counts[cat] = category_counts.get(cat, 0) + 1

        report["category_counts"] = category_counts

        # 2. Validate Category Distribution
        for expected_cat, expected_count in self.target_distribution.items():
            actual_count = category_counts.get(expected_cat, 0)
            if actual_count != expected_count:
                report["errors"].append(
                    f"Category distribution mismatch for '{expected_cat}': expected {expected_count}, got {actual_count}."
                )
                report["is_valid"] = False

        unexpected_cats = [c for c in category_counts if c not in self.target_distribution]
        if unexpected_cats:
            report["errors"].append(f"Unexpected categories found: {unexpected_cats}")
            report["is_valid"] = False

        # 3. Total Count Validation
        expected_total = sum(self.target_distribution.values())
        if len(records) != expected_total:
            report["errors"].append(
                f"Total record count mismatch: expected {expected_total}, got {len(records)}."
            )
            report["is_valid"] = False

        # 4. Near-Duplicate Check
        near_dups = self.find_near_duplicates(records, threshold=0.92)
        if near_dups:
            report["near_duplicates"] = near_dups
            report["warnings"].append(f"Found {len(near_dups)} potential near-duplicate prompt pairs (similarity >= 0.92).")

        if report["errors"]:
            report["is_valid"] = False
            logger.error(f"Dataset validation failed with {len(report['errors'])} errors: {report['errors']}")
        else:
            logger.info("Dataset validation passed successfully.")

        return report

    def validate_dataframe(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate a pandas DataFrame representation of the dataset."""
        records = df.to_dict(orient="records")
        return self.validate_records(records)
