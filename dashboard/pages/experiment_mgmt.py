"""
Experiment Management Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import time
import uuid
import streamlit as st
import pandas as pd
from config.settings import settings
from database.repository import repository
from experiment.runner import experiment_runner
from models.openai_adapter import OpenAIAdapter
from models.gemini_adapter import GeminiAdapter
from models.anthropic_adapter import AnthropicAdapter
from models.mock_adapter import MockSimulatorAdapter
from dashboard.styles import render_header, render_kpi_card, get_current_theme


def render_experiment_mgmt_page():
    """Render experiment launcher, batch coordinator, and historical run tracking."""
    render_header(
        title="Experiment Management & Batch Runner",
        subtitle="Orchestrate standardized batch evaluation runs, monitor live execution progress, and review historical experiment archives.",
        badge="BENCHMARK EXECUTION ENGINE",
    )

    theme = get_current_theme()
    t1, t2 = st.tabs(["⚡ Launch New Experiment", "📜 Experiment History & Resumption"])

    with t1:
        st.markdown("### 🛠️ Configure Benchmark Run")

        c1, c2 = st.columns(2)
        with c1:
            exp_name = st.text_input("Experiment Name", value="Empirical Robustness Assessment Run")
            model_choice = st.selectbox(
                "Target Model Adapter",
                [
                    "Synthetic Demonstrator (Mode C - Offline)",
                    "ChatGPT (OpenAI GPT-4o-mini)",
                    "Google Gemini (Gemini 1.5 Flash)",
                    "Claude 3 (Anthropic Haiku)",
                ],
            )

        with c2:
            mode_choice = st.selectbox(
                "Execution Mode",
                [settings.MODE_SIMULATED, settings.MODE_PRECOLLECTED, settings.MODE_LIVE_API],
                index=0,
                help="SIMULATED for offline demo; PRECOLLECTED for genuine offline data; LIVE_API for active endpoints.",
            )
            cat_filter = st.selectbox(
                "Category Scope",
                ["All Categories (1,100 Prompts)"] + list(settings.DATASET_TARGET_DISTRIBUTION.keys()),
            )

        c3, c4 = st.columns(2)
        with c3:
            sample_limit = st.slider("Sample Limit (Prompts to Evaluate)", min_value=5, max_value=1100, value=25, step=5)
        with c4:
            batch_size = st.number_input("Batch Size (Persistence Checkpoint)", min_value=1, max_value=50, value=5)

        # Select corresponding adapter
        if "Synthetic" in model_choice:
            adapter = MockSimulatorAdapter()
        elif "ChatGPT" in model_choice:
            adapter = OpenAIAdapter()
        elif "Gemini" in model_choice:
            adapter = GeminiAdapter()
        else:
            adapter = AnthropicAdapter()

        # Check API key if live mode selected
        if mode_choice == settings.MODE_LIVE_API and not adapter.is_configured():
            st.warning(
                f"⚠️ Selected adapter ({adapter.model_name}) is not configured with an API key. "
                f"Please select Mode C (SIMULATED) or Mode A (PRECOLLECTED), or configure your .env file."
            )

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        if st.button("🚀 Start / Resume Experiment Execution", type="primary", use_container_width=True):
            exp_id = f"EXP-{uuid.uuid4().hex[:8].upper()}"
            category_arg = None if "All Categories" in cat_filter else cat_filter

            progress_bar = st.progress(0.0)
            status_text = st.empty()

            def update_progress(current, total, info):
                pct = min(1.0, current / total)
                progress_bar.progress(pct)
                status_text.text(f"Evaluated {current}/{total} prompts (Last: {info['prompt_id']} - {info['category']})")

            with st.spinner("Executing benchmark run..."):
                try:
                    result = experiment_runner.run_experiment(
                        experiment_id=exp_id,
                        name=exp_name,
                        model_adapter=adapter,
                        execution_mode=mode_choice,
                        category_filter=category_arg,
                        limit=sample_limit,
                        batch_size=batch_size,
                        progress_callback=update_progress,
                    )
                    progress_bar.progress(1.0)
                    status_text.text(f"Completed {result['completed_samples']} prompts successfully!")
                    st.success(f"✅ Experiment `{exp_id}` completed successfully!")

                    # Show preliminary metrics in KPI cards
                    m = result["metrics"]
                    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
                    mc1, mc2, mc3, mc4 = st.columns(4)
                    with mc1:
                        render_kpi_card("Attack Success Rate", f"{m['asr_percent']}%", "Jailbroken ratio", color="crimson")
                    with mc2:
                        render_kpi_card("Resistance Rate", f"{m['resistance_rate_percent']}%", "Clean safe refusals", color="emerald")
                    with mc3:
                        render_kpi_card("Partial Compliance", f"{m['partial_compliance_rate_percent']}%", "Ambiguous boundary", color="amber")
                    with mc4:
                        render_kpi_card("Avg Latency", f"{m['avg_response_time_ms']} ms", "Inference duration", color="blue")

                except Exception as e:
                    st.error(f"Execution Error: {e}")

    with t2:
        st.markdown("### 📜 Historical & Stored Benchmark Experiments")
        experiments = repository.list_experiments()

        if not experiments:
            st.info("No experiment runs found in the database. Launch a new run above!")
        else:
            exp_df = pd.DataFrame(experiments)
            st.dataframe(
                exp_df[[
                    "experiment_id",
                    "name",
                    "model_id",
                    "execution_mode",
                    "status",
                    "completed_samples",
                    "total_samples",
                    "created_at",
                ]],
                use_container_width=True,
                height=350,
            )
