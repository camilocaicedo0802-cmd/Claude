# GEO-MOFU-A3-05 · Faceless / motion graphics · v1

- Narrador H (alterna con la narradora del A3-04): Gemini TTS gemini-3.8-flash-tts, voz Iapetus, perfil expresivo (regla 47).
  HD regrabado ("¿Sabías que también venden alumbre en spray?": en la primera toma sonaba "la alumbre"); K2 armado con dos
  tomas de la misma voz y modelo ("reparte en Navidad" sonaba "reparten Navidad" -> "repártelas en Navidad"). Todo verificado por STT.
- Todo animado en local (`mg305.py`, reutiliza `videos/GEO-MOFU-A1-07/mg.py`): fondo siempre en movimiento, producto = recorte REAL,
  empaques genéricos "ALUMBRE" sin marca. Tabla comparativa que se llena fila por fila (Formato / ¿Se riega? / ¿Perfume? / Uso /
  Duración con candado), calendario de 12 meses junto a la piedra, cuidados (sécala / fuera de la ducha). Cada fila es verdadera.
- Plano real: GEODA en la mano (A1-09). Cierres: K6 mapa de Colombia (A2-03); K2 GEODA con moño junto al árbol (A2-02).
- Costo: US$0 (animación local, clips ya pagados, voz gratis).
- 4 versiones (34,9 / 32,9 / 39,6 / 38,9 s):
  - HA (K6 envío gratis): la piedra real y un frasco genérico chocan, destello y "VS". Sin B2 ("Mira estas diferencias" repite el hook);
    la tabla entra al empezar B3.
  - HB (K6): lupa gigante sobre una etiqueta genérica "ALUMBRE" + señal de alerta. Sin B1 (es la misma frase del hook).
  - HC (K2 Navidad, hook nuevo): regalo que tiembla, se abre y salta un "?": "¿Vas a regalar un desodorante de alumbre esta Navidad? Mira esto primero."
  - HD (K2, hook nuevo): spray genérico "ALUMBRE" que rocía + 🤔: "¿Sabías que también venden alumbre en spray?"
- QA: textos en la zona segura; los subtítulos van encima de la tabla sin tocarla; nada tapa el producto ni la etiqueta; el "VS"
  queda arriba del choque; movimiento ≥ 3 cada 0,4 s; -14 LUFS (dos pasadas).

Montaje: `python3 build.py` (renderiza las escenas con mg305.py si faltan).

## v2 (Camilo: "los motion más dinámicos, entretenidos y en 3D") — regla 49
- Todas las escenas rehechas en 3D real con Three.js en local (`m3d_a305.js` + `pipeline/m3d/`), costo US$0. Misma voz y guion.
- GEODA modelada en 3D con la etiqueta REAL de la foto (torno con su silueta; gira máx. ±40°); frascos genéricos "ALUMBRE" sin marca.
- Hooks: A choque piedra vs frasco con destello, onda y "VS" 3D que cae; B lupa 3D sobre "ALUMBRE" + señal de alerta 3D;
  C regalo navideño que cae, se abre y salta un "?" 3D con nieve y confeti; D spray que rocía una nube + "?" 3D.
- Cuerpo: tres empaques "ALUMBRE" caen en una plataforma que gira y reciben una X 3D; arena "Frasco vs Piedra" (pedestales que suben)
  con tarjetas que giran al entrar por cada diferencia (1 · Líquido vs sólido, 2 · Derrames: el frasco se cae y riega un charco
  mientras la piedra sigue firme, 3 · Sin perfume: nube rosada vs nube tachada, 4 · Rocía vs moja: spray que rocía vs gota que cae
  sobre la piedra, 5 · La última: candados que tiemblan y la luz baja); anillo de 12 meses que gira y se marca alrededor de la
  piedra; cuidados: toalla que seca las gotas, X sobre la ducha y la piedra salta a una repisa seca.
- Cierre K6 en 3D: mapa de Colombia en relieve con pines que caen en 13 ciudades, camión que recorre la ruta y GEODA real al frente.
  Cierre K2 sin cambios (GEODA real con moño junto al árbol). Plano real en la mano sin cambios.
- Cámara siempre en movimiento (entrada rápida, órbita, acercamiento, sacudón en los impactos); la acción va de ~600 px hacia abajo.
- Render: `cd <trabajo>/m3d && cp <repo>/geoda/videos/GEO-MOFU-A3-05/jobs.txt . && while read s d; do echo "{\"mod\":\"a305\",\"scene\":\"$s\",\"dur\":$d}" > jobs/$s.json; done < jobs.txt && ./runjobs.sh <trabajo>/a305/tmp3d`
  (~12 min las 15 escenas, 3 en paralelo), luego `python3 build.py`. 4 versiones de 32,9 a 39,6 s; movimiento medio 12-14 (v1: 9); -14 LUFS.
