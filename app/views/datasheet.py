"""Datasheet section: overview, pins, peripheral atlas, inside (memory/clocks/power), reference reader."""

from __future__ import annotations

import html
import re
from typing import Any

import streamlit as st

from .. import data, reference
from ..theme import chip, esc, footer, html_block, section_label
from .labs import board_svg, goto_home

FAMILY_COLOR = {
    "system": "#b0601f",
    "memory": "#8e4ec6",
    "security": "#e5484d",
    "connectivity": "#2563c9",
    "timing": "#f07a2a",
    "analog": "#13a39a",
    "radio": "#1d5fd1",
}
FAMILY_ORDER = ["system", "memory", "security", "connectivity", "timing", "analog", "radio"]
DOC_NAMES = {"A": "Board guide", "M": "Module datasheet", "C": "Chip datasheet", "T": "Technical reference", "X": "Appendix"}
IMPORTANCE_MARK = {"key": "◆", "gotcha": "▲", "detail": "◇"}


def _qp(name: str, default: str | None = None) -> str | None:
    value = st.query_params.get(name)
    if value is None:
        return default
    if isinstance(value, (list, tuple)):
        return value[0] if value else default
    return str(value)


def _family_label(locale: str, fam: str) -> str:
    return data.raw_ui(locale, f"chip.scenes.families.{fam}", fam.capitalize())


def _source_chip(locale: str, source: dict[str, Any] | None) -> str:
    if not source:
        return ""
    doc = source.get("doc", "")
    sec = source.get("section", "")
    name = data.raw_ui(locale, f"chip.source.docs.{doc}", DOC_NAMES.get(doc, doc))
    return f'<span class="el-chip mono dim" title="{esc(name)}">§ {esc(sec)}</span>'


def _fact_html(locale: str, fact: dict[str, Any]) -> str:
    imp = fact.get("importance", "detail")
    mark = IMPORTANCE_MARK.get(imp, "◇")
    cls = "gotcha" if imp == "gotcha" else ("key" if imp == "key" else "")
    return (
        f'<div class="el-fact {cls}"><span class="mark">{mark}</span>'
        f'<div class="txt">{fact.get("text", "")}'
        f'<div class="src">{_source_chip(locale, fact.get("source"))}</div></div></div>'
    )


# --------------------------------------------------------------------------- overview
def _overview(locale: str) -> None:
    c = data.chip(locale)
    kicker = data.raw_ui(locale, "chip.home.kicker", data.t(locale, "ds.title"))
    lead = data.raw_ui(locale, "chip.home.lead", data.t(locale, "ds.lead"))
    html_block(
        f'<div class="el-hero" style="padding:28px 32px 26px">'
        f'<div class="el-kicker">{esc(kicker)}</div>'
        f'<h1 style="font-size:clamp(2rem,5vw,3.2rem)">ESP32<span class="accent">-S3</span></h1>'
        f'<p class="motto" style="margin-bottom:.2rem">{esc(lead)}</p></div>'
    )
    st.write("")
    section_label(1, data.raw_ui(locale, "chip.home.numbers", data.t(locale, "ds.headline")))
    metrics = "".join(
        f'<div class="el-metric"><div class="v">{esc(h.get("value", ""))}<small>{esc(h.get("unit", ""))}</small></div>'
        f'<div class="l">{esc(h.get("label", ""))}</div></div>'
        for h in c.get("headline", [])
    )
    html_block(f'<div class="el-metric-grid">{metrics}</div>')
    st.write("")

    left, right = st.columns([1.05, 1], gap="large")
    with left:
        section_label(2, data.raw_ui(locale, "chip.home.families", data.t(locale, "ds.families")))
        by_fam: dict[str, list[dict[str, Any]]] = {}
        for b in c.get("blocks", []):
            by_fam.setdefault(b.get("family", "system"), []).append(b)
        cards = []
        for fam in FAMILY_ORDER:
            blocks = by_fam.get(fam, [])
            if not blocks:
                continue
            col = FAMILY_COLOR.get(fam, "#56645f")
            names = " ".join(
                f'<a href="?ds=atlas&block={esc(b["id"])}" target="_self" class="el-chip" style="text-decoration:none">{esc(b["name"])}</a>'
                for b in blocks
            )
            cards.append(
                f'<div class="el-card tight" style="border-left:4px solid {col}">'
                f'<div style="display:flex;justify-content:space-between;align-items:baseline">'
                f'<b style="font-size:.95rem">{esc(_family_label(locale, fam))}</b>'
                f'<span class="el-small el-muted">{esc(data.t(locale, "chip.home.familyCount", count=len(blocks)))}</span></div>'
                f'<div class="el-chips" style="margin-top:.45rem">{names}</div></div>'
            )
        html_block('<div style="display:grid;gap:8px">' + "".join(cards) + "</div>")
    with right:
        section_label(3, data.raw_ui(locale, "chip.home.gotchas", data.t(locale, "ds.gotchas")))
        gotchas = c.get("gotchas", [])[:6]
        html_block("".join(_fact_html(locale, g) for g in gotchas))

    st.write("")
    section_label(4, data.raw_ui(locale, "chip.atlas.kicker", data.t(locale, "ds.keyFacts")))
    facts = c.get("facts", [])
    html_block("".join(_fact_html(locale, f) for f in facts))


# --------------------------------------------------------------------------- pins
def _used_gpios(locale: str) -> set[int]:
    used: set[int] = set()
    for entry in data.active_lessons(locale):
        for variant in entry.get("variants") or [None]:
            resolved = data.resolve_lesson(entry, variant["key"] if variant else None)
            for p in resolved.get("pins") or []:
                pin = str(p.get("pin", ""))
                if pin.isdigit():
                    used.add(int(pin))
    return used


def _pin_board_highlight(gpio: int) -> list[dict[str, Any]]:
    meta = data.board()
    label = str(gpio)
    for side in ("L", "R"):
        if label in meta["header"][side]:
            idx = meta["header"][side].index(label)
            return [{"pin": label, "side": side, "idx": idx}]
    return []


def _pins(locale: str) -> None:
    c = data.chip(locale)
    pins = c.get("pins", [])
    used = _used_gpios(locale)
    lead_t = data.raw_ui(locale, "chip.pins.lead", "{{count}} GPIOs, each with several jobs. Our labs have wired {{used}} of them.")
    lead = lead_t.replace("{{count}}", str(len(pins))).replace("{{used}}", str(len(used & {p['gpio'] for p in pins})))
    html_block(f'<div class="el-card tight"><div class="el-kicker">{esc(data.raw_ui(locale, "chip.pins.kicker", "Pins"))}</div>'
               f'<div style="font-size:1.02rem;margin-top:.25rem">{esc(lead)}</div></div>')
    st.write("")

    selected = _qp("pin")
    try:
        selected_gpio = int(selected) if selected is not None else 0
    except ValueError:
        selected_gpio = 0
    if not any(p["gpio"] == selected_gpio for p in pins):
        selected_gpio = pins[0]["gpio"] if pins else 0

    gotcha_by_id = {g["id"]: g for g in c.get("gotchas", [])}
    left, right = st.columns([1, 1.15], gap="large")
    with left:
        cells = []
        for p in pins:
            gpio = p["gpio"]
            cls = ["el-pin"]
            if gpio in used:
                cls.append("used")
            if gpio == selected_gpio:
                cls.append("sel")
            if p.get("gotchas"):
                cls.append("hazard")
            cells.append(
                f'<a class="{" ".join(cls)}" href="?ds=pins&pin={gpio}" target="_self">GPIO{gpio}</a>'
            )
        html_block(
            '<div class="el-card tight"><div class="el-kicker" style="margin-bottom:.5rem">'
            + esc(data.raw_ui(locale, "chip.pins.pick", "Pick a pin"))
            + '</div><div class="el-pin-grid">'
            + "".join(cells)
            + '</div><div class="el-small el-muted" style="margin-top:.55rem">'
            + esc(data.raw_ui(locale, "chip.pins.pickLegend", ""))
            + "</div></div>"
        )
    with right:
        p = next((x for x in pins if x["gpio"] == selected_gpio), None)
        if p:
            funcs = p.get("functions", [])
            func_chips = "".join(chip(esc(f.get("symbol", "")), "mono learn") for f in funcs)
            rows = []
            if p.get("onHeader") is False:
                rows.append(f'<div class="el-note" style="margin-bottom:.5rem">{esc(data.raw_ui(locale, "chip.pins.offHeader", "Not on the DevKitC header."))}</div>')
            if p.get("strapping"):
                rows.append(
                    f'<div style="margin-top:.6rem"><span class="el-kicker">{esc(data.raw_ui(locale, "chip.pins.strapping", "Strapping:"))}</span> '
                    f'<span>{esc(p["strapping"])}</span></div>'
                )
            gotchas_html = []
            for gid in p.get("gotchas", []):
                g = gotcha_by_id.get(gid)
                if g:
                    gotchas_html.append(_fact_html(locale, g))
            html_block(
                f'<div class="el-card" style="border-top:4px solid {"#b0601f" if p.get("gotchas") else "#1f7a4a"}">'
                f'<div style="display:flex;justify-content:space-between;align-items:baseline">'
                f'<h3 style="font-size:1.35rem;margin:0">GPIO{selected_gpio}</h3>'
                f'<span class="el-small el-muted">{"on the DevKitC header" if p.get("onHeader") else "module-only pin"}</span></div>'
                f'<div class="el-chips" style="margin-top:.55rem">{func_chips}</div>'
                + "".join(rows)
                + ("".join(gotchas_html) if gotchas_html else "")
                + "</div>"
            )
            if p.get("onHeader"):
                html_block('<div class="el-board" style="margin-top:.6rem">' + board_svg(_pin_board_highlight(selected_gpio)) + "</div>")


# --------------------------------------------------------------------------- atlas
def _atlas(locale: str, block_id: str | None) -> None:
    c = data.chip(locale)
    blocks = c.get("blocks", [])
    if block_id:
        block = next((b for b in blocks if b["id"] == block_id), None)
        if block:
            _block_page(locale, block)
            return
        st.warning("Unknown block: " + block_id)

    kicker = data.raw_ui(locale, "chip.atlas.kicker", data.t(locale, "ds.tab.atlas"))
    lead_t = data.raw_ui(locale, "chip.atlas.lead", data.t(locale, "ds.lead"))
    lead = lead_t.replace("{{count}}", str(len(blocks)))
    html_block(f'<div class="el-card tight"><div class="el-kicker">{esc(kicker)}</div>'
               f'<div style="font-size:1.02rem;margin-top:.25rem">{esc(lead)}</div></div>')
    st.write("")

    f1, f2, f3 = st.columns([2.2, 1.2, 1.2], gap="small")
    with f1:
        query = st.text_input(data.t(locale, "ds.search"), key="atlas-search", label_visibility="collapsed", placeholder=data.t(locale, "ds.search"))
    with f2:
        fams = ["all"] + FAMILY_ORDER
        fam = st.selectbox(
            data.t(locale, "ds.family"),
            options=fams,
            format_func=lambda f: data.t(locale, "ds.all") if f == "all" else _family_label(locale, f),
            key="atlas-family",
            label_visibility="collapsed",
        )
    with f3:
        used_only = st.checkbox(data.raw_ui(locale, "chip.atlas.usedLabel", data.t(locale, "ds.usedInLabs")), key="atlas-used")

    def is_used(b: dict[str, Any]) -> bool:
        usage = b.get("usage") or {}
        return bool(usage.get("firmware") or usage.get("tracks"))

    q = (query or "").strip().lower()
    filtered = []
    for b in blocks:
        if fam != "all" and b.get("family") != fam:
            continue
        if used_only and not is_used(b):
            continue
        if q:
            hay = " ".join([b.get("name", ""), b.get("short", ""), " ".join(f.get("text", "") for f in b.get("facts", []))]).lower()
            if q not in hay:
                continue
        filtered.append(b)

    html_block(
        f'<div class="el-small el-muted" style="margin:.2rem 0 .5rem">'
        f'{esc(data.raw_ui(locale, "chip.atlas.results", "{{count}} blocks shown").replace("{{count}}", str(len(filtered))))}</div>'
    )
    tiles = []
    for b in filtered:
        col = FAMILY_COLOR.get(b.get("family", "system"), "#56645f")
        spark = b.get("spark") or {}
        meta = [chip(esc(_family_label(locale, b.get("family", ""))), "dim")]
        if spark:
            meta.append(chip(esc(f"{spark.get('value')} {spark.get('unit')}"), "mono"))
        if is_used(b):
            meta.append(chip("● " + esc(data.t(locale, "ds.usedInLabs")), "ok"))
        tiles.append(
            f'<a class="el-block-tile" style="--fam:{col}" href="?ds=atlas&block={esc(b["id"])}" target="_self">'
            f'<div class="n">{esc(b["name"])}</div>'
            f'<div class="s">{esc(b["short"])}</div>'
            f'<div class="meta">{"".join(meta)}</div></a>'
        )
    if tiles:
        html_block('<div class="el-block-grid">' + "".join(tiles) + "</div>")
    else:
        st.info(data.t(locale, "ds.readNoHits"))


def _block_page(locale: str, block: dict[str, Any]) -> None:
    c = data.chip(locale)
    if st.button("← " + data.t(locale, "ds.backAtlas"), key="back-atlas"):
        if "block" in st.query_params:
            del st.query_params["block"]
        st.rerun()
    col = FAMILY_COLOR.get(block.get("family", "system"), "#56645f")
    spark = block.get("spark") or {}
    fam_label = _family_label(locale, block.get("family", ""))
    depth = block.get("depth", "listed")
    html_block(
        f'<div class="el-card" style="border-top:5px solid {col}">'
        f'<div class="el-kicker">{esc(fam_label)} · {esc(data.t(locale, "ds.block"))}</div>'
        f'<h1 style="margin:.25rem 0 .3rem;font-size:2rem">{esc(block["name"])}</h1>'
        f'<div style="font-size:1.05rem;color:var(--el-muted)">{esc(block["short"])}</div>'
        f'<div class="el-chips" style="margin-top:.7rem">'
        + (chip(esc(f"{spark.get('value')} {spark.get('unit')}"), "copper mono") if spark else "")
        + chip(esc(depth), "dim")
        + chip(esc(f"{len(block.get('facts', []))} " + data.t(locale, "ds.facts")), "")
        + "</div></div>"
    )
    st.write("")
    n = 0

    facts = block.get("facts", [])
    if facts:
        n += 1
        section_label(n, data.t(locale, "ds.facts"))
        html_block("".join(_fact_html(locale, f) for f in facts))

    registers = block.get("registers") or []
    if registers:
        n += 1
        section_label(n, data.t(locale, "ds.registers"))
        reg_html = []
        for reg in registers:
            fields = "".join(
                f'<div class="field"><span class="bits">{esc(f.get("bits", ""))}</span>'
                f'<span class="fsym">{esc(f.get("symbol", ""))}</span>'
                f'<span>{f.get("does", "")}</span></div>'
                for f in reg.get("fields", [])
            )
            reg_html.append(
                f'<div class="el-reg"><span class="sym">{esc(reg.get("symbol", ""))}</span>'
                f'<span class="off">{esc(reg.get("offset", ""))}</span>{fields}'
                f'<div class="src" style="margin-top:.4rem">{_source_chip(locale, reg.get("source"))}</div></div>'
            )
        html_block("".join(reg_html))

    gotchas = [g for g in c.get("gotchas", []) if block["id"] in (g.get("blocks") or [])]
    if gotchas:
        n += 1
        section_label(n, data.t(locale, "ds.gotchas"))
        html_block("".join(_fact_html(locale, g) for g in gotchas))

    usage = block.get("usage") or {}
    if usage:
        n += 1
        section_label(n, data.t(locale, "ds.usedInLabs"))
        bits = []
        if usage.get("firmware"):
            bits.append(chip("Every firmware lab: CPU · memory · flash · cache · boot ROM · watchdogs", "ok"))
        for t in usage.get("tracks") or []:
            bits.append(chip(f"Track: {t}", "info"))
        if usage.get("pins"):
            bits.append(chip(f"Pins: {', '.join(str(x) for x in usage['pins'])}", "mono"))
        html_block(f'<div class="el-chips">{"".join(bits)}</div>')

    chapter = block.get("chapter") or {}
    ref_id = f"{chapter.get('doc', '')}{chapter.get('section', '')}" if chapter else ""
    idx = reference.chapter_index_for_ref(ref_id)
    if idx is not None:
        st.write("")
        st.link_button(
            data.raw_ui(locale, "chip.source.read", "Read the full section") + " ↗",
            url=f"?ds=read&ref={ref_id}",
        )


# --------------------------------------------------------------------------- inside
def _inside(locale: str) -> None:
    c = data.chip(locale)
    lead = data.raw_ui(locale, "chip.pages.inside", data.t(locale, "ds.tab.inside"))
    html_block(f'<div class="el-card tight"><div class="el-kicker">{esc(data.t(locale, "ds.title"))}</div>'
               f'<div style="font-size:1.05rem;margin-top:.25rem">{esc(lead)}</div></div>')

    section_label(1, data.t(locale, "ds.memory"))
    rows = []
    for m in c.get("memory", []):
        yours = chip("yours", "ok") if m.get("yours") else ""
        rows.append(
            f'<tr><td><b>{esc(m.get("name", ""))}</b></td><td>{esc(m.get("kind", ""))}</td>'
            f'<td class="cmd"><code>{esc(m.get("start", ""))} – {esc(m.get("end", ""))}</code></td>'
            f'<td>{yours}</td><td>{esc(m.get("note", ""))}</td>'
            f'<td>{_source_chip(locale, m.get("source"))}</td></tr>'
        )
    html_block(
        '<div class="el-table-wrap"><table class="el-table"><thead><tr>'
        f'<th>{esc(data.t(locale, "ds.memory"))}</th><th>Kind</th><th>Range</th><th></th><th>Note</th><th>{esc(data.t(locale, "ds.source"))}</th>'
        "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>"
    )

    st.write("")
    section_label(2, data.t(locale, "ds.clocks"))
    clocks = c.get("clocks") or {}
    nodes = clocks.get("nodes", [])
    node_rows = []
    for n in nodes:
        mhz = n.get("mhz") or []
        mhz_txt = " / ".join(str(x) for x in mhz) if isinstance(mhz, list) else str(mhz)
        node_rows.append(
            f'<tr><td class="cmd"><code>{esc(n.get("id", ""))}</code></td><td><b>{esc(n.get("name", ""))}</b></td>'
            f'<td>{esc(n.get("kind", ""))}</td><td class="cmd">{esc(mhz_txt)} MHz</td>'
            f'<td>{_source_chip(locale, n.get("source"))}</td></tr>'
        )
    html_block(
        '<div class="el-table-wrap"><table class="el-table"><thead><tr>'
        f'<th>Node</th><th>{esc(data.t(locale, "ds.clocks"))}</th><th>Kind</th><th>MHz</th><th>{esc(data.t(locale, "ds.source"))}</th>'
        "</tr></thead><tbody>" + "".join(node_rows) + "</tbody></table></div>"
    )
    edges = clocks.get("edges", [])
    if edges:
        edge_chips = "".join(
            f'<span class="el-chip mono">{esc(e.get("from", ""))} → {esc(e.get("to", ""))}</span>' for e in edges
        )
        html_block(f'<div class="el-chips" style="margin-top:.55rem">{edge_chips}</div>')

    st.write("")
    section_label(3, data.t(locale, "ds.power"))
    power_rows = []
    for p in c.get("power", []):
        cur = p.get("currentMa") or {}
        keeps = " ".join(chip(esc(k), "dim") for k in p.get("keepsOn", []))
        power_rows.append(
            f'<tr><td><b>{esc(p.get("name", ""))}</b></td>'
            f'<td class="cmd">{esc(cur.get("min", "—"))} / <b>{esc(cur.get("typ", "—"))}</b> / {esc(cur.get("max", "—"))} mA</td>'
            f'<td><div class="el-chips">{keeps}</div></td>'
            f'<td>{esc(p.get("note", ""))}</td>'
            f'<td>{_source_chip(locale, p.get("source"))}</td></tr>'
        )
    html_block(
        '<div class="el-table-wrap"><table class="el-table"><thead><tr>'
        f'<th>{esc(data.t(locale, "ds.power"))}</th><th>min / typ / max</th><th>Keeps on</th><th>Note</th><th>{esc(data.t(locale, "ds.source"))}</th>'
        "</tr></thead><tbody>" + "".join(power_rows) + "</tbody></table></div>"
    )


# --------------------------------------------------------------------------- reference reader
def _read(locale: str) -> None:
    chs = reference.chapters()
    if not chs:
        st.info("The reference file is missing.")
        return
    html_block(
        f'<div class="el-card tight"><div class="el-kicker">{esc(data.raw_ui(locale, "chip.pages.read", data.t(locale, "ds.tab.read")))}</div>'
        f'<div style="font-size:1.02rem;margin-top:.25rem">{esc(data.t(locale, "ds.readLead"))}</div></div>'
    )
    st.write("")
    ref = _qp("ref")
    ref_idx = reference.chapter_index_for_ref(ref)
    marker = f"_ref_sync"
    if ref_idx is not None and st.session_state.get(marker) != ref:
        st.session_state["ref-chapter"] = ref_idx
        st.session_state[marker] = ref
    if "ref-chapter" not in st.session_state or st.session_state["ref-chapter"] >= len(chs):
        st.session_state["ref-chapter"] = ref_idx if ref_idx is not None else 0

    c1, c2 = st.columns([1.5, 3.5], gap="small")
    with c1:
        query = st.text_input(data.t(locale, "ds.readSearch"), key="ref-search", placeholder=data.t(locale, "ds.readSearch"))
    with c2:
        if (query or "").strip():
            hits = reference.search(query)
            if hits:
                picked = st.selectbox(
                    data.t(locale, "ds.readHits", count=len(hits)),
                    options=hits,
                    format_func=lambda i: reference.chapter_label(chs[i]),
                    key="ref-hit",
                )
                if picked is not None:
                    st.session_state["ref-chapter"] = picked
            else:
                st.caption(data.t(locale, "ds.readNoHits"))
        else:
            labels = {i: reference.chapter_label(ch) for i, ch in enumerate(chs)}
            st.selectbox(
                data.t(locale, "ds.readPick"),
                options=list(range(len(chs))),
                format_func=lambda i: labels.get(i, str(i)),
                key="ref-chapter",
            )

    idx = int(st.session_state.get("ref-chapter", 0) or 0)
    idx = max(0, min(idx, len(chs) - 1))
    ch = chs[idx]
    html_block(
        f'<div class="el-kicker" style="margin:.9rem 0 .1rem">{esc(ch.get("part_title", ""))}</div>'
        f'<div class="el-small el-muted">{esc(ch["title"])} · {idx + 1} / {len(chs)}</div>'
    )
    with st.container(key="ref-body"):
        st.markdown(reference.chapter_markdown(idx), unsafe_allow_html=True)
    b1, b2, _ = st.columns([1, 1, 4])
    with b1:
        if st.button("← " + data.t(locale, "ds.readPrev"), key="ref-prev", disabled=idx == 0, width="stretch"):
            st.session_state["ref-chapter"] = idx - 1
            st.query_params["ref"] = chs[idx - 1]["id"]
            st.session_state[marker] = chs[idx - 1]["id"]
            st.rerun()
    with b2:
        if st.button(data.t(locale, "ds.readNext") + " →", key="ref-next", disabled=idx >= len(chs) - 1, width="stretch"):
            st.session_state["ref-chapter"] = idx + 1
            st.query_params["ref"] = chs[idx + 1]["id"]
            st.session_state[marker] = chs[idx + 1]["id"]
            st.rerun()


# --------------------------------------------------------------------------- entry
def datasheet_page() -> None:
    locale = st.session_state.get("locale", "en")
    tabs = ["overview", "pins", "atlas", "inside", "read"]
    tab_keys = {
        "overview": "chip.pages.home",
        "pins": "chip.pages.pins",
        "atlas": "chip.pages.blocks",
        "inside": "chip.pages.inside",
        "read": "chip.pages.read",
    }
    qp_ds = _qp("ds")
    if qp_ds in tabs and st.session_state.get("_qp_ds") != qp_ds:
        st.session_state["ds-tab"] = qp_ds
        st.session_state["_qp_ds"] = qp_ds
    if st.session_state.get("ds-tab") not in tabs:
        st.session_state["ds-tab"] = "overview"
    tab = st.segmented_control(
        data.t(locale, "ds.title"),
        options=tabs,
        format_func=lambda k: data.raw_ui(locale, tab_keys[k], k),
        key="ds-tab",
        required=True,
        label_visibility="collapsed",
    )
    if tab and tab != _qp("ds"):
        st.query_params["ds"] = tab
    tab = tab or "overview"
    if tab == "overview":
        _overview(locale)
    elif tab == "pins":
        _pins(locale)
    elif tab == "atlas":
        _atlas(locale, _qp("block"))
    elif tab == "inside":
        _inside(locale)
    elif tab == "read":
        _read(locale)
    footer(locale)
