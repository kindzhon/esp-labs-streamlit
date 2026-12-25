"""C++ phrasebook: every word the labs use, explained three ways."""

from __future__ import annotations

import streamlit as st

from .. import data
from ..theme import chip, esc, footer, html_block


def glossary_page() -> None:
    locale = st.session_state.get("locale", "en")
    gl = data.glossary(locale)
    entries = gl.get("entries", [])
    topics = gl.get("topics", {})

    html_block(
        f'<div class="el-card" style="border-top:5px solid var(--el-copper)">'
        f'<div class="el-kicker">{esc(data.t(locale, "nav.glossary"))}</div>'
        f'<h1 style="margin:.3rem 0 .35rem;font-size:2rem">{esc(data.t(locale, "glossary.title"))}</h1>'
        f'<div style="font-size:1.02rem;color:var(--el-muted)">{esc(data.t(locale, "glossary.lead"))}</div>'
        f'<div class="el-chips" style="margin-top:.65rem">{chip(esc(data.t(locale, "glossary.count", count=len(entries))), "copper mono")}</div>'
        f"</div>"
    )
    st.write("")
    c1, c2 = st.columns([2, 1.2], gap="small")
    with c1:
        query = st.text_input(
            data.t(locale, "glossary.search"),
            key="glossary-search",
            label_visibility="collapsed",
            placeholder=data.t(locale, "glossary.search"),
        )
    with c2:
        topic_ids = ["all"] + list(topics.keys())
        topic = st.selectbox(
            data.t(locale, "glossary.allTopics"),
            options=topic_ids,
            format_func=lambda t: data.t(locale, "glossary.allTopics") if t == "all" else topics.get(t, {}).get("title", t),
            key="glossary-topic",
            label_visibility="collapsed",
        )

    q = (query or "").strip().lower()
    shown = []
    for e in entries:
        if topic != "all" and e.get("topic") != topic:
            continue
        if q:
            hay = " ".join([e.get("term", ""), e.get("short", ""), e.get("simple", ""), e.get("deep", "")]).lower()
            if q not in hay:
                continue
        shown.append(e)

    if not shown:
        st.info(data.t(locale, "ds.readNoHits"))
        footer(locale)
        return

    cards = []
    for e in shown:
        topic_title = topics.get(e.get("topic", ""), {}).get("title", e.get("topic", ""))
        simple = e.get("simple")
        deep = e.get("deep")
        example = e.get("example")
        cards.append(
            '<div class="el-word">'
            f'<div><span class="term">{esc(e.get("term", ""))}</span>'
            f'<span class="topic el-chip dim">{esc(topic_title)}</span></div>'
            f'<div class="short">{e.get("short", "")}</div>'
            + (f'<div class="simple"><b>{esc(data.t(locale, "glossary.simple"))}:</b> {simple}</div>' if simple else "")
            + (f'<div class="deep"><b>{esc(data.t(locale, "glossary.deep"))}:</b> {deep}</div>' if deep else "")
            + (f'<div class="ex">{esc(example)}</div>' if example else "")
            + "</div>"
        )
    html_block("".join(cards))
    footer(locale)
