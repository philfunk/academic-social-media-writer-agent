"""Build the Tech Brief app: one self-contained HTML file with every issue inside.

Usage: python scripts/build_app.py [--issues issues] [--out app/index.html]

Reads every issues/tech-news-YYYY-MM-DD folder, splits each Markdown file into
the poster's notes and the paste-ready text, runs the style check, and writes
the data into app/template.html.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from lint_issue import FILES, is_single, lint_folder, social_part

ROOT = Path(__file__).resolve().parent.parent
SCHEDULE = {"days": [1, 3, 5], "hour": 6, "minute": 46, "tz": "Europe/Luxembourg"}

# The institute website (polytechniccyber.institute) is a Lovable project whose
# News page lists rows of public.posts. A post body is plain text, one paragraph
# per blank-line-separated block, shown at /blog/<slug>.
SITE = {
    "name": "Polytechnic Cyber Institute",
    "project_id": "ead7bfe2-2a31-428d-9bce-444afb18f6ea",
    "post_url": "https://polytechniccyber.institute/blog/",
    "news_url": "https://polytechniccyber.institute/news",
    # The public Tech brief app. Share links point here until an issue is on the site.
    "app_url": "https://claude.ai/artifact/XHasVY4NeRA8x8Acev6EpS",
}

# Pre-rendered podcast audio lives next to each issue as podcast/full.mp3 (and,
# for issues before 18 December 2026, podcast/story-N.mp3; see make_podcast.py). Without it the app reads aloud
# with the browser's own speech engine.
AUDIO_DIR = "podcast"


def to_plain_paragraphs(markdown: str) -> list[str]:
    """Turn Markdown into the plain paragraphs the institute site renders."""
    paras: list[str] = []
    current: list[str] = []

    def flush() -> None:
        if current:
            paras.append(" ".join(current))
            current.clear()

    for raw in markdown.splitlines():
        line = raw.strip()
        if not line or re.fullmatch(r"-{3,}", line):
            flush()
            continue
        heading = re.match(r"^#{1,6}\s+(.*)", line)
        item = re.match(r"^(?:[-*]|\d+\.)\s+(.*)", line)
        if heading or item:
            flush()
            paras.append((heading or item).group(1))
            continue
        current.append(line)
    flush()

    def clean(text: str) -> str:
        text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1 (\2)", text)
        text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
        text = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"\1", text)
        return text.replace("`", "").strip()

    return [p for p in (clean(x) for x in paras) if p]


def spoken(markdown: str) -> str:
    """Turn Markdown into text a voice can read: no links, URLs, or source lists."""
    keep: list[str] = []
    for line in markdown.splitlines():
        if re.match(r"^\s*(\*\*)?sources?:", line, re.I):
            continue
        keep.append(line)
    text = "\n".join(keep)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1", text)
    text = re.sub(r"\(?https?://\S+\)?", "", text)
    paras = []
    for p in to_plain_paragraphs(text):
        p = re.sub(r"\s+", " ", p).strip()
        if p and not re.search(r"[.?:;]$", p):
            p += "."
        if p:
            paras.append(p)
    return "\n\n".join(paras)


def first_sentence(markdown: str, limit: int = 220) -> str:
    for para in to_plain_paragraphs(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", markdown)):
        if para.lower().startswith("sources"):
            continue
        m = re.match(r"(.+?[.?])(\s|$)", para)
        text = (m.group(1) if m else para).strip()
        if len(text) > limit:
            text = text[:limit].rsplit(" ", 1)[0] + "..."
        return text
    return ""


def split_stories(article: str) -> list[dict]:
    """Every numbered "## N. Title" section is one news story."""
    stories: list[dict] = []
    parts = re.split(r"(?m)^(?=## )", article)
    for part in parts:
        m = re.match(r"## (\d+)\.\s+(.*)", part)
        if not m:
            continue
        body = part.split("\n", 1)[1] if "\n" in part else ""
        title = m.group(2).strip()
        stories.append({
            "n": int(m.group(1)),
            "title": title,
            "summary": first_sentence(body),
            "script": spoken(f"Story {m.group(1)}. {title}.\n\n{body}"),
        })
    return stories


def highlights(article: str) -> list[str]:
    """The bold leads of a single-article issue, used on the cover."""
    lead = re.split(r"(?m)^## ", article)[0]
    out = []
    for m in re.finditer(r"(?m)^\*\*(.+?)\*\*", lead):
        out.append(m.group(1).strip().rstrip(".:"))
    return out


def full_script(title: str, dek: str, article: str) -> str:
    """The whole issue as one episode, without the source list."""
    body = re.split(r"(?m)^## Sources\s*$", article)[0]
    intro = f"Tech brief. {title}." + (f"\n\n{dek}" if dek else "")
    return intro + "\n\n" + spoken(body)


def find_audio(folder: Path, issue_id: str, stories: list[dict]) -> dict:
    audio: dict = {"full": "", "stories": {}}
    base = folder / AUDIO_DIR
    if (base / "full.mp3").is_file():
        audio["full"] = f"audio/{issue_id}/full.mp3"
    for st in stories:
        if (base / f"story-{st['n']}.mp3").is_file():
            audio["stories"][str(st["n"])] = f"audio/{issue_id}/story-{st['n']}.mp3"
    return audio


COVER_DIR = "covers"
COVERS = ("instagram", "linkedin")


def find_covers(folder: Path, issue_id: str) -> dict:
    return {k: f"covers/{issue_id}/{k}-cover.png" for k in COVERS
            if (folder / COVER_DIR / f"{k}-cover.png").is_file()}


def slugify(text: str, limit: int = 70) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if len(slug) <= limit:
        return slug
    return slug[: limit + 1].rsplit("-", 1)[0]


def sql_literal(value: str) -> str:
    """Quote text for PostgreSQL with a dollar-quote tag that cannot occur in it."""
    n = 0
    while f"$pci{n}$" in value:
        n += 1
    return f"$pci{n}${value}$pci{n}$"


def strip_draft_footer(markdown: str) -> str:
    """Drop a closing '---' block that is an internal note, such as 'Draft for review'."""
    head, sep, tail = markdown.rstrip().rpartition("\n---\n")
    if sep and re.search(r"\bdraft\b|\bfor review\b", tail, re.I) and len(tail) < 400:
        return head
    return markdown


def news_post(issue_id: str, title: str, article: str, summary: str = "", podcast_url: str = "") -> dict:
    """Everything needed to publish an issue to the institute News page."""
    paras = to_plain_paragraphs(strip_draft_footer(article))
    excerpt = summary or next((p for p in paras if len(p) >= 80), paras[0] if paras else title)
    if len(excerpt) > 280:
        cut = excerpt[:280]
        excerpt = cut[: cut.rfind(". ") + 1] if ". " in cut else cut.rsplit(" ", 1)[0] + "..."
    body = "\n\n".join(paras)
    words = len(body.split())
    slug = f"tech-brief-{issue_id}-{slugify(title, 60)}"
    minutes = max(1, round(words / 230))
    # podcast_url makes the site show "Listen to the podcast" under the headline.
    cols, vals = "slug, title, excerpt, body, published_at, minutes_to_read", (
        f"{sql_literal(slug)}, {sql_literal(title)}, {sql_literal(excerpt)}, {sql_literal(body)}, now(), {minutes}")
    if podcast_url:
        cols, vals = cols + ", podcast_url", vals + f", {sql_literal(podcast_url)}"
    insert = (
        f"INSERT INTO public.posts ({cols}) VALUES ({vals})"
        " ON CONFLICT (slug) DO NOTHING RETURNING slug, published_at;"
    )
    check = f"SELECT slug, published_at FROM public.posts WHERE slug = {sql_literal(slug)};"
    return {
        "slug": slug,
        "title": title,
        "excerpt": excerpt,
        "words": words,
        "minutes": minutes,
        "url": SITE["post_url"] + slug,
        "insert_sql": insert,
        "check_sql": check,
    }


def split_doc(text: str) -> dict:
    """Split '# Heading\\n notes \\n---\\n body' into heading, notes and body."""
    text = text.replace("\r\n", "\n").strip()
    heading = ""
    if text.startswith("# "):
        heading, _, text = text.partition("\n")
        heading = heading[2:].strip()
    notes, body = "", text.strip()
    parts = re.split(r"\n-{3,}\n", "\n" + text, maxsplit=1)
    if len(parts) == 2 and len(parts[0].strip()) < 800:
        notes, body = parts[0].strip(), parts[1].strip()
    return {"heading": heading, "notes": notes, "body": body}


def suggested(notes: str, label: str) -> str:
    m = re.search(rf"^Suggested {label}:\s*(.+)$", notes, re.M | re.I)
    return m.group(1).strip() if m else ""


def parse_instagram(text: str) -> dict:
    doc = split_doc(text)
    raw = doc["body"] if doc["notes"] else text
    slides = []
    for m in re.finditer(r"^\*\*Slide\s+(\d+)[^*]*\*\*\s*\n(.*?)(?=^\*\*Slide|^## |\Z)", raw, re.M | re.S):
        lines = [ln.strip() for ln in m.group(2).strip().splitlines() if ln.strip()]
        if lines:
            slides.append({"title": lines[0], "body": "\n".join(lines[1:])})
    cap = re.search(r"^## Caption\s*\n(.*)", raw, re.M | re.S)
    head = re.split(r"^## ", raw, maxsplit=1, flags=re.M)[0]
    notes = re.sub(r"^# .*\n", "", head).strip()
    return {"notes": notes, "slides": slides, "caption": cap.group(1).strip() if cap else "", "raw": text}


def parse_reddit(text: str) -> dict:
    doc = split_doc(text)
    chunks = re.split(r"\n-{3,}\n", "\n" + doc["body"])
    versions = []
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        label = ""
        if chunk.startswith("## "):
            label, _, chunk = chunk.partition("\n")
            label = label[3:].strip()
        title = ""
        m = re.search(r"^\*\*Title:\*\*\s*(.+)$", chunk, re.M)
        if m:
            title = m.group(1).strip()
            chunk = (chunk[: m.start()] + chunk[m.end():]).strip()
        sub = re.search(r"r/\w+", label)
        versions.append({"label": label, "subreddit": sub.group() if sub else "", "title": title, "body": chunk})
    return {"notes": doc["notes"], "versions": versions, "raw": text}


def load_issue(folder: Path) -> dict:
    def read(key: str) -> str:
        path = folder / FILES[key]
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    article = split_doc(read("article"))
    lines = article["body"].splitlines()
    dek = lines[0].strip() if lines and not lines[0].startswith("#") else ""
    article_body = "\n".join(lines[1:]).strip() if dek else article["body"]
    substack = split_doc(read("substack"))
    linkedin = split_doc(read("linkedin"))
    errors, warnings = lint_folder(folder)
    issue_id = folder.name.removeprefix("tech-news-")
    single = is_single(folder)
    stories = [] if single else split_stories(article_body)
    return {
        "id": issue_id,
        "format": "single" if single else "platforms",
        "highlights": highlights(article_body) if single else [s["title"] for s in stories],
        "social": social_part(article_body) if single else "",
        "title": article["heading"],
        "dek": dek,
        "article": article_body,
        "stories": stories,
        "podcast": full_script(article["heading"], dek, article_body),
        "audio": find_audio(folder, issue_id, stories),
        "covers": find_covers(folder, issue_id),
        "linkedin": {"notes": linkedin["notes"], "body": linkedin["body"]},
        "substack": {
            "notes": substack["notes"],
            "title": suggested(substack["notes"], "title"),
            "subtitle": suggested(substack["notes"], "subtitle"),
            "subject": suggested(substack["notes"], "email subject line"),
            "body": substack["body"],
        },
        "instagram": parse_instagram(read("instagram")),
        "reddit": parse_reddit(read("reddit")),
        "check": {"errors": errors, "warnings": warnings},
        "news": news_post(folder.name.removeprefix("tech-news-"), article["heading"], article_body,
                          suggested(substack["notes"], "subtitle"),
                          f'{SITE["app_url"]}#d-{folder.name.removeprefix("tech-news-")}-article-podcast'
                          if (folder / "podcast" / "full.mp3").exists() else ""),
    }


def build(issues_dir: Path, out: Path) -> list[dict]:
    folders = sorted((p for p in issues_dir.glob("tech-news-*") if p.is_dir()), reverse=True)
    issues = [load_issue(f) for f in folders]
    template = (ROOT / "app" / "template.html").read_text(encoding="utf-8")
    payload = json.dumps({"issues": issues, "schedule": SCHEDULE, "site": SITE}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/")  # keep the JSON from closing the script tag
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("__DATA__", payload), encoding="utf-8")
    for folder in folders:  # ship cover images beside the page
        src = folder / COVER_DIR
        if src.is_dir():
            dest = out.parent / "covers" / folder.name.removeprefix("tech-news-")
            dest.mkdir(parents=True, exist_ok=True)
            for png in src.glob("*-cover.png"):
                shutil.copy2(png, dest / png.name)
    for folder in folders:  # ship any pre-rendered audio beside the page
        src = folder / AUDIO_DIR
        if src.is_dir():
            dest = out.parent / "audio" / folder.name.removeprefix("tech-news-")
            dest.mkdir(parents=True, exist_ok=True)
            for mp3 in src.glob("*.mp3"):
                shutil.copy2(mp3, dest / mp3.name)
    return issues


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--issues", default=str(ROOT / "issues"))
    ap.add_argument("--out", default=str(ROOT / "app" / "index.html"))
    args = ap.parse_args()
    issues = build(Path(args.issues), Path(args.out))
    print(f"Built {args.out} with {len(issues)} issue(s)")


if __name__ == "__main__":
    main()
