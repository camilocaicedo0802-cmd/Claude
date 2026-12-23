# Locomotora de Village Creek

Documental de 19:01 para YouTube, en español (video 27), sobre la máquina 642 del Texas & Pacific, que cayó a
Village Creek (Arlington, Texas) el 15 de marzo de 1885, cuando el puente de madera se partió bajo un tren de
pasajeros que iba de Fort Worth a Dallas. Repasa:

- el cruce hoy: West Division Street, el estadio del Mundial 2026 y el puente de tren sobre un arroyo café;
- el primer puente, hecho a la carrera por la fecha límite del estado, los hombres que caminaban la vía, la huelga
  de 1885 y los apoyos de madera que nadie terminó;
- el domingo de lluvia: el tren de cinco vagones, el maquinista Lyman Roach y el fogonero Habeck;
- la caída, la salida de Roach por el vagón del equipaje, el rescate, el cuerpo de Habeck media milla arroyo abajo
  y la caja fuerte que no apareció;
- los intentos de sacar la máquina a mano, el lodo y la chimenea que se asomaba cuando bajaba el arroyo;
- 1929: los obreros del puente nuevo que se toparon con la locomotora y la dejaron ahí;
- Charles Stockman, la chimenea y el pozo en el que debajo no había nada;
- la chatarra de la Segunda Guerra Mundial, la revista del ferrocarril de 1955, la represa en plena sequía y el plan
  de un hotel en Fort Worth;
- «te toca a ti»: el magnetómetro que nadie ha usado ahí, las reglas del ferrocarril (25 pies con vigilante, 15 sin
  excavadoras) y el puente de 1929 justo al lado; y la respuesta: la primera vez no pudo, la segunda no le convenía,
  porque lo que había que cuidar era el puente.

Sigue las instrucciones de diciembre de 2026 de la skill `editor-videos-youtube-ali`: intro rápida, después un plano
cada 3–4 s, lo que se ve corresponde con lo que dice la voz, y portadas sin número en vez de tarjetas «Capítulo N».

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 335 planos anclados a las palabras de `data/words.json` (`timeline.py` = `data/tl_head.py` + `data/tl_body.py`). `gfx25.py` tiene los diagramas del episodio (ver abajo). `maps.py` añade los mapas `vc_us`, `vc_reg`, `vc_loc`, `vc_air` y `vc_close`. `audio.py` tiene los efectos del episodio (lluvia, crecida, crujidos, caída, pala, magnetómetro) y `score.py` la banda sonora original. `thumbs_vc.py` hace las miniaturas. `mids2.py` arma las hojas de revisión con las palabras que dice la voz en cada plano. |
| `tools/` | Búsqueda y descarga: Library of Congress, Chronicling America (`ca.py`, `cacrop.py`), Flickr, NAIP (`naip.py`), Servicio de Parques (`npscut.sh`) y Unsplash. Créditos (`creditos_vc.py`) y entrega (`terminar_vc.sh`, `split4.py`, `encode_optimizado.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado, registros de Flickr, LoC, Chronicling America, Servicio de Parques y Unsplash, la vía del Texas & Pacific (`lines.json`) y el cauce de Village Creek (`creek_line.json`). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx25.py` (todos rotulados ESQUEMA o RECREACIÓN):

- **El cruce en corte** (`section`): el puente de madera, la madera podrida, los apoyos, la crecida, la mañana del
  domingo, el tren que se acerca, la caída, la salida de Roach, el rescate con cuerdas, la locomotora inclinada,
  oxidada y enterrada, el lodo que se corre, el puente de 1929 y el cruce de hoy con el fantasma de la máquina.
- **El tren** (`consist`), **el recuento de los siete del personal del tren** (`crew7`), **el vagón del equipaje** con la caja fuerte
  (`baggage`) y **el pozo de Stockman** (`pit`: la chimenea y «debajo: nada»).
- **El plano desde arriba** (`plan`): zonas de búsqueda, las distancias de 25 y 15 pies a los rieles y el magnetómetro
  (ruido del acero y del tren, golpe de señal).
- **El mismo día** (`same_day`), **los dueños del ferrocarril** (`owners`), **la revista de 1955** (`magazine`),
  **la represa** (`dam`) y **el plan del hotel** (`hotel`).

## Entrega

(se completa al terminar)
