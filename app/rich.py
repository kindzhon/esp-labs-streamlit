"""Rich-text helpers for the limited inline markup used by lesson content.

Content strings may carry ``<b>``, ``<i>``, ``<code>`` and ``<span class="...">``.
"""

from __future__ import annotations

import html
import re

_TAG = re.compile(r"<[^>]+>")


def rich_to_text(value: str) -> str:
    return html.unescape(_TAG.sub("", value or ""))


def rich_to_md(value: str) -> str:
    """Convert the allowed inline HTML to Markdown for widgets that render Markdown."""
    s = value or ""
    s = re.sub(r"</?(b|strong)>", "**", s)
    s = re.sub(r"</?(i|em)>", "*", s)
    s = re.sub(r"<code>(.*?)</code>", r"`\1`", s, flags=re.S)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = _TAG.sub("", s)
    return html.unescape(s).strip()


def rich_html(value: str) -> str:
    """Trusted content HTML (already sanitised in the source project)."""
    return value or ""
