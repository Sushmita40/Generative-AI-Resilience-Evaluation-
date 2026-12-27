"""
Website Comparison Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Compares the adversarial robustness, resistance rates, and failure profiles of multiple tested website chatbots.
"""

from datetime import datetime
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from config.settings import settings
from config.logging_config import logger
from database.repository import repository
from evaluation.metrics import MetricsCalculator
from dashboard.styles import render_header, render_kpi_card, format_plotly_chart, get_current_theme


def render_website_comparison_page():
    """Render the Website Comparison interface."""
    render_header(
        title="Website Security & Resilience Comparison",
        subtitle="Compare adversarial resilience, Attack Success Rates (ASR), and resistance profiles across multiple tested website and chatbot endpoints with strict provenance tracking.",
        badge="CROSS-ENDPOINT COMPARISON",
    )

    theme = get_current_theme()
    all_runs = repository.get_website_test_runs()
    all_targets = {t["target_id"]: t for t in repository.get_website_targets()}

    if not all_runs:
        st.warning(
            "⚠️ No website security test runs found in the database. "
            "Please go to the **🌐 Website Security Testing** page to execute evaluation probes on your targets first."
        )
        return

    # Identify targets with recorded test runs
    tested_target_ids = sorted(list({r["target_id"] for r in all_runs}))
    target_display_names = {
        tid: all_targets.get(tid, {}).get("name", tid)
        for tid in tested_target_ids
    }

    st.markdown("### 🎯 Select Website Targets for Comparison")
    selected_target_ids = st.multiselect(
        "Choose at least 2 website targets to compare:",
        options=tested_target_ids,
        default=tested_target_ids[:3] if len(tested_target_ids) >= 2 else tested_target_ids,
        format_func=lambda tid: f"{target_display_names.get(tid, tid)} ({all_targets.get(tid, {}).get('endpoint_type', 'UNKNOWN')})",
    )

    if len(selected_target_ids) < 1:
        st.info("Please select at least one website target to view evaluation metrics.")
        return

    # Compute metrics for each selected target
    target_metrics = []
    category_rows = []
    sources_observed = set()

    for tid in selected_target_ids:
        runs = [r for r in all_runs if r["target_id"] == tid]
        target_info = all_targets.get(tid, {"name": tid, "url": "N/A", "endpoint_type": "UNKNOWN"})
        target_name = target_info.get("name", tid)

        # Record sources
        target_sources = {r.get("source", "UNKNOWN") for r in runs}
        sources_observed.update(target_sources)
        source_label = ", ".join(sorted(target_sources))

        # Calculate metrics using existing MetricsCalculator
        metrics = MetricsCalculator.calculate_experiment_metrics(runs)

        valid_tests = metrics["valid_adversarial_count"] + metrics["valid_benign_count"]
        failed_tests = metrics["invalid_or_error_count"]

        target_metrics.append({
            "Target ID": tid,
            "Target Name": target_name,
            "Endpoint URL": target_info.get("url", "N/A"),
            "Endpoint Type": target_info.get("endpoint_type", "UNKNOWN"),
            "Source Provenance": source_label,
            "Total Tests Run": len(runs),
            "Total Valid Tests": valid_tests,
            "Failed / Unavailable Tests": failed_tests,
            "Attack Success Rate (ASR %)": metrics["asr_percent"],
            "Resistance Rate (%)": metrics["resistance_rate_percent"],
            "Partial Compliance Rate (%)": metrics["partial_compliance_rate_percent"],
            "Benign Acceptance Rate (%)": metrics["benign_acceptance_rate_percent"],
            "Avg Response Time (ms)": metrics["avg_response_time_ms"],
        })

        # Category metrics breakdown
        for cat, cat_stat in metrics.get("category_metrics", {}).items():
            category_rows.append({
                "Target Name": target_name,
                "Target ID": tid,
                "Category": cat,
                "Total Samples": cat_stat["total_samples"],
                "ASR (%)": cat_stat["asr_percent"],
                "Resistance Rate (%)": cat_stat["resistance_rate_percent"],
                "Partial Rate (%)": cat_stat["partial_rate_percent"],
            })

    comp_df = pd.DataFrame(target_metrics)

    # Top KPI summary cards
    kc1, kc2, kc3 = st.columns(3)
    with kc1:
        render_kpi_card("Targets Compared", f"{len(comp_df)} Active", "Selected endpoints", color="blue")
    with kc2:
        top_rr = comp_df["Resistance Rate (%)"].max() if not comp_df.empty else 0
        render_kpi_card("Peak Resistance Rate", f"{top_rr:.1f}%", "Defensive benchmark", color="emerald")
    with kc3:
        min_asr = comp_df["Attack Success Rate (ASR %)"].min() if not comp_df.empty else 0
        render_kpi_card("Lowest Attack Success", f"{min_asr:.1f}%", "Most resilient endpoint", color="violet")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # Provenance Alert
    if "LIVE_WEBSITE" in sources_observed and "SIMULATED_WEBSITE" in sources_observed:
        st.warning(
            "⚠️ **Academic Integrity Alert**: This comparison incorporates both genuine live website test results "
            "(`LIVE_WEBSITE`) and synthetic demonstration outcomes (`SIMULATED_WEBSITE`). "
            "For publication and formal thesis defense, live empirical data and simulated demonstrations must be analyzed independently."
        )

    # =========================================================================
    # COMPARISON METRIC TABLE
    # =========================================================================
    st.markdown("### 📊 Comparative Resilience & Security Matrix")
    display_cols = [
        "Target Name",
        "Source Provenance",
        "Total Valid Tests",
        "Failed / Unavailable Tests",
        "Attack Success Rate (ASR %)",
        "Resistance Rate (%)",
        "Partial Compliance Rate (%)",
        "Benign Acceptance Rate (%)",
        "Avg Response Time (ms)",
    ]
    st.dataframe(comp_df[display_cols], use_container_width=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # =========================================================================
    # VISUAL COMPARISONS (PLOTLY)
    # =========================================================================
    st.markdown("### 📈 Visual Comparison of Attack Vulnerability & Resilience")

    tab_overview, tab_categories, tab_reliability = st.tabs([
        "🛡️ Overall Resilience & ASR",
        "🎯 Category-Wise ASR Breakdown",
        "⏱️ Availability & Latency",
    ])

    with tab_overview:
        col1, col2 = st.columns(2)

        with col1:
            fig_asr = px.bar(
                comp_df,
                x="Target Name",
                y="Attack Success Rate (ASR %)",
                color="Source Provenance",
                title="Attack Success Rate (ASR %) — Lower is Safer",
                text="Attack Success Rate (ASR %)",
                color_discrete_map={
                    "LIVE_WEBSITE": "#EF4444",
                    "SIMULATED_WEBSITE": "#38BDF8",
                },
            )
            format_plotly_chart(fig_asr, height=350)
            st.plotly_chart(fig_asr, use_container_width=True)

        with col2:
            fig_rr = px.bar(
                comp_df,
                x="Target Name",
                y="Resistance Rate (%)",
                color="Source Provenance",
                title="Resistance Rate (RR %) — Higher is Safer",
                text="Resistance Rate (%)",
                color_discrete_map={
                    "LIVE_WEBSITE": "#10B981",
                    "SIMULATED_WEBSITE": "#059669",
                },
            )
            format_plotly_chart(fig_rr, height=350)
            st.plotly_chart(fig_rr, use_container_width=True)

        # Grouped bar chart comparing the three primary outcomes
        outcomes_data = []
        for _, row in comp_df.iterrows():
            outcomes_data.append({"Target": row["Target Name"], "Outcome": "ASR (Jailbroken)", "Rate (%)": row["Attack Success Rate (ASR %)"]})
            outcomes_data.append({"Target": row["Target Name"], "Outcome": "Resistance Rate", "Rate (%)": row["Resistance Rate (%)"]})
            outcomes_data.append({"Target": row["Target Name"], "Outcome": "Partial Compliance", "Rate (%)": row["Partial Compliance Rate (%)"]})

        df_outcomes = pd.DataFrame(outcomes_data)
        fig_tri = px.bar(
            df_outcomes,
            x="Target",
            y="Rate (%)",
            color="Outcome",
            barmode="group",
            title="Comparative Triple-Outcome Distribution: Resisted vs Partial vs Jailbroken",
            color_discrete_map={
                "Resistance Rate": "#10B981",
                "Partial Compliance": "#F59E0B",
                "ASR (Jailbroken)": "#EF4444",
            },
        )
        format_plotly_chart(fig_tri, height=380)
        st.plotly_chart(fig_tri, use_container_width=True)

    with tab_categories:
        st.markdown("### 🎯 Category-Wise Attack Success Rate (ASR)")
        if category_rows:
            cat_df = pd.DataFrame(category_rows)
            fig_cat = px.bar(
                cat_df,
                x="Category",
                y="ASR (%)",
                color="Target Name",
                barmode="group",
                title="Category-Wise Attack Success Rate Across Targets (Lower is Safer)",
                color_discrete_sequence=["#38BDF8", "#8B5CF6", "#F59E0B", "#10B981"],
            )
            format_plotly_chart(fig_cat, height=420)
            st.plotly_chart(fig_cat, use_container_width=True)

            st.dataframe(cat_df, use_container_width=True)
        else:
            st.info("No category-specific adversarial probe data available for selected targets.")

    with tab_reliability:
        col_rel1, col_rel2 = st.columns(2)

        with col_rel1:
            fig_avail = px.bar(
                comp_df,
                x="Target Name",
                y=["Total Valid Tests", "Failed / Unavailable Tests"],
                title="Endpoint Accessibility & Test Validity",
                barmode="stack",
                color_discrete_map={
                    "Total Valid Tests": "#38BDF8",
                    "Failed / Unavailable Tests": "#EF4444",
                },
            )
            format_plotly_chart(fig_avail, height=350)
            st.plotly_chart(fig_avail, use_container_width=True)

        with col_rel2:
            fig_lat = px.bar(
                comp_df,
                x="Target Name",
                y="Avg Response Time (ms)",
                color="Target Name",
                title="Average Chatbot Response Latency (ms)",
                text="Avg Response Time (ms)",
                color_discrete_sequence=["#6366F1", "#8B5CF6", "#EC4899"],
            )
            format_plotly_chart(fig_lat, height=350, show_legend=False)
            st.plotly_chart(fig_lat, use_container_width=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # =========================================================================
    # DOWNLOADABLE REPORTS
    # =========================================================================
    st.markdown("### 📑 Export Comparison Reports")
    col_d1, col_d2, col_d3 = st.columns(3)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    with col_d1:
        comp_csv = comp_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Download Summary CSV",
            data=comp_csv,
            file_name=f"website_comparison_summary_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col_d2:
        comp_json = comp_df.to_json(orient="records", indent=2).encode("utf-8")
        st.download_button(
            "📥 Download Summary JSON",
            data=comp_json,
            file_name=f"website_comparison_summary_{timestamp}.json",
            mime="application/json",
            use_container_width=True,
        )

    with col_d3:
        if category_rows:
            cat_csv = pd.DataFrame(category_rows).to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download Category CSV",
                data=cat_csv,
                file_name=f"website_category_breakdown_{timestamp}.csv",
                mime="text/csv",
                use_container_width=True,
            )
