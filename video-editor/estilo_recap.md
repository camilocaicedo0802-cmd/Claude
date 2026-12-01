# estilo_recap.md — Tipografía en movimiento (referencia `Referencia_305.mp4`) + estilo de la casa 305

Fuentes: `Referencia_305.mp4` (720×1280, 29,97 fps, 46,4 s), 4 fotogramas/s del vídeo entero + tiras a 30 fps de 6 entradas de texto + 10 vídeos ya editados de 305 Media Club (carpeta de Drive del cliente).
Valores en píxeles de un lienzo 1080×1920 (la referencia ×1,5). **[SUPOSICIÓN]** = no medible directamente.
Las reglas de la §9 de `estilo.md` (correcciones del cliente) se aplican también aquí.

---

## 1. Sistema tipográfico (lo que define la referencia)

Tres voces tipográficas que se **mezclan en la misma frase** con tamaños muy distintos:

| Voz | Fuente usada | Fuente de la referencia (identificada) | Uso | Tamaño |
|---|---|---|---|---|
| **Serif display** | **Playfair Display** 400 (recta y cursiva) | Didone de alto contraste: misma x-height alta, terminaciones en gota y "g" de doble piso (comparadas sobre "But here's the thing" y "I'm blessed,") | Palabra emocional principal ("People", "blessed", "matters", "Views", "practice.") | 180–330 px |
| **Sans gruesa cursiva** | **SF Pro Display Black Italic** (cliente) | Grotesca heavy italic ("the data", "markets", "can't sell") | Palabra de acción/dato | 120–200 px |
| **Sans fina** | **Inter Display Light** (recta) y SF Pro Medium Italic | Grotesca light ("homeowners", "opportunities", "and I", "have") | Subtítulos y palabras de enlace | 42–70 px |

- Composiciones **escalonadas**: la palabra pequeña de enlace va arriba-izquierda o arriba-derecha de la grande, solapándose ~20 % ("and I / **the data** / have"; "But / **here's** / the **thing**").
- Interletraje: serif −0,01 em; sans cursiva −0,02 em; sans fina 0.

## 2. Texturas y color de las letras

| Nombre | Relleno (degradado vertical salvo indicación) | Ejemplo en la referencia |
|---|---|---|
| Perla | #FFFFFF → #C8C4DE, 88 % opacidad | "People say", "I'm blessed" |
| Lila | #B07FE0 → #F0A6E8 | "the data" |
| Oro | #A87B2C → #F3D27A (diagonal) | "can't sell" |
| Océano | #2A5AB8 → #7A3FC0 con reflejo #5FB4FF | "here's the thing", "matters" |
| Turquesa | #2F8F9A → #7FE0D6 | "markets" |
| Neón rosa | #FF4FD8 sólido + resplandor 0 0 24px / 0 0 60px | "74 %", "73 %" |
| Rojo 305 | #E1262C (rojo del logo, medido 211,38,41 → aclarado) | identidad de la casa |

- Las palabras serif grandes van **semitransparentes (85–92 %)**: se ve el vídeo a través.
- Las palabras grandes van **detrás de la persona** cuando coinciden con la cabeza o el torso (recorte de la persona).

## 3. Animación de las letras (medido a 30 fps)

| Movimiento | Duración | Detalle |
|---|---|---|
| Entrada serif grande | 6–8 fotogramas | desde escala 1,25 + desenfoque 18 px + opacidad 0 → escala 1 nítida; luego **deriva continua** +3 % de escala durante toda su vida |
| Entrada sans cursiva | 4–6 fotogramas | sube desde +60 px (o entra lateral desde ±200 px) con **desenfoque de movimiento** direccional, opacidad 0→1 |
| Palabras de enlace | 3–4 fotogramas | aparecen con **inclinación 3D** (rotateY ±35° → 0, perspectiva 800 px) + desenfoque 6→0 |
| Número neón | 6–8 fotogramas | sube desde abajo con desenfoque vertical, semitransparente, resplandor que respira |
| Salida | 3–4 fotogramas | desenfoque 0→12 px + opacidad → 0 (o corte con la transición) |
| Subtítulo pequeño | 2 fotogramas por palabra | fundido + desenfoque 4→0; bloque de 1–3 palabras a la altura del pecho (y ≈ 1100–1300) |

- **Transiciones**: destello blanco (sobreexposición 3–5 fotogramas), zoom-blur radial (4 fotogramas), corte seco.
- **Elementos gráficos**: píldoras de cristal moradas (fondo #6B3FA0 al 55 %, borde 2 px #B58CFF, resplandor) que entran con rebote; barra de progreso neón con % que cuenta; iconos de redes con pop.

## 4. Estilo de la casa (vídeos ya editados de 305)

- BTS: cámara en mano, selfie hablando + tomas del equipo grabando; subtítulos blancos cursivos pequeños; palabra clave en negrita blanca con segunda palabra en rojo; logo 305 grande al final; destellos de luz cálidos entre planos.
- **Qué mejoramos** (petición del cliente: "exagera con las letras, no lo hagas exactamente como los que ya están"): composiciones tipográficas en capas como la referencia, texturas en degradado, palabras detrás de la persona, entradas 3D y con desenfoque de movimiento, letras que siguen moviéndose mientras están en pantalla.

## 5. Sonido

- Voz **original sin procesar** (regla del cliente).
- Música de licencia libre (Artlist) acorde al mensaje; SFX **solo de la carpeta del cliente**; **tecleo** en los textos pequeños; whoosh en las palabras grandes; pop en píldoras; golpe grave en la palabra principal de cada bloque.
