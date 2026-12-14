# Highway 87

Documental de 17:19 para YouTube, en español (video 25), sobre el tramo cerrado de la State Highway 87 de Texas,
entre Sabine Pass y High Island. Repasa:

- la carretera sobre el lomo de arena y conchas entre el Golfo y los humedales: conchas en 1923, carretera del
  estado en 1931 y asfalto en 1934;
- la costa que retrocede y el ciclo de más de 50 años: el mar la rompía y el estado la reponía (Carla 1961, Allen 1980);
- la carretera de domingo: Sabine Pass, el picnic de las refinerías, la Guardia Costera a caballo y el refugio de 1980;
- Chantal y Jerry en 1989 (dos huracanes en diez semanas) y el cierre indefinido de octubre de 1989;
- el permiso federal para pasar por el refugio: el estudio del condado (1990–1997), el Cuerpo de Ingenieros y el silencio;
- Rita (2005) e Ike (2008): la evacuación, el pueblo con una sola salida y la placa histórica de 2007;
- el dinero que sí llegó: Bolívar levantada (≈ 21 M$), el desvío de la planta de gas (≈ 140 M$) y la playa nueva;
- la reunión de julio de 2023, el dique de casi 150 millones y por qué cada dólar tenía dueño.

Sigue las instrucciones de diciembre de 2026 de la skill `editor-videos-youtube-ali`: intro rápida, después un plano
cada 3–4 s, lo que se ve corresponde con lo que dice la voz, y portadas sin número en vez de tarjetas «Capítulo N».

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 326 planos anclados a las palabras de `data/words.json` (`timeline.py` = `data/tl_head.py` + `data/tl_body.py`). `gfx23.py` tiene los diagramas del episodio (ver abajo). `maps.py` añade los mapas `h8_us`, `h8_reg`, `h8_loc` y `h8_sp`, las carreteras TIGER y la capa `hurricane`. `audio.py` tiene los efectos del episodio (olas, viento, motores, aves) y `score.py` la banda sonora original (semilla 25). `thumbs_h87.py` hace las miniaturas. |
| `tools/` | Búsqueda y descarga: Library of Congress, Flickr, Mixkit, NASA, Unsplash y Wikimedia. `h8_lines.py` une los tramos TIGER/Line en polilíneas. Revisión: `mezcla_video.py`. Créditos (`creditos_h87.py`) y entrega (`terminar_h87.sh`, `split4.py`, `encode_optimizado.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado, registros de Flickr, LoC, NASA, Mixkit y Unsplash, derechos de la LoC, carreteras (`lines.json`, `closed.json`) y trayectorias de huracanes (`tracks.json`). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx23.py`:

- **Franja:** el Golfo, la playa, la duna, la carretera y el humedal; el lomo firme; la arena sacada del lomo; la costa que retrocede.
- **Ciclo:** tormenta → se rompe → Texas paga → se reabre.
- **Marejada:** el agua que sube contra una casa en pilotes y una persona (7 pies con Chantal, más de 12 con Ike).
- **Viento, permisos y años:** el viento en Galveston y en la playa, el canje de acres del permiso, los años que pasan.
- **Evacuación de Rita**, **placa histórica** (recreación) y **la mitad de las familias** que volvió en 2009.
- **El dinero que pasa de largo:** Bolívar, la planta de gas y la playa, con 0 $ en las 20 millas.
- **Dique**, **precio por milla**, **cargas de camión** de la playa nueva y **de quién era cada dólar**.

## Entrega

- **Duración:** 17:19 (31.161 fotogramas a 30 fps), igual que la locución. Voz a −14,0 LUFS integrados;
  pista de música a −34,3 LUFS y efectos a −37,5 LUFS (medidos en los stems antes de normalizar).
- **Ritmo:** 326 planos. En los primeros 30 s, 12 planos (uno cada 2,5 s); después, 3,2 s de media y 8,6 s
  el más largo. Video 103 s, fotos 528 s y gráficos 408 s: el video es el 16 % de fotos y video, porque manda
  lo que dice la voz (periódicos, mapas, documentos y fotos del lugar), no una cuota de video.
- **4 partes en máxima calidad:** 303,5 · 297,4 · 301,7 · 299,1 MiB (H.264 CRF 20 + AAC), cortadas en
  fotogramas clave para unirlas sin recodificar.
- **Archivo único optimizado:** 339 MB, H.264 High 1080p a 2400 kb/s en 2 pasadas, hecho a partir de las partes
  (PSNR frente a las partes: 42–46 dB).
- **Revisión antes del render:** unos 20 planos cambiados (marcas, matrículas, nombres de barcos, imágenes que
  no correspondían a la frase y repeticiones cercanas), 16 ids de Unsplash mal copiados y la cifra de Chantal
  («HASTA 7 PIES»), que se corrigió volviendo a renderizar solo el segmento 270–360 s.
