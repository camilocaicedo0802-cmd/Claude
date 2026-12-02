# GEO-TOFU-A5-01 · Demo de producto · v1 (2-dic)

- Primer video del ángulo A5 (Ropa sin manchas), lote 7. Sin caras en todo el video (manos y planos del cuello hacia abajo o de espaldas):
  no hay labios que sincronizar.
- Voz en off: Paula (M), Gemini TTS **gemini-3.8-flash-tts**, voz **Laomedeia**, una sola toma (`vo/narr.wav`), frases verificadas
  una por una (`vo/cuts.txt`). La toma trae un tramo sobrante entre B7 y K3 (37,8-40,2 s: "… Pruébala"): no se usa.
- 4 versiones (un hook distinto cada una), 1080x1920, 30 fps, -14 LUFS (dos pasadas, `entrega()` en build.py):
  - HA (K3 Llévala hoy, 29,7 s): camisa negra al revés frente a cámara + reloj que gira de 7:00 a. m. a 3:00 p. m.
  - HB (K3, 28,9 s): camisas blancas con mancha amarilla caen a la caneca (clip sin el tiempo muerto del medio; desde 3,8 s la caneca cambia de forma).
  - HC (K2 Navidad, hook nuevo, 32,1 s): unas manos sacan una camisa negra nueva de la caja de regalo junto al árbol:
    "Este diciembre estreno camisa negra... y no la pienso manchar."
  - HD (K2, hook nuevo, 32,2 s): camisas negras vuelan a la cama: "Me cambié de camisa tres veces antes de salir. ¿La razón?"
- Cuerpo: B1 rayas blancas en la camisa negra (solo 0-1,45 s del clip en ida y vuelta: después Kling vuelve la raya una mancha maciza) ·
  B2 mancha amarilla en la camisa blanca · B3 producto REAL: la mano destapa la piedra a contraluz (kit `k_tapa` al revés) + foto real en la
  mano (clip del A1-09) · B4 sello 7:00 a. m.: agua en la punta (kit) / aplicación de espaldas (solo 0,1-0,85 s: la punta de la piedra
  queda oculta bajo el brazo y la piel limpia) / se abotona la camisa negra · B5 sellos 8:00 · 11:00 · 1:00 ☀️: bus, oficina, almuerzo al sol ·
  B6 sello 3:00 p. m.: oficina / voltea la camisa · B7 macro de la costura limpia + ✅ ·
  cierre K3: producto real en el baño + botón Comprar con dos toques, tarjeta 'LLÉVALA HOY / Pagas al recibir';
  cierre K2: GEODA con moño (clip del A3-03, bajado 230 px para que el subtítulo no toque la piedra) + producto real con moño junto al árbol
  (fondo del A2-02), tarjeta 'REGALO DE NAVIDAD / Paga 2 lleva 3'.
- Descartado: primer clip de aplicación (`k_a5_apl`): Kling pintó la piedra como un bloque gris y dejó rastro blanco (reglas 40 y 52).
  Primera imagen de la camisa por dentro (`a5_b6`): tenía un brillo que parecía mancha.
- Compliance: el brief pide "grabarlo de verdad, en tiempo real, sin trucos". Esto es una recreación con IA: activar la etiqueta de contenido
  IA de Meta/TikTok al publicar y, si Alberto quiere prueba real, regrabar B6-B7 con una camisa de verdad. Sin precios, sin "24 horas",
  planos medios con ropa (la axila no se ve de cerca).
- QA: ningún texto sobre la piedra ni la etiqueta, sin caras, zona segura, hook desde el cuadro 1, movimiento >= 5 en todos los planos.
- Costo: 15 imágenes (US$0,80) + 49 s de Kling (US$3,48) = **US$4,28**. Voz gratis.

Montaje: `python3 build.py` (clips en assets.json -> G/hf/*_0.mp4; además `k_a9_b2` del A1-09, `k_d3_hc` del A3-03 y `k_p_xmas` del A2-02).
