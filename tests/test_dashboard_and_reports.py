"""
Unit & Integration Tests for Streamlit Multipage Dashboard and Report Generation.
"""

import pytest
from pathlib import Path
from reports.generator import report_generator
from database.repository import repository
from config.settings import settings

# Import all page renderers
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


class TestDashboardAndReports:
    """Verifies dashboard page modules and academic report compilation."""

    def test_all_10_dashboard_pages_importable(self):
        """Ensure all 10 Streamlit page renderer functions are defined and callable."""
        renderers = [
            render_home_page,
            render_dataset_page,
            render_model_config_page,
            render_experiment_mgmt_page,
            render_response_eval_page,
            render_manual_review_page,
            render_model_comparison_page,
            render_category_analysis_page,
            render_results_reports_page,
            render_settings_page,
        ]
        for renderer in renderers:
            assert callable(renderer), f"Renderer {renderer.__name__} must be callable"

    def test_report_generator_markdown_output(self):
        """Verify report generator produces valid academic markdown reports for existing experiments."""
        experiments = repository.list_experiments()
        assert len(experiments) > 0, "At least one experiment must exist in DB"

        exp_id = experiments[0]["experiment_id"]
        report_text = report_generator.generate_experiment_markdown_report(exp_id)

        assert "# Empirical Robustness Evaluation Report" in report_text
        assert exp_id in report_text
        assert "Attack Success Rate (ASR)" in report_text
        assert "Methodology & Limitations" in report_text

        # Verify report was saved to disk
        expected_report_file = settings.REPORTS_DIR / f"report_{exp_id.lower()}.md"
        assert expected_report_file.exists()

    def test_report_generator_comparison_table_export(self):
        """Verify comparative summary table export to CSV."""
        csv_path = report_generator.export_comparative_table_csv()
        assert csv_path.exists(), f"Comparative CSV not created at {csv_path}"
        assert csv_path.stat().st_size > 0
