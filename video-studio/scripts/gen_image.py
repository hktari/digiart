"""Generate or edit one still on Replicate (default google/nano-banana-2.1) and log it.

Reads REPLICATE_API_TOKEN from apps/social-media-generator/.env (the project's
existing Replicate setup). Every run is appended to <out dir>/../gen-log.jsonl so
spend can be reported per episode.

    uv run --with replicate --with python-dotenv python video-studio/scripts/gen_image.py \
        --prompt-file plates/village-v1.prompt.txt --ref refs/ref01.png --ref refs/ref07.png \
        --out plates/village-v1.png
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / "apps/social-media-generator/.env")

import replicate  # noqa: E402  (needs the token loaded first)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--prompt-file", required=True, type=Path)
    p.add_argument("--ref", action="append", default=[], type=Path, help="reference / edit-source image (repeatable, order matters)")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--model", default="google/nano-banana-2.1")
    p.add_argument("--aspect", default="9:16")
    p.add_argument("--resolution", default="2K")
    a = p.parse_args()

    prompt = a.prompt_file.read_text().strip()
    files = [open(r, "rb") for r in a.ref]
    inp = {"prompt": prompt, "aspect_ratio": a.aspect, "resolution": a.resolution, "output_format": "png"}
    if files:
        inp["image_input"] = files
    t0 = time.time()
    pred = replicate.predictions.create(model=a.model, input=inp)
    pred.wait()
    for f in files:
        f.close()
    if pred.status != "succeeded":
        print(f"FAILED {pred.id}: {pred.error}")
        return 1
    out = pred.output[0] if isinstance(pred.output, list) else pred.output
    import urllib.request

    a.out.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(out, a.out)
    log = a.out.parent.parent / "gen-log.jsonl"
    with log.open("a") as fh:
        fh.write(json.dumps({
            "t": time.strftime("%Y-%m-%d %H:%M:%S"), "id": pred.id, "model": a.model,
            "out": str(a.out.relative_to(log.parent)), "refs": [r.name for r in a.ref],
            "resolution": a.resolution, "wall_s": round(time.time() - t0, 1),
            "prompt_file": str(a.prompt_file.name),
        }) + "\n")
    print(f"{pred.id} -> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
