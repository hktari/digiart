"""Render the channel's fixed graphics from the brand palette.

Outputs to brand/mascot/graphics/:
  endcard.png / endcard.mp4   4 s outro, 1080x1920, with chime + ambience: Tac's glyph and a doctrine
                              line (DEFAULT_LINE). No logo (pass logo=True to endcard_frame for one).
  intro.mp4                   2.2 s opener: heart-light blooms on the chime
  safe-zones.png              TikTok UI overlay on the rooftop keyframe, for layout checks
  palette.png                 swatches

Every episode ends on an end card with its own doctrine line:

  ... python video-studio/scripts/make_cards.py endcard --line "What is received with gratitude grows." \\
      --out ep01-endcard.mp4

Needs ffmpeg on PATH and the sound kit (run make_sounds.py first).
Run from the repo root:  uv run --with pillow --with numpy python video-studio/scripts/make_cards.py
"""

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BRAND = Path(__file__).resolve().parents[2] / "brand"
ROOT = BRAND / "mascot"
OUT = ROOT / "graphics"
FONTS = BRAND / "fonts"
LOGO = BRAND / "printfeed" / "logo"
PAL = json.loads((ROOT / "palette.json").read_text())["colors"]
W, H = 1080, 1920
FPS = 30
RNG = np.random.default_rng(29)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


_BG = {}


def background():
    if "img" in _BG:
        return _BG["img"].copy()
    top, bottom = np.array(hexrgb(PAL["deep_indigo"])), np.array(hexrgb(PAL["ink"]))
    y = np.linspace(0, 1, H)[:, None, None]
    img = (top * (1 - y) + bottom * y) * np.ones((1, W, 1))
    # faint fog band low in the frame, echoing the rooftop city mist
    fog = np.array(hexrgb(PAL["fog_blue"]))
    band = np.exp(-(((np.linspace(0, 1, H) - 0.78) / 0.12) ** 2))[:, None, None]
    img = img * (1 - 0.18 * band) + fog * 0.18 * band
    base = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    # star speckles, like the mascot's fur
    stars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(stars)
    for _ in range(140):
        x, yy = RNG.integers(0, W), RNG.integers(0, int(H * 0.75))
        a = int(RNG.uniform(25, 120) * (1 - yy / H))  # fade toward the fog
        r = RNG.choice([1, 1, 1, 1, 2])
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(235, 228, 255, a))
    _BG["img"] = Image.alpha_composite(base.convert("RGBA"), stars).convert("RGB")
    return _BG["img"].copy()


def heart_layer(cx, cy, strength=1.0, whiskers=1.0, eyes=None):
    """Tac's glyph: amber heart-light, two golden whisker filaments, closed-eye outlines. Returns RGBA."""
    eyes = whiskers if eyes is None else eyes
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if strength <= 0 and whiskers <= 0 and eyes <= 0:
        return layer
    amber = hexrgb(PAL["heart_amber"])
    gold = hexrgb(PAL["whisker_gold"])
    # whiskers: two mirrored curves drawn partially (0..1)
    wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wl)
    # two long filaments drifting out from the heart, each ending in a soft curl
    # (asymmetric on purpose, like the mascot's whiskers)
    for side, rise, reach in ((-1, 150, 330), (1, 110, 360)):
        path = whisker_path(cx, cy, side, rise, reach)
        shown = max(2, int(len(path) * whiskers))
        if shown > 1:
            wd.line(path[:shown], fill=(*gold, 240), width=3, joint="curve")
    # closed eyes: two soft downward lids above the heart, drawn from the inner corner out
    for side in (-1, 1):
        lid = eye_path(cx + side * 100, cy - 215, side)
        shown = int(len(lid) * eyes)
        if shown > 1:
            wd.line(lid[:shown], fill=(*gold, 240), width=4, joint="curve")
    glow = wl.filter(ImageFilter.GaussianBlur(6))
    wide = wl.filter(ImageFilter.GaussianBlur(16))
    for g in (wide, wide, glow, glow):
        layer = Image.alpha_composite(layer, g)
    layer = Image.alpha_composite(layer, wl)
    if strength > 0:
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hl)
        r_out = int(170 * strength)
        hd.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=(*amber, int(110 * strength)))
        halo = hl.filter(ImageFilter.GaussianBlur(70))
        core = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(core)
        r = int(22 * strength)
        cd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 226, 180, 255))
        core = Image.alpha_composite(
            core.filter(ImageFilter.GaussianBlur(10)), core.filter(ImageFilter.GaussianBlur(2))
        )
        layer = Image.alpha_composite(layer, halo)
        layer = Image.alpha_composite(layer, core)
    return layer


def whisker_path(cx, cy, side, rise, reach):
    """Cubic Bezier from the heart up and out, then an inward spiral that keeps the tangent."""
    p0 = np.array([cx + side * 28, cy - 6.0])
    p1 = np.array([cx + side * reach * 0.45, cy + 40.0])
    p2 = np.array([cx + side * reach * 0.85, cy - rise * 0.2])
    p3 = np.array([cx + side * reach, cy - rise])
    pts = []
    for t in np.linspace(0, 1, 140):
        q = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t**2 * p2 + t**3 * p3
        pts.append(tuple(q))
    tan = p3 - p2
    ang = np.arctan2(tan[1], tan[0])
    # centre of curvature on the inner side (toward the heart)
    turn = -side
    r0 = 46.0
    centre = p3 + r0 * np.array([np.cos(ang + turn * np.pi / 2), np.sin(ang + turn * np.pi / 2)])
    start = ang - turn * np.pi / 2
    for k in np.linspace(0, 1, 60)[1:]:
        th = start + turn * 1.6 * np.pi * k
        r = r0 * (1 - 0.6 * k)
        pts.append((centre[0] + r * np.cos(th), centre[1] + r * np.sin(th)))
    return pts


def eye_path(ex, ey, side, half=60, sag=30):
    """A closed eyelid: a shallow downward arc, inner corner first, outer corner lifted slightly."""
    pts = []
    for t in np.linspace(0, 1, 50):
        x = ex + side * (-half + 2 * half * t)
        y = ey + sag * np.sin(np.pi * t) - 6 * t  # outer end rises a touch, like a calm smile
        pts.append((x, y))
    return pts


def centered(d, text, y, fnt, fill, tracking=0):
    if tracking:
        widths = [d.textlength(c, font=fnt) for c in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = (W - total) / 2
        for c, w in zip(text, widths):
            d.text((x, y), c, font=fnt, fill=fill)
            x += w + tracking
    else:
        d.text(((W - d.textlength(text, font=fnt)) / 2, y), text, font=fnt, fill=fill)


DEFAULT_LINE = "What is received with gratitude grows."
LINE_SIZE = 66          # Cardo Italic, px at 1080 wide
LINE_MAX_W = 760        # inside the text-safe box (x 90-910)
LINE_GAP = 1.32         # line height as a multiple of the size


def wrap(d, text, fnt, max_w):
    """Greedy word wrap into lines no wider than max_w. A "|" forces a line break (to avoid a lone last word)."""
    if "|" in text:
        return [ln for part in text.split("|") for ln in wrap(d, part.strip(), fnt, max_w)]
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def endcard_frame(alpha_text=1.0, heart=1.0, whiskers=1.0, line=DEFAULT_LINE, alpha_logo=None, logo=False):
    img = background().convert("RGBA")
    img = Image.alpha_composite(img, heart_layer(W // 2, 820, heart, whiskers))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    cream = hexrgb(PAL["paper_cream"])
    a = int(255 * alpha_text)
    fnt = font("Cardo-Italic.ttf", LINE_SIZE)
    lines = wrap(d, line, fnt, LINE_MAX_W)
    step = int(LINE_SIZE * LINE_GAP)
    top = 1010 - (len(lines) - 1) * step // 2  # block centred around y 1010, under the glyph
    for i, ln in enumerate(lines):
        centered(d, ln, top + i * step, fnt, (*cream, a))
    img = Image.alpha_composite(img, txt)
    if logo:  # the PrintFeed mark is off by default; the end card is glyph + doctrine line only
        la = a / 255 if alpha_logo is None else alpha_logo
        img = Image.alpha_composite(img, logo_layer(la))
    return img.convert("RGB")


_LOGO_CACHE = {}


def logo_layer(alpha):
    """PrintFeed mark + wordmark, wordmark recoloured to cream for the dark card."""
    if "img" not in _LOGO_CACHE:
        lock = Image.open(LOGO / "lockup-vertical-transparent.png").convert("RGBA")
        mark = lock.crop((0, 0, 1600, 1560))
        word = lock.crop((0, 1560, 1600, 1956))
        a = word.getchannel("A")
        word = Image.merge("RGBA", (*Image.new("RGB", word.size, hexrgb(PAL["paper_cream"])).split(), a))
        mark = mark.resize((150, int(150 * mark.height / mark.width)), Image.LANCZOS)
        word = word.resize((230, int(230 * word.height / word.width)), Image.LANCZOS)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        y = 1240
        lay.alpha_composite(mark, ((W - mark.width) // 2, y))
        lay.alpha_composite(word, ((W - word.width) // 2, y + mark.height + 22))
        _LOGO_CACHE["img"] = lay
    lay = _LOGO_CACHE["img"].copy()
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha * 0.9)))
    return lay


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def render_video(name, frames_fn, seconds, audio_args):
    tmp = OUT / f".{name}_frames"
    tmp.mkdir(exist_ok=True)
    n = int(seconds * FPS)
    for i in range(n):
        frames_fn(i / FPS).save(tmp / f"{i:04d}.png")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(FPS),
            "-i",
            str(tmp / "%04d.png"),
            *audio_args,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-t",
            f"{seconds}",
            "-movflags",
            "+faststart",
            str(OUT / name),
        ],
        check=True,
    )
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print("wrote", OUT / name)


def make_intro():
    snd = ROOT / "sound"
    chime_at = 1.55  # matches the chime hit inside intro-sting.wav

    bg = background().convert("RGBA")

    def frame(t):
        img = bg
        heart = ease((t - 0.2) / (chime_at - 0.2)) ** 2
        if t > chime_at:  # small flare on the chime, then settle
            heart = 1 + 0.25 * np.exp(-(t - chime_at) * 6)
        whisk = ease((t - 0.6) / 1.2)
        out = Image.alpha_composite(img, heart_layer(W // 2, 860, heart, whisk))
        fade = ease((t - 1.9) / 0.3)  # fade to black for the cut into shot 1
        if fade > 0:
            out = Image.blend(out, Image.new("RGBA", (W, H), (0, 0, 0, 255)), fade)
        return out.convert("RGB")

    render_video("intro.mp4", frame, 2.2, ["-i", str(snd / "intro-sting.wav")])


def make_endcard(line=DEFAULT_LINE, name="endcard.mp4", seconds=4.0):
    if name == "endcard.mp4":
        endcard_frame(line=line).save(OUT / "endcard.png")
    snd = ROOT / "sound"

    def frame(t):
        # glyph first, then the doctrine line fades in slowly, the mark last
        return endcard_frame(alpha_text=ease((t - 0.3) / 0.9), heart=0.6 + 0.4 * ease(t / 0.8),
                             whiskers=ease(t / 1.0), line=line, alpha_logo=ease((t - 1.0) / 0.8))

    render_video(
        name,
        frame,
        seconds,
        [
            "-i",
            str(snd / "chime.wav"),
            "-i",
            str(snd / "ambience-night.wav"),
            "-filter_complex",
            "[1:a]volume=0.7[c];[2:a]volume=1.0[b];[c][b]amix=inputs=2:duration=longest:normalize=0[a]",
            "-map",
            "0:v",
            "-map",
            "[a]",
        ],
    )


def safe_zone_overlay():
    """Approximate TikTok UI areas at 1080x1920 (keep text and key action out of the red)."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    red = (255, 60, 60, 70)
    d.rectangle([0, 0, W, 160], fill=red)  # top tabs
    d.rectangle([0, H - 420, W, H], fill=red)  # caption, sound, nav
    d.rectangle([W - 150, 700, W, H - 420], fill=red)  # like/comment/share rail
    d.rectangle([90, 250, W - 170, H - 470], outline=(80, 255, 140, 200), width=4)  # text-safe box
    return ov


def make_safe_zones():
    ref = Image.open(ROOT / "refs" / "keyframe-rooftop-preview.png").convert("RGB")
    bg = ref.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)).convert("RGBA")
    Image.alpha_composite(bg, safe_zone_overlay()).convert("RGB").save(OUT / "safe-zones.png")
    print("wrote safe-zones.png")


def make_palette():
    keys = list(PAL)
    sw = Image.new("RGB", (180 * len(keys), 260), (255, 255, 255))
    d = ImageDraw.Draw(sw)
    f = font("Inter-Medium.otf", 18)
    for i, k in enumerate(keys):
        d.rectangle([i * 180, 0, i * 180 + 179, 180], fill=hexrgb(PAL[k]))
        d.text((i * 180 + 10, 195), k.replace("_", " "), font=f, fill=(20, 20, 20))
        d.text((i * 180 + 10, 222), PAL[k].upper(), font=f, fill=(90, 90, 90))
    sw.save(OUT / "palette.png")


if __name__ == "__main__":
    import argparse

    OUT.mkdir(parents=True, exist_ok=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("what", nargs="?", default="all", choices=["all", "endcard"])
    ap.add_argument("--line", default=DEFAULT_LINE, help="doctrine line for the end card")
    ap.add_argument("--out", default="endcard.mp4", help="file name inside brand/mascot/graphics/")
    ap.add_argument("--seconds", type=float, default=4.0, help="end card length (ep 3: 7 s, a longer hold)")
    args = ap.parse_args()
    if args.what == "endcard":
        make_endcard(args.line, args.out, args.seconds)
    else:
        make_palette()
        make_safe_zones()
        make_endcard()
        make_intro()
