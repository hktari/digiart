"""Ep 3 shot 18 (the Dreamers' room): scary, with a serious, tragic undertone.

Stillness that is slightly wrong, and something human inside the machines:
  s18-room-tone      server hum and slow fans, the only things running (the doorway hum of 17 is gone)
  s18-dreamers-breath three Dreamers breathing through their helmets, slow, near unison, a little out of step
  s18-lament         a low bowed cello: D3, sliding down to C#3 against the drone's D, so the two grind; it rings
                     on into shot 19
  s18-camera-servo   the rack camera turning to Tac: servo whine, a click, one soft beep (timed to draft 18, ~5 s)
  s18-sub-swell      a slow low swell under the cut to 19

Shot 17 (the lane), foreboding leading into the room (Boštjan, 2 Dec):
  s17-crickets-drain    the night crickets fall silent one by one as Tac nears the doorway
  s17-foreboding-pedal  a low bowed D (the lament's drone note) creeping in from the black, tremolo quickening
  s17-door-hum          the cyan doorway's electrical buzz and crackle, rising as he walks up to it
  s17-breath-far        the Dreamers' breathing heard through the doorway before we see them
  s17-reverse-swell     a reversed swell ending on the fade into 18

bed-dreamers-room: room tone + the breathing as one seamless loop, the bed under 18, 18b and 18c.

    uv run --with numpy --with scipy --with pyloudnorm python video-studio/episodes/ep03/sound/make_ep03_room.py

Writes the stems to stems/ (peak-normalised like export_stems.py; levels and timings live in the editor
composition Ep03Clips34) and auditions/16-dreamers-room.wav, a rough mix of all five for listening alone.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from export_stems import save  # noqa: E402
from make_ep03_sounds import SR, bowed_curve, bp, e2, fade, glide, grain, lp, n, noise, pan, place, reverb, t  # noqa: E402

RNG = np.random.default_rng(18)
SHOT = 8.0


def room_tone(sec=SHOT + 1.0):
    """Mains hum (60 Hz and harmonics, slightly unsteady), a fan's broadband whoosh with slow blade beating,
    a thin electrical whine. Low, close, constant."""
    tt = t(sec)
    wob = 1 + 0.002 * np.sin(2 * np.pi * 0.3 * tt)
    hum = sum(a * np.sin(2 * np.pi * 60 * k * wob * tt) for k, a in ((1, 1.0), (2, 0.5), (3, 0.25), (5, 0.1)))
    fan = lp(noise(sec, 2), 900) * (0.75 + 0.25 * np.sin(2 * np.pi * 7.3 * tt))[:, None]
    whine = np.sin(2 * np.pi * 7400 * tt) * 0.02
    x = pan(hum * 0.25 + whine, 0) + fan * 0.5
    return fade(reverb(x, 1.2, 0.15, 3000), 0.6, 0.8)


def breath(sec, period=5.2, offset=0.0):
    """One helmeted breath cycle repeated: a filtered inhale hiss (2 s), a slower exhale (2.6 s) with a faint
    valve tick, muffled as if behind a visor."""
    x = np.zeros(n(sec))
    at = offset
    while at < sec:
        for d, lo, hi, lvl, shape in ((2.0, 400, 2200, 1.0, 1.2), (2.6, 250, 1500, 0.8, 0.8)):
            k = n(d)
            seg = bp(RNG.standard_normal(k), lo, hi) * np.sin(np.pi * np.linspace(0, 1, k)) ** shape * lvl
            if at < sec:
                place(x, seg, at)
            at += d
        if at - 0.05 < sec:
            place(x, lp(grain(0.02, 800, 3000), 2500) * 0.15, at - 0.05)  # valve tick
        at += period - 4.6
    return lp(x, 1800)


def dreamers_breath(sec=SHOT + 4.0):
    """Three Dreamers in near unison, each a little out of step and in its own place in the room."""
    x = np.zeros((n(sec), 2))
    for off, p, lvl in ((0.3, -0.5, 1.0), (0.55, 0.35, 0.8), (0.9, 0.0, 0.6)):
        place(x, pan(breath(sec, 5.2 + RNG.uniform(-0.1, 0.1), off), p) * lvl, 0.0)
    return fade(reverb(x, 1.8, 0.3, 2500), 1.0, 1.5)


def lament(sec=SHOT + 6.0):
    """Low bowed cello in a big room: enters on D3 at 1 s, slides down to C#3 (against the D in the drone),
    swells, then holds and fades into shot 19."""
    body = sec - 1.0
    curve = glide([(2.6, 146.8, 146.8), (1.4, 146.8, 138.6), (body - 4.0, 138.6, 138.0)])
    vc = bowed_curve(curve, attack=1.6, release=3.0, vib=0.004, swell=0.3, tasto=0.5)
    drone = bowed_curve(glide([(body, 73.4, 73.2)]), attack=2.5, release=3.0, vib=0.002, swell=0.2, tasto=0.9)
    x = np.zeros((n(sec), 2))
    place(x, pan(vc, -0.2) * 0.8, 1.0)
    place(x, pan(drone, 0.2) * 0.35, 0.6)
    return reverb(x, 4.5, 0.45, 2500)


def camera_servo():
    """A small motor turning (whine rising then settling, gear grit), a mechanical click as it locks on,
    then one soft, slightly detuned beep."""
    d = 1.3
    tt = t(d)
    f = 900 + 500 * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 0.7
    whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 0.5
    grit = bp(RNG.standard_normal(len(tt)), 2000, 6000) * (0.5 + 0.5 * (RNG.random(len(tt)) > 0.7)) * np.sin(np.pi * tt / d)
    x = np.zeros((n(3.0), 2))
    place(x, pan(whine * 0.25 + grit * 0.15, 0.55), 0.0)
    place(x, pan(lp(grain(0.012, 1500, 7000), 6000) * 0.8, 0.55), d)  # click
    bt = t(0.35)
    beep = (np.sin(2 * np.pi * 1760 * bt) + 0.4 * np.sin(2 * np.pi * 1767 * bt)) * np.clip(bt / 0.01, 0, 1) * np.exp(-bt / 0.12)
    place(x, pan(beep * 0.35, 0.55), d + 0.6)
    return reverb(x, 1.5, 0.25, 6000)


def sub_swell(sec=3.0):
    """A slow low swell (~38 Hz with a little movement) peaking on the cut to 19."""
    tt = t(sec)
    x = np.sin(2 * np.pi * (36 + 4 * tt / sec) * tt) * (tt / sec) ** 2.5
    return fade(pan(x, 0), 0.0, 0.25)


# ---------- shot 17: the lane into the Sleeping Town, foreboding leading into the room ----------
LANE = 6.58


def crickets_drain(sec=LANE + 0.5):
    """Night crickets that fall silent one by one as Tac nears the doorway (from 1.5 s, gone by 5 s)."""
    c = pan(e2.cricket(sec, 4300, 1.1) * 0.6, -0.6) + pan(e2.cricket(sec, 3900, 1.6, 0.4) * 0.45, 0.55)
    c += pan(e2.cricket(sec, 4700, 0.9, 0.2) * 0.35, 0.1)
    tt = t(sec)
    g = np.clip(1 - (tt - 1.5) / 3.5, 0, 1) ** 1.5
    return fade(c * g[:, None], 0.8, 0.1)


def door_hum(sec=LANE + 0.6):
    """The cyan doorway's electrical hum: 120 Hz buzz with harmonics and a nervous flicker crackle, rising
    from barely there to close as he walks up to it."""
    tt = t(sec)
    buzz = sum(a * np.sign(np.sin(2 * np.pi * 120 * k * tt)) for k, a in ((1, 1.0), (2, 0.3), (3, 0.12)))
    buzz = lp(buzz, 1800)
    flick = (RNG.random(len(tt)) > 0.9985).astype(float)
    crack = bp(np.convolve(flick, np.exp(-np.arange(n(0.01)) / n(0.002)), "same"), 2000, 8000)
    rise = (tt / sec) ** 2.2
    return fade(pan(buzz * 0.4 + crack * 0.6, 0.05) * rise[:, None], 0.0, 0.3)


def foreboding_pedal(sec=LANE + 2.0):
    """A low bowed D pedal (the note the room's lament grinds against) creeping in from the black, a slow
    bow tremolo that gets faster and closer to the bridge as it swells into the room."""
    curve = glide([(sec, 73.4, 73.4)])
    x = bowed_curve(curve, attack=3.5, release=1.0, vib=0.002, swell=0.15, tasto=0.6)
    tt = t(sec)
    rate = 3 + 6 * (tt / sec) ** 2
    trem = 0.65 + 0.35 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    rise = 0.25 + 0.75 * (tt / sec) ** 1.8
    return reverb(pan(x * trem * rise, -0.1), 3.5, 0.4, 2500)


def breath_far(sec=LANE - 2.0):
    """The Dreamers' breathing heard through the doorway before we see them: far, muffled, barely there."""
    x = dreamers_breath(sec + 1.0)
    return fade(lp(x, 600), 1.5, 0.5)


def reverse_swell(sec=1.6):
    """A reversed, reverberant air-and-metal swell that peaks exactly at its end (place it to end on the fade into 18)."""
    hit = np.zeros((n(sec), 2))
    tt = t(0.4)
    m = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((310, 1.0), (856, 0.5), (1675, 0.3))) * np.exp(-tt / 0.12)
    place(hit, pan(m * 0.4, 0) + bp(noise(0.4, 2), 800, 6000) * np.exp(-tt / 0.08)[:, None] * 0.5, 0.0)
    wet = reverb(hit, sec, 0.9, 5000)
    rev = wet[::-1].copy()
    return fade(rev, 0.2, 0.02)


def main():
    stems = {
        "s18-room-tone.wav": room_tone(),
        "s18-dreamers-breath.wav": dreamers_breath(),
        "s18-lament.wav": lament(),
        "s18-camera-servo.wav": camera_servo(),
        "s18-sub-swell.wav": sub_swell(),
    }
    for name, x in stems.items():
        save(name, x)
    # rough audition mix on the shot's own clock (gains as in Ep03Clips34)
    mix = np.zeros((n(SHOT + 6.0), 2))
    for name, at, g in (("s18-room-tone.wav", 0.0, 0.5), ("s18-dreamers-breath.wav", 0.4, 0.45),
                        ("s18-lament.wav", 0.0, 0.6), ("s18-camera-servo.wav", 5.0, 0.5), ("s18-sub-swell.wav", 5.2, 0.6)):
        x = stems[name] / (np.abs(stems[name]).max() + 1e-9) * 0.7
        place(mix, x * g, at)
    loud = e2.METER.integrated_loudness(mix)
    mix = mix * 10 ** ((-20.0 - loud) / 20)
    wavfile.write(HERE / "auditions" / "16-dreamers-room.wav", SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    print("wrote auditions/16-dreamers-room.wav")

    # shot 17 (generated after shot 18's stems, so those stay identical on a re-run)
    lane = {
        "s17-crickets-drain.wav": crickets_drain(),
        "s17-door-hum.wav": door_hum(),
        "s17-foreboding-pedal.wav": foreboding_pedal(),
        "s17-breath-far.wav": breath_far(),
        "s17-reverse-swell.wav": reverse_swell(),
    }
    for name, x in lane.items():
        save(name, x)
    mix = np.zeros((n(LANE + 4.0), 2))
    for name, at, g in LANE_CUES:
        x = lane[name] / (np.abs(lane[name]).max() + 1e-9) * 0.7
        place(mix, x * g, at)
    loud = e2.METER.integrated_loudness(mix)
    mix = mix * 10 ** ((-22.0 - loud) / 20)
    wavfile.write(HERE / "auditions" / "17-lane-foreboding.wav", SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    print("wrote auditions/17-lane-foreboding.wav")

    # the room as a seamless looping bed under 18, 18b and 18c: room tone + the Dreamers breathing
    # (generated last so every stem above stays identical on a re-run)
    rt = room_tone(34.0)[n(1.0): n(33.0)]
    br = dreamers_breath(34.0)[n(2.0): n(34.0)]
    br = br / (np.abs(br).max() + 1e-9) * (np.abs(rt).max() + 1e-9)
    bed = rt + br * 0.9
    save("bed-dreamers-room.wav", e2.loop_seam(bed[: n(32.0)], 2.0), 0.5)


# shot 17 cue sheet (same values as Ep03Clips34): file, seconds after shot 17 starts, gain
LANE_CUES = (
    ("s17-crickets-drain.wav", 0.0, 0.35),
    ("s17-foreboding-pedal.wav", 0.0, 0.55),
    ("s17-door-hum.wav", 0.0, 0.3),
    ("s17-breath-far.wav", 2.5, 0.35),
    ("s17-reverse-swell.wav", 4.48, 0.5),  # ends on the start of the fade into 18 (6.08 s)
)


if __name__ == "__main__":
    main()
