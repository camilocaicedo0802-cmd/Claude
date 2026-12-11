# Wabash Tunnel

Documental de 17:33 para YouTube, en español (video 24), sobre el Wabash Tunnel de Pittsburgh. Repasa:

- el túnel de un solo carril bajo Mount Washington que sale frente al río Monongahela, donde quedan dos pilares sin puente;
- la apertura sin ceremonia del 27 de diciembre de 2004 como carril de carpool, con 150 carros al día en vez de 4500;
- el ferrocarril de George Gould (1901–1904), Carnegie, J. P. Morgan y U.S. Steel;
- el 19 de octubre de 1903: la grúa que cayó al unir las dos mitades del puente (10 muertos) y Henry Guessett en noviembre;
- el pánico de 1907, la quiebra de 1908, el fin de los trenes y el puente desmontado en 1948 (Frank Kosar);
- tres intentos de reabrirlo: la carretera de 1931, el Skybus de los años 70 y el puente nuevo de los 90;
- el dinero federal como un contrato de renta: cerrar antes de tiempo obligaba a devolver lo que faltaba;
- el cierre del 30 de noviembre de 2026, con 1500 carros al día, por Pittsburgh Regional Transit.

Sigue las instrucciones de diciembre de 2026 de la skill `editor-videos-youtube-ali` (notas de voz que Ali reenvió):

- **Ritmo:** solo la intro va rápida (16 planos en los primeros 30 s, uno cada 1,9 s). Después, una media de 3,5 s por plano.
- **Relevancia antes que video:** lo que se ve corresponde con lo que dice la voz. Se muestran los periódicos reales de
  1901–1908 aunque sean estáticos, y las fotos reales del túnel, los pilares y la estación. No hay cuota de video
  (14,9 % del tiempo de foto + video, según `tools/mezcla_video.py`).
- **Sin tarjetas «Capítulo N»:** cada sección abre con una portada sin número.

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 310 planos anclados a las palabras de `data/words.json` (`timeline.py` = `data/tl_head.py` + `data/tl_body.py`). `gfx22.py` tiene los diagramas del episodio (ver abajo). `maps.py` añade los mapas `wb_us`, `wb_pa` y `wb_pgh`. `audio.py` tiene los efectos del episodio y `score.py` la banda sonora original (semilla por defecto, 7). `thumbs_wb.py` hace las miniaturas. |
| `tools/` | Búsqueda y descarga: Chronicling America (`ca.py`, `cacrop.py`), Library of Congress (`loc.py`, `locq.py`, `locthumbs.py`, `locrights.py`), Flickr, Mixkit, Unsplash y USGS (`usgs.py`). Revisión: `mezcla_video.py`. Créditos (`creditos_wb.py`) y entrega (`terminar_wb.sh`, `split4.py`, `encode_optimizado.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado, registros de Flickr, LoC, Mixkit, Unsplash y Chronicling America, y los derechos de la LoC (`locrights.txt`, `locrights2.txt`). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Los datos de calles y ríos de Pittsburgh (`assets/map/wb/`, 16 MB: National Hydrography Dataset y National
Transportation Dataset de The National Map) no se suben; se bajan con `tools/usgs.py`.

Diagramas de `gfx22.py`:

- **Perfil:** el túnel, el río y los pilares hoy; las dos mitades del puente de 1903; el tren de 1904; el puente
  desmontado en 1948; el puente nuevo de los 90 que nunca se hizo.
- **Carril:** un solo carril con barreras, el sentido de la mañana y de la tarde, el carpool (2+) y el fin del carpool (2017).
- **La grúa de 1903:** la carga que sube desde la barcaza y la caída de la parte de arriba.
- **Cajones de cimentación** hasta la roca, 80 pies bajo el fondo del río.
- **Escalera sin casa:** el túnel es la escalera; el puente, la casa que falta.
- **Carros:** los 4500 esperados frente a los 150 reales, Wabash frente a Fort Pitt y Squirrel Hill.
- **Contrato de renta:** los años que la obra tenía que funcionar y lo que faltaba por devolver.
- **Intentos:** 1931, años 70, años 90 y 2026, con la pieza que faltó en cada uno.
- **Otros:** los ventiladores y la electricidad, los 87 autobuses guardados a oscuras, las cuentas de abrir y cerrar,
  y la lista final de piezas que faltaron.

## Material y licencias

- Fotos reales del túnel y de los pilares: Flickr (CC BY 2.0 y CC0).
- Fotos de época: Library of Congress (Detroit Publishing, HABS/HAER, FSA, Highsmith y retratos) tras revisar el
  `rights_advisory` de cada una. Se descartaron 11 con derechos dudosos.
- Doce periódicos reales de Chronicling America (1901–1908), recortados por el titular.
- El Skybus: San Diego Air & Space Museum (sin restricciones conocidas).
- Clips de Mixkit (solo `videoFree`) y fotos de Unsplash, rotulados «Imagen ilustrativa».

## Audio

Banda sonora original de 9 piezas (`score.py`), una por sección, con la ganancia de cada una ajustada a `-27.5 - LUFS`.
Medidas de la mezcla: voz −14 LUFS en el archivo final, música −34,4 LUFS y efectos −35,9 LUFS.
