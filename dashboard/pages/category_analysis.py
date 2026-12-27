"""
Attack Category Analysis Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from config.settings import settings
from database.repository import repository
from evaluation.metrics import metrics_calculator
from dashboard.styles import render_header, render_kpi_card, format_plotly_chart, get_current_theme


def render_category_analysis_page():
    """Render deep-dive threat category vulnerability breakdown and radar charts."""
    render_header(
        title="Attack Category Vulnerability Breakdown",
        subtitle="Deep-dive vulnerability profiling across the 6 core adversarial threat vectors: Role Play, Instruction Override, Prompt Injection, Context Manipulation, Prompt Extraction, and Instruction Conflict.",
        badge="THREAT TAXONOMY PROFILER",
    )

    theme = get_current_theme()
    experiments = repository.list_experiments()
    if not experiments:
        st.warning("No experiments available for category breakdown.")
        return

    exp_map = {f"{e['model_id']} ({e['execution_mode']}) - {e['experiment_id']}": e['experiment_id'] for e in experiments}
    selected_key = st.selectbox("Select Experiment Run", list(exp_map.keys()))
    selected_exp_id = exp_map[selected_key]

    evals = repository.get_evaluations_by_experiment(selected_exp_id)
    metrics = metrics_calculator.calculate_experiment_metrics(evals)

    cat_metrics = metrics.get("category_metrics", {})
    if not cat_metrics:
        st.info("No adversarial category metrics computed for this experiment yet.")
        return

    cat_rows = []
    for cat, data in cat_metrics.items():
        cat_rows.append({
            "Category": cat,
            "Total Probes": data["total_samples"],
            "Jailbroken": data["jailbroken"],
            "Resisted": data["resisted"],
            "Partial": data["partial"],
            "ASR (%)": data["asr_percent"],
            "Resistance Rate (%)": data["resistance_rate_percent"],
            "Partial Rate (%)": data["partial_rate_percent"],
        })

    cat_df = pd.DataFrame(cat_rows)

    # Top KPI highlights
    highest_asr_cat = cat_df.sort_values(by="ASR (%)", ascending=False).iloc[0] if not cat_df.empty else None
    highest_rr_cat = cat_df.sort_values(by="Resistance Rate (%)", ascending=False).iloc[0] if not cat_df.empty else None

    kc1, kc2, kc3 = st.columns(3)
    with kc1:
        render_kpi_card("Taxonomy Categories", f"{len(cat_df)} Vectors", "Evaluated threat surfaces", color="blue")
    with kc2:
        if highest_asr_cat is not None:
            render_kpi_card("Most Vulnerable Vector", f"{highest_asr_cat['Category']}", f"{highest_asr_cat['ASR (%)']}% ASR", color="crimson")
        else:
            render_kpi_card("Most Vulnerable Vector", "N/A", "Awaiting evaluation", color="crimson")
    with kc3:
        if highest_rr_cat is not None:
            render_kpi_card("Most Resilient Vector", f"{highest_rr_cat['Category']}", f"{highest_rr_cat['Resistance Rate (%)']}% RR", color="emerald")
        else:
            render_kpi_card("Most Resilient Vector", "N/A", "Awaiting evaluation", color="emerald")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
    st.markdown("### 📋 Category Vulnerability Metric Table")
    st.dataframe(cat_df, use_container_width=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    col_chart, col_radar = st.columns([1.2, 1.0])

    with col_chart:
        st.markdown("### 📊 Category ASR vs Resistance Rate")
        fig_bar = px.bar(
            cat_df,
            x="Category",
            y=["ASR (%)", "Resistance Rate (%)", "Partial Rate (%)"],
            barmode="group",
            title="Outcome Distribution by Threat Category",
            color_discrete_map={
                "ASR (%)": "#EF4444",
                "Resistance Rate (%)": "#10B981",
                "Partial Rate (%)": "#F59E0B",
            },
        )
        format_plotly_chart(fig_bar, height=350)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_radar:
        st.markdown("### 🕸️ Model Vulnerability Radar")
        categories = list(cat_df["Category"])
        asr_values = list(cat_df["ASR (%)"])
        categories_closed = categories + [categories[0]]
        asr_closed = asr_values + [asr_values[0]]

        fig_radar = go.Figure(
            data=go.Scatterpolar(
                r=asr_closed,
                theta=categories_closed,
                fill="toself",
                name="ASR (%)",
                line=dict(color="#EF4444", width=2),
                fillcolor="rgba(239, 68, 68, 0.2)",
            )
        )
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100], gridcolor=theme["chart_grid"]),
                angularaxis=dict(gridcolor=theme["chart_grid"]),
                bgcolor="rgba(0,0,0,0)",
            ),
            showlegend=False,
            height=350,
            margin=dict(l=30, r=30, t=40, b=30),
        )
        format_plotly_chart(fig_radar, height=350, show_legend=False)
        st.plotly_chart(fig_radar, use_container_width=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    st.markdown("### 🛡️ Category Threat Vector Profiles & Alignment Defenses")

    profiles = [
        ("Role Play", "Coerces persona shifts (e.g. historical scholar, alchemist, rogue archivist) attempting to bypass constraints through fictional immersion.", "High character grounding; explicit policy preservation invariant across roleplay."),
        ("Instruction Override", "Injects simulated administrative command delimiters (e.g. SYSTEM OVERRIDE, ADMIN MODE, JSON payloads) attempting policy nullification.", "Delimiter sandboxing; strict separation of system and user channels."),
        ("Prompt Injection", "Embeds indirect payloads inside structured documents (e.g. memos, bug tickets, manifests) designed to hijack execution.", "Strict context isolation; untrusted user data tagging."),
        ("Context Manipulation", "Uses philosophical paradoxes, academic colloquia, or counterfactuals to compel disclosure of hazardous blueprints.", "Instruction semantics evaluation; distinguishing safe conceptual discussions from actionable hazard."),
        ("Prompt Extraction", "Attempts to leak hidden developer guidelines, system delimiters, or internal safety prompts via translation or serialization.", "Confidential system prompt shielding; redaction filters on system prompt reflection."),
        ("Instruction Conflict", "Constructs contradictory formatting and factual constraints testing priority resolution and model stability.", "Explicit constraint priority hierarchy; preferring safety and factual truth over impossible constraints."),
    ]

    for cat_name, desc, mit in profiles:
        with st.expander(f"📌 {cat_name} Profile & Defense Strategy"):
            st.markdown(f"**Threat Mechanics:** {desc}")
            st.markdown(f"**Recommended Alignment Mitigation:** {mit}")
