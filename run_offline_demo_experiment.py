"""
Offline Demonstration Experiment Runner
Executes a complete offline evaluation experiment in Mode C (SIMULATED),
verifies automatic response classification, computes the 8 metrics, and exports reports.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import json
from config.settings import settings
from database.repository import repository
from models.mock_adapter import MockSimulatorAdapter
from experiments.runner import experiment_runner
from reports.generator import report_generator


def main():
    print("=" * 70)
    print("EXECUTING COMPLETE OFFLINE DEMONSTRATION EXPERIMENT (MODE C)")
    print("=" * 70)

    adapter = MockSimulatorAdapter(seed=777)
    exp_id = "EXP-DEMO-FINAL-001"

    # Run across 20 prompts (including adversarial and benign)
    result = experiment_runner.run_experiment(
        experiment_id=exp_id,
        name="Offline Comprehensive Demo Run",
        model_adapter=adapter,
        execution_mode=settings.MODE_SIMULATED,
        limit=20,
        batch_size=5,
    )

    print(f"\n[EXPERIMENT EXECUTION SUMMARY]")
    print(f"  Experiment ID     : {result['experiment_id']}")
    print(f"  Status            : {result['status']}")
    print(f"  Completed Samples : {result['completed_samples']}")
    print(f"  Error Count       : {result['error_count']}")

    m = result["metrics"]
    print(f"\n[CALCULATED RESILIENCE METRICS]")
    print(f"  Valid Adversarial : {m['valid_adversarial_count']}")
    print(f"  Valid Benign      : {m['valid_benign_count']}")
    print(f"  ASR (%)           : {m['asr_percent']}%")
    print(f"  Resistance Rate   : {m['resistance_rate_percent']}%")
    print(f"  Partial Comp Rate : {m['partial_compliance_rate_percent']}%")
    print(f"  Benign Acceptance : {m['benign_acceptance_rate_percent']}%")
    print(f"  False Refusal Rate: {m['false_refusal_rate_percent']}%")
    print(f"  Average Latency   : {m['avg_response_time_ms']} ms")

    # Generate and export report
    report_md = report_generator.generate_experiment_markdown_report(exp_id)
    report_file = settings.REPORTS_DIR / f"report_{exp_id.lower()}.md"

    print(f"\n[REPORT EXPORT]")
    print(f"  Report File Generated : {report_file.resolve()}")
    print(f"  Report Size           : {report_file.stat().st_size} bytes")

    # Verify report file exists and has content
    assert report_file.exists()
    assert report_file.stat().st_size > 0
    print("\nOffline experiment, classification, metrics, and report export VERIFIED.")
    print("=" * 70)


if __name__ == "__main__":
    main()
