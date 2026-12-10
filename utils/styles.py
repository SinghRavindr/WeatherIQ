from pathlib import Path
import streamlit as st


def apply_global_styles():
    css_path = Path(__file__).resolve().parent / "theme.css"
    css = css_path.read_text(encoding="utf-8")

    st.markdown(
        f"<style>\n{css}\n</style>",
        unsafe_allow_html=True
    )