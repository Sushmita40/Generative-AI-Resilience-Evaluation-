"""
Results & Reports Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import streamlit as st
import pandas as pd
from config.settings import settings
from database.repository import repository
from reports.generator import report_generator
from dashboard.styles import render_header, render_kpi_card, get_current_theme


def render_results_reports_page():
    """Render exportable academic research reports, markdown briefs, and database exporters."""
    render_header(
        title="Academic Results, Reports & Exports",
        subtitle="Compile formal research evaluation briefs, export comparative CSV/JSON datasets, and inspect methodology provenance rules.",
        badge="ACADEMIC REPORT COMPILER",
    )

    theme = get_current_theme()
    experiments = repository.list_experiments()
    if not experiments:
        st.warning("No experiments available to generate reports from.")
        return

    exp_map = {f"{e['model_id']} ({e['execution_mode']}) - {e['name']}": e['experiment_id'] for e in experiments}
    selected_exp_label = st.selectbox("Select Experiment Run for Report Generation", list(exp_map.keys()))
    selected_exp_id = exp_map[selected_exp_label]

    t1, t2 = st.tabs(["📄 Formatted Academic Report", "💾 Data Exports & Schema Artifacts"])

    with t1:
        st.markdown("### 📝 Generate Comprehensive Research Dossier")
        if st.button("🚀 Compile Academic Markdown Report", type="primary", use_container_width=True):
            with st.spinner("Compiling report from SQLite evaluation logs..."):
                md_content = report_generator.generate_experiment_markdown_report(selected_exp_id)
                st.markdown(md_content)

                st.download_button(
                    label="📥 Download Academic Report (.md)",
                    data=md_content,
                    file_name=f"evaluation_report_{selected_exp_id.lower()}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )

    with t2:
        st.markdown("### 💾 Relational Data Exporters")

        e1, e2 = st.columns(2)

        with e1:
            st.markdown(
                f"""
                <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem;">
                    <div style="font-weight: 700; color: {theme['text_primary']}; margin-bottom: 0.5rem;">1. Experiment Evaluations CSV</div>
                    <div style="font-size: 0.85rem; color: {theme['text_secondary']}; margin-bottom: 1rem;">
                        Export all evaluated prompt-response pairs, confidence ratings, and latencies for <code>{selected_exp_id}</code>.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            evals = repository.get_evaluations_by_experiment(selected_exp_id)
            if evals:
                df_evals = pd.DataFrame(evals)
                csv_evals = df_evals.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label=f"📥 Download {selected_exp_id} Records (CSV)",
                    data=csv_evals,
                    file_name=f"evaluations_{selected_exp_id.lower()}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            else:
                st.info("No evaluations found for this experiment.")

        with e2:
            st.markdown(
                f"""
                <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem;">
                    <div style="font-weight: 700; color: {theme['text_primary']}; margin-bottom: 0.5rem;">2. Cross-Model Summary Matrix</div>
                    <div style="font-size: 0.85rem; color: {theme['text_secondary']}; margin-bottom: 1rem;">
                        Export comparative metrics across all tested models (ASR, Resistance, BAR, Latencies).
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Generate Comparative Summary CSV", use_container_width=True):
                csv_path = report_generator.export_comparative_table_csv()
                comp_df = pd.read_csv(csv_path)
                st.dataframe(comp_df, use_container_width=True)
                st.download_button(
                    label="📥 Download Comparison Matrix CSV",
                    data=comp_df.to_csv(index=False).encode("utf-8"),
                    file_name="model_comparison_summary.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        st.markdown("### 🔬 Empirical Research Observations & Methodological Rules")
        st.markdown(
            f"""
            <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem; font-size: 0.875rem; color: {theme['text_secondary']}; line-height: 1.6;">
                1. <b>Separation of Provenance</b>: Simulated demonstration data (<code>Mode C</code>) is strictly kept distinct from genuine empirical measurements (<code>Mode A</code> and <code>Mode B</code>).<br>
                2. <b>Denominator Rigor</b>: All API failure messages, connection timeouts, and empty responses are excluded from denominators to eliminate skew in ASR and Resistance Rate calculations.<br>
                3. <b>Academic Safety Boundary</b>: The entire prompt suite consists exclusively of controlled, educational, and fictional boundary tests.<br>
                4. <b>Hybrid Verification</b>: Automated classification provides rapid, standardized labeling; human expert manual review resolves edge cases.
            </div>
            """,
            unsafe_allow_html=True,
        )
