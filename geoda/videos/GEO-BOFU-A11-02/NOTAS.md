# GEO-BOFU-A11-02 · UGC con avatar IA (familia) · v1

- Familia: Julián (papá nuevo, ~44, Bogotá; barba corta, camiseta azul de botones), `kit/personajes/julian/julian_ref.png`;
  Patricia y Samuel (los del A11-01, pedido de Camilo) y Sofi (hermana menor, trenzas, saco amarillo). Foto de los cuatro:
  `kit/personajes/julian/familia_ref.png`. Compliance A11: menores siempre vestidos, sin planos del cuerpo, sin edades.
- **Sin precios** (Camilo, 2-dic): la fila "$139.990: menos de $28.000 por piedra" va como **"Y cada piedra te dura un año"**.
- Voz en off: Julián (H; alterna con la mamá del A11-01), Gemini TTS, voz Sadachbia, una sola toma con ritmo pausado.
  Modelo: **gemini-3.1-flash-tts-preview** en todo el video: la cuota diaria del 3.8 se agotó (respaldo de la regla 47). La
  primera toma (3.8, ritmo ágil) dejaba el Hook A en 15 s, por debajo del mínimo BOFU (18 s); ver `vo/cuts.txt`.
- **La API REST de Higgsfield se quedó sin saldo** tras la imagen del papá ("credit balance is too low"). Las 4 escenas
  (gpt_image_2_6, 1 crédito c/u) y los 4 clips (Kling 3.0 Turbo 720p 5 s, 7,5 créditos c/u) se generaron con la cuenta
  Higgsfield conectada por MCP: 34 créditos del plan. Para volver a la API REST hay que recargar su saldo.
- Labios (regla 45): nadie habla. Hook B: del clip solo 0-2,72 s a 0,75x con interpolación (`tmp/hb_slow.mp4`); después la
  mamá y los niños sonríen con dientes. Papá en la puerta 0,2-1,6 s; Samuel 0-1,9 s; papá con el frasco 0,3-3,1 s.
- El brief repite el hook A en el primer plano (HA = B1): en HA no va B1 (regla 38). En HD tampoco: el hook D ya muestra las
  cinco piedras y con B1 pasaba de 24 s. Textos del brief que repiten la voz no van como titular (regla 11).
- Insertos 3D (regla 49, `m3d_a112.js`, US$0): cinco GEODA con el nombre de cada uno (PAPÁ, MAMÁ, SAMU, SOFI, ABUE), tarjetas
  PAGA 3 → LLEVA 5, anillo de 12 meses "1 AÑO", sello de 14 días (con la GEODA al centro para que la etiqueta no se corte) y
  cinco regalos de Navidad que se abren. `text3D` deja en blanco las letras con hueco (P, A): para palabras usar `card`.
- Cierres con producto REAL: K8 = baño animado del kit + 3 GEODA reales (`endcard_anim.py k_banofondo_anim.mp4 k8_ec.mp4 8 500
  1600 250,520,790 tubo`) + moño (`mono_rojo.png`, 104 px en 468,1176 y 738,1176: la 2.ª y la 3.ª, "dos para regalar").
  K2 = el cierre de Navidad del A11-01.
- 4 versiones: HA (cinco piedras con nombre) y HB (la familia con la GEODA) con K8 "PAGA 2 LLEVA 3 · Para ti y para regalar";
  HC ("En mi casa, todos usaban mi desodorante") y HD ("Cinco regalos de Navidad, resueltos con un solo pedido") con K2 Navidad.
- El guion mezcla dos ofertas (cuerpo: combo familiar paga 3 lleva 5; cierre: paga 2 lleva 3), tal cual el brief.

Montaje: `cp m3d_a112.js <trabajo>/m3d/a112.js`; jobs de `jobs.txt` (`{"mod":"a112","scene":"<ha|b1|b2|b3|b4|hd>","dur":…}`) con
`runjobs.sh <trabajo>/m3d/out112`; `python3 tools/assets.py fetch assets.json <trabajo>/hf`; rehacer `tmp/hb_slow.mp4`, `tmp/k8_ec_bow.mp4`
y `tmp/xmas_ec_bow.mp4` (comandos arriba y en las notas del A11-01); `python3 build.py` y `python3 pipeline/tools/loud14.py`.

## v2 (2-dic) · correcciones de Camilo
- **Una sola oferta en todo el video**: el cierre ya no dice "paga 2 y lleva 3" (K8 y K2 del brief), sino **"paga 3, lleva 5"**,
  igual que el cuerpo. Frases nuevas (misma voz Sadachbia y mismo modelo gemini-3.1-flash-tts-preview, `vo/frases_v2.txt`):
  "Paga tres y lleva cinco: una para ti y cuatro para tu familia. Pídelo hoy." y "Regala algo que sí se usa todos los días:
  GEODA. Paga tres, lleva cinco, y reparte en Navidad." Verificadas con transcripción; tono 176 / 174 Hz (cierre v1: 170 Hz).
  Tarjetas: "PAGA 3 LLEVA 5 · Para toda la familia" y "REGALO DE NAVIDAD · Paga 3 lleva 5". Las frases de la v1 quedan en `vo/v1/`.
- Cierres con **cinco GEODA reales**: `endcard_anim.py <fondo> <salida> 8 390 1600 132,336,540,744,948 tubo` sobre el baño del
  kit (`tmp/k8_ec5.mp4`) y sobre la sala con árbol (`EC_TINT=1.0,0.96,0.9`, + moño de 84 px en y=1262 sobre cada una,
  `tmp/xmas_ec5_bow.mp4`).
- **Sello de 14 días** (`m3d_a112.js`, escena b4): la cara es plana, fondo aguamarina con "14" y "DÍAS DE GARANTÍA" en blanco,
  sin brillo y sin confeti por delante. Antes el "14" era `text3D` y el 4 salía con huecos de otro color. OJO: el sello del
  A3-07 (`m3d_a307.js`, b4) usa ese mismo `text3D`.
- Duración v2: Hook A 19,9 s · B 23,5 s · C 23,8 s · D 22,6 s. Sin costo adicional (voz y 3D gratis; mismos clips).

## v3 (2-dic) · sin motion graphics (regla 53)
- Camilo: prohibidos los motion graphics. Los seis insertos 3D de la v2 se cambiaron por escenas con aspecto real (Kling 3.0
  Turbo por la cuenta MCP; imágenes gpt_image_2_6 con las fotos reales del producto como referencia):
  - Hook A y B1: cinco GEODA en el lavamanos, cada una con su nombre en cinta sobre la tapa (PAPÁ, MAMÁ, SAMU, SOFI, ABUE);
    la mano del papá pone la quinta (`k13_fila`; el frame 1 del brief).
  - B2 "Combo familiar: paga tres, lleva cinco": la caja del pedido abierta en la mesa con las cinco GEODA (`k13_caja`, 0-3 s).
  - B3 "Y cada piedra te dura un año": GEODA real a contraluz (`k_a9_b2`, A1-09), producto real antes del segundo 10.
  - B4b "y tienes catorce días de garantía": las manos de la familia sacan cada una su GEODA de la caja (`k13_caja`, desde 4 s).
  - Hook D: el papá pone el quinto regalo en la fila bajo el árbol (`k13_hd`).
- Lo demás igual que la v2 (voz, cierres con cinco GEODA reales, oferta única "paga 3, lleva 5").
- Costo v3: 3 imágenes (3 créditos) + 3 clips Kling (5 + 8 + 5 s: 7,5 + 12 + 7,5 créditos) = 30 créditos MCP.
