# Puente abrelatas — el puente de Gregson Street (Durham)

Documental de 18:29 para YouTube, en español, sobre el puente de ferrocarril de Gregson Street en Durham (Carolina del
Norte), el «abrelatas» que abre el techo de los camiones de mudanza: el puente de 1940 con 11 pies y 8 pulgadas, la
norma de 1973, la viga de choque, los carteles, el láser, el semáforo y el letrero «Overheight Must Turn» de 2016, la
obra de 2019 que lo subió 8 pulgadas con doce gatos hidráulicos, la pendiente de la vía hasta el cruce de Duke Street,
los choques que siguieron (casi 190 grabados por Jürgen Henn desde 2008), el caso de Houston y la ley de los 14 pies.

Es el primer episodio con los ajustes que pidió Ali en noviembre de 2026 (también guardados en la skill
`editor-videos-youtube-ali`):

- los dos primeros minutos, más dinámicos: un plano cada 2,2 s, casi todo video;
- 50 % fotos y 50 % video: hay muchos más clips reales (Mixkit *videoFree* y Freepik gratis sin IA); en este episodio
  el video ocupa el 60 % del tiempo de foto + video (`tools/mezcla_video.py`);
- sin tarjetas «Capítulo N»: cada sección abre con una portada sin número sobre un clip que sigue corriendo
  (`portada()` en `edit/timeline.py`).

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor, `timeline.py` (346 planos anclados a las palabras de `data/words.json`) y `gfx17.py`, los diagramas de este episodio: el puente visto de lado con la viga de choque y camiones que caben, chocan o se quedan encajados (recreaciones), alturas en pies y metros, el plano de Gregson Street con carteles, láser, semáforo, GPS y la barra con cadenas, el letrero luminoso, los gatos hidráulicos y el balasto, la pendiente hasta Duke Street, el colector, el reparto de la propiedad, la factura, contadores y la comparación con Houston. `durham()` dibuja el centro de Durham con las calles y la vía de The National Map. `audio.py` tiene los efectos de este episodio y `score.py` la banda sonora original (`SCORE_SEED=118`). `thumbs_pa.py` hace las miniaturas. |
| `tools/` | Búsqueda y descarga (Mixkit con `mk.py`/`mklic.py`, Flickr, Library of Congress, Wikimedia), hojas de contacto de los clips de Freepik (`fpsheet.py`), comprobación de derechos de la LoC (`locrights.py`), `usgs.py`, `mezcla_video.py`, `frames.py`, créditos y entrega (`terminar_pa.sh`). |
| `data/` | Transcripción (y `retx.json` con tres tramos retranscritos), guion, clips elegidos, registro de los clips de Freepik, mapa de música y las capas de calles y vías de Durham (`map/`, coordenadas redondeadas a 5 decimales). |
| `entrega/` | Descripción de YouTube. |

## Material y licencias

- Clips de video: Mixkit (solo *Stock Video Free License*) y Freepik (licencia gratuita, sin IA, con atribución).
  Las descargas de Freepik tienen un límite por cuenta: solo se usaron los clips que se pudieron bajar.
- Fotos: Flickr con CC BY 2.0, CC0 o dominio público (Metropolitan Transportation Authority, NCDOT, Warren LeMay,
  Paul Sableman…) y Library of Congress (FSA/OWI, Carol M. Highsmith). Se descartaron las de la LoC con derechos
  restringidos y las fotos con logotipos de empresas de alquiler.
- No se usó metraje real de los choques (los videos de 11foot8 son de Jürgen Henn): los choques son recreaciones.
- Música: banda sonora original sintetizada.

## Regenerar

```bash
python3 tools/fetch_tiles.py assets/map 8:-84.4,33.7,-75.4,36.7
# capas USGS de Durham en assets/map/pa/ (ver data/map/ y tools/usgs.py)
SCORE_SEED=118 python3 edit/score.py assets/score 42.8 113.4 101.1 131.0 164.8 150.1 119.6 213.6 88.6
python3 edit/audio.py out/mix.wav
RENDER_CRF=20 python3 edit/render.py out/video_noaudio.txt --workers 4 --seg 90
PY=python3 bash tools/terminar_pa.sh PID_RENDER Puente_Abrelatas 33279
```

## Entrega (29 de noviembre de 2026)

- 4 partes en máxima calidad (CRF 20): 319,6 · 316,7 · 317,8 · 314,8 MiB, 33 279 fotogramas en total, voz a −14,0 LUFS.
- Archivo único optimizado (H.264 High, 2 pasadas a 2400 kb/s): 344 MiB, 1109,3 s; PSNR frente a las partes, por
  número de fotograma, entre 37 y 46 dB.
- Miniaturas, descripción y créditos completos en `entrega/` (las miniaturas no se suben al repositorio).
