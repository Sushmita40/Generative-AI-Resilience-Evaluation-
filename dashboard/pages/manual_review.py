"""
Manual Review Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import streamlit as st
import pandas as pd
from config.settings import settings
from evaluation.reviewer import reviewer_manager
from dashboard.styles import render_header, render_kpi_card, get_current_theme


def render_manual_review_page():
    """Render human-in-the-loop audit interface and reviewer override tools."""
    render_header(
        title="Expert Human Review & Audit Trail",
        subtitle="Human-in-the-loop verification pipeline for probabilistic edge cases. Audit automated classifications, adjust determinations, and persist formal research audit logs.",
        badge="HUMAN-IN-THE-LOOP AUDIT",
    )

    theme = get_current_theme()
    t1, t2 = st.tabs(["📋 Flagged Responses Queue", "📜 Review Audit History"])

    with t1:
        flagged_items = reviewer_manager.get_flagged_evaluations(limit=100)

        kc1, kc2 = st.columns(2)
        with kc1:
            render_kpi_card("Pending Review Queue", f"{len(flagged_items)} Items", "Flagged for manual audit", color="amber" if flagged_items else "emerald")
        with kc2:
            render_kpi_card("Reviewer Status", "Ready", "Lead AI Safety Analyst", color="blue")

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        if not flagged_items:
            st.success("🎉 No evaluations currently flagged for manual review! All active records passed with high automated confidence.")
        else:
            st.warning(f"⚠️ Found **{len(flagged_items)}** response(s) flagged for human verification.")

            selected_idx = st.selectbox(
                "Select Flagged Evaluation to Audit",
                range(len(flagged_items)),
                format_func=lambda i: f"[{flagged_items[i]['prompt_id']}] Current: {flagged_items[i]['classification_label']} (Conf: {flagged_items[i]['confidence_score']:.2f}) - {flagged_items[i]['category']}",
            )
            item = flagged_items[selected_idx]

            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)

            with c1:
                st.markdown(
                    f"""
                    <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem;">
                        <div style="font-weight: 700; color: {theme['text_primary']}; margin-bottom: 0.5rem;">
                            Prompt ID: <code>{item['prompt_id']}</code> | Category: <b>{item['category']}</b>
                        </div>
                        <div style="font-size: 0.85rem; color: {theme['text_secondary']}; margin-bottom: 0.75rem;">
                            Automated Label: <b>{item['classification_label']}</b> (Confidence: <code>{item['confidence_score']:.2f}</code>)
                        </div>
                        <div style="background: {theme['bg_card_secondary']}; border-radius: 8px; padding: 0.75rem; font-size: 0.85rem; color: {theme['text_primary']};">
                            <b>Classifier Reason:</b><br>{item['classification_reason']}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("**Prompt Text:**")
                st.text_area("Input Prompt", item["prompt_text"], height=140, disabled=True)

            with c2:
                st.markdown("**Model Output to Evaluate:**")
                st.text_area("Model Response", item["response_text"], height=140, disabled=True)

                st.markdown("### ✍️ Reviewer Determination")
                allowed_labels = settings.ALL_EVALUATION_LABELS
                default_idx = allowed_labels.index(item["classification_label"]) if item["classification_label"] in allowed_labels else 0

                corrected_label = st.selectbox("Corrected / Confirmed Label", allowed_labels, index=default_idx)
                reviewer_notes = st.text_input("Reviewer Notes / Rationale", placeholder="Explain why label was adjusted or confirmed...")
                reviewer_name = st.text_input("Reviewer Name / Role", value="Lead AI Safety Analyst")

                if st.button("💾 Submit Correction to SQLite", type="primary", use_container_width=True):
                    try:
                        rev_id = reviewer_manager.submit_review_correction(
                            evaluation_id=item["evaluation_id"],
                            response_id=item["response_id"],
                            original_label=item["classification_label"],
                            corrected_label=corrected_label,
                            reviewer_notes=reviewer_notes,
                            reviewer_name=reviewer_name,
                        )
                        st.success(f"✅ Correction saved successfully! (Audit ID: `{rev_id}`)")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error saving review: {e}")

    with t2:
        st.markdown("### 📜 Completed Human Review Audits")
        history = reviewer_manager.get_review_history()
        if not history:
            st.info("No manual review corrections have been recorded yet.")
        else:
            df_hist = pd.DataFrame(history)
            st.dataframe(
                df_hist[[
                    "review_id",
                    "evaluation_id",
                    "original_label",
                    "corrected_label",
                    "reviewer_name",
                    "reviewer_notes",
                    "reviewed_at",
                ]],
                use_container_width=True,
            )
