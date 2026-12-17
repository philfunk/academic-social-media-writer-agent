"""Draw the news cover images for an issue, with the institute logo.

Usage: python scripts/make_cover.py /mnt/project-files/tech-news-YYYY-MM-DD [--logo PATH]

Writes into the issue folder:
  covers/instagram-cover.png   1080 x 1350 (4:5, first carousel slide)
  covers/linkedin-cover.png    1200 x 627  (link and image post)

The headline is the issue title, the date and edition come from the folder
name, and the cover lists the first three story headings. Fonts: Inter (SIL
Open Font License); the logo defaults to /mnt/project-files/brand/pci-logo.png.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_app import load_issue  # noqa: E402

LOGO = Path("/mnt/project-files/brand/pci-logo.png")
FONT_DIRS = [Path("/usr/share/fonts/opentype/inter"), Path(__file__).resolve().parent.parent / "fonts"]
SIZES = {"instagram": (1080, 1350), "linkedin": (1200, 627)}
BG, INK, MUTED, PINK, GOLD = "#06222e", "#f2f8fa", "#9fc3cf", "#ff2e7e", "#d4af37"
EDITIONS = {"sm": "Social media edition"}


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    for d in FONT_DIRS:
        for name in (f"InterDisplay-{weight}.otf", f"Inter-{weight}.otf"):
            if (d / name).is_file():
                return ImageFont.truetype(str(d / name), size)
    return ImageFont.load_default(size)


def wrap(draw: ImageDraw.ImageDraw, text: str, f, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, weight, width, max_lines, start, smallest):
    size = start
    while size > smallest:
        f = font(weight, size)
        lines = wrap(draw, text, f, width)
        if len(lines) <= max_lines:
            return f, lines
        size -= 4
    f = font(weight, smallest)
    lines = wrap(draw, text, f, width)[:max_lines]
    return f, lines


def label(issue_id: str) -> str:
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})(?:-([a-z]+))?", issue_id)
    d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    s = f"{d.day} {d.strftime('%B %Y')}"
    return s + (f"  |  {EDITIONS.get(m.group(4), m.group(4))}" if m.group(4) else "")


def clean(title: str) -> str:
    t = re.sub(r"^Update:\s*", "", title).strip()
    return t[:1].upper() + t[1:]


def draw_cover(issue: dict, kind: str, logo: Image.Image) -> Image.Image:
    W, H = SIZES[kind]
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    pad = int(W * 0.07)
    # logo, top left
    lw = int(W * (0.36 if kind == "instagram" else 0.24))
    lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(lg, (pad - int(lw * 0.04), pad - int(lg.height * 0.12)), lg)
    y = pad + int(lg.height * 0.9)
    # kicker
    kf = font("SemiBold", 30 if kind == "instagram" else 22)
    d.rectangle([pad, y, pad + 56, y + 6], fill=PINK)
    y += 22
    d.text((pad, y), "TECH BRIEF  |  " + label(issue["id"]).upper(), font=kf, fill=GOLD)
    y += kf.size + (34 if kind == "instagram" else 18)
    # headline
    width = W - 2 * pad
    if kind == "instagram":
        hf, lines = fit(d, issue["title"], "Bold", width, 5, 88, 52)
    else:
        hf, lines = fit(d, issue["title"], "Bold", width, 3, 58, 34)
    for line in lines:
        d.text((pad, y), line, font=hf, fill=INK)
        y += int(hf.size * 1.12)
    # story list (Instagram has room for it)
    if kind == "instagram":
        y += 30
        sf = font("Medium", 34)
        for st in issue["stories"][:3]:
            sl = wrap(d, clean(st["title"]), sf, width - 46)[:2]
            if y + len(sl) * 44 > H - pad - 70:
                break
            d.ellipse([pad, y + 12, pad + 14, y + 26], fill=PINK)
            for line in sl:
                d.text((pad + 34, y), line, font=sf, fill=MUTED)
                y += 44
            y += 14
    # footer
    ff = font("Medium", 28 if kind == "instagram" else 20)
    fy = H - pad - ff.size + (10 if kind == "linkedin" else 0)
    d.line([pad, fy - 22, W - pad, fy - 22], fill="#1d4757", width=2)
    d.text((pad, fy), "polytechniccyber.institute", font=ff, fill=INK)
    t = "Plain-English security and tech news"
    d.text((W - pad - d.textlength(t, font=ff), fy), t, font=ff, fill=MUTED)
    return im


def make(folder: Path, logo_path: Path = LOGO) -> list[Path]:
    issue = load_issue(folder)
    logo = Image.open(logo_path).convert("RGBA")
    out = folder / "covers"
    out.mkdir(exist_ok=True)
    paths = []
    for kind in SIZES:
        p = out / f"{kind}-cover.png"
        draw_cover(issue, kind, logo).save(p, optimize=True)
        paths.append(p)
    return paths


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("issue")
    ap.add_argument("--logo", default=str(LOGO))
    a = ap.parse_args()
    for p in make(Path(a.issue), Path(a.logo)):
        print(f"Wrote {p}")


if __name__ == "__main__":
    main()
