#!/usr/bin/env python3
"""Desfase voz/labios: compara la envolvente de la voz final con el audio del clip WAN en cada plano.
uso: lagchk.py final.mp4 <carpeta hf> clip:t0:t1:ss ...   (clip = nombre del clip en hf sin '_0.mp4', ej. w45_guest; o solo 'guest' para w45_guest)
0 ms = sincronizado; negativo = la voz llega antes que los labios (subir el ss de ese plano)."""
import sys, os, subprocess, numpy as np
def rd(f, ss, d):
    x = subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(d),'-i',f,'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(x, np.int16).astype(np.float32)
def env(x):
    e = np.abs(x); k = 160; e = np.convolve(e, np.ones(k)/k, 'same')[::160]   # 100 Hz
    return (e - e.mean()) / (e.std() + 1e-6)
final = sys.argv[1]; HF = sys.argv[2]
for spec in sys.argv[3:]:
    clip, t0, t1, ss = spec.split(':'); t0, t1, ss = float(t0), float(t1), float(ss)
    a = env(rd(final, t0, t1 - t0)); p = f'{HF}/{clip}_0.mp4'
    p = p if os.path.exists(p) else f'{HF}/w45_{clip}_0.mp4'
    b = env(rd(p, ss, t1 - t0))
    n = min(len(a), len(b)); a, b = a[:n], b[:n]
    best = max(range(-30, 31), key=lambda L: np.dot(a[max(0,L):n+min(0,L)], b[max(0,-L):n-max(0,L)]) / (n-abs(L)))
    print(f'{clip:6s} {t0:6.2f}-{t1:6.2f}  desfase {best*10:+4d} ms (+ = la voz llega después que los labios)')
