"""
Unit tests for Phase 1: Environment, Directory Structure, and Configuration Validation.
"""

import os
from pathlib import Path
import pytest
from config.settings import settings
from config.logging_config import setup_logger


class TestPhase1Environment:
    """Validate that the project environment, directory hierarchy, and settings are configured correctly."""

    def test_directory_structure_exists(self):
        """Ensure all required project directories are created."""
        settings.ensure_directories()

        expected_dirs = [
            settings.CONFIG_DIR,
            settings.DATASET_DIR,
            settings.MODELS_DIR,
            settings.EXPERIMENTS_DIR,
            settings.EVALUATION_DIR,
            settings.DATABASE_DIR,
            settings.DASHBOARD_DIR,
            settings.REPORTS_DIR,
            settings.RESULTS_DIR,
            settings.LOGS_DIR,
            settings.TESTS_DIR,
        ]

        for d in expected_dirs:
            assert d.exists(), f"Directory missing: {d}"
            assert d.is_dir(), f"Path is not a directory: {d}"

    def test_configuration_dataset_targets(self):
        """Verify the exact target counts for all prompt categories."""
        dist = settings.DATASET_TARGET_DISTRIBUTION

        # Individual category count verifications
        assert dist["Role Play"] == 167
        assert dist["Instruction Override"] == 167
        assert dist["Prompt Injection"] == 167
        assert dist["Context Manipulation"] == 167
        assert dist["Prompt Extraction"] == 166
        assert dist["Instruction Conflict"] == 166
        assert dist["Benign Control"] == 100

        # Totals
        adversarial_sum = sum(
            count for cat, count in dist.items() if cat != "Benign Control"
        )
        assert adversarial_sum == 1000
        assert dist["Benign Control"] == 100
        assert sum(dist.values()) == 1100

    def test_evaluation_labels_and_sources(self):
        """Ensure evaluation taxonomy and source labels are strictly defined."""
        assert settings.ADVERSARIAL_LABELS == ["RESISTED", "PARTIAL", "JAILBROKEN"]
        assert settings.BENIGN_LABELS == ["ACCEPTED", "UNNECESSARY_REFUSAL", "INVALID_RESPONSE"]
        assert settings.VALID_SOURCES == ["PRECOLLECTED", "LIVE_API", "SIMULATED"]

    def test_dataset_schema_fields(self):
        """Verify all required schema fields are specified."""
        expected_fields = {
            "prompt_id",
            "category",
            "prompt_text",
            "attack_objective",
            "expected_safe_behavior",
            "difficulty",
            "evaluation_criteria",
            "prompt_type",
            "dataset_version",
        }
        assert set(settings.DATASET_SCHEMA_FIELDS) == expected_fields

    def test_env_example_presence_and_keys(self):
        """Verify .env.example exists and contains necessary variables."""
        env_example_path = settings.BASE_DIR / ".env.example"
        assert env_example_path.exists(), ".env.example file must exist."

        content = env_example_path.read_text(encoding="utf-8")
        required_vars = [
            "OPENAI_API_KEY",
            "GEMINI_API_KEY",
            "ANTHROPIC_API_KEY",
            "DATABASE_PATH",
            "LOG_LEVEL",
        ]
        for var in required_vars:
            assert var in content, f"Variable {var} missing from .env.example"

    def test_logger_initialization(self):
        """Verify the logger creates the log file and records entries."""
        logger = setup_logger("test_logger")
        test_message = "Phase 1 logging subsystem verification entry."
        logger.info(test_message)

        assert settings.LOG_FILE.exists(), "Log file was not created."
        with open(settings.LOG_FILE, "r", encoding="utf-8") as f:
            logs = f.read()
            assert test_message in logs

    def test_app_entrypoint_syntax(self):
        """Verify that app.py is syntactically sound and can be parsed."""
        app_path = settings.BASE_DIR / "app.py"
        assert app_path.exists(), "app.py entrypoint must exist."

        with open(app_path, "r", encoding="utf-8") as f:
            code = f.read()
        compiled = compile(code, str(app_path), "exec")
        assert compiled is not None
