# Beartooth Highway

Documental de 19:49 para YouTube, en español (video 29), sobre la US 212 entre Red Lodge y Cooke City, en la frontera
de Montana y Wyoming, y sobre por qué los choques de moto llegan en julio, con buen tiempo, y no con la nieve de mayo.
Repasa:

- la curva suave del 30 de julio de 2026 y el dato que no cuadra: cero choques de moto con nieve, siete en julio;
- el pueblo y la cima: Red Lodge abajo, el paso a casi 11.000 pies y la carretera que sube entre los dos;
- las curvas: herraduras una encima de otra, orillas sin barandal y los ojos que se van al paisaje;
- el frío: la sensación térmica en moto, cómo el cuerpo cierra las manos primero y la prueba de los 2 segundos;
- «ahora vas a subir tú»: la subida contada desde el manubrio;
- el pueblo que lleva casi un siglo invitando a subir, las quitanieves y la fecha de apertura;
- la confianza: la cuarta razón, la que casi nadie pone en la lista;
- la mañana del 30 de julio y el cierre: la nieve avisa, el sol no.

La causa de aquel choque no se conoce y el video lo dice. No se nombra a la víctima, no se muestra ninguna cara y el
choque no se recrea.

Sigue las instrucciones de diciembre de 2026 de la skill `editor-videos-youtube-ali`: intro rápida, después un plano
cada 3–4 s, lo que se ve corresponde con lo que dice la voz, y portadas sin número en vez de tarjetas «Capítulo N».

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `edit/` | Motor y `timeline.py`, con 365 planos anclados a la locución (`timeline.py` = `data/tl_head.py` + `data/tl_body_a.py` + `data/tl_body_b.py`: constantes, ayudas y pasadas automáticas en `a`, planos en `b`). `gfx27.py` tiene los diagramas del episodio. `maps.py` añade los mapas `bt_reg`, `bt_loc` y `bt_top`. `audio.py` tiene los efectos (motores, viento, quitanieves, helicóptero) y `score.py` la banda sonora original. `thumbs_bt.py` hace las miniaturas. |
| `tools/` | Búsqueda y descarga (Library of Congress, Flickr, Servicio de Parques, DVIDS, Mixkit), créditos (`creditos_bt.py`) y entrega (`terminar_bt.sh`, `split4.py`, `encode_optimizado.sh`). |
| `data/` | Guion, transcripción, mapa de música, registro de lo usado y registros de Flickr, LoC, Servicio de Parques, DVIDS y Mixkit; carreteras de la zona en TIGER/Line (`bt_lines.json`) y recorte de los escaneos HAER (`haer_crop.py`). |
| `entrega/` | Descripción de YouTube y créditos completos. |

Diagramas de `gfx27.py` (todos rotulados ESQUEMA o RECREACIÓN):

- **La subida** (`climb`), **las herraduras apiladas** (`stack`), **la orilla** (`edge`), **la mirada en la curva**
  (`gaze`), **el frenazo** (`brake`) y **el electrocardiograma** (`ekg`).
- **La sensación térmica** (`windchill`), **el oxígeno** (`oxygen`), **la casa que apaga cuartos** (`house`), **el cuerpo**
  (`body`), **la prueba de los 2 segundos** (`pinky`), **los dedos** (`fingers`), **el aliento** (`breath`), **la
  chaqueta** (`zipper`) y **el medio segundo** (`halfsec`).
- **El calendario** (`calendar`), **la pizarra** (`board`), **el folleto** (`brochure`), **la barrera** (`barrier`), **el
  muro de nieve** (`snowwall`), **los letreros** (`signs`), **los siete choques** (`seven`), **la mañana del 30 de julio**
  (`morning`) y **lo que hacen los que ya la conocen** (`three`).

## Montaje

- **Ritmo:** 365 planos. En los primeros 30 s, 14 planos (uno cada 2,2 s); después, 3,3 s de media y 7,1 s el más
  largo. Fotos 656 s, video 208 s y gráficos y mapas 325 s: el video es un 24 % de fotos y video.
- **Audio:** pista de música a −33,8 LUFS y efectos a −36,8 LUFS (medidos en los stems antes de normalizar).
- **Material:** dominio público, CC0, Public Domain Mark, CC BY 2.0/4.0 (Flickr, con autor en pantalla), clips del
  Servicio de Parques y de DVIDS, y clips gratuitos de Mixkit. Las fotos HAER WY-92 de la carretera (2004) van
  recortadas y viradas. En una foto CC BY se difuminaron las placas.
- **Revisión antes del render:** se vieron los 414 planos del primer montaje en 12 hojas. Se fundieron unos 50 planos
  demasiado cortos, se cambiaron los que no correspondían con la voz y se volvieron a ver los planos corregidos.

## Entrega

- **Archivos:** 4 partes en máxima calidad de 366,3, 363,9, 364,2 y 362,0 MiB (8.973 + 8.910 + 8.936 + 8.844
  fotogramas) y el archivo único optimizado H.264 1080p de 370 MiB, con 41,1 dB de PSNR medio frente a las partes
  (mínimo 33,6). Decodifican sin errores al principio y al final; voz a −14,0 LUFS en el archivo final.
- **Duración:** 19:49 (35.663 fotogramas a 30 fps), igual que la locución.
