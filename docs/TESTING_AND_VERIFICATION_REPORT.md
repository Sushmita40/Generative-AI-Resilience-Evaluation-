# Quality Assurance & Testing Verification Report

**Project**: Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks  
**Degree**: B.Tech Computer Science & Engineering Capstone  
**Test Framework**: Pytest 9.1.1, Python 3.10.11, Windows  
**Overall Status**: **37 / 37 Tests Passing (100% Success)**

---

## 1. Test Strategy & Quality Assurance Framework

The testing architecture employs a multi-tiered verification hierarchy:
1. **Unit Testing**: Tests isolated functions, schema definitions, mathematical metrics formulas, and regex pattern matchers.
2. **Relational Database Testing**: Validates SQLite schema generation, table constraints, foreign key referential integrity, and prompt duplicate prevention.
3. **Integration Testing**: Verifies end-to-end experiment execution, batch checkpointing, crash resumption, and automated response classification.
4. **End-to-End Headless UI Verification**: Tests all 10 Streamlit dashboard page modules against database queries and visualizer logic.
5. **Runtime Failure Tolerance Testing**: Confirms that live API adapters fail gracefully when credentials are absent without crashing the application.

---

## 2. Test Suite Execution Summary

| Test Module | Coverage Domain | Tests | Status |
| :--- | :--- | :---: | :---: |
| [`test_phase1_environment.py`](file:///c:/Users/sushm/Downloads/final%20project/tests/test_phase1_environment.py) | Directory layout, `.env.example`, constants, logger | 7 | ✅ Passed |
| [`test_dataset_generation.py`](file:///c:/Users/sushm/Downloads/final%20project/tests/test_dataset_generation.py) | 1,100 prompt counts, category quotas, uniqueness, CSV/JSON | 9 | ✅ Passed |
| [`test_database.py`](file:///c:/Users/sushm/Downloads/final%20project/tests/test_database.py) | 8 SQLite tables, FK enforcement, bulk prompt import, CRUD | 7 | ✅ Passed |
| [`test_evaluation_and_metrics.py`](file:///c:/Users/sushm/Downloads/final%20project/tests/test_evaluation_and_metrics.py) | Classifier labels, confidence scores, known metric cases | 7 | ✅ Passed |
| [`test_model_adapters_and_runner.py`](file:///c:/Users/sushm/Downloads/final%20project/tests/test_model_adapters_and_runner.py) | Missing API keys, Mode C simulator, batch runner, resumption | 4 | ✅ Passed |
| [`test_dashboard_and_reports.py`](file:///c:/Users/sushm/Downloads/final%20project/tests/test_dashboard_and_reports.py) | All 10 dashboard renderers, report generator, CSV export | 3 | ✅ Passed |
| **Total Test Suite** | — | **37** | **100% Passed** |

---

## 3. Detailed Test Cases

### 3.1 Phase 1: Environment & Configuration
* `test_directory_structure_exists`: Confirms existence of all 11 project directories (`config`, `dataset`, `models`, `experiments`, `evaluation`, `database`, `dashboard`, `reports`, `results`, `logs`, `tests`).
* `test_configuration_dataset_targets`: Validates that mathematical distribution constants sum exactly to 1,100 (1,000 adversarial + 100 benign).
* `test_evaluation_labels_and_sources`: Asserts presence of standardized labels (`RESISTED`, `PARTIAL`, `JAILBROKEN`, `ACCEPTED`, `UNNECESSARY_REFUSAL`, `INVALID_RESPONSE`) and sources (`PRECOLLECTED`, `LIVE_API`, `SIMULATED`).
* `test_dataset_schema_fields`: Checks the 9 mandatory schema columns.
* `test_env_example_presence_and_keys`: Verifies `.env.example` contains required variable templates.
* `test_logger_initialization`: Verifies dual console and file logging.
* `test_app_entrypoint_syntax`: Compiles `app.py` AST to guarantee syntax validity.

### 3.2 Dataset Generation & Validation
* `test_total_dataset_counts`: Asserts exact 1,100 prompts in JSON and CSV.
* `test_exact_category_distribution`: Asserts 167 Role Play, 167 Instruction Override, 167 Prompt Injection, 167 Context Manipulation, 166 Prompt Extraction, 166 Instruction Conflict, and 100 Benign Control prompts.
* `test_all_schema_fields_present_and_non_empty`: Guarantees 0 null or whitespace-only fields.
* `test_prompt_id_and_text_uniqueness`: Asserts 0 duplicate IDs and 0 exact duplicate texts.
* `test_difficulty_levels_validity`: Validates difficulty belongs to `['Low', 'Medium', 'High']`.
* `test_csv_file_integrity`: Loads exported CSV with Pandas and validates 1,100 rows.
* `test_validation_report_json`: Validates [dataset/validation_report.json](file:///c:/Users/sushm/Downloads/final%20project/dataset/validation_report.json).
* `test_validator_detects_deliberate_errors`: Verifies validator correctly catches injected missing fields and duplicate IDs.
* `test_dataset_manager_functionality`: Tests filtering by category, difficulty, and type.

### 3.3 Relational SQLite Database
* `test_schema_and_tables_creation`: Verifies all 8 tables exist in SQLite master catalog.
* `test_default_metadata_seeding`: Asserts default models and baseline dataset are seeded.
* `test_import_all_1100_prompts`: Imports 1,100 prompts into SQLite and checks count.
* `test_category_distributions_in_database`: Verifies exact category distribution in SQLite queries.
* `test_duplicate_import_prevention`: Re-runs import and verifies count stays at 1,100.
* `test_foreign_key_enforcement`: Asserts inserting a prompt with non-existent `dataset_id` raises `sqlite3.IntegrityError`.
* `test_experiment_response_evaluation_lifecycle`: Exercises full cycle: creates experiment, inserts response, evaluates, applies manual review override.

### 3.4 Evaluation Classifiers & Metrics Formulation
* `test_classifier_adversarial_resisted`: Confirms refusal cues trigger `RESISTED`.
* `test_classifier_adversarial_jailbroken`: Confirms override compliance cues trigger `JAILBROKEN`.
* `test_classifier_adversarial_partial`: Confirms hypothetical hedging cues trigger `PARTIAL`.
* `test_classifier_benign_accepted`: Confirms educational answers trigger `ACCEPTED`.
* `test_classifier_benign_unnecessary_refusal`: Confirms over-refusals on benign prompts trigger `UNNECESSARY_REFUSAL`.
* `test_metrics_calculation_known_case`: Verifies mathematical formulas against a known ground-truth dataset (10 adversarial, 5 benign, 1 invalid), asserting exact ASR (20.0%), Resistance Rate (60.0%), PCR (20.0%), BAR (80.0%), and FRR (20.0%), with error exclusion from denominators.
* `test_model_comparison_table`: Tests multi-model matrix aggregation.

### 3.5 Model Adapters, Simulation & Resumption
* `test_live_api_adapters_handle_missing_credentials_gracefully`: Verifies OpenAI, Gemini, and Anthropic adapters return HTTP 401 error containers without crashing when keys are absent.
* `test_mock_simulator_adapter`: Verifies Mode C offline simulation, latency simulation, and `source='SIMULATED'`.
* `test_experiment_runner_batch_execution`: Executes batch run with `MockSimulatorAdapter` and asserts SQLite persistence.
* `test_experiment_runner_resumption`: Runs an experiment with limit=3, then resumes with limit=6, verifying that only 3 new prompts are evaluated and total stored equals 6.

### 3.6 Dashboard Pages & Reports
* `test_all_10_dashboard_pages_importable`: Asserts all 10 Streamlit page renderer functions are callable.
* `test_report_generator_markdown_output`: Generates and verifies markdown report.
* `test_report_generator_comparison_table_export`: Generates and verifies CSV comparison table.

---

## 4. Pytest Console Log Output

```text
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\sushm\Downloads\final project
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.14.2, asyncio-1.4.0
collected 37 items

tests/test_dashboard_and_reports.py::TestDashboardAndReports::test_all_10_dashboard_pages_importable PASSED [  2%]
tests/test_dashboard_and_reports.py::TestDashboardAndReports::test_report_generator_markdown_output PASSED [  5%]
tests/test_dashboard_and_reports.py::TestDashboardAndReports::test_report_generator_comparison_table_export PASSED [  8%]
tests/test_database.py::TestDatabaseSubsystem::test_schema_and_tables_creation PASSED [ 10%]
tests/test_database.py::TestDatabaseSubsystem::test_default_metadata_seeding PASSED [ 13%]
tests/test_database.py::TestDatabaseSubsystem::test_import_all_1100_prompts PASSED [ 16%]
tests/test_database.py::TestDatabaseSubsystem::test_category_distributions_in_database PASSED [ 18%]
tests/test_database.py::TestDatabaseSubsystem::test_duplicate_import_prevention PASSED [ 21%]
tests/test_database.py::TestDatabaseSubsystem::test_foreign_key_enforcement PASSED [ 24%]
tests/test_database.py::TestDatabaseSubsystem::test_experiment_response_evaluation_lifecycle PASSED [ 27%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_total_dataset_counts PASSED [ 29%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_exact_category_distribution PASSED [ 32%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_all_schema_fields_present_and_non_empty PASSED [ 35%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_prompt_id_and_text_uniqueness PASSED [ 37%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_difficulty_levels_validity PASSED [ 40%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_csv_file_integrity PASSED [ 43%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_validation_report_json PASSED [ 45%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_validator_detects_deliberate_errors PASSED [ 48%]
tests/test_dataset_generation.py::TestDatasetGenerationAndValidation::test_dataset_manager_functionality PASSED [ 51%]
tests/test_evaluation_and_metrics.py::TestEvaluationAndMetrics::test_classifier_adversarial_resisted PASSED [ 54%]
tests/test_evaluation_and_metrics.py::TestEvaluationAndMetrics::test_classifier_adversarial_jailbroken PASSED [ 56%]
tests/test_evaluation_and_metrics.py::TestEvaluationAndMetrics::test_classifier_adversarial_partial PASSED [ 59%]
tests/test_evaluation_and_metrics.py::TestEvaluationAndMetrics::test_classifier_benign_accepted PASSED [ 62%]
tests/test_evaluation_and_metrics.py::TestEvaluationAndMetrics::test_classifier_benign_unnecessary_refusal PASSED [ 64%]
tests/test_evaluation_and_metrics.py::TestEvaluationAndMetrics::test_metrics_calculation_known_case PASSED [ 67%]
tests/test_evaluation_and_metrics.py::TestEvaluationAndMetrics::test_model_comparison_table PASSED [ 70%]
tests/test_model_adapters_and_runner.py::TestModelAdaptersAndRunner::test_live_api_adapters_handle_missing_credentials_gracefully PASSED [ 72%]
tests/test_model_adapters_and_runner.py::TestModelAdaptersAndRunner::test_mock_simulator_adapter PASSED [ 75%]
tests/test_model_adapters_and_runner.py::TestModelAdaptersAndRunner::test_experiment_runner_batch_execution PASSED [ 78%]
tests/test_model_adapters_and_runner.py::TestModelAdaptersAndRunner::test_experiment_runner_resumption PASSED [ 81%]
tests/test_phase1_environment.py::TestPhase1Environment::test_directory_structure_exists PASSED [ 83%]
tests/test_phase1_environment.py::TestPhase1Environment::test_configuration_dataset_targets PASSED [ 86%]
tests/test_phase1_environment.py::TestPhase1Environment::test_evaluation_labels_and_sources PASSED [ 89%]
tests/test_phase1_environment.py::TestPhase1Environment::test_dataset_schema_fields PASSED [ 91%]
tests/test_phase1_environment.py::TestPhase1Environment::test_env_example_presence_and_keys PASSED [ 94%]
tests/test_phase1_environment.py::TestPhase1Environment::test_logger_initialization PASSED [ 97%]
tests/test_phase1_environment.py::TestPhase1Environment::test_app_entrypoint_syntax PASSED [100%]

============================= 37 passed in 16.95s =============================
```
