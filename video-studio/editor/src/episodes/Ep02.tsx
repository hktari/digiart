import { Composition } from "remotion";
import { EpisodeComp } from "../episode/Episode";
import { episodeSchema } from "../episode/schema";
import { calculateEpisodeMetadata } from "../episode/timeline";

// Ep 2 "Tac in Pa Khiao": port of drafts/rough_cut.py --finals (transitions v5 + 10b ending).
// Beds and SFX come from sound/auditions (see sound/CUES.md); the chime is the brand chime.
//
// defaultProps stays a plain inline literal so Remotion Studio can save edits from the props panel
// back into this file. Don't replace it with helpers or imports.
export const Ep02: React.FC = () => (
  <Composition
    id="Ep02"
    component={EpisodeComp}
    schema={episodeSchema}
    calculateMetadata={calculateEpisodeMetadata}
    durationInFrames={1}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{
      width: 1080,
      height: 1920,
      fps: 30,
      bedTrim: 0.75,
      startFade: 0.4,
      endFade: 1.2,
      shots: [
        {
          id: "s01",
          note: "arrival, time passes",
          video: "episodes/ep02/finals/1080/s01.mp4",
          bed: "episodes/ep02/sound/auditions/16-bed-hillside.wav",
          bedGain: 0.35,
          sfx: [],
          next: {
            type: "fade",
            seconds: 0.8,
          },
        },
        {
          id: "s02",
          note: "carriers fade into stillness",
          video: "episodes/ep02/finals/1080/s02.mp4",
          bed: "episodes/ep02/sound/auditions/16-bed-hillside.wav",
          bedGain: 0.35,
          sfx: [],
          next: {
            type: "fade",
            seconds: 1.2,
          },
        },
        {
          id: "s03",
          note: "slide: chapter, exploring begins",
          video: "episodes/ep02/finals/1080/s03.mp4",
          bed: "episodes/ep02/sound/auditions/16-bed-hillside.wav",
          bedGain: 0.35,
          sfx: [],
          next: {
            type: "slide",
            seconds: 0.55,
          },
        },
        {
          id: "s04",
          note: "over to the bridge",
          video: "episodes/ep02/finals/1080/s04.mp4",
          bed: "episodes/ep02/sound/auditions/01-bed-clearing.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/04-shard-chime.wav",
              at: 0.4,
              gain: 0.9,
            },
            {
              file: "episodes/ep02/sound/auditions/05-stone-blink.wav",
              at: 1,
              gain: 0.8,
            },
          ],
          next: {
            type: "fade",
            seconds: 0.6,
          },
        },
        {
          id: "s04b",
          note: "down the hatch",
          video: "episodes/ep02/finals/1080/s04b.mp4",
          bed: "episodes/ep02/sound/auditions/01-bed-clearing.wav",
          bedGain: 0.35,
          sfx: [],
          next: {
            type: "fadeblack",
            seconds: 1.2,
          },
        },
        {
          id: "s05",
          note: "",
          video: "episodes/ep02/finals/1080/s05.mp4",
          bed: "episodes/ep02/sound/auditions/02-bed-hall.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/06-mimosa-fold.wav",
              at: 0.8,
              gain: 1,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s06",
          note: "",
          video: "episodes/ep02/finals/1080/s06.mp4",
          bed: "episodes/ep02/sound/auditions/02-bed-hall.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/07-headset-diode.wav",
              at: 1.6,
              gain: 0.9,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s07",
          note: "slide: chapter, the presence",
          video: "episodes/ep02/finals/1080/s07.mp4",
          bed: "episodes/ep02/sound/auditions/02-bed-hall.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/08-tea-drop.wav",
              at: 0.9,
              gain: 1,
            },
          ],
          next: {
            type: "slide",
            seconds: 0.55,
          },
        },
        {
          id: "s08",
          note: "",
          video: "episodes/ep02/finals/1080/s08.mp4",
          bed: null,
          bedGain: 0,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/15-naga-pass-violent.wav",
              at: 0,
              gain: 1,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s08b",
          note: "",
          video: "episodes/ep02/finals/1080/s08b.mp4",
          bed: "episodes/ep02/sound/auditions/01-bed-clearing.wav",
          bedGain: 0.15,
          sfx: [],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s08c",
          note: "the rain comes",
          video: "episodes/ep02/finals/1080/s08c.mp4",
          bed: "episodes/ep02/sound/auditions/01-bed-clearing.wav",
          bedGain: 0.3,
          sfx: [],
          next: {
            type: "fade",
            seconds: 0.8,
          },
        },
        {
          id: "s09",
          note: "rain runs on through 9b into 10",
          video: "episodes/ep02/finals/1080/s09.mp4",
          bed: "episodes/ep02/sound/auditions/01-bed-clearing.wav",
          bedGain: 0.25,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/17-rain-long.wav",
              at: 0,
              gain: 0.9,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s09b",
          note: "",
          video: "episodes/ep02/finals/1080/s09b.mp4",
          bed: null,
          bedGain: 0,
          sfx: [],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s10",
          note: "",
          video: "episodes/ep02/finals/1080/s10.mp4",
          bed: "episodes/ep02/sound/auditions/01-bed-clearing.wav",
          bedGain: 0.3,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/14-scale-awaken.wav",
              at: 1,
              gain: 1,
            },
          ],
          next: {
            type: "fade",
            seconds: 0.8,
          },
        },
        {
          id: "s10b",
          note: "day into night in place: same framing, Tac on the same spot",
          video: "episodes/ep02/finals/1080/s10b.mp4",
          bed: "episodes/ep02/sound/auditions/01-bed-clearing.wav",
          bedGain: 0.3,
          sfx: [],
          next: {
            type: "fade",
            seconds: 2.5,
          },
        },
        {
          id: "s11",
          note: "",
          video: "episodes/ep02/finals/1080/s11.mp4",
          bed: "episodes/ep02/sound/auditions/03-bed-night-river.wav",
          bedGain: 0.4,
          sfx: [
            {
              file: "episodes/ep02/sound/auditions/12-pixel-flicker.wav",
              at: 0.6,
              gain: 0.9,
            },
          ],
          next: {
            type: "fade",
            seconds: 1.5,
          },
        },
        {
          id: "s12",
          note: "",
          video: "episodes/ep02/finals/1080/s12.mp4",
          bed: "episodes/ep02/sound/auditions/03-bed-night-river.wav",
          bedGain: 0.4,
          sfx: [],
          next: {
            type: "fadeblack",
            seconds: 1.4,
          },
        },
        {
          id: "endcard",
          note: "",
          video: "episodes/ep02/drafts/ep02-endcard.mp4",
          bed: "episodes/ep02/sound/auditions/03-bed-night-river.wav",
          bedGain: 0.25,
          sfx: [
            {
              file: "brand/mascot/sound/chime.wav",
              at: 0.4,
              gain: 0.9,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
      ],
    }}
  />
);
