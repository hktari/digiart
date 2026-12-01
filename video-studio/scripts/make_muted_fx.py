"""Render the muted-animation FX kit: visual stand-ins for every sound cue, so Tac's videos read with the sound off.

Most viewers scroll with sound off, and Tac never speaks, so the breath, the chime and the ambience
each get a visual twin. Outputs to brand/mascot/fx/ (see brand/mascot/muted-animation.md):

  Light overlays (MP4 on pure black -> use blend mode Screen / Add):
    breath-glow.mp4      5.5 s  heart bloom on the breath beats (settle, inhale, hold, exhale)
    chime-ring.mp4       1.4 s  the visual chime: flash + expanding gold ring + motes. Reveals only.
    touch-ripple.mp4     1.6 s  fingertip contact: spark + foreshortened rings across a surface
    notice-twinkle.mp4   1.0 s  4-point gold glint that leads the eye to what Tac notices
    glint-sweep.mp4      0.9 s  specular band across a print or sticker as it lands
    motes-loop.mp4       8.0 s  seamless drifting star dust (replaces ambience when muted)
    drizzle-loop.mp4     4.0 s  seamless faint rain for the Waystation rooftop

  Mattes (greyscale MP4 -> use as luma / track matte; white = the new, transformed shot):
    matte-ink-bleed.mp4      2.2 s  organic brushstroke-edged reveal spreading from a point
    matte-paper-grain.mp4    2.0 s  fibrous dissolve, like the picture soaking into paper

  Multiply overlay:
    breath-vignette.mp4  5.5 s  edges darken a touch on the inhale, open on the exhale

  previews/  contact sheet + a muted demo of one full breath on the rooftop keyframe

Deterministic (fixed seed). Needs ffmpeg. Run from the repo root:
  uv run --with pillow --with numpy python video-studio/scripts/make_muted_fx.py
"""

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BRAND = Path(__file__).resolve().parents[2] / "brand"
ROOT = BRAND / "mascot"
OUT = ROOT / "fx"
PREV = OUT / "previews"
PAL = json.loads((ROOT / "palette.json").read_text())["colors"]
FPS = 30
SEED = 29

# Breath beats from character-bible.md (seconds)
SETTLE, INHALE_END, HOLD_END, EXHALE_END = 1.0, 3.0, 3.3, 5.5
REVEAL_AT = 3.6  # chime / transformation lands early in the exhale


def rgb(name):
    h = PAL[name].lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


AMBER, GOLD, PEACH, CREAM, FOG = (rgb(k) for k in ("heart_amber", "whisker_gold", "ear_peach", "paper_cream", "fog_blue"))
HOT = np.array([1.0, 0.89, 0.71], dtype=np.float32)  # heart core, same as make_cards.py


def ease(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def grid(w, h, cx=None, cy=None):
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x - cx, y - cy


def blob(dx, dy, sigma):
    return np.exp(-(dx * dx + dy * dy) / (2 * sigma * sigma))


def ring(r, radius, width):
    return np.exp(-(((r - radius) / width) ** 2))


def window(dx, dy, half_w, half_h, soft=0.25):
    """Fades a local effect to exactly zero before the canvas edge, so no square shows under Screen."""
    rx = np.abs(dx) / half_w
    ry = np.abs(dy) / half_h
    r = np.maximum(rx, ry) * 0.5 + np.hypot(rx, ry) * 0.5
    return 1 - ease((r - (1 - soft)) / soft)


def tint(mask, color):
    return mask[..., None] * color[None, None, :]


def value_noise(w, h, cell, rng, octaves=4):
    """Smooth fractal noise in 0..1 from bicubic-upscaled random grids."""
    acc = np.zeros((h, w), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        c = max(2, int(cell / 2**o))
        small = (rng.random((h // c + 3, w // c + 3)) * 255).astype(np.uint8)
        big = Image.fromarray(small).resize(((w // c + 3) * c, (h // c + 3) * c), Image.BICUBIC)
        acc += amp * (np.asarray(big, np.float32)[:h, :w] / 255.0)
        total += amp
        amp *= 0.5
    acc /= total
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def encode(name, frames, w, h, gray=False):
    """Pipe float frames (0..1, HxWx3 or HxW) straight into ffmpeg."""
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "gray" if gray else "rgb24",
        "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / name),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    print("wrote", OUT / name)


def nframes(seconds):
    return int(round(seconds * FPS))


# ---------------------------------------------------------------- light overlays


def breath_curve(t):
    """Heart strength over one breath: 0.35 resting -> 1.0 at the hold -> 0.35, with a small flare on the reveal."""
    base = 0.35
    if t < SETTLE:
        s = base
    elif t < INHALE_END:
        s = base + (1 - base) * ease((t - SETTLE) / (INHALE_END - SETTLE))
    elif t < HOLD_END:
        s = 1.0
    else:
        s = 1 - (1 - base) * ease((t - HOLD_END) / (EXHALE_END - HOLD_END))
    if t > REVEAL_AT:
        s += 0.25 * np.exp(-(t - REVEAL_AT) * 5)
    return s


def breath_glow():
    S = 720
    dx, dy = grid(S, S)
    r2 = dx * dx + dy * dy
    win = window(dx, dy, S / 2, S / 2, 0.35)[..., None]

    def frames():
        for i in range(nframes(EXHALE_END)):
            s = breath_curve(i / FPS)
            halo = np.exp(-r2 / (2 * (60 + 110 * s) ** 2)) * 0.55 * s
            mid = np.exp(-r2 / (2 * (26 + 22 * s) ** 2)) * 0.9 * s
            core = np.exp(-r2 / (2 * (7 + 6 * s) ** 2)) * min(1.0, 0.6 + 0.6 * s)
            yield (tint(halo, AMBER * 0.9) + tint(mid, AMBER) + tint(core, HOT)) * win

    encode("breath-glow.mp4", frames(), S, S)


def chime_ring():
    S = 720
    dx, dy = grid(S, S)
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    rng = np.random.default_rng(SEED)
    motes = [(rng.uniform(0, 2 * np.pi), rng.uniform(0.55, 1.0), rng.uniform(2.0, 3.5)) for _ in range(9)]
    win = window(dx, dy, S / 2, S / 2, 0.15)[..., None]
    dur = 1.4

    def frames():
        for i in range(nframes(dur)):
            t = i / FPS
            k = ease(t / 1.1)
            fade = (1 - ease((t - 0.25) / 1.1)) ** 1.3
            flash = blob(dx, dy, 18 + 40 * k) * np.exp(-t * 7) * 1.2
            radius = 20 + 300 * (1 - (1 - min(t / 1.1, 1)) ** 3)
            # ring is a touch brighter on top, like light catching a bell rim
            rim = ring(r, radius, 3.0 + 4 * k) * (0.85 + 0.15 * -np.sin(ang)) * fade
            soft = ring(r, radius * 0.92, 18 + 20 * k) * 0.25 * fade
            img = tint(flash, HOT) + tint(rim, GOLD * 1.25) + tint(soft, AMBER)
            m = np.zeros((S, S), np.float32)
            for a, spd, sz in motes:
                d = radius * spd * 1.05
                mx, my = np.cos(a) * d, np.sin(a) * d
                m += blob(dx - mx, dy - my, sz) * fade * (0.7 + 0.3 * np.sin(t * 20 + a * 5))
            yield (img + tint(m, CREAM)) * win

    encode("chime-ring.mp4", frames(), S, S)


def touch_ripple():
    W, H = 1080, 720
    cx, cy = W / 2, H / 2
    dx, dy = grid(W, H, cx, cy)
    r = np.hypot(dx, dy * 3.2)  # foreshortened: a surface seen at a low angle
    win = window(dx, dy, W / 2, H / 2, 0.2)[..., None]
    dur = 1.6

    def frames():
        for i in range(nframes(dur)):
            t = i / FPS
            spark = blob(dx, dy, 6 + 10 * ease(t / 0.15)) * np.exp(-max(t - 0.12, 0) * 4)
            img = tint(spark * 1.3, HOT) + tint(blob(dx, dy, 40) * 0.5 * np.exp(-t * 2.5), AMBER)
            for delay, strength in ((0.05, 1.0), (0.32, 0.6)):
                tt = max(t - delay, 0)
                if tt <= 0:
                    continue
                radius = 460 * (1 - (1 - min(tt / 1.2, 1)) ** 2.5)
                fade = (1 - ease(tt / 1.2)) * strength
                img = img + tint(ring(r, radius, 4 + 8 * tt) * fade, GOLD * 1.2)
                img = img + tint(ring(r, radius * 0.9, 30) * fade * 0.18, AMBER)
            yield img * win

    encode("touch-ripple.mp4", frames(), W, H)


def notice_twinkle():
    S = 360
    dx, dy = grid(S, S)
    win = window(dx, dy, S / 2, S / 2, 0.45)[..., None]
    dur = 1.0

    def frames():
        for i in range(nframes(dur)):
            t = i / FPS
            s = np.sin(np.pi * ease(t / dur)) ** 1.5
            L = 20 + 110 * s
            rot = 0.35 * t  # a slow quarter-turn reads as "alive", not a cartoon pop
            c, sn = np.cos(rot), np.sin(rot)
            u, v = np.abs(dx * c - dy * sn), np.abs(dx * sn + dy * c)
            spikes = np.exp(-u / L) * np.exp(-(v / 2.2) ** 2) + np.exp(-v / L) * np.exp(-(u / 2.2) ** 2)
            core = blob(dx, dy, 3 + 5 * s)
            halo = blob(dx, dy, 22) * 0.25
            yield (tint(spikes * 0.9, GOLD * 1.3) + tint(core, HOT) + tint(halo, AMBER)) * s * win

    encode("notice-twinkle.mp4", frames(), S, S)


def glint_sweep():
    S = 720
    dx, dy = grid(S, S)
    win = window(dx, dy, S / 2, S / 2, 0.2)[..., None]
    dur = 0.9

    def frames():
        for i in range(nframes(dur)):
            t = i / FPS
            pos = -520 + 1040 * ease(t / dur)
            d = (dx + dy) / np.sqrt(2) - pos
            band = np.exp(-(d / 26) ** 2) + 0.35 * np.exp(-((d + 55) / 10) ** 2)
            env = np.sin(np.pi * min(t / dur, 1)) ** 0.7
            yield tint(band * env * 0.8, CREAM) * win

    encode("glint-sweep.mp4", frames(), S, S)


def motes_loop():
    W, H, dur = 1080, 1920, 8.0
    n = nframes(dur)
    rng = np.random.default_rng(SEED + 1)
    N = 70
    x0 = rng.uniform(0, W, N)
    y0 = rng.uniform(0, H, N)
    drift = rng.integers(1, 3, N) * rng.choice([-1, 1], N)  # whole cycles per loop -> seamless
    rise = rng.integers(1, 2, N)  # full screen heights per loop... scaled below
    amp = rng.uniform(10, 40, N)
    ph = rng.uniform(0, 2 * np.pi, N)
    size = rng.choice([1.2, 1.6, 2.2, 3.0], N, p=[0.4, 0.3, 0.2, 0.1])
    bright = rng.uniform(0.25, 0.75, N)
    col = np.where(rng.random(N)[:, None] < 0.75, CREAM[None, :], GOLD[None, :])
    tw = rng.integers(1, 4, N)
    pad = 12

    def frames():
        for i in range(n):
            p = i / n
            img = np.zeros((H, W, 3), np.float32)
            xs = (x0 + amp * np.sin(2 * np.pi * drift * p + ph)) % W
            ys = (y0 - rise * H * p) % H  # rises one full frame per loop
            for k in range(N):
                xi, yi = int(xs[k]), int(ys[k])
                x1, x2 = max(xi - pad, 0), min(xi + pad, W)
                y1, y2 = max(yi - pad, 0), min(yi + pad, H)
                if x2 <= x1 or y2 <= y1:
                    continue
                yy, xx = np.mgrid[y1:y2, x1:x2]
                g = np.exp(-((xx - xs[k]) ** 2 + (yy - ys[k]) ** 2) / (2 * size[k] ** 2))
                b = bright[k] * (0.6 + 0.4 * np.sin(2 * np.pi * tw[k] * p + ph[k]))
                img[y1:y2, x1:x2] += g[..., None] * col[k] * b
            yield img

    encode("motes-loop.mp4", frames(), W, H)


def drizzle_loop():
    W, H, dur = 1080, 1920, 4.0
    n = nframes(dur)
    rng = np.random.default_rng(SEED + 2)
    N = 160
    x0 = rng.uniform(-200, W, N)
    y0 = rng.uniform(0, H, N)
    laps = rng.integers(2, 5, N)  # whole screen passes per loop -> seamless
    length = rng.uniform(40, 110, N)
    alpha = rng.uniform(0.05, 0.16, N) * (laps / 4)  # faster drops are nearer, brighter
    slant = 0.12
    col = (FOG * 0.4 + CREAM * 0.6)

    def frames():
        for i in range(n):
            p = i / n
            im = Image.new("L", (W, H), 0)
            d = ImageDraw.Draw(im)
            for k in range(N):
                y = (y0[k] + laps[k] * (H + 200) * p) % (H + 200) - 100
                x = x0[k] + y * slant
                d.line([(x, y), (x + length[k] * slant, y + length[k])], fill=int(255 * alpha[k]), width=2)
            a = np.asarray(im, np.float32) / 255.0
            yield a[..., None] * col

    encode("drizzle-loop.mp4", frames(), W, H)


# ---------------------------------------------------------------- mattes and multiply


def matte_ink_bleed():
    """Reveal spreading from the heart's usual spot (lower-right third, where Tac sits on the rooftop)."""
    W, H, dur = 1080, 1920, 2.2
    rng = np.random.default_rng(SEED + 3)
    cx, cy = W * 0.66, H * 0.64
    dx, dy = grid(W, H, cx, cy)
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    big = value_noise(W, H, 220, rng, 3)
    fine = value_noise(W, H, 40, rng, 3)
    # angular lobes so the front has brush tongues, not a circle
    lobes = 0.5 + 0.5 * np.sin(ang * 5 + big * 6)
    field = r * (0.75 + 0.35 * big + 0.12 * lobes) - 90 * fine
    rmax = np.percentile(field, 99.8)

    def frames():
        for i in range(nframes(dur)):
            t = i / FPS
            front = -60 + (rmax + 160) * ease(t / dur) ** 1.15
            edge = 8 + 30 * fine  # ragged, slightly soft edge
            m = np.clip((front - field) / edge, 0, 1)
            yield m

    encode("matte-ink-bleed.mp4", frames(), W, H, gray=True)


def matte_paper_grain():
    W, H, dur = 1080, 1920, 2.0
    rng = np.random.default_rng(SEED + 4)
    soft = value_noise(W, H, 320, rng, 2)  # where the picture soaks in first
    mid = value_noise(W, H, 60, rng, 3)
    grain = rng.random((H, W)).astype(np.float32)  # paper tooth at the soaking edge
    field = 0.6 * soft + 0.3 * mid + 0.1 * grain
    field = (field - field.min()) / (field.max() - field.min())

    def frames():
        for i in range(nframes(dur)):
            t = ease(i / (nframes(dur) - 1))
            thr = 1.08 - 1.16 * t
            yield np.clip((field - thr) / 0.07 + 0.5, 0, 1)

    encode("matte-paper-grain.mp4", frames(), W, H, gray=True)


def breath_vignette():
    W, H = 1080, 1920
    dx, dy = grid(W, H, W / 2, H * 0.6)
    r = np.hypot(dx / (W * 0.75), dy / (H * 0.62))
    shape = ease((r - 0.45) / 0.75)

    def frames():
        for i in range(nframes(EXHALE_END)):
            t = i / FPS
            s = (breath_curve(t) - 0.35) / 0.65  # 0 at rest, 1 at the hold
            yield 1 - shape * (0.10 + 0.22 * np.clip(s, 0, 1.2))

    encode("breath-vignette.mp4", frames(), W, H, gray=True)


# ---------------------------------------------------------------- previews


def read_frame(path, w, h, t, gray=False):
    """One frame at time t (s), as float 0..1."""
    out = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"select=eq(n\\,{int(round(t * FPS))})",
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray" if gray else "rgb24", "-"],
        capture_output=True, check=True,
    ).stdout
    a = np.frombuffer(out, np.uint8).reshape(h, w, -1).astype(np.float32) / 255
    return a[..., 0] if gray else a


class Reader:
    """Streams a video's frames one at a time (keeps memory flat). Holds the last frame once the clip ends;
    with loop=True it restarts instead."""

    def __init__(self, path, w, h, gray=False, loop=False):
        self.path, self.w, self.h, self.gray, self.loop = path, w, h, gray, loop
        self.c = 1 if gray else 3
        self.last = None
        self._open()

    def _open(self):
        self.p = subprocess.Popen(
            ["ffmpeg", "-loglevel", "error", "-i", str(self.path), "-f", "rawvideo",
             "-pix_fmt", "gray" if self.gray else "rgb24", "-"], stdout=subprocess.PIPE)

    def next(self):
        n = self.w * self.h * self.c
        buf = self.p.stdout.read(n)
        if len(buf) < n:
            if self.loop:
                self.p.wait()
                self._open()
                return self.next()
            return self.last
        a = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, self.c).astype(np.float32) / 255
        self.last = a[..., 0] if self.gray else a
        return self.last


def screen(base, over):
    return 1 - (1 - base) * (1 - over)


def paste_screen(base, over, cx, cy, scale=1.0):
    if scale != 1.0:
        im = Image.fromarray((over * 255).astype(np.uint8))
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        over = np.asarray(im, np.float32) / 255
    h, w = over.shape[:2]
    x1, y1 = int(cx - w / 2), int(cy - h / 2)
    bx1, by1 = max(x1, 0), max(y1, 0)
    bx2, by2 = min(x1 + w, base.shape[1]), min(y1 + h, base.shape[0])
    base[by1:by2, bx1:bx2] = screen(base[by1:by2, bx1:bx2], over[by1 - y1 : by2 - y1, bx1 - x1 : bx2 - x1])
    return base


def demo_breath():
    """One muted breath on the rooftop keyframe: glow + vignette + ink-bleed transformation + chime ring + motes + drizzle.
    The 'after' plate is a stand-in (a warm print-like grade of the same frame); real videos use the generated shot."""
    W, H = 1080, 1920
    ref = Image.open(ROOT / "refs" / "keyframe-rooftop-preview.png").convert("RGB").resize((W, H), Image.LANCZOS)
    before = np.asarray(ref, np.float32) / 255
    # stand-in "art" version: a 3-ink screenprint of the same frame (ink -> fog blue -> cream) on paper
    lum = before @ np.array([0.3, 0.55, 0.15], np.float32)
    lum = (lum - lum.min()) / (lum.max() - lum.min())
    q = np.minimum(np.floor(lum * 5), 4) / 4
    stops = [rgb("ink"), rgb("deep_indigo"), FOG, FOG * 0.5 + CREAM * 0.5, CREAM]
    after = np.zeros_like(before)
    for k, c in enumerate(stops):
        after += (np.abs(q - k / 4) < 1e-3)[..., None] * c
    paper = value_noise(W, H, 5, np.random.default_rng(1), 2)[..., None]
    after = after * (0.92 + 0.08 * paper)

    heart = (W * 0.66, H * 0.665)
    glow = Reader(OUT / "breath-glow.mp4", 720, 720)
    vig = Reader(OUT / "breath-vignette.mp4", W, H, gray=True)
    ink = Reader(OUT / "matte-ink-bleed.mp4", W, H, gray=True)
    chime = Reader(OUT / "chime-ring.mp4", 720, 720)
    motes = Reader(OUT / "motes-loop.mp4", W, H, loop=True)
    rain = Reader(OUT / "drizzle-loop.mp4", W, H, loop=True)

    n = nframes(7.0)
    t_matte = REVEAL_AT - 0.4  # matte starts just before the chime peaks
    chime_n = nframes(1.4)

    def frames():
        for i in range(n):
            t = i / FPS
            m = ink.next()[..., None] if t >= t_matte else np.zeros((H, W, 1), np.float32)
            img = before * (1 - m) + after * m
            img = screen(img, rain.next() * (1 - m))
            img = screen(img, motes.next() * 0.8)
            img = img * vig.next()[..., None]
            img = paste_screen(img, glow.next(), *heart, scale=0.55)
            ci = int((t - REVEAL_AT) * FPS)
            if 0 <= ci < chime_n:
                img = paste_screen(img, chime.next(), *heart, scale=0.9)
            yield img

    PREV.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(PREV / "demo-muted-breath.mp4"),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames():
        p.stdin.write((np.clip(f, 0, 1) * 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    for r in (glow, vig, ink, chime, motes, rain):
        r.p.kill()
    print("wrote", PREV / "demo-muted-breath.mp4")


def contact_sheet():
    """One representative frame per asset, labelled."""
    items = [
        ("breath-glow.mp4", 720, 720, 3.15, False),
        ("chime-ring.mp4", 720, 720, 0.45, False),
        ("touch-ripple.mp4", 1080, 720, 0.5, False),
        ("notice-twinkle.mp4", 360, 360, 0.5, False),
        ("glint-sweep.mp4", 720, 720, 0.45, False),
        ("motes-loop.mp4", 1080, 1920, 2.0, False),
        ("drizzle-loop.mp4", 1080, 1920, 1.0, False),
        ("matte-ink-bleed.mp4", 1080, 1920, 1.1, True),
        ("matte-paper-grain.mp4", 1080, 1920, 1.0, True),
        ("breath-vignette.mp4", 1080, 1920, 3.15, True),
    ]
    cell, cols = 300, 5
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 40)), (18, 14, 28))
    d = ImageDraw.Draw(sheet)
    fnt = ImageFont.truetype(str(BRAND / "fonts" / "Inter-Medium.otf"), 15)
    for k, (name, w, h, t, gray) in enumerate(items):
        f = read_frame(OUT / name, w, h, t, gray)
        im = Image.fromarray((np.stack([f] * 3, -1) if gray else f).__mul__(255).astype(np.uint8))
        im.thumbnail((cell - 20, cell - 20), Image.LANCZOS)
        x, y = (k % cols) * cell, (k // cols) * (cell + 40)
        d.rectangle([x + 9, y + 9, x + cell - 10, y + cell - 10], outline=(60, 55, 85))
        sheet.paste(im, (x + (cell - im.width) // 2, y + (cell - im.height) // 2))
        d.text((x + 12, y + cell + 6), name, font=fnt, fill=tuple(int(c * 255) for c in CREAM))
    PREV.mkdir(parents=True, exist_ok=True)
    sheet.save(PREV / "contact-sheet.png")
    print("wrote", PREV / "contact-sheet.png")


STEPS = [
    breath_glow, chime_ring, touch_ripple, notice_twinkle, glint_sweep, motes_loop, drizzle_loop,
    matte_ink_bleed, matte_paper_grain, breath_vignette, contact_sheet, demo_breath,
]

if __name__ == "__main__":
    import sys

    OUT.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[1:])  # optional: run only named steps, e.g. `chime_ring contact_sheet`
    for step in STEPS:
        if not wanted or step.__name__ in wanted:
            step()
