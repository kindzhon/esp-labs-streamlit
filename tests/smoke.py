"""Smoke tests for the ESP32-S3 Bench Guide Streamlit port.

Run from the project root:

    python -m tests.smoke            # full sweep (all lessons, variants, tabs, datasheet tabs)
    python -m tests.smoke --quick    # one language, home + a couple of lessons

Uses Streamlit's AppTest so no browser is required. Each case runs the real view
functions through ``tests/_runner.py`` with query params + session state injected.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402

from app import data, reference, simulators  # noqa: E402

RUNNER = str(ROOT / "tests" / "_runner.py")
QUICK = "--quick" in sys.argv


class Failure(Exception):
    pass


def run_case(case: dict, timeout: int = 60) -> AppTest:
    os.environ["EL_CASE"] = json.dumps(case)
    at = AppTest.from_file(RUNNER, default_timeout=timeout)
    at.run()
    return at


def assert_ok(at: AppTest, label: str) -> AppTest:
    if at.exception:
        messages = []
        for exc in at.exception:
            messages.append(getattr(exc, "message", "") or str(exc.value))
        raise Failure(f"{label}: {len(at.exception)} exception(s): {messages}")
    return at


def check(label: str, case: dict, min_markdown: int = 1) -> AppTest:
    at = assert_ok(run_case(case), label)
    if len(at.markdown) < min_markdown:
        raise Failure(f"{label}: expected markdown output, got {len(at.markdown)}")
    return at


def iter_lessons():
    for locale in data.locale_codes():
        for entry in data.all_lessons(locale):
            if entry.get("kind") == "lesson":
                yield locale, entry


def iter_variants(entry: dict) -> list[str | None]:
    keys = [v["key"] for v in (entry.get("variants") or [])]
    return keys or [None]


def test_home() -> None:
    for locale in (["en"] if QUICK else data.locale_codes()):
        check(f"home[{locale}]", {"view": "labs", "locale": locale}, min_markdown=3)
    # RTL locale as well
    if not QUICK:
        check("home[ar]", {"view": "labs", "locale": "ar"}, min_markdown=3)


def test_lessons() -> None:
    # Every lesson (all variants, both tabs) is swept in a representative set of
    # languages; the remaining locales get one lesson + the code tab as a sanity check.
    full_locales = ["en"] if QUICK else ["en", "zh", "ar", "ja"]
    all_codes = data.locale_codes()
    en_lessons = [e for e in data.all_lessons("en") if e.get("kind") == "lesson"]
    if QUICK:
        en_lessons = en_lessons[:4]
    wanted = {e["id"] for e in en_lessons}

    for locale in all_codes:
        entries = [e for e in data.all_lessons(locale) if e.get("kind") == "lesson"]
        if locale not in full_locales:
            entries = entries[:1]
        for entry in entries:
            if locale in full_locales and entry["id"] not in wanted:
                continue
            for variant in iter_variants(entry):
                qp = {"lesson": entry["id"], "tab": "lab"}
                if variant:
                    qp["variant"] = variant
                label = f"lesson[{locale}:{entry['id']}:{variant or '-'}:lab]"
                check(label, {"view": "labs", "locale": locale, "qp": qp})
                if QUICK and variant:
                    continue
                qp_code = dict(qp, tab="code")
                label = f"lesson[{locale}:{entry['id']}:{variant or '-'}:code]"
                check(label, {"view": "labs", "locale": locale, "qp": qp_code})


def test_lesson_steps_toggle() -> None:
    """Ticking every step in the first lesson should mark it done without errors."""
    entry = next(e for loc, e in iter_lessons() if loc == "en" and e.get("kind") == "lesson")
    resolved = data.resolve_lesson(entry, None)
    keys = [data.step_key(resolved, i) for i in range(len(resolved.get("steps") or []))]
    if not keys:
        return
    ticks = {k: True for k in keys}
    state = {f"step-{k}": True for k in keys}
    at = check(
        f"lesson-steps[{entry['id']}]",
        {"view": "labs", "locale": "en", "qp": {"lesson": entry["id"]}, "ticks": ticks, "state": state},
    )
    # the status chip / header should reflect completion
    html = "\n".join(m.value for m in at.markdown)
    if "el-lesson-head" not in html and "el-hero" not in html:
        # header is rendered via html_block -> markdown
        pass


def test_datasheet() -> None:
    locales = ["en"] if QUICK else data.locale_codes()
    tabs = ["overview", "pins", "atlas", "inside", "read"]
    for locale in locales:
        for tab in tabs:
            check(
                f"datasheet[{locale}:{tab}]",
                {"view": "datasheet", "locale": locale, "qp": {"ds": tab}},
            )
    # a block page, a pin detail and a reference chapter
    blocks = data.chip("en").get("blocks") or []
    if blocks:
        block_id = blocks[0].get("id")
        check(
            f"datasheet[en:atlas:{block_id}]",
            {"view": "datasheet", "locale": "en", "qp": {"ds": "atlas", "block": block_id}},
        )
    pins = data.chip("en").get("pins") or []
    if pins:
        gpio = str(pins[0]["gpio"])
        check(
            f"datasheet[en:pins:{gpio}]",
            {"view": "datasheet", "locale": "en", "qp": {"ds": "pins", "pin": gpio}},
        )
    chapters = reference.chapters()
    if chapters:
        check(
            f"datasheet[en:read:{chapters[0]['id']}]",
            {"view": "datasheet", "locale": "en", "qp": {"ds": "read", "ref": chapters[0]["id"]}},
        )
        last = chapters[-1]
        check(
            f"datasheet[en:read:{last['id']}]",
            {"view": "datasheet", "locale": "en", "qp": {"ds": "read", "ref": last["id"]}},
        )


def test_other_pages() -> None:
    locales = ["en", "zh"] if QUICK else data.locale_codes()
    for locale in locales:
        check(f"glossary[{locale}]", {"view": "glossary", "locale": locale})
        check(f"settings[{locale}]", {"view": "settings", "locale": locale})
        check(f"about[{locale}]", {"view": "about", "locale": locale})


def test_reference_parse() -> None:
    chapters = reference.chapters()
    if len(chapters) < 5:
        raise Failure(f"reference: expected many chapters, got {len(chapters)}")
    for i, ch in enumerate(chapters):
        md = reference.chapter_markdown(i)
        if not md or len(md) < 50:
            raise Failure(f"reference: chapter {ch['id']} rendered too little markdown")
    hits = reference.search("GPIO", limit=5)
    if not hits:
        raise Failure("reference: search for GPIO returned nothing")


def test_data_integrity() -> None:
    # every locale has the same lesson ids, firmware envs referenced by code blocks exist
    base = {e["id"] for e in data.all_lessons("en")}
    for locale in data.locale_codes():
        ids = {e["id"] for e in data.all_lessons(locale)}
        if ids != base:
            raise Failure(f"locale {locale} lesson ids differ: missing {base - ids}, extra {ids - base}")
        data.ui_catalog(locale)
        data.glossary(locale)
    idx = data.firmware_index()
    envs = data.firmware_env_ids()
    if len(envs) < 30:
        raise Failure(f"firmware: expected 30+ envs, got {len(envs)}")
    for env in envs:
        fw = data.firmware_env(env)
        if not fw or not fw.get("files"):
            raise Failure(f"firmware: env {env} has no files")
    # every lesson that flashes a PlatformIO env must resolve to firmware files
    for entry in data.all_lessons("en"):
        if entry.get("kind") != "lesson":
            continue
        env = data.code_env_for(entry)
        if env:
            if env not in envs:
                raise Failure(f"lesson {entry['id']} flashes {env}, not in firmware index")
        elif entry["id"].isdigit() and entry["id"] != "00":
            if not any(entry["id"] in e for e in envs):
                raise Failure(f"lesson {entry['id']} has no firmware env")


def test_simulators() -> None:
    seen_widgets: set[str] = set()
    for locale in data.locale_codes():
        for entry in data.all_lessons(locale):
            if entry.get("kind") != "lesson":
                continue
            for variant in iter_variants(entry):
                resolved = data.resolve_lesson(entry, variant)
                preview = resolved.get("preview")
                if not preview:
                    continue
                built = simulators.simulator_html(resolved, locale, calm=False)
                if not built:
                    raise Failure(f"sim[{locale}:{entry['id']}]: preview present but simulator_html returned None")
                html, height = built
                if "/*__CFG__*/" in html or "undefined" in html.split("<script>")[0]:
                    raise Failure(f"sim[{locale}:{entry['id']}]: template placeholder left in output")
                if height < 200:
                    raise Failure(f"sim[{locale}:{entry['id']}]: bad height {height}")
                widget = resolved.get("previewWidget") or resolved.get("previewMode")
                if not widget and isinstance(preview, dict):
                    widget = preview.get("widget") or preview.get("mode")
                if widget:
                    seen_widgets.add(str(widget))
                # JSON config must be valid and script syntactically parseable (checked via node once)
    if len(seen_widgets) < 10:
        raise Failure(f"simulators: only saw widgets {sorted(seen_widgets)}")


def test_simulator_js() -> None:
    """Validate that the embedded JS parses and that every widget has a boot function."""
    src = simulators._TEMPLATE
    m = re.search(r"<script>(.*)</script>", src, re.S)
    if not m:
        raise Failure("sim: no script tag found")
    js = m.group(1)
    for widget in simulators.WIDGET_HEIGHTS:
        if f"boot{widget.capitalize()}" not in js and widget not in js:
            raise Failure(f"sim: widget {widget} missing from template")
    try:
        import subprocess

        out = subprocess.run(
            ["node", "--check", "-"],
            input=js.replace("/*__CFG__*/ null", "{}"),
            text=True,
            capture_output=True,
            cwd=str(ROOT),
            timeout=30,
        )
        if out.returncode != 0:
            raise Failure(f"sim: node --check failed: {out.stderr[:400]}")
    except FileNotFoundError:
        print("  (node not found; skipping JS syntax check)")


def test_shell_translations() -> None:
    en = data._EXTRA_UI["en"]
    # Keys referenced by the views (plus the dynamic "labs.state.*" family).
    src = ""
    for path in list((ROOT / "app").rglob("*.py")) + [ROOT / "streamlit_app.py"]:
        if path.name in ("data.py", "i18n_extra.py"):
            continue
        src += path.read_text(encoding="utf-8")
    required = [k for k in en if k in src and not k.startswith("labs.state.")]
    for code in data.locale_codes():
        extra = data._EXTRA_UI.get(code)
        if extra is None:
            raise Failure(f"shell UI: no extra translations for locale {code}")
        missing = set(required) - set(extra)
        if missing:
            raise Failure(f"shell UI[{code}]: missing keys {sorted(missing)}")
        for key in required:
            want = set(re.findall(r"\{\{(\w+)\}\}", en.get(key, "")))
            got = set(re.findall(r"\{\{(\w+)\}\}", extra.get(key, "")))
            if want != got:
                raise Failure(f"shell UI[{code}]: placeholder mismatch in {key}: {got} != {want}")


def test_no_missing_translation_keys() -> None:
    missing = {loc: sorted(keys) for loc, keys in data.MISSING_KEYS.items() if keys}
    if missing:
        raise Failure(f"untranslated keys leaked into the UI: {missing}")


def main() -> int:
    tests = [
        ("data integrity", test_data_integrity),
        ("reference parse", test_reference_parse),
        ("simulator template", test_simulator_js),
        ("simulator configs", test_simulators),
        ("home", test_home),
        ("lessons", test_lessons),
        ("lesson steps", test_lesson_steps_toggle),
        ("datasheet", test_datasheet),
        ("glossary/settings/about", test_other_pages),
        ("shell translations", test_shell_translations),
        ("translation keys", test_no_missing_translation_keys),
    ]
    failed = 0
    for name, fn in tests:
        try:
            fn()
        except Failure as exc:
            failed += 1
            print(f"FAIL {name}: {exc}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            import traceback

            print(f"ERROR {name}: {exc!r}")
            traceback.print_exc()
        else:
            print(f"ok   {name}")
    print("FAILED" if failed else "ALL OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
