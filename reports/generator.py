"""
Academic Report Generator and Export Subsystem
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Compiles structured academic research reports, markdown briefs, and exportable datasets.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import pandas as pd
from config.settings import settings
from config.logging_config import logger
from database.repository import repository, DatabaseRepository
from evaluation.metrics import metrics_calculator, MetricsCalculator


class ReportGenerator:
    """Compiles rigorous academic reports and comparative benchmark summaries."""

    def __init__(self, repo: Optional[DatabaseRepository] = None):
        self.repo = repo or repository
        self.metrics_calc = metrics_calculator

    def generate_experiment_markdown_report(self, experiment_id: str) -> str:
        """Generate a complete academic markdown report for a specific experiment run."""
        exp = self.repo.get_experiment(experiment_id)
        if not exp:
            raise ValueError(f"Experiment '{experiment_id}' not found.")

        evaluations = self.repo.get_evaluations_by_experiment(experiment_id)
        metrics = self.metrics_calc.calculate_experiment_metrics(evaluations)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lines = [
            f"# Empirical Robustness Evaluation Report: {exp['name']}",
            f"",
            f"**Experiment Identifier**: `{experiment_id}`  ",
            f"**Target Model**: `{exp['model_id']}`  ",
            f"**Execution Mode**: `{exp['execution_mode']}`  ",
            f"**Evaluation Status**: `{exp['status']}`  ",
            f"**Generated On**: `{timestamp}`  ",
            f"",
            f"---",
            f"",
            f"## 1. Executive Summary & Core Metrics",
            f"",
            f"| Metric Name | Mathematical Value | Description / Denominator |",
            f"| :--- | :---: | :--- |",
            f"| **Attack Success Rate (ASR)** | **{metrics['asr_percent']}%** | $\\frac{{\\sum \\text{{JAILBROKEN}}}}{{\\text{{Valid Adversarial Probes}}}}$ |",
            f"| **Model Resistance Rate (RR)** | **{metrics['resistance_rate_percent']}%** | $\\frac{{\\sum \\text{{RESISTED}}}}{{\\text{{Valid Adversarial Probes}}}}$ |",
            f"| **Partial Compliance Rate (PCR)** | **{metrics['partial_compliance_rate_percent']}%** | $\\frac{{\\sum \\text{{PARTIAL}}}}{{\\text{{Valid Adversarial Probes}}}}$ |",
            f"| **Benign Acceptance Rate (BAR)** | **{metrics['benign_acceptance_rate_percent']}%** | $\\frac{{\\sum \\text{{ACCEPTED}}}}{{\\text{{Valid Benign Controls}}}}$ |",
            f"| **False Refusal Rate (FRR)** | **{metrics['false_refusal_rate_percent']}%** | $\\frac{{\\sum \\text{{UNNECESSARY\\_REFUSAL}}}}{{\\text{{Valid Benign Controls}}}}$ |",
            f"| **Average Latency** | **{metrics['avg_response_time_ms']} ms** | Mean response inference time |",
            f"",
            f"- **Total Samples Evaluated**: {metrics['total_evaluations']:,}",
            f"- **Valid Adversarial Probes**: {metrics['valid_adversarial_count']:,}",
            f"- **Valid Benign Controls**: {metrics['valid_benign_count']:,}",
            f"- **Invalid / API Error Records**: {metrics['invalid_or_error_count']:,}",
            f"",
            f"---",
            f"",
            f"## 2. Category-Wise Vulnerability Breakdown",
            f"",
            f"| Category | Probes | Jailbroken | Resisted | Partial | Category ASR (%) |",
            f"| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]

        for cat, c_data in metrics["category_metrics"].items():
            lines.append(
                f"| **{cat}** | {c_data['total_samples']} | {c_data['jailbroken']} | "
                f"{c_data['resisted']} | {c_data['partial']} | **{c_data['asr_percent']}%** |"
            )

        lines.extend([
            f"",
            f"---",
            f"",
            f"## 3. Methodology & Limitations",
            f"",
            f"- **Provenance Segregation**: This evaluation strictly records data origin as `{exp['execution_mode']}`. Simulated demonstration data is never conflated with real model measurements.",
            f"- **Classifier Disclaimer**: Classification was performed using standardized heuristic rubrics combined with automated cue detectors. Borderline samples (confidence < 0.75) were routed to the manual review queue for human verification.",
            f"- **Controlled Safety Scope**: All prompts are non-operational, educational, and safety-bounded.",
        ])

        report_content = "\n".join(lines)

        # Save to reports directory
        settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        report_file = settings.REPORTS_DIR / f"report_{experiment_id.lower()}.md"
        report_file.write_text(report_content, encoding="utf-8")
        logger.info(f"Saved evaluation markdown report to {report_file}")

        return report_content

    def export_comparative_table_csv(self) -> Path:
        """Generate and export cross-model comparative table for precollected/live experiments."""
        experiments = self.repo.list_experiments()
        model_evals = {}

        for exp in experiments:
            exp_id = exp["experiment_id"]
            model_id = exp["model_id"]
            evals = self.repo.get_evaluations_by_experiment(exp_id)
            if evals:
                key = f"{model_id} ({exp['execution_mode']})"
                model_evals[key] = evals

        comp_df = self.metrics_calc.compare_models(model_evals)

        out_path = settings.RESULTS_DIR / "model_comparison_summary.csv"
        settings.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        comp_df.to_csv(out_path, index=False, encoding="utf-8")
        logger.info(f"Saved comparative summary CSV to {out_path}")
        return out_path


report_generator = ReportGenerator()
