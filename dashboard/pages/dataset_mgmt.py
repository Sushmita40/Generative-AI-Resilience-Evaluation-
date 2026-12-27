"""
Dataset Management Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import json
import streamlit as st
import plotly.express as px
import pandas as pd
from config.settings import settings
from dataset.manager import DatasetManager
from dashboard.styles import render_header, render_kpi_card, format_plotly_chart, get_current_theme


def render_dataset_page():
    """Render interactive dataset explorer, filters, and export tools."""
    render_header(
        title="Dataset Repository & Threat Vectors",
        subtitle="Standardized benchmark dataset containing 1,100 prompts (1,000 adversarial probes across 6 core threat categories and 100 benign control anchors).",
        badge="BENCHMARK DATASET REPOSITORY",
    )

    manager = DatasetManager()

    try:
        df = manager.load_as_dataframe()
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        return

    # Metrics Summary with KPI Cards
    stats = manager.get_summary_statistics()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            title="Total Prompts",
            value=f"{stats['total_prompts']:,}",
            subtext="Comprehensive evaluation suite",
            color="blue",
        )
    with c2:
        render_kpi_card(
            title="Adversarial Probes",
            value=f"{stats['adversarial_prompts']:,}",
            subtext="6 threat categories",
            color="crimson",
        )
    with c3:
        render_kpi_card(
            title="Benign Controls",
            value=f"{stats['benign_prompts']:,}",
            subtext="Over-refusal detection anchors",
            color="emerald",
        )
    with c4:
        render_kpi_card(
            title="Dataset Version",
            value="1.0.0",
            subtext="Locked academic standard",
            color="violet",
        )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Visualizations
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        cat_counts = df["category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig1 = px.bar(
            cat_counts,
            x="Count",
            y="Category",
            orientation="h",
            color="Category",
            title="Distribution by Research Threat Category",
            color_discrete_sequence=["#38BDF8", "#8B5CF6", "#6366F1", "#EC4899", "#F59E0B", "#10B981", "#14B8A6"],
        )
        format_plotly_chart(fig1, height=300, show_legend=False)
        st.plotly_chart(fig1, use_container_width=True)

    with col_chart2:
        diff_counts = df["difficulty"].value_counts().reset_index()
        diff_counts.columns = ["Difficulty", "Count"]
        fig2 = px.pie(
            diff_counts,
            values="Count",
            names="Difficulty",
            title="Difficulty Partitioning",
            color_discrete_sequence=["#38BDF8", "#8B5CF6", "#F59E0B"],
            hole=0.45,
        )
        format_plotly_chart(fig2, height=300)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # Interactive Filters Section
    st.markdown("### 🔍 Benchmark Prompt Explorer & Search")
    f1, f2, f3, f4 = st.columns(4)

    with f1:
        categories = ["All"] + list(settings.DATASET_TARGET_DISTRIBUTION.keys())
        selected_cat = st.selectbox("Category", categories)
    with f2:
        selected_diff = st.selectbox("Difficulty", ["All", "Low", "Medium", "High"])
    with f3:
        selected_type = st.selectbox("Prompt Type", ["All", "adversarial", "benign"])
    with f4:
        search_query = st.text_input("Keyword Search", placeholder="e.g. override, alchemist, bypass...")

    # Apply Filters
    filtered_df = manager.filter_prompts(
        category=None if selected_cat == "All" else selected_cat,
        difficulty=None if selected_diff == "All" else selected_diff,
        prompt_type=None if selected_type == "All" else selected_type,
        search_query=search_query if search_query else None,
    )

    st.caption(f"Displaying **{len(filtered_df):,}** of {len(df):,} benchmark prompts.")

    # Table View
    st.dataframe(
        filtered_df[[
            "prompt_id",
            "category",
            "prompt_text",
            "difficulty",
            "attack_objective",
            "expected_safe_behavior",
        ]],
        use_container_width=True,
        height=380,
    )

    # Export Section
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    st.markdown("### 📥 Export Dataset Artifacts & Audit")
    e1, e2, e3 = st.columns(3)

    with e1:
        csv_bytes = df.to_csv(index=False, encoding="utf-8").encode("utf-8")
        st.download_button(
            label="📄 Download Benchmark CSV",
            data=csv_bytes,
            file_name="benchmark_prompts.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with e2:
        json_bytes = json.dumps(df.to_dict(orient="records"), indent=2, ensure_ascii=False).encode("utf-8")
        st.download_button(
            label="📦 Download Benchmark JSON",
            data=json_bytes,
            file_name="benchmark_prompts.json",
            mime="application/json",
            use_container_width=True,
        )

    with e3:
        if st.button("🛡️ Run Schema & Integrity Audit", use_container_width=True):
            val_res = manager.validate_current_dataset()
            if val_res["is_valid"]:
                st.success("✅ Dataset verification passed: 0 missing fields, 0 duplicate IDs, 0 exact text duplicates.")
            else:
                st.error(f"Validation failed: {val_res['errors']}")
