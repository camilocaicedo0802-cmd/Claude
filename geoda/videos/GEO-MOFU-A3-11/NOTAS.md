# GEO-MOFU-A3-11 · Rueda de prensa con un doctor · v1 (pedido especial de Camilo, 2-dic)

- Pedido: un doctor en rueda de prensa, con micrófonos de varios medios, que explique por qué la piedra de alumbre es mejor que los
  desodorantes y perfumes. Primera idea ("los parabenos son tóxicos", atacar con miedo): no se hizo (afirmación de salud sin sustento,
  experto inventado; Meta/TikTok la rechazan y el brief la prohíbe). Camilo pidió seguir con el doctor "dando datos más reales".
- El doctor es un personaje hecho con IA (cara: `kit/personajes/doctor/doctor_ref.png`, imagen IA que entregó Camilo). En la v1 llevaba el rótulo
  'Recreación con IA' en pantalla; en la v2 se quitó (Camilo) y queda la etiqueta de IA de la plataforma al publicar.
  Micrófonos sin logos de medios reales. El doctor habla de la categoría (piedra de alumbre); el nombre GEODA y la oferta los dice
  una voz de marca.
- Solo datos con sustento: el sudor casi no huele, el olor lo producen las bacterias; muchos desodorantes lo tapan con perfume; el
  perfume es una de las causas más comunes de alergia por cosméticos; dejan rayas blancas y manchas amarillas; la piedra es un mineral,
  sin perfume, que ataca la bacteria que causa el olor (texto de la página); sigue sudando normal, ayuda a neutralizar el olor; no
  mancha la ropa; bien cuidada, una piedra dura un año. **Sin parabenos** (la lista de ingredientes de GEODA no está confirmada: decir
  algo de parabenos da a entender 'GEODA sin parabenos'); si Alberto confirma el INCI, se puede agregar. Sin 'tóxico', 'sin químicos',
  '100 % natural' ni 'hipoalergénico'.
- Voces (regla 51, una toma por personaje, frases verificadas con STT aislado): doctor **Rasalgethi**, periodista (M) **Aoede**,
  periodista (H) **Orus**, voz de marca **Sulafat**. La cuota de gemini-3.8-flash-tts se agotó: doctor, periodista H y marca salieron
  con gemini-3.1-flash-tts-preview (completo); la periodista M con 3.8. Cada personaje con un solo modelo.
- Labios (reglas 45 y 47): `alibaba/wan-3.0/reference-to-video` con la voz del doctor como audio (`wan_audio/a_doc.wav`: D1, D4, D6,
  D10 · `a_doc2.wav`: D6, D8, D10 desde un segundo ángulo). Se usan D1 y D4 de la toma 1 y D6, D8, D10 de la toma 2 (en la toma 1
  sonreía mostrando los dientes en D6/D10). Cada plano arranca donde empieza su frase en el clip (`*_ss.json`). Desfase medido
  voz/labios (lagchk): entre -40 y +10 ms. D4 con corte a plano cerrado (segunda cámara) a mitad de frase.
- Hooks (periodista de espaldas con micrófono; su boca no se ve; el doctor escucha con la boca cerrada, Kling):
  - HA (K5, ~45,7 s): '¿Qué te echas en la axila / todos los días?' · HB (K5): '¿Por qué cambian el desodorante / por una piedra?'
    (plano general de la sala, flashes) · HC (K2, hook nuevo): '¿El perfume en la axila / sirve de algo?' (sala con árbol de
    Navidad) · HD (K2, hook nuevo): '¿Lo que huele / no es el sudor?' (micrófonos y celulares encima; solo 0-1,85 s del clip en ida y vuelta: desde 2,2 s el doctor entreabre los labios).
  - El texto de los hooks dura toda la pregunta (las preguntas duran 2,5-4,6 s) y va al pecho cuando la cabeza está arriba (regla 44).
- Cuerpo: doctor (D1) · bacterias (v1: animación del A3-03; v2: b-roll al microscopio) · aerosol genérico (A3-03) · doctor (D4, medio -> cerrado) · rayas
  blancas y mancha amarilla (A5-01) · doctor 2.º ángulo (D6) · producto REAL: la mano destapa la piedra + GEODA en la mano (kit, A1-09)
  · doctor (D8) · tela limpia + ✅ (A5-01) · doctor (D10). Producto en la mesa del doctor desde el s4,6 (etiqueta revisada).
  Cierres: K5 domicilio (A1-09) + producto real en el baño; K2 GEODA con moño (A3-03) + producto real junto al árbol.
- Duraciones: HA 45,7 s · HB 45,5 s · HC 47,0 s · HD 47,7 s (MOFU 30-51 s), -14 LUFS. QA: textos fuera de la cara (cajas manuales:
  el detector se confundía en los hooks), de la piedra y de la etiqueta; zona segura; hook desde el cuadro 1.
- MOFU 30-51 s. Costo: 6 imágenes (US$0,32) + 20 s Kling (US$1,42) + 27 s WAN 3.0 720p (US$2,03) = **US$3,77**. Voces gratis.

Montaje: `python3 build.py` (clips en assets.json -> G/hf; además k_d3_spray y k_d3_hc del A3-03, k_a9_b2 y k_a9_dom del A1-09,
k_a5_b1/b2/b7 del A5-01, k_p_xmas del A2-02; bacterias: `videos/GEO-TOFU-A3-03/mg303.py bacterias 4.0`, que necesita
`G/a308/cut/rollon.png` del A3-08 solo para la otra escena).

## v2 (2-dic) · cambios de Camilo
- Sin el rótulo 'Recreación con IA' en pantalla (`ai_label=False`, como el resto de los videos, regla 29). Al publicar, activar la
  etiqueta de contenido IA de Meta/TikTok: el doctor es un personaje hecho con IA.
- Sin motion graphics: la animación de bacterias (gota + puntitos del A3-03) se cambió por un b-roll realista de bacterias sobre la piel
  al microscopio (`a3_bact` imagen + `k311_bact` Kling 4 s), sin el ícono 🦠. Subtítulo arriba: la colonia de bacterias queda libre.
- Lo demás igual (labios, voces, hooks, cierres). Costo extra: 1 imagen + 4 s de Kling = US$0,34 (total del video US$4,11).

## v3 (2-dic) · corrección de Camilo: 'no se tapa al avatar'
- El texto de los hooks A, B y C ya no va sobre el doctor: más pequeño (`hook_scale`, opción nueva del montador, compatible) y abajo,
  sobre los micrófonos o el público; el doctor se ve completo. HB con texto más corto: '¿Por qué la gente / se pasa a la piedra?'.
  HD sin cambios (el texto ya iba arriba de la cabeza). Sin costo extra.
