# GEO-TOFU-A5-02 · POV · v1 (2-dic)

- Voz en off (H; el A5-01 fue voz de mujer): Gemini TTS **gemini-3.8-flash-tts**, voz **Algieba**, una sola toma (`vo/narr.wav`),
  frases verificadas y cortadas (`vo/cuts.txt`). La voz nunca dice "POV" (regla 50); "POV:" va solo en el texto del hook.
  La cuota de los modelos de texto de Gemini (3.8-flash, 3-flash-preview) estaba agotada: la verificación se hizo con
  `gemini-3.5-flash-lite` (HC "levantas" y K2 "paga dos" confirmados con pregunta cerrada).
- Personaje: hombre ~30, camisa negra. Sin caras en todo el video: sale de espaldas, del mentón hacia abajo o con el celular
  tapándole la cara en el espejo del ascensor. Imagen maestra `p2_b3` (reunión, de espaldas) como referencia de las demás escenas.
- 4 versiones (un hook distinto cada una), 1080x1920, 30 fps, -14 LUFS:
  - HA (K6 Envío gratis, 21,8 s): espejo del ascensor, se tapa la axila con la mano y levanta el codo para mirarse (zoom anclado
    arriba para que el texto del hook quede encima del pelo y la mano quede libre).
  - HB (K6, 21,4 s): se abre el clóset y la camisa negra brilla con luz celestial.
  - HC (K2 Navidad, hook nuevo, 23,7 s): novena de aguinaldos, brazos arriba con maracas: "Novena de aguinaldos... y levantas los
    brazos sin pensarlo." (la primera imagen tenía los brazos donde va el texto: se rehízo con el 35 % de arriba vacío).
  - HD (K2, hook nuevo, 23,1 s): se quita la chaqueta en plena fiesta: "Te quitas la chaqueta en plena fiesta. Sin miedo."
    (clip sin 0,5-1,6 s: Kling deforma los dedos al soltar la chaqueta).
- Cuerpo: B1 se revisa la camisa en el espejo del baño de la oficina (zoom anclado abajo: el mentón queda fuera) + 😬 · B2 sale de la
  casa sin mirar el espejo + 😌 · B3 reunión, brazo arriba en el tablero + 🙌 · B4 selfie con los amigos, de espaldas, con destello de
  flash (solo 0-0,85 s en ida y vuelta: después la cabeza se tuerce raro) + 📸 · B5 abrazo con la mamá (caras ocultas) + 🤗 ·
  B6 producto REAL: GEODA en la mano a contraluz (clip del A1-09) + gota de agua en la punta en el lavamanos (kit).
  Cierre K6: mapa de Colombia con pines y camión + producto real (`videos/GEO-TOFU-A2-03/mapa.py`, local), tarjeta
  'ENVÍO GRATIS A TODA COLOMBIA / La pagas al recibir'. Cierre K2: igual al A5-01 (GEODA con moño del A3-03 + producto real junto al árbol).
- Nota del guion: el producto real entra en el s12 (el brief lo pone en el s18; la regla 25 pide antes del s10; se respeta el orden
  del guion, como en el A4-02).
- QA: sin caras, ningún texto ni ícono sobre cabezas, la piedra o la etiqueta; zona segura; hook desde el cuadro 1; movimiento >= 5.
- Costo: 10 imágenes (US$0,53) + 31 s de Kling (US$2,20) = **US$2,73**. Voz y cierres gratis. (La API se quedó sin saldo a mitad
  del video; Camilo la recargó y se reintentó. Las 5 peticiones fallidas no se cobraron.)

Montaje: `python3 build.py` (clips en assets.json -> G/hf/*_0.mp4; además `k_a9_b2` del A1-09, `k_d3_hc` del A3-03, `k_p_xmas` del
A2-02, `d_map` del A2-03 y `mg501.py` del A5-01). `entrega()` ahora repite la segunda pasada de loudnorm si el limitador deja el nivel abajo.
