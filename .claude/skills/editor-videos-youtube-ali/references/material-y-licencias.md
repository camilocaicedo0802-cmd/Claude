# Material y licencias

El canal se monetiza: un reclamo de Content ID o una baja cuesta más que cualquier imagen. Ante la duda,
no se usa.

## Licencias aceptadas

| Aceptada | Condición |
| --- | --- |
| Dominio público (PD, Public Domain Mark) | Ninguna; se nombra la fuente en los créditos por cortesía. |
| CC0 | Ninguna. |
| Licencia Unsplash | Ninguna; se listan los autores en los créditos completos. Nunca Unsplash+ (de pago). |
| "No known copyright restrictions" (Flickr Commons, LoC) | Se nombra la institución. |
| United States Government Work | Se nombra la agencia. |
| CC BY 2.0 / 4.0 | **Atribución obligatoria**: autor, título, licencia con enlace y enlace a la foto, en la descripción (resumen) y en los créditos completos. |

Rechazadas siempre: CC BY-SA, cualquier NC o ND, "todos los derechos reservados", fotos sin licencia
clara, metraje de los videos de referencia, películas caseras sin licencia explícita.

## Comprobaciones de derechos que se hicieron en este chat

- **Library of Congress, tamaño:** `loc.py get` a veces baja solo 1024 px (Highsmith): pide 2600 px por IIIF, `https://tile.loc.gov/image-services/iiif/{svc}/full/2600,/0/default.jpg`. Comprueba también que el archivo no esté truncado (`Image.open(f).load()`): uno rompió las hojas de `mids.py`.
- **Library of Congress:** que el resultado sea "unrestricted" en la búsqueda solo significa que se puede
  ver en línea, no que esté libre. Para fotos posteriores a 1930 lee el campo `rights_advisory` del
  ítem (`<url>?fo=json`). La colección Vergara dice "Publication may be restricted": se quitó de Atlantic
  Avenue y se re-renderizó ese tramo. Carol M. Highsmith, Detroit Publishing, Bain, Harris & Ewing, HABS/HAER
  y todo lo anterior a 1930 son dominio público.
- **Library of Congress, comprobación en lote:** `tools/locrights.py ID…` imprime el `rights_advisory` de
  cada foto de `work/loc.json` (lento, en segundo plano). En Wabash Tunnel salieron 11 con «None», «not
  evaluated» o «Publication may be restricted» (sobre todo retratos y fotos de prensa de los años 30–60): se
  movieron a `assets/img/_restricted/` para que ningún plano las use por error.
- **Películas de archivo (Prelinger / Internet Archive):** aunque estén marcadas como dominio público,
  pueden recibir reclamos automáticos de quien subió la misma película. Se usaron poco y recortadas en
  I-80, Cumberland y Donner; en Atlantic Avenue no se usaron. La película del NPS de 1979 sobre Cumberland
  Gap se descartó porque su música tenía derechos reservados. Una película de Castle Films (1946) con © en
  pantalla, aunque marcada PD, se dejó fuera.
- **Música:** Kevin MacLeod (CC BY 4.0) se usó en los cuatro primeros episodios y uno recibió un reclamo de
  copyright. Ya no se usa. Ver `audio-y-musica.md`.
- **Personas y marcas:** no pongas el nombre de alguien sobre la cara de otra persona; si no hay retrato
  libre de una persona, usa una tarjeta tipográfica. Evita fotos de stock con marcas visibles (se quitó una
  tapa de alcantarilla con logotipo "TWA") y no nombres marcas en pantalla si no hace falta (en la
  narración salía Trader Joe's; en pantalla se puso "UN SUPERMERCADO").
- **Recreaciones:** documentos, planos, permisos, chats o nóminas dibujados por nosotros llevan la
  etiqueta "RECREACIÓN" o "Ilustración", y se dice en la descripción.

## Fuentes y cómo comportarse con cada una

| Fuente | Qué aporta | Notas |
| --- | --- | --- |
| Unsplash (MCP) | Fotos de stock modernas de calidad (2400 px) | Hazlo con un subagente: devuelve solo un resumen y no llena el contexto. Unas 6 fotos por consulta, 40–50 consultas. |
| Library of Congress | Grabados, fotos históricas, estereografías, Highsmith | La búsqueda es lenta y a veces da 429: déjala correr en segundo plano. Para Prints & Photographs, la miniatura es el `r.jpg` del almacén y la descarga es el maestro `u.tif` si pesa menos de 150 MB, si no `v.jpg`. |
| Chronicling America (Library of Congress) | Páginas reales de periódicos de EE. UU. hasta 1963 (las anteriores a 1929, dominio público) | `tools/ca.py search` (consulta y fechas), `find` (busca palabras en el OCR de la página), `crop`/`auto` (recorta el titular y la noticia a `assets/img/ca_NOMBRE.jpg` y los registra en `work/ca.json` para los créditos); `tools/cacrop.py` para un recorte rápido desde el titular. Se citan «Chronicling America · Library of Congress» con periódico y fecha. Sirven cuando la voz cita la prensa de la época (Wabash: 12 periódicos de 1901–1908). |
| Flickr | Fotos de visitantes y de instituciones (Flickr Commons) | `fl.py` filtra licencias 4 (CC BY 2.0), 7 (sin restricciones), 8 (gobierno EE. UU.), 9 (CC0), 10 (PDM), 11 (CC BY 4.0). Descarga con `FL_SLEEP=10` (si no, 429). No cambies el user-agent para esquivar bloqueos. Algunas fotos solo bajan a 800 px: úsalas enmarcadas (`fr()`). |
| Wikimedia Commons | Algo de PD y CC BY | Casi todo es CC BY-SA (no sirve). Respeta su política de robots: tamaños estándar de miniatura (960, 1280, 1920…), `Retry-After`, como mucho 2 descargas a la vez. |
| Internet Archive | Películas PD | Elige el mp4/mpeg de más resolución; los mpeg anamórficos 352×480 se pasan a píxel cuadrado con `scale=trunc(ih*dar/2)*2:ih,setsar=1`. Clips siempre dentro de una sola escena (`scenes.sh`). |
| NYC Open Data, Natural Earth, Mapzen | Calles, costas, límites, relieve | Libres; se citan en los créditos. |

## Video (donde corresponda con lo que dice la voz; ver la sección 0 de `montaje-y-retencion.md`)

| Fuente | Condición | Cómo |
| --- | --- | --- |
| Mixkit | Solo clips con *Stock Video Free License* (`data-license="videoFree"` en la página). Los *videoRestricted* (muchos de nieve, fuego, fogatas) no se usan. | `tools/mk.py search/sheet/get` (busca, hace hojas con las vistas previas de 360p, comprueba la licencia en la página y baja el 1080p); `tools/mklic.py` revisa licencias sin descargar. Una consulta por segundo. En Wabash Tunnel 18 de los 31 clips elegidos en las hojas resultaron *videoRestricted*: pasa `mklic.py` por la lista de candidatos antes de hacer las hojas y elige el doble de lo que necesitas. Al reutilizar clips de otro episodio, copia también su registro a `work/mixkit.json` (si no, los créditos salen sin título). |
| Freepik (MCP de Magnific) | `content_type=video`, `license=free`, `ai_generated=excluded`. Licencia gratuita de Freepik: **atribución obligatoria** al autor y a Freepik en la descripción y en los créditos. Nada premium ni generado con IA. | `stock_search` → revisar la vista previa → `stock_download` (con `max_bytes` para no bajar 4K) y comprobar con `stock_get` que `is_ai_generated` es falso. |
| Gobierno de EE. UU. | Obras federales (DOT, FHWA, NTSB, Ejército en DVIDS, NPS): dominio público. Cuidado con la música de fondo y con material de terceros dentro del video. | Bajar el original y usar solo la imagen; la música propia del clip nunca. |
| Servicio de Parques (nps.gov) | Videos de cada parque (historia de una obra, B-roll de otoño, tráfico, clima), obra federal; la página pide no dar por hecho el dominio público, así que se acreditan siempre a NPS y al parque. Se descartan los planos con entrevistas, rótulos, mapas y marcas comerciales. | `https://developer.nps.gov/api/v1/multimedia/videos?q=…&api_key=DEMO_KEY` da las URL de cada versión (1080p si existe). Hoja de fotogramas, `npscut.sh SRC NOMBRE INICIO DUR [k]` (recorta arriba y al centro para quitar los subtítulos quemados) y `select='gt(scene,0.25)'` para cortar dentro de un solo plano. |
| NASA (images.nasa.gov) | Video y fotos de la NASA: dominio público (no aplica a logotipos ni a material de terceros indicado en la ficha). Barcazas, remolcadores, grúas, obras, fábricas, nieve, trabajo nocturno, un puente levadizo en Florida. Rotular «Imagen ilustrativa · NASA» y evitar planos con logotipos (NASA, Artemis) grandes. | `tools/nasa.py` busca fotos; para video, `https://images-api.nasa.gov/search?q=...&media_type=video`, y luego `asset/ID` da la lista de archivos: baja el `~orig.mp4` (o `~large.mp4` si el original es enorme). Corta con `dvcut.sh`. |
| DVIDS (dvidshub.net) | Video del Departamento de Defensa: buzos, lanchas, sonar, maniobras. Solo si la página del video dice «PUBLIC DOMAIN». Muchos traen rótulos, entrevistas o el logo «AFN»/«OKINAWA» en una esquina: elegir tramos limpios en una hoja de fotogramas y recortar con zoom. Rotular «imagen ilustrativa» si no es la misión de la historia. | `tools/dvget.py` (comprueba PUBLIC DOMAIN y baja el mp4 de 1080p o el original), `vsheet.py` (hoja cada 2–4 s), `dvcut.sh ID INICIO DUR`. Buscar ids con `wmvid.py` en Commons (los títulos llevan el id entre paréntesis) y bajar de DVIDS: Commons da 429 enseguida. |
| Recreaciones propias | Animaciones hechas con el motor (vehículos, trenes, gatos hidráulicos…), rotuladas «RECREACIÓN». | Suman movimiento donde no hay material real; `mezcla_video.py` las cuenta aparte de los clips. |

Nunca: los videos del protagonista o de terceros con derechos (por ejemplo, las grabaciones de 11foot8.com
del Puente abrelatas), clips de YouTube, noticieros de televisión, Pixabay (pide clave y tiene protección
contra bots) ni intentar saltarse la protección de un sitio. Si hace falta algo de ahí, se le pide a Ali que
lo descargue y confirme la licencia.

## Privacidad

Las herramientas de descarga se identifican con un user-agent genérico ("DPDoc/1.0" o
"DocResearchBot/1.0"); no pongas el correo de Ali ni ningún dato personal en las cabeceras ni en el código
que se sube al repositorio.

## Registro

Cada fuente deja su registro en `work/` (`unsplash.json`, `loc.json`, `flickr.json`, `films.json`) y
`tools/usados.py` genera `work/used.json` con lo que de verdad aparece en el video. De ahí salen los
créditos (`tools/creditos.py`). Copia a `data/credits_used.json` del repositorio solo las entradas usadas.
