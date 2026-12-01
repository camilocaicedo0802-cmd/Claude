import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Tipografías del recap (estilo_recap.md §1). Todos son archivos originales, sin estilos derivados.
export const SERIF = "Recap Playfair"; // Playfair Display (Google Fonts, OFL): serif display de la referencia
export const SF = "Recap SF"; // SF Pro Display del cliente: Black Italic y Semibold Italic
export const THIN = "Recap Inter Light"; // Inter Display Light (OFL): sans fina de los subtítulos

const faces: [string, string, string, "normal" | "italic"][] = [
  [SERIF, "fonts/PlayfairDisplay-Regular.woff2", "400", "normal"],
  [SERIF, "fonts/PlayfairDisplay-Italic.woff2", "400", "italic"],
  [SF, "fonts/SFProDisplay-BlackItalic.otf", "900", "italic"],
  [SF, "fonts/SFProDisplay-SemiboldItalic.otf", "600", "italic"],
  [THIN, "fonts/InterDisplay-Light.otf", "300", "normal"],
];
for (const [family, file, weight, style] of faces) {
  loadFont({ family, url: staticFile(file), weight, style });
}

export type FontKey = "serif" | "serifI" | "black" | "medium" | "thin";
export const fontCss = (k: FontKey): React.CSSProperties => {
  switch (k) {
    case "serif":
      return { fontFamily: SERIF, fontStyle: "normal", fontWeight: 400, letterSpacing: "-0.01em" };
    case "serifI":
      return { fontFamily: SERIF, fontStyle: "italic", fontWeight: 400, letterSpacing: "-0.01em" };
    case "black":
      return { fontFamily: SF, fontStyle: "italic", fontWeight: 900, letterSpacing: "-0.02em" };
    case "medium":
      return { fontFamily: SF, fontStyle: "italic", fontWeight: 600, letterSpacing: "-0.01em" };
    case "thin":
      return { fontFamily: THIN, fontStyle: "normal", fontWeight: 300, letterSpacing: "0em" };
  }
};

// Rellenos medidos en la referencia (estilo_recap.md §2)
export const FILLS: Record<string, string> = {
  white: "linear-gradient(180deg,#FFFFFF 0%,#FFFFFF 100%)",
  pearl: "linear-gradient(180deg,#FFFFFF 0%,#EEEBF8 42%,#C8C4DE 100%)",
  lilac: "linear-gradient(180deg,#D7B4F7 0%,#B07FE0 45%,#F0A6E8 100%)",
  gold: "linear-gradient(165deg,#FFF1C2 0%,#F3D27A 30%,#C99A3E 62%,#F3D27A 100%)",
  rose: "linear-gradient(180deg,#FFE6F1 0%,#F6B0CF 50%,#DE7AA6 100%)",
  ocean: "linear-gradient(180deg,#A9DCFF 0%,#5FB4FF 22%,#2A5AB8 60%,#7A3FC0 100%)",
  teal: "linear-gradient(180deg,#D9FFF9 0%,#7FE0D6 40%,#2F8F9A 100%)",
  ash: "linear-gradient(180deg,#E2E2E2 0%,#9C9C9C 100%)",
  neon: "linear-gradient(180deg,#FFD3F6 0%,#FF6FE0 40%,#FF2EC4 100%)",
  red305: "linear-gradient(180deg,#FF6A6E 0%,#E1262C 55%,#B3151B 100%)",
  // para palabras sobre cielo claro (la referencia usa degradados oscuros sobre fondos claros)
  ink: "linear-gradient(180deg,#4A5BA8 0%,#1E2650 58%,#4B2F7A 100%)",
  goldDeep: "linear-gradient(165deg,#F6D98A 0%,#D9A441 32%,#8C5A12 68%,#E2B75A 100%)",
};
