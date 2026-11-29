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
