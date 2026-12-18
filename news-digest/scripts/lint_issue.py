"""Check an issue folder against the writing guide.

An issue is a folder named tech-news-YYYY-MM-DD. Up to 17 December 2026 it
held five Markdown files (see FILES). From 18 December 2026 (SINGLE_FROM) it
holds one short article, 01-core-article.md, written to be posted on social
media as it is. Usage:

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

# From the 18 December 2026 issue on (Phil, 16 Dec): every numbered story opens
# with a number in its first sentence and speaks to the reader straight away,
# and the issue ends with a call to action pointing to these two sites.
# The 16 December social media edition (folder tech-news-2026-12-16-sm) is the first to use them.
READER_RULES_FROM = "2026-12-16-"
CTA_SITES = ("themetaxperience.com", "polytechniccyber.institute")
CTA_FILES = ("article", "linkedin", "substack", "instagram")  # Reddit stays non-promotional
# From 18 December 2026 (Phil): one compiled article short enough for social
# media instead of numbered sections and five platform files, and one podcast.
SINGLE_FROM = "2026-12-18"
SOCIAL_MAX_CHARS = 3000  # LinkedIn's post limit; the part before "## Quick answers"
YOU = re.compile(r"\b(you|your|yours)\b", re.I)
# Answer, search and generative engines (AEO, SEO, GEO) quote short, dated,
# self-contained answers. Relative time words lose their meaning once quoted.
RELATIVE_TIME = re.compile(r"\b(yesterday|tomorrow|last week|this week|next week|last month|this month|recently)\b", re.I)
QA_LINE = re.compile(r"^\s*[-*]\s+\*\*[^*\n]+\?\*\*\s+\S", re.M)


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
        if any(site in url for site in CTA_SITES):
            continue  # the call to action repeats in every issue by design
        hits = [b for b in blocks if url in b]
        if hits and not any(re.search(r"\bupdate", b, re.I) for b in hits):
            errors.append(f"{FILES['article']}: {url} was already covered in {issue}; drop it or label the item as an update")
    return errors, warnings


def first_sentence(paragraph: str) -> str:
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", paragraph).replace("**", "")
    m = re.match(r"(.+?[.?:])(\s|$)", plain.strip(), re.S)
    return (m.group(1) if m else plain).strip()


def check_reader_rules(folder: Path, stories: bool = True) -> list[str]:
    """Story openings and the call to action (issues from READER_RULES_FROM)."""
    errors: list[str] = []
    art = folder / FILES["article"]
    if art.is_file() and stories:
        text = art.read_text(encoding="utf-8")
        for part in re.split(r"(?m)^(?=## )", text):
            m = re.match(r"## (\d+)\.\s+(.*)", part)
            if not m:
                continue
            paras = [p.strip() for p in re.split(r"\n\s*\n", part.split("\n", 1)[-1]) if p.strip()]
            if not paras:
                continue
            first = first_sentence(paras[0])
            label = f"{FILES['article']}: story {m.group(1)}"
            if not re.search(r"\d", first):
                errors.append(f"{label}: put a number in the first sentence (a count, amount, date or version)")
            if not YOU.search(paras[0]):
                errors.append(f"{label}: the opening paragraph must tell the reader how it affects them (use 'you')")
            if not re.search(r"(?im)^\s*(\*\*)?what (to|you can) do", part):
                errors.append(f"{label}: end with a 'What to do' line for readers who are concerned")
    if art.is_file():
        text = art.read_text(encoding="utf-8")
        qa = re.search(r"(?ms)^## Quick answers\s*\n(.*?)(?=^## |\Z)", text)
        n_qa = len(QA_LINE.findall(qa.group(1))) if qa else 0
        if not qa:
            errors.append(f"{FILES['article']}: missing a '## Quick answers' section (3 to 6 questions)")
        elif not 3 <= n_qa <= 6:
            errors.append(f"{FILES['article']}: Quick answers needs 3 to 6 items written as '- **Question?** Answer.', found {n_qa}")
    for key in CTA_FILES:
        path = folder / FILES[key]
        if path.is_file():
            body = path.read_text(encoding="utf-8")
            for site in CTA_SITES:
                if site not in body:
                    errors.append(f"{FILES[key]}: call to action must mention {site}")
    return errors


def issue_date(folder: Path) -> str:
    m = re.search(r"\d{4}-\d{2}-\d{2}(?:-[a-z]+)?", folder.name)
    return m.group() if m else ""


def is_single(folder: Path) -> bool:
    """True for issues written as one short social media article."""
    return issue_date(folder)[:10] >= SINGLE_FROM


def social_part(text: str) -> str:
    """The article without its title, Quick answers and sources: what gets posted."""
    body = text.split("\n", 1)[1] if text.startswith("# ") else text
    return re.split(r"(?m)^## (?:Quick answers|Sources)\s*$|^Sources:\s*$", body)[0].strip()


def check_single_article(folder: Path) -> list[str]:
    """One compiled article that can be posted on social media as it is."""
    errors: list[str] = []
    name = FILES["article"]
    art = folder / name
    if not art.is_file():
        return errors
    text = art.read_text(encoding="utf-8")
    if re.search(r"(?m)^## \d+\.", text):
        errors.append(f"{name}: write one compiled article; numbered '## N.' sections are no longer used")
    social = social_part(text)
    if len(social) > SOCIAL_MAX_CHARS:
        errors.append(f"{name}: the post (everything above Quick answers) is {len(social)} characters; cut it to {SOCIAL_MAX_CHARS} so it fits a LinkedIn post")
    lead = re.split(r"(?m)^## ", social)[0]
    paras = [p.strip() for p in re.split(r"\n\s*\n", lead) if p.strip()]
    if paras and not paras[0].startswith("**") and len(paras) > 1 and not re.search(r"[.?!:]$", paras[0]):
        paras = paras[1:]  # the dek line under the title
    if not paras:
        errors.append(f"{name}: missing the opening paragraph")
        return errors
    if not re.search(r"\d", first_sentence(paras[0])):
        errors.append(f"{name}: put a number in the first sentence (a count, amount, date or version)")
    if not YOU.search(paras[0]):
        errors.append(f"{name}: the opening paragraph must tell the reader how the news affects them (use 'you')")
    items = [p for p in paras[1:] if p.startswith("**")]
    if not 3 <= len(items) <= 7:
        errors.append(f"{name}: give 3 to 7 news items, each a short paragraph starting with a bold lead, found {len(items)}")
    for p in items:
        if not re.search(r"\d", first_sentence(p)):
            errors.append(f"{name}: news item '{first_sentence(p)[:50]}' needs a number in its first sentence")
    todo = re.search(r"(?ms)^## What to do now\s*\n(.*?)(?=^## |\Z)", social)
    n_todo = len(re.findall(r"(?m)^\s*[-*]\s+\S", todo.group(1))) if todo else 0
    if not 3 <= n_todo <= 6:
        errors.append(f"{name}: add a '## What to do now' list with 3 to 6 actions, found {n_todo}")
    for site in CTA_SITES:
        if site not in social:
            errors.append(f"{name}: the call to action above Quick answers must mention {site}")
    return errors


COVER_SIZES = {"instagram-cover.png": (1080, 1350), "linkedin-cover.png": (1200, 627)}


def check_covers(folder: Path) -> list[str]:
    """Every issue ships a news cover for Instagram and LinkedIn (Phil, 17 Dec 2026)."""
    errors: list[str] = []
    for name, size in COVER_SIZES.items():
        path = folder / "covers" / name
        if not path.is_file():
            errors.append(f"covers/{name}: missing; run scripts/make_cover.py on this issue")
            continue
        try:
            from PIL import Image
            with Image.open(path) as im:
                if im.size != size:
                    errors.append(f"covers/{name}: is {im.size[0]}x{im.size[1]}, must be {size[0]}x{size[1]}")
        except ImportError:
            pass
    return errors


def check_search_hints(folder: Path) -> list[str]:
    """Soft checks for search and answer engines: absolute dates, title and summary length."""
    warnings: list[str] = []
    art = folder / FILES["article"]
    if art.is_file():
        body = art.read_text(encoding="utf-8").split("## Sources")[0]
        for n, line in enumerate(body.splitlines(), 1):
            for hit in RELATIVE_TIME.findall(line):
                warnings.append(f"{FILES['article']}:{n}: '{hit}' goes stale when quoted; use a date")
    sub = folder / FILES["substack"]
    if sub.is_file():
        notes = sub.read_text(encoding="utf-8").split("\n---", 1)[0]
        t = re.search(r"(?im)^suggested title:\s*(.+)$", notes)
        d = re.search(r"(?im)^suggested subtitle:\s*(.+)$", notes)
        if t and len(t.group(1).strip()) > 70:
            warnings.append(f"{FILES['substack']}: suggested title is {len(t.group(1).strip())} characters; search results cut titles after about 60 to 70")
        if d and not 70 <= len(d.group(1).strip()) <= 170:
            warnings.append(f"{FILES['substack']}: suggested subtitle is {len(d.group(1).strip())} characters; it doubles as the search summary, aim for 120 to 160")
    return warnings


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
    single = is_single(folder)
    files = {"article": FILES["article"]} if single else FILES
    for fname in (FILES["article"], FILES["substack"]):
        if (folder / fname).is_file():
            errors += check_sources(fname, (folder / fname).read_text(encoding="utf-8"))
    date = issue_date(folder)
    art = folder / FILES["article"]
    if single:
        errors += check_single_article(folder)
        errors += check_reader_rules(folder, stories=False)
        errors += check_covers(folder)
        warnings += check_search_hints(folder)
    else:
        # From 15 December 2026 every issue must carry practical tips for readers.
        if date >= "2026-12-15" and art.is_file():
            if not re.search(r"^##\s+Tips", art.read_text(encoding="utf-8"), re.M | re.I):
                errors.append(f"{FILES['article']}: missing a '## Tips and tricks' section")
        if date >= READER_RULES_FROM:
            errors += check_reader_rules(folder)
            errors += check_covers(folder)
            warnings += check_search_hints(folder)
    e, w = check_repeats(folder)
    errors += e
    warnings += w
    if not re.fullmatch(r"tech-news-\d{4}-\d{2}-\d{2}(?:-[a-z]+)?", folder.name):
        errors.append(f"{folder.name}: folder must be named tech-news-YYYY-MM-DD, or tech-news-YYYY-MM-DD-name for an extra edition")
    for key, filename in files.items():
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
