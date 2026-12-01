# GEO-TOFU-A4-03 · Claymation (stop-motion IA) · v1 (en curso)

- Guion del brief, CTA principal K7 (1 piedra te dura 1 año) y alterno K2 Navidad (vigente hasta el 24-dic).
- Narrador (H) voz Umbriel (A4-02 fue voz de mujer, regla 12): perfil en `vo/perfil.txt`, frases en `vo/frases.txt`
  (una toma; se graba cuando se renueva el cupo diario de Gemini TTS).
- Mismo set de plastilina del A3-02 (`cl_ref`). Reutilizado (regla 47): k_cl_b12, k_cl_b3, k_cl_ha, k_cl_b56 (A3-02),
  GEODA real cae en la cama (A3-01) y el cierre de Navidad (A2-02). Nuevo: hooks HA (hojas de calendario contra la cámara),
  HB (piedra con corona de campeona), HC (carrera de un año: el frasco se desploma, la piedra sigue trotando), HD (la piedra en la
  punta del árbol de Navidad), B6 (piedra con gorrito navideño) y el fondo del cierre K7 (frascos tachados) con la GEODA real
  compuesta cuadro a cuadro (`endcard_anim.py`, ver `assets.json` → cierre_k7).
- Regla 38: el HA dice 'Enero... febrero... marzo...' → en esa versión se quitan 'Enero.' y 'Febrero.' y el B3 pasa a 'Abril...'
  (frase aparte en la misma toma); los planos siguientes +0,25 s y el cierre +0,8 s para no bajar de 21 s.
- Textos del guion que repiten la voz (ENERO, FEBRERO, 'Sigue ahí', '1 piedra dura 1 año') se dejan solo como subtítulo (regla 11);
  🪨 como ícono en 'Y la piedra... casi igual'.
- Costo de lo nuevo: 6 imágenes (US$0,34) + 30 s de Kling (US$2,13) = US$2,47.

- Voz (1-dic): Camilo pidió probar Higgsfield; la API de secretos de red no tiene texto a voz, así que se probó Seedance 2.5 (video con
  voz nativa, 480p US$0,118/s): natural (9/10, acento colombiano) pero no copia una voz de referencia. Se generó una toma de 30 s
  del narrador (`sd43_a`, US$3,53) antes de que Camilo decidiera seguir con Gemini: no se usa. El perfil ya incluye su dirección
  de voz natural y expresiva (regla 51).
