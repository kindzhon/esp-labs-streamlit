"""Settings: language, calm mode, progress."""

from __future__ import annotations

import streamlit as st

from .. import data
from ..theme import chip, esc, footer, html_block


def settings_page() -> None:
    locale = st.session_state.get("locale", "en")
    html_block(
        f'<div class="el-card" style="border-top:5px solid var(--el-ok)">'
        f'<div class="el-kicker">{esc(data.t(locale, "settings.page.eyebrow"))}</div>'
        f'<h1 style="margin:.3rem 0 .35rem;font-size:2rem">{esc(data.t(locale, "settings.title"))}</h1>'
        f'<div style="font-size:1.02rem;color:var(--el-muted)">{esc(data.t(locale, "settings.lead"))}</div>'
        f"</div>"
    )
    st.write("")

    left, right = st.columns([1, 1], gap="large")
    with left:
        html_block(
            f'<div class="el-card tight"><div class="el-kicker">{esc(data.t(locale, "settings.language"))}</div>'
            f'<div class="el-small el-muted" style="margin:.3rem 0 .6rem">{esc(data.t(locale, "settings.languageHint"))}</div></div>'
        )
        locs = data.locales()
        codes = [l["code"] for l in locs]
        names = {l["code"]: l["nativeName"] for l in locs}
        st.selectbox(
            data.t(locale, "settings.language"),
            options=codes,
            format_func=lambda c: names.get(c, c),
            key="locale",
            label_visibility="collapsed",
        )
    with right:
        html_block(
            f'<div class="el-card tight"><div class="el-kicker">{esc(data.t(locale, "settings.calm"))}</div>'
            f'<div class="el-small el-muted" style="margin:.3rem 0 .6rem">{esc(data.t(locale, "settings.calmHint"))}</div></div>'
        )
        st.toggle(data.t(locale, "settings.calm"), key="calm")

    st.write("")
    ticks = st.session_state.get("ticks", {})
    done = sum(1 for v in ticks.values() if v)
    html_block(
        f'<div class="el-card tight"><div class="el-kicker">{esc(data.t(locale, "settings.progress"))}</div>'
        f'<div style="margin:.35rem 0 .3rem">{esc(data.t(locale, "settings.done", done=done))}</div>'
        f'<div class="el-small el-muted">{esc(data.t(locale, "settings.resetHint"))} · {esc(data.t(locale, "labs.sessionNote"))}</div></div>'
    )
    if st.button(data.t(locale, "settings.reset"), key="reset-progress"):
        st.session_state["ticks"] = {}
        st.session_state["last_lesson"] = None
        for key in [k for k in st.session_state.keys() if str(k).startswith("step-")]:
            st.session_state[key] = False
        st.toast(data.t(locale, "settings.reset"))
        st.rerun()

    st.write("")
    html_block(
        f'<div class="el-card tight" style="border-left:4px solid var(--el-copper)">'
        f'<div class="el-small">{esc(data.t(locale, "labs.sessionNote"))}</div></div>'
    )
    footer(locale)
