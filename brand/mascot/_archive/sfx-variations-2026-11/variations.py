"""Archived materialize SFX variations B ("grains") and C ("resolution"), Nov 2026. Variation A was chosen
(materialize.wav / dematerialize.wav in brand/mascot/sound, built by video-studio/scripts/make_sounds.py).
Kept for reference only. To render again, copy these functions back into make_sounds.py, which provides
SR, t, bandpass, lowpass, norm, MAT_STEPS and MAT_FULL."""

import numpy as np
def _grain(f, dur, rng):
    tt = t(dur)
    return np.sin(2 * np.pi * f * tt + rng.uniform(0, 6.28)) * np.sin(np.pi * tt / dur) ** 2


def _heart_pip(f=261.6, dur=0.35):
    tt = t(dur)
    return (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 1.5 * tt)) * np.minimum(1, tt / 0.004) * np.exp(-tt / 0.07)


def _stereo(x, peak):
    d = int(0.009 * SR)
    right = np.concatenate([np.zeros(d), x[:-d]])
    return np.stack([norm(x, peak), norm(right, peak - 0.5)], axis=1)


def materialize_grains(arrive=True):
    """B: glassy particles. Arriving, they gather (denser, warmer) and land on a soft warm swell.
    Leaving, they lift away: thinning out and drifting UP in pitch, ending on one small high pip as the heart goes.
    Nothing falls in pitch, so the departure feels like going somewhere, not shutting down."""
    rng = np.random.default_rng(41 if arrive else 43)
    dur = MAT_FULL + (0.6 if arrive else 0.35)
    out = np.zeros(int(dur * SR))
    n = 260
    for _ in range(n):
        u = rng.random() ** (0.6 if arrive else 1.6)  # arrive: more grains late; leave: more grains early
        st = u * MAT_FULL
        if arrive:
            f = rng.uniform(1800, 4200) * (1.25 - 0.45 * u)  # brighter and scattered first, warmer as he forms
            g = 0.15 + 0.85 * u
        else:
            f = rng.uniform(1800, 3600) * (0.9 + 0.9 * u)  # drifting upward as he leaves
            g = 1.0 - 0.85 * u
        gr = _grain(f, rng.uniform(0.004, 0.012), rng) * g * rng.uniform(0.4, 1.0)
        i = int(st * SR)
        out[i : i + len(gr)] += gr[: len(out) - i]
    # a soft cluster on each step, so the steps still read
    for k, st in enumerate(MAT_STEPS[1:] if arrive else MAT_STEPS[1:][::-1]):
        when = st if arrive else MAT_FULL - st
        for _ in range(6):
            f = (2400 + 300 * k) if arrive else (2600 + 450 * k)
            gr = _grain(f * rng.uniform(0.97, 1.03), 0.012, rng) * 0.9
            i = int((when + rng.uniform(0, 0.012)) * SR)
            out[i : i + len(gr)] += gr[: len(out) - i]
    tt = t(dur)
    noise = rng.standard_normal(len(tt))
    if arrive:
        air = bandpass(noise, 3000, 9000) * np.clip(tt / MAT_FULL, 0, 1) ** 2 * np.clip((MAT_FULL + 0.05 - tt) / 0.05, 0, 1)
        out += air * 0.05
        hp = _heart_pip(196.0, 0.3) * 0.5 * np.abs(out).max()  # the heart block arriving: low and soft
        i = int(MAT_STEPS[0] * SR)
        out[i : i + len(hp)] += hp
        i = int(MAT_FULL * SR)
        ts = np.arange(len(out) - i) / SR
        swell = (np.sin(2 * np.pi * 196 * ts) + 0.5 * np.sin(2 * np.pi * 293.7 * ts) + 0.25 * np.sin(2 * np.pi * 392 * ts))
        out[i:] += swell * np.minimum(1, ts / 0.05) * np.exp(-ts / 0.22) * 0.45
    else:
        # an airy lift: band-passed breath sweeping upward
        sweep = np.zeros_like(tt)
        for a, b in zip(np.linspace(0, MAT_FULL, 8)[:-1], np.linspace(0, MAT_FULL, 8)[1:]):
            m = (tt >= a) & (tt < b)
            c = 900 + 5000 * (a / MAT_FULL)
            sweep[m] = bandpass(noise, c * 0.6, min(c * 1.6, 20000))[m]
        sweep = lowpass(sweep, 12000)
        out += sweep * np.sin(np.pi * np.clip(tt / MAT_FULL, 0, 1)) * 0.06
        out *= np.clip(tt / 0.05, 0, 1)  # ease in, no hard start
        hp = _heart_pip(1046.5, 0.25) * 0.55 * np.abs(out).max()  # the heart leaves last: one small high pip
        i = int(MAT_FULL * SR)
        out[i : i + len(hp)] += hp[: len(out) - i]
    out *= np.clip((dur - tt) / 0.1, 0, 1)
    return _stereo(out, -9)


def materialize_resolution(arrive=True):
    """C: the sound pixelates like the picture. A warm chord runs through sample-and-hold steps that match the
    block sizes (96 -> 48 -> 24 -> 12 -> 6 -> clean), so it starts as a gritty buzz and resolves to a clear tone.
    Leaving, the chord breaks back down step by step and ends on the heart: one soft low pulse."""
    rng = np.random.default_rng(47)
    dur = MAT_FULL + (0.55 if arrive else 0.45)
    tt = t(dur)
    chord = (np.sin(2 * np.pi * 261.6 * tt) + 0.6 * np.sin(2 * np.pi * 392.0 * tt) + 0.4 * np.sin(2 * np.pi * 523.3 * tt)
             + 0.15 * np.sin(2 * np.pi * 784.0 * tt))
    shimmer = bandpass(rng.standard_normal(len(tt)), 4000, 9000) * 0.08
    src = chord / 2.15 + shimmer
    blocks = [96, 48, 24, 12, 6]  # hold length in samples per step = the visual block size
    bits = [3, 4, 5, 6, 8]
    edges = MAT_STEPS[1:] + [MAT_FULL]  # arrival: block k plays from edges[k] to edges[k+1]
    lens = [edges[k + 1] - edges[k] for k in range(len(blocks))]
    if arrive:
        spans = [(edges[k], edges[k + 1], blk, bits[k]) for k, blk in enumerate(blocks)]
        clean = (MAT_FULL, dur)
    else:  # clean for a moment, then 6 -> 12 -> ... -> 96, each as long as on arrival
        clean = (0.0, 0.06)
        spans, cur = [], clean[1]
        for k in reversed(range(len(blocks))):
            spans.append((cur, cur + lens[k], blocks[k], bits[k]))
            cur += lens[k]
    out = np.zeros_like(tt)
    ia, ib = int(clean[0] * SR), int(clean[1] * SR)
    out[ia:ib] = src[ia:ib]
    for a_, b_, blk, bt in spans:
        ia, ib = int(a_ * SR), int(b_ * SR)
        seg = src[ia:ib]
        seg = np.repeat(seg[::blk], blk)[: len(seg)]
        q = 2 ** (bt - 1)
        out[ia:ib] = np.round(seg * q) / q
    leave_end = spans[-1][1]
    out = lowpass(out, 9000)
    env = np.ones_like(tt)
    hp = _heart_pip(130.8, 0.4)
    if arrive:
        env *= np.clip((tt - MAT_STEPS[1]) / 0.03, 0, 1)
        env *= np.where(tt > MAT_FULL, np.exp(-(tt - MAT_FULL) / 0.2), 1.0)
        env *= 0.35 + 0.65 * np.clip(tt / MAT_FULL, 0, 1)  # gritty steps quieter, the clean tone fullest
        out *= env
        i = int(MAT_STEPS[0] * SR)
        out[i : i + len(hp)] += hp[: len(out) - i] * 0.8
    else:
        env *= np.clip(tt / 0.02, 0, 1) * np.clip((leave_end - tt) / 0.02, 0, 1)
        env *= 1.0 - 0.6 * np.clip(tt / leave_end, 0, 1)
        out *= env
        i = int(leave_end * SR)  # the heart block is the last thing to leave
        out[i : i + len(hp)] += hp[: len(out) - i] * 0.8
    out *= np.clip((dur - tt) / 0.08, 0, 1)
    return _stereo(out, -9)

