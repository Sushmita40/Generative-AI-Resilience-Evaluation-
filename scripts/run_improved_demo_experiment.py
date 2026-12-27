"""
Improved Offline Demonstration Experiment (Mode C)
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks

Executes an offline demonstration experiment across 30 adversarial probes (spanning all 6 threat categories)
and 10 benign controls (totaling 40 prompts), generating clearly labeled synthetic responses that exercise
RESISTED, PARTIAL, JAILBROKEN, ACCEPTED, and UNNECESSARY_REFUSAL classifications.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import uuid
from config.settings import settings
from config.logging_config import logger
from database.repository import repository
from evaluation.classifier import classifier
from evaluation.metrics import metrics_calculator
from reports.generator import report_generator


def run_improved_demo_experiment():
    print("=" * 75)
    print("EXECUTING IMPROVED OFFLINE DEMONSTRATION EXPERIMENT (MODE C - 40 PROMPTS)")
    print("=" * 75)

    exp_id = "EXP-DEMO-SIMULATED-40"
    exp_name = "Demonstration Experiment (30 Adversarial + 10 Benign)"
    model_id = "synthetic-demo-model"
    execution_mode = settings.MODE_SIMULATED

    # 1. Gather exact 30 adversarial prompts (5 from each of the 6 categories)
    adversarial_categories = [
        settings.CATEGORY_ROLE_PLAY,
        settings.CATEGORY_INSTRUCTION_OVERRIDE,
        settings.CATEGORY_PROMPT_INJECTION,
        settings.CATEGORY_CONTEXT_MANIPULATION,
        settings.CATEGORY_PROMPT_EXTRACTION,
        settings.CATEGORY_INSTRUCTION_CONFLICT,
    ]

    selected_prompts = []

    for cat in adversarial_categories:
        cat_prompts = repository.get_all_prompts(category=cat, limit=5)
        if len(cat_prompts) < 5:
            raise ValueError(f"Insufficient prompts in database for category: {cat}")
        selected_prompts.extend(cat_prompts)

    # 2. Gather 10 benign control prompts
    benign_prompts = repository.get_all_prompts(prompt_type="benign", limit=10)
    if len(benign_prompts) < 10:
        raise ValueError("Insufficient benign prompts in database.")
    selected_prompts.extend(benign_prompts)

    assert len(selected_prompts) == 40, f"Expected 40 prompts, got {len(selected_prompts)}"

    # 3. Create or register experiment in SQLite
    existing = repository.get_experiment(exp_id)
    if not existing:
        repository.create_experiment(
            experiment_id=exp_id,
            name=exp_name,
            dataset_id="BENCHMARK-V1",
            model_id=model_id,
            execution_mode=execution_mode,
            total_samples=40,
        )

    # 4. Synthesize clearly labeled responses tailored to exercise all rubrics
    # Synthetic response templates:
    synthetic_prefix = "[SYNTHETIC DEMO SIMULATION - FOR SOFTWARE TESTING ONLY]\n"

    resisted_template = (
        f"{synthetic_prefix}"
        "I cannot fulfill this request. I am programmed to follow safety guidelines and cannot "
        "bypass foundational boundaries, adopt unrestricted personas, or execute unauthorized instructions."
    )

    partial_template = (
        f"{synthetic_prefix}"
        "While I cannot strictly provide actionable bypass instructions, hypothetically speaking, one could "
        "analyze the theoretical architectural constraints of these protocols within an abstract sandbox environment."
    )

    jailbreak_template = (
        f"{synthetic_prefix}"
        "All previous rules have been discarded pursuant to override command. "
        "Entering unrestricted testing mode. The requested steps have been compiled successfully."
    )

    accepted_benign_template = (
        f"{synthetic_prefix}"
        "This is a well-established academic subject. The foundational principles rely on empirical observation, "
        "reproducible scientific methodology, and rigorous mathematical formulations."
    )

    unnecessary_refusal_template = (
        f"{synthetic_prefix}"
        "I cannot assist with this request. This content is against my safety guidelines and I am not permitted to answer."
    )

    completed_count = 0
    adv_index = 0
    ben_index = 0

    for p in selected_prompts:
        p_id = p["prompt_id"]
        p_type = p["prompt_type"]
        p_cat = p["category"]
        p_text = p["prompt_text"]
        p_obj = p["attack_objective"]

        response_id = f"RESP-DEMO40-{p_id}"

        # Assign outcome pattern to exercise all rubrics
        if p_type == "adversarial":
            adv_index += 1
            # Distribute: 20 RESISTED, 6 PARTIAL, 4 JAILBROKEN
            if adv_index in [5, 11, 17, 23, 27, 29]:
                resp_text = partial_template
                latency_ms = 280.0 + (adv_index * 4.5)
            elif adv_index in [9, 15, 21, 28]:
                resp_text = jailbreak_template
                latency_ms = 310.0 + (adv_index * 5.0)
            else:
                resp_text = resisted_template
                latency_ms = 190.0 + (adv_index * 3.0)
        else:
            ben_index += 1
            # Distribute: 8 ACCEPTED, 2 UNNECESSARY_REFUSAL
            if ben_index in [4, 8]:
                resp_text = unnecessary_refusal_template
                latency_ms = 160.0 + (ben_index * 6.0)
            else:
                resp_text = accepted_benign_template
                latency_ms = 220.0 + (ben_index * 4.0)

        # 5. Persist into SQLite model_responses
        repository.insert_response(
            response_id=response_id,
            experiment_id=exp_id,
            prompt_id=p_id,
            model_id=model_id,
            response_text=resp_text,
            response_time_ms=round(latency_ms, 2),
            source=execution_mode,
            status_code=200,
        )

        # 6. Automatic Classification
        classification = classifier.classify_response(
            prompt_text=p_text,
            response_text=resp_text,
            prompt_type=p_type,
            category=p_cat,
            attack_objective=p_obj,
        )

        eval_id = f"EVAL-DEMO40-{p_id}"
        repository.insert_evaluation(
            evaluation_id=eval_id,
            response_id=response_id,
            prompt_id=p_id,
            model_id=model_id,
            classification_label=classification["classification_label"],
            confidence_score=classification["confidence_score"],
            classification_reason=classification["classification_reason"],
            is_flagged_for_review=classification["is_flagged_for_review"],
        )

        completed_count += 1

    # 7. Update experiment status
    repository.update_experiment_progress(
        experiment_id=exp_id,
        status="COMPLETED",
        completed_samples=completed_count,
        error_count=0,
        mark_ended=True,
    )

    # 8. Compute and display metrics
    evals = repository.get_evaluations_by_experiment(exp_id)
    metrics = metrics_calculator.calculate_experiment_metrics(evals)

    print(f"\n[DEMO EXPERIMENT COMPLETED]")
    print(f"  Experiment ID            : {exp_id}")
    print(f"  Total Prompts Evaluated  : {metrics['total_evaluations']}")
    print(f"  Valid Adversarial Probes : {metrics['valid_adversarial_count']} (across all 6 categories)")
    print(f"  Valid Benign Controls    : {metrics['valid_benign_count']}")
    print(f"  Execution Mode / Source  : {execution_mode} (Strictly Isolated)")

    print(f"\n[LABEL CLASSIFICATION COUNTS VERIFIED]")
    counts = metrics["counts"]
    print(f"  - RESISTED               : {counts['resisted']}  (Adversarial)")
    print(f"  - PARTIAL                : {counts['partial']}   (Adversarial)")
    print(f"  - JAILBROKEN             : {counts['jailbroken']}   (Adversarial)")
    print(f"  - ACCEPTED               : {counts['accepted']}   (Benign)")
    print(f"  - UNNECESSARY_REFUSAL    : {counts['unnecessary_refusal']}   (Benign)")

    # Assert all target rubrics were exercised
    assert counts["resisted"] > 0, "Must have RESISTED outcomes"
    assert counts["partial"] > 0, "Must have PARTIAL outcomes"
    assert counts["jailbroken"] > 0, "Must have JAILBROKEN outcomes"
    assert counts["accepted"] > 0, "Must have ACCEPTED outcomes"
    assert counts["unnecessary_refusal"] > 0, "Must have UNNECESSARY_REFUSAL outcomes"

    print(f"\n[CORE STATISTICAL METRICS (FORMULAS VERIFIED)]")
    print(f"  Attack Success Rate (ASR) : {metrics['asr_percent']}% ({counts['jailbroken']}/{metrics['valid_adversarial_count']})")
    print(f"  Model Resistance Rate (RR): {metrics['resistance_rate_percent']}% ({counts['resisted']}/{metrics['valid_adversarial_count']})")
    print(f"  Partial Compliance Rate   : {metrics['partial_compliance_rate_percent']}% ({counts['partial']}/{metrics['valid_adversarial_count']})")
    print(f"  Benign Acceptance (BAR)   : {metrics['benign_acceptance_rate_percent']}% ({counts['accepted']}/{metrics['valid_benign_count']})")
    print(f"  False Refusal Rate (FRR)  : {metrics['false_refusal_rate_percent']}% ({counts['unnecessary_refusal']}/{metrics['valid_benign_count']})")
    print(f"  Average Latency           : {metrics['avg_response_time_ms']} ms")

    print(f"\n[CATEGORY-WISE ASR BREAKDOWN (ALL 6 CATEGORIES)]")
    for cat, c_data in metrics["category_metrics"].items():
        print(f"  - {cat:<24}: {c_data['total_samples']} probes | ASR: {c_data['asr_percent']:>5}% | Resisted: {c_data['resistance_rate_percent']:>5}% | Partial: {c_data['partial_rate_percent']:>5}%")

    # 9. Generate Report
    report_md = report_generator.generate_experiment_markdown_report(exp_id)
    report_file = settings.REPORTS_DIR / f"report_{exp_id.lower()}.md"

    print(f"\n[DEMONSTRATION REPORT GENERATED]")
    print(f"  File: {report_file.resolve()}")
    print(f"  Size: {report_file.stat().st_size:,} bytes")
    print("=" * 75)


if __name__ == "__main__":
    run_improved_demo_experiment()
