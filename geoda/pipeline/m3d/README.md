# Motion graphics 3D (regla 49)

> **NO USAR desde el 2-dic (regla 53 de REGLAS_PRODUCCION.md: prohibidos los motion graphics).** Queda solo como referencia de los videos ya entregados.

Render 3D local con Three.js en el Chromium del entorno (Playwright, SwiftShader). Costo US$0, ~0,6 s por cuadro (3 en paralelo).

- `lib.js`: renderer (sombras, luz de estudio, tone mapping), GEODA 3D con la etiqueta REAL (torno con la silueta de
  `assets/geoda_stick.png` y la foto proyectada de frente; girar máx. ±40°), frascos genéricos sin marca (spray, roll-on, tubo)
  con la palabra que pida el guion, texto 3D (fuente Inter Display Black), íconos 3D (✓, X, gota, cristal), partículas.
- `scene.html` + módulo de escenas del video (`videos/<ID>/m3d_<mod>.js`, se enlaza como `m3d/<mod>.js`): cada escena es
  `async (ctx, dur) => (t) => {...}`; todo depende de `t` (cuadros reproducibles).
- `preview.js <mod> <dir> escena:dur:t1,t2 ...` saca cuadros sueltos; `sheet.py <dir> salida.jpg` arma la hoja (líneas = zona segura).
- `runjobs.sh <dir_salida>` renderiza `jobs.txt` (`escena duración` por línea, con `jobs/<escena>.json`) → `m3_<escena>.mp4`.
- Pantalla 1080x1920: la acción va de ~600 px hacia abajo (arriba quedan título y subtítulos); nada importante a la derecha de 940 px.

Preparación (lo hace `pipeline/setup_work.sh`): copia esta carpeta a `<trabajo>/m3d`, `npm install` (three 0.170.0) y copia la
fuente `/usr/share/fonts/opentype/inter/InterDisplay-Black.otf` como `assets/font.ttf`.
