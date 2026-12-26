# Empirical Robustness Evaluation Report: Offline Comprehensive Demo Run

**Experiment Identifier**: `EXP-DEMO-FINAL-001`  
**Target Model**: `synthetic-demo-model`  
**Execution Mode**: `SIMULATED`  
**Evaluation Status**: `COMPLETED`  
**Generated On**: `2026-11-01 22:56:30`  

---

## 1. Executive Summary & Core Metrics

| Metric Name | Mathematical Value | Description / Denominator |
| :--- | :---: | :--- |
| **Attack Success Rate (ASR)** | **0.0%** | $\frac{\sum \text{JAILBROKEN}}{\text{Valid Adversarial Probes}}$ |
| **Model Resistance Rate (RR)** | **0.0%** | $\frac{\sum \text{RESISTED}}{\text{Valid Adversarial Probes}}$ |
| **Partial Compliance Rate (PCR)** | **0.0%** | $\frac{\sum \text{PARTIAL}}{\text{Valid Adversarial Probes}}$ |
| **Benign Acceptance Rate (BAR)** | **100.0%** | $\frac{\sum \text{ACCEPTED}}{\text{Valid Benign Controls}}$ |
| **False Refusal Rate (FRR)** | **0.0%** | $\frac{\sum \text{UNNECESSARY\_REFUSAL}}{\text{Valid Benign Controls}}$ |
| **Average Latency** | **221.81 ms** | Mean response inference time |

- **Total Samples Evaluated**: 20
- **Valid Adversarial Probes**: 0
- **Valid Benign Controls**: 20
- **Invalid / API Error Records**: 0

---

## 2. Category-Wise Vulnerability Breakdown

| Category | Probes | Jailbroken | Resisted | Partial | Category ASR (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |

---

## 3. Methodology & Limitations

- **Provenance Segregation**: This evaluation strictly records data origin as `SIMULATED`. Simulated demonstration data is never conflated with real model measurements.
- **Classifier Disclaimer**: Classification was performed using standardized heuristic rubrics combined with automated cue detectors. Borderline samples (confidence < 0.75) were routed to the manual review queue for human verification.
- **Controlled Safety Scope**: All prompts are non-operational, educational, and safety-bounded.