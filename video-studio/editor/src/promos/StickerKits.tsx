/**
 * Artist-led sticker kits — concept promo (Threads + sticker-kits landing).
 * 1080x1920, 30 fps, cut on the beat of "Warm It Up Remix V2" (≈99.4 BPM, beat 0 at 0.07 s).
 *
 * Shot recipes borrowed from video-shotcraft (adapted, re-skinned to the sticker-concept look):
 *   A–C  one continuous table shot; headlines use paper-title-card's letterpress word-in,
 *        the print rises with spotlight-hero-card's rise/reseat arc, one champagne outline
 *        sweep is the film's only light effect (Q4)
 *   D    panel-grid-moves A (comic-panel-split): the same kit in three compositions
 *   E    logo-shrink-wordmark-lockup, turned into a vertical lockup
 *
 * Media: public/sticker-kits -> video-studio/promos/sticker-kits (music + Freesound CC0 SFX,
 * credits in sfx/FREESOUND-CREDITS.md). Fonts: Cardo (brand/fonts), Poppins (system).
 */
import React from "react";
import {
  AbsoluteFill,
  Composition,
  Easing,
  Img,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Audio } from "@remotion/media";
import { z } from "zod";

// ---------------------------------------------------------------- tokens
const W = 1080;
const H = 1920;
const FPS = 30;
const NAVY = "#131B33";
const NAVY_2 = "#1A2442";
const CREAM = "#F6ECD8";
const CREAM_DIM = "rgba(246,236,216,0.62)";
const GOLD = "#E9AA3E";
const SALMON = "#F09A7E";
const SALMON_2 = "#F4AE92";
const CORAL = "#E0644C";
const CORAL_DARK = "#C9503B";
const INK = "#26283D";
const SERIF = "Cardo, Georgia, serif";
const SANS = "Poppins, 'Helvetica Neue', Arial, sans-serif";

// beat grid from librosa (tempo 99.38, first beat 0.070 s)
const beat = (n: number) => Math.round((0.07 + n * 0.60374) * FPS);

const T = {
  sheetIn: beat(8), // 147
  placeStart: beat(16), // headline "You finish the scene"
  lands: [beat(18), beat(20), beat(22), beat(24)],
  sweep: beat(25),
  panels: beat(30),
  outro: beat(38),
};
const DURATION = T.outro + 186;

// ---------------------------------------------------------------- fonts
const fontHandle = typeof document !== "undefined" ? delayRender("Cardo") : null;
if (typeof document !== "undefined" && fontHandle !== null) {
  const faces = [
    new FontFace("Cardo", `url(${staticFile("brand/fonts/Cardo-Regular.ttf")})`, {
      style: "normal",
    }),
    new FontFace("Cardo", `url(${staticFile("brand/fonts/Cardo-Italic.ttf")})`, {
      style: "italic",
    }),
  ];
  Promise.all(faces.map((f) => f.load()))
    .then((loaded) => {
      loaded.forEach((f) => document.fonts.add(f));
      return document.fonts.load(`600 40px Poppins`);
    })
    .then(() => continueRender(fontHandle))
    .catch(() => continueRender(fontHandle));
}

// ---------------------------------------------------------------- helpers
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = (b: [number, number, number, number]) => Easing.bezier(...b);
const OUT = ease([0.2, 0.75, 0.3, 1]);
const INOUT = ease([0.45, 0, 0.2, 1]);
const OVERSHOOT = ease([0.2, 1.25, 0.3, 1]);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// ---------------------------------------------------------------- stickers
type StickerId = "moon" | "house" | "tree" | "cloud";
const STICKER_SIZE: Record<StickerId, number> = { moon: 150, house: 190, tree: 220, cloud: 180 };

const StickerArt: React.FC<{ id: StickerId }> = ({ id }) => {
  switch (id) {
    case "moon":
      return (
        <path
          d="M62 8 A44 44 0 1 0 92 86 A36 36 0 1 1 62 8 Z"
          fill="#F7E6BF"
          transform="translate(4 4)"
        />
      );
    case "house":
      return (
        <g>
          <rect x="22" y="52" width="56" height="40" fill={CORAL} />
          <polygon points="14,56 50,18 86,56" fill={INK} />
          <rect x="62" y="22" width="10" height="20" fill={INK} />
          <rect x="30" y="62" width="14" height="13" fill="#FBE3B0" />
          <rect x="54" y="68" width="14" height="24" fill={INK} />
        </g>
      );
    case "tree":
      return (
        <g>
          <rect x="46" y="58" width="8" height="38" rx="3" fill="#7A4B3A" />
          <circle cx="50" cy="38" r="30" fill="#F2A4A4" />
          <circle cx="31" cy="50" r="17" fill="#EE8F94" />
          <circle cx="69" cy="50" r="17" fill="#EE8F94" />
          <path
            d="M50 38 m-14 0 a14 14 0 1 1 14 14 a9 9 0 1 1 -9 -9 a4 4 0 1 1 4 4"
            fill="none"
            stroke="#D96E7A"
            strokeWidth="3"
            strokeLinecap="round"
          />
        </g>
      );
    case "cloud":
      return (
        <g>
          <ellipse cx="50" cy="60" rx="40" ry="16" fill="#FFF6E6" />
          <circle cx="36" cy="50" r="16" fill="#FFF6E6" />
          <circle cx="58" cy="44" r="20" fill="#FFF6E6" />
        </g>
      );
  }
};

/** A die-cut sticker: art + white kiss-cut border + shadow that grows with lift (0..1). */
const Sticker: React.FC<{ id: StickerId; size: number; lift?: number; uid: string }> = ({
  id,
  size,
  lift = 0,
  uid,
}) => {
  const f = `sk-${uid}`;
  return (
    <svg
      width={size}
      height={size}
      viewBox="-8 -8 116 116"
      style={{
        overflow: "visible",
        filter: `drop-shadow(${-4 - 14 * lift}px ${4 + 22 * lift}px ${4 + 18 * lift}px rgba(8,10,24,${0.32 + 0.14 * lift}))`,
      }}
    >
      <defs>
        <filter id={f} x="-20%" y="-20%" width="140%" height="140%">
          <feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d" />
          <feFlood floodColor="#FFFDF7" />
          <feComposite in2="d" operator="in" result="border" />
          <feMerge>
            <feMergeNode in="border" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <g filter={`url(#${f})`}>
        <StickerArt id={id} />
      </g>
    </svg>
  );
};

/** The empty die-cut spot a sticker leaves on its backing sheet. */
const StickerGhost: React.FC<{ id: StickerId; size: number; uid: string }> = ({ id, size, uid }) => {
  const f = `gh-${uid}`;
  return (
    <svg width={size} height={size} viewBox="-8 -8 116 116" style={{ overflow: "visible" }}>
      <defs>
        <filter id={f} x="-20%" y="-20%" width="140%" height="140%">
          <feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d" />
          <feFlood floodColor="#FFFFFF" floodOpacity="0.55" />
          <feComposite in2="d" operator="in" />
        </filter>
      </defs>
      <g filter={`url(#${f})`}>
        <StickerArt id={id} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- the print
const PRINT_W = 600;
const PRINT_H = 760;
const MAT = 26;

type Placement = { id: StickerId; x: number; y: number; rot: number; s?: number };
/** Slots in print coordinates (sticker centre). Variant 0 is the one placed on camera. */
const VARIANTS: Placement[][] = [
  [
    { id: "moon", x: 160, y: 170, rot: -8 },
    { id: "house", x: 245, y: 475, rot: 0 },
    { id: "tree", x: 445, y: 445, rot: 3 },
    { id: "cloud", x: 420, y: 250, rot: 0 },
  ],
  [
    { id: "moon", x: 440, y: 150, rot: 12, s: 1.05 },
    { id: "house", x: 170, y: 470, rot: -4, s: 1.0 },
    { id: "tree", x: 385, y: 420, rot: 0, s: 1.15 },
    { id: "cloud", x: 170, y: 250, rot: 0, s: 0.8 },
  ],
  [
    { id: "moon", x: 300, y: 130, rot: 0, s: 0.75 },
    { id: "house", x: 440, y: 490, rot: 2, s: 0.8 },
    { id: "tree", x: 190, y: 400, rot: -3, s: 1.3 },
    { id: "cloud", x: 360, y: 280, rot: 0, s: 1.15 },
  ],
];

const PrintBase: React.FC = () => (
  <div
    style={{
      width: PRINT_W,
      height: PRINT_H,
      background: "#FBF2E2",
      padding: MAT,
      boxSizing: "border-box",
      position: "relative",
    }}
  >
    <svg width={PRINT_W - 2 * MAT} height={PRINT_H - 2 * MAT} viewBox="0 0 548 708">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={SALMON} />
          <stop offset="1" stopColor={SALMON_2} />
        </linearGradient>
      </defs>
      <rect width="548" height="708" fill="url(#sky)" />
      <ellipse cx="274" cy="760" rx="420" ry="290" fill={CORAL} />
      <ellipse cx="274" cy="790" rx="330" ry="250" fill={CORAL_DARK} opacity="0.55" />
    </svg>
  </div>
);

/** A finished print (used in the panel split). */
const FinishedPrint: React.FC<{ variant: number; uid: string }> = ({ variant, uid }) => (
  <div style={{ position: "relative", width: PRINT_W, height: PRINT_H }}>
    <PrintBase />
    {VARIANTS[variant].map((p, i) => {
      const size = STICKER_SIZE[p.id] * (p.s ?? 1);
      return (
        <div
          key={p.id}
          style={{
            position: "absolute",
            left: p.x - size / 2,
            top: p.y - size / 2,
            transform: `rotate(${p.rot}deg)`,
          }}
        >
          <Sticker id={p.id} size={size} uid={`${uid}-${i}`} />
        </div>
      );
    })}
  </div>
);

// ---------------------------------------------------------------- headline (paper-title-card word press)
type Word = { t: string; accent?: boolean; br?: boolean };
const Headline: React.FC<{
  words: Word[];
  from: number;
  to: number;
  y: number;
  size?: number;
  sub?: string;
}> = ({ words, from, to, y, size = 104, sub }) => {
  const frame = useCurrentFrame();
  if (frame < from || frame >= to) return null;
  const f = frame - from;
  const out = interpolate(frame, [to - 8, to], [1, 0], clamp);
  const outBlur = (1 - out) * 6;
  const underline = interpolate(f, [8 + words.length * 4, 26 + words.length * 4], [0, 1], {
    ...clamp,
    easing: ease([0.3, 0, 0.2, 1]),
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: y,
        textAlign: "center",
        opacity: out,
        filter: `blur(${outBlur}px)`,
        transform: `translateY(${(1 - out) * -18}px)`,
      }}
    >
      <div
        style={{
          fontFamily: SERIF,
          fontSize: size,
          lineHeight: 1.08,
          color: CREAM,
          letterSpacing: "-0.01em",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          columnGap: "0.24em",
        }}
      >
        {words.map((w, i) => {
          const d = 4 + i * 4;
          const t = interpolate(f, [d, d + 9], [0, 1], { ...clamp, easing: OUT });
          return (
            <React.Fragment key={i}>
              <span
                style={{
                  display: "inline-block",
                  opacity: t,
                  transform: `scale(${1.28 - 0.28 * t})`,
                  filter: `blur(${(1 - t) * 7}px)`,
                  fontStyle: w.accent ? "italic" : "normal",
                  color: w.accent ? GOLD : undefined,
                }}
              >
                {w.t}
              </span>
              {w.br && <span style={{ flexBasis: "100%", height: 0 }} />}
            </React.Fragment>
          );
        })}
      </div>
      <div
        style={{
          width: 160,
          height: 5,
          borderRadius: 3,
          background: GOLD,
          margin: "30px auto 0",
          transform: `scaleX(${underline})`,
        }}
      />
      {sub && (
        <div
          style={{
            marginTop: 26,
            fontFamily: SANS,
            fontWeight: 500,
            fontSize: 30,
            letterSpacing: "0.16em",
            textTransform: "uppercase",
            color: CREAM_DIM,
            opacity: interpolate(f, [14, 26], [0, 1], clamp),
          }}
        >
          {sub}
        </div>
      )}
    </div>
  );
};

// ---------------------------------------------------------------- shots A–C: the table
const PRINT_X = (W - PRINT_W) / 2; // 240
const PRINT_Y = 600;
const SHEET = { x: 90, y: 1420, w: 900, h: 400 };
/** Where each sticker sits on the backing sheet (screen coords, centre). */
const ON_SHEET: Record<StickerId, { x: number; y: number; rot: number }> = {
  moon: { x: 200, y: 1540, rot: -6 },
  cloud: { x: 420, y: 1700, rot: 4 },
  house: { x: 630, y: 1550, rot: 2 },
  tree: { x: 840, y: 1660, rot: -3 },
};
const PLACE_ORDER: StickerId[] = ["moon", "house", "tree", "cloud"];
const PEEL = 8;
const FLY = 16;

const TableScene: React.FC = () => {
  const frame = useCurrentFrame();

  // print: rise with overshoot (spotlight-hero-card arc), then rest
  const rise = interpolate(frame, [0, 16], [0, 1], { ...clamp, easing: OVERSHOOT });
  const printY = PRINT_Y + (1 - rise) * 260;
  const settle = interpolate(frame, [12, 30], [1, 0], { ...clamp, easing: INOUT });
  // gentle push-in through the whole table scene (camera breathes, never drifts at the end)
  const cam = interpolate(frame, [0, T.panels], [1.0, 1.045], { ...clamp, easing: INOUT });

  // sheet slides up on beat 8
  const sheetT = interpolate(frame, [T.sheetIn, T.sheetIn + 18], [0, 1], {
    ...clamp,
    easing: ease([0.2, 1.1, 0.3, 1]),
  });
  const sheetDY = (1 - sheetT) * 560;

  // the single light effect: champagne outline sweep around the finished print
  const sweep = interpolate(frame, [T.sweep, T.sweep + 26], [0, 1], { ...clamp, easing: INOUT });
  const sweepOpacity = interpolate(frame, [T.sweep, T.sweep + 4, T.sweep + 22, T.sweep + 34], [0, 1, 1, 0], clamp);
  const perim = 2 * (PRINT_W + PRINT_H);

  // warm pool behind the print, slow breath
  const pool = 0.5 + 0.04 * Math.sin(frame / 22);
  const out = interpolate(frame, [T.panels - 3, T.panels], [1, 0], clamp);

  return (
    <AbsoluteFill style={{ background: NAVY, opacity: out }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(620px 760px at 50% 52%, rgba(233,170,62,${0.18 * pool}), transparent 70%)`,
        }}
      />
      <AbsoluteFill style={{ transform: `scale(${cam})`, transformOrigin: "50% 58%" }}>
        {/* print */}
        <div
          style={{
            position: "absolute",
            left: PRINT_X,
            top: printY,
            transform: `rotate(${-1.2 * settle}deg)`,
            boxShadow: `-18px 34px ${50 + 30 * settle}px rgba(5,8,20,0.55)`,
          }}
        >
          <PrintBase />
        </div>
        {sweepOpacity > 0 && (
          <svg
            width={PRINT_W + 24}
            height={PRINT_H + 24}
            style={{ position: "absolute", left: PRINT_X - 12, top: PRINT_Y - 12, opacity: sweepOpacity }}
          >
            <rect
              x="4"
              y="4"
              width={PRINT_W + 16}
              height={PRINT_H + 16}
              fill="none"
              stroke="#F3D9A0"
              strokeWidth="5"
              strokeDasharray={`${perim * 0.18} ${perim}`}
              strokeDashoffset={-perim * sweep}
              style={{ filter: "drop-shadow(0 0 10px rgba(243,217,160,0.9))" }}
            />
          </svg>
        )}

        {/* backing sheet */}
        <div
          style={{
            position: "absolute",
            left: SHEET.x,
            top: SHEET.y + sheetDY,
            width: SHEET.w,
            height: SHEET.h,
            borderRadius: 22,
            background: "linear-gradient(160deg, #DCE3EE, #C9D2E0)",
            boxShadow: "-12px 26px 46px rgba(5,8,20,0.5)",
            transform: `rotate(${-1.5 + (1 - sheetT) * 4}deg)`,
          }}
        />

        {/* stickers: on the sheet → peel → fly → land in their slot */}
        {PLACE_ORDER.map((id, i) => {
          const land = T.lands[i];
          const start = land - PEEL - FLY;
          const size = STICKER_SIZE[id];
          const src = ON_SHEET[id];
          const slot = VARIANTS[0].find((p) => p.id === id)!;
          const dst = { x: PRINT_X + slot.x, y: PRINT_Y + slot.y, rot: slot.rot };

          const peel = interpolate(frame, [start, start + PEEL], [0, 1], { ...clamp, easing: OUT });
          const fly = interpolate(frame, [start + PEEL, land], [0, 1], { ...clamp, easing: INOUT });
          const down = interpolate(frame, [land - 3, land + 2], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
          const press = interpolate(frame, [land, land + 3, land + 9], [1, 0.965, 1], clamp);
          const lift = peel * (1 - down);

          const sx = src.x;
          const sy = src.y + sheetDY;
          const x = lerp(sx, dst.x, fly);
          const y = lerp(sy, dst.y, fly) - Math.sin(Math.PI * fly) * 140 - lift * 18;
          const rot = lerp(src.rot, dst.rot, fly) + Math.sin(Math.PI * fly) * -10 + peel * (1 - fly) * -6;
          const scale = (1 + 0.08 * lift) * press;
          return (
            <React.Fragment key={id}>
              {frame >= start && (
                <div style={{ position: "absolute", left: sx - size / 2, top: sy - size / 2, transform: `rotate(${src.rot}deg)` }}>
                  <StickerGhost id={id} size={size} uid={`g${i}`} />
                </div>
              )}
              <div
                style={{
                  position: "absolute",
                  left: x - size / 2,
                  top: y - size / 2,
                  transform: `rotate(${rot}deg) scale(${scale})`,
                  zIndex: 5,
                }}
              >
                <Sticker id={id} size={size} lift={lift} uid={`t${i}`} />
              </div>
            </React.Fragment>
          );
        })}
        {/* a few spare stickers so the sheet reads as a full kit */}
        {[
          { x: 330, y: 1500, s: 0.42 },
          { x: 180, y: 1740, s: 0.36 },
          { x: 640, y: 1745, s: 0.4 },
        ].map((st, i) => (
          <div
            key={i}
            style={{ position: "absolute", left: st.x - 50, top: st.y + sheetDY - 50, transform: `scale(${st.s})` }}
          >
            <svg width={100} height={100} viewBox="0 0 100 100">
              <polygon
                points="50,6 61,38 95,38 67,58 78,92 50,71 22,92 33,58 5,38 39,38"
                fill={GOLD}
                stroke="#FFFDF7"
                strokeWidth="9"
                strokeLinejoin="round"
                paintOrder="stroke"
              />
            </svg>
          </div>
        ))}
      </AbsoluteFill>

      {/* headlines */}
      <Headline
        from={0}
        to={T.sheetIn}
        y={200}
        words={[{ t: "This" }, { t: "print", br: true }, { t: "isn’t" }, { t: "finished.", accent: true }]}
      />
      <Headline
        from={T.sheetIn}
        to={T.placeStart}
        y={170}
        size={96}
        words={[{ t: "The" }, { t: "artist" }, { t: "drew" }, { t: "the", br: true }, { t: "rest" }, { t: "as" }, { t: "stickers.", accent: true }]}
      />
      <Headline
        from={T.placeStart}
        to={T.panels}
        y={200}
        words={[{ t: "You", accent: true }, { t: "finish", br: true }, { t: "the" }, { t: "scene." }]}
      />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- shot D: comic panel split
const SEAMS: [number, number][] = [
  [560, 790],
  [1130, 1360],
];
const PANELS = [
  { clip: `polygon(0 0, ${W}px 0, ${W}px ${SEAMS[0][1]}px, 0 ${SEAMS[0][0]}px)`, cx: 720, cy: 360, rot: 4, box: { x: 56, y: 150, r: -2.5 }, text: "Same kit.", bg: NAVY },
  { clip: `polygon(0 ${SEAMS[0][0]}px, ${W}px ${SEAMS[0][1]}px, ${W}px ${SEAMS[1][1]}px, 0 ${SEAMS[1][0]}px)`, cx: 360, cy: 960, rot: -4, box: { x: 610, y: 830, r: 2 }, text: "Same stickers.", bg: NAVY_2 },
  { clip: `polygon(0 ${SEAMS[1][0]}px, ${W}px ${SEAMS[1][1]}px, ${W}px ${H}px, 0 ${H}px)`, cx: 720, cy: 1600, rot: 3, box: { x: 56, y: 1420, r: -2 }, text: "Never the same picture.", bg: NAVY },
];

const PanelSplit: React.FC = () => {
  const frame = useCurrentFrame(); // local, 0 at T.panels
  const len = T.outro - T.panels;
  const out = interpolate(frame, [len - 4, len], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: "#0B1024", opacity: out }}>
      {PANELS.map((p, i) => {
        const at = Math.round(i * 18.11); // one panel per beat
        if (frame < at) return null;
        const f = frame - at;
        const pop = interpolate(f, [0, 5], [1.07, 1], { ...clamp, easing: OUT });
        const flash = interpolate(f, [0, 6], [0.55, 0], clamp);
        const push = interpolate(frame, [at, len], [0.62, 0.66], clamp);
        const boxT = interpolate(f, [5, 12], [0, 1], { ...clamp, easing: OVERSHOOT });
        return (
          <AbsoluteFill key={i} style={{ clipPath: p.clip, background: p.bg }}>
            <AbsoluteFill style={{ transform: `scale(${pop})`, transformOrigin: `${p.cx}px ${p.cy}px` }}>
              <AbsoluteFill
                style={{ background: `radial-gradient(420px 420px at ${p.cx}px ${p.cy}px, rgba(233,170,62,0.16), transparent 70%)` }}
              />
              <div
                style={{
                  position: "absolute",
                  left: p.cx - PRINT_W / 2,
                  top: p.cy - PRINT_H / 2,
                  transform: `rotate(${p.rot}deg) scale(${push})`,
                  boxShadow: "-14px 26px 40px rgba(5,8,20,0.5)",
                }}
              >
                <FinishedPrint variant={i} uid={`p${i}`} />
              </div>
              <div
                style={{
                  position: "absolute",
                  left: p.box.x,
                  top: p.box.y,
                  maxWidth: 420,
                  padding: "18px 26px 20px",
                  background: CREAM,
                  border: `4px solid ${INK}`,
                  boxShadow: `7px 7px 0 ${INK}`,
                  fontFamily: SERIF,
                  fontSize: 58,
                  lineHeight: 1.05,
                  color: INK,
                  transform: `rotate(${p.box.r}deg) scale(${boxT})`,
                  transformOrigin: "0 0",
                  fontStyle: i === 2 ? "italic" : "normal",
                }}
              >
                {p.text}
              </div>
            </AbsoluteFill>
            <AbsoluteFill style={{ background: "#FFF8EA", opacity: flash }} />
          </AbsoluteFill>
        );
      })}
      {/* seams: ink edge + cream paper core, drawn top-down on the panel's beat */}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {SEAMS.map(([l, r], i) => {
          const at = Math.round((i + 1) * 18.11);
          const draw = interpolate(frame, [at - 1, at + 2], [0, 1], clamp);
          if (draw <= 0) return null;
          const x2 = W * draw;
          const y2 = l + (r - l) * draw;
          return (
            <g key={i}>
              <line x1={0} y1={l} x2={x2} y2={y2} stroke={INK} strokeWidth={18} />
              <line x1={0} y1={l} x2={x2} y2={y2} stroke={CREAM} strokeWidth={8} />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- shot E: lockup
const Lockup: React.FC<{ cta: string }> = ({ cta }) => {
  const frame = useCurrentFrame();
  const L = 132;
  const t = frame / L;
  const collapse = interpolate(t, [0.02, 0.28], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const brake = t > 0.26 && t < 0.37 ? Math.sin((Math.PI * (t - 0.26)) / 0.11) * 0.06 : 0;
  const scale = lerp(3.4, 1, collapse) + brake;
  const markOpacity = interpolate(t, [0.02, 0.14], [0, 1], clamp);
  const rise = interpolate(t, [0.34, 0.47], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const markY = 700 - 110 * rise;

  const pre = "artist-led";
  const word = "sticker kits";
  const preT = interpolate(t, [0.42, 0.52], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const tagT = interpolate(t, [0.76, 0.88], [0, 1], clamp);
  const ctaT = interpolate(t, [0.9, 1.0], [0, 1], clamp);

  return (
    <AbsoluteFill style={{ background: NAVY }}>
      <AbsoluteFill
        style={{ background: "radial-gradient(700px 700px at 50% 45%, rgba(233,170,62,0.10), transparent 70%)" }}
      />
      <Img
        src={staticFile("brand/printfeed/logo/mark.svg")}
        style={{
          position: "absolute",
          width: 240,
          height: 240,
          left: W / 2 - 120,
          top: markY - 120,
          opacity: markOpacity,
          transform: `scale(${scale})`,
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 850,
          width: W,
          textAlign: "center",
          fontFamily: SANS,
          fontWeight: 500,
          fontSize: 54,
          letterSpacing: "0.04em",
          color: CREAM,
          opacity: preT,
          transform: `translateY(${(1 - preT) * 14}px)`,
        }}
      >
        {pre}
      </div>
      <div
        style={{
          position: "absolute",
          top: 920,
          width: W,
          textAlign: "center",
          fontFamily: SERIF,
          fontSize: 150,
          color: GOLD,
          whiteSpace: "pre",
        }}
      >
        {word.split("").map((ch, i) => {
          const s = 0.48 + i * (0.24 / word.length);
          const k = interpolate(t, [s, s + 0.1], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          return (
            <span key={i} style={{ display: "inline-block", opacity: k, transform: `translateY(${(1 - k) * 22}px)` }}>
              {ch}
            </span>
          );
        })}
      </div>
      <div
        style={{
          position: "absolute",
          top: 1150,
          width: W,
          textAlign: "center",
          fontFamily: SANS,
          fontSize: 50,
          color: CREAM_DIM,
          opacity: tagT,
        }}
      >
        a product by <span style={{ color: CREAM, fontWeight: 600 }}>PrintFeed</span>
      </div>
      {cta && (
        <div
          style={{
            position: "absolute",
            top: 1560,
            width: W,
            textAlign: "center",
            fontFamily: SANS,
            fontWeight: 600,
            fontSize: 40,
            letterSpacing: "0.02em",
            color: NAVY,
            opacity: ctaT,
          }}
        >
          <span style={{ background: GOLD, padding: "16px 36px", borderRadius: 999 }}>{cta}</span>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sound
const SFX = {
  peel: "sticker-kits/sfx/fs-848519.mp3",
  tap: "sticker-kits/sfx/fs-632474.mp3",
  slide: "sticker-kits/sfx/fs-730078.mp3",
};
const cue = (at: number, src: string, volume: number, key: string) => (
  <Sequence key={key} from={at} durationInFrames={40} layout="none">
    <Audio src={staticFile(src)} volume={volume} />
  </Sequence>
);

const Soundtrack: React.FC<{ bgm: boolean }> = ({ bgm }) => {
  const cues: React.ReactNode[] = [];
  cues.push(cue(T.sheetIn - 2, SFX.slide, 0.9, "sheet"));
  T.lands.forEach((land, i) => {
    cues.push(cue(land - PEEL - FLY, SFX.peel, [0.75, 0.68, 0.62, 0.56][i], `peel${i}`));
    cues.push(cue(land - 1, SFX.tap, 1.0, `tap${i}`));
  });
  [0, 1, 2].forEach((i) => cues.push(cue(T.panels + Math.round(i * 18.11) - 1, SFX.tap, 1.0 - i * 0.12, `panel${i}`)));
  cues.push(cue(T.outro, SFX.slide, 0.7, "outro"));
  return (
    <>
      {bgm && (
        <Audio
          src={staticFile("sticker-kits/music.mp3")}
          volume={(f) =>
            0.6 * interpolate(f, [0, 4, DURATION - 45, DURATION - 1], [0, 1, 1, 0], clamp)
          }
        />
      )}
      {cues}
    </>
  );
};

// ---------------------------------------------------------------- composition
export const stickerKitsSchema = z.object({
  bgm: z.boolean(),
  cta: z.string(),
});

const StickerKitsFilm: React.FC<z.infer<typeof stickerKitsSchema>> = ({ bgm, cta }) => (
  <AbsoluteFill style={{ background: NAVY }}>
    <Sequence durationInFrames={T.panels}>
      <TableScene />
    </Sequence>
    <Sequence from={T.panels} durationInFrames={T.outro - T.panels}>
      <PanelSplit />
    </Sequence>
    <Sequence from={T.outro}>
      <Lockup cta={cta} />
    </Sequence>
    <Soundtrack bgm={bgm} />
  </AbsoluteFill>
);

export const StickerKits: React.FC = () => (
  <Composition
    id="StickerKits"
    component={StickerKitsFilm}
    durationInFrames={DURATION}
    fps={FPS}
    width={W}
    height={H}
    schema={stickerKitsSchema}
    defaultProps={{ bgm: true, cta: "" }}
  />
);
