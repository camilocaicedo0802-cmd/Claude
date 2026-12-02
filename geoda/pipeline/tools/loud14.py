#!/usr/bin/env python3
"""Audio de ENTREGA a -14 LUFS: loudnorm en dos pasadas (I=-14, TP=-1.5, linear=true) + limitador sin subir el nivel.
El video se copia tal cual. Verifica el resultado (-14 ±0,2) y lo imprime.
uso: loud14.py entrada.mp4 salida.mp4"""
import sys, json, re, subprocess
src, out = sys.argv[1], sys.argv[2]
I, TP, LRA = -14, -1.5, 11

def medir(path, extra=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vn', '-af',
                        f'{extra}loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    return json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S)[-1])

m = medir(src)
base = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
        f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
extra = 0.0   # si el limitador deja el resultado por debajo (voz con picos altos), se compensa con ganancia antes del limitador
for intento in range(4):
    af = base + (f',volume={extra:.2f}dB' if abs(extra) > 0.01 else '') + ',alimiter=limit=0.84:level=disabled'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-map', '0:v', '-map', '0:a', '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k',
                    '-ar', '48000', '-movflags', '+faststart', out], check=True)
    f = medir(out); ok = abs(float(f['input_i']) - I) <= 0.2
    if ok:
        break
    extra += I - float(f['input_i'])
print(f"{out}: {m['input_i']} -> {f['input_i']} LUFS, pico {f['input_tp']} dBTP", 'OK' if ok else 'FUERA DE RANGO')
sys.exit(0 if ok else 1)
