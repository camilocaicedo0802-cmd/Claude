# GEO-MOFU-A3-08 · Podcast "ranking de desodorantes" · v1 (video extra, modelado de un reel de referencia)

- Pedido de Camilo (27-nov): mismo formato del reel que compartió (presentadora en set de podcast que le pone nota a cada
  opción: tarjeta del producto + "X/10"; el producto héroe saca 10/10 y cierra con "si ves el botón aquí abajo…").
  Guion en `brief_v2/guion_a3_08_ranking.md`. Ángulo A3 (La piedra de verdad, no un frasco).
- Compliance: sin marcas de la competencia (aerosol, barra y roll-on genéricos, fotos sin texto ni logo); de ellos solo
  experiencia en primera persona; GEODA con claims permitidos (piedra mineral, sin perfume, ataca la bacteria que causa el
  olor y no lo tapa, se moja la piedra no la axila, no mancha la ropa, 1 piedra = 1 año, garantía 14 días). Sin precios ni
  "se agota el lote" (no hay dato de inventario).
- Presentadora (M, ~34) en set de podcast: `kit/personajes/ranking/set_presentadora.png`. Voz NATIVA de WAN 3.0 (labios
  sincronizados de origen) en 3 tomas (30 + 30 + 24 s); la 2 (242 Hz) y la 3 (213 Hz) igualadas al tono de la 1 (225 Hz)
  con rubberband, formantes conservados. Cada frase usa sus propios tramos; las pausas de más de 0,3 s se cortan con
  salto alternando plano abierto y acercamiento (como el original). Video a 1,2x (MOFU ≤ 51 s).
- Tarjetas (`tarjetas.py`): producto en tarjeta blanca + nota que entra cuando la dice (4/10 aerosol, 5/10 barra, 6/10
  roll-on, 10/10 GEODA en verde con destellos, recorte REAL del producto). GEODA real también en la mesita todo el video.
  En el cierre la nota cambia por el botón Comprar y una mano 👇.
- 4 versiones (44,2 / 48,8 / 48,6 / 48,6 s):
  - HA (K5 contraentrega + envío gratis): abre con la primera nota ("¿Desodorante en aerosol con perfume? Cuatro de diez.").
  - HB (K5): "Le puse nota a todos los desodorantes que he usado. Solo uno sacó diez."
  - HC (K2 Navidad): "Desodorantes, del peor al mejor. El último te va a sorprender."
  - HD (K2): "Probé de todo para el olor de las axilas. Esta es mi nota sincera."
- QA: -14 LUFS, textos fuera de la cara (subtítulos arriba, tarjetas abajo), producto real antes del segundo 10 y en el cierre.
- Costo: 3 imágenes (US$0,16) + 84 s de WAN 3.0 720p (US$6,30) = US$6,46.

Montaje: `python3 build.py` (tomas en assets.json → G/hf/wr_t*_0.mp4).

## v2 (Camilo: el título en la parte de arriba)
- El título del hook (2 líneas, 243-279 px de alto) no cabía en la primera posición y el montador lo bajaba a y≈285-555.
  Ahora cada hook lleva `hook_slots` calculado para que el bloque arranque justo en el borde superior de la zona segura
  (y = 254). Nada más cambia.

## v3 (Camilo: productos sin fondo blanco y lejos de la cara; voces naturales, no robóticas)
- Voz nueva: Gemini TTS gemini-3.8-flash-tts (versión completa), voz Sulafat, una sola toma con perfil de presentadora real
  (énfasis, suspenso antes de cada nota, "mmm...", preguntas que suben, emoción en el 10/10). Sin cambiar tono ni velocidad
  (la v1/v2 usaba voces nativas de WAN 3.0 en 3 tomas, igualadas con rubberband y a 1,2x: por eso sonaba robótica).
- Labios: la voz se manda como audio a WAN 3.0 reference-to-video (8 clips de 5-13 s con la imagen del set). Se probó antes
  con una frase: WAN 2.7 con audio (sincroniza, menos expresivo), WAN 3.0 por referencia (elegido: conserva la voz y gesticula
  natural) y MiniMax H3 (cambia el audio: descartado). Cada frase usa el audio de su propio clip y se verificó transcribiéndola.
  Donde el modelo repitió palabras se usó el tramo limpio (clip A) o se rehizo el clip con el audio rellenado a la duración
  exacta (clip H): si el video pide más tiempo que el audio, el modelo inventa o repite palabras.
- Productos: recortes sin fondo (aerosol, barra y roll-on genéricos en `recortes/`; GEODA con el recorte real del kit), con
  sombra suave, abajo a la izquierda; la nota abajo a la derecha; nada toca la cara, tampoco en los acercamientos.
- Sin acelerar: 41,4 / 46,3 / 48,9 / 48,6 s. -14 LUFS.
- Costo v3: 1 imagen (US$0,04) + pruebas de sincronía (US$1,89, incluye un trabajo de prueba enviado por error al explorar la
  API) + 80 s de WAN 3.0 por referencia (US$6,00) = US$7,93. Total A3-08: US$14,39.

## v4 (1-dic, Camilo: igual a la referencia — ella mira al lado, no de frente; se oyen preguntas de fondo; misma estructura, ángulos y momentos)
- Análisis del reel (`ref_fb/ref.mp4`, 72 s): un ENTREVISTADOR hombre fuera de cuadro pregunta por cada producto ("¿Loratadina?",
  f0 ~130 Hz); ella está girada 3/4 hacia él (derecha del cuadro), lo escucha, mira a la cámara al dar la nota y vuelve a mirarlo al
  explicar. Planos (tamaño de la cara): medio 0-8 s; acercamiento ~1,5x 8,2-15 s; medio; acercamiento suave ~1,2x 30,5-38 s
  (tercera pregunta); medio hasta el final. Tarjeta del producto abajo a la izquierda y la nota al lado.
- Nueva imagen `r48_lado` (misma presentadora y set, girada 3/4 a la derecha, mesita vacía). 10 tomas WAN 3.0 por referencia
  (`w48_*`, 72 s): cada pregunta deja un silencio al inicio (ella escucha con la boca cerrada).
- Entrevistador: Gemini 3.8, voz Achird (`vo/entrevistador.wav`; las dos primeras tomas solo leían la primera pregunta: va en una
  línea con pausas), con sonido de sala (EQ + eco corto, `vo/Q*_t.wav`). Ella: su toma de Sulafat sin sus preguntas.
- Voz final = el audio que se mandó a WAN (`v4_audio/a_*.wav`): coincide con el del clip (corr. 0,98) y no pierde arranques.
- Para no pasar de 51 s (MOFU): fuera 'Y el frasco se me acababa en semanas'; en las K2 también 'Y una sola piedra te dura un año'.
- Hooks: HA = la primera pregunta del entrevistador (como la referencia); HB/HC/HD = su frase de hook mirándolo, y sigue igual.
- Entregado v4: A 45,4 s · B 50,7 s · C 50,9 s · D 50,3 s; -14 LUFS. Costo v4: 1 imagen (US$0,06) + 72 s WAN (US$5,40) = US$5,46.
Montaje: `python3 build_v4.py` (tomas en assets.json; plan y audios en `v4_audio/`).
