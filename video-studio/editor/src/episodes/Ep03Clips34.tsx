import { Composition } from "remotion";
import { EpisodeComp } from "../episode/Episode";
import { episodeSchema } from "../episode/schema";
import { calculateEpisodeMetadata } from "../episode/timeline";

// Ep 3, clips 3 + 4 (shots 13-19: the Sleeping Temple, the tower window, the Sleeping Town, the Dreamers' room).
// Kept apart from Ep03 (clips 1 + 1b) while that one is being edited in Studio. Video = the 480p silent drafts
// (drafts/v2/silent), scaled up. Sound so far: wind chimes (13-15) and melody B over the window (15 -> 16), each
// a stem from episodes/ep03/sound/make_ep03_melody.py --stems; beds and the other cues are still to come
// (plan in episodes/ep03/sound/CUES.md).
//
// defaultProps stays a plain inline literal so Remotion Studio can save edits from the props panel
// back into this file. Don't replace it with helpers or imports.
export const Ep03Clips34: React.FC = () => (
  <Composition
    id="Ep03Clips34"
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
      endFadeCurve: "exponential",
      endFadeVideo: true,
      tailBlack: 1.0,
      bedCrossfade: 1.0,
      shots: [
        {
          id: "s13",
          note: "Tac climbs the naga stair to the Sleeping Temple; wind, a thin dusk jungle and far birds (bed-temple-dusk) under 13-15, wind chimes from here through 15",
          video: "episodes/ep03/drafts/v2/silent/13.mp4",
          bed: "episodes/ep03/sound/stems/bed-temple-dusk.wav",
          bedGain: 0.5,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s13-wind-chimes.wav",
              at: 0.5,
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
          note: "the tower window at dusk: the series theme's soft opening (Starlight Whiskers 0:00-0:25) over 15 -> 16, fading into the black; dusk turns to night in a slow 3 s fade. Shots 15 and 16 are doubled (~13.9 s each): each draft plus a continuation from its last frame, joined with a 0.75 s dissolve; melody B and its drone kept muted",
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
          note: "same framing at night: a shooting star crosses the sky at 6 s with a soft glassy shimmer; the theme plays on (melody B's night half kept muted)",
          video: "episodes/ep03/drafts/v2/silent/16-long.mp4",
          bed: null,
          bedGain: 0,
          sfx: [
            {
              file: "episodes/ep03/sound/stems/s16-shooting-star.wav",
              at: 6.0,
              gain: 0.4,
            },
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
          note: "placeholder: the generic brand end card (brand/mascot/graphics/endcard.mp4); ep 3 needs its own doctrine line (make_cards.py endcard --line ...). Plays muted under the theme's outro",
          video: "brand/mascot/graphics/endcard.mp4",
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
