# GEO-TOFU-A4-02 · Street interview · v1 (entregado 1-dic)

- Guion del brief (`guiones_60.json`), frases tal cual. Black Friday ya terminó (30-nov): **CTA principal K2 Navidad** (Hook A y B)
  y **alterno K5 contraentrega** (Hook C y D, hooks nuevos). Sin precios.
- Calle de Medellín, micrófono de mano con espuma verde azulada sin logo, cámara en mano, **ambiente de calle real** (Epidemic Sound
  vía Higgsfield: "Ambience, Urban, City, Street, Light Traffic, Pedestrians, Walla", una descarga por versión) + música suave.
- Personajes (una cara y una voz cada uno, regla 35):
  - Presentadora (M, ~30, paisa, chaqueta mostaza) · voz **Pulcherrima**. Va mujer porque el A4-01 fue voz de hombre (regla 12).
  - Entrevistada 1 del centro comercial (M, ~35, blusa coral) · **Despina**.
  - Entrevistado 2, estudiante con mochila (H, ~22) · **Zubenelgenubi**.
  - Entrevistada 3, señora del mercado (M, ~62) · **Gacrux**.
  - HC: señor que sale de la farmacia con la bolsa (no habla).
- Voces: el cupo diario de gemini-3.8-flash-tts estaba agotado → **todo el video con gemini-3.1-flash-tts-preview** (regla 47,
  mismo modelo para todos). Una toma por personaje. Regrabadas enteras: la entrevistada 1 (decía "Y ahora sí…"), la señora
  (decía "No… nunca…") y la presentadora (decía "Geuda"; la 2.ª toma salió incompleta y luego se acabó el cupo del día).
  De la toma 1 de la presentadora se usan sus frases en cámara (hooks, B4, B6); el **cierre (K2/K5) se regraba con el mismo
  modelo y la misma voz** escribiendo "Geóda" (ver abajo).
- Labios (reglas 45 y 47): la voz de cada escena se mandó como audio a `alibaba/wan-3.0/reference-to-video` (audio rellenado
  con silencio hasta la duración entera; `wan_audio/`). Cada frase usa el audio DE SU PROPIO clip (`vo/cortes_clips.json`)
  y se verificó transcribiéndola sola. Las entrevistadas: un clip con sus dos frases (en el silencio del medio sacan el
  celular / miran la piedra incrédulos).
- Regla 41 (hooks con plano completo, solo ella mueve los labios): WAN hace que quien escucha abra la boca al terminar la
  pregunta. Se rehicieron HA, HB y HD con el silencio al inicio y la instrucción más firme: sirvió la nueva del HB; en el HA
  (toma 1) y el HD (toma 2) las últimas décimas van con un **acercamiento a la presentadora** (misma toma: sus labios siguen
  sincronizados; el entrevistado queda fuera de cuadro).
- Producto real: GEODA en la mano en la calle (imagen con las 2 fotos reales + Kling 5 s; etiqueta revisada cuadro a cuadro,
  sin titular encima y el subtítulo fijo arriba, `sub_y=300`), demostración del kit (grifo, axila de mujer del A3-10, tapa) y
  cierres reales: K2 = GEODA en el baño ("…que sí se usa todos los días") + GEODA con moño de Navidad; K5 = domicilio del A1-09
  + baño. Nota: el guion pone la piedra en el s12-15; queda en el s12,5 (la regla 25 pide antes del s10, pero se respeta el
  orden del guion del brief: la piedra entra como descubrimiento).
- Textos: los del guion que repetían la voz ('1 al mes', '2 al mes', 'Nunca lo conté', '¡No le creo!', 'Hagamos la cuenta')
  se quitaron (regla 11): quedan los subtítulos, arriba sobre el fondo (regla 44: los cuerpos llegan al borde de la zona segura).
- Hooks: HA '¿Cuántos desodorantes / compras al año?' (carrito lleno de frascos) · HB '¿Cuánto gastas en / desodorante al año? $$$'
  (le llueven billetes) · HC '¿Y todo eso / te dura cuánto? 😬' (bolsa de la farmacia) · HD 'Apuesto a que no sabes / cuántos
  compras al año' (factura larguísima que cae al piso).

Montaje: `python3 build.py` (tomas en `assets.json` → `G/hf`; ambiente en `G/a402/amb/amb_calle_<HK>.mp3`).

## Ajuste de Camilo sobre la previa (1-dic)
- Hook A: se quitó el acercamiento final a la presentadora (salía callada, 0:02). El plano completo termina con la pregunta
  (clip 0,23-2,44 s, antes de que el entrevistado abra la boca) y `vo/HA_t.wav` se recortó igual.
- Hook A a **1,2x** por pedido de Camilo (imagen y voz juntas con atempo, sin cambiar el tono; `speed=1.2` y el texto del hook
  hasta el s3 real con `hook_text_until=3.6`). Queda en ~25 s.
- Camilo aprobó pasar también B, C y D a 1,2x: las 4 versiones quedan entre ~23 y ~25 s (el HD conserva su acercamiento, que sí habla).
- Cierre (1-dic): prueba con Seedance 2.5 y la voz de la presentadora como referencia (`sd42_cta`, US$1,65): natural y "Geoda" bien,
  pero otra voz. Camilo decidió regrabar el cierre con su misma voz de Gemini (Pulcherrima, 3.1) cuando vuelva el cupo.
- Cierre final (1-dic, 3:16 a. m.): `regrabar_cierre.sh` → `vo/cierre.wav` (gemini-3.1-flash-tts-preview, Pulcherrima, "Geóda").
  K2 dijo "Geoda" bien; en K5 sonó "Gioda", así que se pegó el "Se llama Geoda" del K2 (misma toma) delante de "y no pagas nada
  ahora…" (K5_t.wav = cierre.wav 0,12-1,64 + 0,07 s + 12,57-16,24). STT: ambos exactos y "Geoda" 3/3.
- Entregado a 1,2x: Hook A 26,1 s · B 26,6 s · C 23,4 s · D 24,6 s; -14 LUFS.
- Costo A4-02: US$4,10 (9 imágenes, 43 s WAN, 5 s Kling) + prueba Seedance del cierre descartada US$1,65 = US$5,75.
