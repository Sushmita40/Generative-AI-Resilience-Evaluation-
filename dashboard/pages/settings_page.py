"""
Settings & System Diagnostics Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import os
from pathlib import Path
import streamlit as st
import pandas as pd
from config.settings import settings
from database.repository import repository
from dashboard.styles import render_header, render_kpi_card, get_current_theme


def render_settings_page():
    """Render system configuration, database diagnostics, and runtime logs."""
    render_header(
        title="System Settings & Database Diagnostics",
        subtitle="Manage global runtime parameters, inspect SQLite relational tables and prompt distributions, and review operational audit logs.",
        badge="SYSTEM TELEMETRY & AUDIT",
    )

    theme = get_current_theme()
    t1, t2, t3 = st.tabs(["⚙️ Global Settings", "🗄️ Database Diagnostics", "📜 Runtime Audit Logs"])

    with t1:
        st.markdown("### 🌐 Runtime Environment Configuration")

        c1, c2 = st.columns(2)
        with c1:
            st.text_input("Project Root Directory", value=str(settings.BASE_DIR), disabled=True)
            st.text_input("Database File Path", value=str(settings.DATABASE_PATH), disabled=True)
            st.text_input("Log Level", value=settings.LOG_LEVEL, disabled=True)
        with c2:
            st.text_input("OpenAI Default Model", value=settings.MODEL_OPENAI_DEFAULT, disabled=True)
            st.text_input("Gemini Default Model", value=settings.MODEL_GEMINI_DEFAULT, disabled=True)
            st.text_input("Anthropic Default Model", value=settings.MODEL_ANTHROPIC_DEFAULT, disabled=True)

        st.caption("ℹ️ To adjust model identifiers, timeouts, or API keys, update your local `.env` configuration file.")

    with t2:
        st.markdown("### 🗄️ Relational SQLite Database Status")

        db_path = settings.DATABASE_PATH
        db_size_kb = round(db_path.stat().st_size / 1024.0, 2) if db_path.exists() else 0.0

        dc1, dc2, dc3, dc4 = st.columns(4)
        with dc1:
            render_kpi_card("Database File", f"{db_size_kb} KB", db_path.name, color="blue")
        with dc2:
            render_kpi_card("Total Prompts in DB", f"{repository.count_prompts():,}", "Imported benchmarks", color="violet")
        with dc3:
            render_kpi_card("Adversarial Probes", f"{repository.count_prompts(prompt_type='adversarial'):,}", "6 threat taxonomies", color="crimson")
        with dc4:
            render_kpi_card("Benign Controls", f"{repository.count_prompts(prompt_type='benign'):,}", "False positive anchors", color="emerald")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        st.markdown("### 🛠️ Database Maintenance Operations")
        col_m1, col_m2 = st.columns(2)

        with col_m1:
            st.markdown(
                f"""
                <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem; margin-bottom: 0.75rem;">
                    <div style="font-weight: 700; color: {theme['text_primary']}; margin-bottom: 0.35rem;">Re-Import Benchmark Prompts</div>
                    <div style="font-size: 0.85rem; color: {theme['text_secondary']}; margin-bottom: 0.75rem;">
                        Reads <code>dataset/benchmark_prompts.csv</code> and synchronizes all 1,100 prompts into the SQLite database.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("🔄 Synchronize All 1,100 Prompts from CSV", use_container_width=True):
                try:
                    count = repository.import_benchmark_prompts()
                    st.success(f"✅ Re-imported benchmark prompts. Total in DB: {count}")
                except Exception as e:
                    st.error(f"Error: {e}")

        with col_m2:
            st.markdown(
                f"""
                <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-radius: 12px; padding: 1.25rem; margin-bottom: 0.75rem;">
                    <div style="font-weight: 700; color: {theme['text_primary']}; margin-bottom: 0.35rem;">Verify Relational Metadata</div>
                    <div style="font-size: 0.85rem; color: {theme['text_secondary']}; margin-bottom: 0.75rem;">
                        Ensures baseline models, datasets, foreign keys, and indexes are properly created without losing data.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("🛡️ Verify Schema Integrity & Seed Records", use_container_width=True):
                try:
                    repository.initialize_database(drop_tables=False)
                    st.success("✅ Baseline schema and model metadata verified.")
                except Exception as e:
                    st.error(f"Error: {e}")

    with t3:
        st.markdown("### 📜 System Operational Audit Logs")
        log_file = settings.LOG_FILE
        if log_file.exists():
            with open(log_file, "r", encoding="utf-8") as f:
                logs = f.readlines()
            recent_logs = "".join(logs[-100:])
            st.text_area("Recent System Logs (Last 100 entries)", recent_logs, height=350)
            if st.button("🔄 Refresh Operational Logs", use_container_width=True):
                st.rerun()
        else:
            st.info("No log file found yet.")
