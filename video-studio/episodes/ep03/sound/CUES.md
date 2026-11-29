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
| 03 | bush-rustle-dry | 9 | A sudden close thrash in a bush, right of frame, with a twig snap. |
| 04 | stroll-rustle-shot9 | 9 → 10 | In context: calm stroll; the rustle at 4.6 s, the insects drop away; cut to shot 10 on the sound. |

Timings follow the 8 s / 6 s shot lengths; they get re-synced to the motion drafts once those exist.
