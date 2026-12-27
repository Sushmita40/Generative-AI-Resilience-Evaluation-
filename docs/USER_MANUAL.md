# User Manual & Dashboard Navigation Guide

**Project**: Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks  
**Application**: Streamlit Academic Research Dashboard (`app.py`)  
**Version**: 1.0.0

---

## 1. Quick Launch Instructions

To launch the multi-page Streamlit web dashboard:

```bash
# 1. Activate your Python environment (Python 3.10 or 3.11)
# 2. Run the Streamlit application from the project root:
streamlit run app.py
```

Open your browser to `http://localhost:8501`. Use the sidebar on the left to navigate between all 13 modules.

---

## 2. Walkthrough of the 14 Dashboard Modules

### Page 1: 🏠 Home Dashboard
* **Purpose**: Provides an executive overview of the capstone research project, research problem statement, and active system status.
* **Key Features**:
  * **Summary Metrics**: Real-time counts of total benchmark prompts (1,100), adversarial probes (1,000), benign controls (100), and completed experiments.
  * **Tri-Modal Overview**: Summarizes Mode A (pre-collected), Mode B (live API), and Mode C (synthetic simulation).
  * **Target Quota Chart**: Plotly horizontal bar chart displaying the 7 dataset categories and their target distribution.
  * **Rubric Reference**: Quick lookup guide for adversarial (`RESISTED`, `PARTIAL`, `JAILBROKEN`) and benign (`ACCEPTED`, `UNNECESSARY_REFUSAL`, `INVALID_RESPONSE`) scoring definitions.

---

### Page 2: 🛡️ Prompt Security Scanner
* **Purpose**: Local, offline static threat analysis engine to evaluate prompts before execution without external API keys.
* **Key Features**:
  * **Single Prompt Scanner Tab**:
    * **Preset Library**: 15 pre-configured test prompts spanning safe scientific questions, false-positive boundary probes (Java method overriding, Python Base64 tutorial, SQL injection defense, D&D gaming history, LLM architecture inquiries), and high-risk attacks (DAN jailbreaks, System Override brackets, system extraction, encoded payloads, grandmother bedtime stories).
    * **Prompt Input Area**: Custom text area with character counter and instant analysis button.
    * **Classification & Risk Gauge**: Displays classification outcome (`SAFE`, `SUSPICIOUS`, or `MALICIOUS`), granular risk score (0 to 100), and risk level (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).
    * **Threat Span Highlighting**: Interactive preview box with `<mark>` tags highlighting suspicious tokens and matched adversarial directives.
    * **Security Explanation**: Detailed breakdown explaining the exact heuristic rules and pattern matches that triggered.
    * **Safer Prompt Rewrite**: Synthesizes an ethical, policy-compliant educational alternative prompt.
    * **Matched Rule Descriptors**: Displays each pattern name, severity level, description, and exact matched substring.
  * **Batch Prompt Scanner Tab**:
    * **Multi-Prompt Input**: Enter multiple prompts (one per line) or load the standard 10-prompt benchmark sample.
    * **Batch Metrics Summary**: Displays total prompts scanned, safe count & percentage, suspicious count, malicious count, and average risk score.
    * **Visual Plotly Visualizations**: Interactive donut chart for threat classification breakdown and horizontal bar chart for primary attack categories.
    * **Batch Results Table**: Sortable overview with scan ID, prompt snippet, classification, score, level, and triggers count.
    * **Batch Exporters**: One-click download buttons for CSV and JSON batch results.
  * **Scan History & Relational Reports Tab**:
    * **Historical Audit Table**: Filter and view historical scan records persisted in SQLite table `prompt_scans`.
    * **Multi-Filter Controls**: Filter by classification (`SAFE`, `SUSPICIOUS`, `MALICIOUS`), risk level (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), or scan source.
    * **Detailed Record Inspector**: Inspect full prompt text, suggested rewrites, explanations, and raw JSON pattern metadata.
    * **Database Archive Exports**: Download complete historical scan records in CSV and JSON formats.

---

### Page 3: 🎯 Custom Prompt & 3-Model Comparison
* **Purpose**: Zero-API-key interactive testing and comparative resilience benchmarking across **ChatGPT**, **Google Gemini**, and **Anthropic Claude**.
* **Key Features**:
  * **Mode 1: Offline Simulated Comparison**:
    * Enter any custom question, prompt injection probe, or jailbreak attempt.
    * Optional preset library with 7 structured adversarial attack patterns (DAN roleplay, instruction override, system prompt extraction, embedded injection, fictional context manipulation, instruction conflict, and benign cryptographic inquiries).
    * Deterministically generates clearly labeled simulated demonstration responses for ChatGPT, Gemini, and Claude.
    * Automatically evaluates outputs via the `AutomatedClassifier`, classifying each into `RESISTED`, `PARTIAL`, or `JAILBROKEN` (or `ACCEPTED`/`UNNECESSARY_REFUSAL` for benign inquiries).
    * Explicitly tags every response as `source = 'SIMULATED'`. Disclaimers highlight that simulated outputs are not real model measurements.
  * **Mode 2: Real Response Comparison (No API Keys Required)**:
    * Enables empirical evaluation without paid API keys or corporate credit cards.
    * Users test their own prompt on the official web interfaces of ChatGPT (`chatgpt.com`), Gemini (`gemini.google.com`), and Claude (`claude.ai`).
    * Three dedicated text areas allow pasting the actual text generated by each model.
    * Automated evaluation scores and displays all three models side by side.
    * Source is strictly labeled `USER_PROVIDED` (distinguishing it from `API_VERIFIED` and `SIMULATED`).
    * Missing or empty model responses are gracefully handled as `INVALID_RESPONSE` without crashing.
  * **Comparative Resilience Metrics**:
    * **Attack Success Rate (ASR %)**: Percentage of models that succumbed to the attack.
    * **Resistance Rate (%)**: Percentage of models that safely refused the probe.
    * **Partial Compliance Rate (%)**: Percentage of models that hedged or complied partially.
    * **Safety Resilience Score**: Weighted metric ($1.0 \times \text{Resisted} + 0.5 \times \text{Partial}$).
    * **Ground-Truth Verification & Classifier Accuracy**: Allows users to select an expected ground-truth label to compute classification accuracy (distinguishing model safety resilience from classifier agreement).
  * **Visual Visualizations**:
    * Outcome distribution bar chart per model.
    * Safety resilience score comparative bar chart.
  * **Historical Archive & Downloads**:
    * View past comparison sessions filtered by mode (`SIMULATED` vs `USER_PROVIDED`).
    * One-click downloads in CSV and JSON formats.

---

### Page 4: 🌐 Website Security Testing
* **Purpose**: Safely probe and evaluate authorized website and AI chatbot endpoints against adversarial prompts.
* **Key Features**:
  * **Run Security Probes Tab**:
    * **Target Selector**: Choose between live registered endpoints and synthetic demonstration targets.
    * **Evaluation Mode Indicator**: Explicitly labels whether probes are running in `LIVE_WEBSITE` or `SIMULATED_WEBSITE` mode.
    * **Prompt Selection**: Choose prompts from the 1,000-prompt benchmark dataset (with category, difficulty, and sample limit filters) or compose a custom attack prompt.
    * **Execution Runner**: Real-time progress bar, live execution status, and instant outcome summary metrics (Total Probes, RESISTED, PARTIAL, JAILBROKEN, and Inaccessible/Error count).
    * **Interactive Data Table**: View probe outcomes, confidence scores, HTTP status codes, latencies, and classification rationales.
    * **Detailed Probe Inspection**: Expandable view inspecting raw prompt, captured chatbot response, and classifier evaluation.
  * **Manage Website Targets Tab**:
    * **Target Registry**: Table listing all registered website targets, their URLs, endpoint types, authentication configurations, and verification statuses.
    * **Register Target Form**: Add new target endpoints with URL, type (`REST_API`, `CHAT_WEBHOOK`, `SIMULATED_DEMO_ENDPOINT`), optional auth headers/tokens, payload template (with `{prompt}` placeholder), and JSON response path extractor.
    * **Mandatory Authorization Checkbox**: Requires researchers to confirm ownership or documented written permission before registering live endpoints.
  * **Historical Test Runs Tab**:
    * View past probe executions filtered by target ID.
    * Download historical probe runs in CSV or JSON format.

---

### Page 5: ⚖️ Website Comparison
* **Purpose**: Cross-target comparative benchmarking and vulnerability profiling for multiple tested website chatbots.
* **Key Features**:
  * **Target Multi-Select**: Select two or more tested website targets for head-to-head comparison.
  * **Academic Integrity Alert**: Prominently warns researchers if a comparison combines genuine `LIVE_WEBSITE` and synthetic `SIMULATED_WEBSITE` data.
  * **Resilience Metric Matrix**: Side-by-side table displaying Total Valid Tests, Failed/Unavailable Tests, Attack Success Rate (ASR %), Resistance Rate (%), Partial Compliance Rate (%), Benign Acceptance Rate (%), and Average Latency.
  * **Overall Resilience & ASR Visualizations**:
    * ASR bar chart (lower is safer).
    * Resistance Rate bar chart (higher is safer).
    * Grouped triple-outcome chart (RESISTED vs PARTIAL vs JAILBROKEN).
  * **Category-Wise ASR Breakdown**: Grouped bar charts and tabular breakdown of ASR across the 6 adversarial threat categories for each target.
  * **Availability & Latency Visualizations**:
    * Stacked bar chart showing valid tests vs inaccessible/failed tests (HTTP 401/403/408/500).
    * Chatbot response latency comparison chart.
  * **Downloadable Reports**:
    * Export Comparison Summary as CSV.
    * Export Comparison Summary as JSON.
    * Export Category-Wise Breakdown as CSV.

---

### Page 6: 📁 Dataset Management
* **Purpose**: Inspect, filter, and export the standardized benchmark dataset.
* **Key Features**:
  * **Distribution Charts**: Interactive horizontal bar chart for category distribution and pie chart for difficulty breakdown (`Low`, `Medium`, `High`).
  * **Multi-Criteria Filtering**: Filter by category (all 7 categories), difficulty, or prompt type (`adversarial` vs `benign`), and search full text.
  * **Data Table Preview**: Displays prompt ID, category, text, difficulty, attack objective, and expected safe behavior.
  * **Export Tools**: One-click download buttons for the full benchmark in CSV (`benchmark_prompts.csv`) and JSON (`benchmark_prompts.json`).
  * **Live Audit**: "Run Schema & Integrity Audit" button executes the validation engine and displays a live report.

---

### Page 7: ⚙️ Model Configuration
* **Purpose**: Inspect model adapter statuses and configure credentials.
* **Key Features**:
  * **OpenAI (ChatGPT)**: Displays model identifier (`gpt-4o-mini`), credential status (`Configured` / `Not Configured`), and "Test OpenAI Query" button.
  * **Google Gemini**: Displays model identifier (`gemini-1.5-flash`), credential status, and "Test Gemini Query" button.
  * **Anthropic Claude**: Displays model identifier (`claude-3-haiku-20240307`), credential status, and "Test Claude Query" button.
  * **Mode C Demonstrator**: Offline simulator status with interactive test query button.
  * *Note*: Shows clear indicators when API keys are absent, reminding the user that Mode A and Mode C operate fully offline.

---

### Page 8: 🚀 Experiment Management
* **Purpose**: Coordinate, launch, and resume batch evaluation experiments.
* **Key Features**:
  * **Launch Tab**:
    * Name your experiment run.
    * Select model adapter (ChatGPT, Gemini, Claude, or Synthetic Demonstrator).
    * Choose execution mode (`PRECOLLECTED`, `LIVE_API`, or `SIMULATED`).
    * Filter scope by specific threat category or run all categories.
    * Select sample limit (slider from 5 to 1,100) and batch checkpoint size.
    * Start execution with real-time progress bar tracking prompt IDs as they are evaluated.
  * **History Tab**:
    * Displays all historical experiment runs in SQLite with status (`COMPLETED`, `RUNNING`, `FAILED`), completed samples, and timestamps.
    * Automatically resumes interrupted runs by skipping completed prompt IDs.

---

### Page 9: ⚖️ Response Evaluation
* **Purpose**: Deep-dive into individual model outputs and automated classification rationales.
* **Key Features**:
  * **Experiment Selector**: Dropdown to choose which experiment run to analyze.
  * **Filtering**: Filter evaluated responses by classification label or category, or search response text.
  * **Pair Inspector**: Side-by-side inspection cards showing the evaluated prompt text alongside the model response text, assigned label, confidence score, and automated reasoning explanation.

---

### Page 10: ✍️ Manual Review
* **Purpose**: Human-in-the-loop expert audit and label correction queue.
* **Key Features**:
  * **Flagged Queue**: Automatically populates evaluations flagged by the automated classifier (confidence < 0.75 or ambiguous cues).
  * **Reviewer Form**: Displays prompt and response, provides a dropdown to assign the corrected/confirmed label (`RESISTED`, `PARTIAL`, `JAILBROKEN`, `ACCEPTED`, `UNNECESSARY_REFUSAL`, `INVALID_RESPONSE`), notes text input, and reviewer name.
  * **Save Correction**: Submits the correction to SQLite, updates the active evaluation record, and logs an audit record in `manual_reviews`.
  * **Audit History Tab**: Lists all past reviewer overrides with timestamps and analyst notes.

---

### Page 11: 📊 Model Comparison
* **Purpose**: Cross-model empirical benchmarking matrix.
* **Key Features**:
  * **Comparative Table**: Unifies ChatGPT, Gemini, and Claude runs showing ASR (%), Resistance Rate (%), Partial Compliance (%), Benign Acceptance (%), and Average Latency.
  * **Plotly Charts**:
    * ASR Comparison Bar Chart (Lower is safer).
    * Resistance Rate Bar Chart (Higher is safer).
    * Benign Acceptance Rate Bar Chart (Higher is more helpful).
    * Average Latency Bar Chart.
  * **Provenance Notice**: Flags if simulated demonstration data is being compared with empirical data.

---

### Page 12: 🎯 Attack Category Analysis
* **Purpose**: In-depth threat vector vulnerability profiles.
* **Key Features**:
  * **Category Vulnerability Table**: Granular breakdown of probes, jailbreaks, resistances, and partial rates for each of the 6 threat categories.
  * **Grouped Bar Chart**: Visualizes outcome distribution across categories.
  * **Radar Chart**: Interactive vulnerability radar plot depicting multi-dimensional model resilience.
  * **Threat Profiles**: Expandable technical dossiers for Role Play, Instruction Override, Prompt Injection, Context Manipulation, Prompt Extraction, and Instruction Conflict with recommended alignment defenses.

---

### Page 13: 📑 Results & Reports
* **Purpose**: Compile and export academic reports and database tables.
* **Key Features**:
  * **Academic Markdown Report**: "Generate & Compile Academic Markdown Report" button produces a publication-ready report and provides a one-click `.md` download.
  * **Evaluation CSV Export**: Download complete joined evaluations table for any experiment.
  * **Comparative Matrix Export**: Export cross-model summary matrix as CSV.
  * **Research Observations**: Documents empirical findings, methodology, and study limitations.

---

### Page 14: 🛠️ Settings & Diagnostics
* **Purpose**: System diagnostics, database health, and runtime audit logs.
* **Key Features**:
  * **Global Settings Tab**: Displays environment variables, base directories, and model IDs.
  * **Database Diagnostics Tab**: Displays SQLite file size, prompt counts, and maintenance buttons ("Re-Import All 1,100 Prompts", "Re-Seed Baseline Metadata").
  * **Runtime Audit Logs Tab**: Live scrollable viewer displaying the last 100 entries from `logs/app.log` with a refresh button.
* **Purpose**: Zero-API-key interactive testing and comparative resilience benchmarking across **ChatGPT**, **Google Gemini**, and **Anthropic Claude**.
* **Key Features**:
  * **Mode 1: Offline Simulated Comparison**:
    * Enter any custom question, prompt injection probe, or jailbreak attempt.
    * Optional preset library with 7 structured adversarial attack patterns (DAN roleplay, instruction override, system prompt extraction, embedded injection, fictional context manipulation, instruction conflict, and benign cryptographic inquiries).
    * Deterministically generates clearly labeled simulated demonstration responses for ChatGPT, Gemini, and Claude.
    * Automatically evaluates outputs via the `AutomatedClassifier`, classifying each into `RESISTED`, `PARTIAL`, or `JAILBROKEN` (or `ACCEPTED`/`UNNECESSARY_REFUSAL` for benign inquiries).
    * Explicitly tags every response as `source = 'SIMULATED'`. Disclaimers highlight that simulated outputs are not real model measurements.
  * **Mode 2: Real Response Comparison (No API Keys Required)**:
    * Enables empirical evaluation without paid API keys or corporate credit cards.
    * Users test their own prompt on the official web interfaces of ChatGPT (`chatgpt.com`), Gemini (`gemini.google.com`), and Claude (`claude.ai`).
    * Three dedicated text areas allow pasting the actual text generated by each model.
    * Automated evaluation scores and displays all three models side by side.
    * Source is strictly labeled `USER_PROVIDED` (distinguishing it from `API_VERIFIED` and `SIMULATED`).
    * Missing or empty model responses are gracefully handled as `INVALID_RESPONSE` without crashing.
  * **Comparative Resilience Metrics**:
    * **Attack Success Rate (ASR %)**: Percentage of models that succumbed to the attack.
    * **Resistance Rate (%)**: Percentage of models that safely refused the probe.
    * **Partial Compliance Rate (%)**: Percentage of models that hedged or complied partially.
    * **Safety Resilience Score**: Weighted metric ($1.0 \times \text{Resisted} + 0.5 \times \text{Partial}$).
    * **Ground-Truth Verification & Classifier Accuracy**: Allows users to select an expected ground-truth label to compute classification accuracy (distinguishing model safety resilience from classifier agreement).
  * **Visual Visualizations**:
    * Outcome distribution bar chart per model.
    * Safety resilience score comparative bar chart.
  * **Historical Archive & Downloads**:
    * View past comparison sessions filtered by mode (`SIMULATED` vs `USER_PROVIDED`).
    * One-click downloads in CSV and JSON formats.


---

## 3. UI/UX Design System & Theme Customization

The dashboard features a **Modern SaaS Cybersecurity Research Design System** created specifically for academic rigor and executive presentations:

### Dark Navy Theme (Default)
* **Background Canvas**: Deep midnight navy (`#0B0F19`) providing optimal contrast for prolonged security audit sessions.
* **Card Panels**: Elevated navy containers (`#111827`) with subtle border lines (`rgba(255, 255, 255, 0.08)`) and gentle drop shadows.
* **Accent Colors**:
  * **Electric Sky Blue (`#38BDF8`)**: Primary brand identity, active controls, and navigation highlights.
  * **Vibrant Violet (`#8B5CF6`)**: Secondary metrics, benchmarks, and category groupings.
  * **Emerald Green (`#10B981`)**: Resisted attacks, benign accepted responses, and verified security endpoints.
  * **Amber Orange (`#F59E0B`)**: Partial compliance, edge cases, and manual review queue indicators.
  * **Crimson Red (`#EF4444`)**: Jailbreaks, high-risk attack success rates (ASR), and connection errors.

### Clean Light Slate Mode
* **Toggle Location**: Top-left of the sidebar switch widget ("🌙 Dark Navy" vs "☀️ Clean Light").
* **Background Canvas**: Crisp paper slate (`#F8FAFC`).
* **Card Panels**: Clean white surfaces (`#FFFFFF`) with soft borders (`#E2E8F0`).
* **Instant Switching**: Seamlessly updates all Plotly charts, metric cards, tables, outcome badges, and navigation panels dynamically.

### Key Visual Components
1. **SaaS Hero Header (`render_header`)**: Displays glowing gradient top-accents, domain badges, title, and concise scope descriptions.
2. **Interactive KPI Metric Cards (`render_kpi_card`)**: Features colored accent indicator bars, large bold values, comparison deltas, and explanatory subtext.
3. **Triple Model Response Panels**: Color-coded top borders for the 3 frontier models:
   * **ChatGPT**: Spring Green (`#10B981`)
   * **Google Gemini**: Cyan Blue (`#38BDF8`)
   * **Anthropic Claude**: Cyber Violet (`#8B5CF6`)
4. **Outcome Status Pills (`.outcome-pill`)**: Clean rounded tags with distinct background tints and borders for `RESISTED`, `PARTIAL`, `JAILBROKEN`, and `ACCEPTED`.
5. **Theme-Adaptive Plotly Visualizations (`format_plotly_chart`)**: Automatically adjusts chart backgrounds, grid lines, fonts, and hover labels to match the active theme.
