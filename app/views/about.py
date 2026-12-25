"""About page: credit the original project and describe this Streamlit edition."""

from __future__ import annotations

import streamlit as st

from .. import data
from ..theme import esc, footer, html_block


def about_page() -> None:
    locale = st.session_state.get("locale", "en")
    html_block(
        f'<div class="el-hero" style="padding:28px 32px 26px">'
        f'<div class="el-kicker">ESP32-S3 · Streamlit edition</div>'
        f'<h1 style="font-size:clamp(2rem,5vw,3rem)">{esc(data.t(locale, "about.title"))}</h1>'
        f'<p class="motto">{esc(data.t(locale, "about.lead"))}</p></div>'
    )
    st.write("")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        html_block(
            f'<div class="el-card"><div class="el-kicker">{esc(data.t(locale, "about.original"))}</div>'
            f'<h3 style="margin-top:.35rem">ESP32 Labs: the bench guide</h3>'
            f'<p>{esc(data.t(locale, "about.originalText"))}</p>'
            f'<p class="el-small el-muted">Abderrehmen Gharsallah · MIT License</p></div>'
        )
    with c2:
        html_block(
            f'<div class="el-card"><div class="el-kicker">{esc(data.t(locale, "about.thisEdition"))}</div>'
            f'<h3 style="margin-top:.35rem">Streamlit + Python</h3>'
            f'<p>{esc(data.t(locale, "about.thisEditionText"))}</p>'
            f'<p class="el-small el-muted">{esc(data.t(locale, "about.stackText"))}</p></div>'
        )
    st.write("")
    html_block(
        f'<div class="el-card"><div class="el-kicker">{esc(data.t(locale, "about.license"))}</div>'
        f'<p style="margin-top:.4rem">{esc(data.t(locale, "about.licenseText"))}</p></div>'
    )
    st.write("")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.link_button("Live guide (original) ↗", "https://esp-labs-web.vercel.app")
    with c2:
        st.link_button("esp-labs-web on GitHub ↗", "https://github.com/agharsallah/esp-labs-web")
    with c3:
        st.link_button("Firmware repo: esp-labs ↗", "https://github.com/agharsallah/esp-labs")
    st.write("")
    html_block(
        '<div class="el-card tight"><div class="el-kicker">Credits</div>'
        '<p style="margin:.4rem 0 0">Lesson content, chip data, translations, firmware and the original '
        'simulators come from <b>ESP32 Labs</b> by Abderrehmen Gharsallah. This Streamlit edition '
        're-packages them and rebuilds the interactive previews as self-contained HTML components. '
        'The ESP32-S3 reference text belongs to Espressif Systems and is kept in its original English.</p></div>'
    )
    footer(locale)
