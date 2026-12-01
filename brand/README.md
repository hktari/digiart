# brand/

Brand-level assets shared by every app, channel and campaign. Apps copy what they need from here, so this folder is the master copy.

```
brand/
  printfeed/   PrintFeed logo, icons, social avatars, covers (copied from apps/landing/public/brand/printfeed)
  fonts/       Cardo + Inter (OFL) for the mascot channel
  mascot/      Tac, PrintFeed's mascot and TikTok host
    character-bible.md     who Tac is, rules, the breath, content pillars, prompt kit
    visual-paragraph.txt   paste word for word into every image/video prompt
    negative-prompt.txt
    look-and-sound.md      palette, sets, typography, safe zones, intro/end card, sound
    muted-animation.md     show-don't-tell: a visual twin for every sound cue, techniques, FX usage
    palette.json
    refs/                  Canva IDs + low-res previews (full-size: see refs/README.md)
    sound/                 chime, breath, ambience loop, intro sting (synthesized)
    graphics/              intro.mp4, endcard.mp4/.png, safe zones, palette
    fx/                    muted-animation overlays (Screen), transition mattes, loops, previews/
```

**Note on `printfeed/`:** `apps/landing/public/brand/printfeed/` is still what the landing site serves (`/brand/printfeed/...`), so it was copied here, not moved. Edit here, then sync to the landing app. The kit's `src/`, `fonts/` and `build.mjs` mentioned in its README were not in `public/`. Move them here too if they exist elsewhere.

Generated mascot files are rebuilt with `video-studio/scripts/` (see `video-studio/README.md`).
