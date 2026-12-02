"""Ep 3 shots 15 -> 16 (the tower window, dusk -> night): a short melody for the one quiet stretch.

The motif ("the signal") plays over the dusk window; after the same-framing fade to night the pixels
running down the cables answer with its notes as falling glassy ticks. Two auditions:
  A  wooden: a ranat-like wooden xylophone (Thai temple world), pixels answer in glass
  B  glass:  the whole melody in cold, celesta-like glass

    uv run --with numpy --with scipy --with pyloudnorm python video-studio/episodes/ep03/sound/make_ep03_melody.py

Wind chimes (tuned to the same scale) ring under the dusk half; auditions/15-wind-chimes.wav has them alone\nacross shots 13-15.\n\nWrites auditions/13-melody-a.wav, 14-melody-b.wav (about -18 LUFS, for auditioning) and
preview/shots15-16-melody-{a,b}.mp4 (the drafts joined with a 1 s fade, the melody under them).\nWith --stems: melody B (dusk, night), the drone and the chimes as editor stems in stems/.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_ep03_sounds import SR, e2, fade, n, pan, place, reverb, t  # noqa: E402

DRAFTS = HERE.parent / "drafts" / "v2" / "silent"
SHOT15 = 7.29
XF = 1.0  # same-framing fade 15 -> 16
NIGHT = SHOT15 - XF  # shot 16 starts here on the timeline
TOTAL = NIGHT + 7.29

# D major pentatonic (D E F# A B), Hz
A4, B4, D5, E5, Fs5, A5, B5, D6, E6 = 440.0, 493.9, 587.3, 659.3, 740.0, 880.0, 987.8, 1174.7, 1318.5

# (time, note, velocity). Dusk: a slow, open question. Night: the same motif an octave up, answered by the pixels.
DUSK = [(0.6, A4, 0.7), (1.5, D5, 0.8), (2.1, E5, 0.7), (3.0, Fs5, 0.9), (4.6, E5, 0.6), (5.2, D5, 0.6)]
NIGHT_MOTIF = [(0.5, A5, 0.6), (1.4, D6, 0.7), (2.0, E6, 0.6), (2.9, Fs5 * 2, 0.75), (4.8, D6, 0.5)]


def wood(f, vel=1.0, dur=1.6):
    """Ranat-like bar: inharmonic partials (wooden bar ratios), fast decay of the uppers, a soft mallet knock."""
    tt = t(dur)
    x = np.zeros(len(tt))
    for ratio, amp, tau in ((1.0, 1.0, 0.55), (3.93, 0.35, 0.12), (9.2, 0.12, 0.04)):
        x += amp * np.sin(2 * np.pi * f * ratio * tt) * np.exp(-tt / tau)
    knock = e2.lp(e2.grain(0.015, 300, 2500), 2000)
    x[: len(knock)] += knock * 0.25
    return x * np.clip(tt / 0.003, 0, 1) * vel


def glass(f, vel=1.0, dur=2.6):
    """Celesta/glass: bell-like partials, slow decay, soft attack, slight shimmer."""
    tt = t(dur)
    x = np.zeros(len(tt))
    for ratio, amp, tau in ((1.0, 1.0, 1.1), (2.76, 0.4, 0.5), (5.4, 0.15, 0.2), (8.93, 0.06, 0.1)):
        x += amp * np.sin(2 * np.pi * f * ratio * tt * (1 + 0.0015 * np.sin(2 * np.pi * 5 * tt))) * np.exp(-tt / tau)
    return x * np.clip(tt / 0.008, 0, 1) * vel


def pixel_ticks(start_note, vel=0.3):
    """The pixels answering: quick falling glass ticks down the scale, left to right like the cables."""
    scale = [D6, B5, A5, Fs5, E5, D5]
    i0 = min(range(len(scale)), key=lambda i: abs(scale[i] - start_note / 2 if start_note > 1300 else scale[i] - start_note))
    out = np.zeros((n(1.2), 2))
    for k, f in enumerate(scale[i0:i0 + 4]):
        place(out, pan(glass(f * 2, vel * (0.8 ** k), 0.5), -0.5 + 0.3 * k), 0.07 * k)
    return out


def chime_tube(f, vel=1.0, dur=4.0):
    """One hanging metal tube: free-free bar partials (1, 2.76, 5.40, 8.93), long ring, bright strike."""
    tt = t(dur)
    x = np.zeros(len(tt))
    for ratio, amp, tau in ((1.0, 1.0, 1.8), (2.76, 0.55, 0.9), (5.40, 0.25, 0.35), (8.93, 0.1, 0.15)):
        x += amp * np.sin(2 * np.pi * f * ratio * tt + RNG.uniform(0, 6)) * np.exp(-tt / tau)
    return x * np.clip(tt / 0.002, 0, 1) * vel


RNG = np.random.default_rng(7)
CHIME_NOTES = [D6, E6, Fs5 * 2, A5 * 2, B5 * 2]  # the melody's scale, an octave up: blends instead of clashing
# the series theme (make_ep03_theme.py) is in C# major: the chime stem is tuned a semitone down to C# pentatonic
THEME_SHIFT = 2 ** (-1 / 12)


def wind_chimes(sec, gusts):
    """Temple wind chimes: a few soft gusts, each a short cluster of 3-7 strikes, random notes from the scale,
    spread across the stereo field; nothing between gusts but the ring."""
    x = np.zeros((n(sec + 4.0), 2))
    for g_at, strength in gusts:
        k = int(3 + 4 * strength)
        times = np.sort(RNG.uniform(0, 0.9 + strength, k))
        for tm in times:
            f = CHIME_NOTES[RNG.integers(len(CHIME_NOTES))]
            place(x, pan(chime_tube(f, RNG.uniform(0.3, 1.0) * strength), RNG.uniform(-0.6, 0.6)), g_at + tm)
    return reverb(x, 2.5, 0.3, 7000)[: n(sec)]


def drone(sec):
    """Very quiet low pad on D and A, swelling a little at night."""
    tt = t(sec)
    lfo = 1 + 0.15 * np.sin(2 * np.pi * 0.11 * tt)
    x = (np.sin(2 * np.pi * 73.4 * tt) + 0.5 * np.sin(2 * np.pi * 110.0 * tt) + 0.2 * np.sin(2 * np.pi * 146.8 * tt)) * lfo
    swell = np.clip((tt - (NIGHT - 0.5)) / 2.0, 0, 1) * 0.6 + 0.4
    return pan(e2.lp(x, 400) * swell, 0)


def build(kind):
    mix = np.zeros((n(TOTAL + 2.0), 2))
    place(mix, fade(drone(TOTAL + 2.0), 2.0, 2.5) * 0.05, 0.0)
    # wind chimes under the dusk window only; they stop before the night (the pixels take over)
    place(mix, wind_chimes(NIGHT + 1.0, [(0.2, 0.5), (3.6, 0.35)]) * 0.12, 0.0)
    voice = wood if kind == "a" else glass
    for at, f, v in DUSK:
        place(mix, pan(voice(f, v), -0.1 + 0.2 * (f > D5)) * 0.35, at)
    for at, f, v in NIGHT_MOTIF:
        place(mix, pan(glass(f, v), 0.15) * 0.25, NIGHT + at)
        place(mix, pixel_ticks(f) * 0.5, NIGHT + at + 0.45)
    mix = reverb(mix, 3.2, 0.35, 5000)
    mix = mix[: n(TOTAL + 1.0)]
    loud = e2.METER.integrated_loudness(mix)
    return mix * 10 ** ((-18.0 - loud) / 20)


def preview(wav, out):
    subprocess.run([
        "ffmpeg", "-nostdin", "-loglevel", "error", "-y",
        "-i", str(DRAFTS / "15.mp4"), "-i", str(DRAFTS / "16.mp4"), "-i", str(wav),
        "-filter_complex", f"[0:v]fps=24,settb=AVTB[a];[1:v]fps=24,settb=AVTB[b];"
                           f"[a][b]xfade=transition=fade:duration={XF}:offset={NIGHT:.3f},format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "22", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out),
    ], check=True)


def chimes_audition():
    """Wind chimes alone across shots 13-15 (about 21 s): a gust every 5-8 s, some barely touching."""
    x = wind_chimes(21.0, [(0.5, 0.6), (6.0, 0.3), (10.5, 0.8), (16.0, 0.4)])
    x = fade(x, 0.0, 2.0)
    loud = e2.METER.integrated_loudness(x)
    x = x * 10 ** ((-20.0 - loud) / 20)
    wavfile.write(HERE / "auditions" / "15-wind-chimes.wav", SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    print("wrote auditions/15-wind-chimes.wav")


def stems():
    """Melody B and the chimes as separate stems for the editor (composition Ep03Clips34), peak-normalised like
    export_stems.py; levels are set in the composition. Night stem 0 = the start of shot 16 (after the fade)."""
    from export_stems import save

    dusk = np.zeros((n(NIGHT + 4.0), 2))
    for at, f, v in DUSK:
        place(dusk, pan(glass(f, v), -0.1 + 0.2 * (f > D5)) * 0.35, at)
    save("s15-melody-dusk.wav", reverb(dusk, 3.2, 0.35, 5000))
    night = np.zeros((n(7.29 + 3.0), 2))
    for at, f, v in NIGHT_MOTIF:
        place(night, pan(glass(f, v), 0.15) * 0.25, at)
        place(night, pixel_ticks(f) * 0.5, at + 0.45)
    save("s16-melody-night.wav", reverb(night, 3.2, 0.35, 5000))
    save("s15-drone.wav", fade(drone(TOTAL + 2.0), 2.0, 2.5))
    global CHIME_NOTES
    CHIME_NOTES = [f * THEME_SHIFT for f in CHIME_NOTES]  # C# pentatonic, to sit with the theme over shot 15
    save("s13-wind-chimes.wav", fade(wind_chimes(21.0, [(0.5, 0.6), (6.0, 0.3), (10.5, 0.8), (16.0, 0.4)]), 0.0, 2.0))


def main():
    if "--stems" in sys.argv:
        stems()
        return
    chimes_audition()
    for kind, name in (("a", "13-melody-a"), ("b", "14-melody-b")):
        x = build(kind)
        wav = HERE / "auditions" / f"{name}.wav"
        wavfile.write(wav, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        preview(wav, HERE / "preview" / f"shots15-16-melody-{kind}.mp4")
        print(f"wrote auditions/{name}.wav and preview/shots15-16-melody-{kind}.mp4 ({len(x) / SR:.1f} s)")


if __name__ == "__main__":
    main()
