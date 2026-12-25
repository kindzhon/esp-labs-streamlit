"""Data access and pure domain logic for the ESP32-S3 bench guide.

Everything here is plain Python over the JSON files in ``data/`` (extracted from the
original React project) so the UI layer stays thin and testable.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

from .i18n_extra import EXTRA_UI as _MORE_EXTRA_UI

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ASSETS = ROOT / "assets"

PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*\}\}")
WORKING_STATUS = re.compile(r"works|runs|on board")


# --------------------------------------------------------------------------- io helpers
@lru_cache(maxsize=None)
def _read_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def meta() -> dict[str, Any]:
    return _read_json(str(DATA / "tracks.json"))


def locales() -> list[dict[str, Any]]:
    return meta()["locales"]


def locale_codes() -> list[str]:
    return [loc["code"] for loc in locales()]


def locale_info(code: str) -> dict[str, Any]:
    for loc in locales():
        if loc["code"] == code:
            return loc
    return locales()[0]


def is_rtl(code: str) -> bool:
    return locale_info(code).get("dir") == "rtl"


@lru_cache(maxsize=None)
def content(locale: str) -> dict[str, Any]:
    code = locale if locale in locale_codes() else "en"
    return _read_json(str(DATA / "content" / f"{code}.json"))


@lru_cache(maxsize=None)
def ui_catalog(locale: str) -> dict[str, Any]:
    code = locale if locale in locale_codes() else "en"
    return _read_json(str(DATA / "ui" / f"{code}.json"))


@lru_cache(maxsize=None)
def firmware_index() -> dict[str, Any]:
    return _read_json(str(DATA / "firmware" / "index.json"))


@lru_cache(maxsize=None)
def firmware_env(env: str) -> dict[str, Any] | None:
    path = DATA / "firmware" / f"{env}.json"
    if not path.exists():
        return None
    return _read_json(str(path))


@lru_cache(maxsize=None)
def glossary(locale: str) -> dict[str, Any]:
    return content(locale)["glossary"]


def tracks() -> list[dict[str, Any]]:
    return meta()["tracks"]


def default_lesson_id() -> str:
    return meta()["defaultLesson"]


def board() -> dict[str, Any]:
    return meta()["board"]


def icons() -> dict[str, Any]:
    return meta()["icons"]


def kit() -> dict[str, Any]:
    return meta()["kit"]


# --------------------------------------------------------------------------- i18n
_MISSING = object()


def _dig(catalog: dict[str, Any], key: str) -> Any:
    node: Any = catalog
    for part in key.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            return _MISSING
    return node


# Small strings that do not exist in the original catalogues (the Streamlit shell itself).
_EXTRA_UI: dict[str, dict[str, str]] = {
    "en": {
        "app.title": "ESP32-S3 Bench Guide",
        "app.tagline": "Wire it, flash it, watch it, then read the code.",
        "app.credit": "Based on ESP32 Labs by Abderrehmen Gharsallah",
        "nav.labs": "Labs",
        "nav.datasheet": "Datasheet",
        "nav.glossary": "Phrasebook",
        "nav.settings": "Settings",
        "nav.about": "About",
        "labs.kicker": "ESP32-S3 · N16R8 · Streamlit edition",
        "labs.subtitle": "32 hands-on labs with live simulators, a pinout, the firmware code and a readable datasheet.",
        "labs.all": "All labs",
        "labs.progress": "{{done}} of {{total}} labs done by you",
        "labs.progressSteps": "{{done}} of {{total}} steps ticked",
        "labs.stepsLabel": "steps ticked",
        "lesson.steps.status": "{{ticked}} of {{count}} steps ticked",
        "lesson.steps.complete": "All steps ticked — nice work.",
        "labs.note": "Note",
        "labs.command": "Command",
        "labs.open": "Open lab",
        "labs.back": "Back to all labs",
        "labs.prev": "Previous",
        "labs.next": "Next lesson",
        "labs.nextTheme": "Next theme",
        "labs.finished": "That was the last lesson",
        "labs.readCode": "Read the code",
        "labs.doLab": "Do the lab",
        "labs.sim": "Simulated preview",
        "labs.simHint": "Interactive example — click, type and watch. Example data only; your real board is the judge.",
        "labs.noSim": "No simulator for this lesson yet.",
        "labs.panel": "How it works",
        "labs.panelHint": "Explainer from the original guide. The full interactive version lives on the web edition.",
        "labs.pinsOnBoard": "Pins on the board",
        "labs.legend": "done · works on the board · built, ready to try · planned",
        "labs.state.done": "done by you",
        "labs.state.works": "works on the board",
        "labs.state.built": "ready to try",
        "labs.state.planned": "planned",
        "labs.sessionNote": "Ticks and last lesson are kept for this session.",
        "labs.kitTitle": "What's on your bench?",
        "labs.kitHint": "Tick the parts you own: the labs you can build right away light up.",
        "labs.ready": "{{count}} labs you can build now",
        "labs.codeTitle": "Read the code",
        "labs.codeEnv": "Firmware environment",
        "labs.codeFiles": "Files",
        "labs.codeAbout": "About this lab",
        "labs.codeGithub": "Open this lab's code on GitHub",
        "labs.codeMissing": "No firmware was found for this lesson in the extracted data.",
        "labs.codeLines": "{{count}} lines",
        "ds.title": "Datasheet",
        "ds.lead": "The ESP32-S3 itself: the chip at a glance, every pin, 32 peripheral blocks, memory, clocks and power.",
        "ds.tab.overview": "Overview",
        "ds.tab.pins": "Pins",
        "ds.tab.atlas": "Peripheral atlas",
        "ds.tab.inside": "Memory, clocks & power",
        "ds.tab.read": "Read the reference",
        "ds.headline": "The chip in numbers",
        "ds.keyFacts": "What matters most",
        "ds.gotchas": "Things that bite",
        "ds.families": "Peripheral families",
        "ds.blocks": "{{count}} blocks",
        "ds.search": "Search blocks, pins, facts…",
        "ds.family": "Family",
        "ds.all": "All",
        "ds.usedInLabs": "Used in our labs",
        "ds.usedInLabsHint": "Lights up as you tick steps in the labs.",
        "ds.pin": "Pin",
        "ds.functions": "Functions",
        "ds.strapping": "Strapping",
        "ds.onHeader": "On the DevKitC header",
        "ds.noPin": "Pick a pin to see its jobs.",
        "ds.block": "Block",
        "ds.facts": "Facts",
        "ds.registers": "Registers",
        "ds.source": "Source",
        "ds.backAtlas": "Back to the atlas",
        "ds.memory": "Memory map",
        "ds.clocks": "Clock tree",
        "ds.power": "Power modes",
        "ds.readLead": "Espressif's ESP32-S3 reference, section by section. Titles follow your language; the text stays Espressif's English.",
        "ds.readPick": "Jump to a section",
        "ds.readPrev": "Previous section",
        "ds.readNext": "Next section",
        "ds.readSearch": "Search the reference…",
        "ds.readHits": "{{count}} sections match",
        "ds.readNoHits": "No section matches that search.",
        "ds.readCover": "ESP32-S3 Complete Reference",
        "glossary.title": "C++ phrasebook",
        "glossary.lead": "Every C++ word and library call the labs lean on, explained three ways: one plain sentence, an everyday picture, the precise story.",
        "glossary.search": "Search a word or phrase…",
        "glossary.allTopics": "All topics",
        "glossary.short": "In one line",
        "glossary.simple": "In plain words",
        "glossary.deep": "Deep dive",
        "glossary.example": "Example",
        "glossary.count": "{{count}} words",
        "settings.title": "Settings",
        "settings.lead": "Language, calm mode and progress. Saved for this session only.",
        "settings.language": "Language",
        "settings.languageHint": "Lessons, explanations and the interface. Code, commands and what the board prints stay in English.",
        "settings.calm": "Calm mode",
        "settings.calmHint": "Freezes the simulators' ambient animation. Interaction still works.",
        "settings.progress": "Progress",
        "settings.reset": "Reset my ticks",
        "settings.resetHint": "Clears every ticked step and the last opened lesson.",
        "settings.done": "Ticked steps: {{done}}",
        "about.title": "About this edition",
        "about.lead": "The ESP32-S3 bench guide, rebuilt as a Streamlit app from the original React project.",
        "about.original": "Original project",
        "about.originalText": "ESP32 Labs: the bench guide by Abderrehmen Gharsallah — 32 labs, live simulators, a 3D board, a code reader and the datasheet made readable.",
        "about.thisEdition": "This Streamlit edition",
        "about.thisEditionText": "All 32 lessons, the interactive simulators, the firmware code browser, the chip datasheet and the reference reader are rendered natively in Streamlit. Lesson content, chip data and translations are extracted from the original project; the simulators are rebuilt as self-contained HTML components.",
        "about.license": "License",
        "about.licenseText": "MIT. Do what you like with it, just credit the original work: Based on ESP32 Labs by Abderrehmen Gharsallah: https://github.com/agharsallah/esp-labs-web",
        "about.links": "Links",
        "about.stack": "Built with",
        "about.stackText": "Streamlit · Python · vanilla HTML/CSS/Canvas simulators",
    },
    "zh": {
        "app.title": "ESP32-S3 工作台指南",
        "app.tagline": "接线、烧录、观察，然后读懂代码。",
        "app.credit": "基于 Abderrehmen Gharsallah 的 ESP32 Labs",
        "nav.labs": "实验",
        "nav.datasheet": "数据手册",
        "nav.glossary": "C++ 词典",
        "nav.settings": "设置",
        "nav.about": "关于",
        "labs.kicker": "ESP32-S3 · N16R8 · Streamlit 版",
        "labs.subtitle": "32 个动手实验，配实时模拟器、引脚图、固件代码和易读的数据手册。",
        "labs.all": "全部实验",
        "labs.progress": "你已完成 {{done}} / {{total}} 个实验",
        "labs.progressSteps": "已勾选 {{done}} / {{total}} 个步骤",
        "labs.stepsLabel": "已勾选步骤",
        "lesson.steps.status": "已勾选 {{ticked}} / {{count}} 个步骤",
        "lesson.steps.complete": "全部步骤已勾选，干得漂亮。",
        "labs.note": "注意",
        "labs.command": "命令",
        "labs.open": "打开实验",
        "labs.back": "返回全部实验",
        "labs.prev": "上一个",
        "labs.next": "下一个实验",
        "labs.nextTheme": "下一个主题",
        "labs.finished": "这已经是最后一个实验了",
        "labs.readCode": "读代码",
        "labs.doLab": "做实验",
        "labs.sim": "模拟预览",
        "labs.simHint": "可交互示例：点击、输入、观察。数据均为示例，最终以你的真实开发板为准。",
        "labs.noSim": "这个实验暂时没有模拟器。",
        "labs.panel": "工作原理",
        "labs.panelHint": "来自原版指南的图文讲解。完整交互版请访问原网页版。",
        "labs.pinsOnBoard": "用到的引脚",
        "labs.legend": "已完成 · 开发板已验证 · 已构建待尝试 · 计划中",
        "labs.state.done": "你已完成",
        "labs.state.works": "开发板已验证",
        "labs.state.built": "待尝试",
        "labs.state.planned": "计划中",
        "labs.sessionNote": "勾选进度和上次打开的课程仅在本次会话中保留。",
        "labs.kitTitle": "你的工作台上有什么？",
        "labs.kitHint": "勾选你手头的零件：可以马上动手的实验会亮起来。",
        "labs.ready": "现在可以做 {{count}} 个实验",
        "labs.codeTitle": "读代码",
        "labs.codeEnv": "固件环境",
        "labs.codeFiles": "文件",
        "labs.codeAbout": "这个实验做什么",
        "labs.codeGithub": "在 GitHub 上查看本实验代码",
        "labs.codeMissing": "提取的数据里没有找到这个实验的固件。",
        "labs.codeLines": "{{count}} 行",
        "ds.title": "数据手册",
        "ds.lead": "ESP32-S3 本身：芯片速览、全部引脚、32 个外设模块、内存、时钟与功耗。",
        "ds.tab.overview": "速览",
        "ds.tab.pins": "引脚",
        "ds.tab.atlas": "外设图谱",
        "ds.tab.inside": "内存、时钟与功耗",
        "ds.tab.read": "阅读参考手册",
        "ds.headline": "芯片数字速览",
        "ds.keyFacts": "最要紧的事",
        "ds.gotchas": "容易踩的坑",
        "ds.families": "外设家族",
        "ds.blocks": "{{count}} 个模块",
        "ds.search": "搜索模块、引脚、事实…",
        "ds.family": "家族",
        "ds.all": "全部",
        "ds.usedInLabs": "在我们的实验里用到",
        "ds.usedInLabsHint": "在实验里勾选步骤后会亮起。",
        "ds.pin": "引脚",
        "ds.functions": "复用功能",
        "ds.strapping": "启动配置",
        "ds.onHeader": "在 DevKitC 排针上",
        "ds.noPin": "选一个引脚查看它的功能。",
        "ds.block": "模块",
        "ds.facts": "事实",
        "ds.registers": "寄存器",
        "ds.source": "出处",
        "ds.backAtlas": "返回外设图谱",
        "ds.memory": "内存映射",
        "ds.clocks": "时钟树",
        "ds.power": "功耗模式",
        "ds.readLead": "乐鑫 ESP32-S3 参考手册，按章节阅读。标题跟随你的语言，正文保持英文原文。",
        "ds.readPick": "跳到章节",
        "ds.readPrev": "上一节",
        "ds.readNext": "下一节",
        "ds.readSearch": "搜索参考手册…",
        "ds.readHits": "匹配到 {{count}} 节",
        "ds.readNoHits": "没有匹配的章节。",
        "ds.readCover": "ESP32-S3 完整参考",
        "glossary.title": "C++ 词典",
        "glossary.lead": "实验里用到的每一个 C++ 词和库调用，用三种方式讲清楚：一句话、生活化比喻、精确原理。",
        "glossary.search": "搜索单词或短语…",
        "glossary.allTopics": "全部主题",
        "glossary.short": "一句话",
        "glossary.simple": "通俗解释",
        "glossary.deep": "深入原理",
        "glossary.example": "示例",
        "glossary.count": "{{count}} 个词条",
        "settings.title": "设置",
        "settings.lead": "语言、静谧模式和进度。仅在本次会话中保存。",
        "settings.language": "语言",
        "settings.languageHint": "课程、讲解和界面语言。代码、命令和开发板输出保持英文。",
        "settings.calm": "静谧模式",
        "settings.calmHint": "冻结模拟器的环境动画，交互仍然可用。",
        "settings.progress": "进度",
        "settings.reset": "重置我的勾选",
        "settings.resetHint": "清除所有已勾选步骤和上次打开的课程。",
        "settings.done": "已勾选步骤：{{done}}",
        "about.title": "关于这个版本",
        "about.lead": "ESP32-S3 工作台指南，由原 React 项目重建为 Streamlit 应用。",
        "about.original": "原项目",
        "about.originalText": "ESP32 Labs: the bench guide，作者 Abderrehmen Gharsallah —— 32 个实验、实时模拟器、3D 开发板、代码阅读器和易读的数据手册。",
        "about.thisEdition": "这个 Streamlit 版本",
        "about.thisEditionText": "全部 32 个实验、交互式模拟器、固件代码浏览器、芯片数据手册和参考手册阅读器都用 Streamlit 原生呈现。课程内容、芯片数据和翻译提取自原项目；模拟器重建为自包含的 HTML 组件。",
        "about.license": "许可证",
        "about.licenseText": "MIT。随意使用，只需保留原作者署名：Based on ESP32 Labs by Abderrehmen Gharsallah: https://github.com/agharsallah/esp-labs-web",
        "about.links": "链接",
        "about.stack": "技术栈",
        "about.stackText": "Streamlit · Python · 原生 HTML/CSS/Canvas 模拟器",
    },
}
_EXTRA_UI.update(_MORE_EXTRA_UI)


def _format(template: str, vars: dict[str, Any]) -> str:
    if not vars:
        return template

    def repl(match: re.Match[str]) -> str:
        key = match.group(1)
        return str(vars.get(key, match.group(0)))

    return PLACEHOLDER.sub(repl, template)


# Keys that were requested through t() but found in neither the locale nor English.
# Used by the smoke tests to catch untranslated labels leaking into the UI.
MISSING_KEYS: dict[str, set[str]] = {}


def t(locale: str, key: str, **vars: Any) -> str:
    """Translate a UI key, falling back to English and then the key itself."""
    for code in (locale, "en"):
        extra = _EXTRA_UI.get(code, {})
        if key in extra:
            return _format(extra[key], vars)
        found = _dig(ui_catalog(code), key)
        if isinstance(found, str):
            return _format(found, vars)
        if key.startswith("labs.state."):
            # Progress labels exist in the original catalogues as common.states.<state>.label.
            state = key.rsplit(".", 1)[1]
            hit = _dig(ui_catalog(code), f"common.states.{state}.label")
            if isinstance(hit, str):
                return _format(hit, vars)
        if "count" in vars:
            # i18next-style plurals: key_one / key_other; languages with a single
            # plural form (zh, ja, ...) only ship key_other.
            forms = [f"{key}_one", f"{key}_other"] if vars["count"] == 1 else [f"{key}_other"]
            for form in forms:
                hit = _dig(ui_catalog(code), form)
                if isinstance(hit, str):
                    return _format(hit, vars)
    MISSING_KEYS.setdefault(locale, set()).add(key)
    return key


def raw_ui(locale: str, key: str, default: str = "") -> str:
    """Raw catalogue lookup (used for simulator labels that already carry placeholders)."""
    for code in (locale, "en"):
        found = _dig(ui_catalog(code), key)
        if isinstance(found, str):
            return found
    return default


def track_title(locale: str, track: dict[str, Any]) -> str:
    return raw_ui(locale, f"common.tracks.{track['id']}.title", track.get("title", ""))


def track_blurb(locale: str, track: dict[str, Any]) -> str:
    return raw_ui(locale, f"common.tracks.{track['id']}.blurb", track.get("blurb", ""))


def match_locale(preferred: Iterable[str]) -> str:
    """First supported language among browser preferences, else English."""
    codes = set(locale_codes())
    for tag in preferred:
        parts = re.split(r"[-_]", tag.lower())
        base = parts[0]
        rest = parts[1:]
        if base == "zh" and "hans" not in rest and any(p in {"tw", "hk", "mo", "hant"} for p in rest):
            return "zh-TW"
        if base in codes:
            return base
    return "en"


# --------------------------------------------------------------------------- lessons
def lessons_by_track(locale: str) -> dict[str, list[dict[str, Any]]]:
    return content(locale)["lessons"]


def all_lessons(locale: str) -> list[dict[str, Any]]:
    """Every lesson entry in table-of-contents order, each annotated with its track."""
    by_track = lessons_by_track(locale)
    out: list[dict[str, Any]] = []
    for track in tracks():
        for lesson in by_track.get(track["id"], []):
            out.append({**lesson, "_track": track})
    return out


def active_lessons(locale: str) -> list[dict[str, Any]]:
    return [l for l in all_lessons(locale) if l.get("kind") == "lesson"]


def find_lesson(locale: str, lesson_id: str) -> dict[str, Any] | None:
    for lesson in all_lessons(locale):
        if lesson["id"] == lesson_id:
            return lesson
    return None


def resolve_lesson(entry: dict[str, Any], variant_key: str | None = None) -> dict[str, Any]:
    """Apply the selected variant over its base lesson (mirrors domain/lesson.ts)."""
    variants = entry.get("variants") or []
    variant: dict[str, Any] | None = None
    if variants:
        variant = next((v for v in variants if v.get("key") == variant_key), variants[0])
    merged: dict[str, Any] = dict(entry)
    if variant:
        for k, v in variant.items():
            if k not in ("key", "label", "short", "previewMode"):
                merged[k] = v
        merged["variantKey"] = variant["key"]
        if variant.get("previewMode"):
            merged["previewMode"] = variant["previewMode"]
    merged.setdefault("goal", "")
    merged.setdefault("learn", [])
    merged.setdefault("pins", [])
    merged.setdefault("cmd", "")
    merged.setdefault("steps", [])
    merged.setdefault("note", "")
    merged.setdefault("panels", [])
    merged.setdefault("heading", entry.get("heading", ""))
    return merged


def step_key(lesson: dict[str, Any], index: int) -> str:
    variant = lesson.get("variantKey")
    return f"{lesson['id']}{'.' + variant if variant else ''}-{index}"


def is_lesson_done(entry: dict[str, Any], ticks: dict[str, bool]) -> bool:
    if entry.get("kind") != "lesson":
        return False
    keys: list[str | None] = [v["key"] for v in entry.get("variants") or []] or [None]
    for key in keys:
        resolved = resolve_lesson(entry, key)
        steps = resolved.get("steps") or []
        if steps and all(ticks.get(step_key(resolved, i), False) for i in range(len(steps))):
            return True
    return False


def is_lesson_working(entry: dict[str, Any], ticks: dict[str, bool]) -> bool:
    return entry.get("kind") == "lesson" and (
        is_lesson_done(entry, ticks) or bool(WORKING_STATUS.search(entry.get("status", "")))
    )


def lesson_state(entry: dict[str, Any], ticks: dict[str, bool]) -> str:
    if entry.get("kind") == "planned":
        return "planned"
    if is_lesson_done(entry, ticks):
        return "done"
    if WORKING_STATUS.search(entry.get("status", "")):
        return "works"
    return "built"


def tally_states(entries: Iterable[dict[str, Any]], ticks: dict[str, bool]) -> dict[str, int]:
    tally = {"done": 0, "works": 0, "built": 0, "planned": 0}
    for entry in entries:
        tally[lesson_state(entry, ticks)] += 1
    return tally


def steps_ticked(lesson: dict[str, Any], ticks: dict[str, bool]) -> int:
    return sum(1 for i in range(len(lesson.get("steps") or [])) if ticks.get(step_key(lesson, i)))


def neighbours(locale: str, lesson_id: str) -> dict[str, dict[str, Any] | None]:
    """Previous/next open lesson, crossing track boundaries."""
    open_lessons = active_lessons(locale)
    ids = [l["id"] for l in open_lessons]
    if lesson_id not in ids:
        return {"prev": None, "next": None}
    i = ids.index(lesson_id)
    return {
        "prev": open_lessons[i - 1] if i > 0 else None,
        "next": open_lessons[i + 1] if i + 1 < len(open_lessons) else None,
    }


def continue_lesson(locale: str, last_id: str | None, ticks: dict[str, bool]) -> dict[str, Any] | None:
    lessons = active_lessons(locale)
    if last_id:
        hit = next((l for l in lessons if l["id"] == last_id), None)
        if hit:
            return hit
    return next((l for l in lessons if not is_lesson_working(l, ticks)), lessons[0] if lessons else None)


# --------------------------------------------------------------------------- code / firmware
ENV_RE = re.compile(r"(?:^|\s)-e\s+([A-Za-z0-9_.-]+)")


def code_env_for(lesson: dict[str, Any]) -> str | None:
    """The PlatformIO environment a lesson flashes, parsed from its command."""
    cmd = lesson.get("cmd") or ""
    match = ENV_RE.search(cmd)
    if match:
        return match.group(1)
    return None


def firmware_env_ids() -> set[str]:
    return {e["env"] for e in firmware_index()["envs"]}


def lab_folder_for(lesson: dict[str, Any]) -> str | None:
    match = re.search(r"labs/([\w.-]+)", lesson.get("cmd") or "")
    return match.group(1) if match else None


# --------------------------------------------------------------------------- chip helpers
def chip(locale: str) -> dict[str, Any]:
    return content(locale)["chip"]


def block_by_id(locale: str, block_id: str) -> dict[str, Any] | None:
    return next((b for b in chip(locale)["blocks"] if b["id"] == block_id), None)


def gotcha_by_id(locale: str, gotcha_id: str) -> dict[str, Any] | None:
    return next((g for g in chip(locale)["gotchas"] if g["id"] == gotcha_id), None)


def pin_by_gpio(locale: str, gpio: int) -> dict[str, Any] | None:
    return next((p for p in chip(locale)["pins"] if p["gpio"] == gpio), None)


def pin_function_kind(symbol: str) -> str:
    s = symbol.lower()
    if "rtc" in s:
        return "RTC"
    if "strap" in s:
        return "strapping"
    if s.startswith("gpio"):
        return "GPIO"
    if s.startswith("usb"):
        return "USB"
    if s.startswith("spi") or s.startswith("fspi"):
        return "SPI"
    if s.startswith("i2c"):
        return "I2C"
    if s.startswith("uart"):
        return "UART"
    if s.startswith("i2s"):
        return "I2S"
    if s.startswith("adc") or s.startswith("touch"):
        return "analog"
    if s.startswith("jtag") or s.startswith("mtms") or s.startswith("mtdi") or s.startswith("mtck") or s.startswith("mtdo"):
        return "JTAG"
    if s.startswith("subspi") or s.startswith("spiclk") or s.startswith("spid") or s.startswith("spiq") or s.startswith("spics") or s.startswith("spiwp") or s.startswith("spihd"):
        return "SPI"
    return "other"
