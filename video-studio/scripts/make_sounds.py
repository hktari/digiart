"""Generate the mascot's sound kit (all synthesized, no licensing needed).

Outputs to brand/mascot/sound/:
  chime.wav             signature bell, ~4 s
  breath.wav            one inhale + exhale, ~4.2 s
  ambience-night.wav    30 s seamless loop: distant city hum + air
  intro-sting.wav       breath-in rising into the chime, ~5.5 s
  materialize.wav       Tac arriving in a world: one soft tick per resolution step, rising, ~1.4 s
  dematerialize.wav     Tac leaving: the same ticks falling, ~1.0 s

Run from the repo root:  uv run --with numpy --with scipy python video-studio/scripts/make_sounds.py
"""

from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48_000
OUT = Path(__file__).resolve().parents[2] / "brand" / "mascot" / "sound"
RNG = np.random.default_rng(29)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def bandpass(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lowpass(x, hi, order=4):
    return sosfilt(butter(order, hi, btype="low", fs=SR, output="sos"), x)


def norm(x, peak_db=-3.0):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)


def save(name, x):
    OUT.mkdir(parents=True, exist_ok=True)
    stereo = x if x.ndim == 2 else np.stack([x, x], axis=1)
    wavfile.write(OUT / name, SR, (np.clip(stereo, -1, 1) * 32767).astype(np.int16))
    print("wrote", OUT / name, f"{len(stereo) / SR:.2f}s")


def chime(dur=4.0, f0=1046.5):  # C6: bright but not shrill
    tt = t(dur)
    # small-bell inharmonic partials (ratio, gain, decay seconds)
    partials = [(1.0, 1.0, 1.6), (2.76, 0.45, 0.9), (5.40, 0.22, 0.5), (8.93, 0.10, 0.3), (0.5, 0.18, 2.2)]
    x = np.zeros_like(tt)
    for r, g, d in partials:
        beat = 1 + 0.0007 * np.sin(2 * np.pi * 3.1 * tt)  # gentle shimmer
        x += g * np.sin(2 * np.pi * f0 * r * beat * tt) * np.exp(-tt / d)
    attack = np.minimum(1, tt / 0.004)
    release = np.clip((dur - tt) / 0.6, 0, 1) ** 2  # fade the tail, no hard cut
    x *= attack * release
    # soft stereo: right channel delayed 11 ms with a touch of lowpass "room"
    d = int(0.011 * SR)
    right = np.concatenate([np.zeros(d), x[:-d]]) * 0.9 + lowpass(x, 3000) * 0.1
    return np.stack([norm(x, -3), norm(right, -3.5)], axis=1)


def breath(inhale=1.8, hold=0.3, exhale=2.1):
    total = inhale + hold + exhale
    tt = t(total)
    noise = RNG.standard_normal(len(tt))
    env = np.zeros_like(tt)
    a = tt < inhale
    ta = tt[a] / inhale
    env[a] = np.sin(np.pi / 2 * np.minimum(ta / 0.8, 1)) ** 2 * np.clip((1 - ta) / 0.2, 0, 1) ** 0.7
    # hold stays silent (env already 0)
    e = tt >= inhale + hold
    te = (tt[e] - inhale - hold) / exhale
    env[e] = np.sin(np.pi * np.minimum(te * 1.15, 1)) * (1 - te) ** 0.5
    inhale_tone = bandpass(noise, 900, 4200)  # airy, higher on the in-breath
    exhale_tone = bandpass(noise, 250, 1800)  # warmer on the out-breath
    x = np.where(tt < inhale + hold, inhale_tone, exhale_tone) * env
    return norm(x, -9)


def loudness_norm(x, target_lufs):
    """Rough K-weighted loudness match (good enough for a bed track)."""
    hp = sosfilt(butter(2, 60, btype="high", fs=SR, output="sos"), x)
    shelf = hp + 0.58 * sosfilt(butter(2, 1500, btype="high", fs=SR, output="sos"), hp)
    lufs = -0.691 + 10 * np.log10(np.mean(shelf**2) + 1e-12)
    return x * 10 ** ((target_lufs - lufs) / 20)


def ambience(dur=30.0, xfade=3.0):
    n = int((dur + xfade) * SR)
    w = RNG.standard_normal(n)
    brown = np.cumsum(w)
    brown -= lowpass(brown, 8)  # remove DC drift
    hum = bandpass(brown, 55, 380)  # cut sub-rumble so the bed stays smooth
    hum *= 1 + 0.25 * np.sin(2 * np.pi * np.arange(n) / SR / 11.0)  # slow traffic swell
    air = bandpass(RNG.standard_normal(n), 2500, 6000) * 0.025
    air *= 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / SR / 7.3 + 1.0)
    x = norm(hum, -1) * 0.9 + air
    # seamless loop: crossfade the tail into the head
    k = int(xfade * SR)
    m = int(dur * SR)
    fade = np.linspace(0, 1, k)
    loop = x[:m].copy()
    loop[:k] = x[:k] * fade + x[m : m + k] * (1 - fade)
    loop = loudness_norm(loop, -32)  # bed level, sits under everything
    return np.tanh(loop * 4) / 4  # soft-limit stray peaks


def intro_sting():
    b = breath(inhale=1.6, hold=0.0, exhale=0.01)[: int(1.6 * SR)]
    c = chime()
    lead = len(b) - int(0.05 * SR)  # chime lands at the top of the inhale
    out = np.zeros((lead + len(c), 2))
    out[: len(b)] += np.stack([b, b], axis=1)
    out[lead:] += c
    return norm(out, -3)


# resolution steps of the materialize effect, in seconds. Must match SPEED and STEPS in materialize.py.
MAT_SPEED = 1.75
MAT_STEPS = [x / MAT_SPEED for x in (0.10, 0.25, 0.45, 0.65, 0.85, 1.05)]
MAT_FULL = 1.20 / MAT_SPEED


def _tick(f, dur, gain, rng):
    tt = t(dur)
    x = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.01 * tt) * np.exp(-tt / 0.03)
    click = bandpass(rng.standard_normal(len(tt)), 3000, 7000) * np.exp(-tt / 0.004) * 0.15
    return (x * np.exp(-tt / 0.06) + click) * np.minimum(1, tt / 0.002) * gain


def materialize(arrive=True):
    """Soft glassy ticks, one per pixel step, climbing a pentatonic scale over a rising air shimmer, then a low
    settle as Tac completes. Deliberately not a bell: the chime is reserved for transformations."""
    rng = np.random.default_rng(31)
    dur = MAT_FULL + 0.7
    out = np.zeros(int(dur * SR))
    notes = [392.0, 523.3, 587.3, 659.3, 784.0, 880.0]  # heart tick lowest, then rising with the detail
    gains = [0.9, 0.55, 0.5, 0.45, 0.4, 0.35]
    for k, (st, f, g) in enumerate(zip(MAT_STEPS, notes, gains)):
        tick = _tick(f, 0.35, g, rng)
        i = int(st * SR)
        out[i : i + len(tick)] += tick[: len(out) - i]
    # air shimmer rising toward full detail
    tt = t(dur)
    noise = rng.standard_normal(len(tt))
    rise = np.clip((tt - MAT_STEPS[0]) / (MAT_FULL - MAT_STEPS[0]), 0, 1) ** 2 * np.clip((MAT_FULL + 0.15 - tt) / 0.15, 0, 1)
    out += bandpass(noise, 2500, 9000) * rise * 0.06
    # settle: a soft low swell at full detail (with the visual heart pulse)
    i = int(MAT_FULL * SR)
    ts = t(dur - MAT_FULL)
    settle = (np.sin(2 * np.pi * 196 * ts) + 0.4 * np.sin(2 * np.pi * 293.7 * ts)) * np.minimum(1, ts / 0.06) * np.exp(-ts / 0.25)
    out[i:] += settle * 0.5
    if not arrive:
        # leaving: the steps run backwards in time (6 px ... heart), pitch falling, no settle
        out = np.zeros(int((MAT_FULL + 0.3) * SR))
        for k, (st, f, g) in enumerate(zip(MAT_STEPS, notes, gains)):
            tick = _tick(f, 0.35, g, rng)
            i = int((MAT_FULL - st) * SR)
            out[i : i + len(tick)] += tick[: len(out) - i]
        tt = t(len(out) / SR)
        fall = np.clip(1 - tt / MAT_FULL, 0, 1) ** 2 * np.minimum(1, tt / 0.1)
        out += bandpass(rng.standard_normal(len(tt)), 2500, 9000) * fall * 0.06
    fade = np.clip((len(out) / SR - t(len(out) / SR)) / 0.15, 0, 1)
    out *= fade
    d = int(0.009 * SR)
    right = np.concatenate([np.zeros(d), out[:-d]])
    return np.stack([norm(out, -9), norm(right, -9.5)], axis=1)


if __name__ == "__main__":
    save("chime.wav", chime())
    save("breath.wav", breath())
    save("ambience-night.wav", ambience())
    save("intro-sting.wav", intro_sting())
    save("materialize.wav", materialize(True))
    save("dematerialize.wav", materialize(False))
