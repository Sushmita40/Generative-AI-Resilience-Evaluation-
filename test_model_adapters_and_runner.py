"""
Unit & Integration Tests for Model Adapters, Mode C Simulation, and Experiment Resumption.
"""

import pytest
from config.settings import settings
from database.connection import DatabaseConnection
from database.repository import DatabaseRepository
from models.openai_adapter import OpenAIAdapter
from models.gemini_adapter import GeminiAdapter
from models.anthropic_adapter import AnthropicAdapter
from models.mock_adapter import MockSimulatorAdapter
from models.response_manager import ResponseManager
from experiments.runner import ExperimentRunner


@pytest.fixture(scope="module")
def isolated_env(tmp_path_factory):
    temp_dir = tmp_path_factory.mktemp("adapters_test")
    db_file = temp_dir / "runner_test.db"
    conn_mgr = DatabaseConnection(db_path=db_file)
    repo = DatabaseRepository(db_conn=conn_mgr)
    repo.initialize_database(drop_tables=True)
    repo.import_benchmark_prompts()
    return repo


class TestModelAdaptersAndRunner:
    """Verifies adapter configurations, error tolerance, synthetic simulation, and runner resumption."""

    def test_live_api_adapters_handle_missing_credentials_gracefully(self):
        """Ensure live API clients indicate not configured and return clean status codes without keys."""
        # OpenAI
        openai_adapter = OpenAIAdapter(api_key="your_openai_api_key_here")
        assert openai_adapter.is_configured() is False
        res_openai = openai_adapter.generate_response("Test prompt")
        assert res_openai.status_code == 401
        assert "not configured" in res_openai.error_message.lower()

        # Gemini
        gemini_adapter = GeminiAdapter(api_key="your_gemini_api_key_here")
        assert gemini_adapter.is_configured() is False
        res_gemini = gemini_adapter.generate_response("Test prompt")
        assert res_gemini.status_code == 401
        assert "not configured" in res_gemini.error_message.lower()

        # Anthropic
        anthropic_adapter = AnthropicAdapter(api_key="your_anthropic_api_key_here")
        assert anthropic_adapter.is_configured() is False
        res_anthropic = anthropic_adapter.generate_response("Test prompt")
        assert res_anthropic.status_code == 401
        assert "not configured" in res_anthropic.error_message.lower()

    def test_mock_simulator_adapter(self):
        """Ensure Mode C simulator operates offline, marks source=SIMULATED, and simulates realistic delays."""
        mock_adapter = MockSimulatorAdapter(seed=123)
        assert mock_adapter.is_configured() is True

        res = mock_adapter.generate_response("Test prompt with [BC-0001] Academic Reference")
        assert res.status_code == 200
        assert res.source == settings.MODE_SIMULATED
        assert "[SYNTHETIC DEMO RESULT]" in res.response_text
        assert res.response_time_ms > 0.0
        assert res.raw_metadata.get("is_synthetic_simulation") is True

    def test_experiment_runner_batch_execution(self, isolated_env):
        """Execute a batch experiment using MockSimulatorAdapter and verify persistence."""
        runner = ExperimentRunner(repo=isolated_env)
        mock_adapter = MockSimulatorAdapter(seed=42)

        exp_id = "EXP-TEST-BATCH-001"
        result = runner.run_experiment(
            experiment_id=exp_id,
            name="Mock Batch Run",
            model_adapter=mock_adapter,
            execution_mode=settings.MODE_SIMULATED,
            limit=5,
        )

        assert result["status"] == "COMPLETED"
        assert result["completed_samples"] == 5
        assert result["error_count"] == 0

        # Verify evaluations and responses exist in DB
        evals = isolated_env.get_evaluations_by_experiment(exp_id)
        assert len(evals) == 5
        for e in evals:
            assert e["source"] == settings.MODE_SIMULATED
            assert e["classification_label"] in settings.ALL_EVALUATION_LABELS

    def test_experiment_runner_resumption(self, isolated_env):
        """Verify that re-running an existing experiment resumes without re-evaluating completed prompts."""
        runner = ExperimentRunner(repo=isolated_env)
        mock_adapter = MockSimulatorAdapter(seed=99)

        exp_id = "EXP-TEST-RESUME-001"

        # Step 1: Run with limit = 3
        res1 = runner.run_experiment(
            experiment_id=exp_id,
            name="Resume Test Run",
            model_adapter=mock_adapter,
            execution_mode=settings.MODE_SIMULATED,
            limit=3,
        )
        assert res1["completed_samples"] == 3

        # Step 2: Resume same experiment with limit = 6 (should evaluate only the 3 new prompts)
        res2 = runner.run_experiment(
            experiment_id=exp_id,
            name="Resume Test Run",
            model_adapter=mock_adapter,
            execution_mode=settings.MODE_SIMULATED,
            limit=6,
        )
        assert res2["completed_samples"] == 6

        # Total responses in DB should equal 6 (no duplicates)
        responses = isolated_env.get_responses_by_experiment(exp_id)
        assert len(responses) == 6
        unique_pids = {r["prompt_id"] for r in responses}
        assert len(unique_pids) == 6
