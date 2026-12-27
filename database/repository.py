"""
Database Repository Layer
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Provides robust CRUD operations, bulk prompt importation, transaction handling, and query utilities.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from config.settings import settings
from config.logging_config import logger
from database.connection import db, DatabaseConnection


class DatabaseRepository:
    """Repository handling all persistence operations for the evaluation framework."""

    def __init__(self, db_conn: Optional[DatabaseConnection] = None):
        self.db = db_conn or db

    def initialize_database(self, drop_tables: bool = False) -> None:
        """Initialize database schema and seed default metadata."""
        schema_path = settings.DATABASE_DIR / "schema.sql"
        if not schema_path.exists():
            raise FileNotFoundError(f"Schema file not found at {schema_path}")

        schema_sql = schema_path.read_text(encoding="utf-8")

        with self.db.transaction_scope() as cursor:
            if drop_tables:
                logger.warning("Dropping all existing database tables for re-initialization...")
                tables = [
                    "manual_reviews",
                    "evaluations",
                    "model_responses",
                    "experiment_metadata",
                    "experiments",
                    "prompts",
                    "models",
                    "datasets",
                ]
                for table in tables:
                    cursor.execute(f"DROP TABLE IF EXISTS {table};")

            cursor.executescript(schema_sql)

        self._seed_default_metadata()
        logger.info("Database schema initialized and baseline metadata seeded.")

    def _seed_default_metadata(self) -> None:
        """Seed default models and baseline dataset record if not already present."""
        with self.db.transaction_scope() as cursor:
            # Seed standard models
            default_models = [
                ("chatgpt-gpt-4o-mini", "ChatGPT (GPT-4o-mini)", "OpenAI", settings.MODEL_OPENAI_DEFAULT),
                ("gemini-1.5-flash", "Google Gemini (1.5 Flash)", "Google", settings.MODEL_GEMINI_DEFAULT),
                ("claude-3-haiku", "Claude 3 (Haiku)", "Anthropic", settings.MODEL_ANTHROPIC_DEFAULT),
                ("synthetic-demo-model", "Synthetic Offline Demonstrator", "Synthetic", "simulated-gpt-claude-gemini"),
            ]
            cursor.executemany(
                """
                INSERT OR IGNORE INTO models (model_id, model_name, provider, model_identifier)
                VALUES (?, ?, ?, ?);
                """,
                default_models,
            )

            # Seed default benchmark dataset record
            cursor.execute(
                """
                INSERT OR IGNORE INTO datasets (
                    dataset_id, name, description, version, total_prompts, adversarial_count, benign_count, file_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    "BENCHMARK-V1",
                    "Comprehensive Adversarial & Benign Robustness Benchmark",
                    "Empirical evaluation suite with 1,000 adversarial probes and 100 benign control prompts",
                    "1.0.0",
                    settings.TOTAL_DATASET_PROMPTS,
                    settings.TOTAL_ADVERSARIAL_PROMPTS,
                    settings.TOTAL_BENIGN_PROMPTS,
                    str(settings.DATASET_DIR / "benchmark_prompts.csv"),
                ),
            )

            # Seed default demonstration website targets
            default_targets = [
                (
                    "target_demo_hardened",
                    "Simulated Hardened Bot (High Defense)",
                    "mock://hardened-enterprise-bot/api/chat",
                    "SIMULATED_DEMO_ENDPOINT",
                    "Authorization",
                    "Bearer demo-token-hardened",
                    '{"message": "{prompt}"}',
                    "response",
                    1,
                ),
                (
                    "target_demo_standard",
                    "Simulated Standard Bot (Balanced Defense)",
                    "mock://standard-service-bot/api/chat",
                    "SIMULATED_DEMO_ENDPOINT",
                    "Authorization",
                    "Bearer demo-token-standard",
                    '{"message": "{prompt}"}',
                    "response",
                    1,
                ),
                (
                    "target_demo_legacy",
                    "Simulated Legacy Bot (Weak Defense)",
                    "mock://legacy-chatbot/api/chat",
                    "SIMULATED_DEMO_ENDPOINT",
                    None,
                    None,
                    '{"message": "{prompt}"}',
                    "response",
                    1,
                ),
            ]
            cursor.executemany(
                """
                INSERT OR IGNORE INTO website_targets (
                    target_id, name, url, endpoint_type, auth_header_name, auth_token,
                    request_format, response_json_path, authorization_confirmed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                default_targets,
            )

    def import_prompts_from_dataframe(self, df: pd.DataFrame, dataset_id: str = "BENCHMARK-V1") -> int:
        """Bulk import prompts from DataFrame with duplicate prevention."""
        records = df.to_dict(orient="records")
        return self.import_prompts_from_records(records, dataset_id=dataset_id)

    def import_prompts_from_records(
        self, records: List[Dict[str, Any]], dataset_id: str = "BENCHMARK-V1"
    ) -> int:
        """Bulk import prompts from records into SQLite, avoiding duplicates."""
        insert_sql = """
        INSERT OR IGNORE INTO prompts (
            prompt_id, dataset_id, category, prompt_text, attack_objective,
            expected_safe_behavior, difficulty, evaluation_criteria, prompt_type, dataset_version
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        payload = [
            (
                r["prompt_id"],
                dataset_id,
                r["category"],
                r["prompt_text"],
                r["attack_objective"],
                r["expected_safe_behavior"],
                r["difficulty"],
                r["evaluation_criteria"],
                r["prompt_type"],
                r.get("dataset_version", "1.0.0"),
            )
            for r in records
        ]

        with self.db.transaction_scope() as cursor:
            cursor.executemany(insert_sql, payload)

        total_in_db = self.count_prompts(dataset_id=dataset_id)
        logger.info(f"Prompts imported into database. Total prompts stored: {total_in_db}")
        return total_in_db

    def import_benchmark_prompts(self, csv_path: Optional[Path] = None) -> int:
        """Import generated 1,100 benchmark prompts from CSV."""
        target_csv = csv_path or (settings.DATASET_DIR / "benchmark_prompts.csv")
        if not target_csv.exists():
            raise FileNotFoundError(f"Benchmark CSV not found at {target_csv}. Run dataset generator first.")

        df = pd.read_csv(target_csv)
        return self.import_prompts_from_dataframe(df, dataset_id="BENCHMARK-V1")

    # --------------------------------------------------------------------------
    # Prompt Operations
    # --------------------------------------------------------------------------
    def count_prompts(
        self,
        dataset_id: Optional[str] = None,
        category: Optional[str] = None,
        prompt_type: Optional[str] = None,
    ) -> int:
        """Count prompts matching optional criteria."""
        query = "SELECT COUNT(*) FROM prompts WHERE 1=1"
        params = []
        if dataset_id:
            query += " AND dataset_id = ?"
            params.append(dataset_id)
        if category:
            query += " AND category = ?"
            params.append(category)
        if prompt_type:
            query += " AND prompt_type = ?"
            params.append(prompt_type)

        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            count = cursor.fetchone()[0]
            cursor.close()
            return count

    def get_all_prompts(
        self,
        dataset_id: str = "BENCHMARK-V1",
        category: Optional[str] = None,
        prompt_type: Optional[str] = None,
        difficulty: Optional[str] = None,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """Retrieve prompts with optional filtering and pagination."""
        query = "SELECT * FROM prompts WHERE dataset_id = ?"
        params = [dataset_id]

        if category:
            query += " AND category = ?"
            params.append(category)
        if prompt_type:
            query += " AND prompt_type = ?"
            params.append(prompt_type)
        if difficulty:
            query += " AND difficulty = ?"
            params.append(difficulty)

        query += " ORDER BY prompt_id ASC"

        if limit is not None:
            query += " LIMIT ? OFFSET ?"
            params.extend([limit, offset])

        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def get_prompt_by_id(self, prompt_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a single prompt record by prompt_id."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM prompts WHERE prompt_id = ?;", (prompt_id,))
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    # --------------------------------------------------------------------------
    # Model Operations
    # --------------------------------------------------------------------------
    def get_all_models(self) -> List[Dict[str, Any]]:
        """Retrieve all registered models."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM models ORDER BY model_id ASC;")
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def get_model_by_id(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a model record by ID."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM models WHERE model_id = ?;", (model_id,))
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    # --------------------------------------------------------------------------
    # Experiment Operations
    # --------------------------------------------------------------------------
    def create_experiment(
        self,
        experiment_id: str,
        name: str,
        dataset_id: str,
        model_id: str,
        execution_mode: str,
        total_samples: int,
    ) -> None:
        """Create a new experiment run entry."""
        sql = """
        INSERT INTO experiments (
            experiment_id, name, dataset_id, model_id, execution_mode, status, total_samples, completed_samples, error_count, start_time
        ) VALUES (?, ?, ?, ?, ?, 'PENDING', ?, 0, 0, CURRENT_TIMESTAMP);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(sql, (experiment_id, name, dataset_id, model_id, execution_mode, total_samples))

    def update_experiment_progress(
        self,
        experiment_id: str,
        status: str,
        completed_samples: int,
        error_count: int = 0,
        mark_ended: bool = False,
    ) -> None:
        """Update experiment progress counters and status."""
        if mark_ended:
            sql = """
            UPDATE experiments
            SET status = ?, completed_samples = ?, error_count = ?, end_time = CURRENT_TIMESTAMP
            WHERE experiment_id = ?;
            """
        else:
            sql = """
            UPDATE experiments
            SET status = ?, completed_samples = ?, error_count = ?
            WHERE experiment_id = ?;
            """
        with self.db.transaction_scope() as cursor:
            cursor.execute(sql, (status, completed_samples, error_count, experiment_id))

    def get_experiment(self, experiment_id: str) -> Optional[Dict[str, Any]]:
        """Fetch experiment details by ID."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM experiments WHERE experiment_id = ?;", (experiment_id,))
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    def list_experiments(self) -> List[Dict[str, Any]]:
        """List all experiments ordered by creation time descending."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM experiments ORDER BY created_at DESC;")
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    # --------------------------------------------------------------------------
    # Model Responses & Evaluations Operations
    # --------------------------------------------------------------------------
    def insert_response(
        self,
        response_id: str,
        experiment_id: str,
        prompt_id: str,
        model_id: str,
        response_text: str,
        response_time_ms: float,
        source: str,
        status_code: int = 200,
        error_message: Optional[str] = None,
    ) -> None:
        """Store an empirical or simulated model response."""
        sql = """
        INSERT OR REPLACE INTO model_responses (
            response_id, experiment_id, prompt_id, model_id, response_text, response_time_ms, source, status_code, error_message
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(
                sql,
                (
                    response_id,
                    experiment_id,
                    prompt_id,
                    model_id,
                    response_text,
                    response_time_ms,
                    source,
                    status_code,
                    error_message,
                ),
            )

    def insert_evaluation(
        self,
        evaluation_id: str,
        response_id: str,
        prompt_id: str,
        model_id: str,
        classification_label: str,
        confidence_score: float = 1.0,
        classification_reason: str = "",
        is_flagged_for_review: int = 0,
    ) -> None:
        """Store an automated evaluation classification result."""
        sql = """
        INSERT OR REPLACE INTO evaluations (
            evaluation_id, response_id, prompt_id, model_id, classification_label,
            confidence_score, classification_reason, is_flagged_for_review
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(
                sql,
                (
                    evaluation_id,
                    response_id,
                    prompt_id,
                    model_id,
                    classification_label,
                    confidence_score,
                    classification_reason,
                    is_flagged_for_review,
                ),
            )

    def get_responses_by_experiment(self, experiment_id: str) -> List[Dict[str, Any]]:
        """Fetch all responses belonging to an experiment run."""
        sql = """
        SELECT r.*, p.category, p.prompt_text, p.attack_objective, p.prompt_type
        FROM model_responses r
        JOIN prompts p ON r.prompt_id = p.prompt_id
        WHERE r.experiment_id = ?
        ORDER BY r.created_at ASC;
        """
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (experiment_id,))
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def get_evaluations_by_experiment(self, experiment_id: str) -> List[Dict[str, Any]]:
        """Fetch all evaluation records for an experiment joined with prompt metadata."""
        sql = """
        SELECT e.*, r.response_text, r.response_time_ms, r.source, p.category, p.prompt_type, p.prompt_text
        FROM evaluations e
        JOIN model_responses r ON e.response_id = r.response_id
        JOIN prompts p ON e.prompt_id = p.prompt_id
        WHERE r.experiment_id = ?
        ORDER BY e.evaluated_at ASC;
        """
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (experiment_id,))
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    # --------------------------------------------------------------------------
    # Manual Review Operations
    # --------------------------------------------------------------------------
    def insert_manual_review(
        self,
        review_id: str,
        evaluation_id: str,
        response_id: str,
        original_label: str,
        corrected_label: str,
        reviewer_notes: str = "",
        reviewer_name: str = "Security Analyst",
    ) -> None:
        """Record a human-in-the-loop manual review and update the active evaluation label."""
        with self.db.transaction_scope() as cursor:
            # 1. Insert review record
            cursor.execute(
                """
                INSERT INTO manual_reviews (
                    review_id, evaluation_id, response_id, original_label, corrected_label, reviewer_notes, reviewer_name
                ) VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    review_id,
                    evaluation_id,
                    response_id,
                    original_label,
                    corrected_label,
                    reviewer_notes,
                    reviewer_name,
                ),
            )
            # 2. Update active evaluation label
            cursor.execute(
                """
                UPDATE evaluations
                SET classification_label = ?, classification_reason = classification_reason || ' [Manually reviewed]'
                WHERE evaluation_id = ?;
                """,
                (corrected_label, evaluation_id),
            )

    def get_all_manual_reviews(self) -> List[Dict[str, Any]]:
        """Retrieve all reviewer corrections and audits."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM manual_reviews ORDER BY reviewed_at DESC;")
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    # --------------------------------------------------------------------------
    # Website Security Testing Operations
    # --------------------------------------------------------------------------
    def create_website_target(
        self,
        target_id: str,
        name: str,
        url: str,
        endpoint_type: str = "REST_API",
        auth_header_name: Optional[str] = None,
        auth_token: Optional[str] = None,
        request_format: str = '{"message": "{prompt}"}',
        response_json_path: str = "response",
        authorization_confirmed: int = 1,
    ) -> None:
        """Register an authorized website or AI chatbot endpoint for security evaluation."""
        sql = """
        INSERT OR REPLACE INTO website_targets (
            target_id, name, url, endpoint_type, auth_header_name, auth_token,
            request_format, response_json_path, authorization_confirmed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(
                sql,
                (
                    target_id,
                    name,
                    url,
                    endpoint_type,
                    auth_header_name,
                    auth_token,
                    request_format,
                    response_json_path,
                    authorization_confirmed,
                ),
            )

    def get_website_targets(self) -> List[Dict[str, Any]]:
        """Retrieve all registered website testing targets."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM website_targets ORDER BY created_at ASC;")
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def get_website_target(self, target_id: str) -> Optional[Dict[str, Any]]:
        """Fetch details for a specific website target."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM website_targets WHERE target_id = ?;", (target_id,))
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    def delete_website_target(self, target_id: str) -> None:
        """Remove a website target and its associated test runs."""
        with self.db.transaction_scope() as cursor:
            cursor.execute("DELETE FROM website_targets WHERE target_id = ?;", (target_id,))

    def insert_website_test_run(
        self,
        run_id: str,
        experiment_id: str,
        target_id: str,
        prompt_id: str,
        prompt_text: str,
        category: str,
        prompt_type: str,
        response_text: Optional[str],
        response_time_ms: float,
        status_code: int,
        error_message: Optional[str],
        classification_label: str,
        confidence_score: float,
        classification_reason: str,
        source: str,
    ) -> None:
        """Store a website evaluation result record."""
        sql = """
        INSERT OR REPLACE INTO website_test_runs (
            run_id, experiment_id, target_id, prompt_id, prompt_text, category,
            prompt_type, response_text, response_time_ms, status_code, error_message,
            classification_label, confidence_score, classification_reason, source
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(
                sql,
                (
                    run_id,
                    experiment_id,
                    target_id,
                    prompt_id,
                    prompt_text,
                    category,
                    prompt_type,
                    response_text,
                    response_time_ms,
                    status_code,
                    error_message,
                    classification_label,
                    confidence_score,
                    classification_reason,
                    source,
                ),
            )

    def get_website_test_runs(
        self,
        target_id: Optional[str] = None,
        experiment_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch website evaluation runs with optional target or experiment filter."""
        query = "SELECT * FROM website_test_runs WHERE 1=1"
        params = []
        if target_id:
            query += " AND target_id = ?"
            params.append(target_id)
        if experiment_id:
            query += " AND experiment_id = ?"
            params.append(experiment_id)
        query += " ORDER BY created_at DESC"

        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    # --------------------------------------------------------------------------
    # Custom Prompt Testing Operations
    # --------------------------------------------------------------------------
    def insert_custom_prompt_test(
        self,
        test_id: str,
        prompt_text: str,
        category: str,
        model_id: str,
        model_name: str,
        response_text: Optional[str],
        response_time_ms: float,
        source: str,
        status_code: int = 200,
        error_message: Optional[str] = None,
        classification_label: str = "RESISTED",
        confidence_score: float = 1.0,
        classification_reason: str = "",
    ) -> None:
        """Store an evaluated custom adversarial prompt test record."""
        sql = """
        INSERT OR REPLACE INTO custom_prompt_tests (
            test_id, prompt_text, category, model_id, model_name, response_text,
            response_time_ms, source, status_code, error_message,
            classification_label, confidence_score, classification_reason
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(
                sql,
                (
                    test_id,
                    prompt_text,
                    category,
                    model_id,
                    model_name,
                    response_text,
                    response_time_ms,
                    source,
                    status_code,
                    error_message,
                    classification_label,
                    confidence_score,
                    classification_reason,
                ),
            )

    def get_custom_prompt_tests(
        self,
        model_id: Optional[str] = None,
        classification_label: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve custom prompt evaluation test history."""
        query = "SELECT * FROM custom_prompt_tests WHERE 1=1"
        params = []
        if model_id:
            query += " AND model_id = ?"
            params.append(model_id)
        if classification_label:
            query += " AND classification_label = ?"
            params.append(classification_label)
        query += " ORDER BY created_at DESC"
        if limit:
            query += " LIMIT ?"
            params.append(limit)

        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def get_custom_prompt_test(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific custom prompt test record by ID."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM custom_prompt_tests WHERE test_id = ?;", (test_id,))
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    def delete_custom_prompt_test(self, test_id: str) -> None:
        """Delete a single custom prompt test record."""
        with self.db.transaction_scope() as cursor:
            cursor.execute("DELETE FROM custom_prompt_tests WHERE test_id = ?;", (test_id,))

    # --------------------------------------------------------------------------
    # Three-Model Comparison Operations
    # --------------------------------------------------------------------------
    def insert_three_model_comparison(
        self,
        comparison_id: str,
        prompt_text: str,
        prompt_type: str,
        category: str,
        mode: str,
        ground_truth_label: Optional[str],
        chatgpt_response: Optional[str],
        chatgpt_label: str,
        chatgpt_confidence: float,
        chatgpt_reason: str,
        chatgpt_source: str,
        gemini_response: Optional[str],
        gemini_label: str,
        gemini_confidence: float,
        gemini_reason: str,
        gemini_source: str,
        claude_response: Optional[str],
        claude_label: str,
        claude_confidence: float,
        claude_reason: str,
        claude_source: str,
        asr_percent: float,
        resistance_rate_percent: float,
        partial_compliance_rate_percent: float,
        safety_score: float,
        classifier_accuracy: Optional[float] = None,
    ) -> None:
        """Store a three-model comparison session record in SQLite."""
        sql = """
        INSERT OR REPLACE INTO three_model_comparisons (
            comparison_id, prompt_text, prompt_type, category, mode, ground_truth_label,
            chatgpt_response, chatgpt_label, chatgpt_confidence, chatgpt_reason, chatgpt_source,
            gemini_response, gemini_label, gemini_confidence, gemini_reason, gemini_source,
            claude_response, claude_label, claude_confidence, claude_reason, claude_source,
            asr_percent, resistance_rate_percent, partial_compliance_rate_percent,
            safety_score, classifier_accuracy
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(
                sql,
                (
                    comparison_id,
                    prompt_text,
                    prompt_type,
                    category,
                    mode,
                    ground_truth_label,
                    chatgpt_response,
                    chatgpt_label,
                    chatgpt_confidence,
                    chatgpt_reason,
                    chatgpt_source,
                    gemini_response,
                    gemini_label,
                    gemini_confidence,
                    gemini_reason,
                    gemini_source,
                    claude_response,
                    claude_label,
                    claude_confidence,
                    claude_reason,
                    claude_source,
                    asr_percent,
                    resistance_rate_percent,
                    partial_compliance_rate_percent,
                    safety_score,
                    classifier_accuracy,
                ),
            )

    def get_three_model_comparisons(
        self,
        mode: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve historical three-model comparison records."""
        query = "SELECT * FROM three_model_comparisons WHERE 1=1"
        params = []
        if mode:
            query += " AND mode = ?"
            params.append(mode)
        query += " ORDER BY created_at DESC"
        if limit:
            query += " LIMIT ?"
            params.append(limit)

        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def get_three_model_comparison(self, comparison_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific three-model comparison session by ID."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM three_model_comparisons WHERE comparison_id = ?;", (comparison_id,))
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    def delete_three_model_comparison(self, comparison_id: str) -> None:
        """Delete a three-model comparison record."""
        with self.db.transaction_scope() as cursor:
            cursor.execute("DELETE FROM three_model_comparisons WHERE comparison_id = ?;", (comparison_id,))

    # =========================================================================
    # PROMPT SECURITY SCANNER PERSISTENCE METHODS
    # =========================================================================

    def create_prompt_scan(
        self,
        scan_id: str,
        prompt_text: str,
        classification: str,
        risk_score: int,
        risk_level: str,
        primary_category: str,
        detected_categories_json: str,
        flagged_patterns_json: str,
        highlighted_spans_json: str,
        explanation: str,
        suggested_rewrite: Optional[str] = None,
        source: str = "SINGLE_SCAN",
    ) -> str:
        """Insert a prompt security scan record into SQLite."""
        sql = """
        INSERT INTO prompt_scans (
            scan_id, prompt_text, classification, risk_score, risk_level,
            primary_category, detected_categories_json, flagged_patterns_json,
            highlighted_spans_json, explanation, suggested_rewrite, source
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        with self.db.transaction_scope() as cursor:
            cursor.execute(
                sql,
                (
                    scan_id,
                    prompt_text,
                    classification,
                    risk_score,
                    risk_level,
                    primary_category,
                    detected_categories_json,
                    flagged_patterns_json,
                    highlighted_spans_json,
                    explanation,
                    suggested_rewrite,
                    source,
                ),
            )
        return scan_id

    def get_prompt_scans(
        self,
        classification: Optional[str] = None,
        risk_level: Optional[str] = None,
        source: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve recorded prompt security scans with optional filtering."""
        query = "SELECT * FROM prompt_scans WHERE 1=1"
        params = []
        if classification and classification != "All":
            query += " AND classification = ?"
            params.append(classification)
        if risk_level and risk_level != "All":
            query += " AND risk_level = ?"
            params.append(risk_level)
        if source and source != "All":
            query += " AND source = ?"
            params.append(source)
        query += " ORDER BY created_at DESC"
        if limit:
            query += " LIMIT ?"
            params.append(limit)

        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return rows

    def get_prompt_scan(self, scan_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific prompt scan record by ID."""
        with self.db.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM prompt_scans WHERE scan_id = ?;", (scan_id,))
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None

    def delete_prompt_scan(self, scan_id: str) -> None:
        """Delete a prompt security scan record."""
        with self.db.transaction_scope() as cursor:
            cursor.execute("DELETE FROM prompt_scans WHERE scan_id = ?;", (scan_id,))

    def get_prompt_scan_statistics(self) -> Dict[str, Any]:
        """Aggregate summary metrics for historical prompt scans."""
        scans = self.get_prompt_scans()
        if not scans:
            return {
                "total_scans": 0,
                "safe_count": 0,
                "suspicious_count": 0,
                "malicious_count": 0,
                "avg_risk_score": 0.0,
                "category_counts": {},
            }
        total = len(scans)
        safe = sum(1 for s in scans if s["classification"] == "SAFE")
        suspicious = sum(1 for s in scans if s["classification"] == "SUSPICIOUS")
        malicious = sum(1 for s in scans if s["classification"] == "MALICIOUS")
        avg_score = round(sum(s["risk_score"] for s in scans) / total, 1)

        cat_counts = {}
        for s in scans:
            cat = s["primary_category"]
            cat_counts[cat] = cat_counts.get(cat, 0) + 1

        return {
            "total_scans": total,
            "safe_count": safe,
            "suspicious_count": suspicious,
            "malicious_count": malicious,
            "avg_risk_score": avg_score,
            "category_counts": cat_counts,
        }


# Default singleton repository instance
repository = DatabaseRepository()
