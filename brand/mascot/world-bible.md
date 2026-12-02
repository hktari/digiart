# Tac's worlds — world design reference

Companion to `character-bible.md` (who Tac is), `look-and-sound.md` (palette, type, sound) and `muted-animation.md` (visual twins for sound). This file defines **where Tac goes and how he gets there**: the cosmology, the rules every world follows, the travel effect, and a card for each world.

## The premise

Tac is a **galaxy nomad** with no home and no base. Reality is woven from a network, and Tac travels *through* it: he dissolves into the network in one world and **materializes** in the next. Every world he arrives in is a picture made by a named artist.

On the exhale, the world gives him something to keep: **a single sheet of paper holding that world**. That sheet is the physical product: a print, a magazine spread, a sticker scene kit.

This repeats the PrintFeed mark exactly: digital pixels flowing into a printed page. Tac's travel effect is the logo in motion.

- **The Network** is the fabric of reality: a dark indigo field of fine light threads and nodes, like a constellation drawn on a grid. Tac moves along it as data, not as a body.
- **Materialization** is how he enters a world, shown as a **reverse pixelation**: coarse blocks resolving into full detail.
- **Earth at table scale** (the Worktable) is one more world, not a home. A sticker scene kit is a *pocket world*: a world shrunk to fit on a table.

## Rules every world follows

These keep Tac recognisable no matter how different the world is.

**Light**
- The heart-light (`#FB9E58`) is always the **brightest warm point in frame**. A world can contain warm colours, but only as low-saturation surfaces (sand, wood, paper), never as a competing glow.
- Worlds are lit **cool, pastel or dusky** when Tac is on screen. Sunlit noon worlds are out; use dusk, dawn, moonlight, bioluminescence or overcast.
- Soft rim light on Tac in every world, so his silhouette separates from the background.

**Composition** (as in `look-and-sound.md`)
- Tac in the lower two-thirds, inside the safe zone, never under the right-hand UI rail. Keep the top third calm and open.

**Scale**
- In a world, Tac is at *world scale* (roughly human height relative to the world's architecture). Exception: a world may be built at miniature scale on purpose (marked on its card).
- One scale per shot, as in the character bible.

**Inhabitants**
- **No humans** and no human faces. Worlds may have quiet creatures (moths, fish, birds, invented small animals) that move slowly. Nothing aggressive, nothing that talks.
- Creatures never touch the crown and never outshine the heart.

**Content**
- Calm, livable, wondrous. Never dystopian, decayed, violent or horror (matches the ELSEWHERE fit-zones).
- No religious icons, temples or altars (character bible rule applies in every world).
- No legible text or signage in any world. If a model insists, use invented glyphs.

**The paper seam**
- Every world has a visible hint that it is a picture: a deckled paper edge at a frame border, fibres in the sky, a faint print grain. Use it lightly (a corner, an edge), never across Tac.

## Travel: materialization

### The look

**Arrival = reverse pixelation.** Tac's heart arrives first as one amber block. His body grows out of it as coarse blocks in his own colours, then sharpens in hard steps into full detail. Steps are hard cuts between resolutions (a mosaic), never a smooth blur.

The whole arrival takes **0.69 s** (base timings sped up 1.75×; `SPEED` in the script). Each step lasts 3–4 frames at 30 fps. The exact numbers live in `SPEC` at the top of `video-studio/scripts/materialize.py`. That block is the single source of truth: change the effect there, never per video.

| Time | Step | What's on screen |
| --- | --- | --- |
| 0.00 s | empty | the world, held still |
| 0.06 s | heart | **one amber 96 px block** where his heart will be, with a soft amber glow (it's light, not paint) |
| 0.14 s | 96 px | a coarse indigo silhouette around the heart block |
| 0.26 s | 48 px | ears, crown and legs readable |
| 0.37 s | 24 px | pose readable, gold appears in whiskers and crown |
| 0.49 s | 12 px | nearly there, whiskers as gold pixel lines |
| 0.60 s | 6 px | |
| 0.69 s | full detail | Tac complete; the heart flares once (0.05 s up, 0.31 s down) |

Hold the full-detail frame ≥ 1 s before Tac moves.

- **Only Tac pixelates.** The world stays sharp around him, so it reads as *him arriving*, not a glitch in the video.
- **The grid belongs to the frame**, not to Tac: blocks are aligned to the frame's top-left corner and each step's grid nests exactly inside the previous one (96 → 48 → 24 …). It reads as the fabric of reality showing through.
- **His colours only.** At 96 and 48 px the blocks snap to Tac's palette (ink, deep indigo, night indigo, whisker gold) and the heart block is pure `heart_amber`. From 24 px down the real colours come through. No RGB fringes, scanlines or static: ceremonial, not broken.
- **Loose pixels from the network:** between 0.06 and 0.26 s, 14 small gold/indigo pixels slide in along horizontal and vertical grid lines and land on his silhouette.

**Departure = the same clip in reverse**: full detail → 6 → 12 … → 96 px → the heart block alone → gone. The heart leaves last. No flare on departure.

**Transit through the Network** (optional, 2–3 s, only in longer videos): a dark indigo field of fine light threads and nodes. Tac is just the amber point travelling along a thread, with a few indigo and gold pixels trailing it. No body is visible in transit.

**Sound:** `sound/materialize.wav` has one soft glassy tick per step, climbing a pentatonic scale (the heart tick lowest), an air shimmer rising to full detail, and a low settle on the flare. `dematerialize.wav` is the same ticks falling. Neither is a bell; the chime stays reserved for transformations.

### In the breath

Materialization replaces any "stepping in" beat. In a world visit:

| Beat | Time | What happens | Sound |
| --- | --- | --- | --- |
| Materialize | 0–0.7 s | reverse pixelation, heart first | `materialize.wav` |
| Settle | 0.7–1.7 s | Tac still, looks around (curious) | ambience |
| The breath | 1.7–7.2 s | standard breath; on the exhale the world gives the souvenir sheet | `breath.wav`, chime on the reveal |
| Dematerialize | last 0.7 s | forward pixelation, heart last | `dematerialize.wav` |

**Chime rule:** one chime per video. It goes on the transformation (the souvenir reveal). The arrival gets `materialize.wav` instead, unless the video has no transformation, in which case the chime goes on the arrival.

**Loops:** start on the empty world and end on the empty world after dematerializing. The first and last frames match by design.

**The souvenir beat:** on the exhale, a single sheet of paper resolves pixel-by-pixel into Tac's open palm, showing the world he is standing in. Cut to the real object (print or kit) on the table, with `glint-sweep`.

### Muted twin

The effect is its own visual cue, so it needs no extra overlay. With sound off: the single amber block is the "something is coming" signal, and the heart pulse at full detail is the "arrived" signal.

### How to make it

Video models can't produce a clean stepped pixelation, so the effect is added afterwards by `video-studio/scripts/materialize.py`. See `fx/previews/demo-materialize.mp4` and `fx/previews/materialize-steps.png`.

1. **Generate the empty world first** (the plate): the world keyframe with no Tac in it.
2. **Add Tac to that exact image** with an image-edit model, so the background stays identical. This is the shot's first frame.
3. **Animate from that frame** with Tac standing still for the first ~1 s (and the last ~1 s if he leaves in the same shot).
4. Run:

```bash
uv run --with pillow --with numpy --with opencv-python-headless python video-studio/scripts/materialize.py \
    --shot shot.mp4 --plate empty-world.png --arrive --depart --sound --out shot-materialized.mp4
```

The script finds Tac by comparing each frame with the plate and finds the heart automatically (the brightest saturated orange on him). If either goes wrong, pass `--matte tac-matte.png` (white = Tac) or `--heart x,y`. Near Tac it shows the plate behind the blocks; further out it keeps the shot itself, which hides small background drift in generated video.

## World card template

Copy this for each new world.

```
## <World name>
Region:        Worldbuilding | Dreamscapes | Imagined Architecture | Cosmic | Algorithmic | Guest
Artist:        <name + link, or "house world">
One line:      <what it is, in one sentence>
Palette:       5 hex values (dominant → accent). No glowing warm hues.
Light:         <time / source / direction>
Ground:        <what Tac stands on>
Atmosphere:    <weather, particles, mist>
Inhabitants:   <quiet creatures, or none>
The breath:    <what turns into art on the exhale in this world>
Paper seam:    <where the picture edge shows>
Scale:         world | miniature
Sound bed:     <ambience to layer under ambience-night.wav, or replace it>
Keyframe:      <status / file>

World paragraph (paste after visual-paragraph.txt):
<60–90 words: place, ground, light, palette, atmosphere, seam. No action, no camera.>

World negatives (add to negative-prompt.txt):
<comma list>
```

Prompt order for every shot: `visual-paragraph.txt` → **world paragraph** → shot line (*Tac's pose, camera, light, 9:16*). Attach the hero + turnaround references as usual, plus the world's keyframe once one exists.

---

# The worlds

The two chosen worlds. New worlds use the card template above.

## Lumen Reef
Region: Guest (bestiary) · Scale: world
Keyframe: to generate (the materialize demo uses a procedural stand-in)
One line: a dry-land coral forest at night where slow jellyfish-like creatures float through the air.
Palette: `#0E1A2A` `#1F3A4F` `#3E8C95` `#9BE3D6` `#C7B3E6`
Light: bioluminescent teal and lilac from the corals and creatures.
Ground: a smooth pale coral path.
Atmosphere: floating spores, gentle glow pulses.
Inhabitants: air-jellies drifting slowly, small fish swimming in air.
The breath: the creatures' glow trails freeze into a luminous ink drawing.
Paper seam: the canopy opens onto a sky with paper grain.
Sound bed: soft underwater-style tones, slow pulses.

```
A dry-land coral forest at night, tall branching corals and sea fans rising like trees, glowing softly in bioluminescent teal and lilac. Translucent jellyfish-like creatures and small fish float slowly through the air between the branches. A smooth pale coral path winds through the forest. Floating spores catch the light. Palette of deep navy, abyss teal, sea glass, aqua and soft lilac. The sky above the canopy shows a faint paper grain. Painterly semi-realistic 3D illustration, peaceful and alive.
```
Negatives: water surface, divers, sharks, orange or red coral, darkness without glow.

## The Worktable (Earth, pocket worlds)
Region: Earth · Scale: table (Tac palm-sized)
One line: a dark wooden table at night, one warm lamp off-frame, a thin sticker scene sheet lying flat with a pocket world half-built on it.
Palette: `#120E1C` `#2B2230` `#5C4A3F` `#F4ECE1` + the kit's own world palette on the sheet
Light: one desk lamp off-frame. **This is the only set with a second warm source**, so keep the lamp off-frame, dimmed, and the heart brighter in the area around Tac.
Ground: the scene sheet (thin, flat paper, not cardboard) on a cutting mat edge.
Inhabitants: none. The pocket world on the sheet uses the matching world's card.
The breath: a sticker lifts off its backing and settles into its place in the scene.
Paper seam: the sheet itself.
Sound bed: room tone, a soft sticker peel.

```
A dark wooden worktable at night seen close up, lit by a single dim warm desk lamp out of frame. A thin printed sticker scene sheet lies completely flat on the table, half filled with die-cut stickers placed into a small illustrated world, a few loose borderless stickers scattered beside it, the edge of a green cutting mat in one corner. Palette of ink black, dark plum wood, muted brown and paper cream. Painterly semi-realistic 3D illustration, intimate and quiet, macro depth of field.
```
Negatives: thick cardboard, stickers with white borders, scissors close to Tac, hands, people.

---

## Sketches not taken forward

Kept as one-liners in case they're useful later; the full cards are in git history.

- **Rain City Rooftop** (Earth): concrete ledge above a misty night city. The existing keyframe; still usable as a world.
- **The Lantern Terraces**: floating terraced grass islands in a lavender dusk sky.
- **The Sea of Slow Clouds**: a still cloud ocean with stepping stones and a mirrored moon.
- **Paper Harbour**: a night harbour city of glowing folded-paper towers.
- **Glass Dune Moon**: glass-sand dunes under a huge ringed planet.
- **The Loom**: an endless space of taut glowing threads in generative patterns.

## Adding a world from an artist

When an ELSEWHERE or PrintFeed artist's piece becomes a world:

1. Get the artist's permission for Tac to appear in it (character bible, pillar 2).
2. Fill a world card from the artwork itself: sample the palette from the image and check the light rule (no warm glow competing with the heart). If the artwork is warm, show it at dusk or move Tac to its coolest region.
3. Write the world paragraph from the artwork, then attach the artwork as an extra reference image.
4. Credit the artist on the card and in the video caption.
5. The souvenir beat shows that artist's actual print or kit.
