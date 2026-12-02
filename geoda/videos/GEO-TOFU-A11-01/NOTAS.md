# GEO-TOFU-A11-01 · UGC con avatar IA (mamá) · v1

- Personajes nuevos: Patricia (mamá, ~42, Bogotá; cola baja, aretes de perla, cárdigan verde salvia), referencia
  `kit/personajes/patricia/patricia_ref.png`, y Samuel (hijo, uniforme de colegio: polo blanco de cuello azul, saco azul),
  `kit/personajes/samuel/samuel_ref.png`. Compliance A11: el menor siempre vestido, sin planos del cuerpo, sin edades ni
  claims pediátricos; el mensaje va a los papás.
- Voz en off: Patricia, Gemini TTS gemini-3.8-flash-tts, voz Sulafat, una sola toma (reglas 47 y 51; sugerida del lote 12).
  El modelo leyó una marca "[pausa larga]" antes del K2 (sonó "puedo alargar"): ese tramo quedó fuera del corte.
  "paga dos, lleva tres" verificado por aparte (una transcripción oyó "llévate"; aislado dice "lleva").
- Labios (regla 45): Patricia y Samuel nunca hablan. El primer hook B salió con sonrisa de dientes y se regeneró (k11_hb2).
  Tramos usados: k11_ha 1,4-4,8 s · k11_hb2 2,2-4,6 s · k11_b1 1,2-4,6 s · k11_b2 2,3-4,8 s (antes hace una mueca con dientes) ·
  k11_b6 0,25-2,0 s (la taza tapa la boca; después exhala con los labios entreabiertos) · k11_hc 0-4 s · k11_hd 0,3-3,9 s.
- **Hook B: "mi hijo" en vez de "mi hija"**. El brief dice "Este fue el primer desodorante de mi hija" y el cuerpo habla de
  "mi hijo": se grabó "mi hijo" para que sea una sola historia y un solo personaje. La frase con "mi hija" también está
  grabada en la misma toma (`vo/HBx_t.wav`) por si Camilo prefiere el texto literal (habría que rehacer solo el plano del hook).
- El brief repite el hook A en el primer plano (HA = B1): en HA no va B1 (regla 38); el video sigue en 26 s.
- Textos del brief que repiten la voz no van como titular (regla 11): quedan los subtítulos; B6 lleva el ícono 🙌.
- Planos: Kling (camiseta del colegio, cocina, frasco genérico negro sin marca, baño con el hijo, maleta y puerta, café;
  hooks C y D: puerta del cuarto y regalo junto al árbol) + producto real: GEODA a contraluz (k_a9_b2 del A1-09), grifo y
  tapa del kit. "Le enseñé: / se moja la piedra, no la axila" va en dos filas (B4 y B4b) para que cada subtítulo se ubique
  según su plano. k11_b4: solo 0-0,72 s a 0,6x con interpolación (`tmp/b4a_slow.mp4`); después Kling inventa una tapa.
- Cierre K7: 3D local (regla 49, `m3d_a11.js`: la escena del A4-01 con la GEODA casi sin girar, para leer la etiqueta
  completa). Cierre K2: fondo `k_p_xmas` (A2-02) en ida y vuelta + `tools/endcard_anim.py` (EC_TINT=1.0,0.96,0.9; 640 px,
  base 1600, centro 600) + `kit/producto/mono_rojo.png` (176 px en 656,1238).
- 4 versiones: HA y HB (hooks del brief) con K7 "1 PIEDRA = 1 AÑO · Ahorra vs desodorante"; HC ("El cuarto de mi hijo
  empezó a oler... diferente") y HD ("Esta Navidad le voy a regalar una piedra a mi hijo") con K2 Navidad (1-24 dic).
- Sin precios, sin rótulo IA (al publicar, activar la etiqueta de contenido IA de la plataforma).
- Costo: 11 imágenes (US$0,58) + 10 clips Kling de 5 s (1 regenerado por los labios, US$3,55) = US$4,13. Voz y 3D: US$0.

Montaje: `cp m3d_a11.js <trabajo>/m3d/a11.js`, `echo '{"mod":"a11","scene":"k7","dur":6.6}' > <trabajo>/m3d/jobs/a11_k7.json`,
`node render.js scene.html out11/m3_a11_k7.mp4 6.6 jobs/a11_k7.json`; `python3 tools/assets.py fetch assets.json <trabajo>/hf`;
`python3 build.py` y luego `python3 pipeline/tools/loud14.py <mp4> <salida>` (audio de entrega a -14 LUFS).

## v2 (2-dic) · sin motion graphics (regla 53)
- Camilo: prohibidos los motion graphics. Solo cambian los hooks A y B: el cierre K7 "1 PIEDRA = 1 AÑO" ya no es la escena 3D;
  es un baño con una pila de frascos vacíos genéricos sin marca (imagen gpt_image_2_6 + Kling 3.0 Turbo, cámara quieta, luz
  que se mueve; `k13_k7bg`, en ida y vuelta) y la GEODA real compuesta a la izquierda (`tools/endcard_anim.py k7bg_pp.mp4
  k7_real.mp4 8 600 1565 300 tubo`), con acercamiento lento hacia la GEODA.
  Los hooks C y D (cierre de Navidad) no tenían motion graphics: siguen en v1.
- `m3d_a11.js` y `jobs.txt` quedan solo como historia de la v1.
- Costo v2: 1 imagen (1 crédito) + 1 clip Kling de 5 s (7,5 créditos) por la cuenta MCP.
