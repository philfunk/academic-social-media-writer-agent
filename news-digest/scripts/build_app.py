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
SCHEDULE = {"days": [1, 3, 5], "hour_utc": 6, "minute_utc": 46}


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
    }


def build(issues_dir: Path, out: Path) -> list[dict]:
    folders = sorted((p for p in issues_dir.glob("tech-news-*") if p.is_dir()), reverse=True)
    issues = [load_issue(f) for f in folders]
    template = (ROOT / "app" / "template.html").read_text(encoding="utf-8")
    payload = json.dumps({"issues": issues, "schedule": SCHEDULE}, ensure_ascii=False)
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
