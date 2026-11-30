"""Ep 3 sound auditions — all synthesized, reusing the ep 2 building blocks.

Writes WAVs to video-studio/episodes/ep03/sound/auditions/ and still-frame previews
(keyframes + sound) to preview/, so each cue can be judged against its shot.

    uv run --with numpy --with scipy --with pyloudnorm python video-studio/episodes/ep03/sound/make_ep03_sounds.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ep02" / "sound"))
import make_ep02_sounds as e2  # noqa: E402
from make_ep02_sounds import SR, bp, brown, env, grain, hp, insects, leaves, lp, mix, n, noise, pan, place, reverb, t  # noqa: E402

e2.OUT = HERE / "auditions"
RNG = np.random.default_rng(303)
KF = HERE.parent / "keyframes"
PREV = HERE / "preview"


def fade(x, fin=0.0, fout=0.0):
    x = x.copy()
    if fin:
        k = n(fin)
        x[:k] *= np.linspace(0, 1, k)[:, None]
    if fout:
        k = n(fout)
        x[-k:] *= np.linspace(1, 0, k)[:, None]
    return x


def jungle_bed(sec):
    """Dusk jungle: leaves, insects, a far bird now and then."""
    b = mix(leaves(sec, 0.9, 0.1), insects(sec, 0.5), lp(brown(sec), 300) * 0.08)
    for at in RNG.uniform(0.5, sec - 1, max(1, int(sec / 5))):
        place(b, pan(e2.bird(RNG.uniform(2400, 3400)), RNG.uniform(-0.8, 0.8)) * 0.12, at)
    return b


def eyes_ignite(sec=6.0):
    """Dry: the dread under the guardian's eyes. Sub swell + stone grind + a cold glass tone on ignition (at 1.0 s)."""
    x = np.zeros((n(sec), 2))
    tt = t(sec)
    # sub drone, two close pitches beating, swelling in
    sub = (np.sin(2 * np.pi * 41 * tt) + 0.7 * np.sin(2 * np.pi * 43.3 * tt) + 0.25 * np.sin(2 * np.pi * 82 * tt))
    sub *= np.clip(tt / 1.6, 0, 1) ** 1.5 * np.clip((sec - tt) / 1.8, 0, 1)
    x += pan(sub, 0) * 0.55
    # stone grind: slow, low, gritty (the head "wakes"), 0.2–1.6 s
    g = lp(bp(noise(1.6), 60, 700), 500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * t(1.6))))[:, None]
    g *= np.sin(np.pi * t(1.6) / 1.6)[:, None] ** 2
    place(x, g * 0.45, 0.2)
    # ignition: short reversed-air rush into a cold inharmonic glass tone with slow vibrato
    rush = bp(noise(0.9), 1500, 8000) * (t(0.9) / 0.9)[:, None] ** 3 * 0.25
    place(x, rush, 0.1)
    ig = 1.0
    tg = t(sec - ig)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 4.2 * tg)
    tone = sum(a * np.sin(2 * np.pi * f * vib * tg) for f, a in [(1180, 1.0), (1693, 0.6), (2311, 0.35), (590, 0.5)])
    tone *= np.minimum(1, tg / 0.04) * np.exp(-tg / 2.8)
    tone = pan(tone, 0.25) + pan(np.roll(tone, n(0.011)), -0.25)
    place(x, tone * 0.16, ig)
    # tiny electric shimmer on the ignite (they're machines inside)
    zz = bp(noise(0.5), 5000, 9000) * env(0.5, 0.005, 0.12)[:, None] * 0.15
    place(x, zz, ig)
    return fade(reverb(x, 3.0, 0.35, 3500), 0.02, 0.8)


def guardian_shot(sec=8.0, ig=5.5):
    """Shot 8 in context: jungle bed; insects cut out 0.4 s before the eyes light; dread; the bed creeps back faintly."""
    bed = jungle_bed(sec)
    gate = np.ones(n(sec))
    a, b = n(ig - 0.4), n(ig - 0.1)
    gate[a:b] = np.linspace(1, 0.08, b - a)
    gate[b:] = 0.08
    back = n(sec - 1.5)
    gate[back:] = np.linspace(0.08, 0.3, n(sec) - back)
    x = bed * gate[:, None]
    place(x, eyes_ignite(sec - (ig - 1.0)) * 1.0, ig - 1.0)
    return fade(x, 0.4, 0.4)


def omen(sec=4.5):
    """Dry, v2: the guardian's eyes as an omen. Starts AT the ignition; a pre-swell is placed separately.
    Sub boom with falling pitch, a dissonant low drone (minor second + tritone), two slow heart thuds,
    a cold detuned glass tritone, and a faint far-off big-cat growl in the tail (the leopard ahead)."""
    x = np.zeros((n(sec), 2))
    tt = t(sec)
    # sub boom: pitch falls 62 -> 30 Hz
    f = 30 + 32 * np.exp(-tt / 0.5)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 1.8)
    x += pan(boom, 0) * 0.9
    thud = lp(grain(0.09, 30, 300), 200) * 1.2
    place(x, pan(thud, 0), 0.0)
    # dissonant drone: 55, 58.3 (minor 2nd), 77.8 (tritone), slightly detuned L/R, swelling in
    sw = np.clip(tt / 1.2, 0, 1) ** 2 * np.clip((sec - tt) / 1.5, 0, 1)
    def tone(fr, det):
        ph = 2 * np.pi * fr * tt
        return np.sin(ph) + 0.5 * np.sin(2 * ph + 0.3) + 0.25 * np.sin(3 * ph + 1.1)
    l = tone(55, 0) + 0.8 * tone(58.3, 0) + 0.5 * tone(77.8, 0)
    r = tone(55.4, 0) + 0.8 * tone(58.0, 0) + 0.5 * tone(78.3, 0)
    dr = np.stack([l, r], axis=1) * sw[:, None]
    x += lp(dr, 420) * 0.22
    # two slow heart thuds
    for at in (1.3, 2.25):
        place(x, pan(lp(grain(0.12, 30, 160), 120) * 1.4, 0), at)
        place(x, pan(lp(grain(0.09, 30, 140), 110) * 0.9, 0), at + 0.28)
    # cold glass tritone, detuned, slow wobble
    vib = 1 + 0.006 * np.sin(2 * np.pi * 3.3 * tt)
    gl = (np.sin(2 * np.pi * 880 * vib * tt) + 0.7 * np.sin(2 * np.pi * 1244.5 * vib * tt + 0.4)
          + 0.3 * np.sin(2 * np.pi * 1251 * tt))
    gl *= np.minimum(1, tt / 0.03) * np.exp(-tt / 2.6)
    x += (pan(gl, 0.3) + pan(np.roll(gl, n(0.013)), -0.3)) * 0.06
    place(x, bp(noise(0.4), 5000, 9000) * env(0.4, 0.004, 0.1)[:, None] * 0.12, 0.0)
    # far-off growl in the tail: low noise, irregular 22-28 Hz amplitude flutter, panned to the path ahead
    gsec = 1.8
    gt = t(gsec)
    flutter = 0.55 + 0.45 * np.sin(2 * np.pi * (22 + 6 * np.sin(2 * np.pi * 0.7 * gt)) * gt)
    gr = bp(noise(gsec, 1)[:, 0], 70, 320) * flutter * np.sin(np.pi * gt / gsec) ** 1.5
    place(x, pan(gr, -0.45) * 0.55, sec - gsec - 0.2)
    return fade(reverb(x, 3.5, 0.4, 2500), 0.0, 1.0)


def pre_swell(sec=1.6):
    """Reversed-cymbal style rise into the ignition."""
    tt = t(sec)
    sw = bp(noise(sec), 300, 6000) * (tt / sec)[:, None] ** 4
    rise = np.sin(2 * np.pi * np.cumsum(40 + 25 * tt / sec) / SR) * (tt / sec) ** 3
    return sw * 0.35 + pan(rise, 0) * 0.3


def guardian_shot_v2(sec=9.5, ig=5.5):
    """Shot 8 v2 in context (9.5 s: 8 s shot + 1.5 s tail to ring under the cut into shot 9).
    Insects cut out 0.6 s before the eyes light; the forest stays silent after."""
    bed = jungle_bed(sec)
    gate = np.ones(n(sec))
    a, b = n(ig - 0.6), n(ig - 0.35)
    gate[a:b] = np.linspace(1, 0.0, b - a)
    gate[b:] = 0.0
    x = bed * gate[:, None]
    place(x, pre_swell(1.6), ig - 1.6)
    place(x, omen(sec - ig), ig)
    return fade(x, 0.4, 0.6)


# ---------- double bass (synth) ----------
def bass_body(x):
    """Rough double-bass body: resonances near 100, 230 and 450 Hz over a dark top end."""
    return lp(x, 3200) * 0.5 + bp(x, 80, 130) * 1.2 + bp(x, 200, 270) * 0.9 + bp(x, 400, 520) * 0.5


def bowed(f0, sec, attack=0.8, release=0.8, vib=0.003, trem=0.0, ponticello=0.0):
    """Arco double bass: additive harmonics with jitter, slow vibrato, bow noise, body resonance. Mono."""
    tt = t(sec)
    v = 1 + vib * np.sin(2 * np.pi * 5.0 * tt + RNG.uniform(0, 6)) * np.clip(tt / 1.0, 0, 1)
    ph = 2 * np.pi * np.cumsum(f0 * v) / SR
    x = np.zeros(len(tt))
    for k in range(1, 40):
        if f0 * k > 6000:
            break
        a = (1 / k) * (1 + 0.15 * RNG.standard_normal()) * (1.0 + ponticello * (k > 6) * 1.5)
        x += a * np.sin(k * ph + RNG.uniform(0, 6))
    bow = bp(RNG.standard_normal(len(tt)), 900 if ponticello else 400, 5000) * (0.06 + 0.25 * ponticello)
    x = x / 4 + bow
    envl = np.clip(tt / attack, 0, 1) ** 1.5 * np.clip((sec - tt) / release, 0, 1)
    if trem:
        envl *= 0.65 + 0.35 * np.sin(2 * np.pi * trem * tt) ** 2
    return bass_body(x * envl)


def pizz(f0, sec=2.5, bright=0.6):
    """Plucked double bass via Karplus-Strong, processed one period at a time. Mono."""
    N = int(SR / f0)
    total = n(sec)
    y = np.zeros(total + N + 1)
    burst = RNG.uniform(-1, 1, N)
    burst = lp(burst, 300 + 1500 * bright, order=1)
    y[:N] = burst
    decay = 0.996
    i = N
    while i < total:
        j = min(i + N, total)
        prev = y[i - N:j - N + 1]
        y[i:j] = decay * 0.5 * (prev[:-1] + prev[1:])[: j - i]
        i = j
    out = y[:total] * np.exp(-t(sec) / (sec / 2.5))
    thump = lp(grain(0.05, 30, 200), 150) * 0.8
    out[: len(thump)] += thump
    return bass_body(out)


def omen_bass(sec=4.5):
    """Dry, v3: the omen on double basses, from the ignition on.
    Low pizz E1 on the ignition; two basses bowing E1 + F1 (a grinding minor second) swelling in,
    a third on B-flat 1 in slow tremolo (the tritone); two pizz heart-beats (E1, then E-flat 1);
    a faint fizz on the eyes; the far-off growl in the tail."""
    x = np.zeros((n(sec), 2))
    place(x, pan(pizz(41.2, 3.0, 0.7), 0) * 1.4, 0.0)
    place(x, pan(bowed(41.2, sec - 0.3, attack=1.2, release=1.2, vib=0.002), -0.35) * 1.0, 0.25)
    place(x, pan(bowed(43.65, sec - 0.5, attack=1.6, release=1.2, vib=0.0025), 0.35) * 0.9, 0.45)
    place(x, pan(bowed(58.27, sec - 1.0, attack=1.4, release=1.0, vib=0.002, trem=3.5, ponticello=0.4), 0.0) * 0.45, 0.9)
    place(x, pan(pizz(41.2, 1.2, 0.4), 0) * 0.9, 1.3)
    place(x, pan(pizz(38.9, 1.2, 0.4), 0) * 0.9, 2.25)
    place(x, bp(noise(0.4), 5000, 9000) * env(0.4, 0.004, 0.1)[:, None] * 0.08, 0.0)
    gsec = 1.8
    gt = t(gsec)
    flutter = 0.55 + 0.45 * np.sin(2 * np.pi * (22 + 6 * np.sin(2 * np.pi * 0.7 * gt)) * gt)
    gr = bp(noise(gsec, 1)[:, 0], 70, 320) * flutter * np.sin(np.pi * gt / gsec) ** 1.5
    place(x, pan(gr, -0.45) * 0.45, sec - gsec - 0.2)
    return fade(reverb(x, 3.0, 0.3, 3000), 0.0, 1.0)


def bass_swell(sec=1.8):
    """Into the ignition: a bowed bass from nothing, sul ponticello scratch rising."""
    b = bowed(41.2, sec, attack=sec, release=0.05, vib=0.0, ponticello=1.0)
    b *= (t(sec) / sec) ** 2
    return pan(b, 0) * 0.9


def guardian_shot_v3(sec=9.5, ig=5.5):
    """Shot 8 v3 (double bass) in context, 9.5 s with a 1.5 s tail under the cut into shot 9."""
    bed = jungle_bed(sec)
    gate = np.ones(n(sec))
    a, b = n(ig - 0.6), n(ig - 0.35)
    gate[a:b] = np.linspace(1, 0.0, b - a)
    gate[b:] = 0.0
    x = bed * gate[:, None]
    place(x, bass_swell(1.8), ig - 1.8)
    place(x, omen_bass(sec - ig), ig)
    return fade(x, 0.4, 0.6)


def bowed_curve(fcurve, attack=0.8, release=1.0, vib=0.003, swell=0.35, tasto=0.6, harmonics=24):
    """Arco bass on a pitch curve (array of Hz per sample): slow swells, rough bow, sul tasto darkening. Mono."""
    sec = len(fcurve) / SR
    tt = t(sec)
    v = 1 + vib * np.sin(2 * np.pi * 4.6 * tt + RNG.uniform(0, 6)) * np.clip(tt / 1.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(fcurve * v) / SR
    x = np.zeros(len(tt))
    for k in range(1, harmonics + 1):
        a = (1 / k ** (1 + tasto)) * (1 + 0.2 * RNG.standard_normal())
        x += a * np.sin(k * ph + RNG.uniform(0, 6))
    bowpress = smooth_lfo_1d(sec, 1.2)
    bow = bp(RNG.standard_normal(len(tt)), 500, 4000) * (0.05 + 0.08 * bowpress)
    x = x / 2.5 * (0.85 + 0.15 * bowpress) + bow
    envl = np.clip(tt / attack, 0, 1) ** 1.6 * np.clip((sec - tt) / release, 0, 1)
    envl *= (1 - swell) + swell * smooth_lfo_1d(sec, 0.6)
    return bass_body(x * envl)


def smooth_lfo_1d(sec, rate):
    return e2.smooth_lfo(sec, rate, 1.0)[:, 0]


def glide(segs):
    """segs: list of (seconds, f_start, f_end) -> pitch curve with smooth glides."""
    parts = []
    for d, a, b in segs:
        k = n(d)
        w = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
        parts.append(a + (b - a) * w)
    return np.concatenate(parts)


def omen_ref(sec=6.5, ig=2.0):
    """Dry, v4, shaped on the reference (DOUBLE_BASS_PLUS_FX__CREEPY, 0:07-0:16).
    A low E2 pedal (~80 Hz, wavering a little flat) from the start; at `ig` (the eyes) a bowed bass enters higher
    on E3 with B3 above, faint glassy harmonics; after ~1.7 s it slides down to D3, grinding against the E pedal,
    swells to the loudest point, then fades. Slow swells, rough bow, large room; no plucks, no booms."""
    x = np.zeros((n(sec), 2))
    ped = glide([(sec * 0.4, 80.5, 78.5), (sec * 0.3, 78.5, 81.0), (sec * 0.3, 81.0, 79.0)])
    place(x, pan(bowed_curve(ped, attack=1.8, release=1.8, vib=0.002, swell=0.4, tasto=0.9), 0) * 0.32, 0.0)
    up = sec - ig
    hi = glide([(1.7, 164.8, 164.8), (0.6, 164.8, 146.8), (up - 2.3, 146.8, 146.0)])
    place(x, pan(bowed_curve(hi, attack=0.35, release=1.6, vib=0.004, swell=0.3, tasto=0.4), -0.25) * 0.9, ig)
    fifth = glide([(1.9, 246.9, 246.9), (up - 1.9, 246.9, 246.9)])
    place(x, pan(bowed_curve(fifth, attack=0.5, release=1.0, vib=0.003, swell=0.4, tasto=0.6), 0.3) * 0.35, ig + 0.15)
    tt = t(up)
    hm = (np.sin(2 * np.pi * 415.3 * tt) + 0.6 * np.sin(2 * np.pi * 576 * tt + 1.0)) * np.clip(tt / 0.6, 0, 1) * np.exp(-tt / 2.0)
    place(x, pan(hm, 0.45) * 0.05, ig)
    gsec = 1.6
    gt = t(gsec)
    flutter = 0.55 + 0.45 * np.sin(2 * np.pi * (22 + 6 * np.sin(2 * np.pi * 0.7 * gt)) * gt)
    gr = bp(noise(gsec, 1)[:, 0], 70, 320) * flutter * np.sin(np.pi * gt / gsec) ** 1.5
    place(x, pan(gr, -0.45) * 0.25, sec - gsec - 0.3)
    return fade(reverb(x, 4.0, 0.42, 2800), 0.3, 1.4)


def guardian_shot_v4(sec=10.0, ig=5.5):
    """Shot 8 v4 in context, 10 s (8 s shot + 2 s tail under the cut into shot 9). The forest drains to silence
    as the low pedal creeps in 2 s before the eyes; the higher bass enters on the eyes."""
    bed = jungle_bed(sec)
    gate = np.ones(n(sec))
    a, b = n(ig - 1.6), n(ig - 0.2)
    gate[a:b] = np.linspace(1, 0.0, b - a) ** 2
    gate[b:] = 0.0
    x = bed * gate[:, None]
    place(x, omen_ref(sec - (ig - 2.0), 2.0), ig - 2.0)
    return fade(x, 0.4, 0.8)


DRUM = HERE / "sources" / "ominous-drum-96571.wav"  # freesound_community "ominous drum" 96571, supplied by Boštjan
DRUM_HIT = 1.995  # seconds into the file where the hit lands (two onset measurements averaged)


def guardian_into_rustle(shot8=8.0, shot9=6.0, ig=5.5, rustle_at=4.6):
    """Shots 8 -> 9 -> (10): the v4 omen plays on through shot 9 under the carefree stroll and is cut off by the
    bush rustle (4.6 s into shot 9). The forest is silent after the eyes; in shot 9 a thin bed creeps back,
    then drops away again after the rustle. Total = shot8 + shot9 + 1.5 s into shot 10."""
    sec = shot8 + shot9 + 1.5
    r = shot8 + rustle_at
    bed = jungle_bed(sec)
    gate = np.zeros(n(sec))
    gate[: n(ig - 1.6)] = 1.0
    a, b = n(ig - 1.6), n(ig - 0.2)
    gate[a:b] = np.linspace(1, 0.0, b - a) ** 2
    c, d = n(shot8), n(r)
    gate[c:d] = np.linspace(0.0, 0.25, d - c)
    gate[d:] = 0.12
    x = bed * gate[:, None]
    om = omen_ref(r - (ig - 2.0) + 0.05, 2.0)
    k = n(0.12)
    om[-k:] *= np.linspace(1, 0, k)[:, None]
    place(x, om, ig - 2.0)
    rr = bush_rustle()
    bed_rms = np.sqrt((bed ** 2).mean())
    place(x, rr * (24 * bed_rms / (np.abs(rr).max() + 1e-9)), r)
    return fade(x, 0.4, 0.5)


# ---------- 1:00+ (shots 9-12) extras ----------
def rustle_burst(dur=0.6, level=1.0, p=0.5):
    """A short leafy thrash: sparse crackle in leaves plus a soft low body. Stereo."""
    b = bp(noise(dur, 1)[:, 0], 900, 7000) * (0.3 + (RNG.random(n(dur)) > 0.5))
    b = lp(b, 6500) * env(dur, 0.01, dur / 3)
    body = lp(grain(dur * 0.5, 80, 500), 400)
    x = np.zeros(n(dur))
    x += b
    x[: len(body)] += body * 0.4
    return pan(x, p) * level


def rustles_in_thicket(sec=6.6, times=(0.5, 1.6, 2.4, 3.9, 5.2)):
    """Shot 10: the bush keeps stirring; bursts timed to the leaves flicking up, getting closer and bigger."""
    x = np.zeros((n(sec), 2))
    for i, at in enumerate(times):
        place(x, rustle_burst(RNG.uniform(0.35, 0.7), 0.35 + 0.15 * i, RNG.uniform(0.2, 0.6)), at)
    return x


def feather_rattle(dur=1.4):
    """Peafowl train shiver: fast quill rattle (~24 Hz) with an airy whoosh as the fan opens. Stereo."""
    tt = t(dur)
    rate = 24 + 4 * np.sin(2 * np.pi * 1.3 * tt)
    am = (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR)) ** 3
    q = bp(noise(dur, 1)[:, 0], 2500, 9000) * am * np.sin(np.pi * tt / dur) ** 0.7
    whoosh = bp(noise(dur, 1)[:, 0], 400, 2500) * np.sin(np.pi * tt / dur) ** 2 * 0.3
    return pan(q * 0.8 + whoosh, 0.15)


def big_cat_growl(dur=2.2, level=1.0):
    """Low growl: band-limited noise with an irregular 20-30 Hz flutter and a pitch-ish resonance, swelling. Stereo."""
    tt = t(dur)
    flutter = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(22 + 7 * np.sin(2 * np.pi * 0.9 * tt)) / SR)
    g = bp(noise(dur, 1)[:, 0], 60, 380) * flutter + bp(noise(dur, 1)[:, 0], 90, 140) * 0.8 * flutter
    g *= np.sin(np.pi * tt / dur) ** 1.2
    return pan(g, -0.1) * level


def snarl_hiss(dur=0.9):
    tt = t(dur)
    h = bp(noise(dur, 1)[:, 0], 1500, 6000) * np.clip(tt / 0.05, 0, 1) * np.exp(-tt / 0.35)
    low = bp(noise(dur, 1)[:, 0], 70, 300) * np.exp(-tt / 0.5) * 0.8
    return pan(h * 0.6 + low, -0.1)


def heartbeat(sec, start_bpm=70, end_bpm=110, level=0.6):
    x = np.zeros((n(sec), 2))
    at = 0.0
    while at < sec - 0.4:
        bpm = start_bpm + (end_bpm - start_bpm) * at / sec
        place(x, pan(lp(grain(0.10, 30, 160), 120), 0) * level, at)
        place(x, pan(lp(grain(0.08, 30, 140), 110), 0) * level * 0.6, at + 0.22)
        at += 60 / bpm
    return x


def big_cat_roar(dur=2.4):
    """A leopard-sized roar: a rough, pitched growl swelling into an open-mouthed roar and breaking off.
    Harmonic source on a rising-then-falling pitch (90 -> 170 -> 110 Hz) with heavy jitter and 30 Hz roughness,
    shaped by two moving formants, plus breath noise; a low chest thump at the onset. Stereo."""
    tt = t(dur)
    f0 = 90 + 80 * np.sin(np.pi * np.clip(tt / (dur * 0.75), 0, 1)) ** 0.8 - 20 * np.clip((tt - dur * 0.6) / (dur * 0.4), 0, 1)
    f0 *= 1 + 0.03 * e2.smooth_lfo(dur, 12, 1.0)[:, 0]
    ph = 2 * np.pi * np.cumsum(f0) / SR
    src = sum((1 / k) * np.sin(k * ph + RNG.uniform(0, 6)) for k in range(1, 30))
    rough = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * np.cumsum(28 + 6 * e2.smooth_lfo(dur, 3, 1.0)[:, 0]) / SR))
    src = src * rough + bp(RNG.standard_normal(len(tt)), 300, 3000) * 0.6
    open_ = np.clip(tt / (dur * 0.35), 0, 1)
    v = bp(src, 200, 600) * (1.0 - 0.4 * open_) + bp(src, 600, 1400) * (0.3 + 0.9 * open_) + bp(src, 1400, 3200) * 0.25 * open_
    envl = np.clip(tt / 0.12, 0, 1) ** 1.5 * np.clip((dur - tt) / 0.5, 0, 1) ** 1.2
    envl *= 0.55 + 0.45 * np.clip(tt / (dur * 0.4), 0, 1)
    x = pan(v * envl, -0.1)
    thump = lp(grain(0.12, 30, 200), 160) * 1.5
    x[: len(thump)] += pan(thump, 0)
    return reverb(x / (np.abs(x).max() + 1e-9), 2.2, 0.3, 4000)


def leopard_cut(pre=3.0, shot=8.0):
    """Shots 11 -> 12: the drum's rising swell starts under the end of the peafowl shot; the hit lands exactly on
    the cut to the leopard; its low ring carries the stare. The jungle bed drops away on the hit and creeps back
    faintly at the end. Timeline: 0 = `pre` s before the cut; total = pre + shot."""
    sec = pre + shot
    sr, d = wavfile.read(DRUM)
    d = d.astype(float) / 32768.0
    bed = jungle_bed(sec)
    gate = np.ones(n(sec))
    cut = n(pre)
    gate[cut:] = 0.1
    back = n(sec - 2.0)
    gate[back:] = np.linspace(0.1, 0.35, n(sec) - back)
    x = bed * gate[:, None] * 0.6
    start = pre - DRUM_HIT
    if start >= 0:
        place(x, d * 2.2, start)
    else:
        place(x, d[n(-start):] * 2.2, 0.0)
    return fade(x, 0.3, 1.2)


def bush_rustle():
    """Dry: a sudden close thrash in a bush, right of frame, with a twig snap. ~1.4 s."""
    x = np.zeros((n(1.6), 2))
    snap = mix(grain(0.012, 1500, 7000) * 1.0, lp(grain(0.03, 150, 900), 600) * 0.6)
    place(x, pan(snap, 0.6), 0.0)
    burst = bp(noise(1.1, 1)[:, 0], 900, 7000) * (0.3 + (RNG.random(n(1.1)) > 0.5))
    burst = lp(burst, 6000) * env(1.1, 0.008, 0.4) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * t(1.1))))
    place(x, pan(burst, 0.55) * 0.8, 0.03)
    for at in (0.05, 0.12, 0.22):
        place(x, pan(lp(grain(0.05, 100, 600), 400), 0.5) * 0.5, at)
    return reverb(x, 0.8, 0.12, 6000)


def stroll_then_rustle(sec=6.0, at=4.6):
    """Shot 9 in context: calm stroll in the bed, the rustle at 4.6 s, insects drop out after it (cut to shot 10 on the sound)."""
    bed = jungle_bed(sec)
    gate = np.ones(n(sec))
    a = n(at + 0.05)
    gate[a:] = np.linspace(1, 0.25, n(sec) - a)
    x = bed * gate[:, None]
    r = bush_rustle()
    bed_rms = np.sqrt((bed ** 2).mean())
    place(x, r * (24 * bed_rms / (np.abs(r).max() + 1e-9)), at)  # rustle peaks ~27 dB over the bed RMS
    return fade(x, 0.3, 0.2)


def preview(name, audio, frames):
    """frames: list of (jpg, start_s, end_s, xfade_s) — still images timed to the audio."""
    PREV.mkdir(exist_ok=True)
    ins, filt, last = [], [], None
    for i, (jpg, s, e, xf) in enumerate(frames):
        ins += ["-loop", "1", "-t", f"{e - s + (xf or 0)}", "-i", str(KF / jpg)]
        filt.append(f"[{i}:v]scale=720:1280,setsar=1,fps=30[v{i}]")
    cur = "v0"
    for i in range(1, len(frames)):
        s = frames[i][1]
        xf = frames[i][3]
        kind = "fade" if xf else "fade"
        dur = xf if xf else 0.04
        filt.append(f"[{cur}][v{i}]xfade=transition={kind}:duration={dur}:offset={s - dur}[x{i}]")
        cur = f"x{i}"
    total = frames[-1][2]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-i", str(e2.OUT / audio),
                    "-filter_complex", ";".join(filt), "-map", f"[{cur}]", "-map", f"{len(frames)}:a",
                    "-t", f"{total}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    str(PREV / name)], check=True)
    print("wrote preview/" + name)


def main():
    e2.save("01-guardian-eyes-dry.wav", eyes_ignite(), -18)
    e2.save("02-guardian-eyes-shot8.wav", guardian_shot(), -18)
    e2.save("05-guardian-omen-dry.wav", omen(), -18)
    e2.save("06-guardian-omen-shot8.wav", guardian_shot_v2(), -18)
    e2.save("07-guardian-omen-bass-dry.wav", omen_bass(), -18)
    e2.save("08-guardian-omen-bass-shot8.wav", guardian_shot_v3(), -18)
    e2.save("09-guardian-omen-ref-dry.wav", omen_ref(), -20)
    e2.save("10-guardian-omen-ref-shot8.wav", guardian_shot_v4(), -20)
    e2.save("12-guardian-omen-into-rustle-shots8-10.wav", guardian_into_rustle(), -20)
    e2.save("13-leopard-roar-dry.wav", big_cat_roar(), -16)
    e2.save("11-leopard-drum-shot11-12.wav", leopard_cut(), -18)
    e2.save("03-bush-rustle-dry.wav", bush_rustle(), -16)
    e2.save("04-stroll-rustle-shot9.wav", stroll_then_rustle(), -18)
    # shot 8: dark eyes, crossfade to lit eyes as the tone hits (4.5 s)
    preview("shot08-guardian-eyes.mp4", "02-guardian-eyes-shot8.wav",
            [("s1b-8-eyes-dim-v4.jpg", 0, 5.5, None), ("s1b-8-eyes-lit-v5.jpg", 5.5, 8.0, 0.6)])
    # shots 9 -> 10: stroll, cut on the rustle to the crouch
    preview("shot09-10-rustle.mp4", "04-stroll-rustle-shot9.wav",
            [("s1b-2-carefree-v2.jpg", 0, 4.65, None), ("s1b-3-rustle-v3.jpg", 4.65, 6.0, None)])


if __name__ == "__main__":
    main()
