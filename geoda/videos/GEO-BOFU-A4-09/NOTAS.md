# GEO-BOFU-A4-09 · Estilo Pixar 3D con Geo · v1 (entregado 2-dic) · BOFU extra del ángulo A4

- Guion inventado (pedido de Camilo, 2-dic) en `brief_v2/guiones_bofu_extra.md`: Geo (la piedra del kit, sin boca) ve pasar doce
  frascos que se acaban mientras ella sigue ahí. CTA principal **K8** (Hook A y B) · alterno **K2 Navidad** (Hook C y D).
- Narrador H (el A4-08 fue de mujer): Gemini TTS gemini-3.8-flash-tts, voz **Charon** (el narrador Pixar del A2-02). La 1.ª toma
  decía "Geo" a la inglesa ("Yeo") y tenía una risita: se regrabó escribiendo "Jeo" (`vo/narr_t1.wav` = toma 1). STT: frases
  exactas, "Geo" y "Geoda" bien dichos.
- Sin precios; compliance A4: "Bien cuidada, una piedra te dura un año".
- Kling 3.0 desde imágenes estilo película animada (`g49_*`, ref. `kit/personajes/pixar/geo_ref.png`); frascos genéricos sin
  marca. En el HC Geo salía con boca y se estiraba: se regeneró (`k49_hc2`). Revisado cuadro a cuadro (sin boca).
- Subtítulos arriba sobre la pared (`sub_y=430`): abajo tapaban las caras de Geo y de los frascos.
- Producto real al final: domicilio real (A1-09) en el B4 y K8 con 3 GEODA reales, 2 con moño (mesa del A4-07); K2 con la GEODA
  real con moño (A2-02). Sin motion graphics (regla 53).
- Hooks: HA 'Geo vs. / 12 frascos' · HB '12 frascos a la caneca… / y Geo sigue aquí' · HC 'Este año, Geo / se va de regalo 🎁' ·
  HD '¿Qué regalo dura / hasta la otra Navidad?'.
- BOFU 18-24 s: HA 21,4 · HB 20,5 · HC 20,9 · HD 20,5 s; -14 LUFS.
- Costo: 7 imágenes US$0,40 + 8 clips Kling US$2,84 = **US$3,24**.

Montaje: `python3 build.py` (tomas en `assets.json` -> `G/hf`).
