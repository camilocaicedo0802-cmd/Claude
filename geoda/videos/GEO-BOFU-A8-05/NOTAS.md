# GEO-BOFU-A8-05 · POV con producto real · v1 (entregado 2-dic) · BOFU extra del lote A8

- Guion inventado (Camilo pidió 2 BOFU extra del A8, 2-dic) en `brief_v2/guiones_bofu_extra.md`: te regalaron una piedra y
  crees que es cuento; solo manos. CTA principal **K5 Pídela ya, la pagas cuando te llegue** (Hook A y B) · alterno **K2 Navidad**
  (Hook C y D).
- Voz interior en segunda persona (M; el A8-04 es de hombre): la cuota diaria de gemini-3.8-flash-tts se agotó con el A8-03, así
  que **todo el video** va con gemini-3.1-flash-tts-preview, voz **Sulafat** (`vo/narr.wav`). Los dos CTA son una 2.ª toma del
  mismo modelo, voz y perfil (`vo/rt1`, -4 dB para igualar): en la 1.ª decía "G-uda" y "Pide la uy". STT de cada frase: correcto.
- Cambios al guion para que case con el material: B3 "a las **tres** de la tarde" (el reloj del plano marca las 3) y B4
  "Se llama GEODA, y tienes catorce días de garantía" (la marca no se decía en el cuerpo de las versiones K5).
- **Costo US$0**: todo es producto real y planos ya pagados — regalo con GEODA (A1-09) · manos sacan la GEODA de la caja
  (A2-08 `k_u_b3`, zoom anclado arriba para que la piedra quede lejos del texto) · moño en la caja (A2-08 `k_u_hc`) · regalos bajo
  el árbol (A3-10) · grifo y tapa (kit) · axila de mujer (A3-10, 0,3-1,3 s) · camisa clara (`k_j_camisa`) · reloj de las 3 (A1-09) ·
  GEODA en la mano junto a la ventana y domicilio (A1-09) · GEODA real en el baño (kit) · GEODA real con moño (A2-02).
- BOFU 18-24 s: HA 21,3 · HB 21,3 · HC 22,4 · HD 21,5 s; -14 LUFS. Las versiones K2 no llevan el B2 ("Sin perfume, y sin
  manchas en la ropa") porque el K2 es largo y se pasaban de 24 s.

Montaje: `python3 build.py` (usa `hf/` del espacio de trabajo; los enlaces de los planos están en `assets.json`).
