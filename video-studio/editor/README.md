# video-studio editor

Remotion project for the edit and sound mix of `video-studio` episodes. It takes the place of the
per-episode `rough_cut.py` and of placing sound by hand in Canva. Clip generation (Replicate), sound
synthesis (`sound/make_*.py`) and the loudness master (`final/master.sh`) are unchanged.

Standalone pnpm project: it has its own `pnpm-workspace.yaml` and is not part of the `apps/*` workspace.

## Setup

```bash
pnpm install
pnpm link-media                 # public/episodes -> ../episodes, public/brand -> ../../brand
pnpm link-media ~/source/projects/printfeed   # from a worktree: use the main checkout's media
```

Media stays out of git. `public/episodes` and `public/brand` are gitignored symlinks.

## Work on an episode

```bash
pnpm dev                        # Studio: scrub the timeline, edit cue values in the props panel
pnpm render Ep02 out/ep02.mp4
../episodes/ep02/final/master.sh out/ep02.mp4 out/ep02-mastered.mp4   # -14 LUFS / -1 dBTP
```

Cue changes in Studio's props panel update the preview live, but Studio can't save them, because the
props come from `src/episodes/epNN.ts` rather than an inline literal in `Root.tsx`. Copy values you
keep into the episode file (the JSON tab shows them all).

## How an episode is described

`src/episodes/epNN.ts` holds one `Episode` (schema in `src/episode/schema.ts`):

- **shots** in order: the clip, the ambient **bed** and its gain, the **sfx** cues (`at` = seconds
  after the shot starts) and the transition into the **next** shot (`cut`, `fade`, `fadeblack`,
  `slide`).
- Shot lengths come from the clips: footage plays at native speed and is never stretched.
- Consecutive shots that share a bed play it as one continuous loop. The gain crossfades through
  transitions, so cuts don't dip the bed. Each bed run fades in and out over its edge transitions.
- `bedTrim` scales every bed. `endFade` fades all audio out at the end.
- `slide` is ep 1's card slide (rebuilt from frames at 0:43.0). Use it on chapter changes only.

A new episode means a new `src/episodes/epNN.ts` plus an entry in `src/Root.tsx`.

## Licence

Remotion is free for individuals and companies of up to 3 people. Bigger teams need a company licence.
