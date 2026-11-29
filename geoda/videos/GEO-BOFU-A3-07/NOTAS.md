# GEO-BOFU-A3-07 · UGC con avatar IA (Isabela) · v1

- Avatar nueva: Isabela (M, ~30, Bogotá, mamá; pelo ondulado castaño con luces caramelo, argollas doradas, saco mostaza),
  referencia `kit/personajes/isabela/isabela_ref.png`. Voz en off: Gemini TTS gemini-3.8-flash-tts, voz Sulafat, una toma
  (regla 47; alterna con el narrador H del A3-05). "Paga dos, lleva tres" sale del mismo tramo dicho en K2 (en B2 sonaba "llevo a tres").
- Labios (regla 45): Isabela nunca habla; en la primera tanda Kling le puso sonrisa con dientes (recibo, reciclaje, regalos) y se
  regeneraron con labios cerrados (versiones 2). Revisado cuadro a cuadro.
- Sin precio ("Paga 2, lleva 3"); sin rótulo IA. CTA K4 "Se agota / Últimas unidades del lote": el brief dice usarlo solo si el
  inventario de verdad está bajo (igual que el A1-06) → confirmar antes de pautar; alterno K2 Navidad.
- El brief repite el hook en el cuerpo (HA = B1, HB = B5): HA va sin B1 y su cierre de frascos dice las dos frases; HB cierra con
  "Y los frascos, directo al reciclaje".
- Planos: Isabela (Kling: rompe un recibo largo, recibe la caja en la puerta, tira un frasco al reciclaje, envuelve regalos),
  3 GEODA reales en la mano (A1-08) e insertos 3D (regla 49, `m3d_a307.js`): tres piedras que caen y frascos que salen volando,
  contador de frascos 1→12, "para mí / esposo / hija", sello 14 días, estante de GEODA que se vacía. Cierre K2: GEODA real con moño.
- 4 versiones (19,3 / 20,0 / 23,1 / 22,9 s): HA (K4) tres piedras caen · HB (K4) rompe el recibo · HC (K2, hook nuevo) envuelve
  regalos "Ya resolví los regalos de Navidad, y no son frascos" · HD (K2, hook nuevo) contador "¿cuántos frascos compraste este año?".
- QA: textos fuera de la cara y el pelo (planos de Isabela acercados anclados arriba), nada sobre GEODA; movimiento ≥ 2,6; -14 LUFS.
- Costo: 5 imágenes (US$0,27) + 7 clips Kling de 5 s (3 regenerados por los labios) = US$2,77.

Montaje: render 3D (`m3d/runjobs.sh <trabajo>/m3d/out79 jobs.txt` con `m3d_a307.js` copiado como `m3d/a307.js`) y `python3 build.py`.
