# Lotes de producción GEODA (5 videos por chat, en el orden del brief)

Lote 1 (A1-01 a A1-07) lo hace el primer chat. Los lotes siguen el orden del brief (A1 → A11).
Los personajes pueden ser distintos en cada video (no hace falta repetirlos entre videos ni entre chats).
Voces (Gemini TTS, H = hombre, M = mujer): cada lote tiene dos voces sugeridas (una M y una H) para que dos chats no usen
la misma voz al mismo tiempo; dentro de un video, cada personaje conserva su voz. Las notas son sugerencias.

## Nombre de entrega
`<Ángulo> GEO <ETAPA>-<A#>-<NN>-Hook <X>-<Formato>.mp4` · ej. `Axilas que lucen más parejas GEO TOFU-A2-04-Hook B-Podcast.mp4` (formato al final desde el 26-nov; corrección: ` v2` al final)

| Ángulo | Texto en el nombre |
|---|---|
| A1 | La piedra no te falló |
| A2 | Axilas que lucen más parejas |
| A3 | La piedra de verdad, no un frasco |
| A4 | 1 piedra dura 1 año |
| A5 | Ropa sin manchas |
| A6 | Transición de 14 días |
| A7 | Sigo sudando, pero no huelo |
| A8 | Antes creía que era cuento |
| A9 | Hombres sin perfume, sin complicarse |
| A10 | Calor, Costa y viaje |
| A11 | Primer desodorante del adolescente |

(Sin `/` ni `:`, que no se permiten en nombres de archivo.)

**PROHIBIDO desde el 2-dic (regla 53): no hacer motion graphics; los videos de ese formato se cambian a otro formato vendedor (avisar a Camilo).**
Formato faceless / motion graphics (solo historia): referencia `geoda/videos/GEO-MOFU-A1-07/` (`mg.py`: escenas animadas en Python con el
recorte real del producto, fondo que siempre se mueve, SFX sintetizados; costo US$0).

## Videos extra modelados de referencias (HECHOS)
| ✓ | GEO-MOFU-A3-08 | Podcast 'ranking de desodorantes' (modelado de un reel que pasó Camilo) | 44-49 s | K5 contraentrega / K2 Navidad |

## BOFU extra del A1 (HECHOS, 26-nov; regla 46)
| ✓ | ID | Formato | Duración | CTA principal / alterno |
|---|---|---|---|---|
| ✓ | GEO-BOFU-A1-09 | Demo de producto (manos, voz H Orus) | 19-20 s | K5 Paga contraentrega / K2 Navidad |
| ✓ | GEO-BOFU-A1-10 | UGC con avatar IA (Sara, voz M Despina, 1,15x) | 20-23 s | K7 1 piedra = 1 año / K3 Pruébala hoy |
| ✓ | GEO-BOFU-A1-11 | Motion graphics (voz H Iapetus) | 22-23 s | K6 Envío gratis / K1 Black Friday |

En los próximos ángulos: si hay pocos BOFU, agregar BOFU extra igual (guiones en `geoda/brief_v2/guiones_bofu_extra.md`).

## Lote 2 (HECHO por el chat del lote 1: A1-06, A1-07, A1-08, A2-01 y A2-02)
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| ✓ | GEO-BOFU-A1-08 (hecho) | UGC con avatar IA | 21 s | Black Friday | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| ✓ | GEO-TOFU-A2-01 (hecho) | UGC con avatar IA | 27 s | Paga contraentrega | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| ✓ | GEO-TOFU-A2-02 (hecho) | Estilo Pixar (3D) | 27 s | Navidad / regalo | Pixar: Geo (la piedra) diseñado a partir de fotos reales de la piedra (misma forma y color); frascos genéricos sin marca; cerrar con 2 s de producto real. |
- **Voces sugeridas:** Aoede (M) y Fenrir (H)

## Lote 3
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| ✓ | GEO-TOFU-A2-03 (hecho) | Testimonio | 30 s | Envío a toda Colombia | Testimonio generado: sin contar resultados como reales. |
| ✓ | GEO-TOFU-A2-04 (hecho) | Podcast | 39 s | Black Friday | Podcast: WAN 3.0 con audio nativo, una toma larga por persona y su plano solo cuando habla (ref. `pipeline/build_a105.py`; se puede reutilizar `kit/personajes/podcast/`). |
| ✓ | GEO-MOFU-A2-05 (hecho) | Diario de 14 días | 41 s | Black Friday | Diario 14 días: la misma persona y la misma voz en los 14 días del video. |
| ✓ | GEO-MOFU-A2-06 (hecho) | Comparación piedra vs frasco | 32 s | Combo 2x para regalar | Comparación: frascos genéricos sin marca. |
| ✓ | GEO-BOFU-A2-07 (hecho) | UGC con avatar IA | 18-24 s | Combo 2x para regalar | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
- **Voces sugeridas:** Callirrhoe (M) y Orus (H)

## Lote 4
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| ✓ | GEO-BOFU-A2-08 (hecho) | Unboxing | 20-23 s | Llévala hoy | Unboxing: producto real; manos sin cara. |
| ✓ | GEO-TOFU-A3-01 (hecho) | Comparación piedra vs frasco | 32-35 s | 1 piedra te dura 1 año (ahorro) | Comparación: frascos genéricos sin marca. |
| ✓ | GEO-TOFU-A3-02 (hecho) | Claymation (stop-motion IA) | 25-28 s | Llévala hoy | Claymation: prompt base del brief (plastilina, 12 fps), ref. `pipeline/build_a103_v2.py`. |
| ✓ | GEO-TOFU-A3-03 (hecho) | Demo de producto (macro) | 21-24 s | Paga contraentrega | Demo: producto real animado (ref. `pipeline/build_a102_v3.py`). |
| ✓ | GEO-TOFU-A3-04 (hecho) | Estilo Pixar (3D) | 27-29 s | Navidad / regalo | Pixar: Geo (la piedra) diseñado a partir de fotos reales de la piedra (misma forma y color); frascos genéricos sin marca; cerrar con 2 s de producto real. |
- **Voces sugeridas:** Autonoe (M) y Enceladus (H)

## BOFU extra ángulo A3 (regla 46, 29-nov)
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| ✓ | GEO-BOFU-A3-09 (hecho) | Motion graphics 3D | 18-21 s | Envío gratis / Navidad | Todo 3D local, US$0. |
| ✓ | GEO-BOFU-A3-10 (hecho) | POV con producto real | 19 s | Paga contraentrega / Navidad | Solo manos; 3 clips nuevos. |

## Lote 5
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| ✓ | GEO-MOFU-A3-05 (hecho, v2 en 3D) | Faceless / motion graphics | 33-40 s | Envío a toda Colombia | Faceless/motion: gráficos sobre fotos reales (ref. `pipeline/motion_v3.py`). |
| 2 | GEO-MOFU-A3-06 | Founder | 36 s | Se agota rápido | Founder: el brief dice que NO se inventa. Pedir a Camilo el video real del fundador o su autorización para clonar avatar y voz; sin eso, dejarlo pendiente. |
| ✓ | GEO-BOFU-A3-07 (hecho) | UGC con avatar IA | 19-23 s | Se agota rápido | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| ✓ | GEO-TOFU-A4-01 (hecho, sin cifras; v2 1-dic: "casi no baja de peso") | Duración / báscula | 30-32 s | 1 piedra te dura 1 año (ahorro) | Duración/báscula: producto real en la báscula (foto real animada). |
| ✓ | GEO-TOFU-A4-02 (hecho; CTA Navidad + alterno contraentrega) | Street interview | 27-30 s | Navidad (BF terminó) | Street: WAN 3.0 con audio nativo y ruido de calle (ref. `pipeline/build_a104.py`; se puede reutilizar `kit/personajes/calle/`). |
- **Voces sugeridas:** Despina (M) y Iapetus (H)

## Lote 6
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| ✓ | GEO-TOFU-A4-03 (hecho; K7 1 año + alterno Navidad) | Claymation (stop-motion IA) | 21-24 s | 1 piedra te dura 1 año (ahorro) | Claymation: prompt base del brief (plastilina, 12 fps), ref. `pipeline/build_a103_v2.py`. |
| ✓ | GEO-MOFU-A4-04 (hecho, sin precios; K7 + alterno Navidad) | Faceless / motion graphics 3D | 30-34 s | 1 piedra te dura 1 año (ahorro) | Faceless/motion: gráficos sobre fotos reales (ref. `pipeline/motion_v3.py`). |
| ✓ | GEO-MOFU-A4-05 (hecho; invitada = persona del equipo, sin cifras; K8 + alterno Navidad) | Podcast | 30-32 s | Combo 2x para regalar | Podcast: WAN 3.0 con audio nativo, una toma larga por persona y su plano solo cuando habla (ref. `pipeline/build_a105.py`; se puede reutilizar `kit/personajes/podcast/`). |
| ✓ | GEO-BOFU-A4-06 (hecho, sin precios; K4 — confirmar inventario — + alterno Navidad) | UGC con avatar IA | 19-22 s | Se agota rápido | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| ✓ | GEO-BOFU-A4-07 (hecho 2-dic: persona del equipo, no fundador; K8 + alterno Navidad) | Founder (adaptado) | 19-22 s | Combo 2x para regalar | Julián del equipo GEODA en la bodega, labios WAN; sin precios. |
| ✓ | GEO-BOFU-A4-08 (extra, hecho 2-dic; K3 + alterno Navidad) | POV con producto real | 21-24 s | Llévala hoy | Guion en `brief_v2/guiones_bofu_extra.md`; costo US$0 (todo reutilizado + 3D). |
| ✓ | GEO-BOFU-A4-09 (extra, hecho 2-dic; K8 + alterno Navidad) | Estilo Pixar 3D (Geo) | 20-21 s | Combo 2x para regalar | Guion en `brief_v2/guiones_bofu_extra.md`. |
- **Voces sugeridas:** Erinome (M) y Umbriel (H)

## Lote 7
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| 1 | GEO-TOFU-A5-01 | Demo de producto | 27 s | Llévala hoy | Demo: producto real animado (ref. `pipeline/build_a102_v3.py`). |
| 2 | GEO-TOFU-A5-02 | POV | 24 s | Envío a toda Colombia | POV: voz interior. |
| 3 | GEO-TOFU-A5-03 | Estilo Pixar (3D) | 27 s | Navidad / regalo | Pixar: Geo (la piedra) diseñado a partir de fotos reales de la piedra (misma forma y color); frascos genéricos sin marca; cerrar con 2 s de producto real. |
| 4 | GEO-MOFU-A5-04 | Comparación piedra vs frasco | 33 s | Se agota rápido | Comparación: frascos genéricos sin marca. |
| 5 | GEO-MOFU-A5-05 | Testimonio | 33 s | Navidad / regalo | Testimonio generado: sin contar resultados como reales. |
- **Voces sugeridas:** Laomedeia (M) y Algieba (H)

## Lote 8
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| 1 | GEO-BOFU-A5-06 | UGC con avatar IA | 18 s | Black Friday | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| 2 | GEO-TOFU-A6-01 | UGC con avatar IA | 27 s | Paga contraentrega | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| 3 | GEO-TOFU-A6-02 | Claymation (stop-motion IA) | 27 s | Black Friday | Claymation: prompt base del brief (plastilina, 12 fps), ref. `pipeline/build_a103_v2.py`. |
| 4 | GEO-MOFU-A6-03 | Diario de 14 días | 51 s | Combo 2x para regalar | Diario 14 días: la misma persona y la misma voz en los 14 días del video. |
| 5 | GEO-MOFU-A6-04 | Podcast | 42 s | Paga contraentrega | Podcast: WAN 3.0 con audio nativo, una toma larga por persona y su plano solo cuando habla (ref. `pipeline/build_a105.py`; se puede reutilizar `kit/personajes/podcast/`). |
- **Voces sugeridas:** Achernar (M) y Algenib (H)

## Lote 9
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| 1 | GEO-BOFU-A6-05 | UGC con avatar IA | 21 s | Llévala hoy | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| 2 | GEO-BOFU-A6-06 | Founder | 21 s | Se agota rápido | Founder: el brief dice que NO se inventa. Pedir a Camilo el video real del fundador o su autorización para clonar avatar y voz; sin eso, dejarlo pendiente. |
| 3 | GEO-TOFU-A7-01 | UGC con avatar IA | 24 s | Envío a toda Colombia | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| 4 | GEO-TOFU-A7-02 | Street interview | 27 s | Paga contraentrega | Street: WAN 3.0 con audio nativo y ruido de calle (ref. `pipeline/build_a104.py`; se puede reutilizar `kit/personajes/calle/`). |
| 5 | GEO-TOFU-A7-03 | POV | 24 s | Llévala hoy | POV: voz interior. |
- **Voces sugeridas:** Gacrux (M) y Rasalgethi (H)

## Lote 10
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| 1 | GEO-MOFU-A7-04 | ~~Faceless / motion graphics~~ → cambiar formato (regla 53) | 33 s | Envío a toda Colombia | Faceless/motion: gráficos sobre fotos reales (ref. `pipeline/motion_v3.py`). |
| 2 | GEO-MOFU-A7-05 | Testimonio | 33 s | Se agota rápido | Testimonio generado: sin contar resultados como reales. |
| 3 | GEO-BOFU-A7-06 | UGC con avatar IA | 18 s | Combo 2x para regalar | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| ✓ | GEO-TOFU-A8-01 (hecho 2-dic; K7 1 año + alterno Navidad) | UGC con avatar IA (storytime) | 36 s | 1 piedra te dura 1 año (ahorro) | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| ✓ | GEO-TOFU-A8-02 (hecho 2-dic; K2 Navidad + alterno K3) | Estilo Pixar (3D) | 30 s | Navidad / regalo | Pixar: Geo (la piedra) diseñado a partir de fotos reales de la piedra (misma forma y color); frascos genéricos sin marca; cerrar con 2 s de producto real. |
- **Voces sugeridas:** Pulcherrima (M) y Alnilam (H)

## Lote 11
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| 1 | GEO-MOFU-A8-03 (Camilo 2-dic: persona del equipo, la del A4-05; sin historia inventada) | Founder (adaptado) | 39 s | Llévala hoy | Founder: el brief dice que NO se inventa. Pedir a Camilo el video real del fundador o su autorización para clonar avatar y voz; sin eso, dejarlo pendiente. |
| 2 | GEO-BOFU-A8-04 (Camilo 2-dic: cambia a UGC avatar H con voz en off; sin reseñas) | ~~Testimonio (recopilación de reseñas)~~ → UGC con avatar IA | 22 s | Navidad / regalo | Reseñas: NO se inventan. Guion en `brief_v2/guiones_bofu_extra.md`. |
| ✓ | GEO-BOFU-A8-05 (extra, hecho 2-dic; K5 + alterno Navidad) | POV con producto real | 21-22 s | Paga contraentrega | Guion en `brief_v2/guiones_bofu_extra.md`; costo US$0 (todo reutilizado). |
| 6 | GEO-BOFU-A8-06 (extra 2-dic; K8 + alterno Navidad) | Street interview | ~22 s | Combo 2x para regalar | Presentador + señora + joven con labios WAN; guion en `brief_v2/guiones_bofu_extra.md`. |
| 3 | GEO-TOFU-A9-01 | UGC con avatar IA | 24 s | Envío a toda Colombia | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| 4 | GEO-TOFU-A9-02 | Podcast | 36 s | Black Friday | Podcast: WAN 3.0 con audio nativo, una toma larga por persona y su plano solo cuando habla (ref. `pipeline/build_a105.py`; se puede reutilizar `kit/personajes/podcast/`). |
| 5 | GEO-MOFU-A9-03 | Demo de producto | 33 s | Navidad / regalo | Demo: producto real animado (ref. `pipeline/build_a102_v3.py`). |
- **Voces sugeridas:** Vindemiatrix (M) y Schedar (H)

## Lote 12
| # | Video | Formato | Duración | CTA | Nota |
|---|---|---|---|---|---|
| 1 | GEO-TOFU-A10-01 | Street interview | 27 s | Paga contraentrega | Street: WAN 3.0 con audio nativo y ruido de calle (ref. `pipeline/build_a104.py`; se puede reutilizar `kit/personajes/calle/`). |
| 2 | GEO-TOFU-A10-02 | POV | 21 s | Llévala hoy | POV: voz interior. |
| 3 | GEO-MOFU-A10-03 | UGC con avatar IA | 33 s | Envío a toda Colombia | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| 4 | GEO-TOFU-A11-01 | UGC con avatar IA (mamá) | 27 s | 1 piedra te dura 1 año (ahorro) | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
| 5 | GEO-BOFU-A11-02 | UGC con avatar IA (familia) | 21 s | Combo 2x para regalar | UGC: voz en off storytime, la avatar no mueve los labios (ref. `pipeline/build_a101_v2.py`). |
- **Voces sugeridas:** Sulafat (M) y Sadachbia (H)
