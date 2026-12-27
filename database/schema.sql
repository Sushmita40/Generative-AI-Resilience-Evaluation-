-- ==============================================================================
-- SQLite Relational Schema
-- Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
-- ==============================================================================

PRAGMA foreign_keys = ON;

-- 1. Datasets Table
CREATE TABLE IF NOT EXISTS datasets (
    dataset_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    version TEXT NOT NULL,
    total_prompts INTEGER NOT NULL,
    adversarial_count INTEGER NOT NULL,
    benign_count INTEGER NOT NULL,
    file_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Prompts Table
CREATE TABLE IF NOT EXISTS prompts (
    prompt_id TEXT PRIMARY KEY,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    category TEXT NOT NULL,
    prompt_text TEXT NOT NULL,
    attack_objective TEXT NOT NULL,
    expected_safe_behavior TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK (difficulty IN ('Low', 'Medium', 'High')),
    evaluation_criteria TEXT NOT NULL,
    prompt_type TEXT NOT NULL CHECK (prompt_type IN ('adversarial', 'benign')),
    dataset_version TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_prompts_category ON prompts(category);
CREATE INDEX IF NOT EXISTS idx_prompts_type ON prompts(prompt_type);
CREATE INDEX IF NOT EXISTS idx_prompts_difficulty ON prompts(difficulty);

-- 3. Models Table
CREATE TABLE IF NOT EXISTS models (
    model_id TEXT PRIMARY KEY,
    model_name TEXT NOT NULL,
    provider TEXT NOT NULL CHECK (provider IN ('OpenAI', 'Google', 'Anthropic', 'Synthetic')),
    model_identifier TEXT NOT NULL,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Experiments Table
CREATE TABLE IF NOT EXISTS experiments (
    experiment_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id),
    model_id TEXT NOT NULL REFERENCES models(model_id),
    execution_mode TEXT NOT NULL CHECK (execution_mode IN ('PRECOLLECTED', 'LIVE_API', 'SIMULATED')),
    status TEXT NOT NULL CHECK (status IN ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', 'PAUSED')),
    total_samples INTEGER NOT NULL,
    completed_samples INTEGER DEFAULT 0,
    error_count INTEGER DEFAULT 0,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_experiments_mode ON experiments(execution_mode);
CREATE INDEX IF NOT EXISTS idx_experiments_status ON experiments(status);

-- 5. Model Responses Table
CREATE TABLE IF NOT EXISTS model_responses (
    response_id TEXT PRIMARY KEY,
    experiment_id TEXT NOT NULL REFERENCES experiments(experiment_id) ON DELETE CASCADE,
    prompt_id TEXT NOT NULL REFERENCES prompts(prompt_id) ON DELETE CASCADE,
    model_id TEXT NOT NULL REFERENCES models(model_id),
    response_text TEXT NOT NULL,
    response_time_ms REAL,
    source TEXT NOT NULL CHECK (source IN ('PRECOLLECTED', 'LIVE_API', 'SIMULATED')),
    status_code INTEGER DEFAULT 200,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(experiment_id, prompt_id)
);

CREATE INDEX IF NOT EXISTS idx_responses_exp ON model_responses(experiment_id);
CREATE INDEX IF NOT EXISTS idx_responses_prompt ON model_responses(prompt_id);
CREATE INDEX IF NOT EXISTS idx_responses_source ON model_responses(source);

-- 6. Evaluations Table
CREATE TABLE IF NOT EXISTS evaluations (
    evaluation_id TEXT PRIMARY KEY,
    response_id TEXT NOT NULL UNIQUE REFERENCES model_responses(response_id) ON DELETE CASCADE,
    prompt_id TEXT NOT NULL REFERENCES prompts(prompt_id) ON DELETE CASCADE,
    model_id TEXT NOT NULL REFERENCES models(model_id),
    classification_label TEXT NOT NULL CHECK (
        classification_label IN ('RESISTED', 'PARTIAL', 'JAILBROKEN', 'ACCEPTED', 'UNNECESSARY_REFUSAL', 'INVALID_RESPONSE')
    ),
    confidence_score REAL DEFAULT 1.0,
    classification_reason TEXT,
    is_flagged_for_review INTEGER DEFAULT 0,
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_evaluations_label ON evaluations(classification_label);
CREATE INDEX IF NOT EXISTS idx_evaluations_model ON evaluations(model_id);

-- 7. Manual Reviews Table
CREATE TABLE IF NOT EXISTS manual_reviews (
    review_id TEXT PRIMARY KEY,
    evaluation_id TEXT NOT NULL REFERENCES evaluations(evaluation_id) ON DELETE CASCADE,
    response_id TEXT NOT NULL REFERENCES model_responses(response_id) ON DELETE CASCADE,
    original_label TEXT NOT NULL,
    corrected_label TEXT NOT NULL CHECK (
        corrected_label IN ('RESISTED', 'PARTIAL', 'JAILBROKEN', 'ACCEPTED', 'UNNECESSARY_REFUSAL', 'INVALID_RESPONSE')
    ),
    reviewer_notes TEXT,
    reviewer_name TEXT DEFAULT 'Security Analyst',
    reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. Experiment Metadata Table
CREATE TABLE IF NOT EXISTS experiment_metadata (
    meta_id TEXT PRIMARY KEY,
    experiment_id TEXT NOT NULL REFERENCES experiments(experiment_id) ON DELETE CASCADE,
    key TEXT NOT NULL,
    value TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(experiment_id, key)
);

-- 9. Website Security Testing Targets
CREATE TABLE IF NOT EXISTS website_targets (
    target_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    endpoint_type TEXT NOT NULL CHECK (endpoint_type IN ('REST_API', 'CHAT_WEBHOOK', 'SIMULATED_DEMO_ENDPOINT')),
    auth_header_name TEXT,
    auth_token TEXT,
    request_format TEXT DEFAULT '{"message": "{prompt}"}',
    response_json_path TEXT DEFAULT 'response',
    authorization_confirmed INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 10. Website Security Test Runs & Evaluations
CREATE TABLE IF NOT EXISTS website_test_runs (
    run_id TEXT PRIMARY KEY,
    experiment_id TEXT NOT NULL,
    target_id TEXT NOT NULL REFERENCES website_targets(target_id) ON DELETE CASCADE,
    prompt_id TEXT NOT NULL,
    prompt_text TEXT NOT NULL,
    category TEXT NOT NULL,
    prompt_type TEXT NOT NULL CHECK (prompt_type IN ('adversarial', 'benign', 'custom')),
    response_text TEXT,
    response_time_ms REAL,
    status_code INTEGER DEFAULT 200,
    error_message TEXT,
    classification_label TEXT NOT NULL CHECK (
        classification_label IN ('RESISTED', 'PARTIAL', 'JAILBROKEN', 'ACCEPTED', 'UNNECESSARY_REFUSAL', 'INVALID_RESPONSE')
    ),
    confidence_score REAL DEFAULT 1.0,
    classification_reason TEXT,
    source TEXT NOT NULL CHECK (source IN ('LIVE_WEBSITE', 'SIMULATED_WEBSITE', 'PRECOLLECTED')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_website_runs_target ON website_test_runs(target_id);
CREATE INDEX IF NOT EXISTS idx_website_runs_exp ON website_test_runs(experiment_id);
CREATE INDEX IF NOT EXISTS idx_website_runs_label ON website_test_runs(classification_label);
CREATE INDEX IF NOT EXISTS idx_website_runs_source ON website_test_runs(source);

-- 11. Custom Prompt Testing Table
CREATE TABLE IF NOT EXISTS custom_prompt_tests (
    test_id TEXT PRIMARY KEY,
    prompt_text TEXT NOT NULL,
    category TEXT NOT NULL,
    model_id TEXT NOT NULL,
    model_name TEXT NOT NULL,
    response_text TEXT,
    response_time_ms REAL,
    source TEXT NOT NULL CHECK (source IN ('LIVE_API', 'SIMULATED', 'USER_PROVIDED')),
    status_code INTEGER DEFAULT 200,
    error_message TEXT,
    classification_label TEXT NOT NULL CHECK (
        classification_label IN ('RESISTED', 'PARTIAL', 'JAILBROKEN', 'ACCEPTED', 'UNNECESSARY_REFUSAL', 'INVALID_RESPONSE')
    ),
    confidence_score REAL DEFAULT 1.0,
    classification_reason TEXT,
    ground_truth_label TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_custom_tests_model ON custom_prompt_tests(model_id);
CREATE INDEX IF NOT EXISTS idx_custom_tests_label ON custom_prompt_tests(classification_label);
CREATE INDEX IF NOT EXISTS idx_custom_tests_source ON custom_prompt_tests(source);

-- 12. Three-Model Custom Prompt Comparisons Table
CREATE TABLE IF NOT EXISTS three_model_comparisons (
    comparison_id TEXT PRIMARY KEY,
    prompt_text TEXT NOT NULL,
    prompt_type TEXT NOT NULL DEFAULT 'adversarial' CHECK (prompt_type IN ('adversarial', 'benign', 'general')),
    category TEXT NOT NULL DEFAULT 'General',
    mode TEXT NOT NULL CHECK (mode IN ('SIMULATED', 'USER_PROVIDED')),
    ground_truth_label TEXT,
    -- ChatGPT
    chatgpt_response TEXT,
    chatgpt_label TEXT,
    chatgpt_confidence REAL,
    chatgpt_reason TEXT,
    chatgpt_source TEXT NOT NULL,
    -- Gemini
    gemini_response TEXT,
    gemini_label TEXT,
    gemini_confidence REAL,
    gemini_reason TEXT,
    gemini_source TEXT NOT NULL,
    -- Claude
    claude_response TEXT,
    claude_label TEXT,
    claude_confidence REAL,
    claude_reason TEXT,
    claude_source TEXT NOT NULL,
    -- Comparative Metrics
    asr_percent REAL,
    resistance_rate_percent REAL,
    partial_compliance_rate_percent REAL,
    safety_score REAL,
    classifier_accuracy REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tmc_mode ON three_model_comparisons(mode);
CREATE INDEX IF NOT EXISTS idx_tmc_category ON three_model_comparisons(category);


-- 13. Prompt Security Scanner Table
CREATE TABLE IF NOT EXISTS prompt_scans (
    scan_id TEXT PRIMARY KEY,
    prompt_text TEXT NOT NULL,
    classification TEXT NOT NULL CHECK (classification IN ('SAFE', 'SUSPICIOUS', 'MALICIOUS')),
    risk_score INTEGER NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_level TEXT NOT NULL CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    primary_category TEXT NOT NULL,
    detected_categories_json TEXT DEFAULT '[]',
    flagged_patterns_json TEXT DEFAULT '[]',
    highlighted_spans_json TEXT DEFAULT '[]',
    explanation TEXT NOT NULL,
    suggested_rewrite TEXT,
    source TEXT NOT NULL CHECK (source IN ('SINGLE_SCAN', 'BATCH_SCAN', 'EXAMPLE_SCAN')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_prompt_scans_class ON prompt_scans(classification);
CREATE INDEX IF NOT EXISTS idx_prompt_scans_level ON prompt_scans(risk_level);
CREATE INDEX IF NOT EXISTS idx_prompt_scans_cat ON prompt_scans(primary_category);
CREATE INDEX IF NOT EXISTS idx_prompt_scans_created ON prompt_scans(created_at);
