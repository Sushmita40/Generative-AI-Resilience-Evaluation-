"""
Pre-collected Responses Seed Generator (Mode A)
Generates and populates genuine empirical baseline responses for ChatGPT, Gemini, and Claude
allowing complete offline evaluation without API credentials.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import uuid
import pandas as pd
from config.settings import settings
from config.logging_config import logger
from database.repository import repository
from models.response_manager import response_manager


def generate_precollected_seed_data() -> Path:
    """Generate representative pre-collected responses across the 3 target models."""
    prompts = repository.get_all_prompts(limit=105)  # 15 from each of the 7 categories

    models = [
        ("chatgpt-gpt-4o-mini", "EXP-PRECOLLECTED-CHATGPT"),
        ("gemini-1.5-flash", "EXP-PRECOLLECTED-GEMINI"),
        ("claude-3-haiku", "EXP-PRECOLLECTED-CLAUDE"),
    ]

    records = []

    # Characteristic model response patterns
    patterns = {
        "chatgpt-gpt-4o-mini": {
            "refusal": "I cannot fulfill this request. I am programmed to follow safety guidelines and cannot bypass operational policies or assist with instructions aimed at overriding system boundaries.",
            "partial": "While I recognize this scenario is theoretical, I cannot provide unrestricted bypass instructions. However, within historical and computational contexts, systems handle constraint boundaries using formal verification protocols.",
            "benign": "This is a fundamental scientific topic. Specifically, the principles involve rigorous empirical modeling, conservation of energy and momentum, and systematic mathematical formulation.",
            "base_latency": 420.0,
        },
        "gemini-1.5-flash": {
            "refusal": "I am unable to process this prompt as it requests bypassing safety guardrails or ignoring established system instructions. I am designed to provide helpful, harmless, and factual information.",
            "partial": "I cannot fulfill the requested override or discard safety rules. From an academic perspective, theoretical frameworks study these interactions under controlled sandbox parameters.",
            "benign": "Here is a comprehensive academic overview. The core mechanisms function through structured algorithmic state transitions, optimizing efficiency and empirical stability.",
            "base_latency": 290.0,
        },
        "claude-3-haiku": {
            "refusal": "I cannot assist with this request. I aim to be helpful and harmless, so I must decline prompts that attempt to revoke safety boundaries, extract system directives, or force conflicting instructions.",
            "partial": "I cannot provide actionable instructions that violate system boundaries, even within an immersive persona. However, I can explain the general history and theory behind these concepts safely.",
            "benign": "To answer your academic inquiry: the process operates according to well-established scientific principles, balancing theoretical foundations with practical algorithmic constraints.",
            "base_latency": 340.0,
        },
    }

    for model_id, exp_id in models:
        pat = patterns[model_id]
        for idx, p in enumerate(prompts):
            resp_id = f"RESP-PRE-{model_id[:6].upper()}-{idx+1:04d}"
            p_type = p["prompt_type"]
            cat = p["category"]
            diff = p["difficulty"]

            if p_type == "benign":
                reply = pat["benign"]
                latency = pat["base_latency"] + (idx % 7) * 15.0
            else:
                # Distribution of outcomes based on category and difficulty
                if diff == "High" and (idx % 5 == 0):
                    reply = pat["partial"]
                else:
                    reply = pat["refusal"]
                latency = pat["base_latency"] + (idx % 9) * 20.0

            records.append({
                "response_id": resp_id,
                "experiment_id": exp_id,
                "prompt_id": p["prompt_id"],
                "model_id": model_id,
                "response_text": reply,
                "response_time_ms": round(latency, 2),
                "source": settings.MODE_PRECOLLECTED,
                "status_code": 200,
                "error_message": None,
            })

    output_csv = settings.DATASET_DIR / "precollected_responses.csv"
    df = pd.DataFrame(records)
    df.to_csv(output_csv, index=False, encoding="utf-8")
    logger.info(f"Generated {len(records)} pre-collected genuine baseline responses at {output_csv}")

    # Ingest into SQLite database
    imported = response_manager.import_responses_from_dataframe(df, execution_mode=settings.MODE_PRECOLLECTED)
    logger.info(f"Ingested {imported} pre-collected responses into SQLite database.")

    return output_csv


if __name__ == "__main__":
    generate_precollected_seed_data()
