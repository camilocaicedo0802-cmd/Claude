#!/usr/bin/env python3
"""A5-01 · piezas locales (costo US$0):
  badge()   : sello de hora ('7:00 a. m.', '8:00', '3:00 p. m.') con relojito, sobre un plano ya renderizado (1080x1920, 30 fps).
  ha_clock(): reloj grande que gira de 7:00 a. m. a 3:00 p. m. sobre el plano del hook A (sincronizado con 'a las tres').
  cta_k3()  : cierre K3 'Llévala hoy': producto REAL (kit endcard_bano_anim) + botón Comprar que late y recibe dos toques.
  xmas()    : cierre K2 Navidad: fondo de sala con árbol (clip del A2-02, ida y vuelta) + producto REAL (endcard_anim) + moño en la tapa.
  splice()  : une tramos de un clip (quita el tiempo muerto entre dos acciones; cámara fija).
  vaiven()  : tramo de un clip en ida y vuelta."""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, f'{G}/a102'); sys.path.insert(0, G)
from build_a102 import render_runs, FONT_BLACK, WHITE, NAVY, YEL
KIT = f'{G}/kit'
W, H, FPS = 1080, 1920, 30
RED = (230, 40, 40)
ease = lambda u: 1 - (1 - max(0.0, min(1.0, u))) ** 3

def _dec(src):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                            stdout=subprocess.PIPE)
def _enc(out):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-an', out], stdin=subprocess.PIPE)

def clock_face(r, hh, mm, ring=YEL, S=3):
    """Reloj analógico (RGBA) de radio r."""
    R = r * S; im = Image.new('RGBA', (2 * R + 8 * S, 2 * R + 8 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = cy = R + 4 * S
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 255, 255, 255), outline=ring + (255,), width=max(2, int(R * 0.11)))
    for k in range(12):
        a = k * math.pi / 6; r0 = R * (0.72 if k % 3 else 0.62); r1 = R * 0.82
        d.line([cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r1 * math.sin(a), cy - r1 * math.cos(a)], fill=(30, 30, 30, 255),
               width=max(1, int(R * (0.06 if k % 3 == 0 else 0.03))))
    am = (mm / 60) * 2 * math.pi; ah = ((hh % 12) + mm / 60) / 12 * 2 * math.pi
    d.line([cx, cy, cx + R * 0.46 * math.sin(ah), cy - R * 0.46 * math.cos(ah)], fill=(20, 20, 20, 255), width=max(2, int(R * 0.10)))
    d.line([cx, cy, cx + R * 0.68 * math.sin(am), cy - R * 0.68 * math.cos(am)], fill=(20, 20, 20, 255), width=max(2, int(R * 0.065)))
    d.ellipse([cx - R * 0.08, cy - R * 0.08, cx + R * 0.08, cy + R * 0.08], fill=ring + (255,))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def badge_img(text, hh, mm=0, size=82, bg=NAVY):
    """Sello de hora: pastilla azul con relojito amarillo y la hora en blanco."""
    tx = render_runs(text, size, WHITE, FONT_BLACK); ck = clock_face(int(size * 0.56), hh, mm)
    padx, pady, gap = 30, 18, 18
    w = padx * 2 + ck.width + gap + tx.width; h = pady * 2 + max(ck.height, tx.height)
    im = Image.new('RGBA', (w + 24, h + 28), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([12, 16, 12 + w, 16 + h], h // 2, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rounded_rectangle([12, 8, 12 + w, 8 + h], h // 2, fill=bg + (245,), outline=(255, 255, 255, 255), width=4)
    im.alpha_composite(ck, (12 + padx, 8 + (h - ck.height) // 2)); im.alpha_composite(tx, (12 + padx + ck.width + gap, 8 + (h - tx.height) // 2))
    return im

def _paste(fr, img, cx, cy, sc=1.0):
    if abs(sc - 1.0) > 1e-3:
        img = img.resize((max(2, int(img.width * sc)), max(2, int(img.height * sc))), Image.LANCZOS)
    fr.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))

def badge(shot, text, hh, mm=0, pop=True, cx=520, cy=335, tag=''):
    """shot = tupla de B.shot (ruta, dur[, cajas]) -> misma tupla con el sello de hora quemado y su caja protegida."""
    src, dur = shot[0], shot[1]; out = src.replace('.mp4', f'_bd{tag}.mp4')
    im = badge_img(text, hh, mm)
    dec, enc = _dec(src), _enc(out); k = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = k / FPS; fr = Image.frombuffer('RGB', (W, H), raw).convert('RGBA')
        sc = 1.0
        if pop and t < 0.22:   # entra con rebote
            sc = 0.55 + 0.45 * ease(t / 0.12) + 0.14 * math.sin(math.pi * min(1, t / 0.22))
        _paste(fr, im, cx, cy, sc)
        enc.stdin.write(fr.convert('RGB').tobytes()); k += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    box = (int(cx - im.width / 2) - 10, int(cy - im.height / 2) - 10, int(cx + im.width / 2) + 10, int(cy + im.height / 2) + 10)
    return (out, dur, list(shot[2]) + [box] if len(shot) > 2 else [box])

def ha_clock(shot, t0, t1, cx=540, cy=900, r=128):
    """Hook A: reloj que arranca en 7:00 a. m. y gira hasta 3:00 p. m. entre t0 y t1 (cuando la voz dice 'a las tres')."""
    src, dur = shot[0], shot[1]; out = src.replace('.mp4', '_ck.mp4')
    dec, enc = _dec(src), _enc(out); k = 0; cache = {}
    lab_h = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = k / FPS; fr = Image.frombuffer('RGB', (W, H), raw).convert('RGBA')
        u = ease((t - t0) / (t1 - t0)) if t >= t0 else 0.0
        mins = 7 * 60 + u * 8 * 60; hh, mm = int(mins // 60), mins % 60; done = u >= 0.985
        ck = clock_face(r, hh, mm, ring=RED if done else YEL)
        lab = '3:00 p. m.' if done else ('7:00 a. m.' if u < 0.015 else None)
        pop = 1.0 + 0.16 * math.exp(-10 * max(0, t - t1)) * (t >= t1) + 0.22 * math.exp(-16 * t)
        _paste(fr, ck, cx, cy, pop)
        if lab:
            if lab not in cache:
                tx = render_runs(lab, 64, WHITE, FONT_BLACK); p = Image.new('RGBA', (tx.width + 56, tx.height + 30), (0, 0, 0, 0))
                ImageDraw.Draw(p).rounded_rectangle([0, 0, p.width - 1, p.height - 1], p.height // 2, fill=(RED if done else NAVY) + (250,), outline=(255, 255, 255, 255), width=4)
                p.alpha_composite(tx, (28, 15)); cache[lab] = p
            p = cache[lab]; lab_h = p.height
            _paste(fr, p, cx, cy + r + 20 + p.height / 2, pop)
        enc.stdin.write(fr.convert('RGB').tobytes()); k += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    box = (cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 40 + (lab_h or 96))
    return (out, dur, list(shot[2]) + [box] if len(shot) > 2 else [box])

def button(scale):
    w, h = int(440 * scale), int(118 * scale); S = 2
    im = Image.new('RGBA', (w * S + 40, h * S + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 26, 20 + w * S, 26 + h * S], h * S // 2, fill=(0, 0, 0, 60))
    d.rounded_rectangle([20, 14, 20 + w * S, 14 + h * S], h * S // 2, fill=(18, 160, 140, 255))
    tx = render_runs('Comprar', int(62 * scale * S), WHITE, FONT_BLACK); im.alpha_composite(tx, (20 + (w * S - tx.width) // 2, 14 + (h * S - tx.height) // 2))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def cta_k3(dur, out, taps=(2.0, 3.7)):
    """Producto real en el baño (animado) + botón Comprar que late; la manito lo toca dos veces."""
    hand = render_runs('👆', 120, WHITE, FONT_BLACK)
    src = f'{KIT}/producto/endcard_bano_anim.mp4'
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-stream_loop', '-1', '-ss', '0.5', '-i', src, '-t', str(dur), '-vf', f'scale={W}:{H},fps={FPS}',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = _enc(out); k = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = k / FPS; im = Image.frombuffer('RGB', (W, H), raw).convert('RGBA')
        u = (t - 0.5) / 0.35
        if u > 0:
            sc = min(1, 0.3 + 0.7 * ease(u)) * (1 + 0.04 * math.sin(t * 6))
            for tap in taps:
                v = t - tap
                if 0 <= v < 0.25: sc *= 1 - 0.08 * math.sin(math.pi * v / 0.25)
            b = button(sc); bx, by = 540, 790; im.alpha_composite(b, (int(bx - b.width / 2), int(by - b.height / 2)))
            for tap in taps:
                v = t - tap
                if -0.45 <= v < 0.6: im.alpha_composite(hand, (int(bx + 90), int(by + 40 + max(0, -v) * 260)))
        enc.stdin.write(im.convert('RGB').tobytes()); k += 1
    enc.stdin.close(); enc.wait(); dec.kill(); print('cta_k3', out, k / FPS)
    return out

def vaiven(src, a, b, out):
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', src, '-filter_complex',
                        '[0:v]split[x][y];[y]reverse[r];[x][r]concat=n=2:v=1:a=0,setpts=PTS-STARTPTS', '-an', '-c:v', 'libx264',
                        '-crf', '14', '-pix_fmt', 'yuv420p', out], check=True)
    return out

def reverso(src, a, b, out):
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', src, '-vf', 'reverse,setpts=PTS-STARTPTS', '-an',
                        '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], check=True)
    return out

def splice(src, segs, out):
    """Une tramos [(a,b),...] del mismo clip (cámara fija: el corte no se nota y se quita el tiempo muerto)."""
    if not os.path.exists(out):
        flt = ''.join(f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS[p{i}];' for i, (a, b) in enumerate(segs))
        flt += ''.join(f'[p{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=0[o]'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', flt, '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', '14',
                        '-pix_fmt', 'yuv420p', out], check=True)
    return out

def bajar(src, out, px=230):
    """Baja el contenido del clip `px` píxeles (1080x1920) rellenando arriba con el espejo del propio fondo desenfocado (luces del árbol):
    el producto queda más abajo y deja libre la franja de arriba para el subtítulo, sin reducir el video ni tapar la piedra."""
    if not os.path.exists(out):
        flt = (f'[0:v]scale={W}:{H},split[a][b];[a]crop={W}:{px}:0:0,vflip[top];[b]crop={W}:{H - px}:0:0[bot];[top][bot]vstack=inputs=2[o]')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', flt, '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', '14',
                        '-pix_fmt', 'yuv420p', out], check=True)
    return out

def xmas(out, dur=10.0):
    """Cierre de Navidad: sala con árbol (k_p_xmas del A2-02, ida y vuelta) + GEODA real (endcard_anim) + moño rojo sobre la tapa."""
    if os.path.exists(out):
        return out
    T = os.path.dirname(out); bg = vaiven(f'{G}/hf/k_p_xmas_0.mp4', 0.0, 5.0, f'{T}/xmas_bg_vv.mp4'); ec = f'{T}/xmas_ec.mp4'
    env = dict(os.environ, EC_TINT='1.0,0.93,0.82')
    subprocess.run([sys.executable, f'{G}/tools/endcard_anim.py', bg, ec, str(dur), '640', '1600'], check=True, env=env)
    bow = Image.open(f'{KIT}/producto/mono_rojo.png').convert('RGBA'); bow = bow.resize((150, int(150 * bow.height / bow.width)), Image.LANCZOS)
    dec, enc = _dec(ec), _enc(out); k = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        fr = Image.frombuffer('RGB', (W, H), raw).convert('RGBA'); t = k / FPS
        _paste(fr, bow, 664, 1318, 1 + 0.03 * math.sin(t * 3.2))
        enc.stdin.write(fr.convert('RGB').tobytes()); k += 1
    enc.stdin.close(); enc.wait(); dec.wait(); print('xmas', out)
    return out

if __name__ == '__main__':
    badge_img('7:00 a. m.', 7).save('/tmp/badge.png')
