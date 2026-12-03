import { Composition } from "remotion";
import { EpisodeComp } from "../episode/Episode";
import { episodeSchema } from "../episode/schema";
import { calculateEpisodeMetadata } from "../episode/timeline";

// Ep 3, clips 1 + 1b (Still Water and the jungle): port of episodes/ep03/sound/compile_reel.py, set up for
// manual sfx editing. Every bed and sound effect is its own stem in episodes/ep03/sound/stems
// (export_stems.py), so cues can be moved, re-gained or removed in Studio's props panel.
// Video = the 480p silent motion drafts (drafts/v2/silent), scaled up to 1080x1920.
//
// defaultProps stays a plain inline literal so Remotion Studio can save edits from the props panel
// back into this file. Don't replace it with helpers or imports.
export const Ep03: React.FC = () => (
  <Composition
    id="Ep03"
    component={EpisodeComp}
    schema={episodeSchema}
    calculateMetadata={calculateEpisodeMetadata}
    durationInFrames={1}
    fps={24}
    width={1080}
    height={1920}
    defaultProps={{
      width: 1080,
      height: 1920,
      fps: 24,
      bedTrim: 1,
      startFade: 0.6,
      endFade: 2.65,
      endAt: 88.5,
      endFadeCurve: "exponential",
      endFadeVideo: true,
      tailBlack: 1.0,
      bedCrossfade: 1.0,
      shots: [
        {
          id: "s01",
          note: "the pixel leads Tac left to right along the log; the series theme's opening (Starlight Whiskers 0:00-0:11) under it, fading out as the tease starts",
          video: "episodes/ep03/drafts/v2/silent/01.mp4",
          bed: "episodes/ep03/sound/stems/bed-still-water.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s01-theme-intro.wav",
              at: 0,
              gain: 0.6,
            },
          ],
          next: {
            type: "fade",
            seconds: 0.5,
          },
        },
        {
          id: "s02",
          note: "the tease: surface -> overhead -> under (two joined halves); the pixel's moves each get a cue (tracked from the draft): pops up 1.85, swoops across his face 3.0, hovers at his nose 3.75, drifts down 4.9; plip as it slips under",
          video: "episodes/ep03/drafts/v2/silent/02.mp4",
          bed: "episodes/ep03/sound/stems/bed-still-water.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s02-pixel-rise.wav",
              at: 1.85,
              gain: 0.35,
            },
            {
              file: "episodes/ep03/sound/stems/s02-pixel-swoop.wav",
              at: 3.0,
              gain: 0.35,
            },
            {
              file: "episodes/ep03/sound/stems/s02-pixel-hover.wav",
              at: 3.75,
              gain: 0.3,
            },
            {
              file: "episodes/ep03/sound/stems/s02-pixel-descend.wav",
              at: 4.9,
              gain: 0.3,
            },
            {
              file: "episodes/ep03/sound/stems/s02-pixel-plip.wav",
              at: 7.6,
              gain: 0.5,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s03",
          note: 'lost on the rail with the Mosskin, birds lift off; a Mosskin grunts a content "hm" as Tac settles (1.2 s), the birds take off (1.55 s)',
          video: "episodes/ep03/drafts/v2/silent/03.mp4",
          bed: "episodes/ep03/sound/stems/bed-still-water.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s03-mosskin-grunt.wav",
              at: 1.2,
              gain: 0.5,
            },
            {
              file: "episodes/ep03/sound/stems/s03-birds-takeoff.wav",
              at: 1.55,
              gain: 0.45,
            },
          ],
          next: {
            type: "fade",
            seconds: 0.5,
          },
        },
        {
          id: "s04",
          note: "the reflection, spires upside down",
          video: "episodes/ep03/drafts/v2/silent/04.mp4",
          bed: "episodes/ep03/sound/stems/bed-still-water.wav",
          bedGain: 0.35,
          sfx: [],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s05",
          note: "the pixel pops up at his nose; slide = chapter change into the jungle",
          video: "episodes/ep03/drafts/v2/silent/05.mp4",
          bed: "episodes/ep03/sound/stems/bed-still-water.wav",
          bedGain: 0.35,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s05-pixel-flicker.wav",
              at: 0.4,
              gain: 0.3,
            },
          ],
          next: {
            type: "slide",
            seconds: 0.6,
          },
        },
        {
          id: "s06",
          note: "the guardian in the distance",
          video: "episodes/ep03/drafts/v2/silent/06.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0.36,
          sfx: [],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s07",
          note: "beside the guardian, it towers over him",
          video: "episodes/ep03/drafts/v2/silent/07.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0.36,
          sfx: [],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s08",
          note: "eyes light at ~5.5 s; the jungle drains to silence first; the omen (double bass, from Bostjan's reference) enters 2 s before the eyes and plays on into shot 9; eyes-ignite (v1 glass tone, lands 5.5 s) is a muted alternate",
          video: "episodes/ep03/drafts/v2/silent/08.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s08-jungle-drain.wav",
              at: 0,
              gain: 0.5,
            },
            {
              file: "episodes/ep03/sound/stems/s08-omen-double-bass.wav",
              at: 3.5,
              gain: 1.0,
            },
            {
              file: "episodes/ep03/sound/stems/s08-eyes-ignite.wav",
              at: 4.5,
              gain: 0,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s09",
          note: "carefree stroll under the omen; the rustle at 5.75 s, Tac startles ~6.0 s; cut on it",
          video: "episodes/ep03/drafts/v2/silent/09.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s09-jungle-creep.wav",
              at: 0,
              gain: 0.4,
            },
            {
              file: "episodes/ep03/sound/stems/s09-bush-rustle.wav",
              at: 5.75,
              gain: 1.0,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s10",
          note: "the thicket keeps stirring (rustle-1..5, one per leaf flick: sync each to the picture), held-breath heartbeat; the biggest rustle peaks on the cut",
          video: "episodes/ep03/drafts/v2/silent/10.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0.07,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s10-rustle-3.wav",
              at: 0.5,
              gain: 0.9,
            },
            // {
            //   file: "episodes/ep03/sound/stems/s10-rustle-2.wav",
            //   at: 1.6,
            //   gain: 0.9
            // },
            {
              file: "episodes/ep03/sound/stems/s10-rustle-3.wav",
              at: 2.4,
              gain: 0.9,
            },
            // {
            //   file: "episodes/ep03/sound/stems/s10-rustle-4.wav",
            //   at: 3.9,
            //   gain: 0.9,
            // },
            {
              file: "episodes/ep03/sound/stems/s10-rustle-2.wav",
              at: 5.2,
              gain: 0.9,
            },
            {
              file: "episodes/ep03/sound/stems/s10-heartbeat.wav",
              at: 0.6,
              gain: 0.6,
            },
            {
              file: "episodes/ep03/sound/stems/s10-rustle-peak.wav",
              at: 6.23,
              gain: 1.0,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s11",
          note: "the rustle was the peafowl: feather rattle, relief, birds back (three calls)",
          video: "episodes/ep03/drafts/v2/silent/11.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0.27,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s11-feather-rattle.wav",
              at: 0.1,
              gain: 0.9,
            },
            {
              file: "episodes/ep03/sound/stems/s11-bird-1.wav",
              at: 0.8,
              gain: 0.25,
            },
            {
              file: "episodes/ep03/sound/stems/s11-bird-2.wav",
              at: 2.2,
              gain: 0.25,
            },
            {
              file: "episodes/ep03/sound/stems/s11-bird-3.wav",
              at: 3.4,
              gain: 0.25,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s11b",
          note: "Tac's reaction: the forest hushes, a far growl, ears drop; the drum's swell starts here, its hit lands mid-whip",
          video: "episodes/ep03/drafts/v2/silent/11b.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0.09,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s11b-growl-far.wav",
              at: 1.2,
              gain: 0.6,
            },
            {
              file: "episodes/ep03/sound/stems/s11b-heartbeat.wav",
              at: 1.8,
              gain: 0.5,
            },
            {
              file: "episodes/ep03/sound/stems/s12-ominous-drum.wav",
              at: 2.99,
              gain: 1.0,
            },
          ],
          next: {
            type: "whip",
            seconds: 0.35,
          },
        },
        {
          id: "s12",
          note: "the leopard's stare: the roar on the open jaw (attack 0.4 s, as the whip clears; the mouth closes by ~1.5-2.3 s), then the held stare with the mouth shut, the drum ringing and a quickening heartbeat; exponential fade to black by 1:28.5 (endAt), outcome unknown; muted alternates: the earlier recorded roar, the synthesized roar, the snarl-hiss",
          video: "episodes/ep03/drafts/v2/silent/12.mp4",
          bed: "episodes/ep03/sound/stems/bed-jungle.wav",
          bedGain: 0.04,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s12-heartbeat-long.wav",
              at: 1.7,
              gain: 0.7,
            },
            {
              file: "episodes/ep03/sound/stems/s12-leopard-roar.wav",
              at: 0.3,
              gain: 1.0,
            },
            {
              file: "episodes/ep03/sound/stems/s12-leopard-roar-alt.wav",
              at: 0.16,
              gain: 0,
            },
            {
              file: "episodes/ep03/sound/stems/s12-roar.wav",
              at: 0.4,
              gain: 0,
            },
            {
              file: "episodes/ep03/sound/stems/s12-snarl-hiss.wav",
              at: 0.4,
              gain: 0,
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
