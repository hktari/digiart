# Tac — look and sound kit

Everything that makes a video recognisable before Tac appears. Generated assets live next to this file. Rebuild them with the scripts in `video-studio/scripts/`.

## Palette (`palette.json`, swatches in `graphics/palette.png`)

| Token | Hex | Use |
| --- | --- | --- |
| night_indigo | `#312E51` | Tac's fur, primary dark |
| deep_indigo | `#1F1834` | backgrounds, shadows |
| ink | `#120E1C` | deepest background |
| heart_amber | `#FB9E58` | the heart-light, the single warm accent |
| whisker_gold | `#C9AA6A` | whiskers, crown, small UI text |
| ear_peach | `#E3A589` | soft warm highlight |
| fog_blue | `#5A6882` | city fog, cool ambient light |
| paper_cream | `#F4ECE1` | all on-screen text |

The look is cool indigo and fog with **one** warm source, the heart. Keep other warm light out of shots so the heart stays the focal point. The PrintFeed logo palette (`brand/printfeed/README.md`) appears only on the end card.

## Sets

| Set | Scale | Description | Status |
| --- | --- | --- | --- |
| **Rooftop** | world | Concrete ledge above a misty night city, rain-soft skyline, Tac cross-legged at the right third | Keyframe exists (Canva "04 Keyframe – rooftop") |
| **Worktable** | table | Dark wooden table at night, one warm desk lamp off-frame, a sticker scene sheet lying flat (thin paper), scattered stickers, a cutting mat edge | To generate |
| **Inside the print** | world | The current artwork, extended into a 3D space Tac can walk into, with the paper texture still visible at the edges | Per video |

**Composition rule:** place Tac in the lower two-thirds, clear of TikTok's UI (see the safe zones below), never under the right-hand like/comment rail. Keep the top third calm and open.

## Signature prop

**A single sheet of paper that glows where Tac touches it.** It links Tac to print, and it carries the transformation in the "Tac visits a print" and table formats.

## On-screen text (`brand/fonts/`)

**No invitations or calls to action on screen**: no "follow", no "breathe with me", no text hooks. The videos are wordless. The video description in TikTok carries any words.

Text appears only when it's information, such as an artist credit on a "Tac visits a print" video or a product name on a table-scale video:

| Role | Font | Size at 1080×1920 | Style |
| --- | --- | --- | --- |
| Name / title (end card) | Cardo Italic | 100–120 px | paper_cream |
| Credit / info label | Inter Medium | 34–40 px | lowercase, centred, paper_cream, one line |

Text has a soft drop shadow (10 px blur, 80 % black), never a box.

**Safe zones** (`graphics/safe-zones.png`): keep text and key action inside x 90–910, y 250–1450. The top 160 px, the bottom 420 px and the right-hand rail (x > 930 from y 700) are covered by TikTok's UI.

## Intro and end card

- **`graphics/intro.mp4`** (2.2 s): the heart-light blooms on the chime while the closed eyes and whiskers draw in, then a fade to black before shot 1. Use it on pillar 2 and 3 videos. Skip it on "The Breath" loops, where an intro breaks the loop.
- **`graphics/endcard.mp4`** (4 s) and **`endcard.png`**: Tac's glyph and one **doctrine line** in Cardo Italic (cream, 66 px, wrapped, centred under the glyph). No logo, no name, no call to action. Every episode gets its own line: `make_cards.py endcard --line "…" --out epNN-endcard.mp4`. In episodes, the end card plays muted under the episode's own sound.
- **Tac's glyph** is the closed eyes, the heart-light and the curling whiskers, drawn in gold light. It works as the channel's logo-like mark for the avatar, watermark and thumbnails.

## Sound (`sound/`, all synthesized, no licensing)

Tac never speaks. Sound carries the character.

| File | Length | Role | Mix level |
| --- | --- | --- | --- |
| `chime.wav` | 4.0 s | Signature small bell. Plays on every reveal and on the end card. Never use it for anything else. | about −14 LUFS, the loudest element |
| `breath.wav` | 3.7 s | Soft, natural, very light breath (in, short hold, out, almost a sigh). Previous version archived in `_archive/breath-v1-2026-11.wav` | about −20 LUFS |
| `ambience-night.wav` | 30 s seamless loop | Distant city hum and air, under every shot | about −29 LUFS bed |
| `intro-sting.wav` | 5.5 s | Breath rising into the chime, used by `intro.mp4` | — |

**Mix rules:** keep the ambience under everything; breath on each inhale; one chime per transformation. Master the final video to about −14 LUFS integrated (TikTok's normalisation target) with a −1 dBTP ceiling. A trending sound can be added in the TikTok app instead of the ambience, but keep the chime.
