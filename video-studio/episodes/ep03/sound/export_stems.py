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


if __name__ == "__main__":
    main()
