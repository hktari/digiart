# Episode release playbook

How every finished Tac episode goes from final cut to posts. One folder per episode: `episodes/<series>-<nn>/` (e.g. `long-green-01/`). The first worked example is [`long-green-01/`](long-green-01/README.md).

Channel rules that apply to every release (from the brand decisions in `brand/mascot/`):
- No on-screen calls to action or invitations, and no PrintFeed logo.
- Episode end cards carry a doctrine line.
- Keep the brand and Tac fixed. Don't rename.

## Budget and cadence

- Generation: about $10/week for 2–3 episodes/week.
- **At most one post per day per platform** (7 a week).
- Each episode is posted once **in full**, plus **clips** cut from it:

| Episodes that week | Posts per episode | Week total |
| --- | --- | --- |
| 1 | full + 3 clips | 4 |
| 2 | full + 2–3 clips | 6–7 |
| 3 | full + 1 clip, or full + 2 clips with the extra clips carried into next week | 6–7 |

Surplus clips are fine to post later, but don't let the backlog grow past about a week. If it does, cut fewer clips rather than posting twice a day.

## 1. Intake

1. Create `episodes/<series>-<nn>/` and save the final there as `episode_<n>.mp4`.
2. Check the specs: 1080×1920, 30 fps, H.264 + AAC.
   ```bash
   ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact episode_<n>.mp4
   ```

## 2. Map the beats

Look at the whole episode before choosing cut points:

```bash
# one frame per second, 8 per row, with timestamps
ffmpeg -i episode_<n>.mp4 -vf "fps=1,scale=200:-1,drawtext=text='%{pts\:hms}':x=5:y=5:fontsize=18:fontcolor=white:box=1:boxcolor=black,tile=8x9" -frames:v 1 beats.jpg
# spectrogram of a window (here 12 s from 0:12) to find short SFX near cut points
ffmpeg -ss 12 -t 12 -i episode_<n>.mp4 -lavfi showspectrumpic=s=1200x400:legend=1 spec.png
```

Write a beats table (time → what happens) in the episode README. Note in it:
- the fade from black at the start, if any
- every shot change and transition
- short SFX such as greetings and chimes. They show up in the spectrogram as brief bright bands with harmonics, above the steady music.
- where the end card starts

## 3. Choose the clips

Each clip has to work for a viewer who has never seen the episode.

- **Length:** 12–25 s. **Count:** 2–3 per episode, set by the cadence table above.
- **Story:** one complete mini-arc per clip: an arrival, a meeting, a change of heart, a payoff.
- **Start:**
  - start after any fade from black, so the first frame (and the thumbnail) is a real image
  - put the strongest image or event within the first 2 s
  - if the clip opens on an establishing shot, hold it for at least ~3 s
- **Cut points:**
  - never cut through an SFX: check the spectrogram 1 s either side of each in and out point
  - end on the payoff, before the next transition
- **End card:** only the clip that runs to the end of the episode carries it. Other clips end with a fade.
- **No changes to the picture:** straight cuts from the final, with no added text, logo or captions burned in.

## 4. Cut

List the clips in `cuts.txt` (format in the script header), then run:

```bash
video-studio/scripts/cut_clips.sh episodes/<series>-<nn>/episode_<n>.mp4 episodes/<series>-<nn>/cuts.txt
```

Defaults: 0.8 s video and audio fade-out unless the clip runs to `end`. Short fade-ins: video 0–0.25 s, audio 0.08–0.3 s. Keep the audio fade-in under 0.1 s when an SFX sits right at the start. Encoding: libx264 `veryfast` CRF 20, AAC 160 kb/s, `+faststart`.

## 5. Check before posting

For each clip:
- [ ] The first frame is a real image, not black or mid-transition
- [ ] Contact sheet: it starts and ends where intended
  ```bash
  ffmpeg -i clip.mp4 -vf "fps=2,scale=120:-1,tile=24x2" -frames:v 1 sheet.jpg
  ```
- [ ] Spectrogram of the first and last 3 s: no SFX cut off
- [ ] Watch it once, with sound, start to finish

## 6. Captions

- About the world or the character, not about PrintFeed. No calls to action ("follow", "link in bio").
- The full episode's caption carries the series marker: `<Series> · <n>/<N>`.
- Clip captions are short and in lower case, written in the episode's voice. One of them may echo the doctrine line.
- Niche hashtags (cozy, ambient, wellbeing, art), not `#ai`.
- Don't mention a bio link until it's actually set on that account.
- If the episode visits an artist's world, tag the artist in every post. In past campaigns, tagging artists was the only thing that drew replies.

## 7. Schedule

| Day | Post |
| --- | --- |
| 1 | Full episode. Pin it while it's the latest episode of the series. |
| 2… | One clip per day, in story order |

When episodes overlap within a week, the full episodes keep their slots and clips fill the remaining days.

Platforms: TikTok (primary), YouTube Shorts and Instagram Reels with the same file and caption. Threads (`_bk_art29`) only for artist-facing posts. Turn on TikTok's AI-generated content label on every post.

Publishing goes through Zernio (see the `marketing-campaigns` skill for account IDs and its checklist): pass `account_id` explicitly, host the media at a public URL, run `validate_media` before creating the post, and read back the caption before publishing.

## 8. Record

- Episode README: beats, cut sheet with the reason for each in/out point, the schedule as posted, and anything learned (add it to step 3 here if it applies to every episode).
- `.claude/skills/marketing-campaigns/references/campaign-log.md`: one row per post once it ships, metrics once they settle.

## 9. Review

- Judge by **average watch time and completion per clip**, not followers or likes.
- Weekly: which opening frames held people, and which clips stalled.
- Checkpoint after ~30 clips (3–4 weeks of posting). If most clips stall at TikTok's first batch of a few hundred views, fix the first 2 seconds rather than posting more often.

## New episode checklist

- [ ] Folder + final saved, specs checked
- [ ] Beats table written (fade, shots, SFX, end card)
- [ ] `cuts.txt` written, clips cut
- [ ] Every clip checked (step 5)
- [ ] Captions drafted, artist tagged if relevant
- [ ] Posts scheduled on all platforms, AI label on
- [ ] Episode README + campaign log updated
