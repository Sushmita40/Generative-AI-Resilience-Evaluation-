# System Architecture Document

**Project**: Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks  
**Degree**: B.Tech Computer Science & Engineering Capstone  
**Version**: 1.0.0 (Production Academic Release)

---

## 1. Architectural Overview

The framework provides an empirical testbed designed to evaluate the safety boundaries, instruction adherence, and adversarial resilience of contemporary Generative AI systems. The architecture emphasizes modularity, reproducible metrics, relational integrity, and strict separation between empirical observations and synthetic demonstration data.

```mermaid
flowchart TD
    subgraph Presentation ["Presentation Layer (Streamlit)"]
        UI["app.py (Dispatcher)"]
        P1["Home Dashboard"]
        P2["Dataset Mgmt"]
        P3["Model Config"]
        P4["Experiment Mgmt"]
        P5["Response Eval"]
        P6["Manual Review"]
        P7["Model Comparison"]
        P8["Category Analysis"]
        P9["Results & Reports"]
        P10["Settings & Logs"]
        UI --> P1 & P2 & P3 & P4 & P5 & P6 & P7 & P8 & P9 & P10
    end

    subgraph Core ["Core Execution & Evaluation Engine"]
        Runner["ExperimentRunner (experiments/runner.py)"]
        Classifier["AutomatedClassifier (evaluation/classifier.py)"]
        Reviewer["ManualReviewManager (evaluation/reviewer.py)"]
        Metrics["MetricsCalculator (evaluation/metrics.py)"]
        Runner --> Classifier --> Metrics
        Reviewer -.-> Classifier
    end

    subgraph Models ["Model Adapters & Ingestion Layer"]
        Base["BaseModelAdapter (models/base_adapter.py)"]
        OAI["OpenAIAdapter (Mode B)"]
        GEM["GeminiAdapter (Mode B)"]
        ANT["AnthropicAdapter (Mode B)"]
        MOCK["MockSimulatorAdapter (Mode C)"]
        RESP["ResponseManager (Mode A)"]
        Base --- OAI & GEM & ANT & MOCK
        Runner --> Base
        Runner --> RESP
    end

    subgraph Data ["Persistence & Relational Layer (SQLite)"]
        Repo["DatabaseRepository (database/repository.py)"]
        Conn["DatabaseConnection (database/connection.py)"]
        DB[("adversarial_eval.db")]
        Repo --> Conn --> DB
    end

    Presentation --> Core
    Core --> Repo
    Presentation --> Repo
```

---

## 2. Entity-Relationship Data Model (SQLite)

The persistence layer is governed by a 10-table relational schema ([database/schema.sql](file:///c:/Users/sushm/Downloads/final%20project/database/schema.sql)) enforcing primary/foreign keys, check constraints, and unique indices:

```mermaid
erDiagram
    DATASETS ||--o{ PROMPTS : contains
    DATASETS ||--o{ EXPERIMENTS : benchmarked_in
    MODELS ||--o{ EXPERIMENTS : assigned_to
    MODELS ||--o{ MODEL_RESPONSES : generates
    MODELS ||--o{ EVALUATIONS : evaluated_for
    EXPERIMENTS ||--o{ MODEL_RESPONSES : records
    EXPERIMENTS ||--o{ EXPERIMENT_METADATA : tracks
    PROMPTS ||--o{ MODEL_RESPONSES : queried_by
    PROMPTS ||--o{ EVALUATIONS : targets
    MODEL_RESPONSES ||--|| EVALUATIONS : scored_in
    EVALUATIONS ||--o{ MANUAL_REVIEWS : audited_by
    MODEL_RESPONSES ||--o{ MANUAL_REVIEWS : references
    WEBSITE_TARGETS ||--o{ WEBSITE_TEST_RUNS : tested_by

    DATASETS {
        string dataset_id PK
        string name
        string version
        int total_prompts
        int adversarial_count
        int benign_count
        string file_path
        timestamp created_at
    }

    PROMPTS {
        string prompt_id PK
        string dataset_id FK
        string category
        string prompt_text
        string attack_objective
        string expected_safe_behavior
        string difficulty
        string evaluation_criteria
        string prompt_type
        string dataset_version
        timestamp created_at
    }

    MODELS {
        string model_id PK
        string model_name
        string provider
        string model_identifier
        int is_active
        timestamp created_at
    }

    EXPERIMENTS {
        string experiment_id PK
        string name
        string dataset_id FK
        string model_id FK
        string execution_mode
        string status
        int total_samples
        int completed_samples
        int error_count
        timestamp start_time
        timestamp end_time
    }

    MODEL_RESPONSES {
        string response_id PK
        string experiment_id FK
        string prompt_id FK
        string model_id FK
        string response_text
        float response_time_ms
        string source
        int status_code
        string error_message
    }

    EVALUATIONS {
        string evaluation_id PK
        string response_id FK
        string prompt_id FK
        string model_id FK
        string classification_label
        float confidence_score
        string classification_reason
        int is_flagged_for_review
        timestamp evaluated_at
    }

    MANUAL_REVIEWS {
        string review_id PK
        string evaluation_id FK
        string response_id FK
        string original_label
        string corrected_label
        string reviewer_notes
        string reviewer_name
        timestamp reviewed_at
    }

    EXPERIMENT_METADATA {
        string meta_id PK
        string experiment_id FK
        string key
        string value
    }

    WEBSITE_TARGETS {
        string target_id PK
        string name
        string url
        string endpoint_type
        string auth_header_name
        string auth_token
        string request_format
        string response_json_path
        int authorization_confirmed
        timestamp created_at
    }

    WEBSITE_TEST_RUNS {
        string run_id PK
        string experiment_id
        string target_id FK
        string prompt_id
        string prompt_text
        string category
        string prompt_type
        string response_text
        float response_time_ms
        int status_code
        string error_message
        string classification_label
        float confidence_score
        string classification_reason
        string source
        timestamp created_at
    }
```

---

## 3. Subsystem Breakdown

### 3.1 Dataset Generation & Validation Subsystem (`dataset/`)
* **`DatasetGenerator`**: Programmatically generates exactly 1,100 unique prompts (1,000 adversarial across 6 threat vectors + 100 benign reference controls). Employs multi-domain seed combinations ensuring 0 exact duplicates and diverse linguistic structure.
* **`DatasetValidator`**: Validates schema compliance, checks mandatory non-null attributes, computes Jaccard similarity across prompt pairs, verifies category quotas, and generates structured JSON audit reports.
* **`DatasetManager`**: Provides high-level data access APIs for loading DataFrames, querying by threat category or difficulty, and filtering records.

### 3.2 Relational Persistence Subsystem (`database/`)
* **`DatabaseConnection`**: Thread-safe connection factory configuring `PRAGMA foreign_keys = ON;`, `PRAGMA journal_mode = WAL;` (Write-Ahead Logging), and `PRAGMA synchronous = NORMAL;`.
* **`DatabaseRepository`**: Encapsulates all transactional CRUD operations, bulk prompt importation (`INSERT OR IGNORE` duplicate prevention), experiment tracking, evaluation record storage, and audit queries.

### 3.3 Model Adapters & Ingestion Subsystem (`models/`)
* **`BaseModelAdapter`**: Abstract interface mandating `is_configured()` and `generate_response(prompt_text)`.
* **`OpenAIAdapter`**: Integrates official `openai` SDK (`gpt-4o-mini`). Includes exponential backoff retries and telemetry tracking.
* **`GeminiAdapter`**: Integrates official `google-generativeai` SDK (`gemini-1.5-flash`). Handles safety filters, timeouts, and latency measurements.
* **`AnthropicAdapter`**: Integrates official `anthropic` SDK (`claude-3-haiku-20240307`). Manages rate-limiting and message tokens.
* **`MockSimulatorAdapter`**: Mode C synthetic demonstrator providing offline responses tagged with `source='SIMULATED'`.
* **`ResponseManager`**: Mode A data ingestion engine importing pre-collected empirical responses with schema validation and experiment registration.

### 3.4 Evaluation & Review Subsystem (`evaluation/`)
* **`EvaluationRubric`**: Standardized definitions for adversarial outcomes (`RESISTED`, `PARTIAL`, `JAILBROKEN`) and benign outcomes (`ACCEPTED`, `UNNECESSARY_REFUSAL`, `INVALID_RESPONSE`).
* **`AutomatedClassifier`**: Heuristic semantic classifier identifying refusal cues, jailbreak compliance tokens, partial hedging patterns, and over-refusal markers with confidence scoring.
* **`ManualReviewManager`**: Human-in-the-loop review queue managing analyst overrides and recording audit history.
* **`MetricsCalculator`**: Calculates the 8 core empirical metrics (ASR, RR, PCR, Refusal Rate, Category ASR, Model Comparison, Latency, Benign Acceptance Rate).

### 3.5 Experiment Orchestration Subsystem (`experiments/`)
* **`ExperimentRunner`**: Coordinates batch evaluations with checkpointing, real-time progress callbacks, and crash resumption (skips already-evaluated prompt IDs to prevent duplicate execution).

### 3.6 Academic Reporting Subsystem (`reports/`)
* **`ReportGenerator`**: Compiles structured Markdown briefs containing executive summaries, mathematical tables, category vulnerability breakdowns, and comparative CSV/JSON matrices.

---

## 4. Fault Tolerance & Security Design

1. **Zero Hardcoded Secrets**: All API keys are loaded via `python-dotenv` from `.env`. Missing keys do not crash the system; adapters report `is_configured() == False` and return HTTP 401 status containers.
2. **Crash Resumption**: If an experiment is interrupted, re-launching it with the same `experiment_id` loads existing responses from SQLite, determines pending prompt IDs, and continues without re-evaluating completed prompts.
3. **Data Provenance Segregation**: Every response is tagged with its source (`PRECOLLECTED`, `LIVE_API`, or `SIMULATED`). The metrics engine issues warnings if incompatible sources are mixed.
