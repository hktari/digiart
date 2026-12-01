# Tac — character bible

PrintFeed's mascot and the host of its AI TikTok channel. The POC design is locked in Canva (`PrintFeed Mascot – Assets`, see `refs/README.md`).

## Who Tac is

- **What:** a small night spirit in the shape of a mouse, and a **galaxy nomad** with no home. He travels through the network that makes up the fabric of reality and materializes in different worlds, shown as a reverse pixelation (heart first). Worlds, travel and the effect spec are in `world-bible.md`.
- **His power:** when Tac breathes in, his heart-light brightens. On the out-breath, something nearby turns into art: fog becomes brushstrokes, a city window becomes a print, or a sticker steps into its scene. This is PrintFeed's idea of art you can experience physically, acted out with no words.
- **Personality:** calm, curious, a little ceremonious, quietly playful. Patient rather than cute. He notices small beauty and makes it visible.
- **Origin feel:** Thai court dance and northern Thai night markets (the channel started in Chiang Mai), set in a modern rainy city.

## Rules

**Tac always:**

- wears the gold chada crown, upright and intact
- moves slowly and deliberately, with dance-like hands and a wai (palms together, small bow) as his greeting
- has a visible heart-light, which brightens on the in-breath and settles on the out-breath. It is a small round glowing core in his chest (`#FB9E58`) with gold vein lines branching out from it, never a ♥ symbol. It shows from the front and sides, never through his back.
- stays the same size inside a given shot: either _world scale_ (roughly human height, on the rooftop) or _table scale_ (palm-sized, on the worktable)

**Tac never:**

- speaks, lip-syncs or holds a sign with words
- runs, fights, eats, falls or acts frantic. No slapstick.
- loses the crown, or has it used as a gag. The chada is a respected cultural object, so the crown is never mocked.
- looks straight into the camera. His eyes stay on something in the world (profile or three-quarter view), and even when he turns toward the lens his gaze goes past it.
- appears with real-world religious icons, Buddha images, temple altars or temple architecture. A world's own invented shrines are allowed, such as Pa Khiao's naga niches with fruit, tea and moss.
- wears clothes, extra jewellery or other people's logos (client products only with their permission)

## The signature moment: "the breath"

Every video contains at least one breath. It is the brand's equivalent of a catchphrase.

| Beat   | Time      | What happens                                                                  |
| ------ | --------- | ----------------------------------------------------------------------------- |
| Settle | 0–1 s     | Tac still, eyes soft, ambience only                                           |
| Inhale | 1–3 s     | heart brightens, whiskers lift, shoulders rise slightly (`breath.wav`)        |
| Hold   | 3–3.3 s   | stillness, the glow at its peak                                               |
| Exhale | 3.3–5.5 s | glow settles, _the transformation happens_, chime on the reveal (`chime.wav`) |

For loops, the last frame matches the first. Use first-plus-last-frame video models.

## Expressions and gestures (from the expressions sheet)

Serene with eyes half-closed (default), curious with the head tilted, delighted with a soft smile and bright eyes, focused, surprised (ears up), and sleepy. Hand vocabulary: the wai, an open palm offering, a fingertip touching a surface (which triggers the glow), and the curled-finger dance gesture from the hero image.

## Content pillars

1. **The Breath** (loopable, 6–10 s). Tac meditates somewhere (rooftop, rain window, night market). On the exhale the scene turns into art. Calm, satisfying and rewatchable, colorful.
2. **Tac visits a print** (15–30 s). Tac steps into a PrintFeed artist's work and explores it, then the video shows the physical print. This is the artist-feature format, and it needs the artist's permission.
3. **Table scale** (15–30 s). Tiny Tac on the worktable helps place stickers into a scene kit, as the hero of the product videos for the sticker kits.

## Prompt kit

- `visual-paragraph.txt`: paste it **word for word** at the start of every image or video prompt. Never paraphrase it.
- `negative-prompt.txt`: for models that accept a negative prompt. Otherwise turn the important items into "no …" phrases.
- Always attach the hero image and the turnaround as reference images (full size: `refs/hero.png`, `refs/turnaround.png`, exported from Canva `DAHbpWLgEjM`; never the `-preview` files). For close-ups, also attach the expressions sheet.
- In a world with its own art style, Tac takes that style but keeps his anatomy and crown from the hero and turnaround. In the Long Green he is drawn in the flatter painterly style of the episode-1 frames.
- Write the scene after the paragraph: _location, Tac's pose, camera, light_. Example: `[visual paragraph] Tac sits cross-legged on a rooftop ledge above a misty night city, eyes half-closed, heart-light glowing. Vertical 9:16, locked camera, soft fog, cool blue city light, warm amber from the heart.`

## Lessons from production (Long Green ep 2)

- **Name the heart's shape.** Image models draw a ♥ symbol unless the prompt says "a small round glowing core, not a heart symbol". To fix a frame, edit only the heart and attach the hero image.
- **Say what each reference is for.** Models copy objects out of reference images: the episode-1 stone hand showed up in a new scene. Name what to take (Tac's style, a Mosskin's face) and what to ignore.
- **Fix with edits, not rerolls.** Ask the image model to keep everything and change one thing (a face, the heart, a stray object). The composition holds, so it costs less than regenerating.
- **Check what your own words imply.** "Downturned lip" in the prompt made every Mosskin look sad. Describe the mood you want and put the opposite in the avoid list.
- **Turns toward camera need a target.** When Tac spins round, give his eyes something off-axis to look at (a sound, a glint), or the model has him stare into the lens.
