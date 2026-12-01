# Foothills Parkway

Documental de 18:50 para YouTube, en español (vídeo 20), sobre la Foothills Parkway de Tennessee. El Congreso la
aprobó en 1944 y, más de ochenta años después, tiene asfalto a un lado, asfalto al otro y unas 33 millas de bosque
en medio. Cuenta varias etapas:

- la Blue Ridge Parkway que Tennessee perdió en 1934;
- las tierras compradas o expropiadas en los años cincuenta;
- las dos puntas que no se tocaban;
- el eslabón perdido de menos de dos millas;
- la roca con pirita que soltaba ácido y tumbaba los muros;
- los puentes que pasaron por encima de la ladera (el puente 2, con 92 piezas);
- la apertura de 2018, el cierre por obras de 2022;
- el centro, que sigue sin una piedra.

Sigue los ajustes que pidió Ali en noviembre de 2026 (guardados en la skill `editor-videos-youtube-ali`):

- los dos primeros minutos, más dinámicos: 43 planos, uno cada 2,8 s, con un 64 % de video;
- 50 % fotos y 50 % video: el video ocupa el 54 % del tiempo de foto + video (`tools/mezcla_video.py`);
- sin tarjetas «Capítulo N»: cada sección abre con una portada sin número sobre un clip que sigue corriendo.

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 302 planos anclados a las palabras de `data/words.json`. `gfx19.py` tiene los diagramas de este episodio (ver lista abajo). `audio.py` tiene los efectos de este episodio y `score.py` la banda sonora original (`SCORE_SEED=120`). `thumbs_fp.py` hace las miniaturas. |
| `tools/` | Herramientas de búsqueda y descarga: Library of Congress (`loc.py`, `locrights.py`), Flickr, Mixkit, Unsplash y USGS. `npscut.sh` recorta los videos del Servicio de Parques: quita los subtítulos quemados y los pasa a 1080p30. También: `mezcla_video.py`, `frames.py`, créditos y entrega (`terminar_fp.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado (`used.json`) y de los videos del NPS (`nps_used.json`), ids elegidos y las capas del mapa (`map/`, con coordenadas redondeadas a 5 decimales). Las capas son: el trazado de la parkway (The National Map, USGS), las carreteras de la zona y los límites de GRSM y BLRI (NPS). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx19.py`:

- la ladera en corte: cortar y rellenar, la pirita sellada, el ácido con la lluvia, los muros que ceden y los puentes sobre pilares;
- la receta del ácido (pirita + aire + lluvia);
- el puente 2 por voladizos, con la máquina que camina y las 92 piezas;
- la S vista desde arriba;
- los tres pedazos y el corredor de 1.000 pies;
- la casa sin puerta;
- la línea de tiempo, las barras de costos, los 14 presidentes y la Luna frente al teléfono;
- la lista de 2022;
- los mapas: tramos reales de USGS, el hueco y la ubicación aproximada del eslabón perdido.

## Material y licencias

- Video:
  - Servicio de Parques Nacionales (Great Smoky Mountains NP, obra del gobierno federal): «The History of Foothills
    Parkway», «Fall B-roll», «Monitoring Climate Change in the Smokies» y «Parking Norms». Se recortaron los
    rótulos, las entrevistas y los planos con marcas comerciales visibles.
  - Mixkit: solo clips con *Stock Video Free License*.
- Fotos:
  - Great Smoky Mountains NP en Flickr (marca de dominio público).
  - Library of Congress: Carol M. Highsmith, FSA/OWI, Harris & Ewing y HABS/HAER. Se revisaron los derechos de cada
    foto y se cambió una foto de HAER que era copia de otra fuente.
  - Flickr con CC BY 2.0 o CC0, y Unsplash.
- No hay material libre de la obra en la ladera por dentro: el corte, el ácido y el montaje de los puentes son
  recreaciones animadas. La ubicación del eslabón perdido en el mapa es aproximada.
- Música: banda sonora original sintetizada.

## Regenerar

```bash
SCORE_SEED=120 python3 edit/score.py assets/score 50.7 101.7 139.3 153.5 168.5 181.4 132.6 106.5 155.8
python3 edit/audio.py out/mix.wav
RENDER_CRF=20 python3 edit/render.py out/video_noaudio.txt --workers 4 --seg 90
PY=python3 bash tools/terminar_fp.sh PID_RENDER Foothills_Parkway 33899 149.0 153.6
```

## Entrega (1 de diciembre de 2026)

- 4 partes en máxima calidad (CRF 20): 334,6 · 333,8 · 333,9 · 331,2 MiB, 33 899 fotogramas, voz a −14,0 LUFS
  (música −34,3 y efectos −35,7 LUFS en los stems).
- Archivo único optimizado (H.264 High): 351 MiB, 1130,0 s; PSNR frente a las partes, por número de fotograma,
  entre 33 y 37 dB.
- El render se cayó una vez por un error del diagrama de la ladera (el relleno al empezar la animación); se
  corrigió, se probaron todos los gráficos y mapas cada 0,1 s y se reanudó desde los trozos ya hechos.
- Miniaturas, descripción y créditos completos enviados a Ali.
