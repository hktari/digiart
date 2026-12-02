import React from "react";
import {
  AbsoluteFill,
  interpolate,
  Sequence,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { Fx } from "./schema";

// A shooting star in the flat painterly style: a thin cream streak with a cool glow, the head leading,
// the tail fading behind it; it brightens fast, then fades as it travels.
const ShootingStar: React.FC<{ fx: Fx; frames: number }> = ({ fx, frames }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const p = Math.min(1, Math.max(0, frame / frames));
  const ease = 1 - (1 - p) ** 2; // fast start, slowing
  const [x0, y0] = [fx.from[0] * width, fx.from[1] * height];
  const [x1, y1] = [fx.to[0] * width, fx.to[1] * height];
  const hx = x0 + (x1 - x0) * ease;
  const hy = y0 + (y1 - y0) * ease;
  const tailLen = Math.min(0.45, ease); // tail grows to 45% of the path
  const tx = hx - (x1 - x0) * tailLen;
  const ty = hy - (y1 - y0) * tailLen;
  const opacity = interpolate(p, [0, 0.12, 0.6, 1], [0, 1, 0.8, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const w = width / 360; // ~3 px at 1080 wide
  const id = `ss-${fx.at}-${fx.from.join("-")}`;
  return (
    <AbsoluteFill style={{ opacity, pointerEvents: "none" }}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
        <defs>
          <linearGradient
            id={id}
            x1={tx}
            y1={ty}
            x2={hx}
            y2={hy}
            gradientUnits="userSpaceOnUse"
          >
            <stop offset="0" stopColor="#bfefff" stopOpacity="0" />
            <stop offset="0.7" stopColor="#dff6ff" stopOpacity="0.55" />
            <stop offset="1" stopColor="#fffbe8" stopOpacity="1" />
          </linearGradient>
          <filter
            id={`${id}-glow`}
            x="-50%"
            y="-50%"
            width="200%"
            height="200%"
          >
            <feGaussianBlur stdDeviation={w * 2.2} />
          </filter>
        </defs>
        <line
          x1={tx}
          y1={ty}
          x2={hx}
          y2={hy}
          stroke="#7fe3f0"
          strokeWidth={w * 3}
          strokeLinecap="round"
          opacity={0.45}
          filter={`url(#${id}-glow)`}
        />
        <line
          x1={tx}
          y1={ty}
          x2={hx}
          y2={hy}
          stroke={`url(#${id})`}
          strokeWidth={w}
          strokeLinecap="round"
        />
        <circle
          cx={hx}
          cy={hy}
          r={w * 2.4}
          fill="#bff4ff"
          opacity={0.6}
          filter={`url(#${id}-glow)`}
        />
        <circle cx={hx} cy={hy} r={w * 0.9} fill="#fffbe8" />
      </svg>
    </AbsoluteFill>
  );
};

export const ShotFx: React.FC<{ fx: Fx[]; fps: number }> = ({ fx, fps }) => (
  <>
    {fx.map((f, k) => {
      const frames = Math.max(1, Math.round(f.seconds * fps));
      return (
        <Sequence
          key={k}
          from={Math.round(f.at * fps)}
          durationInFrames={frames}
          name={`fx ${f.type}`}
          layout="none"
        >
          {f.type === "shootingStar" ? (
            <ShootingStar fx={f} frames={frames} />
          ) : null}
        </Sequence>
      );
    })}
  </>
);
