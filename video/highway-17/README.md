# Highway 17

Documental de 18:15 para YouTube, en español (video 26), sobre la State Route 17 de California, la carretera de
montaña de 26 millas entre Santa Cruz y Los Gatos. Repasa:

- la curva Valley Surprise, el muro de concreto del medio, la falta de orilla y la culpa que siempre se lleva «el de
  afuera»;
- la carretera vieja de 1921 (20 mi/h, «la carretera embrujada»), la nueva de 1940 y el tren que no volvió;
- el tercer carril para rebasar en los dos sentidos («el carril suicida», «Blood Alley») y el muro que lo reemplazó;
- una mañana de lluvia en enero: el muro que rebota los carros al tráfico de atrás («pinball»), la patrulla y los meses de lluvia;
- el valle de los chips, los que cruzan a diario, la cámara de un vecino y el terremoto de Loma Prieta (1989);
- la Laurel Curve: el hueco en el muro, los choques de frente, el cierre de 2012 y el paso de los pumas de 2023;
- el programa Safe on 17 (1999) y la noche del 31 de diciembre de 2005 en que murió el teniente Michael Walker;
- la nieve de 2023, los meses con más heridos, el lado de Santa Clara y la pandemia de 2020 (de 279 a 143 choques
  con heridos o muertos), con la conclusión del piloto automático.

Sigue las instrucciones de diciembre de 2026 de la skill `editor-videos-youtube-ali`: intro rápida, después un plano
cada 3–4 s, lo que se ve corresponde con lo que dice la voz, y portadas sin número en vez de tarjetas «Capítulo N».

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 352 planos anclados a las palabras de `data/words.json` (`timeline.py` = `data/tl_head.py` + `data/tl_body.py`). `gfx24.py` tiene los diagramas del episodio (ver abajo). `maps.py` añade los mapas `h7_us`, `h7_reg`, `h7_loc` y `h7_sum`. `audio.py` tiene los efectos del episodio (lluvia, roces contra el muro, frenazos, tráfico, viento) y `score.py` la banda sonora original. `thumbs_h17.py` hace las miniaturas. |
| `tools/` | Búsqueda y descarga: Library of Congress, Flickr, Mixkit, NASA y Unsplash. `h7_lines.py` une los tramos TIGER/Line de la 17, la 9 y la Old Santa Cruz Highway. `stereo_crop.py` recorta las estereoscópicas. Créditos (`creditos_h17.py`) y entrega (`terminar_h17.sh`, `split4.py`, `encode_optimizado.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado, registros de Flickr, LoC, NASA, Mixkit y Unsplash, y las carreteras (`lines.json`). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx24.py` (todos rotulados ESQUEMA o RECREACIÓN):

- **La curva** vista desde arriba: el muro, la orilla casi inexistente, el peralte que empuja hacia el muro, carros
  que lo rozan y dejan marcas, el rebote al carril de al lado y la mañana de lluvia con las luces de freno.
- **Peralte** en corte, **la orilla** de una autopista normal frente al muro de la 17 y **el tercer carril** (de la
  pelea por el hueco al muro que separa los sentidos).
- **Laurel Curve:** el hueco en el muro, el choque de frente, el cierre con concreto, la vuelta en U y el paso de los pumas.
- **Uno de cada N**, **el año de lluvia**, **las cuatro causas**, **el simulador de Nueva Zelanda** y la camiseta «EFD».
- **La noche de 2005** (bengalas, patrulla y camión de Caltrans; el derrape termina en negro, sin mostrar el
  impacto), **la bandera a media asta** y **el letrero del memorial**.
- **La cámara del tráfico**, **el registro del carro** con el dólar de Safe on 17, **las curvas que se cortaron** y
  **el límite de 20 mi/h** de 1921.

## Entrega

- **Archivos:** 4 partes en máxima calidad de 334,6, 332,5, 327,5 y 330,7 MiB (8.235 + 8.247 + 8.196 + 8.181
  fotogramas) y el archivo único optimizado H.264 1080p de 340 MiB, con 35–46 dB de PSNR frente a las partes.
  Decodifican sin errores al principio y al final.
- **Duración:** 18:15 (32.859 fotogramas a 30 fps), igual que la locución. Pista de música a −34,2 LUFS y efectos
  a −36,5 LUFS (medidos en los stems antes de normalizar); voz a −14,0 LUFS en el archivo final.
- **Ritmo:** 352 planos. En los primeros 30 s, 14 planos (uno cada 2,1 s); después, 3,2 s de media y 8,1 s el más
  largo. Video 92 s, fotos 612 s y gráficos 392 s: el video es el 13 % de fotos y video, porque manda lo que dice
  la voz (fotos reales de la 17 del USGS, mapas, diagramas y fotos del lugar), no una cuota de video.
- **Revisión antes del render:** unos 35 planos cambiados: marcas (Logitech, Blaupunkt, Banana Republic, notificaciones
  de WhatsApp y Twitter, un banco en un clip nocturno, Apple Park), letreros de otros lugares (Los Angeles, Estes Park),
  una patrulla británica, fotos que no correspondían a la frase, una foto probablemente hecha con IA y dos montajes
  de producto de una marca; dos mapas corregidos y un plano de menos de 0,6 s.
- **Material real de la 17:** las fotos del USGS del terremoto de Loma Prieta (1989) muestran el muro del medio y los
  derrumbes cerca de Summit Road; «Snow Over 17» (Flickr, CC BY 2.0) muestra la nieve sobre la carretera.
- **Persona real:** el teniente Michael Walker aparece solo con su nombre, la recreación de la noche y el letrero del memorial.
