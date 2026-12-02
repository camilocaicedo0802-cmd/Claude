---
name: geoda-videos
description: Producir un lote de 5 anuncios en video de GEODA (desodorante de piedra de alumbre, Colombia) según el brief de 60 videos, con el pipeline del repo (Higgsfield + Gemini TTS + montador propio), y entregarlos con los nombres y carpetas del brief. Usar cuando Camilo pida "lote N", "los videos GEODA", un ID como GEO-TOFU-A2-01, o correcciones (v2, v3) de un video GEODA.
---

# GEODA · producción de un lote de videos

Camilo produce para Alberto los 60 videos del brief (`geoda/brief_v2/`). Cada chat hace **un lote de 5**, en el orden del brief
(`LOTES.md`, en esta carpeta). El argumento es el número de lote (`lote 3`) o una lista de IDs. Si no viene, pregunta cuál lote hacer.
Habla siempre en español, con frases simples. Al final de **cada respuesta** manda una notificación push corta (regla de Camilo).

## 0. Arranque (una vez por chat)
1. Si el repo no tiene `geoda/` (la sesión clonó otra rama): `git fetch origin claude/brave-gates-edmrub` y
   `git checkout FETCH_HEAD -- geoda .claude/skills/geoda-videos`.
2. `bash geoda/pipeline/setup_work.sh <scratchpad>/geoda` → crea la carpeta de trabajo, enlaza código y kit, escribe `~/.geoda_work`.
3. `python3 geoda/pipeline/smoke_test.py` → debe salir un mp4 de ~7 s (prueba sin costo). Si falla, arreglar antes de gastar.
4. Comprobar servicios (credenciales las pone el proxy; nunca pedir ni pegar llaves):
   `curl -s https://api.higgsfield.ai/models | head -c 80` y una voz corta con `tools/tts_multi.py`.
5. Leer completas: `geoda/REGLAS_PRODUCCION.md` (reglas del cliente, numeradas) y `geoda/brief_v2/brief_reglas.txt` (brief).
   Guion de un video (las claves son los IDs):
   `python3 -c "import json;print(json.load(open('geoda/brief_v2/guiones_60.json'))['GEO-TOFU-A2-01'])"`

## 1. Reglas que más se rompen (resumen; manda REGLAS_PRODUCCION.md)
- **Un hook distinto por versión**: si el video sale con CTA alterno (4 versiones), HA y HB del brief van con el CTA principal
  y se escriben 2 hooks nuevos (HC, HD) para el alterno: creativos, llamativos y con escenas distintas (ej. A1-03: Pedro
  levanta la mano y la reunión se desmaya / el ascensor se vacía; A1-06: el abrazo con los brazos arriba / le roba la piedra
  a la mamá). Misma voz y reglas del video. Ver `geoda/videos/*/build_hooks_cd.py`.
- **Nada se repite**: si el brief pone la misma frase en el hook y en el primer plano (pasó en el A1-06), en esa variante
  se dice solo en el hook y ese plano se quita (nada de planos sin voz); se alargan 0,2-0,3 s otros planos con acción
  y el cierre para no bajar del mínimo de la etapa (ver `geoda/videos/GEO-MOFU-A1-06/build_ha.py`).
- **Guion exacto del brief**: cada frase tal cual; hooks A y B = dos archivos (HA, HB). Sin precios salvo que Camilo lo pida
  (Black Friday = "Paga 2 lleva 3", sin $). CTA del brief (K1…K7) + pill "Pago contraentrega · Envío gratis".
- **Zona segura**: ningún texto en los 250 px de arriba, 670 px de abajo ni 140 px de la derecha (el montador ya lo cumple).
- **Hook** en pantalla desde el fotograma 1 hasta el s3, dos líneas (blanca + amarilla). **Voz desde el fotograma 1.**
- **Siempre pantalla completa**: nunca `framed` (video reducido con fondo borroso). Si el texto no cabe, buscar la zona libre
  del cuadro con `hook_slots`, `hook_cx` + `hook_maxw` (hook angosto a un lado) y `sub_y` + `sub_cx` + `sub_scale`
  (subtítulo a un lado); ver `geoda/videos/GEO-MOFU-A1-06/build_hooks_cd.py`. Revisar cuadro a cuadro durante todo el plano.
- **Títulos lejos de las caras (incluye pelo y frente)** (Camilo, A1-08): en planos con persona, la imagen se pide con
  "el 40 % de arriba vacío (pared/techo), la cabeza en el centro del cuadro" y Kling con cámara fija (ver `FR` en
  `geoda/videos/GEO-BOFU-A1-08/assets.json`). Poner cajas manuales de cabeza y producto en `build_shots` (el detector falla
  cuando la persona mira abajo) y revisar cuadro a cuadro los 3 s del hook.
- **Ningún texto sobre caras, ni sobre la piedra o la etiqueta.** Subtítulos palabra por palabra; no repetir en titular
  lo que ya dice la voz (queda el subtítulo; usar íconos o números grandes).
- **Etiqueta perfecta o sin etiqueta.** Producto real (foto o clip revisado del kit) mínimo 2-3 s y en el cierre.
  Agua solo en la punta de la piedra. Piedra boca abajo → etiqueta invertida.
- **Nada de escenas estáticas**: TODOS los planos se mueven (personas, fondos y producto). Nunca una foto fija con zoom.
  **PROHIBIDOS los motion graphics** (regla 53, Camilo 2-dic): ni escenas 3D (`pipeline/m3d/`), ni 2D (`mg*.py`), ni gráficos
  animados sobre fotos (X, tachados, relojes, sellos, contadores). Todo es video con aspecto real: personas/manos/lugares
  (Kling/WAN), producto real (kit, video desde la foto real, o compuesto con `endcard_anim.py`). Lo que el guion pedía como
  gráfico se cuenta con una escena real. Solo quedan como gráficos el texto del hook, los subtítulos, la tarjeta del CTA y
  los emojis del guion como íconos.
- **POV: la voz nunca dice "POV"** (regla 50); "POV:" solo en el texto en pantalla.
  Producto real: video desde la foto real (Kling, sin giros) o fondo en video + producto real
  compuesto cuadro a cuadro (`tools/endcard_anim.py fondo.mp4 salida.mp4 dur alto base [x1,x2] [tubo]`). Cierre listo:
  `geoda/kit/producto/endcard_bano_anim.mp4` (10 s, producto en caja 259,960,801,1600).
- **La piedra no deja residuo**: nada de marca blanca, espuma, polvo ni rastro tipo roll-on; es un cristal translúcido que no
  cambia de forma. En el prompt: "clear translucent alum crystal, NOT a roll-on, NOT a cream, leaves no residue, the skin
  stays completely clean". Revisar la piel cuadro a cuadro tras cada pasada y usar solo tramos limpios, en ida y vuelta si hace
  falta duración (se ve como pasadas suaves). No usar Kling con el mismo cuadro de inicio y fin: deja la escena casi quieta.
  Medir el movimiento de cada plano (diferencia media entre cuadros cada 0,4 s; < 4 se ve quieto) y reforzar con cámara.
- **Entrevistas en la calle**: el hook abre con el plano completo (presentador + entrevistado en cuadro, él pregunta con el
  micrófono; solo él mueve los labios).
- **El avatar SIEMPRE en video haciendo algo** (regla de Camilo): nunca una foto fija de una persona o avatar con zoom.
  Toda imagen de una persona (cara, cuerpo o sus manos) se anima con Kling y se usa el clip con una acción (oler, rociar,
  aplicar, abotonarse, escribir, colgar la chaqueta…). (Ver también: nada de escenas estáticas.)
- **Labios**: la voz que se oye es de quien mueve los labios. Avatares UGC = voz en off (la avatar no habla a cámara).
  Personas que hablan (podcast, calle) = **una toma larga por persona** y solo su plano cuando habla, con la voz de Gemini como
  audio de `alibaba/wan-3.0/reference-to-video` (`image_urls` + `audio_urls`; `pipeline/tools/mkwan.py`: 0,2 s de silencio
  inicial y relleno al segundo entero). La voz final es ese audio de entrada cortado por frase (`cut_lines.py`) y cada plano
  arranca donde empieza su frase en el clip (`SS` en `geoda/videos/GEO-MOFU-A4-05/build.py`). Verificar con
  `pipeline/tools/lagchk.py` (desfase 0 ms; si una frase tiene una pausa interna comprimida, cortarla sin comprimir).
  Quien escucha debe tener la boca cerrada (revisar cuadro a cuadro; si la abre, acercamiento al que habla o regenerar).
- **La piedra nunca se deforma** (regla 52, Camilo 2-dic): en ningún clip IA la cúpula puede verse blanda, cremosa o con otra
  forma. Revisar con un recorte ampliado de la cúpula. `kit/broll/k_toalla_0.mp4` solo 0,45-1,5 s; luego `k_tapa_0.mp4`.
- **Sin precios** en ningún video (Camilo lo confirmó otra vez en el A4-04): las frases con $ se cambian por "Paga 2, lleva 3" o
  por "1 piedra te dura 1 año" (compliance del ángulo A4). K4 "Se agota" solo si el inventario de verdad está bajo:
  dejar la nota "confirmar antes de pautar".
- **Entrega**: loudnorm en dos pasadas (I=-14, TP=-1.5, `linear=true`) + `aresample=48000,alimiter=limit=0.84:level=disabled`
  (con `level` activado el limitador sube el volumen a -12,5 LUFS). Verificar -14 ±0,2.
- **Dentro de cada video, un personaje = una cara y una voz** (no cambian a mitad del video). Alternar voz de mujer y de
  hombre entre videos del lote.
- **Sin rótulo "Recreación con IA"** en ningún video (`ai_label=False`; decisión de Camilo del 25-nov). Al publicar, se activa la
  etiqueta de contenido IA de Meta/TikTok desde la plataforma.
- **Ritmo**: plano nuevo cada 2,5-3 s, sin pausas > 0,3 s, efecto de sonido en cada corte. Duración TOFU 21-39 s,
  MOFU 30-51 s, BOFU 18-24 s (usar `speed` 1.05-1.2 si sobra).
- **Compliance**: sin primeros planos de axila (planos medios con ropa), no decir "24 horas", "100 % natural",
  "sin aluminio", "antitranspirante" ni segundos de aplicación. Founder y reseñas NO se inventan: pedir material real.

## 1b. Personajes
Los personajes **pueden ser distintos en cada video** (decisión de Camilo): no hace falta repetir a Geo, al presentador ni
al podcast entre videos o chats. Si algo del kit sirve (`geoda/kit/personajes/`, `geoda/videos/*/assets.json`), se puede
reutilizar para ahorrar, pero no es obligatorio. Para personajes nuevos, preferir las dos voces del lote (`LOTES.md`).

## 2. Flujo por video
Carpeta del video en el repo: `geoda/videos/<ID>/` (build.py, motion.py si hay, `vo/`, `assets.json`, `NOTAS.md`).
Salidas pesadas (clips, mp4) en la carpeta de trabajo `G` (`cat ~/.geoda_work`): generados en `G/hf`, montaje en `G/<id>/`.

1. **Plan de planos**: tabla fila por fila (HA, HB, B1…, CTA) con la frase, el visual del brief y la fuente de cada plano.
   Antes de generar, reutilizar: `geoda/kit/` (producto real, b-roll revisado, Camila, set de podcast, audio) y los
   `assets.json` de otros videos (`python3 G/tools/assets.py fetch <assets.json> G/hf`).
2. **Generar** (desde `G/hf`, con `./hf.sh submit <endpoint> <nombre>.body.json <nombre>` y `./hf.sh wait <nombre> 900`):
   - Imagen: `marketing-studio/image` · `{"resolution":"1k","aspect_ratio":"9:16","quality":"medium","enhance_prompt":false,
     "prompt":…,"image_urls":[referencias]}` (US$0,053). Personaje con varias escenas en el video: primero una imagen maestra y luego las demás con
     ella como primera referencia ("the SAME woman as the first reference…"). Producto: las 2 URLs de `kit/README.md`.
   - Video sin diálogo: `kling-video/v3.0/std/image-to-video` · `{"prompt":…,"image_url":…,"duration":3-5,"sound":"off",
     "cfg_scale":0.6}` (US$0,071/s). En personas: "She does not speak, lips stay closed". Producto: "keeps exactly the same
     shape and label", sin giros. Kling suele entreabrir la boca al exhalar o sonreír: revisar la boca cuadro a cuadro y usar
     solo los tramos con la boca cerrada; si no alcanzan, pedir la acción de espaldas, de perfil lejano o en primera persona
     (manos) para que no se vea la boca. Para estirar un tramo bueno: cámara lenta con interpolación
     (`ffmpeg -vf "setpts=PTS/0.6,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1"`), nunca congelar una foto.
   - Video con diálogo: `alibaba/wan-3.0/image-to-video` · `{"prompt":…,"image_url":…,"duration":≤15,"resolution":"720p",
     "generate_audio":true}` (US$0,075/s); en el prompt las frases exactas entre «», acento colombiano, "lips perfectly synced".
   - Planos del producto que deben moverse: video desde la **foto real** (Kling i2v de `mano.png`, ej. `k_a9_b2`) o producto
     real compuesto sobre fondo en video (`tools/endcard_anim.py`). Ya NO se usan `motion_v3.py` ni `motion_a101_v2.py` (regla 53).
   - Revisar cada clip con una hoja de cuadros (ffmpeg) antes de usarlo: etiqueta, labios cerrados, piedra igual.
   - Guardar enlaces: `python3 G/tools/assets.py save G/hf geoda/videos/<ID>/assets.json <nombres…>`.
3. **Voz** (Gemini TTS, gratis): todas las frases de un personaje en **una** petición →
   `python3 G/tools/tts_multi.py narr.wav <Voz> perfil.txt frases.txt` (perfil = director's notes como en `geoda/videos/*/vo/`).
   Cortar: `pauses.py` (tramos reales por energía; NO usar marcas de tiempo de Gemini, se corren 1-2 s) →
   `verify_lines.py spec.json` (STT de cada frase aislada contra el guion; números "7:00" = "siete" está bien) →
   `cut_lines.py narr.wav vo 'HA:a-b,B1:a-b,…'` → `vo/<KEY>_t.wav` (pausas internas ≤ 0,18 s).
   Audio nativo WAN: mismas herramientas sobre el clip; `clip_audio=True` en la fila (ver `pipeline/build_a104.py`).
4. **Montaje**: copiar `geoda/pipeline/plantilla_build.py` a `geoda/videos/<ID>/build.py` y llenar (claves explicadas en la
   plantilla y en `pipeline/README.md`). Correr `python3 geoda/videos/<ID>/build.py` → `G/<id>/GEO_…_HA_<FMT>_v1.mp4` y HB.
5. **QA obligatorio**: `python3 G/tools/qa_sheet.py <mp4> G/lab/<id>.jpg 1.0 8` y mirar la hoja: textos fuera de caras,
   piedra y etiqueta; dentro de las guías; hook desde el cuadro 1; sin rótulo IA; CTA y producto real al final. Si algo falla,
   ajustar cajas protegidas (tercer elemento del plano), `sub_y`, `hook_slots`, `icon_x`, y volver a montar.
6. **Entregar cada video apenas esté** (SendUserFile, HA y HB) con su costo en USD (imágenes + segundos de video).

## 2b. Nombre de los archivos de ENTREGA
`<Ángulo> GEO <ETAPA>-<A#>-<NN>-Hook <X>-<Formato>.mp4` · ej. `Axilas que lucen más parejas GEO TOFU-A2-04-Hook B-Podcast.mp4` (formato al final desde el 26-nov; corrección: ` v2` al final),
sin CTA en el nombre (cada versión tiene su propio hook). Corrección de algo ya entregado: ` v2`, ` v3`… al final. Se monta con el nombre técnico de siempre y al entregar se
copia con `python3 geoda/pipeline/tools/nombre_entrega.py --copiar <carpeta_mp4> <GEODA_60/ETAPA/A#>` (ángulos en `LOTES.md`).

## 2b2. Voz y personas que hablan (reglas 45, 47 y 48)
- **Regla 51 (1-dic): voces con Gemini** (Higgsfield/Seedance se probó y se descartó). Cada perfil pide narración natural,
  expresiva y envolvente, con pausas, cambios de ritmo, énfasis en preguntas y emoción según el momento (ver REGLAS 51).
- Voz: Gemini TTS gemini-3.8-flash-tts (no lite), perfil de director con expresividad concreta, una toma por personaje;
  sin cambiar tono ni acelerar. Nada de voces nativas de WAN 3.0 (suenan robóticas).
- Hablar a cámara: voz de TTS → alibaba/wan-3.0/reference-to-video (image_urls + audio_urls, duración entera = audio
  rellenado con silencio); usar el audio del propio clip y verificar cada frase. Ejemplo: `videos/GEO-MOFU-A3-08` (v3).
- Productos superpuestos recortados (sin fondo blanco) y nunca sobre la cara, ni en acercamientos.

## 2c. BOFU extra
Si un ángulo tiene pocos BOFU, Camilo pide BOFU extra (regla 46): numeración siguiente del ángulo, guion HOOK → PROBLEMA →
PRODUCTO → SOLUCIÓN → CTA (18-24 s), 4 versiones (HC/HD con hooks nuevos y CTA alterno), formatos distintos entre sí.
Guiones primero en `geoda/brief_v2/guiones_bofu_extra.md`. Ejemplos hechos: `videos/GEO-BOFU-A1-09` (demo solo manos),
`-10` (UGC avatar con voz en off y video a 1,15x) y `-11` (motion graphics, `mg11.py`: hecho ANTES de la regla 53, ya no se repite).

## 3. Cierre del lote
- Carpeta `GEODA_60/<TOFU|MOFU|BOFU>/<A#>/` con los mp4 vigentes (CTA alternos en `CTA_alternos/`), `LEEME.txt` (video,
  duración, voz, CTA) y `.zip`; enviarlo con SendUserFile.
- Commit y push a la rama de **este** chat solo de lo propio: `geoda/videos/<IDs del lote>/`, voces usadas en
  `geoda/kit/VOCES.md` (como referencia), recursos nuevos reutilizables en `geoda/kit/`. No subir mp4 finales ni clips pesados (van en assets.json).
  Cambios al montador (`builder.py` y tools) solo si son compatibles con lo anterior, y decirlo en el commit y a Camilo.
- Resumen final: videos entregados, costo por video y total, y lo pendiente (p. ej. founder sin material real).

## 4. Problemas conocidos
- Cuota diaria de Gemini TTS (compartida entre chats): una sola petición por personaje y video; `tts_multi.py` prueba varios
  modelos. Si se agota: decirle a Camilo y seguir con lo visual; no cambiar de voz a mitad de un personaje.
- Palabras en inglés o siglas se dicen como suenan en español: "POV" = una sola palabra "pov" (en el texto para TTS escribir
  "Pob:"; "POV" lo deletrea y "Pov" a veces se come la "p"). Verificar con STT y contando sílabas en la señal.
- Gemini TTS a veces devuelve un WAV COMPLETO (cabecera RIFF + metadatos al final) en vez de PCM crudo. `tts_multi.py` ya lo
  detecta (desde el A1-07). Si una toma vieja (`*.wav.pcm` que empieza con `RIFF`) se cortó antes del arreglo, la primera
  frase trae un clic al inicio y la última un "pop" de ~0,15 s al final: revisar con la media de ventanas de 10 ms (|media| > 0,2
  = pop) y limpiar el `_t.wav` (silenciar los primeros 6 ms / recortar antes del pop) antes de montar.
- Regrabar una frase SIEMPRE con el mismo modelo de TTS de la toma principal (ver `OK <modelo>` en la salida): con otro modelo
  la misma voz sale más aguda. Si `tts_multi.py` cae a otro modelo, repetir forzando el modelo (A2-01).
- Emojis que la fuente no dibuja bien: 🌫️ (cuadro blanco), 👚 y 🤫 (pálidos). Seguros: 👇 🎁 📦 😬 ✅ 🪨 💧.
- Cuota diaria de TTS por modelo (FreeTier, ~decenas de peticiones): si `gemini-3.8-flash-lite-tts` da 429 por día, grabar
  TODO el video nuevo con otro modelo (`gemini-3.1-flash-tts-preview`) y regrabar con ese mismo. No mezclar modelos.
- **Sincronía de labios PERFECTA o labios cerrados** (Camilo, A2-03): Wan 2.7 con `audio_url` (nuestra voz) a veces sincroniza
  bien y a veces no (gira la cabeza, cierra la boca hablando, la abre en silencio); Seedance 2.5 y WAN 3.0 con referencia de
  voz tampoco son exactos. Revisar CADA plano hablado con `tools/lips_strip.py clip.mp4 voz.wav salida.jpg` (boca cada 0,1 s
  con la energía de la voz): la boca se abre con cada sílaba y se cierra en pausas y al terminar. Si no es perfecto, ese plano
  va con los labios cerrados (Kling: 'her lips stay completely closed, she does not speak') y la voz en off. Saltar los
  primeros ~0,4 s del clip si la foto de inicio tenía la boca abierta. Ver `geoda/videos/GEO-TOFU-A2-03` (v2).
- Gemini texto: usar `gemini-3.1-flash-lite-preview` (los otros suelen estar en 429).
- Higgsfield por MCP puede estar sin créditos: usar la API REST (`hf.sh`), que sí tiene.
- Clips de Kling con la etiqueta mala: usar el tramo bueno, cambiar por foto real animada, o `label_fix.py --tube --wipe --fit`
  (si la etiqueta nativa se ve bien, dejarla: Camilo prefiere la nativa a una sobrepuesta).
- Imágenes de IA pueden meter la piedra antes de tiempo o billetes en dólares: decirlo en el prompt ("pesos colombianos",
  "the stone is NOT in this scene").
