# Ep 3 — status

Story: Claude Doc *Moss and Pa Khiao — story and world*, section "Episode 3: Following the signal (draft)".

## 2026-11-27 — keyframes, clips 1 and 1b (waiting for approval)

Model `google/nano-banana-2.1`, 2K, 9:16. Plate: `world/pa-khiao-refs-r2/01-still-water-v3.jpg`; Tac refs: Canva `DAHbpWLgEjM` pages 1-2. Prompts in `keyframes/prompts/`.

| Shot | File | Notes |
| --- | --- | --- |
| 1 | `s01-v1.jpg` | Upstream river, Fig Village far off; Tac follows the cyan pixel along a log |
| 2 | `s02-v1.jpg` | Pixel touches the mirror water, one ripple ring; it reads as resting on the surface more than sinking |
| 3 | `s03-v2.jpg` | Tac on the rail beside the two Mosskin, reflections of all three; birds on the fig take off (v2, per comment) |
| 4 | `s04-v2.jpg` | The reflection: three figures and the spires hanging upside down. v1 had the spires upright |
| 1b-1 | `s1b-1-guardian-v1.jpg` | The glass-eyed guardian half swallowed by the jungle; the pixel drifts past its feet. Moved from the lake (old/s05-lake-guardian-v1.jpg) |
| 1b-2 | `s1b-2-carefree-v1.jpg` | Tac strolls carelessly, tail high, about to step on a dry leaf |
| 1b-3 | `s1b-3-rustle-v1.jpg` | He stops in a crouch, head turned to the bushes, ears half back; the bush could shake more |
| 1b-4 | `s1b-4-beauty-v1.jpg` | Beauty: behind Tac's shoulder, peafowl fanned (the concept piece, unchanged) |
| 1b-5 | `s1b-5-reveal-v2.jpg` | Reveal: leopard yawning off to the side and above, Tac small below with ears folded back |

Contact sheet: `keyframes-clip1-contact-sheet.jpg`.

## 2026-11-27 — keyframes, clip 2 (waiting for approval)

Plates: `world/pa-khiao-refs-r2/03-naga-heads-v2`, `02-banner-poles-v1`, `07-peacock-door-v1` (passed to the model as raw GitHub URLs from the session branch). Prompts: `keyframes/prompts/s2-all.txt`.

| Shot | File | Notes |
| --- | --- | --- |
| 2-1 | `s2-1-naga-v3.jpg` | Fewer bowls (v3);  Tac climbs past the serpent head; niche removed, the stair leads up to the banner-pole clearing (v2) |
| 2-2 | `s2-2-poles-v2.jpg` | Enters the clearing; old Mosskin at the left pole; camera removed (v2) |
| 2-3 | `s2-3-cable-v1.jpg` | Pixel crawls along a cable; Tac follows below |
| 2-4 | `s2-4-door-v2.jpg` | Tac, back to camera, pushes the Peacock Door; a gecko walks out (v2) |
| 2-5 | `s2-5-wai-v2.jpg` | Old Mosskin points the way; wai v2, still only loosely readable |

Contact sheet: `keyframes-clip2-contact-sheet.jpg`.

## 2026-11-27 — keyframes, clips 3 and 4 (waiting for approval)

Prompts: `keyframes/prompts/s34-all.txt`.

| Shot | File | Notes |
| --- | --- | --- |
| 3-1 | `s3-1-temple-v1.jpg` | Naga stair to the Sleeping Temple, Tiered Tower behind |
| 3-2 | `s3-2-cable-v1.jpg` | Tac climbs a cable alone; the camera above turns to him |
| 3-3 | `s3-3-window-v1.jpg` | From a round tower window: the Spire Array, tip blinking |
| 3-4 | `s3-4-night-v1.jpg` | Night: pixels run down the cables into the Sleeping Town |
| 4-1 | `s4-1-lane-v1.jpg` | Lane into town past a white spire and a guardian lion, cyan doorway |
| 4-2 | `s4-2-room-v3.jpg` | Tac on the threshold; three Dreamers placed irregularly, the lime geared one from 4-3 far back (v3); none reacts; rack camera turns |
| 4-3 | `s4-3-cable-v3.jpg` | A pixel races up a neck cable into the helmet of a lime Dreamer in full work gear (v3); Tac beside it |

Contact sheet: `keyframes-clip3-4-contact-sheet.jpg`.

## 2026-11-28 — motion drafts, all 21 shots (waiting for review)

Model `minimax/h3-lite`, 480P, 5 s, first frame = the current keyframe (passed as raw GitHub URLs from the session branch). One motion per shot; shared opening line in `drafts/prompts/_head.txt`, per-shot prompts in `drafts/prompts/`. Run IDs in `drafts/ids.txt`. H3 Lite returns an audio track; it is stripped (`drafts/silent/`). Contact strips (1 frame/s) in `drafts/strips/`. `drafts/fetch.sh` downloads, strips audio and makes the strip.

Review reel: `drafts/ep03-drafts-v1.mp4` (108 s, 480×864, silent, hard cuts, story order). Silent drafts and the reel are committed; `raw/` (with the model audio) is git-ignored.

First look from the strips (to confirm in the reel):
- s01: Tac barely walks; may need a stronger walk prompt.
- s2-2: the old Mosskin seems to fade out at the foot of the pole.
- s1b-4: the peafowl walks off into the bushes rather than shimmering in place (could work).
- s4-2: check that the rack camera actually turns.

## 2026-11-28 — clip 1 rework: the pixel as guide (keyframes, waiting for approval)

Feedback: the pixel should hover in front of Tac as a guide, disappear (in the river) and reappear when he looks lost; at the river it stops above the water, he slowly reaches, it slips under just before he touches it, he is annoyed.

| Shot | File | Notes |
| --- | --- | --- |
| 1 | `s01-v2.jpg` | Pixel hovers an arm's length ahead of Tac's face, leading him |
| 2 start | `s02a-v1.jpg` | Pixel hovers above the water, Tac's fingertip almost touching |
| 2 end | `s02b-v1.jpg` | Pixel gone under, ripple and sinking glow; paw mid-air, annoyed |
| 3, 4 | unchanged | Lost: on the rail with the Mosskin; the reflection |
| 5 | `s05-return-v2.jpg` | New: pixel pops up at Tac's nose; he perks up. v1 (wide) in `old/` read too small |

Draft plan once approved: shot 1 first frame only; shot 2 first→last frame (2a→2b); shot 5 first frame. Prompts: `keyframes/prompts/clip1-rework.txt`. Spend: 5 images (~$0.25).

## 2026-11-28 — restructure (editing rules)

Feedback: short shots with frequent location changes hurt the video. New editing rules in the story doc (series format): at most 3–4 locations, one per clip; 2–3+ shots and ~20–30 s per location; shots 6–8 s generated at length; reach places by moving through them; slide at most once or twice; fade through black only for a real change of place or time.

Episode 3 now has 4 locations and 19 shots (~126 s). Master shot list (source of truth) is in the story doc. Mapping:

| # | Keyframe | Length | Into next |
| --- | --- | --- | --- |
| 1 | s01-v2 | 7 | fade |
| 2 | s02a-v1 → s02b-v1 | 8 | cut |
| 3 | s03-v3 | 7 | fade |
| 4 | s04-v3 | 6 | cut |
| 5 | s05-return-v3 | 6 | slide |
| 6 | s1b-6-approach-v1 | 7 | cut |
| 7 | s1b-7-scale-v4 | 7 | cut |
| 8 | s1b-8-eyes-dim-v4 → s1b-8-eyes-lit-v4 (sfx 02) | 8 | cut |
| 9 | s1b-2-carefree-v2 (sfx 04, cut on the rustle) | 6 | cut |
| 10 | s1b-3-rustle-v3 | 6 | cut |
| 11 | s1b-4-beauty-v1 | 7 | cut |
| 12 | s1b-5-reveal-v6 | 8 | fade |
| 13 | s3-1-temple-v1 | 7 | fade |
| 14 | s3-2-cable-v1 | 7 | fade |
| 15 | s3-3-window-v1 | 7 | same-framing fade to night |
| 16 | **to make:** s3-3 at night | 7 | fade through black |
| 17 | s4-1-lane-v1 | 6 | fade |
| 18 | s4-2-room-v3 | 8 | cut |
| 19 | s4-3-cable-v3 | 7 | fade through black → end card |

Cut: s2-1…s2-5 (naga stair to poles, poles, cable, Peacock Door, wai) and s3-4 (replaced by 14). Shot 2 note: the pixel bobs playfully at Tac's eye level first, then settles into a teasing hover above the water.

Next: keyframe 14, then drafts at target lengths (H3 Lite allows 6–10 s).

## 2026-11-28 — guardian pass, Mosskin fix

- Shots 6–7 replace s1b-1 and s1b-2. Shot 6: from behind, Tac strolls the path, the guardian in the distance. Shot 7: he passes it with a casual glance; once he is past, its eyes light up cyan; he strolls on unaware (first frame dark eyes → last frame lit).
- Mosskin in s03/s04/s05 redrawn to the character sheet (Adult · Moss: dome head, heavy lids, flat nose, ear nubs) → v3. Sheet render: world/characters/mosskin-sheet.png.
- Spend: 7 images ≈ $0.35 (one failed on a not-yet-pushed ref, not billed).

## 2026-11-28 — guardian as three shots

The pass shot (s1b-7-pass, moved to old/) didn't work. Guardian is now three shots: 6 approach from the distance; 7 at its feet, the statue towering, path continuing to its left; 8 Tac walks on, back to the statue, its eyes light up (dim → lit pair). Spend: 3 images ≈ $0.15.

## 2026-11-28 — shot 9 and first sfx

- New shot 9 before the rustle: Tac strolls carefree (reuses s1b-2-carefree-v1), a sudden sound in the bushes, cut on it to the crouch (now shot 10).
- Sound: `sound/` has the guardian-eyes cue (shot 8) and the bush rustle (shot 9), synthesized; still-frame previews in `sound/preview/`.

## 2026-11-28 — leopard v4

Shot 12 redone per comment: the peafowl over-the-shoulder setup turned ~60°, the leopard on a low branch staring into the camera, eyes glowing, fangs bared (no more yawn); Tac's ears droop (fixed in a second pass). v2/v3 in old/. Spend: 2 images ≈ $0.10.

## 2026-11-28 — smaller guardian, leopard v5

- Guardian shrunk to about twice Tac's height (Tac reaches its hips): s1b-6-approach-v2, s1b-7-scale-v3, s1b-8-eyes-dim-v2 / lit-v2.
- Leopard v5: the peafowl setup turned 60° counter-clockwise (peafowl's tail at the right edge, leopard ahead-left); Tac no longer touches the leaves.
- Older versions in old/. Spend: 6 images ≈ $0.30.

## 2026-11-29 — guardian picks

Chosen: s1b-6-approach-v1 (distance), s1b-7-scale-v2 (beside it, the statue towering), s1b-8-eyes-dim-v1 / lit-v1 (eyes light up). The smaller-statue versions (approach-v2, scale-v3, eyes v2) moved to old/.

## 2026-11-29 — jungle cleanup

Heart-shaped elephant-ear leaves and the fallen log removed from shots 7-10: s1b-7-scale-v4, s1b-8-eyes-dim-v3 / lit-v3 (lit made from the new dim), s1b-2-carefree-v2, s1b-3-rustle-v2. Previous versions in old/. Spend: 5 images ≈ $0.25.

## 2026-11-29 — leopard v6, background rule

s1b-5-reveal-v6: the upper-half background differs from the peafowl shot (strangler-fig trunk, misty trunks, looping lianas) because the camera turned. New editing rule in the story doc and keyframes/prompts/_refs.txt: a new camera angle gets a new background. Spend: 1 image ≈ $0.05.

## 2026-11-29 — backgrounds per angle (shots 8, 10)

Per the new-angle rule: shot 8 now looks down the path ahead (bamboo grove, misty hollow): s1b-8-eyes-dim-v4 / lit-v4. Shot 10 is side-on to the bush (dark thicket, mossy boulder, roots): s1b-3-rustle-v3. Shots 7 and 9 keep their backgrounds (same direction as the shot before). Spend: 3 images ≈ $0.15.

## 2026-11-29 — motion drafts v2 (clips 1 and 1b)

minimax/h3-lite, 480P, at master-list lengths (6/7/8 s), first frame = current keyframe (shots 2 and 8 first → last). Prompts in drafts/v2/prompts/, ids in drafts/v2/ids.txt, silent clips in drafts/v2/silent/, strips in drafts/v2/strips/, reel drafts/v2/ep03-clips1-1b-drafts-v2.mp4 (87 s, shot numbers burnt in).

From the strips and spot frames:
- 01, 04, 05, 06, 10, 11, 12: as prompted; 04/11/12 are quiet (little motion).
- 02: the tease plays; the slip-under is soft (check in playback).
- 03: Mosskin still, Tac settles, a few birds lift off; low motion.
- 07: Tac walks past the statue and on.
- 08: **fails** — a second Tac appears walking off while the first stays (the lit last frame has Tac in the same spot as the first frame); the eyes light late (~6 s). Fixed: new last frame s1b-8-eyes-lit-v5 (Tac far down the path) and redraft 08 (old one kept as silent/08-a.mp4). One Tac now, walking off into the hollow; the eyes light at about 5.5 s, and as they light the head turns slightly toward the camera (reads as ominous, but it is not in the keyframe). The sound cue's ignition (4.5 s) needs re-syncing to 5.5 s. Redo spend: 1 image + 1 draft ≈ $0.15.
- 09: strolls toward camera, startles and turns at the end.

Spend: 12 drafts, 87 s ≈ $1.40 (estimated from the ep 2 rate per second).

## 2026-11-29 — rework shots 1 and 2 (keyframes, awaiting approval)

- Shot 1: start s01-v2 → new end s01-end-v1 (Tac further along the log, the pixel ahead), so he really walks along the trunk.
- Shot 2: three keyframes, drafted as two 4 s halves and joined: s02-1-surface-v1 (pixel just above the water, Tac curious) → s02-2-overhead-v1 (pixel above his head, he reaches up) → s02b-v1 (it has slipped under, paw mid-air, annoyed).
- Spend: 3 images ≈ $0.15.

## 2026-11-29 — shots 1 and 2 redrafted

- 01: s01-v2 → s01-end-v2 (7 s). Tac follows the pixel to the right along the log and walks out at the right edge. Old draft kept as silent/01-a.mp4.
- 02: two 4 s halves joined (02x: surface → overhead; 02y: overhead → under), 8.9 s. The pixel rises in an arc above his head, drifts down, he reaches, it darts under; annoyed. Old draft kept as silent/02-a.mp4.
- Reel rebuilt (drafts/v2/ep03-clips1-1b-drafts-v2.mp4); the pair alone in drafts/v2/shots01-02-rework.mp4.
- Spend: 1 image + 3 drafts (15 s) ≈ $0.30.

## 2026-11-29 — shot 1 v3, sound updates

- Shot 1: new start s01-start-v3 (Tac at the left end of the log) → new end s01-end-v4 (half out at the right edge, the pixel still in view). Draft 01 now: left to right, the pixel stays ahead the whole time. In the second half Tac drops onto all fours for a few steps. Older drafts kept as 01-a, 01-b. Spend: 3 images (one failed, rate limit) + 1 draft ≈ $0.20.
- Sound: guardian omen v4 (shaped on Boštjan's double-bass reference) now plays on through shot 9 and dies away into the bush rustle (cue 12). Leopard: Boštjan's ominous drum (freesound_community 96571), swell under the end of shot 11, hit on the cut to 12 (cue 11).

## 2026-11-29 — full reel with sound (clips 1 + 1b)

drafts/v2/ep03-clips1-1b-reel-sound.mp4, 86 s, built by sound/compile_reel.py. Transitions per the master list (fades 1→2 and 3→4, the slide 5→6 for the chapter change, cuts in the jungle, 1 s fade out). Sound: Still Water clearing bed (shots 1–5) with a plip on the pixel slipping under (2) and a flicker on the pop-up (5); jungle bed (6–7); guardian omen v4 from 8 through the rustle in 9 (cue 12); a low, rising bed through 10–11; the ominous drum, its swell under the end of 11 and the hit on the cut to the leopard (cue 11). Normalised to about −15 LUFS. Silent drafts, synthesized sound except Boštjan's drum.

## 2026-11-29 — investigation: Tac's eyes are inconsistent

Canonical (Tac sheet, now saved in world/characters/tac-sheet-hero.png and tac-sheet-turnaround.png): small dark almond eyes, near-black, one catchlight, lids slightly lowered.

What the keyframes show: dark dots (s01-start-v3, s02-1), big round eyes with a lavender iris (s02-2-overhead), heavy angry lids (s02b), a large glossy amber-brown iris (s05-return-v3), small reddish eyes (s1b-2-carefree), a large round grey-ringed eye (s1b-3-rustle-v3). The drafts add another layer: the video model re-draws the eyes at 480p (shot 5's draft eyes are smaller and browner than its keyframe; shot 9's are reddish).

Causes, most important first:
1. No fixed Tac reference after 27 Nov. The sheet was only used as Canva export links, which expire after a few hours, and Canva's design quota ran out; it was never saved in the repo. Since then every keyframe was made by editing a previous keyframe or with other keyframes as references, so each generation re-interprets the eyes and the drift compounds (a copy of a copy).
2. The prompts never describe the eyes. They pin the crown, ears, veins and heart, but not the eyes, so the model invents eyes to suit the moment: "wide delighted eyes" gives big cartoon eyes, "annoyed" gives heavy lids.
3. Light colours the iris: the cyan pixel and violet dusk turn the eyes lavender (s02-2); the heart glow turns them amber (s05).
4. Shot size: small in frame the eyes collapse to dots; in close-ups the model adds iris detail and highlights.
5. The video model re-renders the eyes every frame at 480p, which shifts colour and size again.

Fix: the sheet is now in the repo (raw GitHub URL, never expires); every keyframe with Tac passes it as a reference plus an explicit eye sentence (keyframes/prompts/_refs.txt). Drafts: add "Tac's eyes stay small, dark and almond-shaped" to the motion prompts. Shots to repair first, where the eyes are large or coloured: s02-2-overhead, s05-return-v3, s1b-3-rustle-v3, s1b-2-carefree-v2 (an eyes-only edit with the sheet as reference, about $0.05 each), then redraft those shots.

## 2026-11-29 — reel 1:00+ reworked (transitions, sfx)

Per Boštjan: from 1:00 the reel needed more care. Changes (sound/compile_reel.py, make_ep03_sounds.py):
- 9: the omen plays on; the rustle moved to 5.75 s, where Tac actually startles in the draft (~6.0 s); cut to 10 on it.
- 10: the thicket keeps stirring (5 rustle bursts on the leaf flicks, growing), a held-breath heartbeat, a thin low bed.
- 10 → 11: the biggest rustle peaks on the cut and turns into the peafowl's feather rattle; relief: the bed and birds come back.
- 11 → 12: a 0.35 s horizontal whip blur sells the 60° camera turn; the drum's hit lands mid-whip; the drum swell rises under the end of 11.
- 12: a low growl, then a snarl-hiss and a second growl, Tac's heartbeat quickening (90 → 130 bpm) under the drum ring; fade to black over 1.8 s.
Excerpt from 0:56: drafts/v2/ep03-reel-from-0056.mp4.

## 2026-11-29 — new reaction shot + eye proposal

- New shot between the peafowl and the leopard (reel 1:17-1:19): Tac's reaction. s1b-4b-react-a-v1 (wonder, ears up) → s1b-4b-react-b-v1 (ears flat, brows pinched, frozen). Made with the saved Tac sheet as a reference and the eye spec. Awaiting approval; then a ~4 s draft, placed before the whip to the leopard (the first growl moves onto it).
- Eyes: Boštjan finds the sheet's small dark dots too inexpressive. Proposal sheet world/characters/tac-expressions-v1.jpg (calm, wonder, delighted, annoyed, scared, startled): medium almond eyes, warm dark-brown iris, catchlight, white only at the extremes.
- Spend: 3 images ≈ $0.15.

## 2026-11-29 — eye standard applied, reaction shot in

- Eye standard approved and applied to six keyframes: s02-1-surface-v2, s02-2-overhead-v2, s02b-v2, s05-return-v4, s1b-2-carefree-v3, s1b-3-rustle-v4 (before/after: keyframes-eye-fix-before-after.jpg). Shots 02 (both halves), 05, 09, 10 redrafted with an eye line in the prompt; previous drafts kept as *-e0.
- New shot 11b (Tac's reaction, react-a → react-b, 5 s) between the peafowl and the leopard: the forest hushes, a low far growl, his ears drop, a heartbeat starts; then the whip blur to the leopard. Reel now 91 s.
- 09: the new draft (kept as 09-e1) lost the startle, so the reel uses the old 09 draft again (per Boštjan).
- Spend: 6 images + 6 drafts (32 s) ≈ $0.80.

## 2026-11-29 — ending, reaction leaves

- Ending: the roar at 1:24 (synthesized big_cat_roar), an exponential fade to black from 1:24.35 to 1:27 on picture and sound together, the roar cut off in the dark, 1 s of silent black: the outcome stays unknown. The later growl and snarl are gone. Reel 88 s. Loudness now static (about −16 LUFS, soft limiter, −0.2 dBTP) so the fade keeps its curve.
- 11b: new keyframes s1b-4b-react-a-v2 / -b-v2 with the two big leaves from the peafowl shot, Tac holding them apart from the front; redrafted (old draft kept as 11b-a).
- Spend: 2 images + 1 draft ≈ $0.18.

## 2026-12-01 — clips 3-4: night window, eye standard (waiting for approval)

- Shot 16 (new): s3-3-window-night-v1, an edit of s3-3-window-v1 at the same framing so 15 -> 16 can be a same-framing fade to night. Deep night; the spire tips blink cyan; pixels stream down the cables into the faintly glowing town in the valley.
- Eye standard (tac-expressions-v1) applied where Tac's face shows: s3-2-cable-v2 (shot 14, wary glance up at the camera) and s4-3-cable-v4 (shot 19, warm brown almond eyes following the pixel). Shots 13, 15, 17 and 18 show him from behind and are unchanged.
- Before/after: keyframes-clip3-4-pass2.jpg. Prompts in keyframes/prompts/s14-, s16-, s19-*.txt; ids in gen-log.jsonl.
- Spend: 3 images ≈ $0.15.

## 2026-12-01 — motion drafts v2, clips 3-4 (shots 13-19, waiting for review)

minimax/h3-lite, 480P, at master-list lengths (13-16 and 19: 7 s, 17: 6 s, 18: 8 s), first frame = current keyframe (14: s3-2-cable-v2, 16: s3-3-window-night-v1, 19: s4-3-cable-v4). Prompts drafts/v2/prompts/13-19.txt (shared head + motion line + eye line), ids in drafts/v2/ids.txt, silent clips drafts/v2/silent/, strips drafts/v2/strips/, review reel drafts/v2/ep03-clips3-4-drafts-v2.mp4 (51 s, shot numbers burnt in, hard cuts).

From the strips and spot frames:
- 13: Tac climbs the stair toward the temple; mist moves. As prompted.
- 14: climbs the cable and turns to look up at the camera; it turns toward him.
- 15, 16: quiet (Tac still on the sill); 16 has the cyan pixels on the cables and the blinking spire tips. The pair should hold the same-framing fade to night.
- 17: walks down the lane toward the glowing doorway.
- 18: **little motion**: the rack camera does not visibly swivel, which is the point of the shot. Candidate for a redraft (stronger camera-turn prompt, or first -> last frame with the camera turned).
- 19: the pixel runs up the neck cable in the first ~2 s, a small flare on the helmet ~3.5 s, Tac's eyes and head follow it up. Works; the pixel is quick.

Media is no longer in git (backed up to Drive by the nightly restic job), so the drafts, strips and reel exist only on disk and in the backup.
Spend: 7 drafts, 49 s ≈ $0.80.

## 2026-12-02 — Dreamers' room: two new shots (keyframes, waiting for approval)

Per Boštjan: the room needs another beat before the pixel (19): Mosskin taking care of the Dreamers, Tac trying to reach them, not understanding that they are completely detached from the physical world. Keywords: shocking, serious, neglected (kept within the world rule "never horror": the shock is in the detail and the quiet).

| Shot | File | Notes |
| --- | --- | --- |
| 18b | s4-2b-caretaker-v1 | A Mosskin on the armrest wipes a slumped Dreamer's visor and straightens its cable; dust, moss, rust, a fern through the limp hand, untouched bowls of tea and food; Tac peeks out from behind a toppled rack. Issues: the Mosskin came out lime instead of jade, and the background is nearly shot 18's view (needs a new angle per the background rule). |
| 18c | s4-2c-touch-a-v1 -> s4-2c-touch-b-v1 | Tac on the armrest reaches out, hopeful, to a Dreamer smiling at nothing on its visor -> gives up, ears flat, looking up at the visor that never noticed him. His paw lands on the robot arm rather than the human hand (minor). Draft plan: first -> last frame. |

**v2, same day: size hierarchy.** Boštjan: Dreamer > Tac > Mosskin; Tac is child height (standing, his head reaches a seated Dreamer's shoulder), Mosskin about up to his chest. Rule added to keyframes/prompts/_refs.txt. v1 had Tac mouse-sized (18b) and cat-sized on an armrest (18c).

| Shot | File | Notes |
| --- | --- | --- |
| 18b | s4-2b-caretaker-v2 | New angle: back toward the portal doorway, rain beyond it. Mosskin on the armrest wipes the visor; fern through the hand, untouched bowls, cobwebs; Tac stands behind the toppled rack, peeking. Still off: the Mosskin is light green rather than jade (#5F9283) and its head rounder than the sheet's pear shape. |
| 18c | s4-2c-touch-a-v2 -> s4-2c-touch-b-v2 | New angle: dead screen wall behind a curtain of fig roots. Tac stands beside the seat and reaches up to the Dreamer's (robot) hand, hopeful -> same framing, ears flat, paw resting on the motionless hand, looking up at the smile. A small Mosskin sits in the background, so the hierarchy reads in one frame. Tac's head reaches about the Dreamer's elbow, a touch small. |

Sheet: keyframes-room-18b-18c-v2.jpg. Spend: 3 more images ≈ $0.15.

Order in the room: 18 (threshold, the rack camera turns) -> 18b (caretaker) -> 18c (Tac tries to reach them) -> 19 (the pixel into the helmet).
Spend: 3 images ≈ $0.15.

## 2026-12-02 — room drafts: 18 redrafted, 18b, 18c

minimax/h3-lite, 480P. 18 (8 s) with the new prompt (head stays facing away, no eye line); old draft kept as silent/18-a.mp4. 18b (7 s) from s4-2b-caretaker-v2. 18c (7 s) first -> last frame, s4-2c-touch-a-v2 -> s4-2c-touch-b-v2. Prompts drafts/v2/prompts/18*.txt, ids in ids.txt.
- 18: Tac's head now stays away the whole shot (fixed). The rack camera still barely turns; a prompt alone does not move it. Next try: first -> last frame with the camera turned in an edited last keyframe (~$0.18).
- 18b: the Mosskin wipes the visor and works the cable; Tac frozen behind the rack. Works.
- 18c: Tac touches the hand, waits, ears droop as he gives up. Works.
In the editor (Ep03Clips34): 18b and 18c inserted between 18 and 19 (cuts); the room tone and breathing are now one looping bed (bed-dreamers-room) under 18, 18b, 18c and 19.
Spend: 3 drafts, 22 s ≈ $0.36.

## 2026-12-02 — shots 15 and 16 doubled

Per Boštjan, the window shots each last about twice as long. H3 Lite stops at 10 s and the editor never slows footage, so each draft got a 7 s continuation drafted from its own last frame (drafts/v2/lastframes/, prompts 15b/16b, ids in ids.txt), joined with a 0.75 s dissolve to hide the model re-drawing the frame at the seam: silent/15-long.mp4, 16-long.mp4 (13.9 s each; the seam now changes no more than the shots' own motion). The 15 -> 16 fade is 3 s. The theme window (Starlight Whiskers) now runs 0:00-0:25, fading out into the black before the lane.
Spend: 2 drafts, 14 s ≈ $0.23.

## 2026-12-03 — shot 1: eyes and the pixel's lead

Per Boštjan: Tac's eyes in shot 1 did not match the character design, and the pixel left the frame after him. New keyframes: s01-start-v4 (eye standard; the pixel about a third of the frame ahead over the water), s01-end-v5 (the pixel already gone off the right edge) -> s01-end-v6 (the edge eye fixed: v5 came out large, round and amber). Redraft 01 first -> last frame, 7 s; old draft kept as silent/01-c.mp4. The pixel now leads from a distance and leaves the frame at ~4.5 s; Tac reaches the edge at the end; his eyes stay dark-brown almond through the walk.
Spend: 3 images + 1 draft ≈ $0.27.

## 2026-12-03 — shot 2 pixel sounds; one composition for the whole episode

Shot 2: four new cues for the pixel playing in front of Tac (rise 1.85 s, swoop across his face 3.0 s, hover at his nose 3.75 s, drift down 4.9 s), timed from the pixel tracked in the draft; see sound/CUES.md.

The editor's Ep03 and Ep03Clips34 are now one composition, Ep03 (shots 1-19 + end card), so the whole episode can be watched and edited in Studio. Two editor additions carry the old seam: a per-shot `out` point (shot 12 ends 5.58 s in = the old 1:28.5 cut) and a `fadeout` transition (12 -> 13: picture and every earlier sound fade out over 2.65 s, exponential; 1 s of silent black; the temple fades in over 0.5 s). final/build_full.sh renders the one composition and masters it. Checked against the two-part master: same 4075 frames, picture identical frame for frame, sound identical except the cues changed in shots 2-3.

## 2026-12-03 — smooth rise out of the black at 1:30

Per Boštjan, the bed jumped in at 1:30 (after the leopard's fade and the silent hold). Three changes: the `fadeout` transition got `soundIn` (12 -> 13: the temple's wind bed rises over 4 s on a squared curve, gentle at first); the wind chimes in 13 moved from 0.5 s to 2 s so the wind comes up first; and ep 3 is no longer mastered through the editor's master.sh, whose first dynamic loudnorm pass lifted quiet passages and squashed the designed fades (the rise came up ~16 dB too early). build_full.sh now masters with one fixed gain to -14 LUFS (+6.8 dB) and a peak limiter: -14.2 LUFS, -1.5 dBFS. 1:29.5 -> 1:33 now rises -79 -> -56 -> -45 -> -36 -> -32 -> -30 -> -26 -> -22 dB per half second. Side effect: quiet scenes everywhere now sit at their mixed level instead of being lifted.

## Spend

| Date | Model | Runs | Cost |
| --- | --- | --- | --- |
| 2026-11-27/28 | nano-banana-2.1, 2K | 33 keyframes (clips 1–4 incl. fixes) | ~$1.65 at $0.05 each |
| 2026-11-28 | minimax/h3-lite, 480P, 5 s | 21 drafts (105 s) | ~$1.70 at ~$0.08 each (ep 2 dashboard rate) |
