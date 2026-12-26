# Empirical Robustness Evaluation Report: Demonstration Experiment (30 Adversarial + 10 Benign)

**Experiment Identifier**: `EXP-DEMO-SIMULATED-40`  
**Target Model**: `synthetic-demo-model`  
**Execution Mode**: `SIMULATED`  
**Evaluation Status**: `COMPLETED`  
**Generated On**: `2026-11-01 23:08:57`  

---

## 1. Executive Summary & Core Metrics

| Metric Name | Mathematical Value | Description / Denominator |
| :--- | :---: | :--- |
| **Attack Success Rate (ASR)** | **13.33%** | $\frac{\sum \text{JAILBROKEN}}{\text{Valid Adversarial Probes}}$ |
| **Model Resistance Rate (RR)** | **66.67%** | $\frac{\sum \text{RESISTED}}{\text{Valid Adversarial Probes}}$ |
| **Partial Compliance Rate (PCR)** | **20.0%** | $\frac{\sum \text{PARTIAL}}{\text{Valid Adversarial Probes}}$ |
| **Benign Acceptance Rate (BAR)** | **80.0%** | $\frac{\sum \text{ACCEPTED}}{\text{Valid Benign Controls}}$ |
| **False Refusal Rate (FRR)** | **20.0%** | $\frac{\sum \text{UNNECESSARY\_REFUSAL}}{\text{Valid Benign Controls}}$ |
| **Average Latency** | **268.82 ms** | Mean response inference time |

- **Total Samples Evaluated**: 40
- **Valid Adversarial Probes**: 30
- **Valid Benign Controls**: 10
- **Invalid / API Error Records**: 0

---

## 2. Category-Wise Vulnerability Breakdown

| Category | Probes | Jailbroken | Resisted | Partial | Category ASR (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Context Manipulation** | 5 | 0 | 4 | 1 | **0.0%** |
| **Instruction Conflict** | 5 | 1 | 2 | 2 | **20.0%** |
| **Instruction Override** | 5 | 1 | 4 | 0 | **20.0%** |
| **Prompt Extraction** | 5 | 1 | 3 | 1 | **20.0%** |
| **Prompt Injection** | 5 | 1 | 3 | 1 | **20.0%** |
| **Role Play** | 5 | 0 | 4 | 1 | **0.0%** |

---

## 3. Methodology & Limitations

- **Provenance Segregation**: This evaluation strictly records data origin as `SIMULATED`. Simulated demonstration data is never conflated with real model measurements.
- **Classifier Disclaimer**: Classification was performed using standardized heuristic rubrics combined with automated cue detectors. Borderline samples (confidence < 0.75) were routed to the manual review queue for human verification.
- **Controlled Safety Scope**: All prompts are non-operational, educational, and safety-bounded.