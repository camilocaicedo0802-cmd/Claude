# GEO-TOFU-A4-01 · Duración / báscula · v1

- **Sin cifras** (Camilo, 30-nov): no hay gramos reales de la báscula, así que la báscula 3D nunca muestra gramos; el visor
  dice "DÍA 1" / "DÍA 30" y la voz dice "Día treinta: casi no bajó de peso". Si llegan los gramos reales se puede rehacer
  con el visor y la voz del brief.
- Voz en off: Felipe (creador, H; alterna con el POV de mujer del A3-10), Gemini TTS gemini-3.8-flash-tts, voz Sadachbia,
  una toma (regla 47); B1 regrabada con la misma voz ("Antes, yo compraba…": en la toma sonaba "compro").
- Felipe (`kit/personajes/felipe/felipe_ref.png`) nunca habla a cámara: labios cerrados; del clip solo 0-1,7 s (después levanta
  un frasco con letras falsas → se corta al producto real en el baño).
- Escenas 3D (regla 49, `m3d_a401.js`): montaña de frascos + calculadora "$", billetera que suelta billetes, repisa de frascos
  vacíos, calculadora "$___", báscula día 1 y día 30 (calendario 1→30 y ✓), cierre 1 piedra = 1 año con frascos tachados;
  hooks nuevos: regalo que se abre con la GEODA y anillo de 12 meses (alrededor de la base, nunca delante de la etiqueta) y
  calendario del próximo año (un frasco por mes… y una sola piedra).
- Producto real: GEODA a contraluz en la mano (A1-09), grifo y tapa (kit), axila (A3-03), GEODA en el baño, cierre K2 con moño.
- Black Friday terminó (30-nov): los alternos van con K2 Navidad.
- 4 versiones (30,3 / 30,4 / 31,7 / 31,6 s): HA y HB (hooks del brief) con K7 "1 PIEDRA = 1 AÑO · Ahorra vs desodorante";
  HC (regalo que dura todo el año) y HD (¿cuántos desodorantes el próximo año?) con K2 Navidad.
- QA: textos fuera del producto y de la cara; movimiento ≥ 2,4; -14 LUFS. Costo: 1 imagen + 1 clip Kling = US$0,40.

Montaje: render 3D (`jobs.txt`, `m3d_a401.js` como `m3d/a401.js`; necesita `m3d/a305.js`) y `python3 build.py`.
