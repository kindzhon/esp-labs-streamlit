"""Parser for Espressif's ESP32-S3 reference (``assets/reference/ESP32-S3_REFERENCE.md``).

The file merges four documents (board guide, module datasheet, chip datasheet, technical
reference manual). It is split into parts (H1), chapters (H2) and numbered sections (H3/H4)
so the reader can show one chapter at a time and citations can jump to the right chapter.
"""

from __future__ import annotations

import base64
import mimetypes
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

REFERENCE_DIR = Path(__file__).resolve().parent.parent / "assets" / "reference"
REFERENCE_FILE = REFERENCE_DIR / "ESP32-S3_REFERENCE.md"

_H1 = re.compile(r"^#\s+(.*\S)\s*$")
_H2 = re.compile(r"^##\s+(.*\S)\s*$")
_H3 = re.compile(r"^#{3,4}\s+(.*\S)\s*$")
_IMG_MD = re.compile(r"!\[([^\]]*)\]\((images/[^)\s]+)\)")
_IMG_HTML = re.compile(r'(<img[^>]+src=")(images/[^"]+)(")', re.I)


def _normalize_section(token: str, part: str) -> str:
    token = token.strip().strip(".,:;")
    if not token:
        return token
    if token[0].isdigit():
        if part.startswith("Part T"):
            return "T" + token
        if part.startswith("Part C"):
            return "C" + token
        if part.startswith("Part M"):
            return "M" + token
        if part.startswith("Part A"):
            return "A" + token
        return token
    return token


@lru_cache(maxsize=None)
def parsed() -> dict[str, Any]:
    text = REFERENCE_FILE.read_text(encoding="utf-8")
    lines = text.splitlines()
    chapters: list[dict[str, Any]] = []
    part = ""
    part_title = ""
    current: dict[str, Any] | None = None

    def flush() -> None:
        nonlocal current
        if current is not None:
            current["markdown"] = "\n".join(current["lines"]).strip()
            del current["lines"]
            chapters.append(current)
            current = None

    for line in lines:
        h1 = _H1.match(line)
        if h1 and line.startswith("# Part"):
            flush()
            part_title = h1.group(1)
            part = part_title
            continue
        h2 = _H2.match(line)
        if h2:
            flush()
            title = h2.group(1)
            if title.lower() == "contents":
                continue
            token = title.split(" ", 1)[0]
            cid = _normalize_section(token, part)
            current = {
                "id": cid,
                "title": title,
                "part": part,
                "part_title": part_title,
                "lines": [line],
                "sections": {},
            }
            current["sections"][cid] = title
            continue
        if current is None:
            continue
        h3 = _H3.match(line)
        if h3:
            title = h3.group(1)
            token = title.split(" ", 1)[0]
            if token and (token[0].isdigit() or re.match(r"^[A-Z]\d", token)):
                sid = _normalize_section(token, part)
                current["sections"][sid] = title
        current["lines"].append(line)
    flush()

    index: dict[str, int] = {}
    for i, ch in enumerate(chapters):
        for sid in ch["sections"]:
            index.setdefault(sid.upper(), i)
    return {"chapters": chapters, "index": index}


def chapters() -> list[dict[str, Any]]:
    return parsed()["chapters"]


def chapter_index_for_ref(ref: str | None) -> int | None:
    """Resolve a citation such as ``T26.2`` or ``C2.3.5`` to a chapter index."""
    if not ref:
        return None
    index = parsed()["index"]
    key = ref.strip().upper().rstrip(".,;")
    while key:
        if key in index:
            return index[key]
        if "." not in key:
            break
        key = key.rsplit(".", 1)[0]
    return None


def chapter_label(ch: dict[str, Any]) -> str:
    part = ch.get("part", "")
    short = part.replace("Part ", "").split(":", 1)[0].strip()
    return f"{short} · {ch['title']}" if short else ch["title"]


def _image_data_uri(rel: str) -> str | None:
    path = (REFERENCE_DIR / rel).resolve()
    try:
        path.relative_to(REFERENCE_DIR.resolve())
    except ValueError:
        return None
    if not path.exists():
        return None
    mime = mimetypes.guess_type(str(path))[0] or "image/png"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


@lru_cache(maxsize=32)
def chapter_markdown(idx: int) -> str:
    """Chapter markdown with its figures inlined as data URIs (works in st.markdown)."""
    ch = chapters()[idx]
    md = ch["markdown"]

    def repl_md(match: re.Match[str]) -> str:
        alt, rel = match.group(1), match.group(2)
        uri = _image_data_uri(rel)
        return f'<img alt="{alt}" src="{uri}" />' if uri else match.group(0)

    def repl_html(match: re.Match[str]) -> str:
        uri = _image_data_uri(match.group(2))
        return f"{match.group(1)}{uri}{match.group(3)}" if uri else match.group(0)

    md = _IMG_MD.sub(repl_md, md)
    md = _IMG_HTML.sub(repl_html, md)
    return md


def search(query: str, limit: int = 60) -> list[int]:
    q = query.strip().lower()
    if not q:
        return []
    hits: list[int] = []
    for i, ch in enumerate(chapters()):
        haystack = (ch["title"] + "\n" + ch["markdown"]).lower()
        if q in haystack:
            hits.append(i)
            if len(hits) >= limit:
                break
    return hits
