# Reel Cabany · "Reserva tu cabaña hasta el pago"

Video vertical (1080×1920, 30 fps, 38.7 s). Es un tutorial de cómo reservar en cabanypanama.com: busca, elige la cabaña verde, pone fechas y huéspedes y llega hasta el pago con tarjeta Visa o con Yappy. Lleva voz masculina de Google AI.

- `cabany_reel_reserva.mp4`: video final (H.264 + AAC 48 kHz, −14 LUFS).
- `portada.jpg`: portada para el reel.
- `guion/guion.txt`: texto narrado.
- `guion/voz_gemini_puck.wav`: voz sola, ya editada.
- `guion/words.json`: tiempos de cada palabra (Whisper).
- `tomas_cabana/`: cuadros de las tomas de la cabaña verde que se usan en las pantallas recreadas.
- `proyecto/work/`: código que genera el video. Incluye `mob.py`, con las pantallas del celular recreadas.

## Datos de ejemplo

La cabaña verde se llama **Punto A** (nombre real, corregido por el cliente). El resto son datos de ejemplo, porque el precio y los datos reales no estaban disponibles:

- **Cabaña:** Punto A, en Boquete, Chiriquí (ubicación confirmada por el cliente; los "10 min del parque" siguen siendo un dato de ejemplo).
- **Precio:** $120 la noche; 2 noches (19 al 21 de diciembre de 2026) dan un total de $240.00.
- **Huéspedes:** 2 adultos.
- **Datos del cliente y la tarjeta:** Juan Pérez, juan@correo.com, +507 6123-4567, tarjeta 4821 5530 1290 7743.
- **Código de reserva:** CBY-48217.

Las pantallas de la web, el pago y Yappy son **recreaciones** al estilo de cabanypanama.com, no grabaciones de la página.

## Voz

- **Modelo:** Google Gemini TTS (`gemini-3.8-flash-tts`), voz masculina **Puck**, en español latino.
- **Estilo:** locutor joven, enérgico y cercano. Pronuncia "Cabany" como "Kabáni" y "Yappy" como "Yapi".
- **Edición:** se acortaron los silencios de más de 0.3 s y se aceleró un 7 % sin cambiar el tono.
- **Corrección del nombre:** la frase "la cabaña Punto A, a solo diez minutos del parque de Boquete" se generó de nuevo con la misma voz y se empalmó en su lugar, ajustada a la misma duración, así que el resto de la voz y del video conserva sus tiempos.

## Estructura

| Tiempo | Voz | Pantalla |
| --- | --- | --- |
| 0:00 | ¿Quieres reservar una cabaña en Boquete? | Vista de la cordillera con el título |
| 0:02 | Te enseño cómo… paso a paso, hasta el pago | Comedor de la cabaña con las píldoras de Tarjeta Visa y Yappy |
| 0:05 | Entra a cabanypanama.com | El teléfono 3D entra volando y se escribe la URL |
| 0:07 | Elige tu destino, tus fechas y cuántas personas van | Buscador: se resalta y llena cada campo, con chips de Boquete, 19–21 dic y 2 personas; luego clic en Buscar |
| 0:10 | Mira esta belleza… | Resultados: Punto A se resalta y se marca con corazón |
| 0:11 | La cabaña Punto A, a 10 min del parque de Boquete | Toma de la fachada con título y píldora |
| 0:14 | Desliza las fotos | Ficha de la cabaña con el carrusel deslizándose |
| 0:15 | Cocina, habitaciones, balcón con vista | Tomas reales de la cocina, la habitación y el balcón, cada una con su píldora |
| 0:20 | Fecha de llegada, salida y huéspedes | Calendario con toques en el 19 y el 21, Adultos a 2, total que sube hasta $240 y "Sin sorpresas" |
| 0:25 | Toca Reservar, confirma tus datos | Clic en Reservar, luego "Confirma y paga" con los datos que se marcan |
| 0:28 | Con tarjeta Visa o con Yappy | Se elige Visa y se escribe la tarjeta; después se elige Yappy, se escribe el número y llega la notificación de Yappy |
| 0:31 | Confirma el pago… ¡y listo! | Clic en "Pagar $240.00", indicador de carga y "¡Reserva confirmada!" con confeti y notificación |
| 0:34 | ¡Así de fácil! Reserva hoy en cabanypanama.com | Camino iluminado de noche, URL y logo |

## Sonido

- **Efectos:** todos son de la biblioteca del cliente (`recursos/sfx/cliente/`):
  - whooshes en los cortes;
  - clics en cada toque y en el teclado;
  - pops en los chips;
  - contador en el total;
  - notificación en Yappy y en la confirmación;
  - riser e impacto en "¡y listo!", con caja registradora.
- **Ambiente:** multitud que celebra en la confirmación (`recursos/sfx/ambiente/`, Mixkit).
- **Música:** original, generada en `audio9.py`:
  - 118 BPM, en la mayor;
  - entra con fuerza cuando aparece el teléfono;
  - se corta justo antes de "¡listo!".

## Cómo regenerarlo

```bash
cd proyecto/work
python3 audio9.py                  # mezcla: voz + música + efectos -> mix.wav
./render9.sh ../frames 4           # cuadros JPG (requiere los clips de la cabaña en ../../clips)
```

Después, ffmpeg une los cuadros y la mezcla con `loudnorm=I=-14:TP=-1:LRA=11`.
