import type {
  TransitionPresentation,
  TransitionPresentationComponentProps,
} from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { linearTiming } from "@remotion/transitions";
import React from "react";
import { AbsoluteFill } from "remotion";
import type { Transition } from "./schema";

type NoProps = Record<string, never>;

// Dip to black: the old shot fades out over the first half, the new one in over the second.
// No black background of its own: TransitionSeries keeps a shot wrapped in its exit presentation for
// the shot's whole length, so an opaque layer here covered the PREVIOUS shot during a fade into this
// one (15 -> 16 went black, 2 Dec). The episode root is already black, which is what shows through.
const FadeBlack: React.FC<TransitionPresentationComponentProps<NoProps>> = ({
  children,
  presentationDirection,
  presentationProgress: p,
}) => {
  const opacity =
    presentationDirection === "exiting"
      ? Math.max(0, 1 - 2 * p)
      : Math.max(0, 2 * p - 1);
  return <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>;
};

// Ep 1's slide (frames at 0:43.0): the next shot rises from the bottom as a card rotated ~3 deg
// (top edge higher on the right) and straightens as it lands; near-constant speed easing only at
// the end; thin dark top edge; the old shot stays put and darkens as it is covered.
const CardSlide: React.FC<TransitionPresentationComponentProps<NoProps>> = ({
  children,
  presentationDirection,
  presentationProgress: p,
}) => {
  const rest = 1 - p; // 1 at the start, 0 when the card has landed
  if (presentationDirection === "exiting") {
    return (
      <AbsoluteFill style={{ filter: `brightness(${1 - 0.45 * p})` }}>
        {children}
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill
      style={{
        transform: `translateY(${100 * Math.pow(rest, 1.7)}%) rotate(${-0.05 * rest}rad)`,
        transformOrigin: "50% 50%",
        borderTop: rest > 0 ? "4px solid rgb(18,18,18)" : undefined,
        overflow: "hidden",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

// Whip pan: both shots streak sideways with a heavy horizontal motion blur; the new shot takes over at
// the midpoint. Reads as a fast camera turn (ep 3: from the peafowl to the leopard).
const Whip: React.FC<TransitionPresentationComponentProps<NoProps>> = ({
  children,
  presentationDirection,
  presentationProgress: p,
}) => {
  const exiting = presentationDirection === "exiting";
  const shift = exiting ? 35 * p : -35 * (1 - p);
  const blur = 22 * (exiting ? p : 1 - p);
  const opacity = exiting ? (p < 0.5 ? 1 : 0) : p >= 0.5 ? 1 : 0;
  return (
    <AbsoluteFill
      style={{
        transform: `translateX(${shift}%) scaleX(${1 + 0.15 * (exiting ? p : 1 - p)})`,
        filter: `blur(${blur}px)`,
        opacity,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

const whip = (): TransitionPresentation<NoProps> => ({
  component: Whip,
  props: {},
});

const fadeBlack = (): TransitionPresentation<NoProps> => ({
  component: FadeBlack,
  props: {},
});
const cardSlide = (): TransitionPresentation<NoProps> => ({
  component: CardSlide,
  props: {},
});

export const presentationFor = (t: Transition) => {
  switch (t.type) {
    case "fadeblack":
      return fadeBlack();
    case "slide":
      return cardSlide();
    case "whip":
      return whip();
    default:
      // fade() has its own (optional) props; none are used here
      return fade() as unknown as TransitionPresentation<NoProps>;
  }
};

export const timingFor = (frames: number) =>
  linearTiming({ durationInFrames: frames });
