// Fotogramas sueltos del recap. Uso: node scripts/recap/stills.mjs <dir> <escala> f1 f2 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";
const [dir, scale, ...frames] = process.argv.slice(2);
fs.mkdirSync(dir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const composition = await selectComposition({ serveUrl, id: "Recap305" });
for (const f of frames.map(Number)) {
  await renderStill({ composition, serveUrl, frame: f, output: path.join(dir, `r${String(f).padStart(4, "0")}.jpg`), imageFormat: "jpeg", jpegQuality: 88, scale: Number(scale) });
}
console.log("ok", frames.length);
