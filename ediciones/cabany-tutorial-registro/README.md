# Tutorial Cabany · "Cómo registrar tu cabaña o tu negocio turístico"

Tutorial paso a paso para YouTube y para enviar por link a los anfitriones y negocios. Dura 2:49 y lleva voz masculina de Google AI, música original y los efectos del cliente. Hay dos versiones con la misma edición:

- `cabany_tutorial_registro_16x9.mp4`: horizontal 1920×1080, para YouTube.
- `cabany_tutorial_registro_9x16.mp4`: vertical 1080×1920, para Shorts, Reels, TikTok y WhatsApp.

Los dos van en H.264 + AAC 48 kHz, a −14 LUFS y 30 fps.

## Archivos

- `youtube/youtube.txt`: títulos, descripción, capítulos, etiquetas y notas para subirlo.
- `youtube/subtitulos_es.srt`: subtítulos en español, sincronizados con la voz.
- `youtube/miniatura_1280x720.jpg`: miniatura para YouTube.
- `guion/guion.txt`: texto narrado.
- `guion/voz_gemini_puck.wav`: voz sola, ya editada.
- `guion/words.json`: tiempos de cada palabra (Whisper).
- `proyecto/work/`: código que genera el video, el audio, la miniatura y los subtítulos.

## Datos de ejemplo

Las pantallas son **recreaciones animadas** de cabanypanama.com hechas a partir de las imágenes oficiales del cliente. No son grabaciones de la página, que tiene una verificación anti-bots. Los datos que se escriben son de ejemplo:

- **Parte 1 (cabaña):** Juan Pérez, juan@correo.com, 6838-1222; la cabaña verde **Punto A** (nombre real), en Boquete, Chiriquí (ubicación confirmada por el cliente); hasta 8 personas; B/. 120.00 la noche; días disponibles desde el 4 de enero de 2027.
- **Parte 2 (negocio):** Carlos Méndez, carlos@toursvolcan.com; Tours Volcán Panamá, en Boquete, Chiriquí; operador, guía y transportista; documentos RUC, licencia ATP y seguro vigente.

## Capítulos

| Tiempo | Capítulo |
| --- | --- |
| 0:00 | Introducción: para quién es, "paso a paso", "GRATIS" y las dos partes |
| 0:26 | Parte 1: registra tu cabaña u hospedaje y crea tu cuenta |
| 0:43 | Publica tu propiedad: datos, servicios, fotos y calendario |
| 1:03 | Envía tu solicitud y espera la verificación |
| 1:19 | Cómo recibes tus pagos (cobro, cortes los lunes, hasta 4 días) |
| 1:30 | Parte 2: registra tu negocio turístico y elige tu categoría |
| 1:50 | Completa los datos de tu negocio |
| 2:04 | Sube tus documentos y envía tu solicitud |
| 2:22 | Comienza a crecer: tu panel de administración |
| 2:37 | Cierre: "Regístrate hoy" y cabanypanama.com |

En el video, cada paso muestra:

- arriba, la parte, el número de paso y una barra de avance;
- una lista que se va marcando a medida que la voz nombra cada cosa (en la versión vertical, una píldora a la vez);
- abajo, una barra de capítulos estilo YouTube.

La cámara se acerca a cada campo mientras se escribe, y el cursor hace clic en cada botón.

## Voz

- **Modelo:** Google Gemini TTS (`gemini-3.8-flash-tts`), voz masculina **Puck**, en español latino.
- **Estilo:** guía cercano y claro, a ritmo de tutorial. Pronuncia "Cabany" como "Kabáni", "RUC" como "ruc" y "ATP" como "a te pe".
- **Edición:** se generó en cuatro bloques (introducción, parte 1, parte 2 y cierre), se acortaron los silencios largos y se unió con pausas cortas.

## Sonido

- **Efectos:** todos son de la biblioteca del cliente (`recursos/sfx/cliente/`):
  - whooshes en los cortes y en los cambios de pantalla;
  - clics del cursor y del teclado al escribir;
  - pops y ticks en la lista de cada paso;
  - riser e impacto en cada parte y en el cierre;
  - notificación en las aprobaciones y reservas;
  - caja registradora en los pagos;
  - contador al subir los documentos y en el panel.
- **Ambiente:** multitud que celebra, muy baja, en las aprobaciones (`recursos/sfx/ambiente/`, Mixkit).
- **Música:** original, generada en `audio8.py`:
  - 100 BPM, en la mayor, tranquila para un tutorial largo;
  - cambia de energía por sección y hace una pausa con riser antes de cada parte;
  - queda unos 14 dB por debajo de la voz y baja aún más cuando habla.

## Tomas

Las tomas de la introducción, las portadas de cada parte y el cierre son del material complementario del cliente (carpeta de Drive "tomas complementarias") y del video de la cabaña verde: aérea del hotel, cabaña, carretera, montaña, caballos, neblina, sendero, truchas y el puente de Luxury Canyon Suites. `clips8.sh` las recorta.

## Cómo regenerarlo

```bash
cd proyecto/work
./clips8.sh                      # recorta las tomas (requiere los videos originales)
python3 audio8.py                # mezcla: voz + música + efectos -> mix8.wav
./render8.sh                     # cuadros JPG de las dos versiones (../frames_h y ../frames_v)
python3 thumb8.py miniatura.jpg  # miniatura
python3 mk_srt.py subtitulos.srt # subtítulos
```

Después, ffmpeg une los cuadros y la mezcla con `loudnorm=I=-14:TP=-1:LRA=11`.
