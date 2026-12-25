"""ESP32-S3 Bench Guide — Streamlit entry point.

Run locally:  streamlit run streamlit_app.py
Deploy:       Streamlit Community Cloud, main file ``streamlit_app.py``.
"""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="ESP32-S3 Bench Guide",
    page_icon="🔌",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from app import data, theme  # noqa: E402
from app.views import about, datasheet, glossary, labs, settings  # noqa: E402

# --------------------------------------------------------------------------- session state
if "locale" not in st.session_state:
    browser = getattr(st.context, "locale", None) or "en"
    st.session_state["locale"] = data.match_locale([browser])
if "ticks" not in st.session_state:
    st.session_state["ticks"] = {}
if "last_lesson" not in st.session_state:
    st.session_state["last_lesson"] = None
if "calm" not in st.session_state:
    st.session_state["calm"] = False

locale = st.session_state["locale"]
theme.inject_css(rtl=data.is_rtl(locale))

# --------------------------------------------------------------------------- navigation
pages = [
    st.Page(
        labs.labs_page,
        title=data.t(locale, "nav.labs"),
        icon="🧪",
        default=True,
    ),
    st.Page(
        datasheet.datasheet_page,
        title=data.t(locale, "nav.datasheet"),
        icon="📊",
        url_path="datasheet",
    ),
    st.Page(
        glossary.glossary_page,
        title=data.t(locale, "nav.glossary"),
        icon="📖",
        url_path="glossary",
    ),
    st.Page(
        settings.settings_page,
        title=data.t(locale, "nav.settings"),
        icon="⚙️",
        url_path="settings",
    ),
    st.Page(
        about.about_page,
        title=data.t(locale, "nav.about"),
        icon="ℹ️",
        url_path="about",
    ),
]

pg = st.navigation(pages, position="top")
pg.run()
