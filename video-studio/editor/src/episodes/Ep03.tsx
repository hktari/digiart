import { Composition } from "remotion";
import { EpisodeComp } from "../episode/Episode";
import { episodeSchema } from "../episode/schema";
import { calculateEpisodeMetadata } from "../episode/timeline";

// Ep 3, the whole episode: clips 1 + 1b (shots 1-12, Still Water and the jungle, ending on the leopard's roar,
// a fade to black and a silent hold) and clips 3 + 4 (shots 13-19, the Sleeping Temple, the window, the Sleeping
// Town, the Dreamers' room, the theme and the end card). Merged from Ep03 + Ep03Clips34 on 3 Dec. Every bed and sound effect is its own stem in episodes/ep03/sound/stems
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
      endFade: 1.5,
      endAt: null,
      endFadeCurve: "exponential" as const,
      endFadeVideo: true,
      tailBlack: 1,
      bedCrossfade: 1,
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
            type: "fade" as const,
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
              at: 3,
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
              at: 7.2,
              gain: 0.5,
            },
          ],
          next: {
            type: "cut" as const,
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
              at: 2,
              gain: 0.5,
            },
            {
              file: "episodes/ep03/sound/stems/s03-birds-takeoff.wav",
              at: 1.35,
              gain: 0.45,
            },
            {
              file: "episodes/ep03/sound/stems/s03-birds-takeoff.wav",
              at: 1,
              gain: 0.45,
            },
          ],
          next: {
            type: "fade" as const,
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
            type: "cut" as const,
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
            type: "slide" as const,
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
            type: "cut" as const,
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
            type: "cut" as const,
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
              gain: 1,
            },
            {
              file: "episodes/ep03/sound/stems/s08-eyes-ignite.wav",
              at: 4.5,
              gain: 0,
            },
          ],
          next: {
            type: "cut" as const,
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
              gain: 1,
            },
          ],
          next: {
            type: "cut" as const,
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
            {
              file: "episodes/ep03/sound/stems/s10-rustle-3.wav",
              at: 2.4,
              gain: 0.9,
            },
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
              gain: 1,
            },
          ],
          next: {
            type: "cut" as const,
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
            type: "cut" as const,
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
              gain: 1,
            },
          ],
          next: {
            type: "whip" as const,
            seconds: 0.35,
          },
        },
        {
          id: "s12",
          note: "the leopard's stare: the roar on the open jaw (attack 0.4 s, as the whip clears; the mouth closes by ~1.5-2.3 s), then the held stare with the mouth shut, the drum ringing and a quickening heartbeat; ends 5.58 s in (1:28.5), the exponential fade to black, silence and 1 s of black, outcome unknown; the temple fades in from black; muted alternates: the earlier recorded roar, the synthesized roar, the snarl-hiss",
          video: "episodes/ep03/drafts/v2/silent/12.mp4",
          out: 5.58,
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
              gain: 1,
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
            type: "fadeout" as const,
            seconds: 2.65,
            hold: 1,
            fadeIn: 0.5,
            soundIn: 4,
          },
        },
        {
          id: "s13",
          note: "Tac climbs the naga stair to the Sleeping Temple; wind, a thin dusk jungle and far birds (bed-temple-dusk) under 13-15, wind chimes from 2 s (after the wind has risen out of the black) through 15",
          video: "episodes/ep03/drafts/v2/silent/13.mp4",
          bed: "episodes/ep03/sound/stems/bed-temple-dusk.wav",
          bedGain: 0.5,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s13-wind-chimes.wav",
              at: 2,
              gain: 0.25,
            },
          ],
          next: {
            type: "fade",
            seconds: 0.5,
          },
        },
        {
          id: "s14",
          note: "climbs the cable; wind on the tower; the camera swivels to follow him (3.4 s) and again when he pauses and glances up (4.8 s), then its lens focuses on him",
          video: "episodes/ep03/drafts/v2/silent/14.mp4",
          bed: "episodes/ep03/sound/stems/bed-temple-dusk.wav",
          bedGain: 0.5,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s14-camera-servo.wav",
              at: 3.4,
              gain: 0.5,
            },
          ],
          next: {
            type: "fade",
            seconds: 0.5,
          },
        },
        {
          id: "s15",
          note: "the tower window at dusk: the series theme's soft opening (Starlight Whiskers 0:00-0:23.5, ending on its own wind-down before the next section) over 15 -> 16; dusk turns to night in a slow 3 s fade. Shots 15 and 16 are doubled (~13.9 s each): each draft plus a continuation from its last frame, joined with a 0.75 s dissolve; melody B and its drone kept muted",
          video: "episodes/ep03/drafts/v2/silent/15-long.mp4",
          bed: "episodes/ep03/sound/stems/bed-temple-dusk.wav",
          bedGain: 0.25,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s15-theme-window.wav",
              at: 0,
              gain: 0.6,
            },
            {
              file: "episodes/ep03/sound/stems/s15-melody-dusk.wav",
              at: 0,
              gain: 0,
            },
            {
              file: "episodes/ep03/sound/stems/s15-drone.wav",
              at: 0,
              gain: 0,
            },
          ],
          next: {
            type: "fade",
            seconds: 3,
          },
        },
        {
          id: "s16",
          note: "same framing at night: a shooting star crosses the sky at 6 s (silent); the theme plays on (melody B's night half kept muted)",
          video: "episodes/ep03/drafts/v2/silent/16-long.mp4",
          bed: null,
          bedGain: 0,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s16-melody-night.wav",
              at: 0,
              gain: 0,
            },
          ],
          next: {
            type: "fadeblack",
            seconds: 1.0,
          },
          fx: [
            {
              type: "shootingStar",
              at: 6.0,
              seconds: 0.9,
              from: [0.27, 0.08],
              to: [0.6, 0.19],
            },
          ],
        },
        {
          id: "s17",
          note: "the lane into the Sleeping Town, foreboding leading into the room: crickets fall silent one by one, a low bowed D pedal (the lament's drone note) creeps in from the black, the doorway's buzz rises, the Dreamers' breathing heard through the door from 2.5 s, a reversed swell ending on the fade into 18",
          video: "episodes/ep03/drafts/v2/silent/17.mp4",
          bed: null,
          bedGain: 0,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s17-crickets-drain.wav",
              at: 0,
              gain: 0.35,
            },
            {
              file: "episodes/ep03/sound/stems/s17-foreboding-pedal.wav",
              at: 0,
              gain: 0.55,
            },
            {
              file: "episodes/ep03/sound/stems/s17-door-hum.wav",
              at: 0,
              gain: 0.3,
            },
            {
              file: "episodes/ep03/sound/stems/s17-breath-far.wav",
              at: 2.5,
              gain: 0.35,
            },
            {
              file: "episodes/ep03/sound/stems/s17-reverse-swell.wav",
              at: 4.48,
              gain: 0.5,
            },
          ],
          next: {
            type: "fade",
            seconds: 0.5,
          },
        },
        {
          id: "s18",
          note: "the Dreamers' room, scary with a tragic undertone: the room bed (hum, fans and the Dreamers breathing in near unison, shared with 18b and 18c), a low cello lament D3 -> C#3 grinding on the drone (rings into 19), the rack camera's servo + beep (draft 18 v2: it swivels 2.2-3.5 s, the click on the lock-on, the beep after), a sub swell into the cut",
          video: "episodes/ep03/drafts/v2/silent/18.mp4",
          bed: "episodes/ep03/sound/stems/bed-dreamers-room.wav",
          bedGain: 0.5,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s18-lament.wav",
              at: 0,
              gain: 0.6,
            },
            {
              file: "episodes/ep03/sound/stems/s18-camera-servo.wav",
              at: 2.2,
              gain: 0.5,
            },
            {
              file: "episodes/ep03/sound/stems/s18-sub-swell.wav",
              at: 5.2,
              gain: 0.6,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s18b",
          note: "the caretaker (shocking, serious, neglected): a Mosskin wipes a slumped Dreamer's visor and straightens its cable; Tac frozen behind the toppled rack. The lament from 18 rings on under it",
          video: "episodes/ep03/drafts/v2/silent/18b.mp4",
          bed: "episodes/ep03/sound/stems/bed-dreamers-room.wav",
          bedGain: 0.5,
          sfx: [],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s18c",
          note: "Tac tries to reach a Dreamer: touches its hand, waits, ears droop; it never notices. The theme's outro (2:37 on) creeps in from 3.1 s (5 s fade-in, low) as he gives up, alone with his thoughts; its last hit lands as the end card comes out of the black",
          video: "episodes/ep03/drafts/v2/silent/18c.mp4",
          bed: "episodes/ep03/sound/stems/bed-dreamers-room.wav",
          bedGain: 0.5,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s19-theme-outro.wav",
              at: 3.1,
              gain: 0.35,
            },
          ],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
        {
          id: "s19",
          note: "the pixel races into the Dreamer's helmet; fade to black (end card to come)",
          video: "episodes/ep03/drafts/v2/silent/19.mp4",
          bed: "episodes/ep03/sound/stems/bed-dreamers-room.wav",
          bedGain: 0.5,
          sfx: [],
          next: {
            type: "fadeblack",
            seconds: 1,
          },
        },
        {
          id: "endcard",
          note: 'the Ep 3 end card: "Lost is a place too. Look around, the path will find you." (make_cards.py endcard --line ... --out ep03-endcard.mp4 --seconds 7: a ~5 s hold). Plays muted under the theme\'s outro',
          video: "brand/mascot/graphics/ep03-endcard.mp4",
          bed: null,
          bedGain: 0,
          sfx: [],
          next: {
            type: "cut",
            seconds: 0,
          },
        },
      ],
    }}
  />
);
