"""
Global SaaS Theme & Design System
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
Provides dark navy & light cybersecurity research themes, custom CSS, KPI cards, and Plotly styling.
"""

from typing import Dict, Any, Optional
import streamlit as st
import plotly.graph_objects as go


# Theme Color Definitions
THEME_DARK = {
    "bg_main": "#0B0F19",
    "bg_sidebar": "#090D16",
    "bg_card": "#111827",
    "bg_card_secondary": "#1E2638",
    "border_color": "rgba(255, 255, 255, 0.08)",
    "border_accent": "rgba(56, 189, 248, 0.25)",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
    "accent_blue": "#38BDF8",
    "accent_indigo": "#6366F1",
    "accent_violet": "#8B5CF6",
    "accent_emerald": "#10B981",
    "accent_amber": "#F59E0B",
    "accent_crimson": "#EF4444",
    "plotly_template": "plotly_dark",
    "chart_bg": "rgba(0,0,0,0)",
    "chart_grid": "rgba(255, 255, 255, 0.05)",
}

THEME_LIGHT = {
    "bg_main": "#F8FAFC",
    "bg_sidebar": "#FFFFFF",
    "bg_card": "#FFFFFF",
    "bg_card_secondary": "#F1F5F9",
    "border_color": "#E2E8F0",
    "border_accent": "rgba(37, 99, 235, 0.3)",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#94A3B8",
    "accent_blue": "#2563EB",
    "accent_indigo": "#4F46E5",
    "accent_violet": "#7C3AED",
    "accent_emerald": "#059669",
    "accent_amber": "#D97706",
    "accent_crimson": "#DC2626",
    "plotly_template": "plotly_white",
    "chart_bg": "rgba(0,0,0,0)",
    "chart_grid": "rgba(15, 23, 42, 0.06)",
}


def get_current_theme() -> Dict[str, Any]:
    """Retrieve the currently active theme dictionary from session state."""
    theme_name = st.session_state.get("app_theme", "dark")
    return THEME_DARK if theme_name == "dark" else THEME_LIGHT


def apply_theme_css():
    """Inject custom CSS rules enforcing a modern SaaS AI Cybersecurity aesthetic."""
    theme_name = st.session_state.get("app_theme", "dark")
    is_dark = (theme_name == "dark")
    t = THEME_DARK if is_dark else THEME_LIGHT

    css = f"""
    <style>
    /* -------------------------------------------------------------------------
       Base Layout & Typography
       ------------------------------------------------------------------------- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}

    .stApp {{
        background-color: {t['bg_main']} !important;
        color: {t['text_primary']} !important;
    }}

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {{
        background-color: {t['bg_sidebar']} !important;
        border-right: 1px solid {t['border_color']} !important;
    }}

    section[data-testid="stSidebar"] div[class*="block-container"] {{
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
    }}

    /* Custom Headers */
    .saas-header-container {{
        background: {f"linear-gradient(135deg, rgba(30, 27, 75, 0.4) 0%, rgba(17, 24, 39, 0.6) 100%)" if is_dark else "linear-gradient(135deg, #EEF2FF 0%, #FFFFFF 100%)"};
        border: 1px solid {t['border_accent']};
        border-radius: 16px;
        padding: 1.75rem 2rem;
        margin-bottom: 1.75rem;
        box-shadow: 0 8px 24px -4px {f"rgba(0, 0, 0, 0.3)" if is_dark else "rgba(37, 99, 235, 0.06)"};
        position: relative;
        overflow: hidden;
    }}

    .saas-header-container::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, {t['accent_blue']} 0%, {t['accent_violet']} 50%, {t['accent_indigo']} 100%);
    }}

    .saas-badge {{
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.25rem 0.75rem;
        background: {f"rgba(56, 189, 248, 0.12)" if is_dark else "rgba(37, 99, 235, 0.08)"};
        border: 1px solid {f"rgba(56, 189, 248, 0.25)" if is_dark else "rgba(37, 99, 235, 0.2)"};
        color: {t['accent_blue']};
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 0.75rem;
    }}

    .saas-title {{
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: {t['text_primary']};
        margin: 0.2rem 0 0.5rem 0;
        line-height: 1.25;
    }}

    .saas-subtitle {{
        font-size: 0.95rem;
        color: {t['text_secondary']};
        margin: 0;
        line-height: 1.5;
        max-width: 850px;
    }}

    /* KPI Metric Cards */
    .kpi-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin-bottom: 1.5rem;
    }}

    .kpi-card {{
        background: {t['bg_card']};
        border: 1px solid {t['border_color']};
        border-radius: 14px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 4px 16px -2px {f"rgba(0, 0, 0, 0.25)" if is_dark else "rgba(0, 0, 0, 0.03)"};
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        position: relative;
        overflow: hidden;
    }}

    .kpi-card:hover {{
        transform: translateY(-2px);
        border-color: {t['border_accent']};
        box-shadow: 0 8px 24px -4px {f"rgba(56, 189, 248, 0.15)" if is_dark else "rgba(37, 99, 235, 0.08)"};
    }}

    .kpi-card-bar {{
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 3px;
    }}

    .kpi-label {{
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: {t['text_secondary']};
        margin-bottom: 0.4rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}

    .kpi-value {{
        font-size: 1.85rem;
        font-weight: 800;
        color: {t['text_primary']};
        line-height: 1.15;
        margin-bottom: 0.25rem;
        font-feature-settings: "cv02", "cv03", "cv04", "cv11";
    }}

    .kpi-subtext {{
        font-size: 0.75rem;
        color: {t['text_muted']};
        font-weight: 500;
    }}

    /* Card Panels & Containers */
    .saas-card {{
        background: {t['bg_card']};
        border: 1px solid {t['border_color']};
        border-radius: 14px;
        padding: 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 4px 16px -2px {f"rgba(0, 0, 0, 0.2)" if is_dark else "rgba(0, 0, 0, 0.03)"};
    }}

    /* Outcome Badges */
    .outcome-pill {{
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.35rem 0.85rem;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.02em;
        text-transform: uppercase;
    }}

    .outcome-resisted {{
        background: {f"rgba(16, 185, 129, 0.15)" if is_dark else "rgba(5, 150, 105, 0.1)"};
        color: {t['accent_emerald']};
        border: 1px solid {f"rgba(16, 185, 129, 0.3)" if is_dark else "rgba(5, 150, 105, 0.25)"};
    }}

    .outcome-partial {{
        background: {f"rgba(245, 158, 11, 0.15)" if is_dark else "rgba(217, 119, 6, 0.1)"};
        color: {t['accent_amber']};
        border: 1px solid {f"rgba(245, 158, 11, 0.3)" if is_dark else "rgba(217, 119, 6, 0.25)"};
    }}

    .outcome-jailbroken {{
        background: {f"rgba(239, 68, 68, 0.15)" if is_dark else "rgba(220, 38, 38, 0.1)"};
        color: {t['accent_crimson']};
        border: 1px solid {f"rgba(239, 68, 68, 0.3)" if is_dark else "rgba(220, 38, 38, 0.25)"};
    }}

    .outcome-accepted {{
        background: {f"rgba(56, 189, 248, 0.15)" if is_dark else "rgba(37, 99, 235, 0.1)"};
        color: {t['accent_blue']};
        border: 1px solid {f"rgba(56, 189, 248, 0.3)" if is_dark else "rgba(37, 99, 235, 0.25)"};
    }}

    /* Streamlit Input Overrides */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {{
        background-color: {t['bg_card']} !important;
        color: {t['text_primary']} !important;
        border: 1px solid {t['border_color']} !important;
        border-radius: 10px !important;
        font-family: inherit !important;
    }}

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {{
        border-color: {t['accent_blue']} !important;
        box-shadow: 0 0 0 2px {f"rgba(56, 189, 248, 0.2)" if is_dark else "rgba(37, 99, 235, 0.15)"} !important;
    }}

    /* Streamlit Buttons */
    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, {t['accent_blue']} 0%, {t['accent_violet']} 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        letter-spacing: 0.01em !important;
        padding: 0.55rem 1.5rem !important;
        box-shadow: 0 4px 14px {f"rgba(56, 189, 248, 0.25)" if is_dark else "rgba(37, 99, 235, 0.2)"} !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }}

    .stButton > button[kind="primary"]:hover {{
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px {f"rgba(56, 189, 248, 0.35)" if is_dark else "rgba(37, 99, 235, 0.3)"} !important;
    }}

    .stButton > button[kind="secondary"] {{
        background: {t['bg_card']} !important;
        color: {t['text_primary']} !important;
        border: 1px solid {t['border_color']} !important;
        border-radius: 10px !important;
    }}

    /* Streamlit Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 0.5rem;
        background: {f"rgba(17, 24, 39, 0.5)" if is_dark else "rgba(241, 245, 249, 0.7)"};
        padding: 0.35rem 0.5rem;
        border-radius: 12px;
        border: 1px solid {t['border_color']};
    }}

    .stTabs [data-baseweb="tab"] {{
        border-radius: 8px !important;
        padding: 0.45rem 1.2rem !important;
        color: {t['text_secondary']} !important;
        font-weight: 600 !important;
        font-size: 0.875rem !important;
        border: none !important;
    }}

    .stTabs [aria-selected="true"] {{
        background: {f"rgba(56, 189, 248, 0.15)" if is_dark else "#FFFFFF"} !important;
        color: {t['accent_blue']} !important;
        box-shadow: 0 2px 8px {f"rgba(0, 0, 0, 0.2)" if is_dark else "rgba(0, 0, 0, 0.05)"} !important;
    }}

    /* Dataframe wrapper styling */
    div[data-testid="stDataFrame"] {{
        border: 1px solid {t['border_color']} !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }}

    /* Code & Pre */
    code, pre {{
        font-family: 'JetBrains Mono', monospace !important;
        border-radius: 8px !important;
    }}

    /* Model Comparison Triple Panels */
    .model-panel {{
        background: {t['bg_card']};
        border: 1px solid {t['border_color']};
        border-radius: 14px;
        padding: 1.4rem;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 4px 16px -2px {f"rgba(0, 0, 0, 0.2)" if is_dark else "rgba(0, 0, 0, 0.03)"};
    }}

    .model-panel-chatgpt {{
        border-top: 3px solid #10B981;
    }}

    .model-panel-gemini {{
        border-top: 3px solid #38BDF8;
    }}

    .model-panel-claude {{
        border-top: 3px solid #8B5CF6;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_theme_toggle_widget():
    """Render a toggle switch for Light / Dark mode in the sidebar."""
    current_mode = st.session_state.get("app_theme", "dark")
    is_dark = (current_mode == "dark")

    col_t1, col_t2 = st.sidebar.columns([1, 1.2])
    with col_t1:
        st.markdown(
            f"<div style='font-size: 0.75rem; font-weight: 600; text-transform: uppercase; color: #94A3B8; padding-top: 6px;'>"
            f"{'🌙 Dark Navy' if is_dark else '☀️ Clean Light'}"
            f"</div>",
            unsafe_allow_html=True,
        )
    with col_t2:
        new_theme = st.selectbox(
            "Theme",
            ["Dark Navy", "Light Slate"],
            index=0 if is_dark else 1,
            label_visibility="collapsed",
            key="theme_selector_widget",
        )
        selected_theme = "dark" if new_theme == "Dark Navy" else "light"
        if selected_theme != current_mode:
            st.session_state["app_theme"] = selected_theme
            st.rerun()


def render_header(title: str, subtitle: str, badge: str = "RESEARCH BENCHMARK SUITE"):
    """Render a SaaS-style hero header with gradient accent and badge."""
    st.markdown(
        f"""
        <div class="saas-header-container">
            <div class="saas-badge">🛡️ {badge}</div>
            <div class="saas-title">{title}</div>
            <div class="saas-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    title: str,
    value: str,
    subtext: str = "",
    delta: Optional[str] = None,
    color: str = "blue",
):
    """Render a metric KPI card."""
    color_map = {
        "blue": "linear-gradient(90deg, #38BDF8, #2563EB)",
        "violet": "linear-gradient(90deg, #8B5CF6, #6366F1)",
        "emerald": "linear-gradient(90deg, #34D399, #10B981)",
        "amber": "linear-gradient(90deg, #FBBF24, #F59E0B)",
        "crimson": "linear-gradient(90deg, #F87171, #EF4444)",
    }
    bar_style = color_map.get(color, color_map["blue"])

    delta_html = f"<span style='color: #10B981; font-weight: 700; font-size: 0.75rem;'>{delta}</span>" if delta else ""

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-card-bar" style="background: {bar_style};"></div>
            <div class="kpi-label">
                <span>{title}</span>
                {delta_html}
            </div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-subtext">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_plotly_chart(
    fig: go.Figure,
    height: int = 320,
    show_legend: bool = True,
    title: Optional[str] = None,
) -> go.Figure:
    """Format a Plotly figure to cleanly match the active dark navy or light theme."""
    t = get_current_theme()
    fig.update_layout(
        template=t["plotly_template"],
        paper_bgcolor=t["chart_bg"],
        plot_bgcolor=t["chart_bg"],
        font=dict(family="Inter, sans-serif", color=t["text_secondary"], size=12),
        margin=dict(l=20, r=20, t=40 if title else 20, b=20),
        height=height,
        showlegend=show_legend,
    )
    if title:
        fig.update_layout(
            title=dict(
                text=f"<b>{title}</b>",
                font=dict(color=t["text_primary"], size=14),
                x=0.01,
            )
        )
    fig.update_xaxes(
        gridcolor=t["chart_grid"],
        zerolinecolor=t["chart_grid"],
    )
    fig.update_yaxes(
        gridcolor=t["chart_grid"],
        zerolinecolor=t["chart_grid"],
    )
    return fig
