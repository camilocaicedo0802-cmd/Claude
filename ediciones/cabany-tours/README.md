# Reels de los tours de Cabany

Cuatro reels verticales (1080×1920, 30 fps) de los tours que se reservan en cabanypanama.com.

| Archivo | Tour | Duración | Voz (Gemini TTS) | Música (Mixkit) |
| --- | --- | --- | --- | --- |
| `cabany_tours_general.mp4` | Los tres tours + cómo reservar | 46.4 s | Puck (hombre) | "What About Action?", Diego Nava (474) |
| `cabany_tour_volcan_baru.mp4` | Volcán Barú en 4x4, con desayuno | 39.8 s | Puck (hombre) | "Forest Walk", Eugenio Mininni (607) |
| `cabany_tour_river_tubing.mp4` | River tubing | 25.6 s | Puck (hombre) | "Let's Move", Michael Ramir C. (836) |
| `cabany_tour_aguas_calientes.mp4` | Aguas calientes de Gualaca | 34.6 s | Sulafat (mujer) | "House One", Francisco Alvear (662) |

- `portadas/`: imagen de portada de cada reel.
- `guion/`: texto de la voz. `voces/`: narración sola en MP3 y tiempos por palabra en JSON.
- `proyecto/`: código. `reels.py` tiene los cuatro montajes, `eng.py` el motor (tomas, transiciones, textos), `ph.py` y `ui.py` el celular con la sección Tours, `mix.py` la mezcla. Los clips originales no están en el repositorio.

## Notas

- **Música:** licencia gratuita Mixkit Stock Music Free License. Las pistas sueltas no se guardan aquí; se bajan de mixkit.co con el número entre paréntesis.
- **Efectos:** biblioteca `recursos/sfx/cliente/`. El agua, el viento y los pájaros están sintetizados porque no hay en la biblioteca.
- **Pantallas del celular:** recreaciones, no grabaciones de la página. No muestran precios.
- **Tomas:** las de Gualaca y varias del Barú y del río vienen de videos de otros creadores u operadores (Gualaca: Antonioclicks y Luisitotravel). El cliente confirmó el 2026-12-23 que tiene permiso para usarlas. Se borraron los textos que traían encima.
