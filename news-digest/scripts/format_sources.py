"""Move every source in an article to one alphabetical "## Sources" list at the end.

Usage: python scripts/format_sources.py issues/tech-news-2026-12-11 [more folders]

Applies to the core article and the Substack article. It removes each
"Sources:" block inside the article, merges the links, drops duplicates and
writes them, sorted A to Z by their text, as the last section. A closing
'---' note (such as "Draft for review") stays after the list.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ARTICLE_FILES = ("01-core-article.md", "03-substack-article.md")
SOURCES_LABEL = re.compile(r"^(?:#{2,3}\s*)?Sources:?\s*$", re.I)
ITEM = re.compile(r"^\s*[-*]\s+(.*\S)\s*$")
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


def sort_key(item: str) -> str:
    m = LINK.search(item)
    text = m.group(1) if m else item
    return re.sub(r"^[^A-Za-z0-9]+", "", text).casefold()


def url_of(item: str) -> str:
    m = LINK.search(item) or re.search(r"https?://\S+", item)
    if not m:
        return item.casefold()
    url = m.group(2) if m.re is LINK else m.group(0)
    return url.rstrip("/").split("#")[0]


def format_sources(text: str) -> str:
    lines = text.rstrip("\n").split("\n")
    # Keep a closing '---' note aside so the sources go above it.
    footer: list[str] = []
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].strip() == "---" and len(lines) - i <= 6:
            footer, lines = lines[i:], lines[:i]
            break
    items: list[str] = []
    body: list[str] = []
    in_sources = False
    for line in lines:
        if SOURCES_LABEL.match(line.strip()):
            in_sources = True
            continue
        if in_sources:
            m = ITEM.match(line)
            if m:
                items.append(m.group(1))
                continue
            if not line.strip():
                continue
            in_sources = False
        body.append(line)
    if not items:
        return text
    seen: set[str] = set()
    unique = []
    for item in items:
        key = url_of(item)
        if key not in seen:
            seen.add(key)
            unique.append(item)
    unique.sort(key=sort_key)
    out = "\n".join(body).rstrip()
    out = re.sub(r"\n{3,}", "\n\n", out)
    out += "\n\n## Sources\n\n" + "\n".join(f"- {i}" for i in unique) + "\n"
    if footer:
        out += "\n" + "\n".join(footer).rstrip() + "\n"
    return out.replace("with sources at the end of each section", "with all sources listed at the end")


def main(paths: list[str]) -> int:
    for p in paths:
        for name in ARTICLE_FILES:
            path = Path(p) / name
            if path.is_file():
                old = path.read_text(encoding="utf-8")
                new = format_sources(old)
                if new != old:
                    path.write_text(new, encoding="utf-8")
                    print(f"{path}: sources moved to the end, A to Z")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
