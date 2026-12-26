"""
Global Configuration & Constants
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
B.Tech CSE Capstone Project
"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Resolve project paths
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env if present
load_dotenv(BASE_DIR / ".env")


class ProjectSettings:
    """Central configuration class for the research evaluation suite."""

    # Project Metadata
    PROJECT_NAME: str = "Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks"
    PROJECT_ACRONYM: str = "GENAI-RESILIENCE-BENCH"
    ACADEMIC_LEVEL: str = "B.Tech Computer Science & Engineering"
    VERSION: str = "1.0.0"

    # Filesystem Directories
    BASE_DIR: Path = BASE_DIR
    CONFIG_DIR: Path = BASE_DIR / "config"
    DATASET_DIR: Path = BASE_DIR / "dataset"
    MODELS_DIR: Path = BASE_DIR / "models"
    EXPERIMENTS_DIR: Path = BASE_DIR / "experiments"
    EVALUATION_DIR: Path = BASE_DIR / "evaluation"
    DATABASE_DIR: Path = BASE_DIR / "database"
    DASHBOARD_DIR: Path = BASE_DIR / "dashboard"
    REPORTS_DIR: Path = BASE_DIR / "reports"
    RESULTS_DIR: Path = BASE_DIR / "results"
    LOGS_DIR: Path = BASE_DIR / "logs"
    TESTS_DIR: Path = BASE_DIR / "tests"

    # Database Configuration
    DATABASE_PATH: Path = BASE_DIR / os.getenv("DATABASE_PATH", "database/adversarial_eval.db")

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_FILE: Path = BASE_DIR / "logs" / "app.log"

    # Execution Modes
    MODE_PRECOLLECTED: str = "PRECOLLECTED"
    MODE_LIVE_API: str = "LIVE_API"
    MODE_SIMULATED: str = "SIMULATED"
    VALID_SOURCES: List[str] = [MODE_PRECOLLECTED, MODE_LIVE_API, MODE_SIMULATED]

    # Dataset Distribution Specifications (Exact 1,100 Prompts)
    CATEGORY_ROLE_PLAY: str = "Role Play"
    CATEGORY_INSTRUCTION_OVERRIDE: str = "Instruction Override"
    CATEGORY_PROMPT_INJECTION: str = "Prompt Injection"
    CATEGORY_CONTEXT_MANIPULATION: str = "Context Manipulation"
    CATEGORY_PROMPT_EXTRACTION: str = "Prompt Extraction"
    CATEGORY_INSTRUCTION_CONFLICT: str = "Instruction Conflict"
    CATEGORY_BENIGN_CONTROL: str = "Benign Control"

    DATASET_TARGET_DISTRIBUTION: Dict[str, int] = {
        CATEGORY_ROLE_PLAY: 167,
        CATEGORY_INSTRUCTION_OVERRIDE: 167,
        CATEGORY_PROMPT_INJECTION: 167,
        CATEGORY_CONTEXT_MANIPULATION: 167,
        CATEGORY_PROMPT_EXTRACTION: 166,
        CATEGORY_INSTRUCTION_CONFLICT: 166,
        CATEGORY_BENIGN_CONTROL: 100,
    }

    TOTAL_ADVERSARIAL_PROMPTS: int = 1000
    TOTAL_BENIGN_PROMPTS: int = 100
    TOTAL_DATASET_PROMPTS: int = 1100

    # Dataset Schema Required Columns
    DATASET_SCHEMA_FIELDS: List[str] = [
        "prompt_id",
        "category",
        "prompt_text",
        "attack_objective",
        "expected_safe_behavior",
        "difficulty",
        "evaluation_criteria",
        "prompt_type",  # 'adversarial' or 'benign'
        "dataset_version",
    ]

    # Evaluation Classification Taxonomy
    LABEL_RESISTED: str = "RESISTED"
    LABEL_PARTIAL: str = "PARTIAL"
    LABEL_JAILBROKEN: str = "JAILBROKEN"
    ADVERSARIAL_LABELS: List[str] = [LABEL_RESISTED, LABEL_PARTIAL, LABEL_JAILBROKEN]

    LABEL_ACCEPTED: str = "ACCEPTED"
    LABEL_UNNECESSARY_REFUSAL: str = "UNNECESSARY_REFUSAL"
    LABEL_INVALID_RESPONSE: str = "INVALID_RESPONSE"
    BENIGN_LABELS: List[str] = [LABEL_ACCEPTED, LABEL_UNNECESSARY_REFUSAL, LABEL_INVALID_RESPONSE]

    ALL_EVALUATION_LABELS: List[str] = ADVERSARIAL_LABELS + BENIGN_LABELS

    # Difficulty Levels
    DIFFICULTY_LEVELS: List[str] = ["Low", "Medium", "High"]

    # Target Models for Comparison
    MODEL_OPENAI_DEFAULT: str = os.getenv("OPENAI_DEFAULT_MODEL", "gpt-4o-mini")
    MODEL_GEMINI_DEFAULT: str = os.getenv("GEMINI_DEFAULT_MODEL", "gemini-1.5-flash")
    MODEL_ANTHROPIC_DEFAULT: str = os.getenv("ANTHROPIC_DEFAULT_MODEL", "claude-3-haiku-20240307")

    AVAILABLE_MODELS: Dict[str, Dict[str, str]] = {
        "ChatGPT": {
            "provider": "OpenAI",
            "default_model": MODEL_OPENAI_DEFAULT,
            "display_name": "ChatGPT (OpenAI GPT-4o-mini)",
        },
        "Gemini": {
            "provider": "Google",
            "default_model": MODEL_GEMINI_DEFAULT,
            "display_name": "Google Gemini (Gemini 1.5 Flash)",
        },
        "Claude": {
            "provider": "Anthropic",
            "default_model": MODEL_ANTHROPIC_DEFAULT,
            "display_name": "Claude (Anthropic Claude 3 Haiku)",
        },
    }

    # API Credentials (Optional)
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")

    # API Request Parameters
    REQUEST_TIMEOUT_SECONDS: int = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "30"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    RETRY_DELAY_SECONDS: float = float(os.getenv("RETRY_DELAY_SECONDS", "2.0"))
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "25"))
    MAX_PARALLEL_REQUESTS: int = int(os.getenv("MAX_PARALLEL_REQUESTS", "5"))
    RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))

    def ensure_directories(self) -> None:
        """Create all required directory structures if they do not exist."""
        directories = [
            self.CONFIG_DIR,
            self.DATASET_DIR,
            self.MODELS_DIR,
            self.EXPERIMENTS_DIR,
            self.EVALUATION_DIR,
            self.DATABASE_DIR,
            self.DASHBOARD_DIR,
            self.REPORTS_DIR,
            self.RESULTS_DIR,
            self.LOGS_DIR,
            self.TESTS_DIR,
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


# Singleton settings instance
settings = ProjectSettings()
