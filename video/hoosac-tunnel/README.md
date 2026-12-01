# Hoosac Tunnel

Documental de 18:20 para YouTube, en español (vídeo 21), sobre el incendio del pozo central del túnel Hoosac, en Massachusetts. Repasa:

- el pozo que hoy ventila el túnel, junto al pueblo de Florida;
- el túnel de casi cinco millas, empezado en 1851, y el atajo del pozo central;
- el pueblo de cabañas de los mineros irlandeses y la nitroglicerina;
- el pozo de 580 pies en otoño de 1867;
- Thomas Mallory, colgado de una viga;
- la lámpara de nafta y el incendio del 19 de octubre de 1867;
- Mallory bajando atado a una cuerda;
- el agua que subía 16 pies al día;
- los despidos, y la fiesta del ferrocarril diez días después;
- un invierno con trece hombres sin enterrar;
- el pozo vaciado en octubre de 1868;
- la escalera a la que le faltaban 75 pies;
- la balsa de los seis primeros;
- la piedra de 2013.

Sigue los ajustes que pidió Ali en noviembre de 2026 (guardados en la skill `editor-videos-youtube-ali`):

- los dos primeros minutos son más dinámicos: 45 planos, uno cada 2,7 s, con un 69 % de video;
- 50 % fotos y 50 % video: el video ocupa el 54 % del tiempo de foto + video (`tools/mezcla_video.py`);
- sin tarjetas «Capítulo N»: cada sección abre con una portada sin número sobre un clip que sigue corriendo.

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 293 planos anclados a las palabras de `data/words.json`. `gfx20.py` tiene los diagramas del episodio (ver la lista de abajo). `maps.py` añade los mapas `ht_ma` (Massachusetts) y `ht_hm` (monte Hoosac). `audio.py` tiene los efectos del episodio y `score.py` la banda sonora original (`SCORE_SEED=121`). `thumbs_ht.py` hace las miniaturas. |
| `tools/` | Herramientas de búsqueda y descarga: Library of Congress (`loc.py`, `locrights.py`), Wikimedia (`wmlist.py`, `wmpick.py`, `wmvget.py`), Flickr, Mixkit, Unsplash, USGS y la API de videos del Servicio de Parques. Herramientas de recorte: `npscut.sh` y `stereo_nypl.py`, que se queda con la mitad izquierda de las estereografías de la NYPL. Revisión: `clipsheet.py`, `mezcla_video.py`, `frames.py`. Créditos y entrega (`terminar_ht.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado, videos del NPS usados, derechos de la LoC (`locrights.txt`) y las vías de The National Map (`map/`, con las coordenadas redondeadas a 5 decimales). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx20.py`:

- **El monte en perfil:** el túnel hoy, cómo se cavaba, el pozo en 1867, el encuentro de 1872 y la longitud.
- **El pozo en corte:**
  - la anatomía (casa de máquinas, cable y balde, bombas, escalera) y la profundidad;
  - el incendio y el derrumbe;
  - el humo, Mallory en la cuerda y el agua que sube;
  - el invierno y el vaciado;
  - la escalera corta y la balsa.
- **Otros:** la lámpara de nafta y la vela, el óvalo del pozo, Mallory en la viga, la piedra de granito y las tarjetas de periódico (en paráfrasis).

## Material y licencias

- **Fotos del túnel:** estereografías de la New York Public Library (colección Robert N. Dennis, h. 1870, dominio público) vía Wikimedia Commons, recortadas a una sola mitad. También postales y fotos de la Library of Congress; se revisaron los derechos de cada una y se descartaron las marcadas «not evaluated» o «None».
- **Otras fotos:** Flickr (CC BY 2.0, CC0, marca de dominio público) y Unsplash.
- **Video:**
  - Servicio de Parques Nacionales: Keweenaw (minas de cobre), Great Basin (bocas de mina) y Steamtown (locomotoras de vapor y el hogar de una caldera). Son obras federales y se rotulan como imágenes ilustrativas.
  - Mixkit: solo la licencia *videoFree*.
  - Una locomotora saliendo de un túnel en Wyoming: Wikimedia Commons, CC BY 3.0.
- **Recreaciones:** no existe ninguna foto del incendio de 1867. El incendio, el agua, la balsa y la piedra son recreaciones animadas, y la piedra no reproduce los nombres reales.
- **Música:** banda sonora original sintetizada.

## Regenerar

```bash
python3 tools/natural_earth.py assets/map ht -75.5,41.2,-69.8,43.3
python3 tools/fetch_tiles.py assets/map 8:-75.6,40.3,-69.7,43.4 12:-73.22,42.59,-72.88,42.76
SCORE_SEED=121 python3 edit/score.py assets/score 48.4 150.5 146.7 140.2 98.6 198.7 156.6 123.1 93.2
python3 edit/audio.py out/mix.wav
RENDER_CRF=20 python3 edit/render.py out/video_noaudio.txt --workers 4 --seg 90
PY=python3 bash tools/terminar_ht.sh PID_RENDER Hoosac_Tunnel 32993
```

## Entrega (1 de diciembre de 2026)

- 4 partes en máxima calidad (CRF 20): 323,4 · 317,4 · 320,3 · 320,0 MiB, 32 993 fotogramas, voz a −14,0 LUFS
  (música −34,3 y efectos −35,7 LUFS en los stems).
- Archivo único optimizado (H.264 High): 342 MiB, 1099,8 s; PSNR frente a las partes, por número de fotograma,
  entre 37 y 41 dB de media.
- Antes del render se probaron todos los gráficos y mapas cada 0,1 s: el render terminó sin errores.
- Miniaturas, descripción y créditos completos enviados a Ali.
