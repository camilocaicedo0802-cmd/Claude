# GEO-MOFU-A4-05 · Podcast · v1 (entregado 2-dic)

- Guion del brief (`guiones_60.json`) con dos cambios pedidos/decididos por Camilo (1-dic):
  - La invitada es **una persona del equipo de GEODA**, nunca "el fundador" (el brief no permite inventarlo). El HB dice
    "Le pregunté al equipo de Geoda cuánto dura la piedra, sin rodeos".
  - **Sin cifras de báscula**: "¿Y tienen prueba? / La estamos pesando cada mes. Mira." se cambió por
    "¿Un año entero?" / "Sí. Bien cuidada, una piedra te dura un año." (compliance: "1 piedra dura 1 año" siempre con las
    condiciones de cuidado). Sin precios.
- CTA principal **K8** (Hook A y B): "Paga dos y lleva tres: una para ti y dos para regalar. Pídelo hoy." · alterno **K2 Navidad**
  (Hook C y D, hooks nuevos).
- Personajes (una cara y una voz cada uno, regla 35):
  - Host (H, ~34, camisa verde oliva) · voz **Sadaltager** (gemini-3.8-flash-tts, una toma: `vo/host.wav`).
  - Persona del equipo de GEODA (M, ~36, blusa azul petróleo) · voz **Kore** (gemini-3.8-flash-tts, una toma: `vo/guest.wav`).
  - Perfiles con el estilo de la regla 51 (natural, expresivo, preguntas que suben, pausas): `vo/perfil_*.txt`.
- Set: estudio de podcast cálido, 2 micrófonos de brazo, paneles acústicos, lámparas (imágenes `g45_*` en `assets.json`).
- Labios (reglas 45 y 47): cada toma con voz es `alibaba/wan-3.0/reference-to-video` con su audio (`wan_audio/`, 0,2 s de silencio
  al inicio y relleno hasta el segundo entero). Hooks HA/HB en plano de los dos (ella escucha con la boca cerrada: revisado cuadro a
  cuadro), HC/HD el host solo; una toma larga del host (B1+B7+B9) y una de la invitada (B2+B8+B10: levanta la GEODA y al final
  señala a cámara). La voz final es el audio de entrada cortado por frase (`vo/<K>_t.wav`) y cada plano arranca en el punto del
  clip donde empieza esa frase (`SS` en `build.py`). Desfase medido voz/labios (correlación con el audio del clip): 0 ms en todas
  las tomas de las 4 versiones (el B8 se cortó sin comprimir su pausa de 0,26 s para no correrse 70 ms).
- B1 con corte de cámara (plano medio -> cerrado) en la pausa comprimida de "Vamos sin rodeos | ¿De verdad dura un año?".
- Insertos: (1) aplicación con la GEODA real (A3-03) + pasadas suaves (A3-10); (2) toalla (kit); (3) ducha (Kling) a 0,65x con X
  roja; (4) **caída en cámara lenta 3D local** (`m3d_a405.js`, costo US$0): la GEODA cae girando, se congela a centímetros del
  piso de baldosas (no se rompe en pantalla) y salta la señal de alerta. Números de paso grandes 1-4 arriba (no repiten la voz,
  regla 11); sin titulares que repitan la voz.
- Cierre K8 (`insertos.sh`): mesa del podcast (Kling, cámara quieta, moños rojos en la mesa) + **3 GEODA reales** compuestas
  cuadro a cuadro (recorte real, tinte cálido `EC_TINT` nuevo en `endcard_anim.py`) y un moño fotorrealista que aparece sobre la
  1.ª y la 3.ª ("una para ti y dos para regalar"). K2: GEODA real con moño junto al árbol (A2-02).
- Regla 38: HA ya pregunta "¿de verdad dura un año?" -> sin B1; HB ya dice "sin rodeos" -> el B1 es solo "¿De verdad dura un año?";
  HC ya dice "¿Un año con una sola piedra?" -> sin B7 ("¿Un año entero?").
- Hooks: HA '¿De verdad una piedra / dura un año?' (pone el reloj de arena junto a la piedra) · HB 'Le pregunté al equipo /
  cuánto dura' + sello SIN RODEOS (le acerca el micrófono) · HC '¿1 año con 1 sola piedra? / Yo tampoco lo creía' (pasa las hojas
  del calendario) · HD '¿La vas a regalar? / Haz que dure 1 año 🎁' (pone el regalo junto a la piedra).
- MOFU 30-51 s: HA 30,2 s (sin B1; la tarjeta K8 0,9 s más larga para no meter pausas en la voz) · HB 30,8 s · HC 31,3 s · HD 32,1 s.
  STT de las 4 versiones: frases exactas y "Geoda" bien dicho. -14 LUFS.
- Costo A4-05: 10 imágenes US$0,62 + 31 s WAN 3.0 720p US$2,33 + 10 s Kling US$0,71 = **US$3,65** (voces Gemini y 3D sin costo).

Montaje: `bash insertos.sh` (moño, cierre K8, ducha con X, caída 3D) y luego `python3 build.py` (tomas en `assets.json` -> `G/hf`).

## v2 (2-dic) · corrección de Camilo
- 0:10 (paso 2, "sécala"): en el clip de la toalla del kit la cúpula de la piedra se veía como crema/deformada después de
  secarla. Ahora el plano usa solo el tramo 0,45-1,5 s de `k_toalla` (a 0,65x, la piedra tapada por la toalla o lisa) y sigue
  con `k_tapa` (GEODA real con la tapa puesta, intacta) en "usarla". El subtítulo de ese paso va arriba (`sub_y=440`), nunca
  sobre la piedra ni la tapa. Regla nueva 52. Lo demás igual (labios 0 ms, -14 LUFS); sin costo adicional.
