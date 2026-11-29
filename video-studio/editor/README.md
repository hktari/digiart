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
pnpm render Ep02 out/ep02.mp4 --concurrency=4   # default concurrency saturates the machine
pnpm master out/ep02.mp4 out/ep02-mastered.mp4    # -14 LUFS / -1 dBTP
```

`pnpm master` first tames the raw mix's wide loudness range with a dynamic loudnorm pass (as
`rough_cut.py` did), then runs the episode's two-pass `final/master.sh`. Ep02 check: 112.7 s,
-14.2 LUFS / -1.2 dBTP, against 112.6 s, -14.3 LUFS / -1.4 dBTP for the shipped v3 reference.

Edits in Studio's props panel (gains, cue offsets, transitions, notes) can be saved straight back
into `src/episodes/EpNN.tsx`. Saving only works while `defaultProps` there stays a plain inline
literal: no helper functions, constants or imports inside it.

## How an episode is described

`src/episodes/EpNN.tsx` registers one `<Composition>` whose `defaultProps` is the `Episode` (schema in `src/episode/schema.ts`):

- **shots** in order: a `note` (why the shot is cut this way, not rendered), the clip, the ambient **bed** and its gain, the **sfx** cues (`at` = seconds
  after the shot starts) and the transition into the **next** shot (`cut`, `fade`, `fadeblack`,
  `slide`).
- Shot lengths come from the clips: footage plays at native speed and is never stretched.
- Consecutive shots that share a bed play it as one continuous loop. The gain crossfades through
  transitions, so cuts don't dip the bed. Each bed run fades in and out over its edge transitions.
- `bedTrim` scales every bed. `endFade` fades all audio out at the end.
- `slide` is ep 1's card slide (rebuilt from frames at 0:43.0). Use it on chapter changes only.
- `whip` is a fast horizontal whip-pan blur (ep 3: the camera turn from the peafowl to the leopard).
- Optional ending controls (ep 3): `endAt` cuts the episode at that many seconds (null = after the last
  shot); `endFadeVideo` fades the picture with the sound over `endFade`; `endFadeCurve` is `linear` or
  `exponential` (steep, then a long tail); `tailBlack` holds silent black after the end.

## Ep03 (clips 1 + 1b) for manual sfx edits

`src/episodes/Ep03.tsx` uses the 480p silent drafts (`episodes/ep03/drafts/v2/silent`) and one stem per
bed and sound effect from `episodes/ep03/sound/stems` (rebuild them with
`uv run --with numpy --with scipy --with pyloudnorm python video-studio/episodes/ep03/sound/export_stems.py`).
Each shot's `note` says what the cues are for. In Studio, select Ep03 and edit `at` / `gain` per cue,
remove or add cues (any file under `public/episodes/...`), change `bedGain` per shot, then save the props
back into the file. Render: `pnpm render Ep03 out/ep03.mp4 --concurrency=4`. The raw render sits around
-20 LUFS; master it to -14 LUFS (e.g. `pnpm master`, which currently calls ep 2's `final/master.sh`).

A new episode means copying `Ep02.tsx` to `EpNN.tsx`, changing the id and data, and adding it to
`src/Root.tsx`.

## Licence

Remotion is free for individuals and companies of up to 3 people. Bigger teams need a company licence.
