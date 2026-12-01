import React from "react";
import { AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { dbToGain, pieceAt, R, rnd, voiceTransform } from "./data";
import "./fonts";
import { Flashes, Logo305, Pills, Subtitles, Viewfinder } from "./Graphics";
import { KineticLayer } from "./KineticText";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const LAST = R.voice.pieces[R.voice.pieces.length - 1];
const FINAL_BROLL = R.broll[R.broll.length - 1];

/* ------------------------------------------------ Toma de voz (selfie), pieza a pieza */
const VoicePiece: React.FC<{ p: (typeof R.voice.pieces)[number] }> = ({ p }) => {
  const f = useCurrentFrame() + p.from_;
  const { scale, origin } = voiceTransform(f);
  // bajada emocional (penas / miedo): la imagen pierde color y se recupera en "pero el amor"
  const g = interpolate(f, [R.gray.from_, R.gray.from_ + 6, R.gray.to - 2, R.gray.to + 4], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{ scale: String(scale), transformOrigin: origin, filter: g > 0 ? `grayscale(${0.75 * g}) brightness(${1 - 0.1 * g}) contrast(${1 + 0.06 * g})` : undefined }}>
      <OffthreadVideo src={staticFile(R.voice.file)} trimBefore={Math.round(p.srcIn * 30)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const VoiceLayer: React.FC = () => (
  <>
    {R.voice.pieces.map((p) => {
      // la última pieza continúa en imagen hasta el plano final (sin audio)
      const dur = p === LAST ? Math.max(p.dur, FINAL_BROLL.from_ - p.from_) : p.dur;
      return (
        <Sequence key={p.i} from={p.from_} durationInFrames={dur} name={`Voz ${p.i}`}>
          <VoicePiece p={p} />
        </Sequence>
      );
    })}
  </>
);

/* ------------------------------------------------ Persona recortada (delante de los textos "behind") */
const FgPiece: React.FC<{ r: (typeof R.fg)[number] }> = ({ r }) => {
  const f = useCurrentFrame() + r.from_;
  const { scale, origin } = voiceTransform(f);
  return (
    <AbsoluteFill style={{ scale: String(scale), transformOrigin: origin }}>
      <OffthreadVideo src={staticFile(r.file)} transparent muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const FgLayer: React.FC = () => (
  <>
    {R.fg.map((r, i) =>
      r.dur > 0 ? (
        <Sequence key={i} from={r.from_} durationInFrames={r.dur} name={`Recorte ${i}`}>
          <FgPiece r={r} />
        </Sequence>
      ) : null,
    )}
  </>
);

/* ------------------------------------------------ B-roll del rodaje (cortinillas bajo la voz) */
const BrollItem: React.FC<{ b: (typeof R.broll)[number] }> = ({ b }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ scale: String(1.02 + (b.push - 1) * (f / Math.max(1, b.dur))) }}>
      <OffthreadVideo src={staticFile(b.file)} trimBefore={b.trim} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const BrollLayer: React.FC = () => (
  <>
    {R.broll.map((b, i) => (
      <Sequence key={i} from={b.from_} durationInFrames={b.dur} name={`B-roll ${b.file.split("/").pop()}`}>
        <BrollItem b={b} />
      </Sequence>
    ))}
  </>
);

/* ------------------------------------------------ Cámara: zoom-blur en los cortes de b-roll y sacudida en los golpes */
const Camera: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  let blur = 0;
  let sc = 1;
  for (const t of R.transitions) {
    if (t.kind !== "zoomblur") continue;
    const d = f - t.at;
    if (d >= -2 && d < 0) {
      const p = (d + 3) / 3;
      blur = Math.max(blur, 10 * p);
      sc = Math.max(sc, 1 + 0.06 * p);
    } else if (d >= 0 && d < 4) {
      const p = 1 - d / 4;
      blur = Math.max(blur, 12 * p);
      sc = Math.max(sc, 1 + 0.08 * p);
    }
  }
  // sacudida tras las palabras principales (AMOR, AMOR, excelencia)
  let sx = 0;
  let sy = 0;
  for (const t of R.texts) {
    if (t.glow !== "pink" && t.text !== "excelencia.") continue;
    const d = f - t.from_;
    if (d >= 0 && d < 10) {
      const a = (1 - d / 10) * 14;
      sx += (rnd(f * 1.7) - 0.5) * a;
      sy += (rnd(f * 3.3) - 0.5) * a;
    }
  }
  return (
    <AbsoluteFill style={{ filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : undefined, scale: String(sc), translate: `${sx}px ${sy}px` }}>
      {children}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ Audio */
const musicDb = (f: number) => {
  const k = R.music.keys;
  return interpolate(f, k.map((x) => x.f), k.map((x) => x.db), clamp);
};

// La voz del iPhone es suave (pico -7,1 dBFS, -25,5 LUFS). Regla del cliente: la voz no se procesa;
// solo se sube el volumen de TODO por igual (voz, música y SFX), sin limitador ni compresor.
const MASTER_DB = 6;

const SoundTrack: React.FC = () => (
  <>
    {/* Voz original (IMG_7945) sin procesar: solo cortada, con fundidos de 8-12 ms en los bordes */}
    <Audio src={staticFile("recap/voice_recap.wav")} volume={dbToGain(MASTER_DB)} name="Voz" />
    <Audio src={staticFile(R.music.file)} volume={(f) => dbToGain(musicDb(f) + MASTER_DB)} name="Música" />
    {R.sfx.map((s, i) => (
      <Sequence key={i} from={s.from_} durationInFrames={s.dur ?? undefined} name={`SFX ${s.file.replace("sfx/", "")}`}>
        <Audio
          src={staticFile(s.file)}
          volume={(f) => dbToGain(s.db + MASTER_DB) * (s.dur ? interpolate(f, [s.dur - 4, s.dur], [1, 0], clamp) : 1)}
        />
      </Sequence>
    ))}
  </>
);

/**
 * Capas (de atrás hacia delante): selfie -> b-roll -> textos "detrás" -> persona recortada ->
 * textos delante, píldoras, visor, logo y subtítulos -> destellos.
 */
export const Recap305: React.FC = () => {
  const f = useCurrentFrame();
  const fadeOut = interpolate(f, [R.total - 10, R.total], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ opacity: fadeOut }}>
        <Camera>
          <VoiceLayer />
          <BrollLayer />
          <KineticLayer behind />
          <FgLayer />
          <KineticLayer behind={false} />
          <Pills />
          <Viewfinder />
          <Logo305 />
          <Subtitles />
        </Camera>
        <Flashes />
      </AbsoluteFill>
      <SoundTrack />
    </AbsoluteFill>
  );
};

export const RECAP_TOTAL = R.total;
export { pieceAt };
