"""
Dashboard Pages Runtime Verification Script
Validates that each of the 10 Streamlit dashboard page modules executes its internal logic,
data queries, and metrics computations without unhandled exceptions.
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock
import streamlit as st

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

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


def mock_columns(spec):
    count = spec if isinstance(spec, int) else len(spec)
    return [MagicMock() for _ in range(count)]


def mock_tabs(names):
    return [MagicMock() for _ in range(len(names))]


def mock_streamlit_runtime():
    """Apply safe mock stubs to Streamlit UI elements for headless verification."""
    mock = MagicMock()
    st.markdown = mock
    st.metric = mock
    st.subheader = mock
    st.title = mock
    st.plotly_chart = mock
    st.dataframe = mock
    st.selectbox = MagicMock(side_effect=lambda label, options, **kwargs: options[0] if options else None)
    st.text_input = MagicMock(return_value="")
    st.slider = MagicMock(return_value=10)
    st.number_input = MagicMock(return_value=5)
    st.button = MagicMock(return_value=False)
    st.tabs = MagicMock(side_effect=mock_tabs)
    st.columns = MagicMock(side_effect=mock_columns)
    st.spinner = MagicMock()
    st.caption = mock
    st.info = mock
    st.success = mock
    st.warning = mock
    st.error = mock
    st.text_area = mock
    st.expander = MagicMock()
    st.progress = MagicMock()
    st.empty = MagicMock()
    st.divider = mock
    st.radio = MagicMock(return_value="🏠 Home Dashboard")
    st.download_button = mock
    st.form = MagicMock()
    st.form_submit_button = MagicMock(return_value=False)
    st.checkbox = MagicMock(return_value=False)
    st.multiselect = MagicMock(side_effect=lambda label, options, **kwargs: kwargs.get("default", options[:2] if len(options) >= 2 else options))
    st.rerun = MagicMock()


def test_page_execution():
    mock_streamlit_runtime()

    pages = [
        ("Home Dashboard", render_home_page),
        ("Dataset Management", render_dataset_page),
        ("Model Configuration", render_model_config_page),
        ("Experiment Management", render_experiment_mgmt_page),
        ("Response Evaluation", render_response_eval_page),
        ("Manual Review", render_manual_review_page),
        ("Model Comparison", render_model_comparison_page),
        ("Attack Category Analysis", render_category_analysis_page),
        ("Results and Reports", render_results_reports_page),
        ("Website Security Testing", render_website_testing_page),
        ("Website Comparison", render_website_comparison_page),
        ("Custom Prompt & 3-Model Comparison", render_custom_prompt_comparison_page),
        ("Prompt Security Scanner", render_prompt_scanner_page),
        ("Settings", render_settings_page),
    ]

    print("=" * 70)
    print("CHECKING ALL 14 STREAMLIT DASHBOARD PAGES FOR RUNTIME ERRORS")
    print("=" * 70)

    for page_name, func in pages:
        try:
            func()
            print(f"  [OK] Page: {page_name:<35} -> Clean execution")
        except Exception as e:
            print(f"  [FAIL] Page: {page_name:<35} -> Exception: {e}")
            raise

    print("=" * 70)
    print("ALL 14 PAGES VERIFIED WITH ZERO RUNTIME ERRORS")
    print("=" * 70)


if __name__ == "__main__":
    test_page_execution()
