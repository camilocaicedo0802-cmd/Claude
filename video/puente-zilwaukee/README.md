# Puente Zilwaukee

Documental de 17:37 para YouTube, en español (vídeo 23), sobre el puente Zilwaukee de la I-75 en Michigan. Repasa:

- el puente de 125 pies sobre el río Saginaw, en una de las zonas más planas del estado;
- el levadizo de 1960, el único de toda la I-75, que detuvo la interestatal durante 28 años;
- el carguero alemán que chocó con el levadizo atorado abierto antes de estrenarse, y el barco de piedra caliza de 1967;
- la noche del 28 de agosto de 1982: el tramo de 300 pies que se inclinó sobre el pilar 11;
- el recibo de cargas de esa noche y los informes de la Oficina de Auditoría del Congreso (1983, 1984 y 1988);
- el contrato roto en 1983, la reparación (suelo congelado, base nueva, gatos gigantes) y la apertura de 1987;
- las obras de 2008, la broca que topó con el acero y el informe independiente de 2016;
- la empresa que vigilaba al constructor y a la vez le aconsejaba.

Sigue los ajustes de noviembre de 2026 de la skill `editor-videos-youtube-ali`:

- **Inicio:** los dos primeros minutos tienen 49 planos, uno cada 2,4 s; el más largo dura 5,3 s.
- **Foto y video:** el video ocupa el 60,5 % del tiempo de foto + video, según `tools/mezcla_video.py`. El mínimo es 45 %.
- **Sin tarjetas «Capítulo N»:** cada sección abre con una portada sin número sobre un clip que sigue corriendo.

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 290 planos anclados a las palabras de `data/words.json` (`timeline.py` = `data/tl_head.py` + `data/tl_body.py`). `gfx21.py` tiene los diagramas del episodio (ver abajo). `maps.py` añade los mapas `zw_us`, `zw_mi` y `zw_sag`. `audio.py` tiene los efectos del episodio y `score.py` la banda sonora original (`SCORE_SEED=123`). `thumbs_zw.py` hace las miniaturas. |
| `tools/` | Búsqueda y descarga: Library of Congress, Flickr, Mixkit, Unsplash, USGS, la API de imágenes de la NASA (`nasa.py`, `dvget.py`) y la API de videos del Servicio de Parques. Recortes: `cortes_zw.sh` (lista en `data/cortes_video.txt`). Revisión: `zwcheck.py`, `mezcla_video.py`. Créditos (`creditos_zw.py`) y entrega (`terminar_zw.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado, registros de Flickr, Wikimedia, LoC y Unsplash, derechos de la LoC (`locrights.txt`) y las vías I-75 e I-675 de The National Map (`map/`). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx21.py`:

- **Perfil:** por qué el puente sube 125 pies (los cargueros) y el levadizo bajo de 1960.
- **Levadizo:** abierto, filas de autos de día y de noche, atorado con el carguero, el barco de piedra caliza y la última vez que bajaron las barreras.
- **El tramo:**
  - piezas de 160 toneladas, una a cada lado, y la grúa pórtico de 1000 toneladas;
  - la noche del 28 de agosto de 1982 y el tramo inclinado (escala exagerada);
  - los bloques de concreto que revientan y el pilar desplazado con la base rota;
  - el invierno torcido y la regla gigante sobre un dedo.
- **Otros:**
  - el recibo de cargas de esa noche (+25 %) y los cables provisionales;
  - los costes y quién los pagaba (90 % Washington);
  - el suelo congelado y la base nueva;
  - la sección de viga (tendones, óxido, sal, planos, taladro, gatos);
  - el organigrama estado → vigilante → constructor y los dos puentes gemelos.

## Material y licencias

- **Fotos del puente:**
  - Flickr, CC BY 2.0: Dane, Saginaw Future Inc. y Chris Chan.
  - Wikimedia Commons: Chris Rycroft (CC BY 2.0) y Notorious4life (CC0).
  - Varias búsquedas de Wikimedia quedaron bloqueadas por su política de robots; esas fotos no se usaron, y no se forzó el acceso.
- **Fotos de época:** Library of Congress. Se revisaron los derechos de cada una y se descartaron las marcadas «None», «not evaluated» o «Publication may be restricted».
- **Video:**
  - **NASA (dominio público):** un puente levadizo que se abre en Florida, remolcadores y barcazas, obras, grúas, quitanieves y trabajo nocturno. Se rotula «Imagen ilustrativa · NASA», y el levadizo «otro puente».
  - **Servicio de Parques Nacionales:** paisajes de Michigan (Sleeping Bear Dunes y otros). Se rotula «Imagen ilustrativa».
  - **Mixkit:** solo la licencia *videoFree*.
  - Un clip de la NASA con el logotipo de Artemis visible se quitó del montaje.
- **Fotos de documentos, dinero y policía:** Unsplash (licencia Unsplash).
- **Recreaciones:** el tramo, el levadizo, los bloques, la base, los cables y el recibo son recreaciones animadas. Los informes de auditoría se muestran resumidos y en paráfrasis.
- **Música:** banda sonora original sintetizada.

## Regenerar

```bash
python3 tools/natural_earth.py assets/map zw -106.5,24.0,-74.5,49.0
python3 tools/fetch_tiles.py assets/map 6:-106.5,24.0,-74.5,49.0 9:-87.8,41.4,-81.3,46.8 12:-84.30,43.30,-83.50,43.80
B=-84.30,43.30,-83.50,43.80
python3 tools/usgs.py https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer 6 $B assets/map/zw/nhd_flow.geojson
python3 tools/usgs.py https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer 9 $B assets/map/zw/nhd_area.geojson
python3 tools/usgs.py https://carto.nationalmap.gov/arcgis/rest/services/transportation/MapServer 29 $B assets/map/zw/r_29.geojson
python3 tools/usgs.py https://carto.nationalmap.gov/arcgis/rest/services/transportation/MapServer 30 $B assets/map/zw/r_30.geojson
SCORE_SEED=123 python3 edit/score.py assets/score 62.35 93.21 158.73 128.25 160.5 144.16 108.14 181.69 75.9
python3 edit/audio.py out/mix.wav
RENDER_CRF=20 python3 edit/render.py out/video_noaudio.txt --workers 4 --seg 90
PY=python3 bash tools/terminar_zw.sh PID_RENDER Puente_Zilwaukee 31702
```

El montaje elige los clips de cada tema entre los archivos que existen (`C()` en `tl_body.py`). Si falta un clip, cambia qué plano recibe cada uno: hay que cortar todos los de `data/cortes_video.txt` antes de revisar o renderizar.

## Entrega (10 de diciembre de 2026)

| Archivo | Tamaño | Duración | Fotogramas |
| --- | --- | --- | --- |
| `Puente_Zilwaukee_parte_1_de_4.mp4` | 312,0 MiB | 4:17,5 | 7726 |
| `Puente_Zilwaukee_parte_2_de_4.mp4` | 310,6 MiB | 4:22,0 | 7860 |
| `Puente_Zilwaukee_parte_3_de_4.mp4` | 312,1 MiB | 4:33,8 | 8215 |
| `Puente_Zilwaukee_parte_4_de_4.mp4` | 309,1 MiB | 4:23,4 | 7901 |
| `Puente_Zilwaukee_1080p_optimizado.mp4` | 328,4 MiB (344 MB) | 17:36,8 | 31702 |

- Las 4 partes suman 31702 fotogramas, lo mismo que el archivo optimizado y la locución (1056,73 s).
- 1920×1080 a 30 fps, H.264 + AAC. Voz integrada a −14,0 LUFS (LRA 2,4 LU).
- Inicio y final de cada archivo decodificados sin errores.
- PSNR del optimizado frente a cada parte (450 fotogramas del centro): 38,5 / 43,1 / 42,0 / 42,5 dB.
- Render: 21:17–22:30 UTC con 4 procesos (≈9,5 fps). Partes y optimizado listos a las 23:08 UTC.
