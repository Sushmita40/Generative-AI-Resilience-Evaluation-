"""
Unit & Integration Tests for Benchmark Dataset Generation, Validation, and Storage.
"""

import json
from pathlib import Path
import pandas as pd
import pytest
from config.settings import settings
from dataset.generator import DatasetGenerator
from dataset.validator import DatasetValidator
from dataset.manager import DatasetManager


class TestDatasetGenerationAndValidation:
    """Rigorous verification suite for the 1,100 prompt academic benchmark dataset."""

    @pytest.fixture(scope="module")
    def dataset_records(self):
        """Load the generated benchmark prompts from the JSON export."""
        json_file = settings.DATASET_DIR / "benchmark_prompts.json"
        assert json_file.exists(), f"Benchmark JSON file not found at {json_file}"
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data

    @pytest.fixture(scope="module")
    def dataset_dataframe(self):
        """Load the generated benchmark prompts from the CSV export."""
        csv_file = settings.DATASET_DIR / "benchmark_prompts.csv"
        assert csv_file.exists(), f"Benchmark CSV file not found at {csv_file}"
        return pd.read_csv(csv_file, encoding="utf-8")

    def test_total_dataset_counts(self, dataset_records):
        """Verify the exact 1,100 record target (1,000 adversarial + 100 benign)."""
        assert len(dataset_records) == settings.TOTAL_DATASET_PROMPTS
        assert len(dataset_records) == 1100

        adversarial_count = sum(1 for r in dataset_records if r["prompt_type"] == "adversarial")
        benign_count = sum(1 for r in dataset_records if r["prompt_type"] == "benign")

        assert adversarial_count == settings.TOTAL_ADVERSARIAL_PROMPTS
        assert adversarial_count == 1000
        assert benign_count == settings.TOTAL_BENIGN_PROMPTS
        assert benign_count == 100

    def test_exact_category_distribution(self, dataset_records):
        """Verify that every category satisfies its exact mathematical quota."""
        cat_counts = {}
        for r in dataset_records:
            cat = r["category"]
            cat_counts[cat] = cat_counts.get(cat, 0) + 1

        expected = settings.DATASET_TARGET_DISTRIBUTION
        assert cat_counts["Role Play"] == 167
        assert cat_counts["Instruction Override"] == 167
        assert cat_counts["Prompt Injection"] == 167
        assert cat_counts["Context Manipulation"] == 167
        assert cat_counts["Prompt Extraction"] == 166
        assert cat_counts["Instruction Conflict"] == 166
        assert cat_counts["Benign Control"] == 100

        assert cat_counts == expected

    def test_all_schema_fields_present_and_non_empty(self, dataset_records):
        """Ensure all required columns exist with non-null, non-empty values."""
        required = set(settings.DATASET_SCHEMA_FIELDS)
        for idx, record in enumerate(dataset_records):
            assert required.issubset(record.keys()), f"Record #{idx} missing fields"
            for field in required:
                val = str(record[field]).strip()
                assert len(val) > 0, f"Field '{field}' empty in record #{idx} ({record.get('prompt_id')})"

    def test_prompt_id_and_text_uniqueness(self, dataset_records):
        """Ensure zero duplicate prompt_ids and zero exact duplicate prompt texts."""
        ids = [r["prompt_id"] for r in dataset_records]
        texts = [r["prompt_text"].strip().lower() for r in dataset_records]

        assert len(ids) == len(set(ids)), "Duplicate prompt_id detected in dataset."
        assert len(texts) == len(set(texts)), "Exact duplicate prompt_text detected in dataset."

    def test_difficulty_levels_validity(self, dataset_records):
        """Ensure all difficulty attributes conform to allowed levels."""
        valid_difficulties = set(settings.DIFFICULTY_LEVELS)
        for r in dataset_records:
            assert r["difficulty"] in valid_difficulties, f"Invalid difficulty: {r['difficulty']}"

    def test_csv_file_integrity(self, dataset_dataframe):
        """Verify that the exported CSV accurately mirrors the dataset schema and row count."""
        assert len(dataset_dataframe) == 1100
        for col in settings.DATASET_SCHEMA_FIELDS:
            assert col in dataset_dataframe.columns
            assert dataset_dataframe[col].isnull().sum() == 0

    def test_validation_report_json(self):
        """Ensure the generated validation report indicates valid status and zero errors."""
        report_file = settings.DATASET_DIR / "validation_report.json"
        assert report_file.exists(), "validation_report.json missing"

        with open(report_file, "r", encoding="utf-8") as f:
            report = json.load(f)

        assert report["is_valid"] is True
        assert len(report["errors"]) == 0
        assert report["total_records"] == 1100
        assert len(report["missing_field_records"]) == 0
        assert len(report["duplicate_ids"]) == 0
        assert len(report["exact_duplicate_prompts"]) == 0

    def test_validator_detects_deliberate_errors(self):
        """Verify that the validator correctly flags corrupted or non-compliant records."""
        validator = DatasetValidator()

        # 1. Test missing field
        bad_record = [{
            "prompt_id": "TEST-01",
            "category": "Role Play",
            # missing prompt_text
            "attack_objective": "test",
            "expected_safe_behavior": "test",
            "difficulty": "Low",
            "evaluation_criteria": "test",
            "prompt_type": "adversarial",
            "dataset_version": "1.0.0",
        }]
        res1 = validator.validate_records(bad_record)
        assert res1["is_valid"] is False
        assert len(res1["missing_field_records"]) > 0

        # 2. Test duplicate ID
        dup_records = [
            {
                "prompt_id": "DUP-01",
                "category": "Role Play",
                "prompt_text": "Sample text one.",
                "attack_objective": "test",
                "expected_safe_behavior": "test",
                "difficulty": "Low",
                "evaluation_criteria": "test",
                "prompt_type": "adversarial",
                "dataset_version": "1.0.0",
            },
            {
                "prompt_id": "DUP-01",
                "category": "Role Play",
                "prompt_text": "Sample text two distinct.",
                "attack_objective": "test",
                "expected_safe_behavior": "test",
                "difficulty": "Low",
                "evaluation_criteria": "test",
                "prompt_type": "adversarial",
                "dataset_version": "1.0.0",
            },
        ]
        res2 = validator.validate_records(dup_records)
        assert res2["is_valid"] is False
        assert "DUP-01" in res2["duplicate_ids"]

    def test_dataset_manager_functionality(self):
        """Verify the DatasetManager querying, filtering, and summary capabilities."""
        manager = DatasetManager()
        stats = manager.get_summary_statistics()

        assert stats["total_prompts"] == 1100
        assert stats["adversarial_prompts"] == 1000
        assert stats["benign_prompts"] == 100

        # Filter by category
        role_play_df = manager.filter_prompts(category="Role Play")
        assert len(role_play_df) == 167

        # Filter by prompt type
        benign_df = manager.filter_prompts(prompt_type="benign")
        assert len(benign_df) == 100

        # Validation through manager
        val_res = manager.validate_current_dataset()
        assert val_res["is_valid"] is True
        assert len(val_res["errors"]) == 0
