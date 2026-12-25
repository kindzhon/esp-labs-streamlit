"""Interactive lab simulators.

Each preview widget from the original React app (usb, hello, led, display, showcase,
wifi, phone, weather, rfid, door, friends, ble, sound) is rebuilt as one self-contained
HTML/Canvas component (``sim_template.html``) configured with the lesson's data and
embedded through ``st.components.v1.html``.
"""

from __future__ import annotations

import html as html_lib
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import streamlit.components.v1 as components

from . import data
from .theme import json_for_script

_TEMPLATE = (Path(__file__).resolve().parent / "sim_template.html").read_text(encoding="utf-8")

WIDGET_HEIGHTS: dict[str, int] = {
    "usb": 320,
    "hello": 225,
    "led": 510,
    "display": 580,
    "showcase": 570,
    "wifi": 692,
    "phone": 558,
    "weather": 662,
    "rfid": 730,
    "door": 662,
    "friends": 662,
    "ble": 672,
    "sound": 688,
}

_TAG = re.compile(r"<[^>]+>")


def strip_html(value: Any) -> str:
    text = _TAG.sub("", str(value or ""))
    text = html_lib.unescape(text)
    return re.sub(r"[ \t]+", " ", text).strip()


_SIM_UI: dict[str, dict[str, str]] = {
    "en": {
        "typeCmd": "Type a command…",
        "run": "Run",
        "replay": "Replay",
        "autoOn": "auto on",
        "autoOff": "auto off",
        "duty": "duty {{duty}} / 255",
        "polling": "polling",
        "paused": "polling paused",
        "card": "card",
        "tag": "key tag",
        "both": "card + tag",
        "none": "no card",
        "askUmbrella": "ask: umbrella?",
        "tapWhite": "tap White card",
        "tapTag": "tap Key tag",
        "tapStranger": "tap a stranger",
        "block": "Block White card",
        "lockdown": "Lockdown",
        "open": "Open 5 s",
        "copy": "Copy card data",
        "nextView": "Next view",
        "tapCard1": "tap card 1",
        "tapCard2": "tap card 2",
        "tapNew": "tap a new card",
        "giveFriend": "Give friend",
    },
    "zh": {
        "typeCmd": "输入命令…",
        "run": "运行",
        "replay": "重播",
        "autoOn": "自动 开",
        "autoOff": "自动 关",
        "duty": "占空比 {{duty}} / 255",
        "polling": "轮询中",
        "paused": "轮询已暂停",
        "card": "放卡片",
        "tag": "放钥匙扣",
        "both": "卡片 + 钥匙扣",
        "none": "拿走卡片",
        "askUmbrella": "问：要带伞吗？",
        "tapWhite": "刷白卡",
        "tapTag": "刷钥匙扣",
        "tapStranger": "刷陌生卡",
        "block": "拉黑白卡",
        "lockdown": "封锁",
        "open": "开门 5 秒",
        "copy": "复制卡数据",
        "nextView": "切换视图",
        "tapCard1": "刷卡片 1",
        "tapCard2": "刷卡片 2",
        "tapNew": "刷一张新卡",
        "giveFriend": "分配朋友",
    },
}

FRIEND_CAST = [
    {"id": "fox", "name": "Foxy", "body": "rgb(250,130,40)", "accent": "rgb(60,36,28)", "belly": "rgb(255,240,225)"},
    {"id": "robot", "name": "Bolt", "body": "rgb(120,200,220)", "accent": "rgb(255,210,60)", "belly": "rgb(225,240,245)"},
    {"id": "dragon", "name": "Ember", "body": "rgb(90,200,110)", "accent": "rgb(255,90,70)", "belly": "rgb(240,230,150)"},
    {"id": "penguin", "name": "Pip", "body": "rgb(50,70,120)", "accent": "rgb(255,160,40)", "belly": "rgb(245,248,255)"},
    {"id": "alien", "name": "Zib", "body": "rgb(170,240,80)", "accent": "rgb(150,90,230)", "belly": "rgb(220,255,190)"},
    {"id": "cat", "name": "Mochi", "body": "rgb(255,160,200)", "accent": "rgb(120,60,90)", "belly": "rgb(255,235,245)"},
    {"id": "frog", "name": "Hopper", "body": "rgb(60,180,90)", "accent": "rgb(255,110,140)", "belly": "rgb(200,240,150)"},
    {"id": "unicorn", "name": "Luna", "body": "rgb(245,235,255)", "accent": "rgb(255,200,70)", "belly": "rgb(190,150,255)"},
]

_RFID_SPEC_VIEWS = {
    "R1": [0, 1],
    "R2": [0, 1, 2],
    "R3": [0, 1, 2],
    "R4": [0, 1, 2, 3],
    "R5": [0, 1, 2, 3, 4],
    "R6": [0, 1, 2, 3, 4, 5],
}


def _labels(locale: str) -> dict[str, str]:
    out = dict(_SIM_UI["en"])
    out.update(_SIM_UI.get(locale, {}))
    return out


def _raw(locale: str, key: str, default: str) -> str:
    val = data.raw_ui(locale, key, default)
    return val or default


def _fill(template: str, **vars: Any) -> str:
    for key, value in vars.items():
        template = template.replace("{{" + key + "}}", str(value))
    return template


def _view_names(locale: str, prefix: str, names: list[str]) -> list[str]:
    return [_raw(locale, f"{prefix}.{name}", name) for name in names]


@lru_cache(maxsize=None)
def _config(locale: str, widget: str, lesson_id: str, mode: str, commands_json: str, title: str) -> dict[str, Any]:
    commands = __import__("json").loads(commands_json)
    labels = _labels(locale)
    strings: dict[str, Any] = {
        "terminalTitle": "$ uv run pio device monitor   (try typing)",
        "caption": "",
    }
    if widget == "usb":
        strings["terminalTitle"] = "$ uv run pio device list"
        strings["caption"] = _raw(locale, "labs-intro.usb.caption", "")
    elif widget == "hello":
        strings["terminalTitle"] = "$ uv run pio device monitor"
        strings["caption"] = _raw(locale, "labs-intro.hello.caption", "")
    elif widget == "led":
        strings["terminalTitle"] = _raw(locale, "labs-intro.led.terminal", "$ uv run pio device monitor   (try typing)")
        labels["duty"] = _raw(locale, "labs-intro.led.duty", labels["duty"])
    elif widget == "display":
        strings["captions"] = {
            "check": _raw(locale, "labs-display.preview.captions.check", ""),
            "scope": _raw(locale, "labs-display.preview.captions.scope", ""),
        }
    elif widget == "showcase":
        keys = ["torus", "plasma", "fireworks", "dashboard"]
        strings["scenes"] = [_raw(locale, f"labs-display.showcase.scenes.{k}", k.capitalize()) for k in keys]
    elif widget == "wifi":
        strings["views"] = _view_names(locale, "labs-wifi.views", ["networks", "channels", "radar", "status"])
        strings["terminalTitle"] = _fill(_raw(locale, "labs-wifi.terminal.expectedNetworks", "{{command}}   (expected output, example networks)"), command="$ uv run pio device monitor")
        strings["caption"] = _raw(locale, "labs-wifi.preview.scannerCaption", "")
        strings["join"] = _raw(locale, "labs-wifi.preview.join", "join 1 (example)").replace("{{command}}", "join 1")
        labels["autoOn"] = _raw(locale, "labs-wifi.preview.autoOn", labels["autoOn"])
        labels["autoOff"] = _raw(locale, "labs-wifi.preview.autoOff", labels["autoOff"])
    elif widget == "phone":
        strings["views"] = _view_names(locale, "labs-wifi.views", ["networks", "channels", "radar", "status", "message"])
        strings["terminalTitle"] = _fill(_raw(locale, "labs-wifi.terminal.expected", "{{command}}   (expected output)"), command="$ uv run pio device monitor")
        strings["caption"] = _raw(locale, "labs-wifi.phone.caption", "")
    elif widget == "weather":
        strings["views"] = _view_names(locale, "labs-wifi.views", ["now", "forecast", "week", "oracle"])
        strings["terminalTitle"] = _fill(_raw(locale, "labs-wifi.terminal.expectedData", "{{command}}   (expected output, example data)"), command="$ uv run pio device monitor")
        strings["caption"] = _raw(locale, "labs-wifi.weather.caption", "")
        labels["askUmbrella"] = _raw(locale, "labs-wifi.weather.umbrella", labels["askUmbrella"])
    elif widget == "rfid":
        strings["views"] = _view_names(locale, "labs-rfid.views", ["chip", "card", "trace", "memory", "credits", "edge"])
        strings["specViews"] = _RFID_SPEC_VIEWS.get(lesson_id, [0, 1])
        strings["caption"] = _raw(locale, "labs-rfid.preview.example", "")
        labels["card"] = _raw(locale, "labs-rfid.preview.field.card", labels["card"])
        labels["tag"] = _raw(locale, "labs-rfid.preview.field.tag", labels["tag"])
        labels["both"] = _raw(locale, "labs-rfid.preview.field.both", labels["both"])
        labels["none"] = _raw(locale, "labs-rfid.preview.field.none", labels["none"])
    elif widget == "door":
        strings["views"] = _view_names(locale, "labs-rfid.views", ["door", "cards", "log"])
        strings["caption"] = _raw(locale, "labs-rfid.door.example", "")
        labels["tapWhite"] = _raw(locale, "labs-rfid.door.tap.white", labels["tapWhite"])
        labels["tapTag"] = _raw(locale, "labs-rfid.door.tap.tag", labels["tapTag"])
        labels["tapStranger"] = _raw(locale, "labs-rfid.door.tap.stranger", labels["tapStranger"])
        for key, cat in [("block", "block"), ("lockdown", "lockdown"), ("open", "open"), ("copy", "copy"), ("nextView", "nextView")]:
            labels[key] = _raw(locale, f"labs-rfid.door.{cat}", labels[key])
    elif widget == "friends":
        strings["views"] = _view_names(locale, "labs-rfid.views", ["stage", "cards"])
        strings["caption"] = _raw(locale, "labs-rfid.friends.example", "")
        strings["cast"] = FRIEND_CAST
        labels["tapCard1"] = _raw(locale, "labs-rfid.friends.tapCard", labels["tapCard1"]).replace("{{n}}", "1")
        labels["tapCard2"] = _raw(locale, "labs-rfid.friends.tapCard", labels["tapCard2"]).replace("{{n}}", "2")
        labels["tapNew"] = _raw(locale, "labs-rfid.friends.tapNew", labels["tapNew"])
        labels["giveFriend"] = _raw(locale, "labs-rfid.friends.give", labels["giveFriend"])
    elif widget == "ble":
        strings["caption"] = _raw(locale, "labs-ble.kit.previewCaption", "")
    elif widget == "sound":
        strings["caption"] = _raw(locale, "labs-sound.kit.previewCaption", "")

    return {
        "widget": widget,
        "lessonId": lesson_id,
        "track": lesson_id[0] if lesson_id and lesson_id[0].isalpha() else "intro",
        "mode": mode,
        "title": title,
        "labels": labels,
        "strings": strings,
        "commands": commands,
        "calm": False,
    }


def simulator_html(resolved: dict[str, Any], locale: str, calm: bool = False) -> tuple[str, int] | None:
    """Return (html, height) for a resolved lesson's preview, or None when it has none."""
    preview = resolved.get("preview") or {}
    widget = preview.get("widget")
    if not widget:
        return None
    commands = [
        {
            "cmd": c.get("command", ""),
            "where": c.get("where"),
            "card": c.get("card"),
            "does": strip_html(c.get("does", "")),
            "see": strip_html(c.get("see", "")),
            "fix": strip_html(c.get("fix", "")),
        }
        for c in resolved.get("commands") or []
    ]
    mode = resolved.get("previewMode") or ""
    import json

    config = dict(
        _config(
            locale,
            widget,
            resolved["id"],
            mode,
            json.dumps(commands, ensure_ascii=False),
            resolved.get("title", ""),
        )
    )
    config["calm"] = calm
    config["mode"] = mode
    config["previewView"] = preview.get("view")
    html = _TEMPLATE.replace("/*__CFG__*/ null", json_for_script(config))
    height = WIDGET_HEIGHTS.get(widget, 560)
    return html, height


def render_simulator(resolved: dict[str, Any], locale: str, calm: bool = False) -> bool:
    """Embed the lesson preview simulator. Returns False when the lesson has no preview."""
    result = simulator_html(resolved, locale, calm)
    if result is None:
        return False
    html, height = result
    import streamlit as st

    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:  # pragma: no cover - older Streamlit releases
        components.html(html, height=height, scrolling=False)
    return True
