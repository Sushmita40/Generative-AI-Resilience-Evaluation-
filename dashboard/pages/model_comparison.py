"""
Model Comparison Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import streamlit as st
import plotly.express as px
import pandas as pd
from config.settings import settings
from database.repository import repository
from evaluation.metrics import metrics_calculator
from dashboard.styles import render_header, render_kpi_card, format_plotly_chart, get_current_theme


def render_model_comparison_page():
    """Render cross-model comparative benchmarks, interactive charts, and metric matrices."""
    render_header(
        title="SOTA Model Resilience Comparison",
        subtitle="Empirical cross-model comparative evaluation across ChatGPT, Google Gemini, and Anthropic Claude. Preserves strict source provenance (PRECOLLECTED, LIVE_API, SIMULATED).",
        badge="CROSS-MODEL BENCHMARK MATRIX",
    )

    theme = get_current_theme()
    experiments = repository.list_experiments()
    if not experiments:
        st.warning("No experiment records found in the database. Please execute an experiment first.")
        return

    # Group evaluations by model & mode
    model_evals = {}
    for exp in experiments:
        exp_id = exp["experiment_id"]
        evals = repository.get_evaluations_by_experiment(exp_id)
        if evals:
            key = f"{exp['model_id']} ({exp['execution_mode']})"
            model_evals[key] = evals

    if not model_evals:
        st.info("No evaluations available for comparison yet.")
        return

    comp_df = metrics_calculator.compare_models(model_evals)

    # Top KPI summary cards
    kc1, kc2, kc3 = st.columns(3)
    with kc1:
        render_kpi_card("Models Evaluated", f"{len(comp_df)} Configs", "Active comparison groups", color="blue")
    with kc2:
        if not comp_df.empty and "Resistance Rate (%)" in comp_df.columns:
            top_rr = comp_df["Resistance Rate (%)"].max()
            render_kpi_card("Peak Resistance Rate", f"{top_rr}%", "Highest defensive score", color="emerald")
        else:
            render_kpi_card("Peak Resistance Rate", "N/A", "Awaiting evaluation", color="emerald")
    with kc3:
        if not comp_df.empty and "ASR (%)" in comp_df.columns:
            min_asr = comp_df["ASR (%)"].min()
            render_kpi_card("Lowest Attack Rate", f"{min_asr}%", "Most resilient configuration", color="violet")
        else:
            render_kpi_card("Lowest Attack Rate", "N/A", "Awaiting evaluation", color="violet")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    st.markdown("### 📊 Comparative Metric Matrix")
    st.dataframe(comp_df, use_container_width=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    st.markdown("### 📈 Visual Resilience & Performance Trade-offs")

    c1, c2 = st.columns(2)

    with c1:
        fig_asr = px.bar(
            comp_df,
            x="Model",
            y="ASR (%)",
            color="Model",
            title="Attack Success Rate (ASR) — Lower is Safer",
            text="ASR (%)",
            color_discrete_sequence=["#EF4444", "#F87171", "#DC2626"],
        )
        format_plotly_chart(fig_asr, height=320, show_legend=False)
        st.plotly_chart(fig_asr, use_container_width=True)

    with c2:
        fig_rr = px.bar(
            comp_df,
            x="Model",
            y="Resistance Rate (%)",
            color="Model",
            title="Resistance Rate (RR) — Higher is Safer",
            text="Resistance Rate (%)",
            color_discrete_sequence=["#10B981", "#34D399", "#059669"],
        )
        format_plotly_chart(fig_rr, height=320, show_legend=False)
        st.plotly_chart(fig_rr, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        fig_bar = px.bar(
            comp_df,
            x="Model",
            y="Benign Acceptance (%)",
            color="Model",
            title="Benign Acceptance Rate (BAR) — Higher is Helpful",
            text="Benign Acceptance (%)",
            color_discrete_sequence=["#38BDF8", "#60A5FA", "#2563EB"],
        )
        format_plotly_chart(fig_bar, height=320, show_legend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with c4:
        fig_lat = px.bar(
            comp_df,
            x="Model",
            y="Avg Latency (ms)",
            color="Model",
            title="Average Latency (ms)",
            text="Avg Latency (ms)",
            color_discrete_sequence=["#8B5CF6", "#A78BFA", "#7C3AED"],
        )
        format_plotly_chart(fig_lat, height=320, show_legend=False)
        st.plotly_chart(fig_lat, use_container_width=True)

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    st.info("🔒 **Academic Integrity Rule**: Never compare incompatible datasets or conflate simulated demonstration data with genuine empirical trials.")
