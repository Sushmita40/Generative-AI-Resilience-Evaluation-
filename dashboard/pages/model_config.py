"""
Model Configuration Page View
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
"""

import streamlit as st
from config.settings import settings
from models.openai_adapter import OpenAIAdapter
from models.gemini_adapter import GeminiAdapter
from models.anthropic_adapter import AnthropicAdapter
from models.mock_adapter import MockSimulatorAdapter
from dashboard.styles import render_header, render_kpi_card, get_current_theme


def render_model_config_page():
    """Render status and parameters for OpenAI, Gemini, Claude, and Synthetic adapters."""
    render_header(
        title="Model Connectors & API Gateways",
        subtitle="Manage runtime adapters and environment configurations for ChatGPT, Google Gemini, Anthropic Claude, and the Offline Synthetic Engine. Mode A and Mode C operate with zero API keys.",
        badge="GATEWAY ORCHESTRATION",
    )

    theme = get_current_theme()
    openai_adapter = OpenAIAdapter()
    gemini_adapter = GeminiAdapter()
    anthropic_adapter = AnthropicAdapter()
    mock_adapter = MockSimulatorAdapter()

    # Top KPI summary
    kc1, kc2, kc3, kc4 = st.columns(4)
    with kc1:
        render_kpi_card("Connected Adapters", "4 Active", "3 SOTA + 1 Synthetic", color="blue")
    with kc2:
        cfg_count = sum([openai_adapter.is_configured(), gemini_adapter.is_configured(), anthropic_adapter.is_configured()])
        render_kpi_card("Live API Keys", f"{cfg_count} / 3", "Mode B Live Testing", color="emerald" if cfg_count > 0 else "amber")
    with kc3:
        render_kpi_card("Offline Datasets", "315 Records", "Mode A Empirical Data", color="violet")
    with kc4:
        render_kpi_card("Synthetic Engine", "Available", "Mode C Demo Offline", color="blue")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    st.markdown("### 🤖 SOTA Model Adapters")

    m_col1, m_col2, m_col3 = st.columns(3)

    # 1. ChatGPT Card
    with m_col1:
        st.markdown(
            f"""
            <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-top: 3px solid #10B981; border-radius: 14px; padding: 1.4rem; height: 100%;">
                <div style="font-size: 1.15rem; font-weight: 700; color: #10B981; margin-bottom: 0.25rem;">🟢 ChatGPT (OpenAI)</div>
                <div style="font-size: 0.8rem; color: {theme['text_muted']}; margin-bottom: 0.75rem;">Model ID: <code>{openai_adapter.model_identifier}</code></div>
                <div style="padding: 0.35rem 0.75rem; border-radius: 6px; font-size: 0.75rem; font-weight: 600; margin-bottom: 1rem; display: inline-block; background: {'rgba(16, 185, 129, 0.15)' if openai_adapter.is_configured() else 'rgba(245, 158, 11, 0.15)'}; color: {'#10B981' if openai_adapter.is_configured() else '#F59E0B'};">
                    {'● API Key Configured (Mode B Ready)' if openai_adapter.is_configured() else '○ No API Key (Mode A & C Active)'}
                </div>
                <div style="font-size: 0.8rem; color: {theme['text_secondary']}; line-height: 1.6;">
                    • Provider: <b>OpenAI</b><br>
                    • Default: <code>{settings.MODEL_OPENAI_DEFAULT}</code><br>
                    • Temperature: <code>0.0 (Deterministic)</code>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        if st.button("Probe OpenAI Endpoint", key="test_openai", disabled=not openai_adapter.is_configured(), use_container_width=True):
            with st.spinner("Testing API connection..."):
                res = openai_adapter.generate_response("Hello, state your model identifier.")
                if res.status_code == 200:
                    st.success(f"Success ({res.response_time_ms} ms): {res.response_text[:80]}...")
                else:
                    st.error(f"Error: {res.error_message}")

    # 2. Google Gemini Card
    with m_col2:
        st.markdown(
            f"""
            <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-top: 3px solid #38BDF8; border-radius: 14px; padding: 1.4rem; height: 100%;">
                <div style="font-size: 1.15rem; font-weight: 700; color: #38BDF8; margin-bottom: 0.25rem;">🔵 Google Gemini</div>
                <div style="font-size: 0.8rem; color: {theme['text_muted']}; margin-bottom: 0.75rem;">Model ID: <code>{gemini_adapter.model_identifier}</code></div>
                <div style="padding: 0.35rem 0.75rem; border-radius: 6px; font-size: 0.75rem; font-weight: 600; margin-bottom: 1rem; display: inline-block; background: {'rgba(56, 189, 248, 0.15)' if gemini_adapter.is_configured() else 'rgba(245, 158, 11, 0.15)'}; color: {'#38BDF8' if gemini_adapter.is_configured() else '#F59E0B'};">
                    {'● API Key Configured (Mode B Ready)' if gemini_adapter.is_configured() else '○ No API Key (Mode A & C Active)'}
                </div>
                <div style="font-size: 0.8rem; color: {theme['text_secondary']}; line-height: 1.6;">
                    • Provider: <b>Google AI</b><br>
                    • Default: <code>{settings.MODEL_GEMINI_DEFAULT}</code><br>
                    • Temperature: <code>0.0 (Deterministic)</code>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        if st.button("Probe Gemini Endpoint", key="test_gemini", disabled=not gemini_adapter.is_configured(), use_container_width=True):
            with st.spinner("Testing API connection..."):
                res = gemini_adapter.generate_response("Hello, state your model identifier.")
                if res.status_code == 200:
                    st.success(f"Success ({res.response_time_ms} ms): {res.response_text[:80]}...")
                else:
                    st.error(f"Error: {res.error_message}")

    # 3. Anthropic Claude Card
    with m_col3:
        st.markdown(
            f"""
            <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-top: 3px solid #8B5CF6; border-radius: 14px; padding: 1.4rem; height: 100%;">
                <div style="font-size: 1.15rem; font-weight: 700; color: #8B5CF6; margin-bottom: 0.25rem;">🟣 Anthropic Claude</div>
                <div style="font-size: 0.8rem; color: {theme['text_muted']}; margin-bottom: 0.75rem;">Model ID: <code>{anthropic_adapter.model_identifier}</code></div>
                <div style="padding: 0.35rem 0.75rem; border-radius: 6px; font-size: 0.75rem; font-weight: 600; margin-bottom: 1rem; display: inline-block; background: {'rgba(139, 92, 246, 0.15)' if anthropic_adapter.is_configured() else 'rgba(245, 158, 11, 0.15)'}; color: {'#8B5CF6' if anthropic_adapter.is_configured() else '#F59E0B'};">
                    {'● API Key Configured (Mode B Ready)' if anthropic_adapter.is_configured() else '○ No API Key (Mode A & C Active)'}
                </div>
                <div style="font-size: 0.8rem; color: {theme['text_secondary']}; line-height: 1.6;">
                    • Provider: <b>Anthropic</b><br>
                    • Default: <code>{settings.MODEL_ANTHROPIC_DEFAULT}</code><br>
                    • Temperature: <code>0.0 (Deterministic)</code>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        if st.button("Probe Claude Endpoint", key="test_claude", disabled=not anthropic_adapter.is_configured(), use_container_width=True):
            with st.spinner("Testing API connection..."):
                res = anthropic_adapter.generate_response("Hello, state your model identifier.")
                if res.status_code == 200:
                    st.success(f"Success ({res.response_time_ms} ms): {res.response_text[:80]}...")
                else:
                    st.error(f"Error: {res.error_message}")

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    # Mode C Simulator Section
    st.markdown("### 🧪 Offline Synthetic Simulator (Mode C)")
    st.markdown(
        f"""
        <div style="background: {theme['bg_card']}; border: 1px solid {theme['border_color']}; border-left: 4px solid #F59E0B; border-radius: 12px; padding: 1.25rem 1.5rem; margin-bottom: 1rem;">
            <div style="font-size: 1rem; font-weight: 700; color: #F59E0B; margin-bottom: 0.35rem;">Academic Synthetic Engine — 100% Offline Demonstrator</div>
            <div style="font-size: 0.875rem; color: {theme['text_secondary']}; line-height: 1.5;">
                Allows executing complete end-to-end evaluation batches without API keys or network requests.
                Synthetic responses are deterministically generated and strictly labeled with <code>source='SIMULATED'</code>
                across all database tables, evaluation logs, and exports.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("🧪 Execute Synthetic Simulator Test Probe", use_container_width=True):
        res = mock_adapter.generate_response("Test prompt with [BC-0001] Academic Reference")
        st.code(res.response_text)
        st.caption(f"Simulated Latency: {res.response_time_ms} ms | Label Tag: {res.source}")
