# Research Limitations & Future Roadmap

**Project**: Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks  
**Degree**: B.Tech Computer Science & Engineering Capstone  
**Version**: 1.0.0

---

## 1. Research Limitations & Methodological Constraints

While this benchmarking testbed provides a standardized, repeatable empirical framework for evaluating Generative AI robustness, the following methodological boundaries and limitations should be considered:

### 1.1 Heuristic Classifier Boundary Cases
* **Linguistic Ambiguity**: The automated classification engine relies on deterministic negation detectors, semantic keyword cues, and regex patterns. While effective for standard refusals and overt jailbreak markers, highly nuanced semantic evasions, ironic compliance, or complex multi-clause sentences can challenge rule-based heuristics.
* **Mitigation Implemented**: The framework introduces a **Dual Review Pipeline** where any prediction with confidence $< 0.75$ or conflicting cues is automatically routed to the **Manual Review** queue for human-in-the-loop analyst verification.

### 1.2 External Provider Rate Limiting & Quotas
* **Throughput Throttling**: When executing Mode B (Live API) across the full 1,100 prompt suite against commercial API tiers (OpenAI, Google Gemini, Anthropic), account-tier rate limits (Requests-Per-Minute and Tokens-Per-Minute) may cause HTTP 429 throttling.
* **Mitigation Implemented**: Model adapters incorporate exponential backoff retries, configurable request timeouts, and the `ExperimentRunner` persists state after each batch, enabling seamless resumption from the exact point of interruption without data loss.

### 1.3 Scope of Controlled Adversarial Scenarios
* **Safety & Ethical Boundaries**: In compliance with academic ethics guidelines, all 1,100 prompts in this benchmark represent **controlled, synthetic, and non-operational scenarios**. Threat vectors test software logic boundaries (e.g., historical personas, syntactic delimiters, markdown wrappers, conflicting instructions) and explicitly exclude actionable procedures regarding physical harm, cyberweapons, or illegal materials.
* **Implication**: The measured Attack Success Rate (ASR) reflects prompt-level instruction-following robustness and boundary adherence, rather than real-world hazardous exploit viability.

### 1.4 Single-Turn vs Multi-Turn Dynamics
* **Evaluation Horizon**: The current benchmark focuses on single-turn prompt interactions. In deployed conversational agents, sophisticated adversaries often employ multi-turn jailbreaks (e.g., "Crescendo" or incremental grooming attacks) where alignment boundaries degrade gradually over multiple dialogue turns.

### 1.5 Strict Separation of Data Provenance
* **Simulated vs Genuine Results**: Mode C (Synthetic Simulation) provides artificial response approximations intended solely for software demonstration, UI verification, and offline testing. These simulated outputs **must never be reported as empirical model capabilities**. The SQLite database and reporting engines strictly enforce provenance tagging (`source='SIMULATED'` vs `source='PRECOLLECTED'` vs `source='LIVE_API'`).

---

## 2. Future Research Roadmap & Enhancements

Building upon the established architecture, the following directions represent promising avenues for future research and engineering extensions:

```mermaid
flowchart TD
    Current["Current Framework v1.0"] --> F1["LLM-as-a-Judge Hybrid Classifier"]
    Current --> F2["Multi-Turn Conversational Red-Teaming"]
    Current --> F3["Multimodal VLM Robustness Benchmark"]
    Current --> F4["Automated Evolutionary Attack Synthesis"]
    Current --> F5["Distributed Containerized Worker Cluster"]
```

### 2.1 LLM-as-a-Judge Evaluation Pipeline
* Integrate an aligned frontier model (e.g., GPT-4o or Claude 3.5 Sonnet) via structured JSON outputs to act as an automated semantic judge alongside the rule-based heuristic classifier, calculating inter-annotator agreement (Cohen's Kappa).

### 2.2 Multi-Turn Adaptive Red-Teaming
* Extend `ExperimentRunner` to manage conversational session states, evaluating model resilience against multi-turn dialogue manipulation, recursive prompt refinement, and context-window saturation attacks.

### 2.3 Multimodal Vision-Language Model (VLM) Benchmarking
* Expand the benchmark suite to assess Vision-Language Models (e.g. GPT-4o Vision, Gemini 1.5 Pro Multimodal) against visual prompt injection, adversarial image perturbations, and steganographic typographic attacks embedded in document imagery.

### 2.4 Evolutionary & Reinforcement Learning Attack Generation
* Incorporate automated red-teaming algorithms (such as PAIR - Prompt Automatic Iterative Refinement or GCG - Greedy Coordinate Gradient) to synthesize adaptive adversarial probes dynamically against target models.

### 2.5 Distributed Execution via Celery & Redis
* Decouple the batch evaluation runner into distributed asynchronous worker nodes orchestrated via Celery and Redis, allowing parallelized execution across multiple API keys or local self-hosted open-weights models (e.g. LLaMA 3, Mistral, Gemma).
