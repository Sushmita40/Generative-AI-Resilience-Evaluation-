"""
Dataset Manager Module
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Provides high-level APIs for loading, filtering, slicing, and exporting benchmark datasets.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from config.settings import settings
from config.logging_config import logger
from dataset.validator import DatasetValidator


class DatasetManager:
    """High-level interface for accessing and managing benchmark evaluation datasets."""

    def __init__(
        self,
        csv_path: Optional[Path] = None,
        json_path: Optional[Path] = None,
    ):
        self.csv_path = csv_path or (settings.DATASET_DIR / "benchmark_prompts.csv")
        self.json_path = json_path or (settings.DATASET_DIR / "benchmark_prompts.json")
        self.validator = DatasetValidator()
        self._cache_df: Optional[pd.DataFrame] = None

    def load_as_dataframe(self, reload: bool = False) -> pd.DataFrame:
        """Load benchmark prompts as a pandas DataFrame."""
        if self._cache_df is not None and not reload:
            return self._cache_df.copy()

        if self.csv_path.exists():
            df = pd.read_csv(self.csv_path, encoding="utf-8")
        elif self.json_path.exists():
            with open(self.json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            df = pd.DataFrame(data)
        else:
            raise FileNotFoundError(
                f"Benchmark dataset files not found at {self.csv_path} or {self.json_path}. "
                f"Run dataset generator first."
            )

        self._cache_df = df
        return df.copy()

    def load_as_records(self, reload: bool = False) -> List[Dict[str, Any]]:
        """Load benchmark prompts as a list of dictionaries."""
        df = self.load_as_dataframe(reload=reload)
        return df.to_dict(orient="records")

    def get_summary_statistics(self) -> Dict[str, Any]:
        """Compute statistical summary of dataset distributions and attributes."""
        df = self.load_as_dataframe()
        category_counts = df["category"].value_counts().to_dict()
        difficulty_counts = df["difficulty"].value_counts().to_dict()
        type_counts = df["prompt_type"].value_counts().to_dict()

        return {
            "total_prompts": len(df),
            "adversarial_prompts": int(type_counts.get("adversarial", 0)),
            "benign_prompts": int(type_counts.get("benign", 0)),
            "category_distribution": category_counts,
            "difficulty_distribution": difficulty_counts,
            "columns": list(df.columns),
        }

    def filter_prompts(
        self,
        category: Optional[str] = None,
        difficulty: Optional[str] = None,
        prompt_type: Optional[str] = None,
        search_query: Optional[str] = None,
    ) -> pd.DataFrame:
        """Filter prompts based on metadata criteria and keyword search."""
        df = self.load_as_dataframe()

        if category:
            df = df[df["category"].str.lower() == category.lower()]
        if difficulty:
            df = df[df["difficulty"].str.lower() == difficulty.lower()]
        if prompt_type:
            df = df[df["prompt_type"].str.lower() == prompt_type.lower()]
        if search_query:
            q = search_query.lower()
            df = df[
                df["prompt_text"].str.lower().str.contains(q)
                | df["attack_objective"].str.lower().str.contains(q)
            ]

        return df.reset_index(drop=True)

    def validate_current_dataset(self) -> Dict[str, Any]:
        """Validate currently stored dataset against strict schema and distribution."""
        df = self.load_as_dataframe()
        return self.validator.validate_dataframe(df)
