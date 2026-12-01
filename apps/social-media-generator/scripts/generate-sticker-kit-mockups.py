#!/usr/bin/env python3
"""Generate sticker-scene-kit product mockups (Replicate FLUX.2 Pro).

Reuses PrintFeed's existing artwork in assets/ as style references and writes
results to assets/sticker-kit-mockups/. Same Replicate setup as
scripts/generate-images.py (REPLICATE_API_TOKEN in this app's .env).

Usage (from apps/social-media-generator):
    uv run python scripts/generate-sticker-kit-mockups.py            # all, skip existing
    uv run python scripts/generate-sticker-kit-mockups.py --force    # regenerate
    uv run python scripts/generate-sticker-kit-mockups.py flatlay    # one by name
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

APP = Path(__file__).resolve().parent.parent
load_dotenv(APP / ".env")

import replicate  # noqa: E402

REPO = APP.parent.parent
ASSETS = REPO / "assets"
OUT = ASSETS / "sticker-kit-mockups"

PRODUCT = (
    "Photorealistic premium product photograph of a 3D sticker scene kit for adults. "
    "PRODUCT (critical): the kit is a flat A5-size kraft-and-cream card sleeve containing "
    "(1) a printed backing card that shows an EMPTY illustrated stage - a room, shop front "
    "or street with no objects in it - and (2) three or four sheets of glossy kiss-cut "
    "stickers: many small die-cut pieces (furniture, plants, food, animals, small props), "
    "several printed on clear transparent film with a thin white border so they layer on "
    "top of each other, plus (3) a pair of slim metal craft tweezers. Building the kit "
    "means placing the stickers onto the backing card to create a miniature layered "
    "diorama-like scene with real depth from overlapping layers. "
    "The illustration style of the stage and every sticker must closely match the "
    "uploaded reference artwork: same painterly brushwork, colour palette and mood, "
    "adapted into clean, separable cut-out pieces with crisp silhouettes. "
    "Photography: warm natural daylight, shallow depth of field, tactile paper and "
    "film texture, realistic shadows, calm cozy mood, quiet premium craft-brand feel. "
    "NO text, NO letters, NO logos, NO brand names, NO price tags anywhere in the image; "
    "packaging is blank apart from artwork. No phones or screens."
)

MOCKUPS: dict[str, dict] = {
    "flatlay": {
        "refs": ["elena-hartwell/art03.png"],
        "aspect_ratio": "4:3",
        "scene": (
            "Scene: overhead flat-lay of the full kit unpacked on a pale linen tablecloth: "
            "the card sleeve, the empty backing card showing a sunlit windowsill room, three "
            "sticker sheets full of small pieces (a porcelain vase, pink peonies, a teacup, "
            "a saucer, old books, a lace curtain, a sleeping cat, a candle, a fruit bowl), "
            "and the tweezers laid diagonally. Neat, generous spacing."
        ),
    },
    "sheet-closeup": {
        "refs": ["marcus-wilder/art02.png"],
        "aspect_ratio": "4:5",
        "scene": (
            "Scene: close-up macro of a single glossy kiss-cut sticker sheet held slightly "
            "curved, one piece half-peeled with tweezers. Pieces: a blue-and-gold macaw, "
            "red heliconia flowers, monstera and palm leaves, vines, a small orchid, a tree "
            "frog, mossy branches - many on clear film with white borders. Shallow depth "
            "of field on the peeled piece, soft glints on the film."
        ),
    },
    "in-progress": {
        "refs": ["elena-hartwell/art03.png"],
        "aspect_ratio": "3:2",
        "scene": (
            "Scene: the kit half-built on a wooden cafe table next to a latte in a ceramic "
            "cup: the windowsill backing card with about half the stickers placed (vase "
            "and peonies standing, teacup in place, curtain layered in front), a single "
            "hand holding tweezers placing a small book sticker, open sticker sheets with "
            "some pieces already removed. Relaxed, absorbing, evening-calm atmosphere."
        ),
    },
    "wall-frame": {
        "refs": ["elena-hartwell/art02.png"],
        "aspect_ratio": "4:5",
        "scene": (
            "Scene: the finished premium A3 edition of the kit, a completed layered sticker "
            "scene of a hillside harbour village at sunset - terracotta houses, boats, "
            "harbour wall, cypress trees, washing lines, a cafe terrace - mounted in a "
            "slim oak frame with a deep box mount so the layered stickers show subtle "
            "depth and shadow, hanging on a warm white wall above a sideboard with a plant."
        ),
    },
}


def main(argv: list[str]) -> int:
    force = "--force" in argv
    names = [a for a in argv if not a.startswith("--")] or list(MOCKUPS)
    OUT.mkdir(parents=True, exist_ok=True)

    for name in names:
        spec = MOCKUPS[name]
        out_path = OUT / f"{name}.webp"
        if out_path.exists() and not force:
            print(f"SKIP (exists): {out_path.relative_to(REPO)}")
            continue
        print(f"Generating: {name} ...", flush=True)
        files = [open(ASSETS / r, "rb") for r in spec["refs"]]
        try:
            output = replicate.run(
                "black-forest-labs/flux-2-pro",
                input={
                    "prompt": f"{PRODUCT}\n\n{spec['scene']}",
                    "resolution": "1 MP",
                    "aspect_ratio": spec["aspect_ratio"],
                    "input_images": files,
                    "output_format": "webp",
                    "output_quality": 90,
                    "safety_tolerance": 2,
                    "prompt_upsampling": False,
                },
            )
        finally:
            for f in files:
                f.close()
        out_path.write_bytes(output.read())
        print(f"  -> {out_path.relative_to(REPO)}  ({out_path.stat().st_size / 1024:.0f} KB)", flush=True)

    print("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
