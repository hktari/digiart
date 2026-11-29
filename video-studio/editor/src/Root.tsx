import { Composition } from "remotion";
import { EpisodeComp } from "./episode/Episode";
import { episodeSchema, type EpisodeProps } from "./episode/schema";
import { calculateEpisodeMetadata } from "./episode/timeline";
import { ep02 } from "./episodes/ep02";

// One <Composition> per episode. Width, height, fps and length come from the episode data and clips.
const episodes: { id: string; props: EpisodeProps }[] = [
  { id: "Ep02", props: ep02 },
];

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {episodes.map(({ id, props }) => (
        <Composition
          key={id}
          id={id}
          component={EpisodeComp}
          schema={episodeSchema}
          defaultProps={props}
          calculateMetadata={calculateEpisodeMetadata}
          durationInFrames={1}
          fps={props.fps}
          width={props.width}
          height={props.height}
        />
      ))}
    </>
  );
};
