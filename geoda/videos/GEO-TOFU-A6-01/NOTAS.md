# GEO-TOFU-A6-01 · UGC con avatar IA (Valeria) · v1

- Avatar nueva: Valeria (M, ~27, Medellín; pelo largo ondulado con raya al medio, argollas plateadas, top negro sin mangas),
  `kit/personajes/valeria/valeria_ref.png`. Voz en off: Achernar (voz M sugerida del lote 8), Gemini TTS
  **gemini-3.1-flash-tts-preview** en todo el video (la cuota diaria del 3.8 estaba agotada: respaldo de la regla 47).
  Ver `vo/cuts.txt`: la toma traía pausas largas dentro de las frases (se recortan a 0,18 s) y "Geóda" sonaba "Giuda";
  K5 y K2 se regrabaron con la misma voz y modelo (`vo/frases_cta.txt`, `vo/perfil_cta.txt`).
- Compliance A6: "adaptación", nunca "detox"/"toxinas"; "No te quita el sudor; ayuda con el olor". Sin precios. Sin rótulo IA.
- **Sin motion graphics** (regla 53): el "antitranspirante tachado" del hook B es una mano que dibuja una X roja con marcador;
  el "calendario con la primera semana marcada" es una mano que la tacha en un calendario de papel; la "piedra sobre un
  calendario" es la GEODA real compuesta sobre un escritorio con calendario (`tmp/b7_real.mp4`).
- Labios (regla 45): Valeria nunca habla. Se descartaron dos tomas de la entrega en la puerta (sonrisa con dientes) y se hizo
  de espaldas, con el domiciliario de casco con visera (k61_cta3). B1 solo 0-2,4 s (después abre la boca).
- Ritmo: los planos de más de ~3 s se parten con un corte de zoom (mismo clip, acercamiento brusco). Hook A: "Nadie te lo
  cuenta." va en su propia fila (HAn) para que lleve subtítulo después del título.
- Producto real: GEODA a contraluz (k_a9_b2, ~15 s: el guion TOFU la presenta en la fila 5), grifo y pasada por el brazo (kit),
  GEODA real sobre el calendario y cierres reales. El producto entra después del segundo 10 porque así lo pide el guion TOFU.
- 4 versiones: HA (se huele el hombro, sorprendida) y HB (tacha un antitranspirante) con K5 Paga contraentrega; HC ("Dejé el
  antitranspirante en diciembre, con todas las fiestas encima", fiesta de Navidad) y HD ("Pensé que dejar el antitranspirante
  iba a ser fácil...", lo bota a la basura) con K2 Navidad (Black Friday terminó).
- Duración: A 36,8 s · B 34,6 s · C 37,7 s · D 38,4 s (v2: 37,5 s) (TOFU máx. 39). -14 LUFS.
- Costo: 13 imágenes (US$0,69) + 13 clips Kling de 5 s (3 descartados: 2 por los labios en la puerta y el k61_cta original) (US$4,62) = US$5,30 (más US$0,05 de una imagen de prueba del saldo de la API). Voz gratis.

Montaje: `python3 tools/assets.py fetch assets.json <trabajo>/hf`; rehacer `tmp/ha_tail.mp4` y `tmp/b7_real.mp4` (comandos en
build.py); `python3 build.py` y `python3 pipeline/tools/loud14.py <mp4> <salida>`.

## Hook D v2 (3-dic)
- Pedido de Camilo: el hook D dice "Pensé que dejar el antitranspirante no iba a ser fácil." Título ('Pensé que dejarlo',
  'no iba a ser fácil'). Voz regrabada con el mismo modelo y voz del video (gemini-3.1-flash-tts-preview, Achernar,
  `vo/perfil_cta.txt`, `vo/frases_hd_v2.txt`): una toma limpia, verificada con STT palabra por palabra; `vo/HD_t.wav` (3,80 s).
  La voz de la v1 queda en `vo/v1/HD_t.wav`. Mismos planos (bota el frasco a la basura). 37,5 s, -14 LUFS. Costo: US$0.
- Entrega: `CTA_alternos/Transición de 14 días GEO TOFU-A6-01-Hook D-UGC v2.mp4` (reemplaza al Hook D v1).
