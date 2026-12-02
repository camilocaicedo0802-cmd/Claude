# GEO-MOFU-A5-04 · Comparación piedra vs frasco · v1 (2-dic)

- Prueba del brief con dos camisas negras iguales: a la izquierda un desodorante en barra **genérico** (sin marca) deja raya blanca; a
  la derecha GEODA mojada, nada. Secar 10 min, tapar con una toalla ("¿Cuál crees que manchó? Comenta antes de ver"), destapar, resultado.
- **Cambio al guion**: "Prueba real, sin trucos" -> **"Haz la prueba en tu propia camisa"**. Las tomas son IA: decir "prueba real" sería
  falso; la frase nueva es cierta e invita a repetirla (el brief pide "prueba real y repetible"). Si Alberto graba la prueba de verdad,
  se puede volver a la frase original con ese material.
- CTA principal **K4 "Se agota" — confirmar que el inventario de verdad está bajo antes de pautar** (regla del brief); sin contador de
  unidades (sería inventado). Cierre K4: estante casi vacío (clip del A4-06) + 2 GEODA reales (endcard_anim). Alterno **K2 Navidad**.
- Voz en off (H; el A5-03 fue voz de mujer): **Achird**, gemini-3.1-flash-tts-preview (cuota del 3.8 agotada), una toma (`vo/narr.wav`).
  Dudas resueltas con pregunta cerrada: "desodorante" (HB), "paga dos" y "reparte en Navidad" (K2).
- 4 versiones, 1080x1920, -14 LUFS:
  - HA (K4, 29,1 s): las dos camisas, la izquierda con la raya + '?'. Sin B1 (regla 38: "Misma camisa, dos productos" ~ B1).
  - HB (K4, 32,0 s): la barra y la GEODA cruzadas como espadas (solo 1,9-4,0 s del clip en ida y vuelta: antes salen volando).
  - HC (K2, hook nuevo, 34,0 s): "¿Tu desodorante pasa la prueba de la camisa negra?" (vista cenital: camisa, barra, GEODA, temporizador).
  - HD (K2, hook nuevo, 34,9 s): "Le eché desodorante a mi camisa favorita... a propósito" (frota la barra sobre la camisa en la cama).
- Cuerpo: camisas iguales · frota la barra (raya) · GEODA real bajo el grifo (kit) + la pasa por la tela (IA, sin residuo) · 10 min ⏱️
  (vista cenital; en HC el plano de las camisas) · tapa con la toalla 👇 (encuadre arriba: abajo asomaba una cabeza) · destapa (la misma
  toma al revés) + corte al resultado · raya de cerca (A5-01) · tela limpia ✅ (A5-01) · plano general del resultado · cierre.
- Costo: 9 imágenes (US$0,48) + 32 s de Kling (US$2,27) = **US$2,75**. Voz y cierres sin costo.

Montaje: `python3 build.py` (clips en assets.json -> G/hf; además k_a5_b1 y k_a5_b7 del A5-01, k46_shelf del A4-06, k_d3_hc del A3-03,
k_p_xmas del A2-02, kit/broll/k_grifo_m; el cierre K4 se arma con el comando de la línea CTA_K4 en build.py).
