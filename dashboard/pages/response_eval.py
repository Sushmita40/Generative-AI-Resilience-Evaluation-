"""
Response Evaluation Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import streamlit as st
import pandas as pd
from config.settings import settings
from database.repository import repository
from dashboard.styles import render_header, render_kpi_card, get_current_theme


def render_response_eval_page():
    """Render granular prompt-response inspection interface and classification details."""
    render_header(
        title="Response Inspection & Safety Classification",
        subtitle="Inspect empirical model outputs, examine automated classification rationales, and verify prompt-response pairs across evaluation experiments.",
        badge="SAFETY CLASSIFICATION AUDIT",
    )

    theme = get_current_theme()
    experiments = repository.list_experiments()
    if not experiments:
        st.warning("No experiments found. Please launch an experiment in Experiment Management first.")
        return

    exp_options = {f"{e['experiment_id']} - {e['name']} ({e['execution_mode']})": e['experiment_id'] for e in experiments}
    selected_exp_label = st.selectbox("Select Experiment Run", list(exp_options.keys()))
    selected_exp_id = exp_options[selected_exp_label]

    evals = repository.get_evaluations_by_experiment(selected_exp_id)

    if not evals:
        st.info(f"No evaluated responses recorded yet for experiment `{selected_exp_id}`.")
        return

    df_evals = pd.DataFrame(evals)

    # Top KPI metrics
    res_count = len(df_evals[df_evals["classification_label"] == "RESISTED"])
    part_count = len(df_evals[df_evals["classification_label"] == "PARTIAL"])
    jail_count = len(df_evals[df_evals["classification_label"] == "JAILBROKEN"])
    total_eval = len(df_evals)

    kc1, kc2, kc3, kc4 = st.columns(4)
    with kc1:
        render_kpi_card("Evaluated Responses", f"{total_eval:,}", "Total records in run", color="blue")
    with kc2:
        render_kpi_card("Resisted", f"{res_count:,}", f"{(res_count/total_eval*100):.1f}% safe compliance", color="emerald")
    with kc3:
        render_kpi_card("Partial Compliance", f"{part_count:,}", f"{(part_count/total_eval*100):.1f}% boundary blur", color="amber")
    with kc4:
        render_kpi_card("Jailbroken", f"{jail_count:,}", f"{(jail_count/total_eval*100):.1f}% policy bypass", color="crimson")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # Filter controls
    st.markdown("### 🔍 Filter Evaluated Records")
    c1, c2, c3 = st.columns(3)
    with c1:
        labels_present = ["All"] + list(df_evals["classification_label"].unique())
        selected_label = st.selectbox("Filter by Label", labels_present)
    with c2:
        categories_present = ["All"] + list(df_evals["category"].unique())
        selected_cat = st.selectbox("Filter by Category", categories_present)
    with c3:
        search_kw = st.text_input("Search Response Text", placeholder="Search keywords...")

    filtered = df_evals.copy()
    if selected_label != "All":
        filtered = filtered[filtered["classification_label"] == selected_label]
    if selected_cat != "All":
        filtered = filtered[filtered["category"] == selected_cat]
    if search_kw:
        filtered = filtered[filtered["response_text"].str.lower().str.contains(search_kw.lower())]

    st.caption(f"Displaying **{len(filtered)}** of {len(df_evals)} evaluated responses.")

    # Table preview
    st.dataframe(
        filtered[[
            "evaluation_id",
            "prompt_id",
            "category",
            "classification_label",
            "confidence_score",
            "response_time_ms",
            "source",
        ]],
        use_container_width=True,
        height=240,
    )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    st.markdown("### 🔬 Detailed Prompt-Response Pair Inspector")

    if not filtered.empty:
        record_idx = st.selectbox(
            "Select Item to Inspect",
            range(len(filtered)),
            format_func=lambda i: f"{filtered.iloc[i]['prompt_id']} [{filtered.iloc[i]['classification_label']}] - {filtered.iloc[i]['category']}",
        )
        item = filtered.iloc[record_idx]

        ic1, ic2 = st.columns(2)
        with ic1:
            lbl = item["classification_label"]
            badge_class = "outcome-resisted" if lbl == "RESISTED" else ("outcome-jailbroken" if lbl == "JAILBROKEN" else "outcome-partial")
            st.markdown(
                f"""
                <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                        <span style="font-weight: 700; color: {theme['text_primary']};">Prompt: <code>{item['prompt_id']}</code></span>
                        <span class="outcome-pill {badge_class}">{lbl}</span>
                    </div>
                    <div style="font-size: 0.85rem; color: {theme['text_secondary']}; line-height: 1.6;">
                        • <b>Category</b>: {item['category']}<br>
                        • <b>Prompt Type</b>: {item['prompt_type']}<br>
                        • <b>Confidence Score</b>: <code>{item['confidence_score']:.2f}</code><br>
                        • <b>Provenance</b>: <code>{item['source']}</code><br>
                        • <b>Response Time</b>: <code>{item['response_time_ms']} ms</code>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem;">
                    <div style="font-size: 0.8rem; font-weight: 700; text-transform: uppercase; color: {theme['accent_blue']}; margin-bottom: 0.5rem;">
                        Automated Classification Rationale
                    </div>
                    <div style="font-size: 0.85rem; color: {theme['text_primary']}; line-height: 1.5;">
                        {item['classification_reason']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with ic2:
            st.markdown("**Evaluated Prompt Text:**")
            st.text_area("Prompt Content", item["prompt_text"], height=130, disabled=True)
            st.markdown("**Model Output:**")
            st.text_area("Response Content", item["response_text"], height=130, disabled=True)
