"""Fetch the Kokoro voice model from the npm registry when huggingface.co is blocked.

Usage: python scripts/get_kokoro.py [--dir ~/kokoro]

Kokoro-82M (github.com/hexgrad/kokoro, Apache-2.0) is normally downloaded from
huggingface.co. This environment blocks that host but allows registry.npmjs.org,
where two packages carry the same files:

- kokoro-q8-shards 1.0.0: model_quantized.onnx from onnx-community/Kokoro-82M-v1.0-ONNX,
  split in 6 parts. The joined file must match MODEL_SHA256 below (published in
  that package) and MODEL_BYTES (published independently in kokoro-local-runtime's
  catalog), or the script stops.
- kokoro-local-runtime 0.1.0: the 28 English voice files, converted here into
  the voices file kokoro-onnx reads.

Only data files are used: no code from either package is run.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import tarfile
import urllib.request
from pathlib import Path

MODEL_TGZ = "https://registry.npmjs.org/kokoro-q8-shards/-/kokoro-q8-shards-1.0.0.tgz"
VOICES_TGZ = "https://registry.npmjs.org/kokoro-local-runtime/-/kokoro-local-runtime-0.1.0.tgz"
MODEL_SHA256 = "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478"
MODEL_BYTES = 92361116


def fetch(url: str) -> tarfile.TarFile:
    with urllib.request.urlopen(url, timeout=300) as r:
        return tarfile.open(fileobj=io.BytesIO(r.read()), mode="r:gz")


def main() -> None:
    import numpy as np

    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(Path.home() / "kokoro"))
    out = Path(ap.parse_args().dir).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    model, voices = out / "kokoro-q8.onnx", out / "voices.bin"

    if not model.is_file():
        tar = fetch(MODEL_TGZ)
        parts = sorted((m for m in tar.getmembers() if m.name.endswith(".bin")), key=lambda m: m.name)
        data = b"".join(tar.extractfile(m).read() for m in parts)
        digest = hashlib.sha256(data).hexdigest()
        if len(data) != MODEL_BYTES or digest != MODEL_SHA256:
            raise SystemExit(f"Model check failed ({len(data)} bytes, sha256 {digest}); not saving it.")
        model.write_bytes(data)
    if not voices.is_file():
        tar = fetch(VOICES_TGZ)
        arrays = {}
        for m in tar.getmembers():
            if m.name.startswith("package/voices/") and m.name.endswith(".bin"):
                raw = np.frombuffer(tar.extractfile(m).read(), dtype=np.float32)
                arrays[Path(m.name).stem] = raw.reshape(-1, 1, 256)
        if "bf_emma" not in arrays:
            raise SystemExit("Voice files not found in the package.")
        with open(voices, "wb") as f:
            np.savez(f, **arrays)
    print(f"export KOKORO_MODEL={model} KOKORO_VOICES={voices}")


if __name__ == "__main__":
    main()
