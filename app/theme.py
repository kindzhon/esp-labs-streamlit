"""Design tokens and shared HTML/CSS helpers.

The palette mirrors ``src/styles/tokens.css`` of the original project: drafting-paper
background, ink text, copper accents, a dark PCB hero and a dark terminal.
"""

from __future__ import annotations

import html
import json
from typing import Any

import streamlit as st

PALETTE = {
    "bg": "#eef1f0",
    "surface": "#f8faf9",
    "ink": "#18221f",
    "muted": "#56645f",
    "line": "#c9d2ce",
    "copper": "#b0601f",
    "copper_soft": "#f3dfcd",
    "pcb": "#14201c",
    "pcb_edge": "#2a3a34",
    "silk": "#e9efe9",
    "silk_dim": "#8fa39a",
    "pad": "#d4a24a",
    "ok": "#1f7a4a",
    "warn": "#a05a00",
    "danger": "#b3261e",
    "ble": "#1d5fd1",
    "rfid": "#0e7490",
    "sound": "#a3195b",
}

TRACK_COLOR = {
    "intro": "#1f7a4a",
    "display": "#b0601f",
    "wifi": "#2563c9",
    "rfid": "#0e7490",
    "sensors": "#56645f",
    "ble": "#1d5fd1",
    "sound": "#a3195b",
}

TRACK_GLYPH = {
    "intro": "⚡",
    "display": "🖥",
    "wifi": "📶",
    "rfid": "🪪",
    "sensors": "🌡",
    "ble": "🔵",
    "sound": "🔊",
}

STATE_GLYPH = {"done": "✓", "works": "●", "built": "○", "planned": "◌"}


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def attrs(**kwargs: Any) -> str:
    parts = []
    for key, value in kwargs.items():
        if value is None or value is False:
            continue
        name = key.replace("_", "-")
        parts.append(f'{name}="{esc(value)}"')
    return " ".join(parts)


def css() -> str:
    p = PALETTE
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700;800;900&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {{
  --el-bg: {p['bg']};
  --el-surface: {p['surface']};
  --el-ink: {p['ink']};
  --el-muted: {p['muted']};
  --el-line: {p['line']};
  --el-copper: {p['copper']};
  --el-copper-soft: {p['copper_soft']};
  --el-pcb: {p['pcb']};
  --el-pcb-edge: {p['pcb_edge']};
  --el-silk: {p['silk']};
  --el-silk-dim: {p['silk_dim']};
  --el-pad: {p['pad']};
  --el-ok: {p['ok']};
  --el-warn: {p['warn']};
  --el-danger: {p['danger']};
  --el-mono: "IBM Plex Mono", ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  --el-display: "Archivo", "Helvetica Neue", Arial, sans-serif;
}}

html, body, .stApp, button, input, textarea, select {{
  font-family: var(--el-display);
}}
.stApp {{
  background:
    radial-gradient(circle at 12% -10%, rgba(176, 96, 31, .07), transparent 38%),
    radial-gradient(circle at 92% 4%, rgba(31, 122, 74, .07), transparent 34%),
    var(--el-bg);
}}
.block-container {{
  max-width: 1120px;
  padding-top: 4.4rem;
  padding-bottom: 4rem;
}}
header[data-testid="stHeader"] {{
  background: rgba(238, 241, 240, .92);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(201, 210, 206, .55);
}}
[data-testid="stToolbar"] {{ right: 1rem; }}
#MainMenu, footer {{ visibility: hidden; }}

/* ---------- typography ---------- */
h1, h2, h3, h4 {{ font-family: var(--el-display); letter-spacing: -0.015em; color: var(--el-ink); }}
p, li {{ line-height: 1.6; }}
code, pre, kbd, .mono {{ font-family: var(--el-mono) !important; }}
.el-kicker {{
  font-family: var(--el-mono);
  font-size: .74rem;
  letter-spacing: .12em;
  text-transform: uppercase;
  color: var(--el-copper);
  font-weight: 600;
}}
.el-muted {{ color: var(--el-muted); }}
.el-small {{ font-size: .84rem; }}
.el-mono {{ font-family: var(--el-mono); }}

/* ---------- hero ---------- */
.el-hero {{
  position: relative;
  overflow: hidden;
  border-radius: 18px;
  padding: 34px 36px 30px;
  background:
    radial-gradient(circle at 85% 15%, rgba(212, 162, 74, .18), transparent 42%),
    linear-gradient(135deg, #14201c 0%, #1a2b25 60%, #16231f 100%);
  color: var(--el-silk);
  border: 1px solid #2a3a34;
  box-shadow: 0 18px 40px -24px rgba(13, 23, 20, .55);
}}
.el-hero::before {{
  content: "";
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(212, 162, 74, .07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(212, 162, 74, .07) 1px, transparent 1px);
  background-size: 28px 28px;
  mask-image: linear-gradient(to bottom right, rgba(0,0,0,.9), transparent 75%);
  pointer-events: none;
}}
.el-hero > * {{ position: relative; }}
.el-hero .el-kicker {{ color: #e39a5c; }}
.el-hero h1 {{
  color: #f4f8f5;
  font-size: clamp(2.3rem, 6vw, 4rem);
  font-weight: 900;
  line-height: .98;
  margin: .35rem 0 .6rem;
  letter-spacing: -0.035em;
}}
.el-hero h1 .accent {{ color: var(--el-pad); }}
.el-hero .motto {{
  font-size: 1.06rem;
  color: #c7d5ce;
  max-width: 46rem;
  margin: 0 0 1.1rem;
}}
.el-hero .motto b {{ color: #fff; font-weight: 600; }}
.el-hero .motto .sep {{ color: #6f8a80; margin: 0 .35rem; }}

.el-hud {{
  display: flex;
  flex-wrap: wrap;
  gap: 10px 26px;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid rgba(233, 239, 233, .14);
}}
.el-hud .hud-item {{ display: flex; align-items: baseline; gap: 7px; }}
.el-hud .hud-num {{ font-family: var(--el-mono); font-size: 1.45rem; font-weight: 600; color: #fff; }}
.el-hud .hud-num.ok {{ color: #6fd3a1; }}
.el-hud .hud-label {{ font-size: .82rem; color: #a9bdb5; }}
.el-strip {{ display: flex; flex-wrap: wrap; gap: 4px; margin-top: 14px; }}
.el-strip .pad {{
  width: 16px; height: 8px; border-radius: 3px;
  background: rgba(233, 239, 233, .16);
}}
.el-strip .pad.done {{ background: #6fd3a1; }}
.el-strip .pad.works {{ background: #d4a24a; }}
.el-strip .pad.built {{ background: rgba(233, 239, 233, .45); }}
.el-strip .pad.planned {{ background: transparent; border: 1px dashed rgba(233,239,233,.35); }}

/* ---------- cards ---------- */
.el-card {{
  background: var(--el-surface);
  border: 1px solid var(--el-line);
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: 0 10px 24px -22px rgba(24, 34, 31, .45);
}}
.el-card.tight {{ padding: 14px 16px; }}
.el-card h3 {{ margin: 0 0 .3rem; font-size: 1.05rem; }}
.el-card p:last-child {{ margin-bottom: 0; }}
.el-card .el-kicker {{ margin-bottom: .35rem; }}

.el-continue {{
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px;
  border-left: 4px solid var(--el-ok);
}}
.el-continue .title {{ font-size: 1.25rem; font-weight: 700; margin: .1rem 0 .15rem; }}
.el-continue .meta {{ color: var(--el-muted); font-size: .9rem; }}

.el-goal {{
  border-left: 4px solid var(--el-ok);
  background: linear-gradient(90deg, rgba(31, 122, 74, .07), rgba(31, 122, 74, .015));
  border-radius: 0 12px 12px 0;
  padding: 14px 18px;
  font-size: 1.02rem;
}}
.el-note {{
  border-left: 4px solid var(--el-copper);
  background: linear-gradient(90deg, rgba(176, 96, 31, .09), rgba(176, 96, 31, .02));
  border-radius: 0 12px 12px 0;
  padding: 12px 16px;
  font-size: .95rem;
}}
.el-note .label {{ font-weight: 700; color: var(--el-copper); margin-right: .35rem; }}

.el-chip {{
  display: inline-flex; align-items: center; gap: 5px;
  font-size: .78rem; font-weight: 600;
  padding: 3px 10px; border-radius: 999px;
  background: rgba(24, 34, 31, .06);
  color: var(--el-ink);
  border: 1px solid rgba(24, 34, 31, .08);
  white-space: nowrap;
}}
.el-chip.learn {{ background: #fff; border-color: var(--el-line); color: #33413c; }}
.el-chip.copper {{ background: var(--el-copper-soft); color: #7a3f10; border-color: #e5c3a4; }}
.el-chip.ok {{ background: #dff0e6; color: #14532d; border-color: #b9dfc8; }}
.el-chip.warn {{ background: #fbe9d6; color: #8a4a00; border-color: #f0cfa8; }}
.el-chip.info {{ background: #dde9fb; color: #1c4a9c; border-color: #bfd4f5; }}
.el-chip.dim {{ background: transparent; color: var(--el-muted); border-style: dashed; }}
.el-chip.mono {{ font-family: var(--el-mono); font-weight: 500; }}
.el-chips {{ display: flex; flex-wrap: wrap; gap: 6px; }}

/* ---------- lesson header ---------- */
.el-lesson-head {{
  border-top: 5px solid var(--track, var(--el-ok));
}}
.el-lesson-head .eyebrow {{
  font-family: var(--el-mono); font-size: .74rem; letter-spacing: .1em;
  text-transform: uppercase; color: var(--el-copper); font-weight: 600;
}}
.el-lesson-head h1 {{
  font-size: clamp(1.9rem, 4.4vw, 2.8rem);
  font-weight: 800; line-height: 1.02; margin: .3rem 0 .25rem;
}}
.el-lesson-head .heading {{ font-size: 1.12rem; color: var(--el-muted); margin-bottom: .7rem; }}
.el-lesson-head .status-row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: .8rem; }}

.el-section-label {{
  display: flex; align-items: center; gap: 10px;
  margin: 1.6rem 0 .55rem;
}}
.el-section-label .num {{
  width: 26px; height: 26px; border-radius: 50%;
  display: inline-flex; align-items: center; justify-content: center;
  font-family: var(--el-mono); font-size: .74rem; font-weight: 600;
  color: #fff; background: var(--track, var(--el-ok));
  flex: none;
}}
.el-section-label h2 {{
  font-size: 1.15rem; font-weight: 700; margin: 0; letter-spacing: -0.01em;
}}
.el-section-label .line {{ flex: 1; height: 1px; background: var(--el-line); }}

/* ---------- tables ---------- */
.el-table-wrap {{ overflow-x: auto; border: 1px solid var(--el-line); border-radius: 12px; background: var(--el-surface); }}
table.el-table {{ width: 100%; border-collapse: collapse; font-size: .9rem; }}
table.el-table th {{
  text-align: left; font-family: var(--el-mono); font-size: .7rem; text-transform: uppercase;
  letter-spacing: .08em; color: var(--el-muted); font-weight: 600;
  padding: 9px 14px; background: rgba(24, 34, 31, .035); border-bottom: 1px solid var(--el-line);
  white-space: nowrap;
}}
table.el-table td {{ padding: 10px 14px; border-bottom: 1px solid rgba(201, 210, 206, .6); vertical-align: top; }}
table.el-table tr:last-child td {{ border-bottom: none; }}
table.el-table td.cmd {{ white-space: nowrap; }}
table.el-table code {{
  background: rgba(24, 34, 31, .06); padding: 1px 6px; border-radius: 5px;
  font-size: .82rem; color: #2c3a35;
}}
.el-cmdblock {{
  font-family: var(--el-mono); font-size: .84rem;
  background: #101614; color: #cfe0d8;
  border-radius: 10px; padding: 12px 16px;
  overflow-x: auto; white-space: pre-wrap; word-break: break-word;
  border: 1px solid #24312c;
}}
.el-cmdblock .prompt {{ color: #6fd3a1; margin-right: .5rem; user-select: none; }}

/* ---------- step checkboxes ---------- */
.st-key-steps [data-testid="stCheckbox"] {{
  background: var(--el-surface);
  border: 1px solid var(--el-line);
  border-radius: 10px;
  padding: 9px 12px 9px 10px;
  margin-bottom: 6px;
  transition: border-color .15s ease, background .15s ease;
}}
.st-key-steps [data-testid="stCheckbox"]:hover {{ border-color: #a9b8b2; }}
.st-key-steps [data-testid="stCheckbox"]:has(input:checked) {{
  background: #f0f7f3; border-color: #b9dfc8;
}}
.st-key-steps label p {{ font-size: .95rem; }}

/* ---------- lesson tiles ---------- */
[class*="st-key-tile-"] {{ margin-bottom: 0 !important; }}
[class*="st-key-tile-"] [data-testid="stButton"] {{ width: 100%; }}
[class*="st-key-tile-"] button {{
  width: 100%;
  justify-content: flex-start;
  text-align: left;
  min-height: 74px;
  padding: 10px 12px;
  border-radius: 12px;
  background: var(--el-surface);
  border: 1px solid var(--el-line);
  color: var(--el-ink);
  box-shadow: 0 6px 14px -14px rgba(24, 34, 31, .5);
  transition: transform .12s ease, border-color .12s ease, box-shadow .12s ease;
  white-space: normal;
  line-height: 1.25;
}}
[class*="st-key-tile-"] button:hover:not(:disabled) {{
  transform: translateY(-2px);
  border-color: var(--tile-color, var(--el-ok));
  box-shadow: 0 10px 18px -14px rgba(24, 34, 31, .55);
  color: var(--el-ink);
}}
[class*="st-key-tile-"] button:disabled {{ opacity: .5; }}
[class*="st-key-tile-"] button > div {{ justify-content: flex-start; width: 100%; }}
[class*="st-key-tile-"] button p {{
  font-weight: 600;
  font-size: .9rem;
  margin: 0;
  white-space: pre-line;
  text-align: left;
  width: 100%;
}}
[class*="st-key-tile-"] button [data-testid="stMarkdownContainer"] {{ text-align: left; width: 100%; }}
[class*="st-key-tile-done-"] button {{ border-color: #9fd3b4; background: #f2faf5; }}
[class*="st-key-tile-planned-"] button {{ border-style: dashed; background: transparent; box-shadow: none; }}

/* ---------- track header ---------- */
.el-track-head {{
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  margin: 1.5rem 0 .65rem;
  padding-bottom: .45rem;
  border-bottom: 2px solid var(--el-line);
}}
.el-track-head .left {{ display: flex; align-items: center; gap: 11px; min-width: 0; }}
.el-track-head .glyph {{
  width: 34px; height: 34px; border-radius: 10px; flex: none;
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 1.05rem;
  background: color-mix(in srgb, var(--track) 14%, #fff);
  border: 1px solid color-mix(in srgb, var(--track) 32%, #fff);
}}
.el-track-head h2 {{ margin: 0; font-size: 1.28rem; font-weight: 800; }}
.el-track-head .blurb {{ color: var(--el-muted); font-size: .86rem; }}
.el-track-head .meter {{ font-family: var(--el-mono); font-size: .78rem; color: var(--el-muted); white-space: nowrap; }}
.el-track-head .meter b {{ color: var(--el-ink); font-size: .95rem; }}

/* ---------- generic buttons ---------- */
.stButton > button, .stLinkButton > a {{
  border-radius: 9px;
  font-weight: 600;
}}
.stButton > button[kind="primary"] {{
  background: var(--el-ok);
  border-color: var(--el-ok);
}}
.stButton > button[kind="primary"]:hover {{ background: #17643c; border-color: #17643c; }}

/* ---------- tabs / segmented ---------- */
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; border-bottom: 1px solid var(--el-line); }}
.stTabs [data-baseweb="tab"] {{
  height: 40px; padding: 0 14px; font-weight: 600; font-size: .92rem;
}}
.stTabs [aria-selected="true"] {{ color: var(--el-ok); }}

/* ---------- panels / explainers ---------- */
.el-panel {{
  border: 1px solid var(--el-line);
  border-radius: 14px;
  background: var(--el-surface);
  padding: 16px 18px;
}}
.el-panel .p-title {{ font-weight: 700; font-size: 1.02rem; margin-bottom: .3rem; }}
.el-panel .p-intro {{ color: #33413c; font-size: .93rem; }}
.el-panel .p-hint {{
  margin-top: .65rem; padding-top: .55rem; border-top: 1px dashed var(--el-line);
  color: var(--el-muted); font-size: .78rem;
}}

/* ---------- next-up ---------- */
.el-next {{
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  border-radius: 14px; padding: 16px 20px;
  background: linear-gradient(120deg, #14201c, #1b2c26);
  color: var(--el-silk);
}}
.el-next .k {{ font-family: var(--el-mono); font-size: .7rem; text-transform: uppercase; letter-spacing: .1em; color: #e39a5c; }}
.el-next .t {{ font-size: 1.12rem; font-weight: 700; margin-top: .15rem; }}
.el-next .s {{ color: #a9bdb5; font-size: .85rem; }}

/* ---------- board svg ---------- */
.el-board {{ display: flex; justify-content: center; }}
.el-board svg {{ max-width: 100%; height: auto; }}

/* ---------- datasheet ---------- */
.el-metric-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }}
.el-metric {{
  background: var(--el-surface); border: 1px solid var(--el-line); border-radius: 12px;
  padding: 12px 14px;
}}
.el-metric .v {{ font-family: var(--el-mono); font-size: 1.55rem; font-weight: 600; color: var(--el-ink); line-height: 1.1; }}
.el-metric .v small {{ font-size: .78rem; color: var(--el-muted); font-weight: 500; margin-left: 3px; }}
.el-metric .l {{ font-size: .8rem; color: var(--el-muted); margin-top: 3px; }}
.el-fact {{
  display: flex; gap: 10px; padding: 11px 14px; border: 1px solid var(--el-line);
  border-radius: 10px; background: var(--el-surface); margin-bottom: 7px;
}}
.el-fact .mark {{ flex: none; margin-top: 2px; font-size: .85rem; }}
.el-fact.key .mark {{ color: var(--el-copper); }}
.el-fact.gotcha {{ border-color: #ecc9a8; background: #fdf6ef; }}
.el-fact.gotcha .mark {{ color: var(--el-copper); }}
.el-fact .txt {{ font-size: .92rem; }}
.el-fact .src {{ font-family: var(--el-mono); font-size: .68rem; color: var(--el-muted); margin-top: 3px; }}
.el-block-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 9px; }}
.el-block-tile {{
  display: block; text-decoration: none; color: inherit;
  border: 1px solid var(--el-line); border-radius: 11px; padding: 11px 13px;
  background: var(--el-surface);
  border-top: 3px solid var(--fam, var(--el-copper));
  transition: transform .12s ease, box-shadow .12s ease;
}}
.el-block-tile:hover {{ transform: translateY(-2px); box-shadow: 0 10px 18px -14px rgba(24,34,31,.5); color: inherit; text-decoration: none; }}
.el-block-tile .n {{ font-weight: 700; font-size: .93rem; }}
.el-block-tile .s {{ color: var(--el-muted); font-size: .78rem; margin-top: 2px; line-height: 1.35; }}
.el-block-tile .meta {{ display: flex; gap: 5px; flex-wrap: wrap; margin-top: 7px; }}
.el-reg {{
  border: 1px solid var(--el-line); border-radius: 11px; background: var(--el-surface);
  padding: 12px 14px; margin-bottom: 8px;
}}
.el-reg .sym {{ font-family: var(--el-mono); font-weight: 600; font-size: .9rem; }}
.el-reg .off {{ font-family: var(--el-mono); font-size: .74rem; color: var(--el-muted); margin-left: 8px; }}
.el-reg .field {{ display: flex; gap: 8px; font-size: .84rem; margin-top: 6px; align-items: baseline; }}
.el-reg .bits {{ font-family: var(--el-mono); font-size: .72rem; background: rgba(24,34,31,.06); padding: 1px 6px; border-radius: 5px; flex: none; }}
.el-reg .fsym {{ font-family: var(--el-mono); font-size: .78rem; font-weight: 600; flex: none; }}

/* ---------- glossary ---------- */
.el-word {{
  border: 1px solid var(--el-line); border-radius: 12px; background: var(--el-surface);
  padding: 12px 16px; margin-bottom: 8px;
}}
.el-word .term {{ font-family: var(--el-mono); font-weight: 600; font-size: 1rem; }}
.el-word .topic {{ float: right; }}
.el-word .short {{ margin-top: 4px; font-size: .92rem; }}
.el-word .simple {{ margin-top: 6px; font-size: .88rem; color: #33413c; }}
.el-word .deep {{ margin-top: 6px; font-size: .86rem; color: var(--el-muted); }}
.el-word .ex {{ margin-top: 7px; font-family: var(--el-mono); font-size: .8rem; background: rgba(24,34,31,.05); padding: 5px 9px; border-radius: 6px; overflow-x: auto; }}

/* ---------- footer ---------- */
.el-footer {{
  margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--el-line);
  color: var(--el-muted); font-size: .8rem;
  display: flex; flex-wrap: wrap; gap: 6px 16px; justify-content: space-between;
}}
.el-footer a {{ color: var(--el-copper); text-decoration: none; }}

/* ---------- reference reader ---------- */
.el-ref {{ font-size: .96rem; }}
.el-ref h1 {{ font-size: 1.6rem; }}
.el-ref h2 {{ font-size: 1.3rem; margin-top: 1.6rem; }}
.el-ref h3 {{ font-size: 1.08rem; margin-top: 1.3rem; }}
.el-ref img {{ max-width: 100%; border-radius: 8px; border: 1px solid var(--el-line); }}
.el-ref table {{ font-size: .84rem; }}

/* ---------- simulators ---------- */
.el-sim-wrap {{
  border: 1px solid var(--el-line); border-radius: 14px; overflow: hidden;
  background: #0f1513;
}}
.el-sim-wrap iframe {{ display: block; }}

/* ---------- pin picker ---------- */
.el-pin-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(58px, 1fr)); gap: 5px; }}
.el-pin {{
  display: flex; align-items: center; justify-content: center;
  font-family: var(--el-mono); font-size: .72rem; font-weight: 600;
  padding: 6px 4px; border-radius: 7px;
  border: 1px solid var(--el-line); background: var(--el-surface);
  color: var(--el-muted); text-decoration: none !important;
  position: relative;
}}
.el-pin:hover {{ border-color: var(--el-copper); color: var(--el-ink); }}
.el-pin.used {{ color: var(--el-ink); border-color: #9fd3b4; background: #f0f8f3; }}
.el-pin.sel {{ background: var(--el-ink); color: #fff; border-color: var(--el-ink); }}
.el-pin.hazard::after {{
  content: ""; position: absolute; top: 0; right: 0;
  border-style: solid; border-width: 0 8px 8px 0;
  border-color: transparent var(--el-copper) transparent transparent;
  border-top-right-radius: 6px;
}}

/* ---------- reference body ---------- */
.st-key-ref-body {{
  background: var(--el-surface);
  border: 1px solid var(--el-line);
  border-radius: 14px;
  padding: 20px 28px 26px;
  margin-top: .4rem;
}}
.st-key-ref-body h2 {{ font-size: 1.45rem; margin-top: .2rem; }}
.st-key-ref-body h3 {{ font-size: 1.12rem; margin-top: 1.4rem; }}
.st-key-ref-body h4 {{ font-size: 1rem; margin-top: 1.1rem; }}
.st-key-ref-body table {{ font-size: .84rem; }}
.st-key-ref-body img {{ max-width: 100%; border-radius: 8px; border: 1px solid var(--el-line); }}

/* track-coloured tile hover */
.st-key-track-intro {{ --tile-color: #1f7a4a; }}
.st-key-track-display {{ --tile-color: #b0601f; }}
.st-key-track-wifi {{ --tile-color: #2563c9; }}
.st-key-track-rfid {{ --tile-color: #0e7490; }}
.st-key-track-ble {{ --tile-color: #1d5fd1; }}
.st-key-track-sound {{ --tile-color: #a3195b; }}

/* rich text sound parts */
.snd-parts span {{ font-family: var(--el-mono); font-size: .78rem; border-radius: 999px; padding: 1px 8px; }}
.snd-parts .need {{ border: 1px solid #a3195b; color: var(--el-ink); }}
.snd-parts .opt {{ border: 1px dashed var(--el-line); color: var(--el-muted); }}

@media (max-width: 640px) {{
  .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
  .el-hero {{ padding: 24px 20px 22px; border-radius: 14px; }}
  .el-track-head {{ flex-direction: column; align-items: flex-start; gap: 4px; }}
}}
</style>
"""


def inject_css(rtl: bool = False) -> None:
    style = css()
    if rtl:
        style += """
<style>
.stApp, .stApp p, .stApp li, .stApp h1, .stApp h2, .stApp h3 { direction: rtl; text-align: right; }
.stApp .el-table th, .stApp .el-table td { text-align: right; }
.stApp .el-goal, .stApp .el-note { border-left: none; border-right: 4px solid var(--el-ok); border-radius: 12px 0 0 12px; }
.stApp .el-note { border-right-color: var(--el-copper); }
.stApp .el-continue { border-left: none; border-right: 4px solid var(--el-ok); }
.stApp .el-hero, .stApp .el-lesson-head, .stApp .el-card { text-align: right; }
</style>
"""
    st.markdown(style, unsafe_allow_html=True)


def html_block(markup: str) -> None:
    """Render a raw HTML block without Streamlit's markdown mangling it."""
    st.markdown(markup, unsafe_allow_html=True)


def section_label(number: int | str, title: str, track_color: str | None = None) -> None:
    style = f' style="--track:{track_color}"' if track_color else ""
    st.markdown(
        f'<div class="el-section-label"{style}><span class="num">{esc(number)}</span>'
        f'<h2>{esc(title)}</h2><span class="line"></span></div>',
        unsafe_allow_html=True,
    )


def chip(text: str, kind: str = "", title: str | None = None) -> str:
    t_attr = f' title="{esc(title)}"' if title else ""
    cls = f"el-chip {kind}".strip()
    return f'<span class="{cls}"{t_attr}>{text}</span>'


def footer(locale: str) -> None:
    from . import data

    credit = data.t(locale, "app.credit")
    st.markdown(
        f'<div class="el-footer"><span>{esc(credit)} · '
        f'<a href="https://github.com/agharsallah/esp-labs-web" target="_blank" rel="noopener">'
        f'github.com/agharsallah/esp-labs-web</a></span>'
        f'<span>MIT License · {esc(data.t(locale, "labs.sessionNote"))}</span></div>',
        unsafe_allow_html=True,
    )


def json_for_script(payload: Any) -> str:
    """JSON safe to embed inside a <script> tag."""
    return json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
