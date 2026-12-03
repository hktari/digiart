"""Export the ep 3 clips 1 + 1b sound as separate stems for manual editing in the Remotion editor
(video-studio/editor, composition Ep03). One file per bed and per sound effect, nothing pre-mixed,
so each can be moved, re-gained or muted in Studio's props panel.

    uv run --with numpy --with scipy --with pyloudnorm python video-studio/episodes/ep03/sound/export_stems.py

Writes sound/stems/*.wav (48 kHz stereo, peak-normalised to about -3 dBFS; gains are set in Ep03.tsx).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_ep03_sounds as s3  # noqa: E402
from make_ep03_sounds import SR, e2, fade, n, pan  # noqa: E402

OUT = HERE / "stems"
ROAR_SRC = HERE / "sources" / "leopard-growls-roars-18702.mp3"


def load_source(path, a, b):
    """Decode [a, b] s of a recording to SR stereo float."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(a), "-to", str(b), "-i", str(path),
                          "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(float) / 32768.0


def save(name, x, peak=0.7):
    if x.ndim == 1:
        x = pan(x, 0)
    x = x / (np.abs(x).max() + 1e-9) * peak
    OUT.mkdir(exist_ok=True)
    wavfile.write(OUT / name, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    print(f"wrote stems/{name:32s} {len(x) / SR:5.2f} s")


def wing_flaps(dur=0.9, rate=13.0, pan_from=-0.4, pan_to=0.5):
    """A small bird taking off: fast wingbeats (filtered air puffs at ~13 Hz, slowing and fading as it climbs
    away), panned from the branch out over the lake."""
    tt = np.arange(n(dur)) / SR
    phase = np.cumsum(rate * (1 - 0.35 * tt / dur)) / SR
    beats = np.clip(np.sin(2 * np.pi * phase), 0, None) ** 3
    air = e2.bp(np.random.default_rng(int(rate * 100)).standard_normal(len(tt)), 400, 3200) * beats
    air *= np.exp(-tt / (dur * 0.45)) * np.clip(tt / 0.02, 0, 1)
    p = pan_from + (pan_to - pan_from) * tt / dur
    return np.stack([air * np.sqrt((1 - p) / 2), air * np.sqrt((1 + p) / 2)], axis=1)


def birds_takeoff():
    """Shot 3: the small birds lift off the fig one after another (three, staggered), one short chirp."""
    x = np.zeros((n(2.2), 2))
    for i, (at, rate, pf, pt) in enumerate(((0.0, 13.0, -0.5, 0.3), (0.25, 14.5, -0.3, 0.6), (0.6, 12.0, -0.6, 0.2))):
        s3.place(x, wing_flaps(0.9, rate, pf, pt) * (1.0 - 0.15 * i), at)
    s3.place(x, pan(e2.bird(3300), -0.2) * 0.25, 0.15)
    return e2.reverb(x, 0.9, 0.15, 7000)


def mosskin_grunt():
    """A Mosskin's low content "hm": a voiced, closed-mouth hum ~92 Hz falling slightly, nasal formant,
    a little stony grit. Calm, never sad."""
    dur = 0.55
    tt = np.arange(n(dur)) / SR
    f0 = 92 * (1 - 0.08 * tt / dur)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    src = sum((1 / k) * np.sin(k * ph) for k in range(1, 18))
    voice = e2.bp(src, 120, 900) + 0.4 * e2.bp(src, 230, 300)
    grit = e2.bp(np.random.default_rng(92).standard_normal(len(tt)), 300, 2000) * 0.06
    envl = np.clip(tt / 0.06, 0, 1) * np.clip((dur - tt) / 0.22, 0, 1)
    return pan((voice + grit) * envl, 0.25)


def servo_whir(dur, f_lo=850, f_hi=1300, seed=0):
    """A small motor turning: a whine rising and settling, with gear grit."""
    rng = np.random.default_rng(seed)
    tt = np.arange(n(dur)) / SR
    f = f_lo + (f_hi - f_lo) * np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 0.7
    whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) ** 0.5
    grit = e2.bp(rng.standard_normal(len(tt)), 2000, 6000) * (0.5 + 0.5 * (rng.random(len(tt)) > 0.7)) * np.sin(np.pi * tt / dur)
    return whine * 0.25 + grit * 0.15


def camera14():
    """Shot 14: the mossy camera on the bracket swivels to follow Tac (3.4-4.0 s), then again when he pauses and
    glances up (4.8-5.1 s), and its lens focuses on him: whir, short whir, focus click. 0 = the first turn."""
    x = np.zeros((n(2.6), 2))
    s3.place(x, pan(servo_whir(0.6, seed=14), 0.45), 0.0)
    s3.place(x, pan(servo_whir(0.35, 1000, 1500, seed=15), 0.45), 1.4)
    click = s3.lp(s3.grain(0.012, 1500, 7000), 6000)
    s3.place(x, pan(click * 0.6, 0.45), 1.78)
    s3.place(x, pan(click * 0.35, 0.45), 1.86)  # the focus ring settling
    return e2.reverb(x, 1.2, 0.2, 6000)


def bed_temple_dusk(sec=34.0):
    """Shots 13-15 (temple stair, tower, window at dusk): wind over the stone and through the canopy in slow
    gusts, a thinner jungle (fewer insects than bed-jungle), a far bird now and then. Seamless loop."""
    rng = np.random.default_rng(1315)
    tt = np.arange(n(sec)) / SR
    gust = e2.smooth_lfo(sec, 0.08, 1.0) ** 1.5
    wind = e2.lp(e2.brown(sec), 700) * (0.25 + 0.75 * gust) * 0.5
    whistle = e2.bp(e2.noise(sec), 900, 1600) * (gust ** 3) * 0.05
    x = wind + whistle + e2.leaves(sec, 0.7, 0.1) + e2.insects(sec, 0.18)
    for at in rng.uniform(1.0, sec - 2.0, 5):
        s3.place(x, pan(e2.bird(rng.uniform(2300, 3300)), rng.uniform(-0.8, 0.8)) * 0.08, at)
    return e2.loop_seam(x[: n(sec)], 2.0)


def shooting_star():
    """Shot 16: a soft glassy shimmer for the shooting star, a quick falling run of tiny glass tones in the
    theme's C# pentatonic (C#7 A#6 G#6 F6 D#6) over a faint air streak, panned left to right with it."""
    x = np.zeros((n(2.0), 2))
    notes = [2217.5, 1864.7, 1661.2, 1396.9, 1244.5]
    for k, f in enumerate(notes):
        tt = np.arange(n(1.2)) / SR
        tone = sum(a * np.sin(2 * np.pi * f * r * tt) for r, a in ((1, 1.0), (2.76, 0.3))) * np.exp(-tt / 0.35) * np.clip(tt / 0.004, 0, 1)
        s3.place(x, pan(tone * (0.9 ** k), -0.5 + 0.25 * k), 0.07 * k)
    d = 0.9
    tt = np.arange(n(d)) / SR
    air = e2.bp(np.random.default_rng(16).standard_normal(len(tt)), 3000, 9000) * np.sin(np.pi * tt / d) ** 2 * 0.15
    p = -0.6 + 1.2 * tt / d
    x[: len(air)] += np.stack([air * np.sqrt((1 - p) / 2), air * np.sqrt((1 + p) / 2)], axis=1)
    return e2.reverb(x, 2.0, 0.35, 8000)


# ---------- shot 2: the pixel playing in front of Tac (Boštjan, 3 Dec) ----------
# Tuned to the theme (C# major); same voice as ep 2's pixel flicker: soft bit-crushed squares, airy reverb.
CS = {"C#5": 554.37, "D#5": 622.25, "F5": 698.46, "G#5": 830.61, "A#5": 932.33,
      "C#6": 1108.73, "D#6": 1244.51, "F6": 1396.91, "G#6": 1661.22}


def pixel_blip(f, d, f_end=None, level=1.0):
    """One pixel 'bip': a soft bit-crushed square (optionally gliding f -> f_end) with a sine under it."""
    tt = np.arange(n(d)) / SR
    fr = np.full(len(tt), float(f)) if f_end is None else f * (f_end / f) ** (tt / d)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    sq = np.round(np.sign(np.sin(ph)) * 0.35 * 6) / 6 + np.sin(ph) * 0.5
    e = np.minimum(1, tt / 0.004) * np.exp(-tt / (d * 0.55))
    return e2.lp(sq * e, 5500) * level


def _pixel_cue(notes, sec, pans, wet=0.45):
    """notes = [(at, f, d, f_end, level)], pans = (from, to) across the cue; returns reverberant stereo."""
    x = np.zeros((n(sec), 2))
    for at, f, d, f_end, lv in notes:
        p = pans[0] + (pans[1] - pans[0]) * at / sec
        e2.place(x, pan(pixel_blip(f, d, f_end, lv), p), at)
    return e2.reverb(x, 1.6, wet, 6000)


def pixel_rise():
    """1.85 s: it pops off the water and climbs to his face, a quick rising glide + three climbing bips."""
    return _pixel_cue([(0.0, CS["C#5"], 0.35, CS["G#6"], 0.8),
                       (0.42, CS["F5"], 0.07, None, 0.55), (0.56, CS["G#5"], 0.07, None, 0.55),
                       (0.70, CS["C#6"], 0.10, None, 0.6)], 1.4, (-0.05, -0.3))


def pixel_swoop():
    """3.0 s: the swoop across his face (left -> right), a fast run up the scale ending on a little flourish."""
    run = ["C#5", "D#5", "F5", "G#5", "A#5", "C#6", "D#6", "F6"]
    notes = [(0.05 + i * 0.045, CS[k], 0.06, None, 0.45 + 0.04 * i) for i, k in enumerate(run)]
    notes += [(0.45, CS["G#6"], 0.12, CS["C#6"], 0.6)]
    return _pixel_cue(notes, 1.1, (-0.35, 0.35))


def pixel_hover():
    """3.75 s: hanging in front of his nose, a curious chatter (bip-bip ... bi-dip?) with a faint shimmer under it."""
    x = _pixel_cue([(0.0, CS["G#5"], 0.06, None, 0.5), (0.14, CS["G#5"], 0.06, None, 0.45),
                    (0.55, CS["C#6"], 0.05, None, 0.5), (0.63, CS["D#6"], 0.05, None, 0.5),
                    (0.71, CS["F6"], 0.16, CS["G#6"], 0.55)], 1.5, (0.2, 0.2), wet=0.4)
    tt = np.arange(len(x)) / SR
    sh = np.sin(2 * np.pi * CS["C#6"] * 2 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt))
    sh *= np.sin(np.pi * np.minimum(1, tt / 1.2)) ** 2 * 0.05
    return x + pan(e2.lp(sh, 4000), 0.2)


def pixel_descend():
    """4.9 s: it drifts down past his paw toward the water, a slowing fall down the scale (hands over to the plip)."""
    fall = ["C#6", "A#5", "G#5", "F5", "D#5", "C#5"]
    notes, at = [], 0.0
    for i, k in enumerate(fall):
        notes.append((at, CS[k], 0.08 + 0.02 * i, None, 0.55 - 0.05 * i))
        at += 0.22 + 0.06 * i
    notes.append((at + 0.05, CS["C#5"], 0.45, CS["C#5"] / 2, 0.3))
    return _pixel_cue(notes, at + 1.2, (0.15, 0.0))


def main():
    # beds (loop seamlessly in the editor)
    save("bed-jungle.wav", e2.loop_seam(s3.jungle_bed(32.0), 2.0), 0.5)
    save("bed-still-water.wav", e2.bed_clearing(), 0.5)  # ep 2's fig-clearing bed (river, leaves, insects)
    # Still Water small touches
    td = e2.sfx_tea_drop()
    save("s02-pixel-plip.wav", td if td.ndim == 2 else pan(td, 0.1))
    fl = e2.sfx_pixel_flicker()
    save("s05-pixel-flicker.wav", fl if fl.ndim == 2 else pan(fl, 0))
    # shot 8: the jungle drains to silence 1.6 s before the eyes light (5.5 s); the omen (double bass, shaped on
    # the reference) starts 2 s before the eyes and plays on until the rustle in shot 9
    drain = s3.jungle_bed(5.6)
    g = np.ones(n(5.6))
    a, b = n(3.9), n(5.3)
    g[a:b] = np.linspace(1, 0, b - a) ** 2
    g[b:] = 0
    save("s08-jungle-drain.wav", fade(drain * g[:, None], 0.0, 0.05), 0.5)
    omen_len = (8.0 - 3.5) + 5.75 + 0.05  # from shot 8 + 3.5 s to the rustle at shot 9 + 5.75 s
    om = s3.omen_ref(omen_len, 2.0)
    k = n(0.12)
    om[-k:] *= np.linspace(1, 0, k)[:, None]
    save("s08-omen-double-bass.wav", om)
    # shot 9: a thin bed creeping back under the stroll; the rustle
    creep = s3.jungle_bed(6.6) * np.linspace(0, 1, n(6.6))[:, None]
    save("s09-jungle-creep.wav", creep, 0.3)
    save("s09-bush-rustle.wav", s3.bush_rustle())
    # shot 10: the thicket keeps stirring, held-breath heartbeat
    th = s3.rustles_in_thicket(6.6)
    save("s10-thicket-rustles.wav", th)
    # the same five bursts as separate stems (one per leaf flick) so each can be synced to the picture in Studio;
    # cut from the block above (bursts start at 0.5, 1.6, 2.4, 3.9, 5.2 s, each <= 0.7 s), levels kept relative
    th_peak = np.abs(th).max() + 1e-9
    for i, (a, b) in enumerate(((0.5, 1.3), (1.6, 2.35), (2.4, 3.2), (3.9, 4.7), (5.2, 6.0)), 1):
        seg = th[n(a):n(b)]
        save(f"s10-rustle-{i}.wav", seg, 0.7 * np.abs(seg).max() / th_peak)
    save("s10-heartbeat.wav", s3.heartbeat(6.0, 80, 96))
    # 10 -> 11: the biggest rustle (peaks on the cut), the peafowl's feather rattle
    save("s10-rustle-peak.wav", s3.rustle_burst(0.7, 1.0, 0.3))
    save("s11-feather-rattle.wav", s3.feather_rattle(1.4))
    # 11b: the far growl Tac hears, his heartbeat starting
    save("s11b-growl-far.wav", s3.big_cat_growl(2.2))
    save("s11b-heartbeat.wav", s3.heartbeat(3.4, 70, 90))
    # 11b -> 12: Boštjan's ominous drum (swell, then the hit 1.995 s in)
    sr, d = wavfile.read(s3.DRUM)
    save("s12-ominous-drum.wav", d.astype(float) / 32768.0, 0.8)
    # shot 12: heartbeat quickening, the roar at 1:24
    save("s12-heartbeat.wav", s3.heartbeat(1.6, 100, 130))
    save("s12-roar.wav", s3.big_cat_roar(2.8), 0.9)
    # appended last so the RNG draws above (and the stems they make) stay identical on a re-export
    # shot 11: relief, birds back (compile_reel.py's three calls, same pitches)
    for i, at in enumerate((0.8, 2.2, 3.4), 1):
        f0 = np.random.default_rng(int(at * 10)).uniform(2600, 3400)
        save(f"s11-bird-{i}.wav", pan(e2.bird(f0), 0.5), 0.5)
    # alternates, muted in Ep03.tsx: the v1 guardian ignition (glass tone 1.0 s in) and the leopard's snarl-hiss
    save("s08-eyes-ignite.wav", s3.eyes_ignite(4.0))
    save("s12-snarl-hiss.wav", s3.snarl_hiss())
    # shot 12: Boštjan's leopard recording (Digiffects "Leopard, growls and roars", sources/), replaces the
    # synthesized roar. Main = the biggest roar (51.00-54.05 s, attack 0.10 s in); alt = an earlier one (23.40-25.15 s)
    for name, a, b in (("s12-leopard-roar.wav", 51.00, 54.05), ("s12-leopard-roar-alt.wav", 23.40, 25.15)):
        save(name, fade(load_source(ROAR_SRC, a, b), 0.01, 0.08), 0.9)
    # shot 3 (Boštjan, 3 Dec): the birds flying off the fig, a Mosskin's "hm" as Tac settles beside them
    save("s03-birds-takeoff.wav", birds_takeoff())
    save("s03-mosskin-grunt.wav", e2.reverb(mosskin_grunt(), 0.6, 0.12, 4000))
    # shot 12, 1.5 s longer stare before the roar (Boštjan, 3 Dec): the heartbeat quickening all the way to it
    save("s12-heartbeat-long.wav", s3.heartbeat(3.1, 100, 140))
    # clips 3-4 (Boštjan, 3 Dec): the camera in 14, wind + jungle under 13-15, the shooting star in 16
    save("s14-camera-servo.wav", camera14())
    save("bed-temple-dusk.wav", bed_temple_dusk(), 0.5)
    save("s16-shooting-star.wav", shooting_star())
    # shot 2 (Boštjan, 3 Dec): the pixel playing in front of Tac, one cue per move (tracked from the draft)
    save("s02-pixel-rise.wav", pixel_rise(), 0.6)
    save("s02-pixel-swoop.wav", pixel_swoop(), 0.6)
    save("s02-pixel-hover.wav", pixel_hover(), 0.6)
    save("s02-pixel-descend.wav", pixel_descend(), 0.6)


if __name__ == "__main__":
    main()
