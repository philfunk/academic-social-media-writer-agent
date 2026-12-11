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
from pathlib import Path

from lint_issue import FILES, lint_folder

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
}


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


def news_post(issue_id: str, title: str, article: str, summary: str = "") -> dict:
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
    insert = (
        "INSERT INTO public.posts (slug, title, excerpt, body, published_at, minutes_to_read) VALUES ("
        f"{sql_literal(slug)}, {sql_literal(title)}, {sql_literal(excerpt)}, {sql_literal(body)}, now(), {minutes}"
        ") ON CONFLICT (slug) DO NOTHING RETURNING slug, published_at;"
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
    return {
        "id": folder.name.removeprefix("tech-news-"),
        "title": article["heading"],
        "dek": dek,
        "article": article_body,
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
                          suggested(substack["notes"], "subtitle")),
    }


def build(issues_dir: Path, out: Path) -> list[dict]:
    folders = sorted((p for p in issues_dir.glob("tech-news-*") if p.is_dir()), reverse=True)
    issues = [load_issue(f) for f in folders]
    template = (ROOT / "app" / "template.html").read_text(encoding="utf-8")
    payload = json.dumps({"issues": issues, "schedule": SCHEDULE, "site": SITE}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/")  # keep the JSON from closing the script tag
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("__DATA__", payload), encoding="utf-8")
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
