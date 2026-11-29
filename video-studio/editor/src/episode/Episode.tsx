import { Audio, Video } from "@remotion/media";
import { TransitionSeries } from "@remotion/transitions";
import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import type { EpisodeProps, Timeline } from "./schema";
import { presentationFor, timingFor } from "./transitions";

type BedRun = {
  file: string;
  first: number; // shot index
  last: number;
  from: number; // frame
  to: number;
};

// Consecutive shots with the same bed play as one continuous loop, so cuts don't dip the bed.
const bedRuns = (ep: EpisodeProps, tl: Timeline): BedRun[] => {
  const runs: BedRun[] = [];
  ep.shots.forEach((shot, i) => {
    const prev = runs[runs.length - 1];
    if (!shot.bed) return;
    if (prev && prev.file === shot.bed && prev.last === i - 1) {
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

export const EpisodeComp: React.FC<EpisodeProps> = (ep) => {
  const tl = ep.timeline;
  if (!tl) return null;
  const { fps, shots } = ep;
  const endFadeFrames = Math.max(1, Math.round(ep.endFade * fps));

  // master fade at the very end of the episode, on every audio layer
  const endFade = (abs: number) => clamp01((tl.total - abs) / endFadeFrames);

  // bed gain at an absolute frame: the gain of the shot on screen, crossfaded through transitions
  const bedGainAt = (run: BedRun, abs: number) => {
    for (let i = run.first; i <= run.last; i++) {
      const end = tl.starts[i] + tl.frames[i];
      if (abs < end) {
        const nextStart = i < run.last ? tl.starts[i + 1] : Infinity;
        if (abs >= nextStart) {
          const k = (abs - nextStart) / Math.max(1, end - nextStart);
          return shots[i].bedGain * (1 - k) + shots[i + 1].bedGain * k;
        }
        return shots[i].bedGain;
      }
    }
    return shots[run.last].bedGain;
  };

  const minRamp = Math.round(0.15 * fps);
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
            >
              <Video
                src={staticFile(shot.video)}
                muted
                objectFit="cover"
                style={{ width: "100%", height: "100%" }}
              />
            </TransitionSeries.Sequence>,
          ];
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

      {bedRuns(ep, tl).map((run) => {
        const len = run.to - run.from;
        const inF = rampIn(run);
        const outF = rampOut(run);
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
                return (
                  clamp01(ramp) *
                  bedGainAt(run, abs) *
                  ep.bedTrim *
                  endFade(abs)
                );
              }}
            />
          </Sequence>
        );
      })}

      {shots.flatMap((shot, i) =>
        shot.sfx.map((s, j) => {
          const from = tl.starts[i] + Math.round(s.at * fps);
          if (from >= tl.total) return null;
          return (
            <Sequence
              key={`${shot.id}-sfx-${j}`}
              from={from}
              name={`sfx ${s.file.split("/").pop()}`}
              layout="none"
            >
              <Audio
                src={staticFile(s.file)}
                volume={(f) => s.gain * endFade(from + f)}
              />
            </Sequence>
          );
        }),
      )}
    </AbsoluteFill>
  );
};
