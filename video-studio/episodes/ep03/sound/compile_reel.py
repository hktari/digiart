"""Compile the ep 3 clips 1 + 1b draft reel with sound.

Video: the silent drafts in drafts/v2/silent/, joined with the master-list transitions (fades, one slide).
Audio: one ambience bed per location plus the cues from make_ep03_sounds.py, placed on the same timeline.
Output: drafts/v2/ep03-clips1-1b-reel-sound.mp4 (480x864, 24 fps, AAC), loudness-normalised to about -16 LUFS.

    uv run --with numpy --with scipy --with pyloudnorm python video-studio/episodes/ep03/sound/compile_reel.py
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
from make_ep03_sounds import SR, e2, fade, n, pan, place  # noqa: E402

DRAFTS = HERE.parent / "drafts" / "v2" / "silent"
OUT = HERE.parent / "drafts" / "v2" / "ep03-clips1-1b-reel-sound.mp4"
TMP_WAV = HERE / "preview" / "_reel_mix.wav"

# shot, transition INTO the next shot (kind, seconds); kinds: cut | fade | slideleft
SHOTS = [
    ("01", ("fade", 0.5)),
    ("02", ("cut", 0)),
    ("03", ("fade", 0.5)),
    ("04", ("cut", 0)),
    ("05", ("slideleft", 0.6)),  # chapter change: Still Water -> jungle
    ("06", ("cut", 0)),
    ("07", ("cut", 0)),
    ("08", ("cut", 0)),
    ("09", ("cut", 0)),
    ("10", ("cut", 0)),
    ("11", ("cut", 0)),
    ("11b", ("hblur", 0.35)),  # Tac's reaction; then a whip blur sells the 60-degree camera turn to the leopard
    ("12", None),
]
END_FADE = 1.8  # unused for the ending now (see ROAR_AT / BLACK_AT)
ROAR_AT = 84.0     # 1:24 - the leopard roars
FADE_START = 84.35  # exponential fade to black starts just after the roar's onset
BLACK_AT = 87.0    # 1:27 - fully black; the roar is cut off: the outcome stays unknown
HOLD = 1.0         # silent black after


def dur(shot):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(DRAFTS / f"{shot}.mp4")], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def timeline():
    """Start time of each shot on the reel (xfade overlaps shorten the reel)."""
    starts, t = {}, 0.0
    for i, (shot, tr) in enumerate(SHOTS):
        starts[shot] = t
        d = dur(shot)
        overlap = tr[1] if tr and tr[0] != "cut" else 0.0
        t += d - overlap
    total = min(starts[SHOTS[-1][0]] + dur(SHOTS[-1][0]), BLACK_AT) + HOLD
    return starts, total


def video(starts, total):
    ins, chains = [], []
    for i, (shot, _) in enumerate(SHOTS):
        ins += ["-i", str(DRAFTS / f"{shot}.mp4")]
        chains.append(f"[{i}:v]fps=24,scale=480:864,setsar=1,format=yuv420p,settb=AVTB[v{i}]")
    cur = "v0"
    acc = dur(SHOTS[0][0])
    for i in range(1, len(SHOTS)):
        kind, d = SHOTS[i - 1][1]
        nxt = f"v{i}"
        out = f"x{i}"
        if kind == "cut":
            chains.append(f"[{cur}][{nxt}]concat=n=2:v=1:a=0,settb=AVTB[{out}]")
        else:
            chains.append(f"[{cur}][{nxt}]xfade=transition={kind}:duration={d}:offset={acc - d:.4f}[{out}]")
            acc -= d
        acc += dur(SHOTS[i][0])
        cur = out
    # exponential fade to black: brightness = (e^(-k x) - e^(-k D)) / (1 - e^(-k D)), x = time since FADE_START
    D, k = BLACK_AT - FADE_START, 1.7
    F = (f"if(lt(T,{FADE_START}),1,if(gt(T,{BLACK_AT}),0,"
         f"(exp(-{k}*(T-{FADE_START}))-exp(-{k}*{D:.3f}))/(1-exp(-{k}*{D:.3f}))))")
    chains.append(f"[{cur}]trim=0:{BLACK_AT},setpts=PTS-STARTPTS,tpad=stop_mode=add:stop_duration={HOLD}:color=black,"
                  f"format=yuv420p[vc]")
    chains.append(f"color=c=black:s=480x864:r=24:d={total:.3f},format=yuv420p[bk]")
    chains.append(f"[vc][bk]blend=all_expr='A*({F})+B*(1-({F}))',format=yuv420p[vout]")
    return ins, ";".join(chains)


def bed_loop(make, sec):
    b = make()
    reps = int(np.ceil(sec / (len(b) / SR))) + 1
    return np.concatenate([b] * reps)[: n(sec)]


def audio(starts, total):
    mix = np.zeros((n(total) + SR, 2))
    t = starts
    # --- Still Water: shots 1-5 (river clearing bed), crossfade out across the slide
    sw_end = t["06"] + 0.6
    sw = bed_loop(e2.bed_clearing, sw_end) * 0.35
    place(mix, fade(sw, 1.0, 0.8), 0.0)
    # small touches: the pixel slipping under (shot 2, near its end), the pop-up at Tac's nose (shot 5)
    place(mix, pan(e2.sfx_tea_drop()[:, 0] if e2.sfx_tea_drop().ndim == 2 else e2.sfx_tea_drop(), 0.1) * 0.5, t["02"] + 7.6)
    flick = e2.sfx_pixel_flicker()
    place(mix, (flick if flick.ndim == 2 else pan(flick, 0)) * 0.25, t["05"] + 0.4)
    # --- jungle: shots 6-7 bed, into cue 12 (which carries its own bed) at shot 8
    jg = s3.jungle_bed(t["08"] - t["06"] + 0.4)
    place(mix, fade(jg * 0.6, 0.8, 0.4), t["06"])
    # shot 9: the omen plays on and the rustle lands at 5.75 s, just before Tac startles (~6.0 s); cut to 10 on it
    RUSTLE9 = 5.75
    c12 = s3.guardian_into_rustle(shot8=dur("08"), shot9=dur("09"), rustle_at=RUSTLE9)
    place(mix, c12 * 1.0, t["08"])
    # shot 10: the thicket keeps stirring (bursts on the leaf flicks), tense low bed, a held-breath heartbeat
    place(mix, s3.rustles_in_thicket(dur("10")) * 1.8, t["10"])
    place(mix, s3.heartbeat(dur("10"), 80, 96, 0.5), t["10"] + 0.6)
    lowbed = s3.jungle_bed(dur("10") + 0.5) * 0.12
    place(mix, fade(lowbed, 0.3, 0.3), t["10"] + 1.0)
    # 10 -> 11: the biggest rustle peaks on the cut and turns into the peafowl's feather rattle; relief, birds back
    place(mix, s3.rustle_burst(0.7, 1.7, 0.3), t["11"] - 0.35)
    place(mix, s3.feather_rattle(1.4) * 1.4, t["11"] + 0.1)
    pre12 = t["12"] + 0.17 - 3.0  # drum hit lands mid-whip
    jg2 = s3.jungle_bed(pre12 - t["11"] + 0.6)
    g = np.linspace(0.35, 0.6, len(jg2))
    hush = n(t["11b"] + 1.3 - t["11"])  # the forest hushes when Tac hears the growl
    if 0 < hush < len(g):
        k = min(n(0.4), len(g) - hush)
        g[hush:hush + k] *= np.linspace(1, 0.25, k)
        g[hush + k:] *= 0.25
    place(mix, fade(jg2 * g[:, None], 0.4, 0.5), t["11"])
    # 11b: Tac's reaction: a low, far growl from the trees is what he hears; his heartbeat starts
    place(mix, s3.big_cat_growl(2.2, 0.55), t["11b"] + 1.2)
    place(mix, s3.heartbeat(dur("11b") - 1.6, 70, 90, 0.4), t["11b"] + 1.8)
    for at in (0.8, 2.2, 3.4):
        place(mix, pan(e2.bird(np.random.default_rng(int(at * 10)).uniform(2600, 3400)), 0.5) * 0.15, t["11"] + at)
    # 11 -> 12: the drum (swell under the end of 11, hit mid-whip), its bed drops on the hit
    c11 = s3.leopard_cut(pre=3.0, shot=dur("12"))
    place(mix, c11 * 1.0, pre12)
    # shot 12: Tac's heartbeat quickening under the drum ring; at 1:24 the roar; exponential fade to black by 1:27,
    # the roar cut off in the dark (outcome unknown), then a second of silence
    hb_len = ROAR_AT - (t["12"] + 0.6)
    if hb_len > 0.5:
        place(mix, s3.heartbeat(hb_len, 100, 130, 0.6), t["12"] + 0.6)
    place(mix, s3.big_cat_roar(2.8) * 4.0, ROAR_AT)
    mix = mix[: n(total)]
    D, k = BLACK_AT - FADE_START, 1.7
    tt = np.arange(len(mix)) / SR
    x = np.clip(tt - FADE_START, 0, None)
    gain = np.where(tt < FADE_START, 1.0, (np.exp(-k * x) - np.exp(-k * D)) / (1 - np.exp(-k * D)))
    gain = np.clip(gain, 0, 1)
    gain[tt >= BLACK_AT] = 0.0
    mix *= gain[:, None]
    # static loudness to about -15 LUFS, then a soft limiter (tanh) so peaks stay under 0 dBFS; no dynamic
    # processing, so the exponential fade keeps its shape
    loud = e2.METER.integrated_loudness(mix)
    mix = mix * 10 ** ((-15.0 - loud) / 20)
    mix = np.tanh(mix / 0.8) * 0.8
    wavfile.write(TMP_WAV, SR, (mix * 32767).astype(np.int16))


def main():
    starts, total = timeline()
    for shot, st in starts.items():
        print(f"shot {shot} starts {st:6.2f} s")
    print(f"total {total:.2f} s")
    audio(starts, total)
    ins, graph = video(starts, total)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-i", str(TMP_WAV),
                    "-filter_complex", graph + f";[{len(SHOTS)}:a]volume=1.0[aout]",
                    "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", str(OUT)], check=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
