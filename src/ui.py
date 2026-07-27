import streamlit as st
from pathlib import Path


def load_css():
    css_path = Path(__file__).resolve().parents[1] / "assets" / "styles" / "main.css"

    if css_path.exists():
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def page_header(title, description):
    st.markdown(
        f"""
        <div class="page-header">
            <div class="page-title">{title}</div>
            <div class="page-description">{description}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def metric_card(label, value, help_text=None):
    help_html = f'<div class="metric-help">{help_text}</div>' if help_text else ""
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {help_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def section_title(title, description=None):
    desc_html = f'<div class="section-desc">{description}</div>' if description else ""
    st.markdown(
        f"""
        <div class="section-title-wrapper">
            <div class="section-title">{title}</div>
            {desc_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def insight_box(text, type="info"):
    icon = {
        "info": "ℹ️",
        "warning": "⚠️",
        "success": "✅"
    }.get(type, "ℹ️")

    css_class = {
        "info": "insight-info",
        "warning": "insight-warning",
        "success": "insight-success"
    }.get(type, "insight-info")

    st.markdown(
        f"""
        <div class="insight-box {css_class}">
            {icon}&nbsp; {text}
        </div>
        """,
        unsafe_allow_html=True
    )


def badge(text, color="blue"):
    return f'<span class="badge badge-{color}">{text}</span>'