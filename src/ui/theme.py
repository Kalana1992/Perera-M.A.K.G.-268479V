
from pathlib import Path
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CSS_PATH = PROJECT_ROOT / ".streamlit" / "style.css"


def apply_global_styles():
    """Apply the shared enterprise dashboard stylesheet."""

    if not CSS_PATH.exists():
        st.warning("Dashboard stylesheet not found.")
        return

    css = CSS_PATH.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )
