# GEO-BOFU-A4-06 · UGC con avatar IA (Valeria) · v1 (entregado 2-dic)

- Avatar nueva **Valeria** (M, ~29, Bogotá; pelo largo liso castaño oscuro con raya al medio, argollas plateadas, camisa de jean
  sobre camiseta blanca), ref. `kit/personajes/valeria/valeria_ref.png`, y su pareja **Andrés** (H, ~31, pelo negro crespo corto,
  barba corta, camiseta gris; no habla). Voz en off (la avatar nunca habla): Gemini TTS gemini-3.8-flash-tts, voz **Laomedeia**,
  una toma (`vo/narr.wav`, perfil con el estilo de la regla 51). STT: 12/12 frases exactas, "Geoda" bien dicho.
- **Sin precios**: "Paga 2, lleva 3 por $99.990" -> "Paga dos, lleva tres." y "Sale a $33.330 cada piedra" -> "Y cada piedra te dura
  un año." (compliance del ángulo: decir "1 piedra dura 1 año" y ninguna otra cifra de duración).
- CTA principal **K4** (Hook A y B): "Este lote se está yendo rápido. Asegura la tuya antes de que se agote." · tarjeta
  "ÚLTIMAS UNIDADES DEL LOTE / Asegura la tuya". El brief dice usar K4 **solo si el inventario de verdad está bajo**: confirmar
  antes de pautar. Alterno **K2 Navidad** (Hook C y D, hooks nuevos).
- Labios (regla 45): Valeria y Andrés con la boca cerrada todo el tiempo. Kling les puso risa con dientes en algunos tramos
  (HA desde ~1,6 s, la puerta desde ~0,8 s, la pareja desde ~4,5 s): solo se usan los tramos con boca cerrada, en cámara lenta.
- Títulos lejos de las caras: la primera tanda de imágenes de los hooks tenía la cabeza arriba (el título del HA caía sobre las
  piedras); se regeneraron HA, HC y HD con el 40 % de arriba vacío (`g46_*2`). El HA corta a un plano más cerrado de la primera
  tanda (ella atrapa las piedras, boca cerrada).
- Planos: HA las 3 GEODA saltan de la caja · HB **botón 3D '2 = 3'** (un dedo lo presiona en el frame 1 y salen 3 GEODA;
  `m3d_a406.js`) · HC le pone un moño rojo a la GEODA junto al árbol · HD Andrés le roba la piedra del baño y ella lo pilla ·
  B1 las deja en el mesón del baño (1 + 1 + repuesto) · B2 3 GEODA reales en la mano (A1-08) · B3 pedestal 3D '1 AÑO' (A4-04) ·
  B4 recibe la caja en la puerta ("Pagas al recibir") + B4b sello 3D '14 días de garantía' (A3-07) · B5 la pareja con sus piedras.
- Cierre K4: estante de madera casi vacío (Kling, cámara quieta) + **2 GEODA reales** compuestas en la repisa (`insertos.sh`).
  K2: GEODA real con moño junto al árbol (A2-02).
- Regla 38: HA = B1 del brief -> en HA el B1 dice "Las dejé en el baño: cada quien con la suya."; HB ya dice "Paga dos, lleva
  tres. Así de fácil." -> sin B2 y el cierre de la pareja dice "Y listo: cada quien con la suya.".
- Hooks: HA '3 piedras para / toda la casa' · HB 'Paga 2, lleva 3 / ¡Así de fácil!' · HC 'Regalo de Navidad: / resuelto 🎁'
  ("Ya resolví el regalo de Navidad de mi pareja… y el mío.") · HD 'Me robaba / la piedra 😅' ("Mi pareja me robaba la piedra
  todos los días.").
- BOFU 18-24 s: HA 18,9 s · HB 18,7 s · HC 22,1 s · HD 21,7 s; -14 LUFS.
- Costo A4-06: 11 imágenes US$0,72 + 10 clips Kling de 5 s US$3,55 = **US$4,27** (3 imágenes y 3 clips rehechos por el espacio
  del título: US$1,28 de ese total). Voz Gemini y 3D sin costo.

Montaje: `bash insertos.sh` y luego `python3 build.py` (tomas en `assets.json` -> `G/hf`).
