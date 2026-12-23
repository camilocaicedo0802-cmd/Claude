# Túnel Eisenhower

Documental de 17:51 para YouTube, en español (video 28), sobre el túnel Eisenhower–Johnson de la I-70, que cruza la
divisoria continental por debajo de Loveland Pass, en Colorado. Repasa:

- la carretera de arriba: la US 6 por Loveland Pass, casi 12.000 pies, un carril por sentido, herraduras, avalanchas
  y las cisternas que se accidentan unas 3 veces al año;
- el primer intento: el hoyo de prueba de 1941, las licitaciones de 1947 que nadie quiso, el mapa de las
  interestatales que se moría en Denver y el gobernador Ed Johnson con su broma del oso en el Senado;
- una tarde de enero a finales de los 60, por qué no bastaba con ensanchar la carretera vieja y por qué la montaña
  no admitía una interestatal por arriba;
- la obra: Straight Creek, el túnel de prueba, el contrato de 54 millones, la falla de Loveland, la roca que se
  volvía lodo, el escudo de acero atorado y el periódico que lo comparó con el Edsel;
- despacio y a mano: los 13 túneles chicos rellenos de concreto, 1.140 personas en tres turnos, la rampa y el
  camión de concreto que mató a un trabajador, y la multa de 150 dólares;
- Janet Bonnema, la técnica a la que contrataron por error, la superstición de los mineros, la demanda y el día
  que entró y más de 60 mineros se fueron;
- la apertura del 8 de marzo de 1973, cinco años y el doble del dinero, el segundo tubo de 1979 y las siete vidas;
- la regla de la carga peligrosa, la cisterna de 2013 cerca de la cima, el sistema contra incendios de 2016, la ley
  de 2019 y los convoyes de cisternas con escolta; y la respuesta: sí caben, pero la regla cuida a los de adentro.

Sigue las instrucciones de diciembre de 2026 de la skill `editor-videos-youtube-ali`: intro rápida, después un plano
cada 3–4 s, lo que se ve corresponde con lo que dice la voz, y portadas sin número en vez de tarjetas «Capítulo N».

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 305 planos anclados a las palabras de `data/words.json` (`timeline.py` = `data/tl_head.py` + `data/tl_body.py`). `gfx26.py` tiene los diagramas del episodio (ver abajo). `maps.py` añade los mapas `eh_us`, `eh_col`, `eh_reg` y `eh_loc`. `audio.py` tiene los efectos del episodio (viento, motores, escudo, pala, alarma de reversa, pasos, fuego) y `score.py` la banda sonora original. `thumbs_eis.py` hace las miniaturas. `mids2.py` arma las hojas de revisión con las palabras que dice la voz en cada plano. |
| `tools/` | Búsqueda y descarga: Library of Congress (`loc.py`, `locq.py`, `locrights.py`), Flickr, Servicio de Parques (`npscut.sh`) y Unsplash. Créditos (`creditos_eis.py`) y entrega (`terminar_eis.sh`, `split4.py`, `encode_optimizado.sh`). |
| `data/` | Guion, transcripción, mapa de música (`music.json`, `score_lufs.txt`), registro de lo usado, registros de Flickr, LoC, Servicio de Parques y Unsplash, y la I-70 y la US 6 en TIGER/Line (`eh_lines.json`). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx26.py` (todos rotulados ESQUEMA o RECREACIÓN):

- **El perfil de la montaña** (`profile`): la carretera de arriba, el túnel, los dos juntos, el hoyo de 1941, la
  falla de Loveland, los dos tubos, la regla de la carga peligrosa y el paso cerrado con el túnel vacío.
- **Las herraduras** (`hairpin`: el tráiler, ensanchar, la cadena de curvas) y **las cinco cisternas** (`trucks5`).
- **El hoyo de prueba** (`pilot`), **las licitaciones** (`bids`), **la divisoria** (`divide`) y **las rutas** (`routes`).
- **El desfase entre los dos túneles** (`offset`), **el tubo de pasta de dientes** (`squeeze`), **el escudo**
  (`shield`: avanza y se atora), **los 13 túneles chicos** (`drifts`), **los turnos** (`shifts`), **la rampa**
  (`ramp`: reversa, pasillo y multa) y **los cascos** (`helmets`).
- **La carta de 1970** (`letter`), **la boca del túnel** (`portal`: afuera, entra, se van, vuelven) y **el aparato que
  mide cómo se mueve la tierra** (`gauge`).
- **Las barras** (`bars`), **uno y dos tubos** (`tubes`), **la salida obligada** (`exit_`), **el derrame de 2013**
  (`spill`), **el sistema contra incendios** (`firesys`) y **el convoy con escolta** (`convoy`).

## Entrega

- **Archivos:** 4 partes en máxima calidad de 328,4, 327,9, 330,0 y 324,9 MiB (8.034 + 8.017 + 8.130 + 7.937
  fotogramas) y el archivo único optimizado H.264 1080p de 333 MiB, con 40,6 dB de PSNR medio frente a las partes
  (mínimo 32,2). Decodifican sin errores al principio y al final; voz a −14,0 LUFS en el archivo final.
- **Duración:** 17:51 (32.118 fotogramas a 30 fps), igual que la locución. Pista de música a −33,9 LUFS y efectos
  a −35,4 LUFS (medidos en los stems antes de normalizar).
- **Ritmo:** 305 planos. En los primeros 30 s, 15 planos (uno cada 2,0 s); después, 3,6 s de media y 7,9 s el más
  largo. Fotos 689 s, video 47 s y gráficos 336 s: el video es un 6 % de fotos y video. Del túnel casi no hay video
  libre; mandan las fotos reales del túnel y de Loveland Pass (Flickr), las de época de la Library of Congress, los
  mapas y los diagramas. Los clips del Servicio de Parques son de nieve, quitanieves y carreteras de montaña.
- **Revisión antes del render:** las 9 hojas de `mids2.py` y unos 35 planos cambiados: herraduras en un desierto,
  palmeras, un río para «la autopista», un farol para «las luces rojas», un taxi abandonado, un carro quemado para
  «el tráiler se volcó», el emblema de Chevrolet, la parrilla de Peterbilt, «CAT» y «SOUTHERN STAR», obras de otro
  continente y un aeropuerto para «un ejército», fotos repetidas, el nombre de William Loveland sobre una foto con un
  hombre, el pin de Straight Creek fuera del mapa, etiquetas pisadas en el perfil del paso cerrado y el retrato de
  Eisenhower con dos textos encimados.
- **Material:** solo dominio público, CC0, Public Domain Mark, CC BY 2.0/4.0 (Flickr, con autor en pantalla) y
  licencia Unsplash. Los retratos de Eisenhower con marca «© Fabian Bachrach» se descartaron; el de 1950 de la
  Library of Congress no la tiene.
