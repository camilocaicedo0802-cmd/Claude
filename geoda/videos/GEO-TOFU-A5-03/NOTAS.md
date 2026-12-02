# GEO-TOFU-A5-03 · Estilo Pixar (3D) · v1 (2-dic)

- Guion del brief: en el clóset las camisas viven con miedo; la blanca no quiere salir, la negra se queja de las rayas blancas; llega
  Geo ("Tranquilas... yo no mancho"); las camisas salen felices a la calle; "¡Por fin!" + corte a GEODA real 2 s; cierre.
- Personajes sin boca (regla 45, nadie mueve labios): camisa blanca y camisa negra con ojos y cejas en el pecho (imagen maestra `c5_ref`
  como referencia de todas las escenas) y Geo (la piedra del A2-02, `kit/personajes/pixar/geo_ref.png`).
- Voces (regla 51, una toma por personaje, frases verificadas): narradora **Erinome** (3.8-flash-tts), camisa blanca **Leda**
  (3.1-flash-tts-preview), camisa negra **Algenib** (3.8-flash-tts), Geo **Puck** (3.1-flash-tts-preview; la cuota del 3.8 se agotó).
  K2 'paga dos': la transcripción dudó ('pagas'); pregunta cerrada + conteo de sílabas en la señal (3, igual que tomas verificadas).
- 4 versiones (K2 Navidad en A y B; K3 Llévala hoy en C y D, hooks nuevos), 1080x1920, -14 LUFS:
  - HA (28,2 s): la camisa blanca tiembla con un relámpago (solo 0-1,3 s del clip en ida y vuelta: después pierde la cara). Sin B1
    (regla 38: el hook ya dice "En este clóset, las camisas vivían con miedo").
  - HB (31,1 s): la camisa llora lágrimas amarillas.
  - HC (29,2 s, nuevo): la camisa negra se ve al espejo llena de rayas blancas y se desmaya.
  - HD (29,4 s, nuevo): la camisa blanca da vueltas en la lavadora: "Tercera vez en la lavadora esta semana... y la mancha sigue ahí."
- Descartes: el primer clip de Geo saludando (`k5_b5`) le puso boca (sonrisa) a Geo -> se rehízo (`k5_b5b`) y se usa solo 2,55-3,95 s
  en ida y vuelta (antes se estira con 'patas'). B3 hasta 3,0 s (luego aparecen manos humanas). B7: solo los tramos con la cara.
- Producto real: B7 (GEODA en la mano junto a la ventana, A1-09) y cierres (K2: GEODA con moño del A3-03 + producto real junto al
  árbol; K3: producto real en el baño + botón Comprar). En Pixar el producto real entra al final (s21-22), como en el A2-02 y el A3-04.
- QA: subtítulos y hooks arriba (las caras de las camisas van abajo), nada sobre la etiqueta; Geo sin boca; -14 LUFS.
- Costo: 11 imágenes (US$0,58) + 47 s de Kling (US$3,34) = **US$3,92**. Voces y cierres sin costo.

Montaje: `python3 build.py` (clips en assets.json -> G/hf; además k_a9_b2 del A1-09, k_d3_hc del A3-03, k_p_xmas del A2-02 y mg501.py del A5-01).
