"""Tac — 2D character animation style exploration.

Renders the same 5.5 s "breath" beat (settle → inhale → hold → exhale + reveal)
in five 2D animation styles, one after another, as a vertical 1080x1920 clip:

  1. flat vector, on twos           (limited animation, flat fills)
  2. cutout puppet rig              (tweened parts, pins, drop shadows, overlap)
  3. hand-drawn ink, line boil      (jittered linework on threes, wash fills)
  4. shadow puppet (nang yai)       (perforated silhouette on a backlit screen, rods)
  5. pixel art                      (8x pixels, 12 fps, dithered sky)

One rig drives every style, so the comparison is about rendering and timing only.

Usage:
  python style_demo_2d.py frames OUTDIR          # key frames as PNG for checking
  python style_demo_2d.py render OUTDIR [i ...]   # one mp4 per style (segNN.mp4)
Deterministic (fixed seeds). Needs pycairo, numpy, pillow, ffmpeg.
"""
import math
import os
import subprocess
import sys

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SEG = 5.5
NF = int(round(SEG * FPS))
FONT = os.environ.get("TAC_FONT", "brand/fonts/Inter-Medium.otf")


def hx(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


C = {
    "fur": hx("#312E51"), "deep": hx("#1F1834"), "ink": hx("#120E1C"),
    "amber": hx("#FB9E58"), "gold": hx("#C9AA6A"), "peach": hx("#E3A589"),
    "fog": hx("#5A6882"), "cream": hx("#F4ECE1"), "nose": hx("#D98A8A"),
    "gold_dk": hx("#8C7240"), "fur_lt": hx("#3E3A66"), "fur_dk": hx("#272442"),
}

STYLES = [
    ("flat", "flat vector · on twos"),
    ("cutout", "cutout puppet rig · tweened"),
    ("ink", "hand-drawn ink · line boil"),
    ("shadow", "shadow puppet · nang yai"),
    ("pixel", "pixel art · 12 fps"),
]

# ---------------------------------------------------------------- maths


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def bez(p0, p1, p2, p3, n=28):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.asarray, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def egg(cx, cy, rx, rx_k, ry_up, ry_dn, n=64, taper=0.0):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    s, c = np.sin(th), np.cos(th)
    rx_t = rx + rx_k * s
    rx_t = rx_t * (1 - taper * np.clip(s, 0, 1))
    ry = np.where(s < 0, ry_up, ry_dn)
    return np.stack([cx + rx_t * c, cy + ry * s], 1)


def ell(cx, cy, rx, ry, n=40, rot=0.0):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    p = np.stack([rx * np.cos(th), ry * np.sin(th)], 1)
    if rot:
        p = p @ np.array([[math.cos(rot), math.sin(rot)], [-math.sin(rot), math.cos(rot)]])
    return p + [cx, cy]


def chaikin(pts, it=3):
    p = np.asarray(pts, float)
    for _ in range(it):
        q = 0.75 * p[:-1] + 0.25 * p[1:]
        r = 0.25 * p[:-1] + 0.75 * p[1:]
        p = np.vstack([p[:1], np.stack([q, r], 1).reshape(-1, 2), p[-1:]])
    return p


def taper(path, w0, w1):
    p = np.asarray(path, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    w = np.linspace(w0, w1, len(p))[:, None] / 2
    return np.vstack([p + nrm * w, (p - nrm * w)[::-1]])


def rot(pts, c, a):
    p = np.asarray(pts, float) - c
    ca, sa = math.cos(a), math.sin(a)
    return p @ np.array([[ca, sa], [-sa, ca]]) + c


# ---------------------------------------------------------------- timing


def beat(t):
    """The breath, per character-bible.md: settle 0-1, inhale 1-3, hold 3-3.3, exhale 3.3-5.5."""
    if t < 1:
        b = 0.0
    elif t < 3:
        b = ease((t - 1) / 2)
    elif t < 3.3:
        b = 1.0
    else:
        b = 1 - ease((t - 3.3) / 2.2)
    a = ease((t - 3.35) / 0.9)                      # wai → open-palm offering
    if t < 0.9:
        eyes = 0.45                                  # serene, half-closed
    elif t < 3.55:
        eyes = 0.45 * (1 - ease((t - 0.9) / 0.4))    # close on the inhale
    else:
        eyes = ease((t - 3.55) / 0.35)               # open, delighted, on the reveal
    tilt = 0.09 * ease((t - 3.9) / 0.9)              # curious head tilt after the reveal
    return dict(b=b, a=a, eyes=eyes, tilt=tilt)


# ---------------------------------------------------------------- rig

_rng = np.random.default_rng(7)


def _inside(pts, n, region):
    out = []
    while len(out) < n:
        x, y = _rng.uniform(-90, 90), _rng.uniform(-680, -380)
        if region(x, y):
            out.append((x, y))
    return np.array(out)


SPECKS = _inside(None, 46, lambda x, y: (x / 70) ** 2 + ((y + 525) / 140) ** 2 < 0.85
                 and abs(x) + abs(y + 575) > 40)
PERF = np.array([(x, y) for y in np.arange(-640, -390, 22) for x in np.arange(-80, 81, 22)
                 if (x / 66) ** 2 + ((y + 525) / 136) ** 2 < 0.8 and math.hypot(x, y + 575) > 42])
STARS = [(-330, -900), (-250, -1030), (-120, -1100), (60, -1120), (230, -1060), (330, -930),
         (380, -770), (-390, -740), (300, -560), (-330, -500)]


def rig(t, lag=0.0):
    """Return (shapes, info) in local coords: feet at (0,0), y up = negative, ~1100 tall."""
    k = beat(t)
    k2 = beat(max(0.0, t - lag))                       # secondary parts lag (overlap)
    b, a, rise = k["b"], k["a"], 10 * k["b"]
    S = []

    def add(role, pts, kind="fill", w=0.0, closed=True, z=0):
        S.append(dict(role=role, pts=np.asarray(pts, float), kind=kind, w=w, closed=closed))

    # tail (secondary motion)
    sway = 18 * math.sin(2 * math.pi * (t - lag) / 2.8) + 16 * k2["b"]
    tail = np.vstack([
        bez((30, -395), (190, -340 + sway), (320, -150 + sway * 0.5), (250, -40), 30),
        bez((250, -40), (215, 5), (160, -25), (185, -80 - sway * 0.3), 16)[1:]])
    add("fur_dk", taper(tail, 18, 4))
    # legs + feet
    for sx in (-1, 1):
        leg = chaikin([(sx * 40, -410), (sx * 64, -235), (sx * 42, -60), (sx * 70, -10)], 3)
        add("fur_dk", taper(leg, 60, 20))
        add("fur_dk", ell(sx * 62, -12, 42, 13))
    # torso + neck
    add("fur", egg(0, -525 - rise * 0.5, 71, 13, 140, 150))
    add("fur", [(-20, -745 - rise), (20, -745 - rise), (36, -640 - rise), (-36, -640 - rise)])
    for x, y in SPECKS:
        add("speck", ell(x, y - rise * 0.5, 2.3, 2.3, 8))
    hy = -575 - rise * 0.5
    for pts in ([(0, hy), (-22, hy - 30), (-30, hy - 52), (-55, hy - 70)],
                [(0, hy), (20, hy - 34), (36, hy - 50), (58, hy - 72)],
                [(0, hy), (-18, hy + 40), (-30, hy + 80), (-26, hy + 120)],
                [(0, hy), (16, hy + 46), (34, hy + 86), (44, hy + 130)],
                [(0, hy), (2, hy + 60), (-4, hy + 105)]):
        add("vein", chaikin(pts, 2), "stroke", 2.6, False)

    # head group (tilts about the neck)
    piv = np.array([0, -720 - rise])
    head = []

    def hadd(role, pts, kind="fill", w=0.0, closed=True):
        head.append(dict(role=role, pts=rot(np.asarray(pts, float) + [0, -rise], piv, k["tilt"]),
                         kind=kind, w=w, closed=closed))

    ear_up = 8 * k2["b"] + 6 * k2["a"]
    for sx in (-1, 1):
        hadd("fur", ell(sx * 94, -866 - ear_up, 62, 60))
        hadd("peach", ell(sx * 98, -864 - ear_up, 41, 40))
    hadd("fur", egg(0, -815, 78, 0, 62, 106, taper=0.55))
    e = k["eyes"]
    for sx in (-1, 1):
        cx, cy = sx * 30, -806
        if e < 0.05:
            hadd("eye_line", bez((cx - 11, cy), (cx - 5, cy + 6), (cx + 5, cy + 6), (cx + 11, cy), 10),
                 "stroke", 3.2, False)
        else:
            hadd("eye", ell(cx, cy + 4 * (1 - e), 9.5, 2 + 9.5 * e, 20))
            if e > 0.6:
                hadd("eye_hi", ell(cx + 3, cy - 4, 2.6, 2.6, 8))
            hadd("lid", bez((cx - 12, cy - 9 + 7 * (1 - e)), (cx - 4, cy - 13 + 7 * (1 - e)),
                           (cx + 4, cy - 13 + 7 * (1 - e)), (cx + 12, cy - 9 + 7 * (1 - e)), 10),
                 "stroke", 2.4, False)
    hadd("nose", ell(0, -712, 10, 7, 16))
    # whiskers: golden light, lift on the inhale (secondary)
    lift = 55 * k2["b"]
    for sx in (-1, 1):
        for j, (dx, dy, cl) in enumerate(((235, -55, 1.0), (265, 5, 0.8), (215, 60, 0.6))):
            p = bez((sx * 16, -726 + j * 6), (sx * 110, -740 + dy * 0.3 - lift * 0.2),
                    (sx * (dx - 40), -720 + dy - lift), (sx * dx, -750 + dy - lift * 1.1), 26)
            end = p[-1]
            th = np.linspace(0, -math.pi * 1.4 * cl, 14)
            r = 22 * cl
            curl = np.stack([end[0] + sx * r * np.sin(th) * -1, end[1] - r + r * np.cos(th)], 1)
            hadd("whisker", np.vstack([p, curl[1:]]), "stroke", 3.4 - j * 0.5, False)
    # chada crown
    hadd("gold", [(-60, -872), (60, -872), (56, -892), (-56, -892)])
    tiers = [(-52, -892, 42, -918), (-40, -918, 30, -944), (-28, -944, 18, -970), (-16, -970, 9, -996)]
    for x0, y0, x1, y1 in tiers:
        hadd("gold", [(x0, y0), (-x0, y0), (x1, y1), (-x1, y1)])
        hadd("gold_dk", [(x0 + 2, y0 - 1), (-x0 - 2, y0 - 1), (-x0 - 3, y0 - 5), (x0 + 3, y0 - 5)])
    hadd("gold", [(-8, -996), (0, -1105), (8, -996)])
    for sx in (-1, 1):
        hadd("gold", bez((sx * 58, -880), (sx * 74, -866), (sx * 74, -838), (sx * 62, -818), 12).tolist()
             + bez((sx * 62, -818), (sx * 60, -840), (sx * 52, -860), (sx * 50, -876), 10).tolist())
    for x in (-36, -12, 12, 36):
        hadd("jewel", ell(x, -882, 3.6, 3.6, 10))

    # arms (in front): wai → open-palm offering
    arms = []
    for sx in (-1, 1):
        Sh = np.array([sx * 66, -652 - rise])
        E = np.array([sx * (118 + 34 * a), -548 - 26 * a - rise * 0.6])
        Wr = np.array([sx * (14 + 226 * a), -622 - 30 * a - rise * 0.8])
        path = chaikin([Sh, E, Wr], 3)
        arms.append(dict(role="fur_lt", pts=taper(path, 34, 18), kind="fill", w=0, closed=True))
        d = (1 - a) * np.array([0, -1.0]) + a * np.array([sx * 0.55, -0.85])
        d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        palm = Wr + d * 12
        arms.append(dict(role="fur_lt", pts=ell(*palm, 12, 16, 16, rot=-math.atan2(d[0], -d[1])),
                         kind="fill", w=0, closed=True))
        for f in range(4):
            off = (f - 1.5) * (3.5 if a < 0.5 else 6.0)
            base = palm + d * 10 + n * off
            L = 30 - abs(f - 1.5) * 4
            curl = a * (0.6 + 0.25 * f) * -sx        # curled dance fingers when open
            tip_dir = rot([d], [0, 0], curl)[0]
            p = bez(base, base + d * L * 0.5, base + d * L * 0.8 + tip_dir * 6, base + tip_dir * L, 8)
            arms.append(dict(role="finger", pts=p, kind="stroke", w=6.0, closed=False))
    info = dict(heart=(0.0, hy), b=b, k=k, joints=[(-66, -652 - rise), (66, -652 - rise),
                (-40, -410), (40, -410), (-64, -235), (64, -235), (0, -720 - rise)])
    return S + head + arms, info


def fx(t):
    """Reveal FX shared by every style: ring from the heart + a constellation drawing itself."""
    r = t - 3.6
    out = dict(ring=None, stars=[], lines=0.0, flash=0.0)
    if r >= 0:
        out["ring"] = (60 + 700 * ease(r / 1.3) ** 0.8, clamp(1 - r / 1.4))
        out["flash"] = math.exp(-r * 5)
        for i, p in enumerate(STARS):
            s = ease((r - 0.08 * i) / 0.35)
            if s > 0:
                out["stars"].append((p, s))
        out["lines"] = clamp((r - 0.3) / 1.2)
    return out


MOTES = [(_rng.uniform(-500, 500), _rng.uniform(-1450, 80), _rng.uniform(0.6, 1.6), _rng.uniform(0, 6.28))
         for _ in range(26)]


def motes(t):
    out = []
    for x, y, sp, ph in MOTES:
        yy = (y - 22 * sp * t + 1600) % 1600 - 1520
        out.append((x + 14 * math.sin(t * 0.7 + ph), yy, 0.35 + 0.35 * math.sin(t * 1.3 + ph)))
    return out


# ---------------------------------------------------------------- drawing helpers

SC = 0.98
OX, OY = 540, 1480


def scr(p):
    return np.asarray(p) * SC + [OX, OY]


def path(ctx, pts, closed=True):
    pts = scr(pts)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if closed:
        ctx.close_path()


def glow(ctx, x, y, r, col, a, op=cairo.OPERATOR_ADD):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(0.35, col[0], col[1], col[2], a * 0.45)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.save()
    ctx.set_operator(op)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def vignette(ctx, amt):
    g = cairo.RadialGradient(W / 2, H * 0.55, H * 0.25, W / 2, H * 0.55, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.02, 0.01, 0.04, amt)
    ctx.set_source(g)
    ctx.paint()


def star4(ctx, x, y, r):
    ctx.move_to(x, y - r)
    for ang in range(1, 8):
        rr = r if ang % 2 == 0 else r * 0.22
        th = ang * math.pi / 4
        ctx.line_to(x + rr * math.sin(th), y - rr * math.cos(th))
    ctx.close_path()


def constellation(ctx, f, col, width, star_fn):
    pts = [scr(p) for p, _ in f["stars"]]
    if len(pts) > 1 and f["lines"] > 0:
        segs = len(pts) - 1
        drawn = f["lines"] * segs
        ctx.set_source_rgba(*col[:3], 0.55)
        ctx.set_line_width(width)
        ctx.move_to(*pts[0])
        for i in range(1, len(pts)):
            if drawn >= i:
                ctx.line_to(*pts[i])
            elif drawn > i - 1:
                q = pts[i - 1] + (pts[i] - pts[i - 1]) * (drawn - (i - 1))
                ctx.line_to(*q)
                break
        ctx.stroke()
    for (p, s) in f["stars"]:
        x, y = scr(p)
        star_fn(x, y, s)


ROLE_FLAT = {"fur": C["fur"], "fur_dk": C["fur_dk"], "fur_lt": C["fur_lt"], "peach": C["peach"],
             "gold": C["gold"], "gold_dk": C["gold_dk"], "jewel": C["fog"], "eye": C["ink"],
             "eye_hi": C["cream"], "nose": C["nose"], "speck": hx("#F4ECE1", 0.55),
             "vein": hx("#C9AA6A", 0.85), "whisker": C["gold"], "finger": C["fur_lt"],
             "eye_line": C["ink"], "lid": hx("#120E1C", 0.7)}


def draw_shapes(ctx, shapes, colors=ROLE_FLAT, wscale=1.0, minw=0.0, rim=None, rimw=5.0):
    for s in shapes:
        col = colors.get(s["role"])
        if col is None:
            continue
        if rim and s["kind"] == "fill" and s["role"] in ("fur", "fur_dk", "fur_lt"):
            ctx.set_source_rgba(*rim)
            ctx.set_line_width(rimw)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            path(ctx, s["pts"])
            ctx.stroke()
        ctx.set_source_rgba(*col)
        path(ctx, s["pts"], s["closed"])
        if s["kind"] == "fill":
            ctx.fill()
        else:
            ctx.set_line_width(max(minw, s["w"] * SC * wscale))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()


# ---------------------------------------------------------------- styles


def bg_flat(ctx):
    ctx.set_source_rgba(*C["deep"])
    ctx.paint()
    for cx, cy, r, a in ((180, 1520, 230, .30), (420, 1560, 200, .22), (760, 1500, 260, .30),
                         (980, 1580, 210, .22), (560, 1640, 300, .18), (90, 1700, 260, .18),
                         (150, 620, 120, .10), (300, 600, 90, .10), (880, 520, 140, .10)):
        ctx.set_source_rgba(*C["fog"][:3], a)
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(*C["ink"][:3], 0.7)
    ctx.save()
    ctx.translate(OX, OY)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, 200, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()


def heart_flat(ctx, info, f, steps=4):
    x, y = scr(info["heart"])
    I = 0.35 + 0.65 * info["b"] + 0.6 * f["flash"]
    for i in range(steps, 0, -1):
        rr = (14 + 34 * i * I)
        ctx.set_source_rgba(*C["amber"][:3], 0.13 * I)
        ctx.arc(x, y, rr, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(1, 0.86, 0.68, 1)
    ctx.arc(x, y, 9 + 4 * I, 0, 2 * math.pi)
    ctx.fill()


def style_flat(ctx, t, f_idx):
    tq = (f_idx // 2) * 2 / FPS                     # on twos
    shapes, info = rig(tq)
    f = fx(tq)
    bg_flat(ctx)
    for x, y, a in motes(tq):
        ctx.set_source_rgba(*C["cream"][:3], a * 0.5)
        ctx.arc(*scr((x, y)), 2.4, 0, 2 * math.pi)
        ctx.fill()
    if f["ring"]:
        r, a = f["ring"]
        ctx.set_source_rgba(*C["gold"][:3], a)
        ctx.set_line_width(10)
        ctx.arc(*scr(info["heart"]), r * SC, 0, 2 * math.pi)
        ctx.stroke()

    def st(x, y, s):
        ctx.set_source_rgba(*C["gold"])
        star4(ctx, x, y, 22 * s)
        ctx.fill()
    constellation(ctx, f, C["gold"], 3, st)
    draw_shapes(ctx, shapes, rim=hx("#5A6882", 0.75), rimw=5)
    draw_shapes(ctx, [s for s in shapes if s["role"] not in ("fur", "fur_dk", "fur_lt")])
    heart_flat(ctx, info, f)


def style_cutout(ctx, t, f_idx):
    shapes, info = rig(t, lag=0.18)
    f = fx(t)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *C["ink"])
    g.add_color_stop_rgba(1, *C["deep"])
    ctx.set_source(g)
    ctx.paint()
    # paper-cut fog layers with parallax drift
    for li, (base, amp, col, a, spd) in enumerate(((1320, 60, C["fog"], .22, 6), (1440, 50, C["fog"], .32, 10),
                                                    (1560, 40, C["fur_dk"], 1, 14))):
        off = spd * t
        pts = [(x, base + amp * math.sin((x + off) / 160 + li) + 0.5 * amp * math.sin((x - off) / 63 + li * 2))
               for x in range(-20, W + 40, 20)]
        for dx, dy, cc in ((8, 10, (0, 0, 0, 0.35)), (0, 0, (*col[:3], a))):
            ctx.move_to(-20 + dx, H)
            for x, y in pts:
                ctx.line_to(x + dx, y + dy)
            ctx.line_to(W + 40, H)
            ctx.close_path()
            ctx.set_source_rgba(*cc)
            ctx.fill()
    for x, y, a in motes(t):
        glow(ctx, *scr((x, y)), 7, C["cream"], a * 0.6)
    if f["ring"]:
        r, a = f["ring"]
        x, y = scr(info["heart"])
        for dx, col in ((6, (0, 0, 0, 0.35 * a)), (0, (*C["gold"][:3], a))):
            ctx.set_source_rgba(*col)
            ctx.set_line_width(12)
            ctx.arc(x + dx, y + dx, r * SC, 0, 2 * math.pi)
            ctx.stroke()

    def st(x, y, s):
        for dx, col in ((5, (0, 0, 0, .35)), (0, C["gold"])):
            ctx.set_source_rgba(*col)
            star4(ctx, x + dx, y + dx, 24 * s)
            ctx.fill()
    constellation(ctx, f, C["gold"], 3, st)
    # each part: drop shadow, fill, paper edge
    cols = dict(ROLE_FLAT)
    for s in shapes:
        col = cols.get(s["role"])
        if col is None:
            continue
        if s["kind"] == "fill" and s["role"] not in ("speck", "eye_hi", "jewel"):
            ctx.save()
            ctx.translate(7, 9)
            ctx.set_source_rgba(0, 0, 0, 0.32)
            path(ctx, s["pts"])
            ctx.fill()
            ctx.restore()
        draw_shapes(ctx, [s], cols)
        if s["kind"] == "fill" and s["role"] in ("fur", "fur_dk", "fur_lt", "gold"):
            ctx.set_source_rgba(1, 1, 1, 0.10)
            ctx.set_line_width(2)
            path(ctx, s["pts"])
            ctx.stroke()
    heart_flat(ctx, info, f, steps=0)
    x, y = scr(info["heart"])
    glow(ctx, x, y, 90 + 160 * info["b"] + 120 * f["flash"], C["amber"], 0.35 + 0.4 * info["b"])
    for jx, jy in info["joints"]:                   # brass pins at the pivots
        px, py = scr((jx, jy))
        ctx.set_source_rgba(*C["gold_dk"])
        ctx.arc(px, py, 6, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(*C["gold"])
        ctx.arc(px - 1.5, py - 1.5, 3, 0, 2 * math.pi)
        ctx.fill()


_grain = None


def grain_surface():
    global _grain
    if _grain is None:
        rng = np.random.default_rng(3)
        n = rng.normal(0, 1, (H // 2, W // 2))
        a = np.clip(n * 10 + 0, 0, 255).astype(np.uint8)
        img = np.zeros((H // 2, W // 2, 4), np.uint8)
        img[..., 0:3] = 255
        img[..., 3] = a
        img[..., 0:3] = (img[..., 0:3].astype(int) * a[..., None] // 255).astype(np.uint8)  # premultiply
        _grain = cairo.ImageSurface.create_for_data(bytearray(img.tobytes()), cairo.FORMAT_ARGB32, W // 2, H // 2)
    return _grain


def jitter(pts, seed, amp):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 4)
    k = np.arange(len(pts))
    j = np.stack([np.sin(k * 0.33 + ph[0]) * 0.6 + np.sin(k * 0.91 + ph[1]) * 0.4,
                  np.sin(k * 0.29 + ph[2]) * 0.6 + np.sin(k * 0.83 + ph[3]) * 0.4], 1)
    return pts + j * amp


def style_ink(ctx, t, f_idx):
    q = f_idx // 3                                    # on threes
    tq = q * 3 / FPS
    shapes, info = rig(tq)
    f = fx(tq)
    ctx.set_source_rgba(*C["deep"])
    ctx.paint()
    ctx.save()
    ctx.scale(2, 2)
    ctx.set_source_surface(grain_surface(), 0, 0)
    ctx.paint_with_alpha(0.5)
    ctx.restore()
    # loose fog strokes
    rng = np.random.default_rng(100 + q % 4)
    ctx.set_source_rgba(*C["fog"][:3], 0.35)
    ctx.set_line_width(3)
    for i in range(7):
        y = 1500 + i * 38
        ctx.move_to(60 + rng.uniform(-10, 10) + i * 20, y + rng.uniform(-4, 4))
        ctx.curve_to(300, y - 30 + rng.uniform(-6, 6), 700, y + 26, 1000 - i * 30, y + rng.uniform(-6, 6))
        ctx.stroke()
    for x, y, a in motes(tq):
        ctx.set_source_rgba(*C["cream"][:3], a * 0.6)
        ctx.arc(*scr((x, y)), 2.2, 0, 2 * math.pi)
        ctx.fill()
    # watercolour heart wash (under the linework)
    x, y = scr(info["heart"])
    I = 0.35 + 0.65 * info["b"] + 0.5 * f["flash"]
    wr = np.random.default_rng(200 + q % 3)
    for i in range(6):
        rr = (30 + 110 * I) * wr.uniform(0.6, 1.1)
        ctx.set_source_rgba(*C["amber"][:3], 0.10 * I)
        ctx.arc(x + wr.uniform(-12, 12), y + wr.uniform(-12, 12), rr, 0, 2 * math.pi)
        ctx.fill()
    seed = 1000 + q % 4                               # 4-drawing boil cycle
    # wash fills, slightly off-register
    for i, s in enumerate(shapes):
        if s["kind"] == "fill" and s["role"] in ("fur", "fur_dk", "fur_lt", "peach", "gold"):
            col = {"peach": C["peach"], "gold": C["gold"]}.get(s["role"], C["fur"])
            ctx.set_source_rgba(*col[:3], 0.55 if s["role"] in ("peach", "gold") else 0.85)
            ctx.save()
            ctx.translate(5, 4)
            path(ctx, jitter(s["pts"], seed + i * 7, min(3.0, 0.03 * float(np.ptp(s["pts"], 0).max()))))
            ctx.fill()
            ctx.restore()
    # linework
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for i, s in enumerate(shapes):
        r = s["role"]
        if r in ("speck", "jewel", "eye_hi"):
            continue
        ext = float(np.ptp(s["pts"], 0).max())
        pts = jitter(s["pts"], seed + i * 7, min(2.6, 0.03 * ext))
        if r in ("eye", "nose"):
            ctx.set_source_rgba(*C["cream"][:3], 0.95)
            path(ctx, pts)
            ctx.fill()
            continue
        col = C["gold"] if r in ("whisker", "vein", "gold", "gold_dk") else C["cream"]
        ctx.set_source_rgba(*col[:3], 0.9 if r != "vein" else 0.6)
        ctx.set_line_width({"whisker": 2.6, "vein": 1.6, "gold_dk": 1.4}.get(r, 3.2))
        path(ctx, pts, s["closed"])
        ctx.stroke()
    ctx.set_source_rgba(1, 0.86, 0.68, 1)
    ctx.arc(x, y, 7 + 4 * I, 0, 2 * math.pi)
    ctx.fill()
    if f["ring"]:
        r, a = f["ring"]
        c = ell(0, 0, r, r, 90) + info["heart"]
        ctx.set_source_rgba(*C["gold"][:3], a)
        ctx.set_line_width(3)
        path(ctx, jitter(c, seed, 5))
        ctx.stroke()

    def st(px, py, s):
        ctx.set_source_rgba(*C["cream"][:3], 0.95)
        ctx.set_line_width(2.6)
        rr = 16 * s
        ctx.move_to(px - rr, py + 1)
        ctx.line_to(px + rr, py - 1)
        ctx.move_to(px + 1, py - rr)
        ctx.line_to(px - 1, py + rr)
        ctx.stroke()
    constellation(ctx, f, C["cream"], 1.6, st)


def style_shadow(ctx, t, f_idx):
    shapes, info = rig(t, lag=0.1)
    f = fx(t)
    # backlit cloth screen
    ctx.set_source_rgba(*C["ink"])
    ctx.paint()
    g = cairo.RadialGradient(W / 2, 1000, 50, W / 2, 1000, 1050)
    lit = 1 + 0.08 * info["b"] + 0.25 * f["flash"]
    g.add_color_stop_rgba(0, min(1, 0.62 * lit), min(1, 0.70 * lit), min(1, 0.82 * lit), 1)
    g.add_color_stop_rgba(0.55, *C["fog"])
    g.add_color_stop_rgba(1, *C["deep"])
    ctx.set_source(g)
    ctx.rectangle(40, 180, W - 80, H - 360)
    ctx.fill()
    ctx.save()
    ctx.scale(2, 2)
    ctx.set_source_surface(grain_surface(), 0, 0)
    ctx.paint_with_alpha(0.35)
    ctx.restore()
    if f["ring"]:                                   # a ring of light on the cloth
        r, a = f["ring"]
        x, y = scr(info["heart"])
        ctx.set_source_rgba(*C["cream"][:3], 0.45 * a)
        ctx.set_line_width(16)
        ctx.arc(x, y, r * SC, 0, 2 * math.pi)
        ctx.stroke()

    def st(px, py, s):
        glow(ctx, px, py, 40 * s, C["cream"], 0.9, cairo.OPERATOR_OVER)
    constellation(ctx, f, C["cream"], 2, st)
    # puppet on its own layer so holes can be punched through
    pup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    p = cairo.Context(pup)
    black = {k: (0.03, 0.025, 0.05, 1) for k in ROLE_FLAT}
    black["speck"] = black["eye_hi"] = None
    black["vein"] = None
    draw_shapes(p, shapes, black)
    # rods: one main rod to the body, one to each hand
    p.set_source_rgba(0.03, 0.025, 0.05, 1)
    p.set_line_width(4)
    hx_, hy_ = scr(info["heart"])
    p.move_to(hx_, hy_ + 60)
    p.line_to(hx_ + 30, H)
    p.stroke()
    hands = [s for s in shapes if s["role"] == "fur_lt" and len(s["pts"]) == 16]
    for hs in hands:
        cx, cy = scr(hs["pts"].mean(0))
        p.set_line_width(3)
        p.move_to(cx, cy)
        p.line_to(cx * 0.6 + W * 0.2 + (cx - W / 2) * 0.3, H)
        p.stroke()
    # perforations (the leather is punched so light comes through)
    p.set_operator(cairo.OPERATOR_CLEAR)
    for x, y in PERF:
        p.arc(*scr((x, y - 5 * info["b"])), 3.6, 0, 2 * math.pi)
        p.fill()
    for s in shapes:
        if s["role"] in ("eye", "eye_line", "jewel", "gold_dk", "peach"):
            if s["role"] == "peach":
                for k in range(0, len(s["pts"]), 5):
                    p.arc(*scr(s["pts"][k] * 0.85 + s["pts"].mean(0) * 0.15), 3, 0, 2 * math.pi)
                    p.fill()
                continue
            path(p, s["pts"], s["closed"])
            if s["kind"] == "fill":
                p.fill()
            else:
                p.set_line_width(s["w"] * SC)
                p.stroke()
    p.arc(hx_, hy_, 20, 0, 2 * math.pi)
    p.fill()
    # soft penumbra then the crisp shadow
    ctx.save()
    ctx.translate(-W * 0.01, -H * 0.01)
    ctx.scale(1.02, 1.02)
    ctx.set_source_surface(pup, 0, 0)
    ctx.paint_with_alpha(0.25)
    ctx.restore()
    ctx.set_source_surface(pup, 0, 0)
    ctx.paint()
    I = 0.35 + 0.65 * info["b"] + 0.6 * f["flash"]
    ctx.set_source_rgba(*C["amber"])
    ctx.arc(hx_, hy_, 18, 0, 2 * math.pi)
    ctx.fill()
    glow(ctx, hx_, hy_, 60 + 120 * I, C["amber"], 0.5 * I)
    # dark wooden frame
    ctx.set_source_rgba(*C["ink"])
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(0, 0, W, H)
    ctx.rectangle(40, 180, W - 80, H - 360)
    ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)


PIX = 8


def style_pixel(ctx, t, f_idx):
    tq = math.floor(t * 12) / 12                      # 12 fps
    shapes, info = rig(tq)
    f = fx(tq)
    w, h = W // PIX, H // PIX
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_NONE)
    # dithered sky: ink → deep in bands with checkerboard seams
    arr = np.zeros((h, w, 4), np.uint8)
    bands = [C["ink"], C["deep"], C["fur_dk"], C["ink"]]
    yy, xx = np.mgrid[0:h, 0:w]
    v = yy / h * 2.2
    v = np.where(yy > h * 0.78, 2.6 + (yy - h * 0.78) / h * 2, v)
    bayer = np.array([[0, 2], [3, 1]]) / 4
    idx = np.clip(np.floor(v + bayer[yy % 2, xx % 2]), 0, 3).astype(int)
    for i, col in enumerate(bands):
        m = idx == i
        arr[m] = [int(col[2] * 255), int(col[1] * 255), int(col[0] * 255), 255]
    bgs = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, w, h)
    c.set_source_surface(bgs, 0, 0)
    c.paint()
    c.scale(1 / PIX, 1 / PIX)
    for x, y, a in motes(tq):
        if a > 0.4:
            c.set_source_rgba(*C["cream"])
            c.rectangle(*(scr((x, y)) // PIX * PIX), PIX, PIX)
            c.fill()
    if f["ring"]:
        r, a = f["ring"]
        if a > 0.15:
            c.set_source_rgba(*C["gold"])
            c.set_line_width(PIX * 1.2)
            c.arc(*scr(info["heart"]), r * SC, 0, 2 * math.pi)
            c.stroke()

    def st(px, py, sc):
        c.set_source_rgba(*C["gold"])
        px, py = px // PIX * PIX, py // PIX * PIX
        n = 1 if sc < 0.6 else 2
        c.rectangle(px - n * PIX, py, (2 * n + 1) * PIX, PIX)
        c.rectangle(px, py - n * PIX, PIX, (2 * n + 1) * PIX)
        c.fill()
    constellation(c, f, C["gold"], PIX, st)
    cols = dict(ROLE_FLAT)
    cols["speck"] = None
    cols["vein"] = C["gold"]
    cols["lid"] = None
    draw_shapes(c, shapes, cols, minw=PIX, rim=C["fog"], rimw=PIX * 2)
    draw_shapes(c, [s for s in shapes if s["role"] not in ("fur", "fur_dk", "fur_lt")], cols, minw=PIX)
    x, y = scr(info["heart"])
    I = 0.35 + 0.65 * info["b"] + 0.6 * f["flash"]
    for i, (rr, col) in enumerate(((14 + 70 * I, (*C["amber"][:3], 0.35)), (10 + 34 * I, C["amber"]),
                                   (10, (1, 0.86, 0.68, 1)))):
        c.set_source_rgba(*col)
        c.arc(x, y, rr, 0, 2 * math.pi)
        c.fill()
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w]
    big = np.ascontiguousarray(a.repeat(PIX, 0).repeat(PIX, 1))
    bs = cairo.ImageSurface.create_for_data(bytearray(big.tobytes()), cairo.FORMAT_ARGB32, W, H)
    ctx.set_source_surface(bs, 0, 0)
    ctx.paint()


RENDER = {"flat": style_flat, "cutout": style_cutout, "ink": style_ink, "shadow": style_shadow, "pixel": style_pixel}

# ---------------------------------------------------------------- frame


_labels = {}


def label_surface(i):
    if i not in _labels:
        img = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        font = ImageFont.truetype(FONT, 36)
        txt = f"{i + 1}/{len(STYLES)}  ·  {STYLES[i][1]}"
        tw = d.textlength(txt, font=font)
        for off, col in (((2, 3), (0, 0, 0, 170)), ((0, 0), (244, 236, 225, 235))):
            d.text(((W - tw) / 2 + off[0], 40 + off[1]), txt, font=font, fill=col)
        a = np.array(img).astype(np.uint16)
        pm = a.copy()
        pm[..., :3] = a[..., :3] * a[..., 3:4] // 255
        bgra = pm[..., [2, 1, 0, 3]].astype(np.uint8)
        _labels[i] = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, W, 120)
    return _labels[i]


def frame(i, f_idx):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    t = f_idx / FPS
    RENDER[STYLES[i][0]](ctx, t, f_idx)
    vignette(ctx, 0.35 + 0.25 * beat(t)["b"])
    ctx.set_source_surface(label_surface(i), 0, 210)
    ctx.paint()
    fade = min(1.0, f_idx / 6, (NF - 1 - f_idx) / 6)
    if fade < 1:
        ctx.set_source_rgba(0, 0, 0, 1 - max(0, fade))
        ctx.paint()
    surf.flush()
    return surf


def render_seg(i, outdir):
    tmp = os.path.join(outdir, f".seg{i:02d}.tmp.mp4")
    out = os.path.join(outdir, f"seg{i:02d}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
           "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f_idx in range(NF):
        pr.stdin.write(bytes(frame(i, f_idx).get_data()))
    pr.stdin.close()
    if pr.wait() == 0:
        os.replace(tmp, out)
        print("ok", out)
    else:
        sys.exit(f"ffmpeg failed on segment {i}")


if __name__ == "__main__":
    mode, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    if mode == "frames":
        times = [float(x) for x in os.environ.get("TIMES", "0.6,2.9,4.3").split(",")]
        which = [int(x) for x in sys.argv[3:]] or range(len(STYLES))
        for i in which:
            for tt in times:
                frame(i, int(tt * FPS)).write_to_png(os.path.join(outdir, f"s{i}_{tt:.1f}.png"))
    else:
        for i in [int(x) for x in sys.argv[3:]] or range(len(STYLES)):
            render_seg(i, outdir)
