"""Cut Boštjan's series theme, "Starlight Whiskers (Glitch Warp Edit)", into stems for ep 3.

The theme (174.5 s, ~89 bpm, C# major) is Tac's: a nomad travelling the galaxy through the digital network,
materialising in unknown worlds. It plays where he is alone with his thoughts, and on intros and outros.
Sections: 0:00-0:23 soft pad intro (melody, no bass or drums); 0:23-0:56 melody over light glitch rhythm;
0:56-1:42 full; 1:43-2:15 break; 2:16-2:37 climax; 2:37-2:54 low pad outro with a last hit at 2:47.98.

    uv run --with numpy --with scipy --with pyloudnorm python video-studio/episodes/ep03/sound/make_ep03_theme.py

Expects the source at sources/starlight-whiskers-glitch-warp-edit.wav (media is not in git; it is in the
Drive backup). Writes stems/ (peak-normalised like export_stems.py; levels live in Ep03Clips34):
  s01-theme-intro.wav   0:00-0:11, faded out over the last 3 s: the episode's opening, shot 1 into the tease
  s15-theme-window.wav  0:00-0:23.5, the soft opening, ending on its own wind-down (3 s fade) before the glitch section enters at 0:23.75: shots 15 -> 16, before the black
  s19-theme-outro.wav   2:37.0 to the end, a slow 5 s fade-in; its last hit (10.98 s in) lands on the end card
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from export_stems import load_source, save  # noqa: E402
from make_ep03_sounds import fade  # noqa: E402

THEME = HERE / "sources" / "starlight-whiskers-glitch-warp-edit.wav"
OUTRO_START = 157.0
OUTRO_HIT = 167.98 - OUTRO_START  # 10.98 s into the outro stem


def main():
    save("s01-theme-intro.wav", fade(load_source(THEME, 0.0, 11.0), 0.05, 3.0), 0.8)
    save("s15-theme-window.wav", fade(load_source(THEME, 0.0, 23.5), 0.05, 3.0), 0.8)
    save("s19-theme-outro.wav", fade(load_source(THEME, OUTRO_START, 174.47), 5.0, 0.5), 0.8)


if __name__ == "__main__":
    main()
