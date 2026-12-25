# Lecciones aprendidas en este chat

Errores reales de los cinco episodios (Laurel Hill, I-80 Wyoming, Cumberland Gap, Donner Pass, Atlantic
Avenue) y cómo se resolvieron. Agrupados por fase.

## Audios de diciembre 2026 (antes de Wabash Tunnel) — corrigen el pedido de noviembre

Dos notas de voz reenviadas por Ali («para este y los próximos videos sigue la instrucción que da el
hombre»). Lo que pide, en resumen:

- El ritmo de los cortes, como en los videos anteriores a noviembre. «Solamente dale ese extra en la intro,
  los primeros 20–30 segundos nada más; lo demás déjalo como estaba antes.»
- «Prefiero más video, pero sobre todo me importa que lo que se diga esté relacionado con lo que sale.» Si
  hay que elegir entre una foto que describa exactamente lo que se habla y un video que no tenga tanto que
  ver, va la foto. Ejemplo: si se habla de un periódico o un documento, una imagen del documento, aunque
  sea estática.

Cómo se aplica: sección 0 de `montaje-y-retencion.md`. En Zilwaukee (290 planos, 60 % de video) hubo
muchos clips genéricos de NASA y NPS con «Imagen ilustrativa» para llegar al 50 %: ya no hace falta.

## Pedido de noviembre 2026 (después de Columbia River Highway) — el ritmo y el 50 % ya no rigen

Ali pidió, para todos los videos nuevos y que quede guardado en la skill:

- «Los dos primeros minutos deben ser más dinámicos.»
- «Los materiales de foto están bien, pero agrega más videos, necesito más videos y no que sean sólo
  fotos: 50 % fotos y 50 % video.»
- «No pongas capítulo 1, capítulo 2, etc.; puedes poner portadas, pero debe ser más continuo el video.»

Cómo se aplica: sección 0 de `montaje-y-retencion.md` y la tabla de video de `material-y-licencias.md`.
Hasta Columbia River Highway los episodios eran casi todo fotos (≈170 imágenes y menos de 10 clips) con
tarjetas «CAPÍTULO N»: no repetir ese esquema.

## La locomotora de Lake Stevens (noviembre 2026)

- Historia sin material propio (un objeto bajo el agua que nadie ha visto): la mitad de video salió de Mixkit
  (lago, muelles, burbujas, fuego, bosque) y de DVIDS (buzos y lanchas de la Marina, «imagen ilustrativa»); el
  accidente, el lodo, el sonar y las sondas, de recreaciones en `gfx18.py`.
- `locrights.py` marcó una foto de la LoC con derechos «None» después de lanzar el render: se cambió y se
  re-renderizó solo ese tramo pasando `T0 T1` a `terminar` (sin parar el render). Comprueba los derechos de todas
  las fotos de la LoC **antes** de lanzar el render.
- No muevas ni borres ningún archivo de `assets/` mientras el render corre: el render había cargado el montaje
  viejo, no encontró la foto retirada y se cayó entero (todos los trozos a medias). Cambia el montaje, deja el
  archivo en su sitio hasta que termine y re-renderiza el tramo con `T0 T1`.
- Mixkit: las primeras hojas salen de las búsquedas, pero `mklic.py` sobre toda la base descubre muchos más clips
  *videoFree*; vale la pena una hoja solo con esos (`mkids_sheet.py`).
- Revisar las miniaturas: un diagrama usado de fondo arrastró sus propios rótulos; dibujar la escena limpia.

## Foothills Parkway (diciembre 2026)

- Los videos del Servicio de Parques (nps.gov, API `multimedia/videos`) dan mucho video propio del lugar, pero
  cada corte de 6–8 s esconde otros planos: rótulos de presentación, entrevistas a cara completa, mapas finales.
  Antes de montar, haz una hoja de 8 fotogramas por clip y busca cortes con `select='gt(scene,0.25)'`. Después,
  recorta el archivo para quedarte con un solo plano limpio: `Clip` estira los clips cortos hasta 0,5×.
- Camiones y maquinaria con la marca (Mack, Ram, Mercedes, el logotipo de la empresa en la cisterna) muy grande en
  pantalla: cambia de clip o de punto de entrada, aunque el material sea federal.
- Nunca pongas un nombre («el superintendente Cassius Cash») sobre una foto de público: puede leerse como si fuera
  esa persona. Usa un fondo sin caras.
- No rotules un lugar («PIGEON FORGE») sobre una foto de Unsplash sin comprobar dónde se tomó: la de «traffic jam
  tourist town» era de otro país.
- HAER: la foto n.º 1 de un levantamiento suele ser copia de una foto histórica de otra fuente («images copied
  from other sources may be restricted»). Si no consta que la hizo el gobierno, cámbiala.
- Textos rojos sobre roca, óxido o una salamandra roja no se leen: amarillo o blanco. Los contadores llevan
  `Darken(0.45)` debajo.

## Hoosac Tunnel (diciembre 2026)

- Las estereografías de la NYPL (colección Robert N. Dennis) en Wikimedia vienen como tarjeta entera: cartón,
  dos imágenes y el rótulo. `stereo_nypl.py` se queda con la mitad izquierda, pero en tarjetas torcidas o con
  bordes claros recorta mal: revisa cada `_L` en una hoja y recorta a mano las que fallen.
- Algunos escaneos de la Library of Congress traen la carta de color y la regla al borde: recórtalas
  (`l_ID_c.jpg`) antes de usarlos.
- Mixkit casi no tiene clips de minas ni de túneles: para minas, usa los videos del Servicio de Parques (Keweenaw, Great Basin) y rotúlalos como ilustrativos.
- Antes de borrar los archivos originales del NPS, comprueba que cada corte es un solo plano: si después
  aparece un corte, ya no se puede volver a recortar y hay que cambiar el plano por una foto.
- Una linterna (`FnOverlay`) dibujada después de un texto lo oscurece: en `Vt`, los overlays de luz van antes
  de los textos.
- Un incendio dibujado (llamas que suben por el pozo) tapa los textos del centro: pon los textos a un lado.

## Puente Zilwaukee (diciembre 2026)

- Wikimedia bloqueó las descargas por su política de robots (no un 429 pasajero). No lo esquives: el video
  salió de la NASA y del NPS, y las fotos del puente, de Flickr (CC BY 2.0) y de lo que ya se había bajado.
- La biblioteca de la NASA (`images-api.nasa.gov`, `media_type=video`) es dominio público y tiene barcazas,
  remolcadores, grúas, obras, quitanieves, trabajo nocturno y hasta un puente levadizo abriéndose (Florida).
  El archivo bueno es el `~orig.mp4` del `asset/ID`. Prefijo `dv_` y nota «Imagen ilustrativa · NASA».
  Revisa logotipos dentro del plano: un clip con la pancarta de Artemis se quitó.
- Dos videos distintos de la API del NPS pueden ser el mismo archivo (`smi.mp4` y `smiaerial.mp4`): compara
  duraciones antes de cortar, o el mismo plano sale dos veces con otro nombre.
- Si una foto de Wikimedia no llegó a bajarse, el plano cae a la imagen de reserva pero conserva el rótulo y el
  crédito de la que faltaba («otro puente» sobre una foto del puente real): al cambiar la imagen, cambia el rótulo.
- Las notas «Imagen ilustrativa» que se añaden solas (`_notes`) tienen que ir antes de `_declutter`; si no, se
  montan sobre el texto de abajo. No las pongas en tarjetas de pregunta, en el CTA ni sobre un cielo de estrellas.
- `C(tema, k)` elige entre los clips que existen: si se revisa mientras siguen los cortes, cambia qué clip cae en
  cada plano. Termina todos los cortes antes de revisar con `mids.py` y antes de renderizar.
- Mira el fotograma del punto de inicio que eliges, no solo el primero del clip: un río al atardecer, empezado en
  el segundo 4, mostraba a un campista junto a una fogata.

## Wabash Tunnel (diciembre 2026) — primer video con la regla de relevancia

- La revisión plano a plano con la regla nueva encontró 20 planos que no casaban con la voz, aunque estaban
  bien hechos. Ejemplos: «Y aun así no lo podían cerrar» sobre un cartel de ROAD CLOSED; «casi nada que
  transportar» sobre un patio de trenes lleno; «el sindicato pagó los entierros» sobre un edificio con
  cúpula; un depósito de autobuses extranjeros (rótulos en otro idioma) para el túnel lleno de autobuses; una
  barrera con letrero en coreano para las barreras de Pittsburgh. Se cambiaron por la imagen que dice lo
  mismo que la voz o por una tarjeta de texto. Lee la frase de `words.json` de cada plano al revisar.
- Periódicos reales (`NP`): `_declutter` sube el texto de abajo y lo dejaba encima de las letras del
  periódico. Ahora el texto va arriba, sobre una banda oscura (`_band`), y el rótulo de abajo lleva un degradado
  (`_band_low`) para leerse sobre el papel blanco.
- Bebas Neue no tiene «→»: salía un recuadro (⊠). Usa palabras («DE FEBRERO A OCTUBRE…», «AHORA:»).
- Un clip que empieza en el segundo 10 de uno de 13 se congela si el plano dura 4 s: `check.py` avisa ahora con
  «CLIP CORTO». Pasó en una portada y en una pregunta.
- Foto vertical (la boca real del túnel) con `m="down"`: solo se veía la carretera. Para fotos verticales,
  `P(..., cam=((cx, cy, z), (cx, cy, z)))` apuntando a lo importante.
- Un gráfico que solo muestra su título (una lista sin elementos todavía) es un plano vacío: tarjeta de texto.
- El globo de comentarios (`G4.comments`) mide 1180 px: la primera línea, de 40 caracteres como mucho a 60 px;
  si no, se sale. Parte la pregunta en dos líneas.
- Logotipos y nombres: un remolcador con el nombre de la empresa, un banco (KeyBank) en la foto de oficinas, un
  anuncio en un tranvía, un logotipo pequeño en el buje de un ventilador. Se cambiaron.
- `mezcla_video.py` no contaba los `Clip` como video (daba 0 %): corregido.
- `render.py` tenía `--total` fijo con la duración del episodio anterior y el render salió 125 fotogramas más
  largo que la voz (lo detectó la comprobación de fotogramas de `terminar`). Ahora `--total` toma
  `timeline.TOTAL` por defecto, y `splice.py` acepta `SPLICE_FRAMES=N` para recortar un render ya hecho sin
  repetirlo.

## Highway 87 (diciembre 2026) — carretera de costa, huracanes y permisos

- **El motor de `scripts/motor/` estaba atrasado** frente al del último episodio (faltaban `gfx7`–`gfx22`,
  `Clip`, `mezcla_video.py`, el aviso de CLIP CORTO…). Para un episodio nuevo copia `edit/*.py` y
  `work/tl_head.py` del **último proyecto entregado**, no de la skill, y cambia `TOTAL` en `tl_head.py`,
  `audio.py` (y `SLOTS`).
- **Mapas de costa con datos reales:** `tools/h8_lines.py` une los tramos TIGER/Line del Census Bureau (que
  vienen desordenados y a trozos) en polilíneas ordenadas por cercanía de extremos → `assets/map/h8/lines.json`.
  Filtra por caja de coordenadas, no por el mínimo de x (se perdía el tramo de Sabine Pass). Si una cadena se
  rompe (la SH 73), pon 4–5 puntos a mano. Las trayectorias de huracanes salen de HURDAT2 (NOAA, dominio
  público) → `tracks.json`; la capa nueva `hurricane` de `maps.py` dibuja la línea y un remolino que gira en
  la cabeza. Corta la trayectoria en el punto de entrada a tierra (`lat1`), o la cabeza queda fuera del mapa.
- **Marismas que salían como ruido** en el mapa base: `cv2.medianBlur` sobre la máscara de agua.
- **Mapa demasiado cerca:** con el mapa base de más detalle (z14) los «dos caminos» se veían como uno y las
  etiquetas de «el mar al sur» caían fuera. Para esquinas y bifurcaciones usa el de zoom medio (z12) y
  comprueba con `sel.py maps` que cada etiqueta cae dentro del encuadre en el momento en que aparece.
- **Etiquetas pegadas:** la etiqueta del huracán y el pin del pueblo donde toca tierra se montaban: quita el
  pin (el rótulo del huracán ya lo nombra) o ponlo debajo (`side="b"`).
- **Funciones de diagramas que dibujan sobre la imagen y devuelven `None`** (`G3.gauge`): envuélvelas
  (`GAUGE` en `tl_body.py`), o `render` falla con «'NoneType' object has no attribute 'shape'».
  `G3.document` espera `[(texto, tamaño)]` y unas 28 letras por línea a 50 px; `G4.calendar` espera
  tarjetas de 5 campos con color. Renderiza todos los diagramas con `sel.py` antes de `mids.py`.
- **El velocímetro** (`G3.gauge`) tenía la escala fija en 80 y un «+» delante: `vmax` y `plus=False`.
- **Rotulo «UNA PERSONA ≈ 6 PIES» encima del nivel del agua** con 7 pies de marejada: va debajo del suelo.
- Fotos de la Estación Espacial con una franja blanca abajo (el número de la foto): recórtala antes de usarla.
- Fotos de Flickr con títulos genéricos («100_0206crop»): no afirmes en pantalla lo que la búsqueda supone
  (que era la evacuación de Rita); rótulo prudente («Autopista de Texas · imagen ilustrativa»).
- `fl.py get` se cae si un id de la lista no está en `flickr.json`: revisa la lista antes de descargar.
- Wikimedia devolvió 429 a todas las miniaturas durante 40 minutos: no insistas, sigue con LoC, NASA, Flickr
  y Unsplash. Las fotos de FEMA de Wikimedia quedaron sin usar.
- Mixkit: `mklic.py` y `mk.py get` escriben el mismo registro; descarga desde una copia
  (`cp mixkit.json mixkit_get.json`) para no pisar licencias. La descarga es lenta (≈ 30 s por clip).
- Sin foto de una persona real (el comisionado del condado): tarjeta con su nombre y la cita, nunca la cara
  de otra persona.
- Placa histórica sin foto libre: recreación (`G23.marker`) con «RECREACIÓN».

- **Ids mal copiados en las listas de temas (`POOL`).** 16 ids de Unsplash tenían I/l/1, O/0 o q/a
  cambiados. `_avail` los saltaba sin avisar: los temas quedaban con menos fotos (más repeticiones) y dos
  planos con `U("…")` mostraban otra imagen. Antes de la primera revisión, lista los ids de `tl_body.py`
  que no existen en `assets/img` y corrígelos contra los archivos. Al corregirlos cambian los índices de
  cada tema: vuelve a sacar las hojas de `mids.py` y revísalas otra vez.
- **Pies de foto de lugar:** una foto de conchas de Cayo Costa (Florida) salía como «Conchas en la costa de
  Texas». Lee el título de Flickr antes de escribir el lugar; si es de otro sitio, «· imagen ilustrativa».
- **Revisión plano a plano de este episodio (unos 20 cambios):** parrilla FORD, matrículas (una extranjera),
  un camión de panadería australiana como «correos de Texas», un barco «MAZATLAN» y un petrolero con el
  nombre de la naviera, una señal ROAD CLOSED bajo «…y nunca se cierra», un camino de desierto para «la
  carretera de la playa», una cafetería vacía para «se llenó», la marca JLG/GRADALL en una grúa, y la misma
  foto tres veces en pocos minutos. Revisa también repeticiones cercanas, no solo errores de tema.
- `usados.py` contaba 0 películas porque los clips son de la clase `Clip`, no `Video`: ya cuenta las dos.
  Si los créditos no tienen la sección de Mixkit, revisa `work/used.json`.
- **Cifras de los diagramas contra la voz:** el diagrama de Chantal decía «MÁS DE 7 PIES» y la voz dice
  «hasta siete pies». Ahora `G23.surge` tiene `pre=` («HASTA» / «MÁS DE»). Antes de renderizar, coteja cada
  número y cada «más de / hasta / casi» de los diagramas con la frase exacta.
- **Arreglo después de lanzar el render:** no hace falta repetirlo entero. `render.py` reanuda y se salta los
  `seg_NNN.mp4` que ya existen: al terminar, borra solo el segmento afectado (tiempo ÷ 90 s) y vuelve a lanzar
  `render.py`; después, `terminar`. Unos 14 minutos en vez de 45.
- **La pasada 2 del trozo de la parte 1 del archivo optimizado falló dos veces (segfault, «Incomplete MB-tree
  stats file»)** y dejó un mp4 sin `moov` que el script dio por bueno; el `concat` final falló. Causa: la
  parte 1 empieza en 0,066 s (retardo de los B-frames). La pasada 1 (salida `null`) no rellena ese hueco, pero
  la 2 (salida mp4, fotogramas constantes) duplica 2 fotogramas, y entonces las estadísticas no cuadran.
  `encode_optimizado.sh` ya usa `-fps_mode passthrough` en las dos pasadas, comprueba los fotogramas de cada
  trozo y repite una vez. Para rehacer un trozo: borra `enc/s_NNN.mp4` y vuelve a lanzar el script; los trozos
  buenos se conservan.
- **`$!` de `setsid nohup … &` puede ser el PID de `setsid` y no el del script** (setsid se bifurca y sale al
  instante): un `while kill -0 $!` terminó enseguida. Comprueba el PID real con `ps` antes de esperarlo.

## Highway 17 (diciembre 2026) — carretera de montaña, choques y recreaciones

- **El motor dibuja en RGB.** Varios colores de `gfx24.py` se escribieron como BGR (luces de freno, bengalas,
  chispas, punto REC, bandera) y salían azules. En las pruebas, `cv2.imwrite` necesita `cv2.cvtColor(im,
  cv2.COLOR_RGB2BGR)`; si no, la hoja de prueba engaña al revés.
- **Bebas no tiene flechas** («→», «←»): salen como cajas. Escribe el sentido con palabras.
- **`C(tema, k)` filtra lo que no existe** y el índice se corre en silencio: un id de Unsplash que falta hace
  que `k` caiga en otra foto (a veces repetida). `check.py` solo revisa nombres literales: lista también los
  faltantes de `POOL` con `_avail` antes de revisar.
- **Al cambiar fotos, mira el índice real del pool**, no el orden de la hoja de contacto: armé una hoja que
  empezaba en el índice 7 y puse tres fotos equivocadas.
- **Revisa el autor de Unsplash** en `work/unsplash.json` antes del render: salieron una foto de
  «Microsoft Copilot» (probablemente hecha con IA) y dos de una marca («GB The Green Brand», montajes de producto).
  Fotos sin registro de autor en `unsplash.json` no se pueden acreditar: no las uses.
- **Marcas que se cuelan**: logotipo de Logitech en una cámara web, Blaupunkt en un radio, Banana Republic en
  una vitrina, notificaciones de WhatsApp y Twitter en un celular, un banco mexicano en un clip nocturno de
  Mixkit, el logo de Logitech G en un volante de simulador, Apple Park desde el aire, carteles de «Los Angeles» y
  «Estes Park» (otro lugar). Patrulla británica en una foto de choques: el país también cuenta.
- **Mixkit no tiene clips gratis de lluvia ni limpiaparabrisas** (todos `videoRestricted`): lluvia con fotos.
- **Flickr «owner no size»**: el dueño bloqueó las descargas grandes; usa otra fuente (aquí, las fotos del
  USGS del terremoto de 1989, serie DDS-29, dominio público).
- **Mapas con dos lugares lejanos** (Brentwood–Laurel Curve): con `h7_reg` a zoom 1 no caben y el plano
  quedaba con una línea suelta. Paneo de un extremo al otro con los pines apareciendo a su tiempo.
- **Persona real sin foto libre** (el teniente Walker): tarjeta con el nombre, recreación de la noche y letrero
  del memorial como RECREACIÓN; nunca la cara de otra persona.
- **Música en silencio**: `audio.py` lee `work/music.json`; si no existe, la música queda a −70 LUFS sin avisar.
  Escríbelo siempre (huecos y ganancias del episodio anterior) y mide los stems antes del render final.
- **Reiniciar un render recién lanzado** cuesta poco: mata el grupo (`kill -TERM -PGID`), luego los ffmpeg que
  queden por PID, y borra `out/chunks` antes de lanzar otra vez.
- **`terminar` salió sin hacer nada**: esperaba `wrote out/video_noaudio.txt` (lista de trozos), pero este
  `render.py` unió los trozos en `out/video_noaudio.mp4`. `terminar_h17.sh` acepta ahora los dos casos (cuenta
  los fotogramas del mp4 con `-count_packets` y borra `out/chunks` solo después de comprobarlos). Si
  `terminar.log` queda vacío tras el render, revisa la última línea de `render.log`.
- **PSNR falso de 24 dB en la parte 1**: la parte 1 empieza en `start_time` 0,066 s y comparar con `-ss` desfasa
  2 fotogramas. Compara por número de fotograma (`trim=start_frame=…`) en las dos entradas: dio 35–42 dB. Con
  dos 1080p a la vez, pon `-threads 2` a cada entrada o el sistema mata el proceso por memoria.

## Locomotora de Village Creek (diciembre 2026) — locomotora hundida, rescate y búsquedas

- **Revisión con las palabras dichas en cada plano.** `edit/mids2.py OUT lo hi` arma hojas de 6×6 a 480×270 con
  las palabras que dice la voz durante cada plano (de `work/words.json`). Así salieron los desajustes que la hoja
  sin texto no muestra: un río azul cuando la voz dice «arroyo café», una caja fuerte con teclado digital (en
  1885), un pilar de piedra para «apoyos de madera», arena de playa para la gente en el agua, una obra aérea para
  «un hombre cavando», botas con marca visible y tres o cuatro tarjetas de texto seguidas.
- **No encadenes más de 2 tarjetas de texto**: con 3 o 4 seguidas el video se para. Alterna con una foto o un
  diagrama aunque sea de 2,5 s.
- **Rutas punteadas (`dash`) con pocos puntos se dibujan mal**: `maps.py` alterna trazo y hueco por vértice
  (`(cum // dash) % 2`), así que una ruta de 2–3 puntos pierde tramos enteros (faltaba media vuelta por Denton).
  Densifica la polilínea antes (`_dense(pts, 80)` en `tl_body.py`).
- **Título encima de una foto enmarcada (`Framed`)**: el título tocaba el borde del marco. El post-proceso
  `_room` achica el marco (`box=(0.76, 0.68)`, `cy=0.51`) cuando hay un `BigText` con `y < 0.12`.
- **`LowerThird` choca con el pie de foto** (los dos van abajo): sube el pie a `y=0.07` o el texto de la tarjeta
  de nombre a `y=0.1`.
- **Nunca el nombre de una persona sobre la cara de otra**: para el maquinista Roach, cabina de la época sin
  personas y pie «Imagen ilustrativa».
- **Escenas con `t0` grande**: en `G25.section` modo `tilt`, `t0=9` escondía también el título; para esos planos
  se usó el modo `today`.
- **Pines fuera de la vía**: la coordenada «oficial» de Handley quedaba lejos del riel en `vc_reg`; usa un
  punto de la propia vía (`TP[_h]`) para que el pin caiga encima.
- **Textos de diagramas que se salen por abajo** («DEBAJO: NADA»): limita `y` a `H - 190`.
- **`terminar` paró en «fotogramas 34235»**: le pasé `FRAMES = int(TOTAL × 30)` (34234), pero `render.py`
  redondea al entero más cercano (`round(TOTAL × 30)`; en el túnel Eisenhower, 32.118,07 dio 32.118 y `ceil` falló).
  Pásale siempre `round(TOTAL × 30)`. Para relanzarlo con el render ya terminado, usa un
  PID que no exista (999999), nunca `1`: `kill -0 1` siempre funciona y la espera no acaba.
- **Poco video disponible para el siglo XIX**: sin cuota, el video quedó en un 3 % del tiempo de fotos y video
  (clips del Servicio de Parques: Jupiter, la 119 y un fogón). Manda lo que dice la voz; díselo a Ali en la entrega.

## Túnel Eisenhower (diciembre 2026) — túnel de montaña, obra y regla de las cisternas

- **`Darken(k)`: `k` es la luz que queda, no la que se quita.** `Darken(0.62)` deja el 62 %; `Darken(0.1)` dejó el
  primer plano del video casi negro. Para «oscurecer un poco», 0.7–0.8.
- **La geografía también cuenta como relevancia.** En las hojas salieron herraduras en un desierto, calles con
  palmeras, obras con techos rojos de otro continente y un patio de aeropuerto para «un ejército» de obreros. Para
  Colorado: nieve, pinos y roca; mejor una foto de época de la Library of Congress (una cuadrilla de túnel de 1904
  para «1.140 personas») que una foto moderna de otro país.
- **Marcas en camiones y máquinas**: el emblema de Chevrolet, la parrilla de Peterbilt, «CAT» en una perforadora,
  «SOUTHERN STAR» en una cisterna, colas de aviones y un letrero de empresa en el camión de la pregunta final. En
  clips del Servicio de Parques (la topadora con «CATERPILLAR»), cambia el `start` a un tramo sin el letrero en vez
  de descartar el clip.
- **Repeticiones**: la misma mascarilla de mina salió en dos secciones y la misma cueva iluminada dos veces. Al
  revisar las hojas, apunta los ids que se repiten.
- **Tarjeta de nombre sobre una foto con una persona** (William Loveland sobre un tren con un hombre al lado): la
  foto real va antes, sin nombre, y la tarjeta (`NAME`) sobre vías vacías. Lo mismo para Shumate: túnel sin siluetas.
- **Pies de foto largos se cortan a la derecha** (unos 60 caracteres en mayúsculas): acórtalos.
- **Diagramas con varios modos que comparten posición de etiquetas** (`profile` modo `closed`): el rótulo general
  y el del modo se pisaban. Revisa cada modo en las hojas, no solo uno.
- **Efectos por encima de lo pedido**: con camas de viento y motor en casi todos los diagramas y clips, el stem de
  efectos dio −30,5 LUFS. Bajé la ganancia de `sfx` de −9,5 a −14,5 dB y quedó en −35,4. Mide los stems después de
  cada mezcla.
- **Herramientas de la carpeta temporal que apuntan al proyecto anterior** (`one.py` con `/home/user/vc/edit`):
  revisa la ruta antes de usarlas en un episodio nuevo.

## Beartooth Highway (diciembre 2026) — motos, una muerte real reciente y carretera de montaña

- **Muerte real y reciente**: no se nombra a la víctima, no se muestra ninguna cara y el choque no se dramatiza. Los
  planos del 30 de julio son la carretera vacía, letreros, una línea de tiempo rotulada y el dato de que la causa no
  se conoce. La miniatura habla de la cifra («7 choques en un mes»), no de la muerte. Coteja horas y cifras con la
  prensa local antes de montar.
- **Ritmo desde el primer borrador**: el montaje salió con 414 planos (2,9 s de media) y hubo que fundir unos 50 para
  llegar a 3,3 s. Cuenta los planos al terminar de escribir: `(TOTAL − 30) / 3.5` es el tope razonable.
- **Títulos blancos sobre nieve o cielo**: la pasada `_topshade`/`_shade` de `tl_body_a.py` pone una banda oscura
  suave detrás del título de arriba cuando la foto o el clip es claro y no tiene `Darken`. Cópiala.
- **`extra` va encima del título**: en `D/NP/Vt/B/PF…` los overlays de `extra` se dibujan después del texto, así que un
  `Darken` ahí también apaga el título. Para oscurecer, usa `add(...)` con el `Darken` primero.
- **Título rojo sobre roca o bosque oscuros**: no se lee; amarillo o blanco.
- **`dash` de las rutas es un número** (píxeles), no una tupla: con tupla el mapa falla al dibujar
  («operands could not be broadcast»).
- **Diagramas con varios modos**: un parámetro puede valer solo en un modo (`pinky(sub=)` solo en `cold`). Míralo en la
  hoja: el texto que falta no da error.
- **Cascos y espaldas que llenan el cuadro** en clips de moto: elige el tramo en que se ve la carretera. Placas legibles
  en una foto CC BY: difumínalas y dilo en los créditos («placas difuminadas»).
- **Fotos HAER/HABS sin la búsqueda de loc.gov** (daba 503): las imágenes se bajan directo del servidor de teselas,
  `https://tile.loc.gov/storage-services/service/pnp/habshaer/<st>/<st0500>/<item>/photos/<n>pr.jpg`; los pies de foto y
  el informe, en `.../master/pnp/habshaer/.../data/<item>cap.pdf` y `<item>data.pdf`. Recorta el borde negro del escaneo.
- **Mixkit**: un solo proceso de descarga y despacio; con varios a la vez el sitio empieza a rechazar.
- **`locrights.py` tarda** (loc.gov lento): lánzalo en segundo plano al elegir las fotos, no justo antes del render.
- **Efectos**: con pocos diagramas ruidosos, `sfx` a −14,5 dB dio −41,4 LUFS; a −9,0 dB quedó en −36,8. La ganancia
  depende del episodio: mide el stem y ajústala.

## Pedidos y comunicación

- Ali escribe "okay, envíame el video cuando esté listo" y "¿ya está listo el video?" varias veces mientras
  se renderiza: responde con porcentaje y minutos restantes, y envía solo, sin esperar otro mensaje.
- Cuando adjunta locución y guion con "el siguiente video", no hagas preguntas: arranca con el mismo
  proceso. Pregunta solo lo que bloquea (las pistas de música).
- Si un adjunto no llega ("no space left on device"), libera disco y pídele que lo vuelva a subir.
- Si la locución no coincide con el guion en algún tramo, cúbrelo visualmente y avísale para que lo regrabe.

## Material y derechos

- Un reclamo de copyright llegó en uno de los videos: se dejó la música de Kevin MacLeod y se pasó a la
  Biblioteca de audio de YouTube (o a música original). Las películas de Prelinger también pueden recibir
  reclamos: en Atlantic Avenue no se usaron.
- "Unrestricted" en la API de la LoC no significa libre de derechos: lee `rights_advisory`. Una foto de la
  colección Vergara ("Publication may be restricted") se quitó y su tramo se re-renderizó.
- No intentes esquivar protecciones de sitios (Pixabay, Mixkit, cambiar el user-agent de Flickr para
  evitar el bloqueo). Si una fuente se bloquea, usa otra legítima o pídele el material a Ali.
- Wikimedia devolvía 429 constantemente: tamaños estándar, respetar `Retry-After`, máximo 2 descargas.
  Flickr: `FL_SLEEP=10` entre descargas.
- No pongas datos personales (correo) en el user-agent de las herramientas ni en el código del repositorio.
- Una foto de stock tenía el logotipo "TWA" en una tapa de alcantarilla: se cambió. Busca marcas.
- La película del NPS sobre Cumberland Gap tenía música con derechos: descartada aunque la imagen fuera PD.

## Transcripción y sincronía

- El modelo `medium` tarda ≈16–20 min; `small` va más rápido cuando hay prisa.
- Palabras que no se encuentran: números partidos ("2.300", "20.000"), nombres mal transcritos ("Booth" →
  "Wood"), palabras con tilde distinta. Usa la primera parte del número o una palabra vecina, y amplía la
  ventana de búsqueda (`words.at` busca desde `near - 4.0`).
- Si una zona sale mal, se retranscribe y se guarda en `work/retx.json`; `words.py` reemplaza solo ese tramo.

## Selección de imágenes

- Los ids de Unsplash leídos de las hojas confunden I/l/1 y O/0: `res()` en `timeline.py` los corrige
  comparando con los archivos en disco.
- Revisa que cada imagen cuente lo que dice la voz en ese segundo. Se cambiaron: una montaña seca puesta
  como "avalancha", maquinaria oscura puesta como "el tren de 1952 atrapado en la nieve", un campamento
  de California que no correspondía, una foto de Hanna que era otra carretera, una valla de fauna que no era
  la de la historia.
- Fotos de visitantes o de archivo muy oscuras: linterna más amplia o cambiar la foto.
- Primeros planos de desconocidos (visitantes en fotos de Flickr): evítalos; personas reconocibles solo si
  son los protagonistas públicos de la historia.
- Si no hay retrato libre de una persona, tarjeta tipográfica con su nombre; nunca su nombre sobre otra cara.
- Estereografías: recortar la mitad izquierda sin el cartón (`stereo_crop.py`).
- Películas anamórficas 352×480: pasar a píxel cuadrado. Clips con marcas de tiempo de VHS: recortar con zoom.
- Escaneos girados: comprobar la orientación (uno quedó al revés después de girarlo 90°).

## Montaje y gráficos

- Textos cortados arriba en fotos enmarcadas: `y=0.065`, `maxw` 0.85–0.9.
- Leyenda de `fr()` y `LowerThird` a la vez se pisan: quitar la leyenda.
- Texto amarillo sobre mapas antiguos o planos claros: `Darken(0.35–0.4)`.
- Sello rojo sobre ladrillo rojo: no se lee; usar amarillo.
- Etiquetas de mapas cortadas en los bordes: moverlas hacia dentro o cambiar el lado (`side`).
- Cámara de mapa saliéndose del mapa base (bordes negros): limitar zoom mínimo y centro (hecho para `aa_`).
- Puntos fuera del mapa base (Jamaica, en Queens, no entraba en el mapa de la ciudad): cortar la ruta en el
  borde y poner la etiqueta "HACIA QUEENS" dentro.
- Diagramas: etiquetas superpuestas (reducir alcance), objetos fuera de cuadro (locomotora que entraba
  tarde), formas mal dibujadas (techo del cobertizo que no seguía la pendiente), elementos tapados por el
  orden de dibujo (barracones bajo la nieve), gráficos pequeños o vacíos (acercar y llenar), linterna demasiado
  oscura (subir `r` y `amb`), relleno de tierra sobre la bóveda que quedaba negro (polígono mal ordenado).
- Diagramas que tocan datos (cifras, fechas): copiar las cifras exactas del guion, con su conversión métrica.
- `aa_poly` con puntos NaN da avisos: el filtro ya está en `gfx2.py`.

## Audio

- Ali pidió dos veces bajar música y efectos: niveles de `audio-y-musica.md`; no los subas por tu cuenta.
- La primera banda sonora sintética tenía ruido agudo por aliasing: tablas de onda con armónicos limitados.
- `audio.py` necesita `s.end` en cada plano para colocar efectos: se asigna en `build_sfx`.

## Render, codificación y entrega

- Un `filter_complex` que leía dos veces el mismo máster hizo crecer ffmpeg a 14 GB: `splice.py` codifica
  ahora por trozos de 90 s con memoria constante y re-renderiza solo los tramos cambiados.
- El contenedor se reinició y mató procesos: todo lo largo con `setsid nohup`, y las codificaciones por
  trozos reanudables.
- Esperas que nunca terminaban: `pgrep -f "patrón"` encontraba el propio comando de espera (o el shell
  que lanzó el proceso). Espera por PID (`while kill -0 PID`) o con el patrón entre corchetes (`[r]ender`).
- Una espera con `grep "wrote"` terminó antes de tiempo porque `splice.py` escribe "wrote seg0": usa un
  patrón exacto del archivo final.
- `pkill -f` mató su propia shell: matar por PID.
- Disco lleno en medio de un episodio (los adjuntos de Ali no llegaron): borrar trozos tras unirlos,
  `out/splice/`, partes ya enviadas, películas de episodios entregados. `rm -rf $VAR/…` está bloqueado por
  seguridad: rutas absolutas literales.
- `renice` solo afecta al hilo principal: para bajar la prioridad de x265 hay que recorrer `/proc/PID/task/*`.
- Dos codificaciones a la vez en 4 núcleos se ralentizan mutuamente: prioriza la que Ali espera.
- Descripción de más de 5.000 caracteres: versión compacta. Créditos de más de 10.000: Unsplash en una línea.
- `SendUserFile` hasta 400 MiB; Drive no sirve para archivos grandes; partes binarias no gustaron: partes mp4.
