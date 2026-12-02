# GEO-TOFU-A5-02 · POV · EN PROCESO (2-dic)

- Voz en off (H; el A5-01 fue voz de mujer): Gemini TTS **gemini-3.8-flash-tts**, voz **Algieba**, una sola toma (`vo/narr.wav`),
  frases verificadas y cortadas (`vo/cuts.txt`). La voz nunca dice "POV" (regla 50); "POV:" va solo en el texto del hook.
  La cuota de los modelos de texto de Gemini (3.8-flash, 3-flash-preview) estaba agotada: la verificación se hizo con
  `gemini-3.5-flash-lite` (HC "levantas" y K2 "paga dos" confirmados con pregunta cerrada).
- Personaje: hombre ~30, camisa negra; sin cara a la vista (de espaldas, del mentón hacia abajo o con el celular tapando la cara
  en el espejo). Imagen maestra: `p2_b3` (reunión, de espaldas); las demás escenas la llevan como referencia.
- Hooks: HA espejo del ascensor (se tapa la axila) · HB la camisa negra brilla en el clóset · HC (nuevo, K2) novena de aguinaldos,
  brazos arriba con maracas · HD (nuevo, K2) se quita la chaqueta en plena fiesta.
- Cierres: K6 mapa de Colombia con pines y camión + producto real (`videos/GEO-TOFU-A2-03/mapa.py`, local) · K2 Navidad (como el A5-01).
- Hechas: 4 imágenes (p2_b3, p2_hb, p2_ha, p2_b1). **Pendiente**: 5 imágenes (b2 sale de casa, b4 selfie, b5 abrazo, hc, hd) y los
  9 clips de Kling (31 s): la API de Higgsfield respondió "saldo insuficiente" el 2-dic. Los prompts ya están en `G/hf/p2_*.body.json`
  (copiados abajo en `prompts_pendientes.json`).
- Nota del guion: el producto entra en el s13 (el brief lo pone en el s18; la regla 25 pide antes del s10, se respeta el guion como en el A4-02).
