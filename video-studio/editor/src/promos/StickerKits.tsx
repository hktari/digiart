/**
 * Sticker scene kits — artist pitch videos (Threads + kits landing), three angles:
 *   StickerKitsCreate  "Your world, as a product": you draw → we make the kit → fans build it → your name on the box
 *   StickerKitsPaid    "Paid on every copy": every copy pays you 15% → the deal → fans build your world
 *   StickerKitsTime    "A creative way for your audience to spend time with your art": a second in the feed →
 *                      an evening building your world, piece by piece
 * Offer wording follows the artist pitch deck (draft terms: 15% of net + 10% via own link,
 * non-exclusive kit licence, name on the box, artist approves the proof).
 *
 * 1080x1920, 30 fps, cut on the beat of "Warm It Up Remix V2" (≈99.4 BPM, beat 0 at 0.07 s).
 * Shot grammar adapted from video-shotcraft cards: paper-title-card (headline word press),
 * spotlight-hero-card (rise/reseat arc, single outline sweep), stroke-segment-build (scene draws
 * itself), logo-shrink-wordmark-lockup (end card).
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
const CREAM = "#F6ECD8";
const CREAM_DIM = "rgba(246,236,216,0.62)";
const GOLD = "#E9AA3E";
const SALMON = "#F09A7E";
const SALMON_2 = "#F4AE92";
const CORAL = "#E0644C";
const CORAL_DARK = "#C9503B";
const INK = "#26283D";
const PAPER = "#FBF2E2";
const SERIF = "Cardo, Georgia, serif";
const SANS = "Poppins, 'Helvetica Neue', Arial, sans-serif";

// beat grid from librosa (tempo 99.38, first beat 0.070 s)
const BEAT = 0.60374 * FPS; // ≈18.1 frames
const beat = (n: number) => Math.round((0.07 + n * 0.60374) * FPS);
const LOCKUP_LEN = 186;

// ---------------------------------------------------------------- fonts
const fontHandle = typeof document !== "undefined" ? delayRender("Cardo") : null;
if (typeof document !== "undefined" && fontHandle !== null) {
  const faces = [
    new FontFace("Cardo", `url(${staticFile("brand/fonts/Cardo-Regular.ttf")})`, { style: "normal" }),
    new FontFace("Cardo", `url(${staticFile("brand/fonts/Cardo-Italic.ttf")})`, { style: "italic" }),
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

// ---------------------------------------------------------------- sound
const SFX = {
  peel: "sticker-kits/sfx/fs-848519.mp3",
  tap: "sticker-kits/sfx/fs-632474.mp3",
  slide: "sticker-kits/sfx/fs-730078.mp3",
};
/** A one-shot sound effect at `at` frames into the current sequence. */
const Cue: React.FC<{ at: number; src: string; volume: number }> = ({ at, src, volume }) => (
  <Sequence from={Math.max(0, at)} durationInFrames={40} layout="none">
    <Audio src={staticFile(src)} volume={volume} />
  </Sequence>
);

// ---------------------------------------------------------------- stickers
type StickerId = "moon" | "house" | "tree" | "cloud";
const STICKER_SIZE: Record<StickerId, number> = { moon: 150, house: 190, tree: 220, cloud: 180 };

const StickerArt: React.FC<{ id: StickerId }> = ({ id }) => {
  switch (id) {
    case "moon":
      return <path d="M62 8 A44 44 0 1 0 92 86 A36 36 0 1 1 62 8 Z" fill="#F7E6BF" transform="translate(4 4)" />;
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
const Sticker: React.FC<{ id: StickerId; size: number; lift?: number; uid: string }> = ({ id, size, lift = 0, uid }) => {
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

// ---------------------------------------------------------------- the print (the "stage")
const PRINT_W = 600;
const PRINT_H = 760;
const MAT = 26;

type Placement = { id: StickerId; x: number; y: number; rot: number; s?: number };
const SLOTS: Placement[] = [
  { id: "moon", x: 160, y: 170, rot: -8 },
  { id: "house", x: 245, y: 475, rot: 0 },
  { id: "tree", x: 445, y: 445, rot: 3 },
  { id: "cloud", x: 420, y: 250, rot: 0 },
];

/** The empty stage. `ink` (0..1) draws its outlines, `fill` (0..1) paints it in. */
const PrintBase: React.FC<{ ink?: number; fill?: number }> = ({ ink = 1, fill = 1 }) => {
  const dash = (t: number) => ({ pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - t });
  return (
    <div style={{ width: PRINT_W, height: PRINT_H, background: PAPER, padding: MAT, boxSizing: "border-box" }}>
      <svg width={PRINT_W - 2 * MAT} height={PRINT_H - 2 * MAT} viewBox="0 0 548 708" style={{ overflow: "hidden" }}>
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={SALMON} />
            <stop offset="1" stopColor={SALMON_2} />
          </linearGradient>
        </defs>
        <g opacity={fill}>
          <rect width="548" height="708" fill="url(#sky)" />
          <ellipse cx="274" cy="760" rx="420" ry="290" fill={CORAL} />
          <ellipse cx="274" cy="790" rx="330" ry="250" fill={CORAL_DARK} opacity="0.55" />
        </g>
        {ink < 1 || fill < 1 ? (
          <g fill="none" stroke={INK} strokeWidth="4" strokeLinecap="round" opacity={1 - fill * 0.85}>
            <rect x="2" y="2" width="544" height="704" {...dash(ink)} />
            <path d="M-146 760 A420 290 0 0 1 694 760" {...dash(Math.min(1, ink * 1.4))} />
            <path d="M-56 790 A330 250 0 0 1 604 790" {...dash(Math.max(0, ink * 1.6 - 0.6))} />
          </g>
        ) : null}
      </svg>
    </div>
  );
};

/** The finished picture: stage + stickers in their slots (used for box art and copies). */
const FinishedPrint: React.FC<{ uid: string }> = ({ uid }) => (
  <div style={{ position: "relative", width: PRINT_W, height: PRINT_H }}>
    <PrintBase />
    {SLOTS.map((p, i) => {
      const size = STICKER_SIZE[p.id];
      return (
        <div key={p.id} style={{ position: "absolute", left: p.x - size / 2, top: p.y - size / 2, transform: `rotate(${p.rot}deg)` }}>
          <Sticker id={p.id} size={size} uid={`${uid}-${i}`} />
        </div>
      );
    })}
  </div>
);

// ---------------------------------------------------------------- headline (paper-title-card word press)
type Word = { t: string; accent?: boolean; br?: boolean };
type HeadlineSpec = { from: number; to: number; words: Word[]; sub?: string; y?: number; size?: number };
/** "word word *accent* / next line" → Word[] (`/` breaks the line, `*x*` marks the accent word). */
const w = (s: string): Word[] => {
  const out: Word[] = [];
  s.split(" ").forEach((tok) => {
    if (tok === "/") {
      if (out.length) out[out.length - 1].br = true;
      return;
    }
    const accent = tok.startsWith("*");
    out.push({ t: tok.replace(/\*/g, ""), accent });
  });
  return out;
};

const Headline: React.FC<HeadlineSpec> = ({ words, from, to, y = 200, size = 104, sub }) => {
  const frame = useCurrentFrame();
  if (frame < from || frame >= to) return null;
  const f = frame - from;
  const out = interpolate(frame, [to - 8, to], [1, 0], clamp);
  const underline = interpolate(f, [8 + words.length * 4, 26 + words.length * 4], [0, 1], {
    ...clamp,
    easing: ease([0.3, 0, 0.2, 1]),
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 50,
        right: 50,
        top: y,
        textAlign: "center",
        opacity: out,
        filter: `blur(${(1 - out) * 6}px)`,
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
        {words.map((wd, i) => {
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
                  fontStyle: wd.accent ? "italic" : "normal",
                  color: wd.accent ? GOLD : undefined,
                }}
              >
                {wd.t}
              </span>
              {wd.br && <span style={{ flexBasis: "100%", height: 0 }} />}
            </React.Fragment>
          );
        })}
      </div>
      <div style={{ width: 160, height: 5, borderRadius: 3, background: GOLD, margin: "30px auto 0", transform: `scaleX(${underline})` }} />
      {sub && (
        <div
          style={{
            marginTop: 26,
            fontFamily: SANS,
            fontWeight: 500,
            fontSize: 30,
            letterSpacing: "0.14em",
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

const Backdrop: React.FC = () => {
  const frame = useCurrentFrame();
  const pool = 0.5 + 0.04 * Math.sin(frame / 22);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(620px 760px at 50% 52%, rgba(233,170,62,${0.18 * pool}), transparent 70%), ${NAVY}`,
      }}
    />
  );
};

const FinePrint: React.FC<{ text: string; from?: number }> = ({ text, from = 0 }) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute",
        bottom: 90,
        width: W,
        textAlign: "center",
        fontFamily: SANS,
        fontSize: 28,
        color: "rgba(246,236,216,0.5)",
        opacity: interpolate(frame, [from, from + 12], [0, 1], clamp),
      }}
    >
      {text}
    </div>
  );
};

// ---------------------------------------------------------------- the table: stage, sheet, stickers
const PRINT_X = (W - PRINT_W) / 2; // 240
const PRINT_Y = 600;
const SHEET = { x: 90, y: 1420, w: 900, h: 400 };
const ON_SHEET: Record<StickerId, { x: number; y: number; rot: number }> = {
  moon: { x: 200, y: 1540, rot: -6 },
  cloud: { x: 420, y: 1700, rot: 4 },
  house: { x: 630, y: 1550, rot: 2 },
  tree: { x: 840, y: 1660, rot: -3 },
};
const ORDER: StickerId[] = ["moon", "house", "tree", "cloud"];
const PEEL = 8;
const MOVE = 24; // peel + flight + touch-down

type Loc = "P" | "S"; // on the print / on the sheet
type Move = { to: Loc; start: number };

type TableProps = {
  len: number;
  /** the stage draws itself (frames 0–40) and its stickers ink in, sitting on the print */
  drawOn?: boolean;
  /** sheet slides up (frame); omit = no sheet */
  sheetIn?: number;
  /** stickers move print → sheet, starting here, one every 9 frames */
  liftOff?: number;
  /** frames where each sticker lands back on the print (in ORDER) */
  lands?: number[];
  sweepAt?: number;
  /** "APPROVED" proof stamp [in, out] */
  stamp?: [number, number];
  headlines: HeadlineSpec[];
  /** print is already in place (continues from the previous shot): no rise */
  still?: boolean;
};

const TableScene: React.FC<TableProps> = ({ len, drawOn, sheetIn, liftOff, lands, sweepAt, stamp, headlines, still }) => {
  const frame = useCurrentFrame();

  const rise = still ? 1 : interpolate(frame, [0, 16], [0, 1], { ...clamp, easing: OVERSHOOT });
  const printY = PRINT_Y + (1 - rise) * 260;
  const settle = still ? 0 : interpolate(frame, [12, 30], [1, 0], { ...clamp, easing: INOUT });
  const cam = interpolate(frame, [0, len], [1.0, 1.045], { ...clamp, easing: INOUT });
  const ink = drawOn ? interpolate(frame, [4, 30], [0, 1], { ...clamp, easing: INOUT }) : 1;
  const fill = drawOn ? interpolate(frame, [24, 40], [0, 1], clamp) : 1;

  const sheetT = sheetIn === undefined ? 0 : interpolate(frame, [sheetIn, sheetIn + 18], [0, 1], { ...clamp, easing: ease([0.2, 1.1, 0.3, 1]) });
  const sheetDY = (1 - sheetT) * 560;

  const perim = 2 * (PRINT_W + PRINT_H);
  const sweep = sweepAt === undefined ? 0 : interpolate(frame, [sweepAt, sweepAt + 26], [0, 1], { ...clamp, easing: INOUT });
  const sweepOpacity = sweepAt === undefined ? 0 : interpolate(frame, [sweepAt, sweepAt + 4, sweepAt + 22, sweepAt + 34], [0, 1, 1, 0], clamp);
  const out = interpolate(frame, [len - 3, len], [1, 0], clamp);

  const movesFor = (i: number): { initial: Loc; moves: Move[] } => {
    const moves: Move[] = [];
    let initial: Loc = drawOn ? "P" : "S";
    if (liftOff !== undefined) {
      initial = "P";
      moves.push({ to: "S", start: liftOff + i * 9 });
    }
    if (lands) moves.push({ to: "P", start: lands[i] - MOVE });
    return { initial, moves };
  };

  const posOf = (id: StickerId, loc: Loc) => {
    if (loc === "P") {
      const s = SLOTS.find((p) => p.id === id)!;
      return { x: PRINT_X + s.x, y: printY + s.y, rot: s.rot };
    }
    const s = ON_SHEET[id];
    return { x: s.x, y: s.y + sheetDY, rot: s.rot };
  };

  const cues: React.ReactNode[] = [];
  if (sheetIn !== undefined) cues.push(<Cue key="sheet" at={sheetIn - 2} src={SFX.slide} volume={0.9} />);
  if (stamp) cues.push(<Cue key="stamp" at={stamp[0] + 3} src={SFX.tap} volume={1} />);

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Backdrop />
      <AbsoluteFill style={{ transform: `scale(${cam})`, transformOrigin: "50% 58%" }}>
        <div
          style={{
            position: "absolute",
            left: PRINT_X,
            top: printY,
            transform: `rotate(${-1.2 * settle}deg)`,
            boxShadow: `-18px 34px ${50 + 30 * settle}px rgba(5,8,20,0.55)`,
          }}
        >
          <PrintBase ink={ink} fill={fill} />
        </div>
        {sweepOpacity > 0 && (
          <svg width={PRINT_W + 24} height={PRINT_H + 24} style={{ position: "absolute", left: PRINT_X - 12, top: PRINT_Y - 12, opacity: sweepOpacity }}>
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

        {sheetIn !== undefined && (
          <>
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
            {ORDER.map((id, i) => {
              const s = ON_SHEET[id];
              const size = STICKER_SIZE[id];
              return (
                <div key={id} style={{ position: "absolute", left: s.x - size / 2, top: s.y + sheetDY - size / 2, transform: `rotate(${s.rot}deg)` }}>
                  <StickerGhost id={id} size={size} uid={`g${i}`} />
                </div>
              );
            })}
            {[
              { x: 330, y: 1500, s: 0.42 },
              { x: 180, y: 1740, s: 0.36 },
              { x: 640, y: 1745, s: 0.4 },
            ].map((st, i) => (
              <div key={i} style={{ position: "absolute", left: st.x - 50, top: st.y + sheetDY - 50, transform: `scale(${st.s})` }}>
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
          </>
        )}

        {ORDER.map((id, i) => {
          const size = STICKER_SIZE[id];
          const { initial, moves } = movesFor(i);
          let cur = initial;
          let x = 0;
          let y = 0;
          let rot = 0;
          let lift = 0;
          let press = 1;
          let placed = false;
          let lastLand = -999;
          moves.forEach((m, ml) => {
            cues.push(<Cue key={`p${i}-${ml}`} at={m.start} src={SFX.peel} volume={0.75 - i * 0.06} />);
            cues.push(<Cue key={`t${i}-${ml}`} at={m.start + MOVE - 1} src={SFX.tap} volume={m.to === "P" ? 1 : 0.7} />);
          });
          for (const m of moves) {
            if (frame < m.start) break;
            if (frame < m.start + MOVE) {
              const a = posOf(id, cur);
              const b = posOf(id, m.to);
              const peel = interpolate(frame, [m.start, m.start + PEEL], [0, 1], { ...clamp, easing: OUT });
              const fly = interpolate(frame, [m.start + PEEL, m.start + MOVE], [0, 1], { ...clamp, easing: INOUT });
              const down = interpolate(frame, [m.start + MOVE - 3, m.start + MOVE + 2], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
              lift = peel * (1 - down);
              x = lerp(a.x, b.x, fly);
              y = lerp(a.y, b.y, fly) - Math.sin(Math.PI * fly) * 140 - lift * 18;
              rot = lerp(a.rot, b.rot, fly) + Math.sin(Math.PI * fly) * -10 + peel * (1 - fly) * -6;
              placed = true;
              break;
            }
            cur = m.to;
            lastLand = m.start + MOVE;
          }
          if (!placed) {
            const p = posOf(id, cur);
            x = p.x;
            y = p.y;
            rot = p.rot;
            press = interpolate(frame, [lastLand, lastLand + 3, lastLand + 9], [1, 0.965, 1], clamp);
          }
          // a sheet-bound sticker is hidden until the sheet arrives; an inked one draws in
          const hidden = cur === "S" && !placed && sheetT <= 0;
          const reveal = drawOn ? interpolate(frame, [30 + i * 6, 44 + i * 6], [0, 1], clamp) : 1;
          if (hidden) return null;
          return (
            <div
              key={id}
              style={{
                position: "absolute",
                left: x - size / 2,
                top: y - size / 2,
                transform: `rotate(${rot}deg) scale(${(1 + 0.08 * lift) * press * (0.85 + 0.15 * reveal)})`,
                opacity: reveal,
                zIndex: 5,
              }}
            >
              <Sticker id={id} size={size} lift={lift} uid={`t${i}`} />
            </div>
          );
        })}

        {stamp && <ProofStamp at={stamp[0]} until={stamp[1]} />}
      </AbsoluteFill>
      {headlines.map((h, i) => (
        <Headline key={i} {...h} />
      ))}
      {cues}
    </AbsoluteFill>
  );
};

const ProofStamp: React.FC<{ at: number; until: number }> = ({ at, until }) => {
  const frame = useCurrentFrame();
  if (frame < at || frame >= until) return null;
  const slam = interpolate(frame, [at, at + 6], [0, 1], { ...clamp, easing: OVERSHOOT });
  const out = interpolate(frame, [until - 8, until], [1, 0], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: PRINT_X + PRINT_W / 2 - 230,
        top: PRINT_Y + 300,
        width: 460,
        padding: "18px 0",
        textAlign: "center",
        border: `9px solid ${INK}`,
        borderRadius: 18,
        color: INK,
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: 72,
        letterSpacing: "0.12em",
        background: "rgba(251,242,226,0.82)",
        transform: `rotate(-11deg) scale(${lerp(1.8, 1, slam)})`,
        opacity: Math.min(slam * 1.5, 1) * out,
        zIndex: 9,
      }}
    >
      APPROVED
    </div>
  );
};

// ---------------------------------------------------------------- the kit box: your name on it
const BoxScene: React.FC<{ len: number; headline: HeadlineSpec; name: string }> = ({ len, headline, name }) => {
  const frame = useCurrentFrame();
  const rise = interpolate(frame, [0, 16], [0, 1], { ...clamp, easing: OVERSHOOT });
  const settle = interpolate(frame, [10, 28], [1, 0], { ...clamp, easing: INOUT });
  const typeStart = 22;
  const chars = Math.floor(interpolate(frame, [typeStart, typeStart + name.length * 2.2], [0, name.length], clamp));
  const caret = frame > typeStart && Math.floor(frame / 8) % 2 === 0;
  const out = interpolate(frame, [len - 3, len], [1, 0], clamp);
  const BOX_W = 620;
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Backdrop />
      <div
        style={{
          position: "absolute",
          left: (W - BOX_W) / 2,
          top: 540 + (1 - rise) * 300,
          width: BOX_W,
          background: PAPER,
          borderRadius: 10,
          boxShadow: `-20px 38px ${60 + 30 * settle}px rgba(5,8,20,0.6)`,
          transform: `rotate(${2 * settle - 0.6}deg)`,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            background: INK,
            color: CREAM,
            fontFamily: SANS,
            fontWeight: 600,
            fontSize: 24,
            letterSpacing: "0.2em",
            textAlign: "center",
            padding: "20px 0",
          }}
        >
          STICKER SCENE KIT
        </div>
        <div style={{ display: "flex", justifyContent: "center", padding: "26px 0 0" }}>
          <div style={{ width: PRINT_W * 0.86, height: PRINT_H * 0.86 }}>
            <div style={{ transform: "scale(0.86)", transformOrigin: "0 0" }}>
              <FinishedPrint uid="box" />
            </div>
          </div>
        </div>
        <div style={{ textAlign: "center", padding: "18px 0 30px" }}>
          <div style={{ fontFamily: SANS, fontSize: 28, letterSpacing: "0.16em", color: "#7A6F63", textTransform: "uppercase" }}>
            a world by
          </div>
          <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 76, color: INK, height: 90, lineHeight: "90px" }}>
            {name.slice(0, chars)}
            <span style={{ opacity: caret ? 1 : 0, color: CORAL }}>|</span>
          </div>
        </div>
      </div>
      <Headline {...headline} />
      <Cue at={0} src={SFX.slide} volume={0.8} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- copies: every copy pays you
const CopiesScene: React.FC<{ len: number; headlines: HeadlineSpec[]; payAt: number; fine?: string }> = ({ len, headlines, payAt, fine }) => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [len - 3, len], [1, 0], clamp);
  const S = 0.27;
  const cw = PRINT_W * S;
  const ch = PRINT_H * S;
  const gap = 40;
  const gridW = 3 * cw + 2 * gap;
  const x0 = (W - gridW) / 2;
  const y0 = 700;
  // centre first, then the ring, one per half beat
  const order = [4, 1, 5, 7, 3, 0, 2, 8, 6];
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Backdrop />
      {order.map((cell, k) => {
        const at = k === 0 ? 0 : Math.round(BEAT + (k - 1) * (BEAT / 2));
        if (frame < at) return null;
        const t = interpolate(frame, [at, at + 10], [0, 1], { ...clamp, easing: OVERSHOOT });
        const col = cell % 3;
        const row = Math.floor(cell / 3);
        const x = x0 + col * (cw + gap);
        const y = y0 + row * (ch + gap);
        const chipAt = payAt + k * 4;
        const chip = interpolate(frame, [chipAt, chipAt + 8, chipAt + 30, chipAt + 40], [0, 1, 1, 0], clamp);
        const chipY = interpolate(frame, [chipAt, chipAt + 40], [10, -36], clamp);
        return (
          <div key={cell} style={{ position: "absolute", left: x, top: y, width: cw, height: ch }}>
            <div
              style={{
                transform: `scale(${S * (0.6 + 0.4 * t)})`,
                transformOrigin: "50% 50%",
                width: PRINT_W,
                height: PRINT_H,
                marginLeft: -(PRINT_W - cw) / 2,
                marginTop: -(PRINT_H - ch) / 2,
                opacity: t,
                boxShadow: "-30px 50px 60px rgba(5,8,20,0.55)",
              }}
            >
              <FinishedPrint uid={`c${cell}`} />
            </div>
            {chip > 0 && (
              <div
                style={{
                  position: "absolute",
                  right: -22,
                  top: -18 + chipY,
                  background: GOLD,
                  color: INK,
                  fontFamily: SANS,
                  fontWeight: 700,
                  fontSize: 30,
                  borderRadius: 999,
                  padding: "6px 16px",
                  opacity: chip,
                  transform: `scale(${0.7 + 0.3 * chip})`,
                }}
              >
                +15%
              </div>
            )}
          </div>
        );
      })}
      {headlines.map((h, i) => (
        <Headline key={i} {...h} />
      ))}
      {fine && <FinePrint text={fine} from={payAt} />}
      {order.map((_, k) => (
        <Cue key={k} at={k === 0 ? 0 : Math.round(BEAT + (k - 1) * (BEAT / 2)) - 1} src={SFX.tap} volume={k === 0 ? 0.9 : Math.max(0.35, 0.8 - k * 0.06)} />
      ))}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- the deal: checklist
const TermsScene: React.FC<{ len: number; title: HeadlineSpec; items: string[]; fine?: string }> = ({ len, title, items, fine }) => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [len - 3, len], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Backdrop />
      <Headline {...title} />
      {items.map((it, i) => {
        const at = beat(1 + i * 2) - beat(0);
        const t = interpolate(frame, [at, at + 10], [0, 1], { ...clamp, easing: OUT });
        const tick = interpolate(frame, [at + 4, at + 14], [0, 1], { ...clamp, easing: INOUT });
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 130,
              top: 640 + i * 170,
              display: "flex",
              alignItems: "center",
              gap: 36,
              opacity: t,
              transform: `translateX(${(1 - t) * 40}px)`,
            }}
          >
            <svg width={76} height={76} viewBox="0 0 76 76" style={{ flex: "none" }}>
              <circle cx="38" cy="38" r="36" fill={GOLD} />
              <path
                d="M22 39 L33 50 L55 27"
                fill="none"
                stroke={INK}
                strokeWidth="7"
                strokeLinecap="round"
                strokeLinejoin="round"
                pathLength={1}
                strokeDasharray={1}
                strokeDashoffset={1 - tick}
              />
            </svg>
            <div style={{ fontFamily: SERIF, fontSize: 70, color: CREAM, lineHeight: 1.05 }}>{it}</div>
          </div>
        );
      })}
      {fine && <FinePrint text={fine} from={beat(1) - beat(0)} />}
      {items.map((_, i) => (
        <Cue key={i} at={beat(1 + i * 2) - beat(0) + 3} src={SFX.tap} volume={0.9 - i * 0.08} />
      ))}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end card
const Lockup: React.FC<{ kicker: string; title: string; cta: string; titleSize?: number }> = ({ kicker, title, cta, titleSize = 116 }) => {
  const frame = useCurrentFrame();
  const t = frame / 132;
  const collapse = interpolate(t, [0.02, 0.28], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const brake = t > 0.26 && t < 0.37 ? Math.sin((Math.PI * (t - 0.26)) / 0.11) * 0.06 : 0;
  const scale = lerp(3.4, 1, collapse) + brake;
  const markOpacity = interpolate(t, [0.02, 0.14], [0, 1], clamp);
  const rise = interpolate(t, [0.34, 0.47], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const markY = 640 - 220 * rise;
  const kickT = interpolate(t, [0.42, 0.52], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const brandT = interpolate(t, [0.78, 0.9], [0, 1], clamp);
  const ctaT = interpolate(t, [0.88, 1.0], [0, 1], { ...clamp, easing: OUT });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(700px 700px at 50% 42%, rgba(233,170,62,0.10), transparent 70%), ${NAVY}` }} />
      <Img
        src={staticFile("brand/printfeed/logo/mark.svg")}
        style={{ position: "absolute", width: 200, height: 200, left: W / 2 - 100, top: markY - 100, opacity: markOpacity, transform: `scale(${scale})` }}
      />
      <div
        style={{
          position: "absolute",
          top: 580,
          width: W,
          textAlign: "center",
          fontFamily: SANS,
          fontWeight: 500,
          fontSize: 40,
          letterSpacing: "0.16em",
          textTransform: "uppercase",
          color: CREAM_DIM,
          opacity: kickT,
        }}
      >
        {kicker}
      </div>
      <Headline from={Math.round(0.48 * 132)} to={10_000} y={650} size={titleSize} words={w(title)} />
      <div
        style={{
          position: "absolute",
          top: 1160,
          width: W,
          textAlign: "center",
          fontFamily: SANS,
          fontSize: 44,
          color: CREAM_DIM,
          opacity: brandT,
        }}
      >
        <span style={{ color: CREAM, fontWeight: 600 }}>PrintFeed</span> · sticker scene kits
      </div>
      {cta && (
        <div
          style={{
            position: "absolute",
            top: 1420,
            width: W,
            textAlign: "center",
            fontFamily: SANS,
            fontWeight: 600,
            fontSize: 44,
            color: NAVY,
            opacity: ctaT,
            transform: `translateY(${(1 - ctaT) * 20}px)`,
          }}
        >
          <span style={{ background: GOLD, padding: "20px 44px", borderRadius: 999 }}>{cta}</span>
        </div>
      )}
      <Cue at={0} src={SFX.slide} volume={0.7} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- music + composition shell
export const pitchSchema = z.object({
  bgm: z.boolean(),
  cta: z.string(),
  name: z.string(),
});
type PitchProps = z.infer<typeof pitchSchema>;

const Film: React.FC<{ bgm: boolean; duration: number; children: React.ReactNode }> = ({ bgm, duration, children }) => (
  <AbsoluteFill style={{ background: NAVY }}>
    {children}
    {bgm && (
      <Audio
        src={staticFile("sticker-kits/music.mp3")}
        volume={(f) => 0.6 * interpolate(f, [0, 4, duration - 45, duration - 1], [0, 1, 1, 0], clamp)}
      />
    )}
  </AbsoluteFill>
);

/** Scenes are laid end to end; each starts on a beat. */
type Scene = { beats: number; render: (len: number) => React.ReactNode };
const layout = (scenes: Scene[]) => {
  let b = 0;
  const placed = scenes.map((s) => {
    const from = beat(b) - beat(0);
    b += s.beats;
    const to = beat(b) - beat(0);
    return { from, len: to - from, render: s.render };
  });
  const lockupFrom = beat(b) - beat(0);
  return { placed, lockupFrom, duration: lockupFrom + LOCKUP_LEN };
};
/** frames from the start of a scene to its n-th beat */
const bt = (n: number) => beat(n) - beat(0);

const Pitch: React.FC<{ props: PitchProps; scenes: Scene[]; kicker: string; title: string; titleSize?: number }> = ({
  props,
  scenes,
  kicker,
  title,
  titleSize,
}) => {
  const { placed, lockupFrom, duration } = layout(scenes);
  return (
    <Film bgm={props.bgm} duration={duration}>
      {placed.map((s, i) => (
        <Sequence key={i} from={s.from} durationInFrames={s.len}>
          {s.render(s.len)}
        </Sequence>
      ))}
      <Sequence from={lockupFrom}>
        <Lockup kicker={kicker} title={title} cta={props.cta} titleSize={titleSize} />
      </Sequence>
    </Film>
  );
};

// ---------------------------------------------------------------- the feed: a second of attention
/** A fast feed scroll that brakes on the artist's piece, landing exactly where the table's print sits. */
const FeedScene: React.FC<{ len: number; headline: HeadlineSpec }> = ({ len, headline }) => {
  const frame = useCurrentFrame();
  const STEP = 820;
  const TARGET = 6;
  const STOP = 72;
  const travel = (f: number) => STEP * 5.5 * (1 - interpolate(f, [0, STOP], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const offset = travel(frame);
  const speed = travel(frame) - travel(frame + 1);
  const blur = Math.min(10, speed * 0.12);
  const out = interpolate(frame, [len - 3, len], [1, 0], clamp);
  const tones = ["#2A3A63", "#3B2F4F", "#24434A", "#4A3A30", "#2F3550", "#3E2A3A"];
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <Backdrop />
      <AbsoluteFill
        style={{
          maskImage: "linear-gradient(to bottom, transparent 430px, black 600px)",
          WebkitMaskImage: "linear-gradient(to bottom, transparent 430px, black 600px)",
          filter: `blur(${blur}px)`,
        }}
      >
        {Array.from({ length: TARGET + 3 }, (_, k) => {
          const y = PRINT_Y + (k - TARGET) * STEP + offset;
          if (y > H + 50 || y + PRINT_H < -50) return null;
          const style: React.CSSProperties = { position: "absolute", left: PRINT_X, top: y, width: PRINT_W, height: PRINT_H };
          if (k === TARGET)
            return (
              <div key={k} style={{ ...style, boxShadow: "-18px 34px 50px rgba(5,8,20,0.55)" }}>
                <FinishedPrint uid="feed" />
              </div>
            );
          const tone = tones[k % tones.length];
          return (
            <div key={k} style={{ ...style, background: "#1B2442", borderRadius: 22, padding: 26, boxSizing: "border-box" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 22 }}>
                <div style={{ width: 54, height: 54, borderRadius: 27, background: tone }} />
                <div style={{ width: 200, height: 18, borderRadius: 9, background: "#2C365A" }} />
              </div>
              <div style={{ height: 480, borderRadius: 14, background: `linear-gradient(150deg, ${tone}, #151C36)` }} />
              <div style={{ width: 420, height: 18, borderRadius: 9, background: "#2C365A", marginTop: 28 }} />
              <div style={{ width: 300, height: 18, borderRadius: 9, background: "#2C365A", marginTop: 16 }} />
            </div>
          );
        })}
      </AbsoluteFill>
      <Headline {...headline} />
      <Cue at={0} src={SFX.slide} volume={0.7} />
      <Cue at={STOP - 16} src={SFX.tap} volume={0.8} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- angle A: your world, as a product
const createScenes = (p: PitchProps): Scene[] => [
  {
    beats: 30,
    render: (len) => (
      <TableScene
        len={len}
        drawOn
        sheetIn={bt(8)}
        liftOff={bt(9)}
        lands={[bt(18), bt(20), bt(22), bt(24)]}
        sweepAt={bt(25)}
        headlines={[
          { from: 0, to: bt(8), words: w("You draw / a *world.*") },
          { from: bt(8), to: bt(16), words: w("We turn it into / a sticker *kit.*"), sub: "a stage + hundreds of pieces" },
          { from: bt(16), to: len, words: w("Your fans build it, / piece by *piece.*") },
        ]}
      />
    ),
  },
  { beats: 9, render: (len) => <BoxScene len={len} name={p.name} headline={{ from: 0, to: len, words: w("Your *name* / on the box.") }} /> },
];

// ---------------------------------------------------------------- angle B: paid on every copy
const paidScenes = (): Scene[] => [
  {
    beats: 13,
    render: (len) => (
      <CopiesScene
        len={len}
        payAt={bt(6)}
        fine="Draft terms: 15% of net sales per kit, final terms agreed with our first artists"
        headlines={[
          { from: 0, to: bt(6), words: w("Every copy / of your *kit…*") },
          { from: bt(6), to: len, words: w("…pays you *15%.*"), sub: "+10% more through your own link" },
        ]}
      />
    ),
  },
  {
    beats: 10,
    render: (len) => (
      <TermsScene
        len={len}
        title={{ from: 0, to: len, y: 220, words: w("And it stays / *yours.*") }}
        items={["You keep your copyright", "Your name on the box", "You approve the proof", "We print, pack and ship"]}
      />
    ),
  },
  {
    beats: 12,
    render: (len) => (
      <TableScene
        len={len}
        sheetIn={0}
        lands={[bt(3), bt(5), bt(7), bt(9)]}
        sweepAt={bt(10)}
        headlines={[{ from: 0, to: len, words: w("Your world, / built by your *fans.*") }]}
      />
    ),
  },
];

// ---------------------------------------------------------------- angle C: time with your art
const timeScenes = (): Scene[] => [
  { beats: 8, render: (len) => <FeedScene len={len} headline={{ from: 0, to: len, words: w("Your fans see your art / for a *second.*"), size: 96 }} /> },
  {
    beats: 20,
    render: (len) => (
      <TableScene
        len={len}
        still
        sheetIn={0}
        liftOff={bt(1)}
        lands={[bt(8), bt(10), bt(12), bt(14)]}
        sweepAt={bt(15)}
        headlines={[
          { from: 0, to: bt(6), words: w("What if they spent / an *evening* with it?"), size: 96 },
          { from: bt(6), to: bt(16), words: w("Piece by piece, / inside your *world.*") },
          { from: bt(16), to: len, words: w("Not a glance. / An *evening.*") },
        ]}
      />
    ),
  },
];

// ---------------------------------------------------------------- compositions
const defaults: PitchProps = { bgm: true, cta: "DM @_bk_art29 on Threads", name: "Your Name" };
const dur = (scenes: Scene[]) => layout(scenes).duration;

const CreateFilm: React.FC<PitchProps> = (p) => (
  <Pitch props={p} scenes={createScenes(p)} kicker="For visual artists" title="Your world, / as a *product.*" />
);
const PaidFilm: React.FC<PitchProps> = (p) => (
  <Pitch props={p} scenes={paidScenes()} kicker="For visual artists" title="Credited. / Paid on every *copy.*" />
);
const TimeFilm: React.FC<PitchProps> = (p) => (
  <Pitch
    props={p}
    scenes={timeScenes()}
    kicker="For visual artists"
    title="A creative way / for your audience / to spend time / with your *art.*"
    titleSize={92}
  />
);

export const StickerKits: React.FC = () => (
  <>
    <Composition
      id="StickerKitsCreate"
      component={CreateFilm}
      durationInFrames={dur(createScenes(defaults))}
      fps={FPS}
      width={W}
      height={H}
      schema={pitchSchema}
      defaultProps={{ bgm: true, cta: "DM @_bk_art29 on Threads", name: "Your Name" }}
    />
    <Composition
      id="StickerKitsPaid"
      component={PaidFilm}
      durationInFrames={dur(paidScenes())}
      fps={FPS}
      width={W}
      height={H}
      schema={pitchSchema}
      defaultProps={{ bgm: true, cta: "DM @_bk_art29 on Threads", name: "Your Name" }}
    />
    <Composition
      id="StickerKitsTime"
      component={TimeFilm}
      durationInFrames={dur(timeScenes())}
      fps={FPS}
      width={W}
      height={H}
      schema={pitchSchema}
      defaultProps={{ bgm: true, cta: "DM @_bk_art29 on Threads", name: "Your Name" }}
    />
  </>
);
