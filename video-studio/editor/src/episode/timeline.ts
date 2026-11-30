import { ALL_FORMATS, Input, UrlSource } from "mediabunny";
import { CalculateMetadataFunction, staticFile } from "remotion";
import type { Episode, EpisodeProps, Timeline } from "./schema";

const durationCache = new Map<string, Promise<number>>();

const getDuration = (path: string): Promise<number> => {
  let d = durationCache.get(path);
  if (!d) {
    const input = new Input({
      formats: ALL_FORMATS,
      source: new UrlSource(staticFile(path), { getRetryDelay: () => null }),
    });
    d = input.computeDuration();
    durationCache.set(path, d);
  }
  return d;
};

export const buildTimeline = (ep: Episode, seconds: number[]): Timeline => {
  // Shots play at native speed: footage is never slowed down to fill time.
  const frames = seconds.map((s) => Math.floor(s * ep.fps));
  const transitionFrames = ep.shots.slice(0, -1).map((shot, i) => {
    if (shot.next.type === "cut") return 0;
    const f = Math.max(1, Math.round(shot.next.seconds * ep.fps));
    // a transition can't be longer than either shot it joins
    return Math.min(f, frames[i], frames[i + 1]);
  });
  const starts = [0];
  for (let i = 1; i < frames.length; i++) {
    starts.push(starts[i - 1] + frames[i - 1] - transitionFrames[i - 1]);
  }
  const shotsEnd = starts[starts.length - 1] + frames[frames.length - 1];
  const contentEnd =
    ep.endAt != null ? Math.min(shotsEnd, Math.round(ep.endAt * ep.fps)) : shotsEnd;
  const total = contentEnd + Math.round((ep.tailBlack ?? 0) * ep.fps);
  return { frames, starts, transitionFrames, contentEnd, total };
};

export const calculateEpisodeMetadata: CalculateMetadataFunction<
  EpisodeProps
> = async ({ props }) => {
  const seconds = await Promise.all(
    props.shots.map((s) => getDuration(s.video)),
  );
  const timeline = buildTimeline(props, seconds);
  return {
    durationInFrames: timeline.total,
    fps: props.fps,
    width: props.width,
    height: props.height,
    props: { ...props, timeline },
  };
};
