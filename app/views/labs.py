"""Labs section: the labs map (home) and one lesson sheet with its code reader."""

from __future__ import annotations

import html
import re
from typing import Any

import streamlit as st

from .. import data, simulators
from ..rich import rich_to_md, rich_to_text
from ..theme import TRACK_COLOR, TRACK_GLYPH, chip, esc, footer, html_block, section_label


# --------------------------------------------------------------------------- query params
def _qp(name: str, default: str | None = None) -> str | None:
    value = st.query_params.get(name)
    if value is None:
        return default
    if isinstance(value, (list, tuple)):
        return value[0] if value else default
    return str(value)


def goto_lesson(lesson_id: str, tab: str = "lab", variant: str | None = None) -> None:
    st.query_params["lesson"] = lesson_id
    st.query_params["tab"] = tab
    if variant:
        st.query_params["variant"] = variant
    elif "variant" in st.query_params:
        del st.query_params["variant"]
    st.rerun()


def goto_home() -> None:
    for key in ("lesson", "tab", "variant"):
        if key in st.query_params:
            del st.query_params[key]
    st.rerun()


# --------------------------------------------------------------------------- board drawing
def board_svg(pins: list[dict[str, Any]], usb: bool = False, boot: bool = False) -> str:
    """A compact DevKitC-1 pinout with the pins a lesson uses highlighted."""
    meta = data.board()
    header = meta["header"]
    by_side = {"L": [], "R": []}
    for i, pin in enumerate(header["L"]):
        by_side["L"].append((i, pin, data.board()["pins"][i]))
    offset = len(header["L"])
    for i, pin in enumerate(header["R"]):
        by_side["R"].append((i, pin, data.board()["pins"][offset + i]))

    used: set[tuple[str, int]] = set()
    for use in pins or []:
        side = use.get("side", "L")
        pin = str(use.get("pin", ""))
        idx = use.get("idx")
        if idx is None:
            try:
                idx = header[side].index(pin)
            except ValueError:
                idx = -1
        if idx is not None and idx >= 0:
            used.add((side, int(idx)))

    W, H = 470, 392
    board_x, board_w = 168, 134
    top = 30
    step = 14.6
    pad_top = top + 28
    pad_bottom = pad_top + 21 * step

    def color_of(pin_info: dict[str, Any]) -> str:
        cls = pin_info.get("cls")
        return {"power": "#d1352b", "gnd": "#56645f", "avoid": "#b0601f"}.get(cls, "#3f7a5f")

    parts: list[str] = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="ESP32-S3 DevKitC-1 pinout">',
        '<defs><linearGradient id="pcb" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#1b2c25"/><stop offset="1" stop-color="#101a16"/></linearGradient></defs>',
        f'<rect x="{board_x}" y="{top}" width="{board_w}" height="{H - top - 16}" rx="12" fill="url(#pcb)" stroke="#2f423a"/>',
        # module
        f'<rect x="{board_x + 22}" y="{top + 26}" width="{board_w - 44}" height="150" rx="4" fill="#2b3331" stroke="#56645f"/>',
        f'<rect x="{board_x + 44}" y="{top + 48}" width="{board_w - 88}" height="62" rx="3" fill="#3a4441" stroke="#6f8a80"/>',
        f'<text x="{board_x + board_w / 2}" y="{top + 84}" text-anchor="middle" font-family="monospace" font-size="9" fill="#c7d5ce">ESP32-S3</text>',
        f'<text x="{board_x + board_w / 2}" y="{top + 128}" text-anchor="middle" font-family="monospace" font-size="8" fill="#8fa39a">N16R8 · WROOM</text>',
        # antenna zigzag
        f'<path d="M{board_x + 36} {top + 34} h14 v6 h-10 v6 h14 v6 h-10 v6 h14" fill="none" stroke="#d4a24a" stroke-width="1.6" opacity=".8"/>',
        # usb-c
        f'<rect x="{board_x + board_w / 2 - 15}" y="{H - 42}" width="30" height="22" rx="6" fill="{"#b0601f" if usb else "#56645f"}" stroke="{"#e39a5c" if usb else "#2b3331"}"/>',
        f'<text x="{board_x + board_w / 2}" y="{H - 6}" text-anchor="middle" font-family="monospace" font-size="7.5" fill="#8fa39a">{"COM · plugged" if usb else "USB-C"}</text>',
        # buttons / rgb
        f'<circle cx="{board_x + 18}" cy="{top + 206}" r="7" fill="{"#e39a5c" if boot else "#33413c"}" stroke="#56645f"/>',
        f'<text x="{board_x + 18}" y="{top + 225}" text-anchor="middle" font-family="monospace" font-size="7" fill="#8fa39a">BOOT</text>',
        f'<circle cx="{board_x + board_w - 18}" cy="{top + 206}" r="7" fill="#33413c" stroke="#56645f"/>',
        f'<text x="{board_x + board_w - 18}" y="{top + 225}" text-anchor="middle" font-family="monospace" font-size="7" fill="#8fa39a">RST</text>',
        f'<circle cx="{board_x + board_w / 2}" cy="{top + 210}" r="4" fill="#ff6054" opacity=".85"/>',
        f'<text x="{board_x + board_w / 2}" y="{top + 226}" text-anchor="middle" font-family="monospace" font-size="7" fill="#8fa39a">RGB</text>',
    ]

    for side in ("L", "R"):
        x_pad = board_x if side == "L" else board_x + board_w
        for idx, pin, info in by_side[side]:
            y = pad_top + idx * step
            is_used = (side, idx) in used
            col = color_of(info)
            parts.append(
                f'<circle cx="{x_pad}" cy="{y:.1f}" r="{4.2 if is_used else 2.6}" fill="{col}" '
                f'stroke="{"#f3dfcd" if is_used else "#0d1714"}" stroke-width="{1.4 if is_used else 0.8}"/>'
            )
            label = info.get("label", pin)
            tx = x_pad - 9 if side == "L" else x_pad + 9
            anchor = "end" if side == "L" else "start"
            weight = "bold" if is_used else "normal"
            fill = "#b0601f" if is_used else ("#56645f" if info.get("cls") in ("avoid", "gnd") else "#33413c")
            parts.append(
                f'<text x="{tx}" y="{y + 3.2:.1f}" text-anchor="{anchor}" font-family="monospace" '
                f'font-size="{9.2 if is_used else 8.8}" font-weight="{weight}" fill="{fill}">{esc(label)}</text>'
            )
    parts.append("</svg>")
    return "".join(parts)


# --------------------------------------------------------------------------- home
def _hero(locale: str, ticks: dict[str, bool]) -> None:
    lessons = data.active_lessons(locale)
    entries = data.all_lessons(locale)
    tally = data.tally_states(entries, ticks)
    working = tally["works"] + tally["done"]
    total = len(lessons)
    steps_total = 0
    steps_done = 0
    for lesson in lessons:
        resolved = data.resolve_lesson(lesson)
        steps_total += len(resolved.get("steps") or [])
        steps_done += data.steps_ticked(resolved, ticks)

    kicker = esc(data.t(locale, "labs.kicker"))
    title = data.raw_ui(locale, "home.hero.title", "ESP32 <part>Labs</part>")
    title = title.replace("<part>", '<span class="accent">').replace("</part>", "</span>")
    motto_parts = [
        data.raw_ui(locale, f"home.hero.motto.{k}", default)
        for k, default in [("wire", "Wire"), ("flash", "Flash"), ("watch", "Watch"), ("read", "Read the code")]
    ]
    motto = '<span class="sep">·</span>'.join(f"<b>{esc(p)}</b>" for p in motto_parts)
    subtitle = esc(data.t(locale, "labs.subtitle"))
    pads = "".join(
        f'<span class="pad {data.lesson_state(lesson, ticks)}" title="{esc(lesson.get("id", ""))} {esc(lesson.get("title", ""))}"></span>'
        for lesson in entries
    )
    html_block(
        f'<div class="el-hero">'
        f'<div class="el-kicker">{kicker}</div>'
        f"<h1>{title}</h1>"
        f'<p class="motto">{motto}<br><span style="font-size:.95rem;color:#a9bdb5">{subtitle}</span></p>'
        f'<div class="el-hud">'
        f'<div class="hud-item"><span class="hud-num">{working}<span style="font-size:.9rem;color:#8fa39a">/{total}</span></span>'
        f'<span class="hud-label">{esc(data.t(locale, "home.hud.works"))}</span></div>'
        f'<div class="hud-item"><span class="hud-num ok">{tally["done"]}</span>'
        f'<span class="hud-label">{esc(data.t(locale, "home.hud.done"))}</span></div>'
        f'<div class="hud-item"><span class="hud-num">{steps_done}<span style="font-size:.9rem;color:#8fa39a">/{steps_total}</span></span>'
        f'<span class="hud-label">{esc(data.t(locale, "labs.stepsLabel"))}</span></div>'
        f"</div>"
        f'<div class="el-strip" aria-hidden="true">{pads}</div>'
        f"</div>"
    )


def _continue_card(locale: str, ticks: dict[str, bool]) -> None:
    lesson = data.continue_lesson(locale, st.session_state.get("last_lesson"), ticks)
    if not lesson:
        return
    resumed = st.session_state.get("last_lesson") == lesson["id"]
    kicker = data.t(locale, "home.continue.resumed" if resumed else "home.continue.start")
    track = lesson["_track"]
    status = lesson.get("status", "")
    state = data.lesson_state(lesson, ticks)
    html_block(
        f'<div class="el-card el-continue" style="--track:{TRACK_COLOR.get(track["id"], "#1f7a4a")}">'
        f'<div><div class="el-kicker">{esc(kicker)}</div>'
        f'<div class="title">{esc(lesson["id"])} · {esc(lesson["title"])}</div>'
        f'<div class="meta">{esc(data.track_title(locale, track))} · {esc(status)}</div></div>'
        f'<div>{chip(esc(data.t(locale, "labs.state." + state)), "ok" if state == "done" else "copper")}</div>'
        f"</div>"
    )
    c1, c2, _ = st.columns([1.25, 1.25, 4])
    with c1:
        if st.button(data.t(locale, "home.continue.open"), key="continue-open", type="primary", width="stretch"):
            goto_lesson(lesson["id"], "lab")
    with c2:
        if st.button(data.t(locale, "home.continue.code"), key="continue-code", width="stretch"):
            goto_lesson(lesson["id"], "code")


def _tracks_grid(locale: str, ticks: dict[str, bool]) -> None:
    by_track = data.lessons_by_track(locale)
    for track in data.tracks():
        entries = by_track.get(track["id"], [])
        color = TRACK_COLOR.get(track["id"], "#56645f")
        glyph = TRACK_GLYPH.get(track["id"], "●")
        active = [e for e in entries if e.get("kind") == "lesson"]
        working = sum(1 for e in active if data.is_lesson_working(e, ticks))
        total = len(active)
        planned = track.get("planned") or not active
        meter = (
            f'<span class="meter"><b>{working}</b>/{total} {esc(data.raw_ui(locale, "home.track.working", "working").replace("<b>{{working}}</b>", "").replace("/{{total}}", "").replace("<span>", "").replace("</span>", "").strip() or "working")}</span>'
            if not planned
            else f'<span class="meter">{esc(data.t(locale, "labs.state.planned"))}</span>'
        )
        html_block(
            f'<div class="el-track-head" style="--track:{color}">'
            f'<div class="left"><span class="glyph">{glyph}</span>'
            f'<div><h2>{esc(data.track_title(locale, track))}</h2><div class="blurb">{esc(data.track_blurb(locale, track))}</div></div></div>'
            f"{meter}</div>"
        )
        if not entries:
            html_block(
                f'<div class="el-card" style="border-style:dashed;color:var(--el-muted)">'
                f'{esc(data.t(locale, "labs.state.planned"))} · {esc(data.track_blurb(locale, track))}</div>'
            )
            continue
        ncols = 4 if len(entries) >= 4 else len(entries)
        with st.container(key=f"track-{track['id']}"):
            for start in range(0, len(entries), ncols):
                cols = st.columns(ncols, gap="small")
                for col, entry in zip(cols, entries[start : start + ncols]):
                    state = data.lesson_state(entry, ticks)
                    is_planned = entry.get("kind") == "planned"
                    glyph_state = {"done": "✓", "works": "●", "built": "○", "planned": "◌"}[state]
                    state_label = data.t(locale, f"labs.state.{state}")
                    label = f"{glyph_state} **{entry['id']}** · {entry['title']}  \n{state_label}"
                    with col:
                        key = f"tile-{state}-{re.sub(r'[^A-Za-z0-9_-]', '-', entry['id'])}"
                        with st.container(key=key):
                            if st.button(
                                label,
                                key=f"open-{entry['id']}",
                                disabled=is_planned,
                                width="stretch",
                                help=entry.get("status") or entry.get("heading") or None,
                            ):
                                goto_lesson(entry["id"], "lab")


def _kit_finder(locale: str) -> None:
    kit = data.kit()
    items = kit["items"]
    lesson_kit = kit["lesson"]
    names = {it["id"]: data.raw_ui(locale, f"home.kit.items.{it['id']}", it["id"]) for it in items}
    html_block(
        f'<div class="el-track-head" style="--track:var(--el-copper)"><div class="left">'
        f'<span class="glyph">🧰</span><div><h2>{esc(data.t(locale, "labs.kitTitle"))}</h2>'
        f'<div class="blurb">{esc(data.t(locale, "labs.kitHint"))}</div></div></div></div>'
    )
    owned = st.multiselect(
        data.t(locale, "labs.kitTitle"),
        options=[it["id"] for it in items],
        format_func=lambda i: names.get(i, i),
        key="kit-owned",
        label_visibility="collapsed",
        placeholder=data.t(locale, "labs.kitHint"),
    )
    owned_set = set(owned)
    ready = []
    for entry in data.active_lessons(locale):
        need = lesson_kit.get(entry["id"], {}).get("need", [])
        if all(any(opt in owned_set for opt in group) for group in need):
            ready.append(entry)
    html_block(
        f'<div class="el-card tight" style="margin-top:.4rem">{esc(data.t(locale, "labs.ready", count=len(ready)))}: '
        + " ".join(chip(f"{esc(e['id'])} · {esc(e['title'])}", "ok") for e in ready[:12])
        + "</div>"
    )


def _home(locale: str, ticks: dict[str, bool]) -> None:
    _hero(locale, ticks)
    st.write("")
    _continue_card(locale, ticks)
    st.write("")
    _tracks_grid(locale, ticks)
    st.write("")
    _kit_finder(locale)
    footer(locale)


# --------------------------------------------------------------------------- lesson pieces
def _render_explainers(locale: str, resolved: dict[str, Any], start_num: int, color: str) -> int:
    panels = resolved.get("panels") or []
    n = start_num
    for panel in panels:
        title = panel.get("title", "")
        intro = panel.get("intro", "")
        hint = data.t(locale, "labs.panelHint")
        if str(panel.get("widget", "")).endswith("Screens"):
            hint = data.raw_ui(locale, "labs-shared.gallery.soon", hint)
        section_label(n, title, color)
        n += 1
        html_block(
            f'<div class="el-panel"><div class="p-intro">{intro}</div>'
            f'<div class="p-hint">{esc(hint)}</div></div>'
        )
    return n


def _render_wiring(locale: str, resolved: dict[str, Any], num: int, color: str) -> int:
    wiring = resolved.get("wiring")
    if not wiring:
        return num
    title = wiring.get("title") or data.t(locale, "lesson.sections.wiring.title")
    head = wiring.get("head") or [
        data.t(locale, "lesson.wiring.from"),
        data.t(locale, "lesson.wiring.to"),
        data.t(locale, "lesson.wiring.notes"),
    ]
    rows = wiring.get("rows") or []
    section_label(num, title, color)
    head_html = "".join(f"<th>{esc(h)}</th>" for h in head)
    body_html = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows
    )
    html_block(
        f'<div class="el-table-wrap"><table class="el-table"><thead><tr>{head_html}</tr></thead>'
        f"<tbody>{body_html}</tbody></table></div>"
    )
    return num + 1


def _render_commands(locale: str, resolved: dict[str, Any], num: int, color: str) -> int:
    commands = resolved.get("commands") or []
    if not commands:
        return num
    section_label(num, data.t(locale, "lesson.sections.commands.title"), color)
    intro = data.raw_ui(locale, "lesson.commands.intro", "")
    if intro:
        st.markdown(f'<div class="el-small el-muted" style="margin-bottom:.5rem">{intro}</div>', unsafe_allow_html=True)

    place_labels = {
        "mac": data.t(locale, "lesson.commands.place.mac"),
        "button": data.t(locale, "lesson.commands.place.button"),
        "hands": data.t(locale, "lesson.commands.place.hands"),
        "app": data.t(locale, "lesson.commands.place.app"),
        "phone": data.t(locale, "lesson.commands.place.phone"),
        "serial": data.t(locale, "lesson.commands.place.serial"),
    }
    state_labels = {
        "off": data.t(locale, "lesson.commands.state.off"),
        "any": data.t(locale, "lesson.commands.state.any"),
        "on": data.t(locale, "lesson.commands.state.on"),
        "both": data.t(locale, "lesson.commands.state.both"),
        "still": data.t(locale, "lesson.commands.state.still"),
        "move": data.t(locale, "lesson.commands.state.move"),
        "bnone": data.t(locale, "lesson.commands.state.bnone"),
        "bscan": data.t(locale, "lesson.commands.state.bscan"),
        "bconn": data.t(locale, "lesson.commands.state.bconn"),
        "bpair": data.t(locale, "lesson.commands.state.bpair"),
        "bhost": data.t(locale, "lesson.commands.state.bhost"),
        "bperiph": data.t(locale, "lesson.commands.state.bperiph"),
        "squiet": data.t(locale, "lesson.commands.state.squiet"),
        "ssound": data.t(locale, "lesson.commands.state.ssound"),
        "sany": data.t(locale, "lesson.commands.state.sany"),
        "smusic": data.t(locale, "lesson.commands.state.smusic"),
    }
    does_l = data.t(locale, "lesson.commands.does")
    see_l = data.t(locale, "lesson.commands.see")
    fix_l = data.t(locale, "lesson.commands.fix")
    rows_html = []
    for c in commands:
        cmd = c.get("command", "")
        where = c.get("where")
        card = c.get("card")
        tags = []
        if where:
            tags.append(chip(esc(place_labels.get(where, where)), "mono"))
        if card and card not in ("off", "any"):
            tags.append(chip(esc(state_labels.get(card, card)), "copper"))
        fix = c.get("fix")
        rows_html.append(
            "<tr>"
            f'<td class="cmd"><code>{esc(cmd)}</code></td>'
            f'<td>{" ".join(tags)}</td>'
            f'<td>{c.get("does", "")}</td>'
            f'<td>{c.get("see", "")}</td>'
            f'<td>{fix if fix else "—"}</td>'
            "</tr>"
        )
    html_block(
        '<div class="el-table-wrap"><table class="el-table"><thead><tr>'
        f"<th>{esc(data.t(locale, 'labs.command'))}</th><th></th>"
        f"<th>{esc(does_l)}</th><th>{esc(see_l)}</th><th>{esc(fix_l)}</th>"
        "</tr></thead><tbody>" + "".join(rows_html) + "</tbody></table></div>"
    )
    return num + 1


def _render_steps(locale: str, resolved: dict[str, Any], num: int, color: str, ticks: dict[str, bool]) -> int:
    steps = resolved.get("steps") or []
    section_label(num, data.t(locale, "lesson.sections.steps.title"), color)
    if not steps:
        return num
    with st.container(key="steps"):
        for i, step in enumerate(steps):
            key = f"step-{data.step_key(resolved, i)}"
            if key not in st.session_state:
                st.session_state[key] = bool(ticks.get(data.step_key(resolved, i), False))
            st.checkbox(rich_to_md(step), key=key)
            ticks[data.step_key(resolved, i)] = bool(st.session_state.get(key, False))
    done = data.steps_ticked(resolved, ticks)
    total = len(steps)
    if done == total:
        st.success(data.t(locale, "lesson.steps.complete"))
    else:
        st.caption(data.t(locale, "lesson.steps.status", ticked=done, count=total))
    return num + 1


def _render_note(locale: str, resolved: dict[str, Any]) -> None:
    note = resolved.get("note")
    if not note:
        return
    label = data.t(locale, "labs.note")
    html_block(f'<div class="el-note"><span class="label">{esc(label)}</span>{note}</div>')


def _render_preview(locale: str, resolved: dict[str, Any], num: int, color: str) -> int:
    if not resolved.get("preview"):
        return num
    section_label(num, data.t(locale, "lesson.sections.preview.title"), color)
    st.caption(data.t(locale, "labs.simHint"))
    rendered = simulators.render_simulator(resolved, locale, calm=bool(st.session_state.get("calm", False)))
    if not rendered:
        st.info(data.t(locale, "labs.noSim"))
    return num + 1


def _render_next(locale: str, lesson_id: str, color: str) -> None:
    nb = data.neighbours(locale, lesson_id)
    prev_lesson = nb.get("prev")
    next_lesson = nb.get("next")
    st.write("")
    if next_lesson:
        next_track = next_lesson["_track"]
        is_next_theme = next_track["id"] != data.find_lesson(locale, lesson_id)["_track"]["id"]
        kicker = data.t(locale, "lesson.next.theme" if is_next_theme else "lesson.next.lesson")
        html_block(
            f'<div class="el-next" style="--track:{color}">'
            f'<div><div class="k">{esc(kicker)}</div>'
            f'<div class="t">{esc(next_lesson["id"])} · {esc(next_lesson["title"])}</div>'
            f'<div class="s">{esc(data.track_title(locale, next_track))} · {esc(next_lesson.get("heading", ""))}</div></div>'
            f"</div>"
        )
        c1, c2, _ = st.columns([1.2, 1.2, 4])
        with c1:
            if st.button(data.t(locale, "labs.next") + " →", key="next-lesson", type="primary", width="stretch"):
                goto_lesson(next_lesson["id"], "lab")
        with c2:
            if prev_lesson and st.button("← " + data.t(locale, "labs.prev"), key="prev-lesson", width="stretch"):
                goto_lesson(prev_lesson["id"], "lab")
    else:
        html_block(
            f'<div class="el-next"><div><div class="k">{esc(data.t(locale, "lesson.next.last"))}</div>'
            f'<div class="t">{esc(data.t(locale, "labs.finished"))}</div></div></div>'
        )
        if st.button("← " + data.t(locale, "lesson.next.map"), key="back-map", type="primary"):
            goto_home()


def _render_code(locale: str, resolved: dict[str, Any], entry: dict[str, Any]) -> None:
    env = data.code_env_for(resolved)
    env_ids = data.firmware_env_ids()
    if env not in env_ids:
        # Variants without an explicit -e flag fall back to a matching environment name.
        candidates = sorted(
            e for e in env_ids if e.endswith(resolved["id"].lower()) or resolved["id"].lower() in e
        )
        env = candidates[0] if candidates else None
    if not env:
        st.info(data.t(locale, "labs.codeMissing"))
        return
    doc = data.firmware_env(env)
    if not doc:
        st.info(data.t(locale, "labs.codeMissing"))
        return
    files = doc.get("files") or []
    if not files:
        st.info(data.t(locale, "labs.codeMissing"))
        return
    total_lines = sum(f.get("lines", 0) for f in files)
    html_block(
        f'<div class="el-card tight">'
        f'<div class="el-kicker">{esc(data.t(locale, "labs.codeEnv"))}</div>'
        f'<div style="font-family:var(--el-mono);font-weight:600;margin:.2rem 0">{esc(env)}</div>'
        f'<div class="el-small el-muted">{esc(doc.get("about", ""))}</div>'
        f'<div class="el-chips" style="margin-top:.5rem">'
        f'{chip(esc(data.t(locale, "lesson.tabs.codeSub", count=len(files), lines=total_lines)), "mono")}'
        f"</div></div>"
    )
    st.write("")
    names = [f["path"] for f in files]
    labels = {
        f["path"]: f"{f['path']}  ·  {f.get('lines', 0)} lines  ·  {f.get('role', '')}"
        for f in files
    }
    picked = st.selectbox(
        data.t(locale, "labs.codeFiles"),
        options=names,
        format_func=lambda p: labels.get(p, p),
        key=f"code-file-{env}",
    )
    file = next((f for f in files if f["path"] == picked), files[0])
    st.code(file.get("text", ""), language="cpp", line_numbers=True, height=520)
    folder = data.lab_folder_for(resolved) or env
    url = f"https://github.com/agharsallah/esp-labs/tree/main/labs/{folder}"
    st.link_button(data.t(locale, "labs.codeGithub") + " ↗", url)


def _lesson_header(locale: str, entry: dict[str, Any], resolved: dict[str, Any], color: str) -> None:
    track = entry["_track"]
    open_lessons = [l for l in data.active_lessons(locale) if l["_track"]["id"] == track["id"]]
    index = next((i + 1 for i, l in enumerate(open_lessons) if l["id"] == entry["id"]), 1)
    total = len(open_lessons)
    eyebrow = data.t(locale, "lesson.header.eyebrow", track=data.track_title(locale, track), index=index, total=total)
    state = data.lesson_state(entry, st.session_state["ticks"])
    status = resolved.get("status", "")
    chips_html = [chip(esc(status), "copper" if state in ("works", "done") else "")]
    chips_html.append(chip(esc(data.t(locale, "labs.state." + state)), "ok" if state == "done" else "info"))
    if resolved.get("variantKey"):
        chips_html.append(chip(esc(data.raw_ui(locale, "lesson.variants.label", "Variation")) + " · " + esc(resolved["variantKey"]), "dim"))
    learn = resolved.get("learn") or []
    learn_html = ""
    if learn:
        learn_html = (
            f'<div style="margin-top:.85rem"><div class="el-kicker" style="margin-bottom:.35rem">'
            f'{esc(data.t(locale, "lesson.header.learn"))}</div><div class="el-chips">'
            + "".join(chip(esc(item), "learn") for item in learn)
            + "</div></div>"
        )
    heading = resolved.get("heading") or entry.get("heading", "")
    html_block(
        f'<div class="el-card el-lesson-head" style="--track:{color}">'
        f'<div class="eyebrow">{esc(eyebrow)}</div>'
        f'<h1>{esc(entry["id"])} · {esc(resolved.get("title", entry["title"]))}</h1>'
        f'<div class="heading">{esc(heading)}</div>'
        f'<div class="status-row">{"".join(chips_html)}</div>'
        f'<div class="el-goal">{resolved.get("goal", "")}</div>'
        f"{learn_html}"
        f"</div>"
    )


def _pins_block(locale: str, resolved: dict[str, Any]) -> None:
    pins = resolved.get("pins") or []
    usb = bool(resolved.get("usb"))
    boot = bool(resolved.get("boot"))
    if not pins and not usb and not boot:
        return
    chips = []
    if usb:
        chips.append(chip("USB-C · COM", "info mono"))
    if boot:
        chips.append(chip("BOOT · GPIO 0", "copper mono"))
    for p in pins:
        role = p.get("role", "")
        pin = p.get("pin", "")
        kind = "copper" if p.get("kind") == "power" else ("info" if p.get("kind") == "gnd" else "ok")
        chips.append(chip(f"<b>{esc(pin)}</b> · {esc(role)}", f"mono {kind}"))
    html_block(
        f'<div style="margin-top:.8rem"><div class="el-kicker" style="margin-bottom:.35rem">'
        f'{esc(data.t(locale, "lesson.header.onBoard"))}</div><div class="el-chips">{"".join(chips)}</div></div>'
    )


def _board_card(locale: str, pins: list[dict[str, Any]], usb: bool, boot: bool) -> None:
    html_block(
        '<div class="el-card tight"><div class="el-kicker" style="margin-bottom:.4rem">'
        f'{esc(data.t(locale, "labs.pinsOnBoard"))}</div><div class="el-board">'
        + board_svg(pins, usb=usb, boot=boot)
        + "</div></div>"
    )


def _lesson(locale: str, lesson_id: str) -> None:
    entry = data.find_lesson(locale, lesson_id)
    if not entry or entry.get("kind") != "lesson":
        st.warning(data.t(locale, "labs.codeMissing"))
        if st.button("← " + data.t(locale, "labs.back")):
            goto_home()
        return
    track = entry["_track"]
    color = TRACK_COLOR.get(track["id"], "#1f7a4a")
    st.session_state["last_lesson"] = lesson_id

    # header row: back link
    if st.button("← " + data.t(locale, "labs.back"), key="back-to-labs"):
        goto_home()

    variants = entry.get("variants") or []
    variant_key: str | None = None
    if variants:
        keys = [v["key"] for v in variants]
        default = _qp("variant") if _qp("variant") in keys else keys[0]
        wkey = f"variant-{lesson_id}"
        if _qp("variant") and st.session_state.get(f"_qp_variant_{lesson_id}") != _qp("variant"):
            st.session_state[wkey] = _qp("variant")
            st.session_state[f"_qp_variant_{lesson_id}"] = _qp("variant")
        if wkey not in st.session_state or st.session_state[wkey] not in keys:
            st.session_state[wkey] = default
        labels = {v["key"]: v.get("label", v["key"]) for v in variants}
        st.segmented_control(
            data.raw_ui(locale, "lesson.variants.label", "Variations"),
            options=keys,
            format_func=lambda k: labels.get(k, k),
            key=wkey,
            required=True,
        )
        variant_key = st.session_state.get(wkey) or keys[0]

    resolved = data.resolve_lesson(entry, variant_key)
    _lesson_header(locale, entry, resolved, color)
    _pins_block(locale, resolved)

    # tabs: Do the lab / Read the code
    tab_default = _qp("tab") if _qp("tab") in ("lab", "code") else "lab"
    tab_key = f"tab-{lesson_id}"
    if _qp("tab") and st.session_state.get(f"_qp_tab_{lesson_id}") != _qp("tab"):
        st.session_state[tab_key] = _qp("tab")
        st.session_state[f"_qp_tab_{lesson_id}"] = _qp("tab")
    if tab_key not in st.session_state:
        st.session_state[tab_key] = tab_default
    st.write("")
    tab = st.segmented_control(
        data.raw_ui(locale, "lesson.tabs.label", "Lesson views"),
        options=["lab", "code"],
        format_func=lambda k: data.raw_ui(locale, f"lesson.tabs.{k}", k),
        key=tab_key,
        required=True,
        label_visibility="collapsed",
    )
    if tab == "code":
        _render_code(locale, resolved, entry)
        _render_next(locale, lesson_id, color)
        footer(locale)
        return

    num = 1
    num = _render_explainers(locale, resolved, num, color)

    pins = resolved.get("pins") or []
    usb = bool(resolved.get("usb"))
    boot = bool(resolved.get("boot"))
    has_board = bool(pins or usb or boot)
    has_wiring = bool(resolved.get("wiring"))
    if has_board and has_wiring:
        left, right = st.columns([1.45, 1], gap="large")
        with left:
            num = _render_wiring(locale, resolved, num, color)
        with right:
            _board_card(locale, pins, usb, boot)
    else:
        num = _render_wiring(locale, resolved, num, color)
        if has_board:
            _, mid, _ = st.columns([1, 1.25, 1])
            with mid:
                _board_card(locale, pins, usb, boot)
    num = _render_commands(locale, resolved, num, color)

    num = _render_steps(locale, resolved, num, color, st.session_state["ticks"])
    _render_note(locale, resolved)
    if resolved.get("preview"):
        st.write("")
        num = _render_preview(locale, resolved, num, color)
    _render_next(locale, lesson_id, color)
    footer(locale)


# --------------------------------------------------------------------------- entry
def labs_page() -> None:
    locale = st.session_state.get("locale", "en")
    ticks = st.session_state.setdefault("ticks", {})
    lesson_id = _qp("lesson")
    if lesson_id:
        _lesson(locale, lesson_id)
    else:
        _home(locale, ticks)
