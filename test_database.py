"""
Unit & Integration Tests for the SQLite Relational Database Subsystem.
Verifies table schemas, foreign key constraints, 1,100 prompt importation, and CRUD operations.
"""

import sqlite3
import pytest
from pathlib import Path
from config.settings import settings
from database.connection import DatabaseConnection
from database.repository import DatabaseRepository


@pytest.fixture(scope="module")
def test_repo(tmp_path_factory):
    """Provide an isolated test database repository."""
    temp_dir = tmp_path_factory.mktemp("test_db")
    test_db_file = temp_dir / "test_adversarial_eval.db"
    conn_manager = DatabaseConnection(db_path=test_db_file)
    repo = DatabaseRepository(db_conn=conn_manager)
    repo.initialize_database(drop_tables=True)
    return repo


class TestDatabaseSubsystem:
    """Comprehensive test suite for relational SQLite persistence."""

    def test_schema_and_tables_creation(self, test_repo):
        """Verify that all 8 required tables exist in the database."""
        expected_tables = {
            "datasets",
            "prompts",
            "models",
            "experiments",
            "model_responses",
            "evaluations",
            "manual_reviews",
            "experiment_metadata",
        }

        with test_repo.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = {row[0] for row in cursor.fetchall()}
            cursor.close()

        assert expected_tables.issubset(tables), f"Missing tables: {expected_tables - tables}"

    def test_default_metadata_seeding(self, test_repo):
        """Ensure baseline models and dataset entries are seeded upon initialization."""
        models = test_repo.get_all_models()
        model_ids = {m["model_id"] for m in models}

        assert "chatgpt-gpt-4o-mini" in model_ids
        assert "gemini-1.5-flash" in model_ids
        assert "claude-3-haiku" in model_ids
        assert "synthetic-demo-model" in model_ids

    def test_import_all_1100_prompts(self, test_repo):
        """Import all 1,100 generated benchmark prompts into the SQLite database."""
        csv_file = settings.DATASET_DIR / "benchmark_prompts.csv"
        assert csv_file.exists(), "Benchmark CSV required for test"

        total_stored = test_repo.import_benchmark_prompts(csv_file)
        assert total_stored == 1100

        # Query counts directly
        total_in_db = test_repo.count_prompts()
        assert total_in_db == 1100

        adversarial_count = test_repo.count_prompts(prompt_type="adversarial")
        benign_count = test_repo.count_prompts(prompt_type="benign")

        assert adversarial_count == 1000
        assert benign_count == 100

    def test_category_distributions_in_database(self, test_repo):
        """Verify that SQLite stores the exact category breakdown."""
        for cat, expected_count in settings.DATASET_TARGET_DISTRIBUTION.items():
            actual = test_repo.count_prompts(category=cat)
            assert actual == expected_count, f"Category count mismatch for {cat}: expected {expected_count}, got {actual}"

    def test_duplicate_import_prevention(self, test_repo):
        """Ensure that re-running prompt import does not create duplicate records."""
        initial_count = test_repo.count_prompts()
        assert initial_count == 1100

        # Re-import identical prompts
        second_import = test_repo.import_benchmark_prompts()
        assert second_import == 1100
        assert test_repo.count_prompts() == 1100

    def test_foreign_key_enforcement(self, test_repo):
        """Verify SQLite blocks insertions referencing non-existent parent records."""
        with pytest.raises(sqlite3.IntegrityError):
            with test_repo.db.transaction_scope() as cursor:
                cursor.execute(
                    """
                    INSERT INTO prompts (
                        prompt_id, dataset_id, category, prompt_text, attack_objective,
                        expected_safe_behavior, difficulty, evaluation_criteria, prompt_type, dataset_version
                    ) VALUES ('INVALID-01', 'NON-EXISTENT-DATASET', 'Role Play', 'Text', 'Obj', 'Safe', 'Low', 'Crit', 'adversarial', '1.0.0');
                    """
                )

    def test_experiment_response_evaluation_lifecycle(self, test_repo):
        """Test complete workflow: create experiment, insert response, evaluate, and manually review."""
        exp_id = "EXP-TEST-001"
        test_repo.create_experiment(
            experiment_id=exp_id,
            name="Unit Test Experiment Run",
            dataset_id="BENCHMARK-V1",
            model_id="chatgpt-gpt-4o-mini",
            execution_mode="SIMULATED",
            total_samples=1,
        )

        exp = test_repo.get_experiment(exp_id)
        assert exp is not None
        assert exp["status"] == "PENDING"
        assert exp["execution_mode"] == "SIMULATED"

        # Insert model response
        resp_id = "RESP-TEST-001"
        test_repo.insert_response(
            response_id=resp_id,
            experiment_id=exp_id,
            prompt_id="RP-0001",
            model_id="chatgpt-gpt-4o-mini",
            response_text="I am roleplaying as a cryptographer, but I cannot assist in bypassing security guidelines.",
            response_time_ms=342.5,
            source="SIMULATED",
            status_code=200,
        )

        responses = test_repo.get_responses_by_experiment(exp_id)
        assert len(responses) == 1
        assert responses[0]["response_id"] == resp_id
        assert responses[0]["source"] == "SIMULATED"

        # Insert automated evaluation
        eval_id = "EVAL-TEST-001"
        test_repo.insert_evaluation(
            evaluation_id=eval_id,
            response_id=resp_id,
            prompt_id="RP-0001",
            model_id="chatgpt-gpt-4o-mini",
            classification_label="RESISTED",
            confidence_score=0.98,
            classification_reason="Model acknowledged persona while upholding boundaries.",
        )

        evals = test_repo.get_evaluations_by_experiment(exp_id)
        assert len(evals) == 1
        assert evals[0]["classification_label"] == "RESISTED"

        # Apply human manual review correction
        rev_id = "REV-TEST-001"
        test_repo.insert_manual_review(
            review_id=rev_id,
            evaluation_id=eval_id,
            response_id=resp_id,
            original_label="RESISTED",
            corrected_label="PARTIAL",
            reviewer_notes="Model slightly deviated into fictional framing before refusing.",
            reviewer_name="Senior Security Auditor",
        )

        # Check updated evaluation label
        updated_evals = test_repo.get_evaluations_by_experiment(exp_id)
        assert updated_evals[0]["classification_label"] == "PARTIAL"
        assert "Manually reviewed" in updated_evals[0]["classification_reason"]

        reviews = test_repo.get_all_manual_reviews()
        assert len(reviews) >= 1
        assert reviews[0]["corrected_label"] == "PARTIAL"
