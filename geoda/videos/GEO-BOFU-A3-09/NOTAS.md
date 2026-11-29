# GEO-BOFU-A3-09 · Motion graphics 3D (BOFU extra, regla 46) · v1

- Guion en `brief_v2/guiones_bofu_extra.md`. Narrador H: Gemini TTS gemini-3.8-flash-tts, voz Algieba, una toma (regla 47).
- Todo en 3D local (regla 49, `m3d_a309.js`, costo US$0): GEODA 3D con la etiqueta real, frascos genéricos sin marca.
  HA el roll-on se cae, riega y cae el sello "NO ES PIEDRA" · HB frasco transparente que se vacía ("1 MES") vs GEODA ✓ ·
  HC (K2) regalo que se abre: sale un frasco con X y después sube la GEODA · HD (K2) torre de frascos con moño que se derrumba y
  cae la GEODA con moño · B1 tres frascos: se riega / se acaba / perfume · B2 GEODA con cristales que giran · B3 anillo de 12 meses +
  sello 14 días · K6 mapa 3D de Colombia (el del A3-05) · K2 GEODA con moño entre regalos y nieve.
- B1: subtítulos abajo, sobre los frascos genéricos (arriba sigue el título del hook hasta los 3 s).
- 4 versiones (18,5 / 18,9 / 20,1 / 20,5 s): HA y HB con K6 envío gratis; HC y HD (hooks nuevos) con K2 Navidad.
- QA: acción de ~600 px hacia abajo, nada sobre GEODA; movimiento ≥ 2,5 (partículas siempre en movimiento); -14 LUFS.

Montaje: render 3D (`jobs.txt`, `m3d_a309.js` como `m3d/a309.js`; necesita `m3d/a305.js`) y `python3 build.py`.
