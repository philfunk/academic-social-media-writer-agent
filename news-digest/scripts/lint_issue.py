"""Check an issue folder against the writing guide.

An issue is a folder named tech-news-YYYY-MM-DD holding five Markdown files
(see FILES). Usage:

    python scripts/lint_issue.py issues/tech-news-2026-12-11 [more folders]

Exits with status 1 if any error is found. Warnings do not fail the run.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

FILES = {
    "article": "01-core-article.md",
    "linkedin": "02-linkedin-post.md",
    "substack": "03-substack-article.md",
    "instagram": "04-instagram.md",
    "reddit": "05-reddit-post.md",
}

BANNED_PHRASES = [
    "delve", "intricate", "nuance", "realm", "moreover", "furthermore",
    "catalyst", "comprehensive", "crucial", "vital", "ever-evolving", "tapestry",
    "unlock", "unleash", "revolutionize", "revolutionise", "game-changer",
    "game changer", "unparalleled", "leverage", "harness", "robust",
    "seamless", "cutting-edge", "navigate the", "in today's", "fast-paced",
    "it is important to note", "it's worth noting", "stay tuned", "let's dive",
    "buckle up", "in conclusion", "at the end of the day", "paradigm", "synergy",
    "testament", "game-changing", "groundbreaking",
]

# Emoji, pictographs, dingbats, arrows, check marks, variation selectors, zero-width chars.
SYMBOLS = re.compile(
    "["
    "\U0001F000-\U0001FAFF"
    "\U00002190-\U000021FF"
    "\U00002300-\U000023FF"
    "\U000025A0-\U000027BF"
    "\U00002B00-\U00002BFF"
    "️​‌‍⁠"
    "]"
)
DASHES = re.compile("[–—]")
HASHTAG = re.compile(r"(?<![\w&/#])#[A-Za-z]\w*")
URL = re.compile(r"https?://\S+")
INLINE_BOLD = re.compile(r"\*\*[^*\n]+\*\*")


def check_text(name: str, text: str) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for one file's text."""
    errors: list[str] = []
    warnings: list[str] = []
    for n, line in enumerate(text.splitlines(), 1):
        where = f"{name}:{n}"
        bare = URL.sub("", line)
        if m := SYMBOLS.search(bare):
            errors.append(f"{where}: emoji or decorative symbol {m.group()!r}")
        if DASHES.search(bare):
            errors.append(f"{where}: em or en dash, use a comma, full stop or brackets")
        if "!" in bare:
            errors.append(f"{where}: exclamation mark")
        if "  " in line.rstrip():
            warnings.append(f"{where}: double space")
        lower = bare.lower()
        for phrase in BANNED_PHRASES:
            if re.search(r"(?<![\w-])" + re.escape(phrase) + r"(?![\w-])", lower):
                errors.append(f"{where}: banned phrase {phrase!r}")
        tags = HASHTAG.findall(bare)
        if tags and not line.lstrip().startswith("#" + tags[0][1:]):
            warnings.append(f"{where}: hashtag inside a sentence")
        if len(tags) > 5:
            errors.append(f"{where}: {len(tags)} hashtags, keep it to 5 or fewer")
        for bold in INLINE_BOLD.findall(line):
            stripped = re.sub(r"^([-*]|\d+\.)\s+", "", line.strip())
            # Bold used as a lead-in label ("**Slide 2**", "**Title:**", "- **Nvidia.** ...")
            # is fine; bold in the middle of a sentence is not.
            if not stripped.startswith(bold):
                warnings.append(f"{where}: bold emphasis inside a sentence")
    return errors, warnings


LINK = re.compile(r"https?://[^\s)\]>\"']+")


def article_links(folder: Path) -> set[str]:
    path = folder / FILES["article"]
    if not path.is_file():
        return set()
    return {u.rstrip(".,;:").split("#")[0].rstrip("/") for u in LINK.findall(path.read_text(encoding="utf-8"))}


def check_repeats(folder: Path) -> tuple[list[str], list[str]]:
    """Catch the same information twice: inside this issue and against earlier issues.

    A source link that an earlier issue already used is an error, unless the
    paragraph or list item that cites it again says it is an update.
    """
    errors: list[str] = []
    warnings: list[str] = []
    path = folder / FILES["article"]
    if not path.is_file():
        return errors, warnings
    text = path.read_text(encoding="utf-8")
    earlier: dict[str, str] = {}
    for other in sorted(folder.parent.glob("tech-news-*")):
        if other.is_dir() and other.name < folder.name:
            for url in article_links(other):
                earlier.setdefault(url, other.name)
    blocks = re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.)\s)", text)
    seen_heads: dict[str, int] = {}
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^#{2,3}\s+(?:\d+\.\s*)?(.*)", line)
        if m:
            key = re.sub(r"[^a-z0-9]+", " ", m.group(1).lower()).strip()
            if key in seen_heads:
                errors.append(f"{FILES['article']}:{n}: heading repeats line {seen_heads[key]}")
            seen_heads.setdefault(key, n)
    for url, issue in sorted(earlier.items()):
        hits = [b for b in blocks if url in b]
        if hits and not any(re.search(r"\bupdate", b, re.I) for b in hits):
            errors.append(f"{FILES['article']}: {url} was already covered in {issue}; drop it or label the item as an update")
    return errors, warnings


def check_sources(name: str, text: str) -> list[str]:
    """Sources must sit in one '## Sources' list at the end, sorted A to Z."""
    errors: list[str] = []
    lines = text.rstrip().splitlines()
    labels = [i for i, ln in enumerate(lines) if re.match(r"^(?:#{2,3}\s*)?Sources:?\s*$", ln.strip(), re.I)]
    if not labels:
        return [f"{name}: no '## Sources' section at the end"]
    if len(labels) > 1:
        errors.append(f"{name}: sources are split over {len(labels)} lists; run scripts/format_sources.py")
    start = labels[-1]
    if any(re.match(r"^#{1,3}\s", ln) for ln in lines[start + 1:]):
        errors.append(f"{name}: the Sources section must be the last section")
    items = [ln.strip()[2:] for ln in lines[start + 1:] if re.match(r"^\s*[-*]\s", ln)]
    keys = [re.sub(r"^[^A-Za-z0-9]+", "", (re.search(r"\[([^\]]+)\]", i) or re.match(r"(.*)", i)).group(1)).casefold() for i in items]
    if keys != sorted(keys):
        errors.append(f"{name}: sources are not in alphabetical order; run scripts/format_sources.py")
    return errors


def lint_folder(folder: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for fname in (FILES["article"], FILES["substack"]):
        if (folder / fname).is_file():
            errors += check_sources(fname, (folder / fname).read_text(encoding="utf-8"))
    # From 15 December 2026 every issue must carry practical tips for readers.
    m = re.search(r"\d{4}-\d{2}-\d{2}", folder.name)
    art = folder / FILES["article"]
    if m and m.group() >= "2026-12-15" and art.is_file():
        if not re.search(r"^##\s+Tips", art.read_text(encoding="utf-8"), re.M | re.I):
            errors.append(f"{FILES['article']}: missing a '## Tips and tricks' section")
    e, w = check_repeats(folder)
    errors += e
    warnings += w
    if not re.fullmatch(r"tech-news-\d{4}-\d{2}-\d{2}", folder.name):
        errors.append(f"{folder.name}: folder must be named tech-news-YYYY-MM-DD")
    for key, filename in FILES.items():
        path = folder / filename
        if not path.is_file():
            errors.append(f"missing {filename}")
            continue
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            errors.append(f"{filename}: empty")
            continue
        e, w = check_text(filename, text)
        errors += e
        warnings += w
    return errors, warnings


def main(paths: list[str]) -> int:
    failed = False
    for p in paths:
        errors, warnings = lint_folder(Path(p))
        status = "clean" if not errors else f"{len(errors)} error(s)"
        print(f"{p}: {status}, {len(warnings)} warning(s)")
        for msg in errors:
            print(f"  error   {msg}")
        for msg in warnings:
            print(f"  warning {msg}")
        failed = failed or bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
