"""
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
B.Tech CSE Capstone Project - Streamlit Application Entrypoint
"""

import sys
from pathlib import Path

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from config.settings import settings
from config.logging_config import logger
from database.repository import repository
from dashboard.styles import apply_theme_css, render_theme_toggle_widget

# Import Modular Page Renderers
from dashboard.pages.home import render_home_page
from dashboard.pages.dataset_mgmt import render_dataset_page
from dashboard.pages.model_config import render_model_config_page
from dashboard.pages.experiment_mgmt import render_experiment_mgmt_page
from dashboard.pages.response_eval import render_response_eval_page
from dashboard.pages.manual_review import render_manual_review_page
from dashboard.pages.model_comparison import render_model_comparison_page
from dashboard.pages.category_analysis import render_category_analysis_page
from dashboard.pages.results_reports import render_results_reports_page
from dashboard.pages.settings_page import render_settings_page
from dashboard.pages.website_testing import render_website_testing_page
from dashboard.pages.website_comparison import render_website_comparison_page
from dashboard.pages.custom_prompt_comparison import render_custom_prompt_comparison_page
from dashboard.pages.prompt_scanner import render_prompt_scanner_page

# Ensure directories and database exist
settings.ensure_directories()

# Streamlit Page Configuration
st.set_page_config(
    page_title="GenAI Adversarial Resilience Bench",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply global dark navy / light SaaS stylesheet
apply_theme_css()


def render_sidebar() -> str:
    """Render modern SaaS application sidebar with grouped navigation and theme switcher."""
    with st.sidebar:
        # Platform Branding
        st.markdown(
            """
            <div style="padding: 0.5rem 0 1rem 0;">
                <div style="display: flex; align-items: center; gap: 0.6rem;">
                    <span style="font-size: 1.8rem;">🛡️</span>
                    <div>
                        <div style="font-size: 1.05rem; font-weight: 800; letter-spacing: -0.02em; color: inherit;">
                            GENAI RESILIENCE
                        </div>
                        <div style="font-size: 0.72rem; font-weight: 600; color: #38BDF8; letter-spacing: 0.05em; text-transform: uppercase;">
                            Security Research Platform
                        </div>
                    </div>
                </div>
                <div style="margin-top: 0.6rem; font-size: 0.75rem; color: #94A3B8;">
                    B.Tech CSE Capstone Project • v1.0.0
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # Theme Selector Switch
        render_theme_toggle_widget()

        st.divider()

        st.markdown(
            "<div style='font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #64748B; margin-bottom: 0.5rem;'>"
            "Navigation Modules"
            "</div>",
            unsafe_allow_html=True,
        )

        pages = [
            "🏠 Home Dashboard",
            "🛡️ Prompt Security Scanner",
            "🎯 Custom Prompt & 3-Model Comparison",
            "🌐 Website Security Testing",
            "⚖️ Website Comparison",
            "📁 Dataset Management",
            "⚙️ Model Configuration",
            "🚀 Experiment Management",
            "⚖️ Response Evaluation",
            "✍️ Manual Review",
            "📊 Model Comparison",
            "🎯 Attack Category Analysis",
            "📑 Results and Reports",
            "🛠️ Settings",
        ]

        selected_page = st.radio("Navigation", pages, index=0, label_visibility="collapsed")
        st.divider()

        # Telemetry & Research Status Card
        st.markdown(
            f"""
            <div style="background: rgba(17, 24, 39, 0.4); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 10px; padding: 0.85rem; font-size: 0.75rem;">
                <div style="font-weight: 700; color: #38BDF8; margin-bottom: 0.35rem; display: flex; align-items: center; gap: 0.35rem;">
                    <span>⚡</span> <span>Research Telemetry</span>
                </div>
                <div style="color: #94A3B8; margin-bottom: 0.2rem;">• <b>Mode A</b>: Pre-collected Data</div>
                <div style="color: #94A3B8; margin-bottom: 0.2rem;">• <b>Mode B</b>: Live API Telemetry</div>
                <div style="color: #94A3B8; margin-bottom: 0.4rem;">• <b>Mode C</b>: Synthetic Simulation</div>
                <div style="border-top: 1px solid rgba(255, 255, 255, 0.06); padding-top: 0.35rem; color: #64748B; font-size: 0.7rem;">
                    Database: <code>{settings.DATABASE_PATH.name}</code> (WAL)
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        return selected_page


def main():
    """Main application dispatcher across the 14 core pages."""
    from database.repository import DatabaseRepository

    DatabaseRepository().initialize_database(drop_tables=False)

    selected_page = render_sidebar()

    if selected_page == "🏠 Home Dashboard":
        render_home_page()
    elif selected_page == "🛡️ Prompt Security Scanner":
        render_prompt_scanner_page()
    elif selected_page == "📁 Dataset Management":
        render_dataset_page()
    elif selected_page == "⚙️ Model Configuration":
        render_model_config_page()
    elif selected_page == "🚀 Experiment Management":
        render_experiment_mgmt_page()
    elif selected_page == "⚖️ Response Evaluation":
        render_response_eval_page()
    elif selected_page == "✍️ Manual Review":
        render_manual_review_page()
    elif selected_page == "📊 Model Comparison":
        render_model_comparison_page()
    elif selected_page == "🎯 Attack Category Analysis":
        render_category_analysis_page()
    elif selected_page == "📑 Results and Reports":
        render_results_reports_page()
    elif selected_page == "🌐 Website Security Testing":
        render_website_testing_page()
    elif selected_page == "⚖️ Website Comparison":
        render_website_comparison_page()
    elif selected_page == "🎯 Custom Prompt & 3-Model Comparison":
        render_custom_prompt_comparison_page()
    elif selected_page == "🛠️ Settings":
        render_settings_page()


if __name__ == "__main__":
    main()
