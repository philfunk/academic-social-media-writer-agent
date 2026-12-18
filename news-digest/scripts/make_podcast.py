"""Render an issue as podcast audio with Kokoro, an open-source voice model.

Usage: python scripts/make_podcast.py /mnt/project-files/tech-news-YYYY-MM-DD

Writes podcast/full.mp3, the whole issue as one episode, inside the issue
folder. Issues before 18 December 2026 also got podcast/story-N.mp3, one per
numbered story; single-article issues have one episode only. build_app.py then ships them with the
app, and the Listen buttons play them instead of the browser's own voice.

Voice: Kokoro-82M (github.com/hexgrad/kokoro, Apache-2.0), run through
kokoro-onnx (github.com/thewh1teagle/kokoro-onnx, MIT). Setup, once:

    pip install kokoro-onnx soundfile
    python scripts/get_kokoro.py          # model and voices, checked, into ~/kokoro
    export KOKORO_MODEL=~/kokoro/kokoro-q8.onnx KOKORO_VOICES=~/kokoro/voices.bin

(The kokoro-onnx release files kokoro-v1.0.onnx and voices-v1.0.bin work too.)

ffmpeg must be on PATH to turn the WAV output into MP3.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_app import AUDIO_DIR, load_issue  # noqa: E402

VOICE = os.environ.get("KOKORO_VOICE", "bf_emma")  # a British English voice
SPEED = float(os.environ.get("KOKORO_SPEED", "1.0"))


def episodes(folder: Path) -> dict[str, tuple[str, str]]:
    """name -> (title, spoken script)"""
    issue = load_issue(folder)
    eps = {"full": (issue["title"], issue["podcast"])}
    for st in issue["stories"]:
        eps[f"story-{st['n']}"] = (st["title"], st["script"])
    return eps


def render(text: str, out: Path, kokoro, title: str = "Tech brief") -> None:
    import numpy as np
    import soundfile as sf

    parts, rate = [], 24000
    for para in text.split("\n\n"):
        samples, rate = kokoro.create(para, voice=VOICE, speed=SPEED, lang="en-gb")
        parts.extend([samples, np.zeros(int(rate * 0.45), dtype=samples.dtype)])
    with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
        sf.write(wav.name, np.concatenate(parts), rate)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-ac", "1",
                        "-codec:a", "libmp3lame", "-b:a", "64k",
                        "-metadata", f"title={title}", "-metadata", "artist=Tech brief",
                        str(out)], check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("issue", help="issue folder, for example /mnt/project-files/tech-news-2026-12-14")
    ap.add_argument("--dry-run", action="store_true", help="print the scripts instead of rendering")
    args = ap.parse_args()
    folder = Path(args.issue)
    eps = episodes(folder)
    if args.dry_run:
        for name, (title, text) in eps.items():
            print(f"== {name}: {title} ({len(text.split())} words)\n{text}\n")
        return
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        sys.exit("kokoro-onnx is not installed. Run: pip install kokoro-onnx soundfile")
    model, voices = os.environ.get("KOKORO_MODEL"), os.environ.get("KOKORO_VOICES")
    if not (model and voices and Path(model).expanduser().is_file() and Path(voices).expanduser().is_file()):
        sys.exit("Set KOKORO_MODEL and KOKORO_VOICES to the downloaded model files. See the top of this script.")
    kokoro = Kokoro(os.path.expanduser(model), os.path.expanduser(voices))
    out_dir = folder / AUDIO_DIR
    out_dir.mkdir(exist_ok=True)
    for name, (title, text) in eps.items():
        render(text, out_dir / f"{name}.mp3", kokoro, title)
        print(f"Wrote {out_dir / (name + '.mp3')}")


if __name__ == "__main__":
    main()
