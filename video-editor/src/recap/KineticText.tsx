import React from "react";
import { Easing, interpolate, Sequence, useCurrentFrame } from "remotion";
import { R, rnd, Txt } from "./data";
import { FILLS, fontCss } from "./fonts";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const outCubic = Easing.out(Easing.cubic);
const outBack = Easing.out(Easing.back(1.6));

/** Estilo de relleno: degradado recortado a la forma de las letras (o neón con resplandor). */
const fillStyle = (t: Txt): React.CSSProperties => ({
  backgroundImage: FILLS[t.fill] ?? FILLS.white,
  WebkitBackgroundClip: "text",
  backgroundClip: "text",
  color: "transparent",
  WebkitTextFillColor: "transparent",
});

const glowFilter = (t: Txt) =>
  t.glow === "pink"
    ? "drop-shadow(0 0 10px rgba(255,79,216,0.95)) drop-shadow(0 0 34px rgba(255,46,196,0.75)) drop-shadow(0 0 80px rgba(255,46,196,0.45))"
    : t.fill === "white" || t.font === "thin" || t.font === "medium"
      ? "drop-shadow(0 1px 2px rgba(0,0,0,0.55)) drop-shadow(0 3px 14px rgba(0,0,0,0.6))"
      : "drop-shadow(0 6px 22px rgba(0,0,0,0.30))";

/** Una letra con su propia entrada escalonada (modo "letters"). */
const Letter: React.FC<{ ch: string; i: number; local: number; t: Txt }> = ({ ch, i, local, t }) => {
  const d = local - i * 1.2;
  const p = interpolate(d, [0, 6], [0, 1], { ...clamp, easing: outCubic });
  return (
    <span
      style={{
        display: "inline-block",
        whiteSpace: "pre",
        opacity: interpolate(d, [0, 3], [0, 1], clamp),
        translate: `0px ${(1 - p) * 0.45 * t.size}px`,
        scale: String(1.3 - 0.3 * p),
        filter: p < 0.98 ? `blur(${(1 - p) * 10}px)` : undefined,
        ...fillStyle(t),
      }}
    >
      {ch}
    </span>
  );
};

const TextBody: React.FC<{ t: Txt; local: number; ghost?: number }> = ({ t, local, ghost }) => {
  if (t.letters && ghost === undefined) {
    return (
      <>
        {[...t.text].map((ch, i) => (
          <Letter key={i} ch={ch} i={i} local={local} t={t} />
        ))}
      </>
    );
  }
  return <span style={{ whiteSpace: "pre", ...fillStyle(t) }}>{t.text}</span>;
};

/** Reduce el tamaño si el texto no cabe con 40 px de margen (mide el ancho real con la fuente cargada). */
const measureCtx = typeof document !== "undefined" ? document.createElement("canvas").getContext("2d") : null;
const fitSize = (t: Txt) => {
  const css = fontCss(t.font);
  const font = `${css.fontStyle} ${css.fontWeight} ${t.size}px "${css.fontFamily}"`;
  if (!measureCtx || !document.fonts.check(font)) return t.size;
  measureCtx.font = font;
  const ls = parseFloat(String(t.track ? t.track : (css.letterSpacing ?? "0")).replace("em", "")) || 0;
  (measureCtx as unknown as { letterSpacing: string }).letterSpacing = `${ls * t.size}px`;
  const w = measureCtx.measureText(t.text).width * (t.font === "serifI" || t.font === "black" ? 1.06 : 1.02);
  const avail = t.align === "left" ? 1040 - t.x : t.align === "right" ? t.x - 40 : 1000;
  return w > avail ? (t.size * avail) / w : t.size;
};

const KineticItem: React.FC<{ t: Txt; idx: number }> = ({ t: t0, idx }) => {
  const local = useCurrentFrame();
  const t = { ...t0, size: fitSize(t0) };
  const dur = t.to - t.from_;
  const g = t.from_ + local;

  // ----- entrada (duraciones medidas en la referencia, estilo_recap.md §3)
  let tx = 0;
  let ty = 0;
  let sc = 1;
  let blur = 0;
  let rotX = 0;
  let rotY = 0;
  let skew = 0;
  let op = 1;
  let ghostDir: [number, number] | null = null;
  switch (t.enter) {
    case "blur": {
      const p = interpolate(local, [0, 5], [0, 1], { ...clamp, easing: outCubic });
      op = p;
      blur = (1 - p) * 10;
      sc = 1.06 - 0.06 * p;
      break;
    }
    case "rise": {
      const p = interpolate(local, [0, 6], [0, 1], { ...clamp, easing: outCubic });
      op = interpolate(local, [0, 3], [0, 1], clamp);
      ty = (1 - p) * 90;
      blur = (1 - p) * 6;
      rotX = t.tilt ? (1 - p) * t.tilt * 2.5 : 0;
      sc = 1 + (1 - p) * 0.08;
      if (local < 5) ghostDir = [0, 22];
      break;
    }
    case "slideL":
    case "slideR": {
      const s = t.enter === "slideL" ? -1 : 1;
      const p = interpolate(local, [0, 6], [0, 1], { ...clamp, easing: outCubic });
      op = interpolate(local, [0, 2], [0, 1], clamp);
      tx = s * (1 - p) * 320;
      skew = s * (1 - p) * 14;
      blur = (1 - p) * 4;
      if (local < 5) ghostDir = [s * 46, 0];
      break;
    }
    case "tilt": {
      const p = interpolate(local, [0, 4], [0, 1], { ...clamp, easing: outCubic });
      op = p;
      rotY = (1 - p) * (t.align === "right" ? -38 : 38);
      blur = (1 - p) * 6;
      break;
    }
    case "zoomBlur": {
      const p = interpolate(local, [0, 7], [0, 1], { ...clamp, easing: outCubic });
      op = interpolate(local, [0, 3], [0, 1], clamp);
      sc = 1.35 - 0.35 * p;
      blur = (1 - p) * 18;
      break;
    }
    case "letters":
      break;
  }

  // ----- vida: deriva continua (el texto nunca está quieto) + temblor
  sc *= 1 + t.drift * (local / Math.max(1, dur));
  if (t.tilt && t.enter !== "rise") rotX += 0;
  if (t.tremble) {
    const k = Math.floor(local / 2);
    tx += (rnd(k * 3.1 + idx) - 0.5) * 7;
    ty += (rnd(k * 7.7 + idx) - 0.5) * 5;
  }
  // ----- salida (4 fotogramas: desenfoque + escala + fundido)
  const out = interpolate(local, [dur - 4, dur], [0, 1], clamp);
  op *= 1 - out;
  blur += out * 12;
  sc *= 1 + out * 0.05;
  const tremRot = t.tremble ? (rnd(Math.floor(local / 2) * 5.3 + idx) - 0.5) * 1.2 : 0;

  const anchorX = t.align === "left" ? "0%" : t.align === "right" ? "-100%" : "-50%";
  const base: React.CSSProperties = {
    position: "absolute",
    left: t.x,
    top: t.y,
    ...fontCss(t.font),
    letterSpacing: t.track ? `${t.track}em` : fontCss(t.font).letterSpacing,
    fontSize: t.size,
    lineHeight: 1,
    whiteSpace: "pre",
    transform: `translate(${anchorX}, -50%) translate(${tx}px, ${ty}px) perspective(900px) rotateX(${rotX}deg) rotateY(${rotY}deg) rotate(${tremRot}deg) skewX(${skew}deg) scale(${sc})`,
    transformOrigin: t.align === "left" ? "0% 50%" : t.align === "right" ? "100% 50%" : "50% 50%",
  };

  // barrido de brillo (una pasada tras la entrada)
  const shineP = t.shine ? interpolate(local, [8, 26], [-0.3, 1.3], clamp) : -1;
  const strikeP = t.strike !== null ? interpolate(g, [t.strike, t.strike + 5], [0, 1], { ...clamp, easing: outCubic }) : 0;

  return (
    <>
      {ghostDir &&
        [1, 2, 3].map((k) => (
          <div
            key={k}
            style={{
              ...base,
              opacity: op * t.opacity * (0.38 - k * 0.1),
              transform: `${base.transform} translate(${ghostDir![0] * k}px, ${ghostDir![1] * k}px)`,
              filter: `blur(${4 + k * 3}px)`,
            }}
          >
            <TextBody t={t} local={local} ghost={k} />
          </div>
        ))}
      <div style={{ ...base, opacity: op * t.opacity, filter: [blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : "", glowFilter(t)].join(" ").trim() }}>
        <TextBody t={t} local={local} />
        {shineP > -0.3 && shineP < 1.3 && (
          <span
            style={{
              position: "absolute",
              inset: 0,
              whiteSpace: "pre",
              backgroundImage: `linear-gradient(105deg, rgba(255,255,255,0) ${shineP * 100 - 14}%, rgba(255,255,255,0.95) ${shineP * 100}%, rgba(255,255,255,0) ${shineP * 100 + 14}%)`,
              WebkitBackgroundClip: "text",
              backgroundClip: "text",
              color: "transparent",
              WebkitTextFillColor: "transparent",
              mixBlendMode: "screen",
            }}
          >
            {t.text}
          </span>
        )}
        {t.strike !== null && strikeP > 0 && (
          <div
            style={{
              position: "absolute",
              left: "-6%",
              top: "58%",
              width: "112%",
              height: t.size * 0.075,
              background: "#E1262C",
              borderRadius: t.size * 0.04,
              transformOrigin: "0% 50%",
              transform: `rotate(-6deg) scaleX(${strikeP})`,
              boxShadow: "0 0 18px rgba(225,38,44,0.7)",
            }}
          />
        )}
      </div>
    </>
  );
};

export const KineticLayer: React.FC<{ behind: boolean }> = ({ behind }) => (
  <>
    {R.texts.map((t, i) =>
      t.behind === behind ? (
        <Sequence key={i} from={t.from_} durationInFrames={t.to - t.from_} name={`Texto ${t.text}`}>
          <KineticItem t={t} idx={i} />
        </Sequence>
      ) : null,
    )}
  </>
);
