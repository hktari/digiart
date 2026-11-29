import type { Episode, Shot, Transition } from "../episode/schema";

// Ep 2 "Tac in Pa Khiao": port of drafts/rough_cut.py --finals (transitions v5 + 10b ending).
// Beds and SFX come from sound/auditions (see sound/CUES.md); the chime is the brand chime.

const EP = "episodes/ep02";
const aud = (name: string) => `${EP}/sound/auditions/${name}.wav`;
const final = (id: string) => `${EP}/finals/1080/${id}.mp4`;

const cut: Transition = { type: "cut", seconds: 0 };
const fade = (seconds: number): Transition => ({ type: "fade", seconds });
const fadeblack = (seconds: number): Transition => ({
  type: "fadeblack",
  seconds,
});
const slide: Transition = { type: "slide", seconds: 0.55 }; // chapter changes only, like ep 1

const shot = (
  id: string,
  bed: string | null,
  bedGain: number,
  sfx: [string, number, number][],
  next: Transition,
  video = final(id),
): Shot => ({
  id,
  video,
  bed: bed ? aud(bed) : null,
  bedGain,
  sfx: sfx.map(([file, at, gain]) => ({
    file: file === "CHIME" ? "brand/mascot/sound/chime.wav" : aud(file),
    at,
    gain,
  })),
  next,
});

export const ep02: Episode = {
  width: 1080,
  height: 1920,
  fps: 30,
  bedTrim: 0.75,
  startFade: 0.4,
  endFade: 1.2,
  shots: [
    shot("s01", "16-bed-hillside", 0.35, [], fade(0.8)), // arrival, time passes
    shot("s02", "16-bed-hillside", 0.35, [], fade(1.2)), // carriers fade into stillness
    shot("s03", "16-bed-hillside", 0.35, [], slide), // chapter: exploring begins
    shot(
      "s04",
      "01-bed-clearing",
      0.35,
      [
        ["04-shard-chime", 0.4, 0.9],
        ["05-stone-blink", 1.0, 0.8],
      ],
      fade(0.6), // over to the bridge
    ),
    shot("s04b", "01-bed-clearing", 0.35, [], fadeblack(1.2)), // down the hatch
    shot("s05", "02-bed-hall", 0.35, [["06-mimosa-fold", 0.8, 1.0]], cut),
    shot("s06", "02-bed-hall", 0.35, [["07-headset-diode", 1.6, 0.9]], cut),
    shot("s07", "02-bed-hall", 0.35, [["08-tea-drop", 0.9, 1.0]], slide), // chapter: the presence
    shot("s08", null, 0, [["15-naga-pass-violent", 0.0, 1.0]], cut),
    shot("s08b", "01-bed-clearing", 0.15, [], cut),
    shot("s08c", "01-bed-clearing", 0.3, [], fade(0.8)), // the rain comes
    shot("s09", "01-bed-clearing", 0.25, [["17-rain-long", 0.0, 0.9]], cut), // rain runs on into 10
    shot("s09b", null, 0, [], cut),
    shot(
      "s10",
      "01-bed-clearing",
      0.3,
      [["14-scale-awaken", 1.0, 1.0]],
      fade(0.8),
    ),
    shot("s10b", "01-bed-clearing", 0.3, [], fade(2.5)), // day into night in place
    shot(
      "s11",
      "03-bed-night-river",
      0.4,
      [["12-pixel-flicker", 0.6, 0.9]],
      fade(1.5),
    ),
    shot("s12", "03-bed-night-river", 0.4, [], fadeblack(1.4)),
    shot(
      "endcard",
      "03-bed-night-river",
      0.25,
      [["CHIME", 0.4, 0.9]],
      cut,
      `${EP}/drafts/ep02-endcard.mp4`,
    ),
  ],
};
