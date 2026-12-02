# GEO-BOFU-A4-07 · "Founder" adaptado: Julián, del equipo de GEODA · v1 (entregado 2-dic)

- El brief pide fundador real o clon IA con consentimiento y rótulo. Sin ese material se hizo como el A4-05 (Camilo eligió
  "persona del equipo"): **Julián, del equipo de GEODA**, en la bodega. Nunca se dice ni se rotula "fundador" (el nombre de
  archivo dice "Founder" porque es el formato del brief). Guion adaptado en `brief_v2/guiones_bofu_extra.md`.
- **Sin precios**: "Pagas 3 y llevas 5 por $139.990" -> "Pagas tres, y llevas cinco."; "Sale a menos de $28.000 la piedra" ->
  "Y cada piedra te dura un año." (compliance A4). Oferta del cuerpo: combo paga 3, lleva 5 (del brief).
- CTA principal **K8** (Hook A y B) · alterno **K2 Navidad** (Hook C y D, hooks nuevos).
- Voz H (el A4-06 fue de mujer): Gemini TTS gemini-3.8-flash-tts, voz **Achird**, una toma (`vo/narr.wav`).
- Labios (regla 45): `alibaba/wan-3.0/reference-to-video` con la voz de cada clip (`wan_audio/`): HA, HC, HD, una toma larga del
  cuerpo (B1+B2+B4) y un clip aparte para "Lo pensamos para la familia entera" (B1A, solo HA: en la toma larga WAN se comió el
  inicio). Frases con labios cortadas SIN comprimir pausas (las del reparto quedan en 0,34-0,37 s); en el HD la pausa de 0,49 s
  se comprime con un corte de cámara (medio -> cerrado). Desfase medido (`pipeline/tools/lagchk.py`): 0 ms en todas las tomas.
- El HA se regeneró: WAN había dejado 4 piedras en vez de 5 (`w47_ha2`, 5 en todo el clip).
- Producto real: 5 GEODA reales sobre la mesa de la bodega (B3 y el Hook B) y el cierre K8 con 3 GEODA reales, 2 con moño
  (endcard_anim + moño fotorrealista del A4-05); K2 con la GEODA real con moño (A2-02).
- **Regla 53 (sin motion graphics, 2-dic)**: el Hook B era un botón 3D "3 = 5"; se cambió por las 5 GEODA reales en la mesa.
- Regla 38: HA = B1 -> en HA el B1 es "Lo pensamos para la familia entera."; HB ya dice "paga tres y lleva cinco" -> sin B3.
- Hooks (texto arriba, sobre la pared): HA 'Por qué armamos / el combo familiar' · HB 'Combo familiar: / paga 3, lleva 5' ·
  HC 'Diciembre / en la bodega 🎁' (mete una GEODA con moño en una caja) · HD '¿En tu casa / son 5?' (muestra 5 dedos).
- BOFU 18-24 s: HA 20,6 · HB 18,8 · HC 22,5 · HD 21,8 s; -14 LUFS. STT: frases exactas, "Geoda" bien dicho.
- Costo: 8 imágenes US$0,51 + 30 s WAN US$2,25 + 10 s Kling US$0,71 = **US$3,47**.

Montaje: composiciones (`endcard_anim.py` sobre `k47_mesa`: 5 GEODA y 3 con moños, ver `G/a407/tmp`) y `python3 build.py`.

## v2 (2-dic) · corrección de Camilo
- El final dice **"Paga tres y lleva cinco"** (la oferta del cuerpo) en las 4 versiones: HA/HB "Paga tres y lleva cinco: una para
  cada uno en la casa. Pídelo hoy." con 5 GEODA reales (3 atrás, 2 adelante) en la mesa de la bodega y tarjeta "PAGA 3 LLEVA 5 /
  Una para cada uno en casa"; HC/HD "Regala algo que sí se usa todos los días: Geóda. Paga tres, lleva cinco, y repártelas en
  Navidad." con tarjeta "REGALO DE NAVIDAD / Paga 3 lleva 5". Voz Achird, misma voz y perfil (`vo/cierre.wav`, gemini-3.8).
  STT: "Geoda" bien dicho. Lo demás igual. Sin costo de generación.
