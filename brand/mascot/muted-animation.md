# Muted animation — show, don't tell

Most people scroll TikTok with the sound off, and Tac never speaks. With the sound off a video loses the breath, the chime and the rain, and with them the timing. This kit gives **every sound cue a visual twin**, so the story still reads with the sound off. Nothing in it uses words.

Assets: `fx/` (built by `video-studio/scripts/make_muted_fx.py`). Look at `fx/previews/contact-sheet.png` and `fx/previews/demo-muted-breath.mp4` first.

## Sound → visual map

| Sound (sound on) | Visual twin (sound off) | Asset |
| --- | --- | --- |
| `breath.wav` inhale / hold / exhale | heart blooms and settles, frame edges close in slightly on the inhale and open on the exhale | `breath-glow.mp4` + `breath-vignette.mp4` |
| `chime.wav` on the reveal | flash + one gold ring expanding from the heart + a few motes | `chime-ring.mp4` |
| fingertip / sticker contact | spark + rings spreading across the surface | `touch-ripple.mp4` |
| `ambience-night.wav` | slow drifting star dust; drizzle on the rooftop | `motes-loop.mp4`, `drizzle-loop.mp4` |
| (sound has no equivalent) "look here" | 4-point gold twinkle where Tac's attention goes | `notice-twinkle.mp4` |
| (sound has no equivalent) "it's real paper" | specular glint across the print or sticker as it lands | `glint-sweep.mp4` |
| the transformation | the after-shot bleeds in from the heart, or soaks in like ink into paper | `matte-ink-bleed.mp4`, `matte-paper-grain.mp4` |

**The chime rule carries over:** one `chime-ring` per transformation, always together with `chime.wav`, never for anything else.

## The breath with the sound off

Same beats as `character-bible.md`. The FX files share this clock, so drop `breath-glow`, `breath-vignette` and `breath.wav` at the same frame and they stay in sync.

| Time | Beat | On screen |
| --- | --- | --- |
| 0–1 s | Settle | motes drifting, heart at rest (35 %) |
| 1–3 s | Inhale | heart swells to full, vignette closes in, *whiskers lift* (in the generated shot) |
| 3–3.3 s | Hold | stillness, glow at its peak |
| 3.2 s | | transition matte starts |
| 3.6 s | Reveal | `chime-ring` on the heart, the after-shot spreads outward |
| 3.3–5.5 s | Exhale | heart settles, vignette opens, the new world is in place |

## Show-don't-tell techniques

These are what make a wordless video read. The FX support them; most of the work happens in the shot itself, in the prompt.

1. **Cause and effect in the same frame.** The touch and the result are visible together: the fingertip on the paper and the glow spreading from it. Never cut away between the cause and the effect.
2. **Anticipation is the inhale.** The viewer learns in one video that a brightening heart means something is about to change. That is the hook, and no text hook is needed.
3. **Light is Tac's language.** The heart is the only warm light, so wherever amber appears is where the meaning is. Don't put competing warm light in the frame.
4. **Lead the eye, then pay it off.** A `notice-twinkle` on an object, then Tac's head turns toward it (curious, head tilted), then the object transforms. At most one twinkle per shot.
5. **Feelings through the body, not the face.** Ears up for surprise, whiskers lifting on the inhale, a slow head tilt for curiosity, a wai for greeting and thanks. These go in the shot prompt (`Tac's ears rise slowly`, `whiskers drift upward`).
6. **Before and after in one composition.** Lock the camera for the transformation, so the only change is the world itself. Locked camera + matte reveal = the "satisfying" moment.
7. **Hold the result.** Keep the after-state on screen at least 1.5 s before the cut or the loop point. Muted viewers need time to see what changed.
8. **Scale tells the format.** World scale (rooftop) = The Breath / visits; palm-sized on the table = the product. Open on a scale cue, such as the cutting mat edge or the city below.
9. **Physical proof.** End product videos on the real object: `glint-sweep` across the print or sticker shows it's paper you can hold.

## Asset reference

All 30 fps, deterministic. The **light overlays** are on pure black: use blend mode **Screen** (or Add). Local effects fade to black before their edges, so they can be scaled and placed anywhere without a visible box.

| File | Size | Length | Blend | Place |
| --- | --- | --- | --- | --- |
| `breath-glow.mp4` | 720² | 5.5 s | Screen | centre on the heart; scale so the core matches the heart (≈ 50–60 % at world scale) |
| `chime-ring.mp4` | 720² | 1.4 s | Screen | centre on the heart, starting at the reveal |
| `touch-ripple.mp4` | 1080×720 | 1.6 s | Screen | centre on the contact point; squash vertically more for flatter surfaces |
| `notice-twinkle.mp4` | 360² | 1.0 s | Screen | on the object Tac is about to notice |
| `glint-sweep.mp4` | 720² | 0.9 s | Screen | over the print/sticker; flip horizontally for the other direction |
| `motes-loop.mp4` | 1080×1920 | 8 s loop | Screen, 60–100 % | full frame, under everything; seamless |
| `drizzle-loop.mp4` | 1080×1920 | 4 s loop | Screen | rooftop shots only; seamless |
| `matte-ink-bleed.mp4` | 1080×1920 | 2.2 s | luma / track matte | white = after-shot. Spreads from x 66 %, y 64 % (Tac's heart on the rooftop keyframe); flip for left-side compositions |
| `matte-paper-grain.mp4` | 1080×1920 | 2.0 s | luma / track matte | soft, all-over soak; use when Tac isn't in frame or for the souvenir beat |
| `breath-vignette.mp4` | 1080×1920 | 5.5 s | Multiply | full frame, synced with `breath-glow` |

**Order (bottom → top):** before-shot → after-shot through the matte → drizzle → motes → vignette → breath-glow → touch / twinkle / glint → chime-ring.

## Using them

**CapCut:** add as an overlay, set Blend → Screen. For mattes, put the after-shot above the before-shot and use the matte with *Mask → Luma* (desktop), or swap in a Screen-blended chime-ring + crossfade on mobile.

**ffmpeg** (chime ring on a heart at x 713, y 1277, at 3.6 s; after-shot revealed through the ink matte from 3.2 s):

```bash
ffmpeg -i before.mp4 -i after.mp4 -i brand/mascot/fx/matte-ink-bleed.mp4 -i brand/mascot/fx/chime-ring.mp4 -filter_complex "
  [2:v]tpad=start_duration=3.2:color=black,format=gray[m];
  [1:v][m]alphamerge[a]; [0:v][a]overlay=format=auto[mix];
  [3:v]scale=648:648,pad=1080:1920:713-324:1277-324:black,tpad=start_duration=3.6:color=black,format=gbrp[f];
  [mix]format=gbrp[b]; [b][f]blend=all_mode=screen,format=yuv420p" -c:v libx264 -crf 18 out.mp4
```

## Muted check before posting

Watch the cut once **with the sound off** and ask:
- Can you tell when the inhale starts and when the change happens?
- Is the one warm light always on Tac's heart?
- Is the after-state held long enough to see what changed?
- Is everything inside the safe zone (x 90–910, y 250–1450)?
- Is there any text that isn't an artist credit or product name? Remove it.
