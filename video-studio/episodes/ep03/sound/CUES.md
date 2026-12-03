# Ep 3 — sound cues (so far)

All synthesized in `make_ep03_sounds.py` (reuses the ep 2 building blocks); no model audio. WAVs in `auditions/` are normalised for auditioning (about −18 LUFS), not mix levels. `preview/` puts each cue under its keyframes as a still-frame animatic.

| # | File | Shot | What |
| --- | --- | --- | --- |
| 01 | guardian-eyes-dry | 8 | The dread on its own: low sub drone swelling in (two close pitches beating), a stone grind as the head "wakes", an air rush into a cold glassy tone with a slow wobble and a faint electric fizz on the ignite. |
| 02 | guardian-eyes-shot8 | 8 | In context: the jungle bed; the insects cut out 0.4 s before the eyes light (5.5 s, synced to draft v2 08), the tone hits on the light, the bed creeps back faintly at the end. |
| 05 | guardian-omen-dry | 8 | **v2, more ominous** (from the ignition on): a sub boom falling from 62 to 30 Hz, a dissonant low drone (minor second + tritone, detuned left/right), two slow heart thuds, a cold detuned glass tritone, and in the tail a faint far-off big-cat growl, panned to the path ahead: the omen of the leopard. |
| 06 | guardian-omen-shot8 | 8 → 9 | v2 in context, 9.5 s: the jungle bed; insects and leaves cut to silence 0.6 s before the eyes light; a reversed-cymbal swell into the ignition at 5.5 s (synced to draft v2 shot 8); the forest stays silent; the last 1.5 s ring under the cut into shot 9. Replaces 02. |
| 07 | guardian-omen-bass-dry | 8 | **v3, double bass** (from the ignition): a low plucked E on the ignition; two bowed basses on E and F, a grinding minor second swelling in; a third bass on B-flat in slow tremolo, near the bridge (the tritone); two plucked heartbeats (E, then E-flat); a faint fizz on the eyes; the far-off growl in the tail. Synthesized (additive bowed strings, Karplus-Strong plucks, body resonances). |
| 08 | guardian-omen-bass-shot8 | 8 → 9 | v3 in context, 9.5 s: the jungle bed cuts to silence 0.6 s before the eyes light; a bowed bass rises from nothing, scratchy near the bridge, into the ignition at 5.5 s; the last 1.5 s ring under the cut into shot 9. Current pick. |
| 09 | guardian-omen-ref-dry | 8 | **v4, shaped on Boštjan's reference** (DOUBLE_BASS_PLUS_FX__CREEPY, 0:07-0:16; analysed, not copied): a quiet low E2 pedal (~80 Hz, wavering a little flat) creeps in; on the eyes a bowed bass enters higher on E3 with B3 above and faint glassy harmonics (~415/576 Hz); it slides down to D3, grinding against the E pedal, swells and fades. Slow swells, rough bow, big room; no plucks or booms. Level −20 LUFS (the reference sits around −23). |
| 10 | guardian-omen-ref-shot8 | 8 → 9 | v4 in context, 10 s: the forest drains to silence as the pedal creeps in 2 s before the eyes; the higher bass enters on the eyes (5.5 s); a 2 s tail under the cut into shot 9. Current pick. |
| 12 | guardian-omen-into-rustle-shots8-10 | 8 → 9 → 10 | The v4 omen keeps playing through shot 9 under the carefree stroll and dies away into the bush rustle (4.6 s into shot 9), which snaps in on its own; a thin bed creeps back in shot 9 and drops again after the rustle. Replaces 10 and 04 for this stretch. Current pick. |
| 11 | leopard-drum-shot11-12 | 11 → 12 | Boštjan's **ominous drum** (freesound_community 96571, `sources/`): its rising swell starts 2 s before the cut, under the end of the peafowl shot; the hit lands exactly on the cut to the leopard (3.0 s into the file, checked); the low ring carries the stare. The jungle bed drops to 10 % on the hit and creeps back faintly at the end. File = last 3 s of shot 11 + all of shot 12 (11 s). |
| 13 | s02-pixel-rise / -swoop / -hover / -descend (stems) | 2 | **The pixel playing in front of Tac** (3 Dec), one stem per move, timed from the pixel tracked in draft v2 02: it pops off the water and climbs (1.85 s, a rising glide and three bips), swoops across his face left to right (3.0 s, a fast run up the scale), hangs at his nose chattering (3.75 s, bip-bip … bi-dip with a faint shimmer), then drifts down past his paw (4.9 s, a slowing fall down the scale that hands over to the plip at 7.6 s). Soft bit-crushed squares like ep 2's pixel flicker, tuned to the theme (C# major) since the theme plays under it. In `export_stems.py`. |
| 03 | bush-rustle-dry | 9 | A sudden close thrash in a bush, right of frame, with a twig snap. |
| 04 | stroll-rustle-shot9 | 9 → 10 | In context: calm stroll; the rustle at 4.6 s, the insects drop away; cut to shot 10 on the sound. |

Timings follow the 8 s / 6 s shot lengths; they get re-synced to the motion drafts once those exist.

## Clips 3-4 (shots 13-19) — plan, 2 Dec

Beds per place: 13-15 thinner, airier jungle at dusk (wind on stone, far birds; stone room tone in the window) with **wind chimes** (serene temple places); 16 crickets through the fade, a faint glassy shimmer from the pixels; 17 night crickets, drips, the cyan doorway's hum growing as Tac nears it; 18-19 near silence in the Dreamers' room (server hum, slow fans, a drip).
Cues: 13 paw steps on stone; 14 cable creak, the camera's servo turn and focus click on his glance; 15 a tiny tone on each spire blink; 16 the pixel stream as falling glass ticks; 17 steps on wet flagstones; 18 the rack camera's servo and blink beep (needs the redraft), held breath; 19 a rising zip up the cable, a soft electric bloom + low thump on the flare; end card: Tac's chime (brand/mascot/sound/chime.wav). Open: the ending's mood (eerie vs wonder).
**Melody in 15 -> 16** (the one quiet stretch, ~14 s with the fade): the "signal" motif over the dusk window, answered after the fade to night by the pixels as falling glass ticks on its notes. `make_ep03_melody.py`.

| # | File | Shot | What |
| --- | --- | --- | --- |
| 13 | melody-a | 15 -> 16 | **A, wooden**: ranat-like wooden xylophone, D major pentatonic, a slow open question at dusk; at night the motif an octave up in glass, each note answered by falling pixel ticks; a very quiet D/A drone swelling at night; tuned wind chimes under the dusk half. Preview: preview/shots15-16-melody-a.mp4. |
| 14 | melody-b | 15 -> 16 | **B, glass**: the same, the dusk motif in cold celesta-like glass too. Preview: preview/shots15-16-melody-b.mp4. |
| 15 | wind-chimes | 13-15 | Temple wind chimes alone, ~21 s: four gusts of 3-7 strikes on metal tubes tuned to the melody's scale (an octave up), spread across the stereo field. |

**Shot 18, the Dreamers' room** (scary, with a serious, tragic undertone; Boštjan 2 Dec): stillness that is slightly wrong, something human inside the machines. `make_ep03_room.py`, stems s18-*, cues in Ep03Clips34.

| # | File | Shot | What |
| --- | --- | --- | --- |
| 16 | dreamers-room | 18 (-> 19) | Rough mix of the five stems: room tone (60 Hz hum and harmonics, slow fans, a thin whine); three Dreamers breathing through their helmets in near unison, a little out of step; a low bowed cello entering on D3 at 1 s and sliding down to C#3 against a D drone so they grind, ringing on into 19; the rack camera's servo whine, click and one soft beep (~5 s, re-sync after the redraft); a slow sub swell into the cut. |

**Shot 17, foreboding into the room** (Boštjan 2 Dec): the lane leads into the Dreamers' room, so the dread starts before we see it. Stems s17-* (`make_ep03_room.py`), cues in Ep03Clips34; rough mix auditions/17-lane-foreboding.wav. The night crickets fall silent one by one as Tac nears the doorway; a low bowed D pedal (the note the room's lament grinds against) creeps in from the black, its bow tremolo quickening; the doorway's electrical buzz and crackle rise as he walks up to it; from 2.5 s the Dreamers' breathing is heard faintly through the door, before we see them; a reversed swell ends on the fade into 18.

**Series theme: "Starlight Whiskers (Glitch Warp Edit)"** (Boštjan, 2 Dec). Tac's theme for the series: a nomad mouse travelling the galaxy through the digital network, materialising in unknown worlds. It plays where he is alone with his thoughts (reflecting on exploration, detachment, the beings he meets, the meaning of his life), and on intros and outros. 174.5 s, ~89 bpm, C# major. Sections: 0:00-0:23 soft pad intro; 0:23-0:56 melody over light glitch rhythm; 0:56-1:42 full; 1:43-2:15 break; 2:16-2:37 climax; 2:37-2:54 low pad outro, last hit at 2:47.98. `make_ep03_theme.py` cuts the stems; source in sources/ (not in git, in the Drive backup).
- Shots 15 -> 16 (the window): the soft opening 0:00-0:14.5 replaces melody B (its stems stay muted in Ep03Clips34), fading out into the dip to black before the lane.
- The ending: the outro from 2:37 starts under 18c as Tac gives up on the Dreamer, carries through 19, and its last hit lands as the end card comes out of the black (placeholder: the generic brand end card; ep 3 needs its own line).
- The wind chimes are now tuned to C# pentatonic (a semitone down) to sit with the theme.
