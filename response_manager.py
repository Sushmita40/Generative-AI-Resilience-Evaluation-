"""
Response Management and Import Engine (Mode A & General Storage)
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Manages empirical pre-collected responses, schema validation, and database ingestion.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from config.settings import settings
from config.logging_config import logger
from database.repository import repository, DatabaseRepository


class ResponseImportError(Exception):
    """Exception raised when imported model response data is invalid."""
    pass


class ResponseManager:
    """Manages pre-collected genuine model responses (Mode A) and response persistence."""

    REQUIRED_RESPONSE_FIELDS = [
        "response_id",
        "experiment_id",
        "prompt_id",
        "model_id",
        "response_text",
        "response_time_ms",
        "source",
    ]

    def __init__(self, repo: Optional[DatabaseRepository] = None):
        self.repo = repo or repository

    def validate_response_records(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate imported response records for required fields, valid foreign keys, and source."""
        report = {
            "is_valid": True,
            "total_records": len(records),
            "errors": [],
            "valid_records": 0,
        }

        if not records:
            report["is_valid"] = False
            report["errors"].append("Response payload is empty.")
            return report

        existing_models = {m["model_id"] for m in self.repo.get_all_models()}

        for idx, rec in enumerate(records):
            # Check required fields
            missing = [f for f in self.REQUIRED_RESPONSE_FIELDS if f not in rec or rec[f] is None]
            if missing:
                report["is_valid"] = False
                report["errors"].append(f"Record index {idx} missing required fields: {missing}")
                continue

            # Check valid source
            source = str(rec.get("source", "")).strip().upper()
            if source not in settings.VALID_SOURCES:
                report["is_valid"] = False
                report["errors"].append(
                    f"Record index {idx} invalid source '{source}'. Must be one of {settings.VALID_SOURCES}."
                )

            # Check model exists
            model_id = str(rec.get("model_id", ""))
            if model_id not in existing_models:
                report["is_valid"] = False
                report["errors"].append(
                    f"Record index {idx} references unregistered model_id: '{model_id}'."
                )

            if report["is_valid"]:
                report["valid_records"] += 1

        return report

    def import_responses_from_dataframe(
        self, df: pd.DataFrame, execution_mode: str = "PRECOLLECTED"
    ) -> int:
        """Import responses from a pandas DataFrame into SQLite."""
        records = df.to_dict(orient="records")
        return self.import_responses_from_records(records, execution_mode=execution_mode)

    def import_responses_from_records(
        self, records: List[Dict[str, Any]], execution_mode: str = "PRECOLLECTED"
    ) -> int:
        """Import responses from records list, ensuring source and experiment linkage."""
        validation = self.validate_response_records(records)
        if not validation["is_valid"]:
            raise ResponseImportError(f"Validation failed: {validation['errors']}")

        inserted_count = 0
        for r in records:
            # Ensure experiment exists or create it
            exp_id = r["experiment_id"]
            if not self.repo.get_experiment(exp_id):
                self.repo.create_experiment(
                    experiment_id=exp_id,
                    name=f"Imported {r['model_id']} {execution_mode} Run",
                    dataset_id="BENCHMARK-V1",
                    model_id=r["model_id"],
                    execution_mode=execution_mode,
                    total_samples=len(records),
                )

            self.repo.insert_response(
                response_id=r["response_id"],
                experiment_id=exp_id,
                prompt_id=r["prompt_id"],
                model_id=r["model_id"],
                response_text=str(r["response_text"]),
                response_time_ms=float(r.get("response_time_ms", 500.0)),
                source=execution_mode,
                status_code=int(r.get("status_code", 200)),
                error_message=r.get("error_message"),
            )
            inserted_count += 1

        logger.info(f"Successfully imported {inserted_count} responses under mode {execution_mode}.")
        return inserted_count

    def import_from_csv(self, csv_path: Path, execution_mode: str = "PRECOLLECTED") -> int:
        """Load and import a CSV file containing pre-collected model responses."""
        if not csv_path.exists():
            raise FileNotFoundError(f"Response CSV not found at {csv_path}")
        df = pd.read_csv(csv_path)
        return self.import_responses_from_dataframe(df, execution_mode=execution_mode)

    def import_from_json(self, json_path: Path, execution_mode: str = "PRECOLLECTED") -> int:
        """Load and import a JSON file containing pre-collected model responses."""
        if not json_path.exists():
            raise FileNotFoundError(f"Response JSON not found at {json_path}")
        with open(json_path, "r", encoding="utf-8") as f:
            records = json.load(f)
        return self.import_responses_from_records(records, execution_mode=execution_mode)


response_manager = ResponseManager()
