import { z } from "zod";

// Paths are relative to public/ (see scripts/link-media.sh):
//   episodes/<ep>/...  -> video-studio/episodes/<ep>/...
//   brand/...          -> brand/...

export const transitionSchema = z.object({
  // fade = crossfade, fadeblack = dip to black, slide = ep 1's card slide (chapter changes only),
  // whip = fast horizontal whip-pan blur (sells a camera turn),
  // fadeout = a chapter ending inside the episode (ep 3, the leopard -> the temple): picture AND every sound of the
  // shots so far fade out over `seconds` (exponential curve, steep then a long tail), `hold` seconds of silent
  // black, then the next shot's picture fades in over `fadeIn` (its sound starts cold, beds ramp as usual)
  type: z.enum(["cut", "fade", "fadeblack", "slide", "whip", "fadeout"]),
  seconds: z.number().min(0).max(5),
  hold: z.number().min(0).max(10).optional(),
  fadeIn: z.number().min(0).max(5).optional(),
  // fadeout only: the next chapter's beds rise in over this many seconds (gentle start, squared curve) instead of
  // the usual ramp, so the sound comes up out of the silence with the picture (unset = the usual ramp)
  soundIn: z.number().min(0).max(10).optional(),
});

export const sfxSchema = z.object({
  file: z.string(),
  // seconds after the shot starts on the timeline
  at: z.number().min(0),
  gain: z.number().min(0).max(2),
});

// small drawn effects over a shot's picture (ep 3: a shooting star in shot 16). Positions are fractions of
// the frame (0..1, from the top left); `at` / `seconds` are relative to the shot's start.
export const fxSchema = z.object({
  type: z.enum(["shootingStar"]),
  at: z.number().min(0),
  seconds: z.number().min(0.1).max(5),
  from: z.tuple([z.number(), z.number()]),
  to: z.tuple([z.number(), z.number()]),
});

export const shotSchema = z.object({
  id: z.string(),
  // why the shot / transition is the way it is; shown in Studio, not rendered
  note: z.string(),
  video: z.string(),
  // optional out point: end the shot this many seconds into its clip (null/unset = play the whole clip)
  out: z.number().min(0).nullable().optional(),
  // ambient bed under this shot; consecutive shots with the same bed play as one continuous loop
  bed: z.string().nullable(),
  bedGain: z.number().min(0).max(2),
  sfx: z.array(sfxSchema),
  // transition into the next shot (ignored on the last shot)
  next: transitionSchema,
  fx: z.array(fxSchema).optional(),
});

export const episodeSchema = z.object({
  width: z.number().int(),
  height: z.number().int(),
  fps: z.number().int(),
  // scales every bed (ep 2 v3: the water sat too loud under the scenes)
  bedTrim: z.number().min(0).max(2),
  // bed fade-in before the first shot / audio fade-out at the end, seconds
  startFade: z.number().min(0),
  endFade: z.number().min(0),
  // optional ending controls (ep 3): cut the episode at endAt seconds (null = after the last shot),
  // fade picture as well as sound to black over endFade, with a linear or exponential curve,
  // then hold tailBlack seconds of silent black
  endAt: z.number().min(0).nullable().optional(),
  endFadeCurve: z.enum(["linear", "exponential"]).optional(),
  endFadeVideo: z.boolean().optional(),
  tailBlack: z.number().min(0).optional(),
  // optional (ep 3): bed level changes at cuts and bed runs starting/stopping glide over at least this many
  // seconds instead of jumping (unset = the original behaviour: cuts switch the bed gain instantly and a
  // bed run ramps over 0.15 s)
  bedCrossfade: z.number().min(0).max(5).optional(),
  shots: z.array(shotSchema).min(1),
});

export type Transition = z.infer<typeof transitionSchema>;
export type Shot = z.infer<typeof shotSchema>;
export type Fx = z.infer<typeof fxSchema>;
export type Episode = z.infer<typeof episodeSchema>;

// Filled in by calculateMetadata from the clip durations; all values in frames.
export type Timeline = {
  frames: number[];
  starts: number[];
  transitionFrames: number[];
  // silent black after each shot (a fadeout transition's hold), frames
  gapFrames: number[];
  // last frame with picture/sound (endAt, or the end of the last shot); total adds tailBlack
  contentEnd: number;
  total: number;
};

export type EpisodeProps = Episode & { timeline?: Timeline };
