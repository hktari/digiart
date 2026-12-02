# video-studio/

The production pipeline for the AI TikTok channel hosted by Tac (see `brand/mascot/`). The strategy and the weekly workflow are in the Claude doc *AI-Generated TikTok Channel Playbook*.

## Status

- [x] Mascot POC (Canva) and reference sheet
- [x] Character bible and fixed visual paragraph (`brand/mascot/`)
- [x] Look and sound kit: palette, sets, type, safe zones, intro, end card, chime, breath, ambience
- [x] Muted-animation FX kit: visual twins for breath, chime, touch, ambience + transition mattes (`brand/mascot/muted-animation.md`)
- [x] Materialize effect: Tac's reverse-pixelation arrival and departure + sounds (`brand/mascot/world-bible.md`)
- [x] Long Green episode 1 finished and cut into clips; cut sheet in `episodes/long-green-01/`
- [x] Episode release playbook (clip rules, cadence, captions, schedule, review): `episodes/README.md`
- [ ] Full-size references downloaded into `brand/mascot/refs/`
- [ ] Worktable set keyframe
- [ ] Model bake-off (Seedance 2.0 Mini vs H3 Lite vs H3)
- [ ] Shot pipeline scripts: keyframe → animate → sound → assemble

## Scripts

Run from the repo root (needs ffmpeg):

```bash
uv run --with numpy --with scipy python video-studio/scripts/make_sounds.py   # → brand/mascot/sound/
uv run --with pillow --with numpy python video-studio/scripts/make_cards.py    # → brand/mascot/graphics/
uv run --with pillow --with numpy python video-studio/scripts/make_muted_fx.py # → brand/mascot/fx/ (add step names to run only some)

# Tac arriving / leaving a world, applied to a generated shot (see brand/mascot/world-bible.md)
uv run --with pillow --with numpy --with opencv-python-headless python video-studio/scripts/materialize.py \
    --shot shot.mp4 --plate empty-world.png --arrive --depart --sound --out out.mp4
# Cut a finished episode into clips (see episodes/README.md)
video-studio/scripts/cut_clips.sh episodes/<series>-<nn>/episode_<n>.mp4 episodes/<series>-<nn>/cuts.txt

# … materialize.py demo  → brand/mascot/fx/previews/demo-materialize.mp4 + materialize-steps.png
```

All are deterministic (fixed seed), so re-running them reproduces the same assets.
