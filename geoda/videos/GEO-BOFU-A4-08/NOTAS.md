# GEO-BOFU-A4-08 · POV con producto real · v1 (entregado 2-dic) · BOFU extra del ángulo A4

- Guion inventado (pedido de Camilo, 2-dic) en `brief_v2/guiones_bofu_extra.md`: un año con una sola piedra, desde los ojos de quien
  la usa (solo manos). CTA principal **K3 Llévala hoy** (Hook A y B) · alterno **K2 Navidad** (Hook C y D).
- Voz interior en segunda persona (M; el A4-07 es de hombre): Gemini TTS gemini-3.8-flash-tts, voz **Zephyr**, una toma
  (`vo/narr.wav`). Nunca dice "POV" (regla 50); el texto en pantalla sí. STT: frases exactas.
- Sin precios; compliance A4: "Bien cuidada, una piedra te dura un año" (en el HD, que ya dice "les dura todo el año", va
  "Solo hay que cuidarla bien", regla 38).
- **Costo US$0**: todo es producto real ya hecho (GEODA en la mano junto a la ventana y domicilio del A1-09, regalo del A1-09,
  3 GEODA en la mano del A1-08, grifo y tapa del kit, axila del A3-10 solo 0,3-1,65 s, baño del kit, GEODA real con moño del A2-02)
  y una escena 3D local (`m3d_a408.js`): el calendario pasa febrero, junio y octubre junto a la GEODA en el pedestal "1 AÑO",
  sincronizado con la voz. Sello 14 días: 3D del A3-07.
- Hooks: HA 'POV: tu único / desodorante del año' (la mano sostiene la GEODA junto a la ventana) · HB 'POV: tu última compra /
  de desodorante del año' (recibe el pedido) · HC 'POV: regalas algo / que sí se usa 🎁' (GEODA en caja de regalo) ·
  HD 'POV: una piedra / para cada uno' (3 GEODA en la mano).
- BOFU 18-24 s: HA 23,4 · HB 21,4 · HC 23,5 · HD 23,2 s; -14 LUFS.

Montaje: tapa al revés (`ffmpeg -i kit/broll/k_tapa_0.mp4 -vf reverse G/a408/tmp/tapa_rev.mp4`), 3D
(`m3d/runjobs.sh out408 jobs_408.txt` con `m3d_a408.js` como `m3d/a408.js`) y `python3 build.py`.

## v2 (2-dic) · corrección de Camilo
- Sello de garantía (B5): el "14" ahora es **blanco sólido sobre fondo aguamarina** (el sello 3D del A3-07 dejaba el "4" hueco,
  con el relleno del color del fondo). Escena nueva `sello` en `m3d_a408.js` (el número es texto plano blanco con sombra, no 3D
  extruido). Lo demás igual. Sin costo.
