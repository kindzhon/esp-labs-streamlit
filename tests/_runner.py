"""Test runner shim for AppTest.

Reads a JSON case from the EL_CASE environment variable and renders the requested
view with the requested session state and query parameters.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CASE = json.loads(os.environ.get("EL_CASE", "{}"))

st.session_state.setdefault("locale", CASE.get("locale", "en"))
st.session_state.setdefault("ticks", CASE.get("ticks", {}))
st.session_state.setdefault("last_lesson", CASE.get("last_lesson"))
st.session_state.setdefault("calm", CASE.get("calm", False))
st.session_state.update(CASE.get("state", {}))

for key, value in CASE.get("qp", {}).items():
    st.query_params[key] = value

view = CASE.get("view", "labs")
if view == "labs":
    from app.views import labs

    labs.labs_page()
elif view == "datasheet":
    from app.views import datasheet

    datasheet.datasheet_page()
elif view == "glossary":
    from app.views import glossary

    glossary.glossary_page()
elif view == "settings":
    from app.views import settings

    settings.settings_page()
elif view == "about":
    from app.views import about

    about.about_page()
else:
    raise SystemExit(f"unknown view: {view}")
