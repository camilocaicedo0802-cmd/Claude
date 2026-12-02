#!/usr/bin/env python3
"""Audio de entrada para WAN 3.0 reference-to-video: silencio inicial + tramos de una toma (+N = silencio) y relleno al segundo entero.
uso: mkwan.py salida.wav toma.wav <silencio_inicial> <duracion_total> a-b [+0.7 a-b ...]"""
import sys, wave, numpy as np
out, src, lead, total = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); segs = sys.argv[5:]
w = wave.open(src); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); w.close()
parts = [np.zeros(int(lead*sr), np.float32)]
for s in segs:
    if s.startswith('+'): parts.append(np.zeros(int(float(s[1:])*sr), np.float32)); continue
    a, b = map(float, s.split('-')); seg = x[int(a*sr):int(b*sr)].copy()
    f = int(0.01*sr); seg[:f] *= np.linspace(0,1,f); seg[-f:] *= np.linspace(1,0,f); parts.append(seg)
y = np.concatenate(parts); n = int(total*sr); y = np.concatenate([y, np.zeros(max(0, n-len(y)), np.float32)])[:n]
o = wave.open(out, 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.astype(np.int16).tobytes()); o.close()
print(out, '%.2f s, voz hasta %.2f' % (total, sum(len(p) for p in parts)/sr))
