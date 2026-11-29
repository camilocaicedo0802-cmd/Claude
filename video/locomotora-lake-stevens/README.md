# La locomotora de Lake Stevens

Documental de 17:46 para YouTube, en español, sobre la locomotora de engranajes que cayó a la ensenada norte de
Lake Stevens (Washington) entre 1911 y 1917. Cuenta el aserradero de los hermanos Rucker sobre pilotes (1907), el
estanque de troncos y el caballete, los frenos que fallaron, los incendios de 1918 y 1925, los niños de los años 20
que tocaban la campana, los buzos de los 80 que no vieron nada, la búsqueda con sonar de la Marina en julio de 1995,
los 14 pies de lodo y por qué la locomotora sigue ahí.

Sigue los ajustes que pidió Ali en noviembre de 2026 (guardados en la skill `editor-videos-youtube-ali`):

- los dos primeros minutos, más dinámicos: 50 planos, uno cada 2,4 s;
- 50 % fotos y 50 % video: el video ocupa el 52 % del tiempo de foto + video (`tools/mezcla_video.py`);
- sin tarjetas «Capítulo N»: cada sección abre con una portada sin número sobre un clip que sigue corriendo.

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor, `timeline.py` (315 planos anclados a las palabras de `data/words.json`) y `gfx18.py`, los diagramas de este episodio: la ensenada en corte con el aserradero, el caballete y una locomotora de engranajes que empuja vagones de troncos; los frenos que fallan y la caída; el lodo que la entierra capa a capa; el niño que toca la campana; los buzos de los 80; las sondas que tocan metal; la profundidad (35 pies de agua y 14 de lodo); la barcaza con grúa; el lodo sin oxígeno; el sonar (pasadas y pantalla); el mapa de la ensenada con las capas de USGS (`cove()`), y tarjetas (puertas cerradas, ¿de quién es?, Oregon, dinero). `audio.py` tiene los efectos de este episodio y `score.py` la banda sonora original (`SCORE_SEED=119`). `thumbs_ls.py` hace las miniaturas. |
| `tools/` | Búsqueda y descarga: Mixkit (`mk.py`, `mklic.py`), Flickr, Library of Congress (`loc.py`, `locrights.py`), Wikimedia Commons (`wmimg.py` para fotos, `wmvid.py` para buscar videos), DVIDS (`dvget.py` baja el mp4 de la página solo si dice PUBLIC DOMAIN; `dvcut.sh` corta tramos a 1080p30), USGS (`usgs.py`); hojas de contacto (`vsheet.py` para videos, `mkids_sheet.py`), `retx.py` (retranscribir tramos), `mezcla_video.py`, `frames.py`, créditos y entrega (`terminar_ls.sh`). |
| `data/` | Transcripción (`retx.json` con tres tramos retranscritos), guion, mapa de música, registros de DVIDS y de lo usado, ids elegidos y el contorno del lago y las calles de Lake Stevens (`map/`, The National Map, coordenadas redondeadas a 5 decimales). |
| `entrega/` | Descripción de YouTube y créditos completos. |

## Material y licencias

- Video: Mixkit (solo *Stock Video Free License*) y DVIDS (Departamento de Defensa de EE. UU., dominio público:
  buzos, lanchas y pantallas de otras misiones, rotulados «imagen ilustrativa»). Wikimedia limitó las descargas
  (429): los videos de la Marina se bajaron de DVIDS, su fuente original.
- Fotos: Library of Congress (Carol M. Highsmith, FSA/OWI y archivo de 1884–1922; se descartó una foto con
  derechos «None»), Wikimedia Commons (Lee Pickett, fotos CC0 de Lake Stevens), Flickr (CC BY 2.0, CC0, marca de
  dominio público, sin restricciones conocidas) y Unsplash.
- No existe material libre de la locomotora ni de la búsqueda de 1995: el accidente, el lodo, los buzos y el sonar
  son recreaciones animadas.
- Música: banda sonora original sintetizada.

## Regenerar

```bash
python3 tools/natural_earth.py assets/map ls -125,45.5,-119.5,49.5
python3 tools/fetch_tiles.py assets/map 10:-124.1,46.85,-120.5,49.0
# capas USGS de Lake Stevens en assets/map/ls/ (ver data/map/ y tools/usgs.py)
SCORE_SEED=119 python3 edit/score.py assets/score 44.3 69.7 111.9 126.0 122.4 183.5 126.6 210.0 87.2
python3 edit/audio.py out/mix.wav
RENDER_CRF=20 python3 edit/render.py out/video_noaudio.txt --workers 4 --seg 90
PY=python3 bash tools/terminar_ls.sh PID_RENDER Locomotora_Lake_Stevens 31976 154.4 159.2
```

## Entrega (29 de noviembre de 2026)

- 4 partes en máxima calidad (CRF 20): 316,6 · 314,5 · 317,5 · 312,8 MiB, 31 976 fotogramas, voz a −14,0 LUFS.
- Archivo único optimizado (H.264 High, 2 pasadas a 2400 kb/s): 331 MiB, 1065,9 s; PSNR frente a las partes, por
  número de fotograma, entre 32 y 43 dB.
- Miniaturas, descripción y créditos completos enviados a Ali.
