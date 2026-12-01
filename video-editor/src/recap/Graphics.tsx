import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Pill, R } from "./data";
import { SF, THIN } from "./fonts";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/* ------------------------------------------------ Subtítulos palabra a palabra (sans fina, a la altura del pecho) */
const SubBlock: React.FC<{ s: (typeof R.subs)[number] }> = ({ s }) => {
  const f = useCurrentFrame() + s.from_;
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: 1150,
        textAlign: "center",
        fontFamily: THIN,
        fontWeight: 300,
        fontSize: 60,
        lineHeight: "70px",
        color: "#FFFFFF",
        textShadow: "0 1px 2px rgba(0,0,0,0.6), 0 3px 16px rgba(0,0,0,0.65)",
        whiteSpace: "nowrap",
      }}
    >
      {s.words.map((w, i) => {
        const p = interpolate(f, [w.f, w.f + 2], [0, 1], clamp);
        return (
          <span key={i} style={{ opacity: p, filter: p < 1 ? `blur(${(1 - p) * 4}px)` : undefined, display: "inline-block" }}>
            {(i ? " " : "") + w.text}
          </span>
        );
      })}
    </div>
  );
};

export const Subtitles: React.FC = () => (
  <>
    {R.subs.map((s, i) => (
      <Sequence key={i} from={s.from_} durationInFrames={s.to - s.from_} name={`Sub ${s.words.map((w) => w.text).join(" ")}`}>
        <SubBlock s={s} />
      </Sequence>
    ))}
  </>
);

/* ------------------------------------------------ Píldoras de cristal (referencia: Exposure / Demand / Opportunities) */
const PillItem: React.FC<{ p: Pill; idx: number }> = ({ p, idx }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = p.to - p.from_;
  const s = spring({ frame: f, fps, config: { damping: 11, stiffness: 190, mass: 0.7 } });
  const out = interpolate(f, [dur - 4, dur], [0, 1], clamp);
  const bob = Math.sin((f + idx * 9) / 9) * 6;
  return (
    <div
      style={{
        position: "absolute",
        left: p.x,
        top: p.y + bob,
        transform: `translate(-50%, -50%) scale(${(0.4 + 0.6 * s) * (1 + out * 0.06)}) rotate(${(1 - s) * (idx % 2 ? 8 : -8)}deg)`,
        opacity: Math.min(1, s * 1.6) * (1 - out),
        filter: out > 0 ? `blur(${out * 10}px)` : undefined,
        padding: "22px 46px 26px",
        borderRadius: 999,
        background: "linear-gradient(180deg, rgba(168,120,240,0.62) 0%, rgba(96,52,178,0.62) 100%)",
        border: "2.5px solid rgba(206,172,255,0.9)",
        boxShadow: "0 0 34px rgba(160,100,255,0.65), inset 0 3px 12px rgba(255,255,255,0.35)",
        backdropFilter: "blur(10px)",
        fontFamily: SF,
        fontStyle: "italic",
        fontWeight: 900,
        fontSize: 62,
        color: "#F3E9FF",
        whiteSpace: "nowrap",
        textShadow: "0 0 18px rgba(190,140,255,0.8)",
      }}
    >
      {p.text}
    </div>
  );
};

export const Pills: React.FC = () => (
  <>
    {R.pills.map((p, i) => (
      <Sequence key={i} from={p.from_} durationInFrames={p.to - p.from_} name={`Píldora ${p.text}`}>
        <PillItem p={p} idx={i} />
      </Sequence>
    ))}
  </>
);

/* ------------------------------------------------ Visor de cámara ("al mundo, a las cámaras") */
const ViewfinderInner: React.FC = () => {
  const f = useCurrentFrame();
  const dur = R.viewfinder.to - R.viewfinder.from_;
  const p = interpolate(f, [0, 6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const out = interpolate(f, [dur - 4, dur], [0, 1], clamp);
  const m = 70 + (1 - p) * 80;
  const L = 110;
  const corner = (s: React.CSSProperties) => (
    <div style={{ position: "absolute", width: L, height: L, borderColor: "rgba(255,255,255,0.95)", borderStyle: "solid", ...s }} />
  );
  const sec = 17 + Math.floor(f / 30);
  const fr = f % 30;
  return (
    <AbsoluteFill style={{ opacity: p * (1 - out), filter: "drop-shadow(0 2px 8px rgba(0,0,0,0.5))" }}>
      {corner({ left: m, top: m + 120, borderWidth: "7px 0 0 7px" })}
      {corner({ right: m, top: m + 120, borderWidth: "7px 7px 0 0" })}
      {corner({ left: m, bottom: m + 120, borderWidth: "0 0 7px 7px" })}
      {corner({ right: m, bottom: m + 120, borderWidth: "0 7px 7px 0" })}
      <div style={{ position: "absolute", left: m + 30, top: m + 150, display: "flex", alignItems: "center", gap: 16, fontFamily: SF, fontStyle: "italic", fontWeight: 600, fontSize: 46, color: "#fff" }}>
        <div style={{ width: 30, height: 30, borderRadius: 15, background: "#FF2A2A", opacity: Math.floor(f / 8) % 2 ? 0.25 : 1, boxShadow: "0 0 16px #ff2a2a" }} />
        REC
      </div>
      <div style={{ position: "absolute", right: m + 30, top: m + 150, fontFamily: THIN, fontSize: 42, color: "#fff" }}>
        {`00:00:${String(sec).padStart(2, "0")}:${String(fr).padStart(2, "0")}`}
      </div>
      <div style={{ position: "absolute", left: m + 30, bottom: m + 150, fontFamily: THIN, fontSize: 38, color: "#fff" }}>4K · 60 FPS</div>
      <div style={{ position: "absolute", right: m + 30, bottom: m + 150, fontFamily: THIN, fontSize: 38, color: "#fff" }}>ISO 100</div>
      <div style={{ position: "absolute", left: 540 - 36, top: 960 - 2, width: 72, height: 4, background: "rgba(255,255,255,0.85)" }} />
      <div style={{ position: "absolute", left: 540 - 2, top: 960 - 36, width: 4, height: 72, background: "rgba(255,255,255,0.85)" }} />
    </AbsoluteFill>
  );
};

export const Viewfinder: React.FC = () => (
  <Sequence from={R.viewfinder.from_} durationInFrames={R.viewfinder.to - R.viewfinder.from_} name="Visor de cámara">
    <ViewfinderInner />
  </Sequence>
);

/* ------------------------------------------------ Logo 305 (solo cuando se habla de la empresa: "nosotros, como su equipo") */
const LogoInner: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const L = R.logo;
  const dur = L.to - L.from_;
  const h = L.width / L.aspect;
  const s = spring({ frame: f, fps, config: { damping: 12, stiffness: 170 } });
  const out = interpolate(f, [dur - 4, dur], [0, 1], clamp);
  const sweep = interpolate(f, [4, 18], [-0.3, 1.3], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: (1080 - L.width) / 2,
        top: L.y - h / 2,
        width: L.width,
        height: h,
        transform: `perspective(900px) rotateX(${(1 - s) * 40}deg) scale(${0.55 + 0.45 * s + out * 0.05})`,
        opacity: Math.min(1, s * 1.5) * (1 - out),
        filter: out > 0 ? `blur(${out * 10}px)` : undefined,
        boxShadow: "0 24px 60px rgba(0,0,0,0.45), 0 0 50px rgba(225,38,44,0.35)",
        overflow: "hidden",
      }}
    >
      <Img src={staticFile(L.file)} style={{ width: L.width, height: h, display: "block" }} />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `linear-gradient(105deg, rgba(255,255,255,0) ${sweep * 100 - 12}%, rgba(255,255,255,0.45) ${sweep * 100}%, rgba(255,255,255,0) ${sweep * 100 + 12}%)`,
          mixBlendMode: "screen",
        }}
      />
    </div>
  );
};

export const Logo305: React.FC = () => (
  <Sequence from={R.logo.from_} durationInFrames={R.logo.to - R.logo.from_} name="Logo 305 Media Club">
    <LogoInner />
  </Sequence>
);

/* ------------------------------------------------ Destellos blancos (transición de la referencia) */
export const Flashes: React.FC = () => {
  const f = useCurrentFrame();
  let a = 0;
  for (const t of R.transitions) {
    if (t.kind !== "flash") continue;
    a = Math.max(a, interpolate(f, [t.at - 2, t.at, t.at + 5], [0, 0.85, 0], clamp));
  }
  if (a <= 0) return null;
  return <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #fff 0%, #fff 40%, rgba(255,240,250,0.9) 100%)", opacity: a, mixBlendMode: "screen" }} />;
};
