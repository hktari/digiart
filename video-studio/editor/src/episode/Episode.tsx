import { Audio, Video } from "@remotion/media";
import { TransitionSeries } from "@remotion/transitions";
import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import type { EpisodeProps, Timeline } from "./schema";
import { presentationFor, timingFor } from "./transitions";
import { ShotFx } from "./fx";

type BedRun = {
  file: string;
  first: number; // shot index
  last: number;
  from: number; // frame
  to: number;
};

// Consecutive shots with the same bed play as one continuous loop, so cuts don't dip the bed.
// A fadeout transition always ends the run (the bed fades with the chapter).
const bedRuns = (ep: EpisodeProps, tl: Timeline): BedRun[] => {
  const runs: BedRun[] = [];
  ep.shots.forEach((shot, i) => {
    const prev = runs[runs.length - 1];
    if (!shot.bed) return;
    if (
      prev &&
      prev.file === shot.bed &&
      prev.last === i - 1 &&
      ep.shots[i - 1].next.type !== "fadeout"
    ) {
      prev.last = i;
      prev.to = tl.starts[i] + tl.frames[i];
    } else {
      runs.push({
        file: shot.bed,
        first: i,
        last: i,
        from: tl.starts[i],
        to: tl.starts[i] + tl.frames[i],
      });
    }
  });
  return runs;
};

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));

// exponential fade shape: x = 1 before the fade .. 0 at its end; steep at first, then a long tail (linear in dB)
const expCurve = (x: number) => {
  const k = 4.5;
  const q = 1 - clamp01(x);
  return clamp01((Math.exp(-k * q) - Math.exp(-k)) / (1 - Math.exp(-k)));
};

// a fadeout transition after shot i: fade over [from, end), silent black until next, picture fades in to next + fadeIn
type ChapterFade = {
  i: number;
  from: number;
  end: number;
  next: number;
  fadeIn: number;
};

// black overlay for chapter fades inside the episode
const ChapterBlack: React.FC<{ fades: ChapterFade[] }> = ({ fades }) => {
  const frame = useCurrentFrame();
  let o = 0;
  for (const c of fades) {
    if (frame >= c.from && frame < c.end)
      o = Math.max(
        o,
        1 - expCurve((c.end - frame) / Math.max(1, c.end - c.from)),
      );
    else if (frame >= c.end && frame < c.next) o = 1;
    else if (frame >= c.next && frame < c.next + c.fadeIn)
      o = Math.max(o, 1 - (frame - c.next) / c.fadeIn);
  }
  return o > 0 ? (
    <AbsoluteFill style={{ backgroundColor: "black", opacity: o }} />
  ) : null;
};

// black overlay that follows the end fade (picture fades with the sound)
const EndBlack: React.FC<{ endFade: (abs: number) => number }> = ({
  endFade,
}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill
      style={{ backgroundColor: "black", opacity: 1 - endFade(frame) }}
    />
  );
};

export const EpisodeComp: React.FC<EpisodeProps> = (ep) => {
  const tl = ep.timeline;
  if (!tl) return null;
  const { fps, shots } = ep;
  const endFadeFrames = Math.max(1, Math.round(ep.endFade * fps));

  // master fade at the end of the content (endAt or the last shot), on every audio layer, and on the
  // picture when endFadeVideo is set. Exponential: steep at first, then a long tail (linear in dB).
  const contentEnd = tl.contentEnd ?? tl.total;
  const endFade = (abs: number) => {
    const x = clamp01((contentEnd - abs) / endFadeFrames); // 1 before the fade, 0 at contentEnd
    return ep.endFadeCurve === "exponential" ? expCurve(x) : x;
  };

  // chapter fades (fadeout transitions): every sound of shot i or earlier fades with the picture and stays silent
  const chapters: ChapterFade[] = shots.flatMap((shot, i) => {
    if (i >= shots.length - 1 || shot.next.type !== "fadeout") return [];
    const end = tl.starts[i] + tl.frames[i];
    return [
      {
        i,
        from:
          end -
          Math.min(
            tl.frames[i],
            Math.max(1, Math.round(shot.next.seconds * fps)),
          ),
        end,
        next: tl.starts[i + 1],
        fadeIn: Math.max(1, Math.round((shot.next.fadeIn ?? 0) * fps)),
      },
    ];
  });
  const chapterGain = (shotIndex: number, abs: number) =>
    chapters.reduce(
      (g, c) =>
        c.i < shotIndex
          ? g
          : g * expCurve((c.end - abs) / Math.max(1, c.end - c.from)),
      1,
    );

  // optional smoothing (ep 3): bed changes glide over at least this many frames
  const xf = Math.round((ep.bedCrossfade ?? 0) * fps);

  // bed gain at an absolute frame: the gain of the shot on screen, crossfaded through transitions.
  // With bedCrossfade, a boundary shorter than xf (e.g. a cut) crossfades over xf frames centred on it.
  const bedGainAt = (run: BedRun, abs: number) => {
    for (let i = run.first; i < run.last; i++) {
      const end = tl.starts[i] + tl.frames[i];
      const nextStart = tl.starts[i + 1];
      let a = nextStart;
      let b = end;
      if (b - a < xf) {
        const c = (a + b) / 2;
        a = c - xf / 2;
        b = c + xf / 2;
      }
      if (abs < a) return shots[i].bedGain;
      if (abs < b) {
        const k = (abs - a) / Math.max(1, b - a);
        return shots[i].bedGain * (1 - k) + shots[i + 1].bedGain * k;
      }
    }
    return shots[run.last].bedGain;
  };

  const minRamp = Math.max(Math.round(0.15 * fps), xf);
  const rampIn = (run: BedRun) =>
    Math.max(
      minRamp,
      run.first === 0
        ? Math.round(ep.startFade * fps)
        : tl.transitionFrames[run.first - 1],
    );
  const rampOut = (run: BedRun) =>
    Math.max(
      minRamp,
      run.last === shots.length - 1
        ? endFadeFrames
        : shots[run.last].next.type === "fadeout"
          ? Math.round(shots[run.last].next.seconds * fps)
          : tl.transitionFrames[run.last],
    );

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <TransitionSeries>
        {shots.flatMap((shot, i) => {
          const items = [
            <TransitionSeries.Sequence
              key={shot.id}
              durationInFrames={tl.frames[i]}
              name={shot.id}
              style={{
                scale: 0.972,
              }}
            >
              <Video
                src={staticFile(shot.video)}
                muted
                objectFit="cover"
                style={{ width: "100%", height: "100%" }}
              />
              {shot.fx?.length ? <ShotFx fx={shot.fx} fps={fps} /> : null}
            </TransitionSeries.Sequence>,
          ];
          const gap = tl.gapFrames?.[i] ?? 0;
          if (gap > 0) {
            items.push(
              <TransitionSeries.Sequence
                key={`${shot.id}-hold`}
                durationInFrames={gap}
                name={`${shot.id} hold`}
              >
                <AbsoluteFill style={{ backgroundColor: "black" }} />
              </TransitionSeries.Sequence>,
            );
          }
          const t = tl.transitionFrames[i];
          if (i < shots.length - 1 && t > 0) {
            items.push(
              <TransitionSeries.Transition
                key={`${shot.id}-next`}
                presentation={presentationFor(shot.next)}
                timing={timingFor(t)}
              />,
            );
          }
          return items;
        })}
      </TransitionSeries>

      {chapters.length ? <ChapterBlack fades={chapters} /> : null}
      {ep.endFadeVideo ? <EndBlack endFade={endFade} /> : null}

      {bedRuns(ep, tl).map((run) => {
        const len = run.to - run.from;
        const inF = rampIn(run);
        const outF = rampOut(run);
        // a bed that starts a new chapter (after a fadeout) rises slowly out of the silence
        const prevNext = run.first > 0 ? shots[run.first - 1].next : null;
        const soundInF =
          prevNext?.type === "fadeout" && prevNext.soundIn
            ? Math.round(prevNext.soundIn * fps)
            : 0;
        return (
          <Sequence
            key={`bed-${run.first}`}
            from={run.from}
            durationInFrames={len}
            name={`bed ${run.file.split("/").pop()}`}
            layout="none"
          >
            <Audio
              src={staticFile(run.file)}
              loop
              volume={(f) => {
                const abs = run.from + f;
                const ramp = Math.min(1, f / inF, (len - f) / outF);
                const rise = soundInF ? clamp01(f / soundInF) ** 2 : 1;
                return (
                  clamp01(ramp) *
                  rise *
                  bedGainAt(run, abs) *
                  ep.bedTrim *
                  endFade(abs) *
                  chapterGain(run.last, abs)
                );
              }}
            />
          </Sequence>
        );
      })}

      {shots.flatMap((shot, i) =>
        shot.sfx.map((s, j) => {
          const from = tl.starts[i] + Math.round(s.at * fps);
          if (from >= contentEnd) return null;
          return (
            <Sequence
              key={`${shot.id}-sfx-${j}`}
              from={from}
              name={`sfx ${s.file.split("/").pop()}`}
              layout="none"
            >
              <Audio
                src={staticFile(s.file)}
                volume={(f) =>
                  s.gain * endFade(from + f) * chapterGain(i, from + f)
                }
              />
            </Sequence>
          );
        }),
      )}
    </AbsoluteFill>
  );
};
