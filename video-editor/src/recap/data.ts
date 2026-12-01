import raw from "./recap.json";
import type { FontKey } from "./fonts";

export type Piece = { i: number; from_: number; dur: number; srcIn: number; srcOut: number; zoom: number };
export type Broll = { file: string; trim: number; from_: number; dur: number; push: number };
export type Fg = { from_: number; dur: number; file: string };
export type Txt = {
  text: string;
  font: FontKey;
  size: number;
  x: number;
  y: number;
  from_: number;
  to: number;
  fill: string;
  align: "left" | "center" | "right";
  enter: "blur" | "rise" | "slideL" | "slideR" | "tilt" | "zoomBlur" | "letters";
  exit: "blur";
  behind: boolean;
  opacity: number;
  tremble: boolean;
  shine: boolean;
  glow: string | null;
  strike: number | null;
  letters: boolean;
  tilt: number;
  drift: number;
  track: number;
};
export type Pill = { text: string; x: number; y: number; from_: number; to: number };
export type Sub = { words: { text: string; f: number }[]; from_: number; to: number };

export type Recap = {
  fps: number;
  total: number;
  voice: { file: string; wav: string; fg: string; pieces: Piece[] };
  broll: Broll[];
  fg: Fg[];
  texts: Txt[];
  pills: Pill[];
  viewfinder: { from_: number; to: number };
  gray: { from_: number; to: number };
  logo: { file: string; from_: number; to: number; width: number; y: number; aspect: number };
  subs: Sub[];
  transitions: { at: number; kind: "zoomblur" | "flash" }[];
  sfx: { file: string; from_: number; db: number; dur: number | null }[];
  music: { file: string; keys: { f: number; db: number }[] };
};

export const R = raw as unknown as Recap;
export const dbToGain = (db: number) => Math.pow(10, db / 20);
export const rnd = (seed: number) => {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

/** Pieza de voz activa en un fotograma (la última se sostiene hasta que entra el plano final). */
export const pieceAt = (f: number): Piece | undefined => {
  const p = R.voice.pieces.find((q) => f >= q.from_ && f < q.from_ + q.dur);
  if (p) return p;
  const last = R.voice.pieces[R.voice.pieces.length - 1];
  return f >= last.from_ ? last : undefined;
};

/** Transformación de la toma de voz en un fotograma (zoom alterno por pieza + deriva lenta). */
export const voiceTransform = (f: number) => {
  const p = pieceAt(f);
  if (!p) return { scale: 1, origin: "50% 35%" };
  const t = (f - p.from_) / Math.max(1, p.dur);
  return { scale: p.zoom * (1 + 0.025 * t), origin: "50% 32%" };
};
