"""Tac's materialize / dematerialize effect: how he arrives in and leaves a world (brand/mascot/world-bible.md).

Arrival is a REVERSE PIXELATION. Tac's heart arrives first as a single amber block, his body grows out of it as
coarse blocks in his own colours, then sharpens in hard steps (96 -> 48 -> 24 -> 12 -> 6 px -> full detail).
Only Tac pixelates; the world stays sharp. Departure is the same clip played backwards (heart leaves last).

Everything that makes the effect recognisable lives in the SPEC block below, so every video gets the identical
effect. Change it there, never per video.

Usage (run from the repo root, needs ffmpeg):

  uv run --with pillow --with numpy --with opencv-python-headless python video-studio/scripts/materialize.py \\
      --shot shot.mp4 --plate empty-world.png --arrive --depart --out shot-materialized.mp4

  --shot    the generated shot. Tac must be standing still for the first ~1 s (and the last ~1 s with --depart).
  --plate   the same world WITHOUT Tac (same framing). Best: generate the empty world first, then add Tac to it
            with an image-edit model, then animate from that frame, so plate and shot match.
  --matte   optional: a matte of Tac (PNG still or MP4, white = Tac). Without it the matte is the difference
            between each frame and the plate.
  --heart   optional "x,y" in pixels. Without it the brightest amber point on Tac is used.
  --sound   mix in brand/mascot/sound/materialize.wav / dematerialize.wav (from make_sounds.py).

  ... python video-studio/scripts/materialize.py demo
      builds brand/mascot/fx/previews/demo-materialize.mp4 and materialize-steps.png from the low-res hero
      reference on a stand-in Lumen Reef plate (orientation only; real videos use real shots).
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

BRAND = Path(__file__).resolve().parents[2] / "brand"
ROOT = BRAND / "mascot"
PREV = ROOT / "fx" / "previews"
SOUND = ROOT / "sound"
PAL = json.loads((ROOT / "palette.json").read_text())["colors"]
FPS = 30
SEED = 29


def rgb(name):
    h = PAL[name].lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


# ------------------------------------------------------------------ SPEC (the effect's identity)

REF_W = 1080  # block sizes are defined at 1080 px wide and scale with the frame

SPEED = 1.75  # the base timings below are divided by this (1.0 = the original 1.2 s arrival)

# (start time in s at speed 1, block size in px at 1080 wide). "heart" = the lone amber block. 0 = full detail.
_BASE_STEPS = [
    (0.00, None),     # empty world
    (0.10, "heart"),  # one amber block where the heart will be
    (0.25, 96),
    (0.45, 48),
    (0.65, 24),
    (0.85, 12),
    (1.05, 6),
    (1.20, 0),        # full detail
]
STEPS = [(t / SPEED, size) for t, size in _BASE_STEPS]
DURATION = 1.20 / SPEED
HEART_BLOCK = 96          # size of the lone heart block
COVERAGE = {96: 0.30, 48: 0.35, 24: 0.38, 12: 0.45, 6: 0.5}  # share of a block Tac must fill to light it
SNAP = {96: 1.0, 48: 0.85, 24: 0.4, 12: 0.0, 6: 0.0}  # how far block colours snap to Tac's palette
TAC_PALETTE = [rgb(k) for k in ("ink", "deep_indigo", "night_indigo", "whisker_gold")]  # coarse blocks: fur + gold only
AMBER = rgb("heart_amber")
HOT = np.array([1.0, 0.89, 0.71], np.float32)  # heart core, as in make_cards.py

# loose pixels arriving from the network: travel along the frame grid (horizontal or vertical lines)
LOOSE_N = 14
LOOSE_SIZE = 24
LOOSE_WINDOW = (0.10 / SPEED, 0.45 / SPEED)
LOOSE_COLORS = [rgb("whisker_gold"), rgb("night_indigo"), rgb("fog_blue")]

# the arrival pulse: the heart flares once at full detail
PULSE_AT, PULSE_UP, PULSE_DOWN = DURATION, 0.08 / SPEED, 0.55 / SPEED
PULSE_SIGMA = 0.035  # x frame width
HEART_GLOW = 0.55    # soft amber glow around the heart block while Tac is blocks (light, not paint)


def nframes(seconds):
    return int(round(seconds * FPS))


def step_at(t):
    cur = STEPS[0][1]
    for start, size in STEPS:
        if t >= start - 1e-6:
            cur = size
    return cur


# ------------------------------------------------------------------ core


def snap_to_palette(colors, amount):
    if amount <= 0 or len(colors) == 0:
        return colors
    pal = np.stack(TAC_PALETTE)
    d = ((colors[:, None, :] - pal[None]) ** 2).sum(-1)
    nearest = pal[d.argmin(1)]
    return colors * (1 - amount) + nearest * amount


def blockify(frame, alpha, b, heart):
    """Tac as frame-aligned blocks of size b. Returns (colour image, hard block mask)."""
    h, w = alpha.shape
    gh, gw = -(-h // b), -(-w // b)
    ph, pw = gh * b - h, gw * b - w
    a = np.pad(alpha, ((0, ph), (0, pw)))
    f = np.pad(frame, ((0, ph), (0, pw), (0, 0)))
    a4 = a.reshape(gh, b, gw, b)
    cov = a4.mean((1, 3))
    wsum = a4.sum((1, 3))
    col = (f * a[..., None]).reshape(gh, b, gw, b, 3).sum((1, 3)) / np.maximum(wsum, 1e-6)[..., None]
    on = cov >= COVERAGE.get(b, 0.5)
    hy, hx = int(heart[1] // b), int(heart[0] // b)
    if b >= 24:  # the heart block is always lit and always amber at the coarse steps
        on[hy, hx] = True
    flat = col.reshape(-1, 3)
    flat = snap_to_palette(flat, SNAP.get(b, 0.0)).reshape(gh, gw, 3)
    if b >= 24:
        flat[hy, hx] = AMBER if b >= 48 else AMBER * 0.5 + HOT * 0.5
    img = np.repeat(np.repeat(flat, b, 0), b, 1)[:h, :w]
    mask = np.repeat(np.repeat(on.astype(np.float32), b, 0), b, 1)[:h, :w]
    return img, mask


def glow(h, w, cx, cy, sigma):
    y, x = np.ogrid[:h, :w]
    return np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * sigma * sigma)).astype(np.float32)


def screen(base, over):
    return 1 - (1 - base) * (1 - over)


class Loose:
    """Deterministic loose pixels that travel in along grid lines and land on Tac's silhouette."""

    def __init__(self, alpha, heart, w, h, scale):
        rng = np.random.default_rng(SEED)
        s = max(2, int(round(LOOSE_SIZE * scale)))
        self.s = s
        ys, xs = np.nonzero(alpha > 0.6)
        if len(xs) == 0:
            self.items = []
            return
        pick = rng.choice(len(xs), size=min(LOOSE_N, len(xs)), replace=False)
        self.items = []
        for k, i in enumerate(pick):
            tx, ty = (xs[i] // s) * s, (ys[i] // s) * s
            horizontal = k % 2 == 0
            dist = rng.uniform(0.35, 0.8) * (w if horizontal else h)
            sign = rng.choice([-1, 1])
            sx, sy = (tx + sign * dist, ty) if horizontal else (tx, ty + sign * dist)
            t0 = LOOSE_WINDOW[0] + rng.uniform(0, 0.12 / SPEED)
            self.items.append((sx, sy, tx, ty, t0, LOOSE_COLORS[k % len(LOOSE_COLORS)]))

    def draw(self, img, t):
        h, w = img.shape[:2]
        for sx, sy, tx, ty, t0, c in self.items:
            u = (t - t0) / (LOOSE_WINDOW[1] - t0)
            if u < 0 or u >= 1:
                continue
            e = 1 - (1 - u) ** 3  # ease-out: fast from the network, gentle landing
            x = sx + (tx - sx) * e
            y = sy + (ty - sy) * e
            x, y = int(round(x / self.s) * self.s), int(round(y / self.s) * self.s)  # stays on the grid
            x1, y1, x2, y2 = max(x, 0), max(y, 0), min(x + self.s, w), min(y + self.s, h)
            if x1 < x2 and y1 < y2:
                img[y1:y2, x1:x2] = c
        return img


def materialize_frame(frame, plate, alpha, t, heart, loose):
    """One output frame at effect time t (0..DURATION) for an ARRIVAL. Departure calls it with DURATION - t."""
    h, w = alpha.shape
    scale = w / REF_W
    size = step_at(t)
    if size == 0:
        out = frame.copy()
    else:
        # behind Tac: the plate near him, the shot further out (hides small background drift in generated shots)
        near = cv2.GaussianBlur(cv2.dilate(alpha, np.ones((61, 61), np.uint8)), (0, 0), 16)[..., None]
        out = frame * (1 - near) + plate * near
        if size == "heart":
            b = int(round(HEART_BLOCK * scale))
            bx, by = int(heart[0] // b) * b, int(heart[1] // b) * b
            out = screen(out, glow(h, w, bx + b / 2, by + b / 2, b * 0.9)[..., None] * AMBER * HEART_GLOW)
            out[by : by + b, bx : bx + b] = AMBER
        elif size is not None:
            b = max(2, int(round(size * scale)))
            img, mask = blockify(frame, alpha, b, heart)
            if size >= 24:
                hb = b
                bx, by = int(heart[0] // hb) * hb, int(heart[1] // hb) * hb
                out = screen(out, glow(h, w, bx + hb / 2, by + hb / 2, max(hb, 48 * scale) * 0.9)[..., None] * AMBER * HEART_GLOW * 0.7)
            out = out * (1 - mask[..., None]) + img * mask[..., None]
        if loose is not None:
            out = loose.draw(out, t)
    # arrival pulse
    dt = t - PULSE_AT
    if 0 <= dt < PULSE_UP + PULSE_DOWN:
        k = dt / PULSE_UP if dt < PULSE_UP else 1 - (dt - PULSE_UP) / PULSE_DOWN
        k = k * k * (3 - 2 * k)
        out = screen(out, glow(h, w, heart[0], heart[1], PULSE_SIGMA * w)[..., None] * (AMBER * 0.7 + HOT * 0.3) * 0.85 * k)
    return np.clip(out, 0, 1)


# ------------------------------------------------------------------ mattes and heart


def diff_matte(frame, plate):
    """Tac's matte from the difference to the empty plate: thresholded, holes filled, cleaned to the biggest shapes.
    Dark fur on a dark world differs only a little from the plate, so the threshold is low and holes are filled."""
    d = np.abs(frame - plate).max(-1)
    d = cv2.GaussianBlur(d, (0, 0), 2.0)
    a = np.clip((d - 0.035) / 0.05, 0, 1).astype(np.float32)
    m = (a > 0.5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        m = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 0.02 * big]).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    filled = m.copy()
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(filled, cnts, -1, 1, thickness=cv2.FILLED)
    return np.maximum(a * m, filled.astype(np.float32) * (a > 0.15) + (filled - m).astype(np.float32)).clip(0, 1)


def find_heart(frame, alpha):
    """The heart: the brightest, most saturated orange point on Tac (the peach inner ears are paler, so they lose)."""
    hsv = cv2.cvtColor((frame * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, sat, val = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    orange = np.exp(-(((hue - 25) / 14) ** 2))
    score = orange * np.clip((sat - 0.58) / 0.15, 0, 1) * val ** 3 * (alpha > 0.5)
    score = cv2.GaussianBlur(score.astype(np.float32), (0, 0), 3)
    y, x = np.unravel_index(score.argmax(), score.shape)
    return float(x), float(y)


# ------------------------------------------------------------------ io


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
         "-of", "json", str(path)], capture_output=True, check=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(num) / float(den)


def read_frames(path, w, h):
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"fps={FPS}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    frames = []
    n = w * h * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        frames.append(np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(np.float32) / 255)
    p.wait()
    return frames


def load_image(path, w, h, gray=False):
    im = Image.open(path).convert("L" if gray else "RGB").resize((w, h), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def has_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return bool(out.strip())


def write_video(path, frames, w, h, audio_src=None, sounds=()):
    """frames: iterable of float frames. sounds: [(wav, start_s)] mixed over audio_src's audio (if any)."""
    path = Path(path)
    tmp = path.with_suffix(".video.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    count = 0
    for f in frames:
        p.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        count += 1
    p.stdin.close()
    p.wait()
    inputs, chains, labels = ["-i", str(tmp)], [], []
    k = 1
    if audio_src is not None and has_audio(audio_src):
        inputs += ["-i", str(audio_src)]
    elif sounds:  # silent bed the length of the video, so the mix never shortens it
        inputs += ["-f", "lavfi", "-t", f"{count / FPS:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    if len(inputs) > 2:
        labels.append(f"[{k}:a]")
        k += 1
    for wav, start in sounds:
        inputs += ["-i", str(wav)]
        ms = int(start * 1000)
        chains.append(f"[{k}:a]adelay={ms}|{ms}[s{k}]")
        labels.append(f"[s{k}]")
        k += 1
    if not labels:
        tmp.replace(path)
    else:
        mix = ";".join(chains + [f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first[a]"]) \
            if len(labels) > 1 else ";".join(chains + [f"{labels[0]}anull[a]"])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", mix, "-map", "0:v",
                        "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(path)], check=True)
        tmp.unlink()
    print("wrote", path)


# ------------------------------------------------------------------ pipeline


def process(shot, plate_path, out, arrive=True, depart=False, matte_path=None, heart=None, sound=False):
    w, h, _ = probe(shot)
    frames = read_frames(shot, w, h)
    plate = load_image(plate_path, w, h)
    n = len(frames)
    matte_still = matte_frames = None
    if matte_path:
        if str(matte_path).lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            matte_still = load_image(matte_path, w, h, gray=True)
        else:
            matte_frames = [f.mean(-1) for f in read_frames(matte_path, w, h)]

    def matte(i):
        if matte_still is not None:
            return matte_still
        if matte_frames is not None:
            return matte_frames[min(i, len(matte_frames) - 1)]
        return diff_matte(frames[i], plate)

    # heart and loose pixels are measured once, on the frame where Tac is complete, so they never jitter
    ref_in = min(nframes(DURATION), n - 1)
    ref_out = max(n - 1 - nframes(DURATION), 0)
    a_in, a_out = matte(ref_in), matte(ref_out)
    h_in = heart or find_heart(frames[ref_in], a_in)
    h_out = heart or find_heart(frames[ref_out], a_out)
    loose_in = Loose(a_in, h_in, w, h, w / REF_W)
    loose_out = Loose(a_out, h_out, w, h, w / REF_W)
    print(f"heart at {h_in[0]:.0f},{h_in[1]:.0f}")

    def gen():
        for i in range(n):
            t = i / FPS
            t_end = (n - 1 - i) / FPS
            if arrive and t < DURATION + PULSE_DOWN and not (depart and t_end < DURATION):
                yield materialize_frame(frames[i], plate, matte(i), t, h_in, loose_in)
            elif depart and t_end < DURATION:
                # the departure is the arrival reversed, without the arrival pulse
                tt = min(t_end, PULSE_AT - 1e-3)
                yield materialize_frame(frames[i], plate, matte(i), tt, h_out, loose_out)
            else:
                yield frames[i]

    sounds = []
    if sound:
        if arrive and (SOUND / "materialize.wav").exists():
            sounds.append((SOUND / "materialize.wav", 0.0))
        if depart and (SOUND / "dematerialize.wav").exists():
            sounds.append((SOUND / "dematerialize.wav", max(0.0, (n - 1) / FPS - DURATION - 0.05)))
    write_video(out, gen(), w, h, audio_src=shot, sounds=sounds)


# ------------------------------------------------------------------ demo


def lumen_reef_plate(w, h):
    """Stand-in Lumen Reef plate (procedural): navy night, glowing coral silhouettes, spores, a pale path."""
    rng = np.random.default_rng(SEED)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    top, bottom = np.array([0.04, 0.08, 0.14], np.float32), np.array([0.09, 0.20, 0.27], np.float32)
    img = np.broadcast_to(top * (1 - y) + bottom * y, (h, w, 3)).copy()
    canvas = np.zeros((h, w), np.uint8)
    glowc = np.zeros((h, w, 3), np.float32)
    teal, lilac = np.array([0.24, 0.55, 0.58], np.float32), np.array([0.78, 0.70, 0.90], np.float32)
    for layer, (depth, count) in enumerate([(0.35, 7), (0.6, 6), (1.0, 5)]):
        lay = np.zeros((h, w), np.uint8)
        for _ in range(count):
            x0 = int(rng.uniform(-0.1, 1.1) * w)
            base_y = int(h * rng.uniform(0.72, 0.9))
            stack = [(x0, base_y, -np.pi / 2, h * rng.uniform(0.18, 0.35) * depth, int(14 * depth) + 3)]
            while stack:
                x, yy, ang, ln, th = stack.pop()
                x2, y2 = int(x + np.cos(ang) * ln), int(yy + np.sin(ang) * ln)
                cv2.line(lay, (x, yy), (x2, y2), 255, max(1, th), cv2.LINE_AA)
                if ln > 25 * depth:
                    for da in (-0.45, 0.4):
                        stack.append((x2, y2, ang + da + rng.uniform(-0.15, 0.15), ln * 0.68, max(1, int(th * 0.7))))
        m = cv2.GaussianBlur(lay.astype(np.float32) / 255, (0, 0), 1.0 + (1 - depth) * 3)[..., None]
        col = teal if layer % 2 == 0 else lilac
        dim = 0.35 + 0.4 * depth
        img = img * (1 - m * 0.9) + (col * 0.25 * dim) * m * 0.9
        glowc += cv2.GaussianBlur(m[..., 0], (0, 0), 18 * depth + 6)[..., None] * col * 0.35 * dim
        img = screen(img, m * col * 0.35 * dim)
        canvas |= lay
    img = screen(img, glowc)
    # pale coral path
    pts = np.array([[int(w * 0.30), h], [int(w * 0.70), h], [int(w * 0.56), int(h * 0.80)], [int(w * 0.46), int(h * 0.80)]])
    path = np.zeros((h, w), np.uint8)
    cv2.fillPoly(path, [pts], 255)
    pm = cv2.GaussianBlur(path.astype(np.float32) / 255, (0, 0), 6)[..., None]
    img = img * (1 - pm * 0.85) + np.array([0.55, 0.62, 0.66], np.float32) * (0.5 + 0.5 * y) * pm * 0.85
    # spores
    for _ in range(140):
        sx, sy = int(rng.uniform(0, w)), int(rng.uniform(0, h * 0.85))
        r = rng.uniform(1.2, 3.5)
        g = glow(h, w, sx, sy, r * 2.2)[..., None]
        img = screen(img, g * (teal * 1.4 if rng.random() < 0.6 else lilac) * rng.uniform(0.3, 0.8))
    return np.clip(img, 0, 1)


def demo():
    W, H = 1080, 1920
    cut = Image.open(ROOT / "refs" / "tac-cutout-preview.png").convert("RGBA")  # keyed from hero-preview.png
    tac_h = int(H * 0.52)
    tac = cut.resize((int(cut.width * tac_h / cut.height), tac_h), Image.LANCZOS)
    tac = np.asarray(tac, np.float32) / 255
    plate = lumen_reef_plate(W, H)
    x0, y0 = int(W * 0.5 - tac.shape[1] * 0.45), int(H * 0.90 - tac_h)
    n = nframes(4.0)

    def shot_frame(i):
        """Stand-in shot: Tac on the plate, breathing very slightly, with a little compression-like background noise."""
        t = i / FPS
        s = 1 + 0.006 * np.sin(2 * np.pi * t / 3.0)
        th, tw = int(tac.shape[0] * s), int(tac.shape[1] * s)
        tt = cv2.resize(tac, (tw, th), interpolation=cv2.INTER_LINEAR)
        f = plate.copy()
        yy, xx = y0 - (th - tac.shape[0]), x0 - (tw - tac.shape[1]) // 2
        a = tt[..., 3:4]
        f[yy : yy + th, xx : xx + tw] = f[yy : yy + th, xx : xx + tw] * (1 - a) + tt[..., :3] * a
        f += np.random.default_rng(i).normal(0, 0.006, f.shape).astype(np.float32)
        return np.clip(f, 0, 1)

    PREV.mkdir(parents=True, exist_ok=True)
    tmp_shot = PREV / "_demo-shot.mp4"
    write_video(tmp_shot, (shot_frame(i) for i in range(n)), W, H)
    tmp_plate = PREV / "_demo-plate.png"
    Image.fromarray((plate * 255).astype(np.uint8)).save(tmp_plate)
    process(tmp_shot, tmp_plate, PREV / "demo-materialize.mp4", arrive=True, depart=True,
            sound=(SOUND / "materialize.wav").exists())
    steps_sheet(PREV / "demo-materialize.mp4", W, H)
    tmp_shot.unlink()
    tmp_plate.unlink()


def steps_sheet(video, w, h):
    """One frame per step, side by side, cropped around Tac."""
    frames = read_frames(video, w, h)
    times = [STEPS[1][0] + 0.03] + [st + 0.03 for st, _ in STEPS[2:7]] + [DURATION + 0.06, DURATION + 1.0]
    labels = ["heart", "96", "48", "24", "12", "6", "full + pulse", "settled"]
    from PIL import ImageDraw, ImageFont
    crop = (int(w * 0.12), int(h * 0.30), int(w * 0.88), int(h * 0.93))
    cw = 300
    ch = int(cw * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    sheet = Image.new("RGB", (cw * 4, (ch + 36) * 2), (18, 14, 28))
    d = ImageDraw.Draw(sheet)
    fnt = ImageFont.truetype(str(BRAND / "fonts" / "Inter-Medium.otf"), 16)
    for k, (t, lab) in enumerate(zip(times, labels)):
        f = frames[min(nframes(t), len(frames) - 1)]
        im = Image.fromarray((f * 255).astype(np.uint8)).crop(crop).resize((cw, ch), Image.NEAREST)
        x, y = (k % 4) * cw, (k // 4) * (ch + 36)
        sheet.paste(im, (x, y))
        d.text((x + 10, y + ch + 8), f"{t:.2f}s  {lab}", font=fnt, fill=(244, 236, 225))
    sheet.save(PREV / "materialize-steps.png")
    print("wrote", PREV / "materialize-steps.png")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
        sys.exit()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shot", required=True)
    ap.add_argument("--plate", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--matte")
    ap.add_argument("--heart", help="x,y in pixels")
    ap.add_argument("--arrive", action="store_true")
    ap.add_argument("--depart", action="store_true")
    ap.add_argument("--sound", action="store_true")
    a = ap.parse_args()
    if not (a.arrive or a.depart):
        a.arrive = True
    hp = tuple(float(v) for v in a.heart.split(",")) if a.heart else None
    process(a.shot, a.plate, a.out, a.arrive, a.depart, a.matte, hp, a.sound)
