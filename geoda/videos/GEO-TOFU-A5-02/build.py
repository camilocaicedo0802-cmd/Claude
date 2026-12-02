#!/usr/bin/env python3
"""GEO-TOFU-A5-02 · POV · ~21-24 s · CTA principal K6 'Envío a toda Colombia' + alterno K2 Navidad (Black Friday ya terminó).
Voz en off (H): Gemini TTS gemini-3.8-flash-tts, voz Algieba, una sola toma (vo/narr.wav), frases verificadas.
La voz nunca dice 'POV' (regla 50): 'POV:' va solo en el texto del hook.
Sin caras: el personaje (hombre, camisa negra) sale de espaldas, del mentón hacia abajo o con el celular tapándole la cara en el espejo.
Versiones: HA y HB (hooks del brief) con K6; HC y HD (hooks nuevos) con K2.
Piezas locales: mapa de Colombia del A2-03 (videos/GEO-TOFU-A2-03/mapa.py) y utilidades del A5-01 (mg501.py)."""
import os, sys, copy, subprocess
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{AQUI}/../GEO-TOFU-A5-01')
import mg501 as M
OUT = f'{G}/a502'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'
MAPA = f'{G}/a203/tmp/cta_mapa.mp4'      # python3 videos/GEO-TOFU-A2-03/mapa.py 6.5   (necesita G/hf/d_map_0.png del A2-03)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A5_02', fmt='POV', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.08,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA', 0.3), subs=True, text=('POV: ya no revisas', 'la camisa antes de salir'), hook_slots=[365],
                   line='Ya no te miras la camisa en el espejo del ascensor.', sfx=[(0.0, f'{AU}/sfx_chime.wav', 0.28)]),
        'HB': dict(vo='HB', dur=vd('HB', 0.25), subs=False, text=('POV: volvió tu', 'camisa negra favorita'),
                   line='Volvió tu camisa negra favorita.', sfx=[(0.1, f'{AU}/sfx_glint.wav', 0.40), (0.9, f'{AU}/sfx_chime.wav', 0.25)]),
        'HC': dict(vo='HC', dur=vd('HC', 0.15), subs=False, text=('POV: en la novena levantas', 'los brazos sin pensarlo'),
                   line='Novena de aguinaldos... y levantas los brazos sin pensarlo.', sfx=[(0.2, f'{AU}/sfx_chime.wav', 0.25)]),
        # el texto del hook ya dice la primera frase: el subtítulo solo muestra 'Sin miedo' (tiempos de HD_t.wav)
        'HD': dict(vo='HD', dur=vd('HD', 0.2), subs=True, text=('POV: te quitas la chaqueta', 'en plena fiesta'), hook_slots=[470],
                   line='Te quitas la chaqueta en plena fiesta. Sin miedo.', words=[('Sin', 2.00, 2.20), ('miedo', 2.20, 2.56)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Antes te mirabas la camisa en cada espejo.', icon='😬', icon_x=200),
        dict(key='B2', vo='B2', dur=vd('B2', 0.1), line='Ahora sales sin revisar.', icon='😌', icon_x=830,
             words=[('Ahora', 0.11, 0.48), ('sales', 0.60, 0.90), ('sin revisar', 0.90, 1.51)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Reunión, brazos arriba.', icon='🙌', icon_x=200,
             words=[('Reunión', 0.12, 0.96), ('brazos arriba', 1.19, 1.97)]),
        dict(key='B4', vo='B4', dur=vd('B4', 0.1), line='Foto con los amigos.', icon='📸', icon_x=200,
             words=[('Foto con', 0.25, 0.70), ('los amigos', 0.70, 1.28)], sfx=[(0.55, f'{AU}/sfx_shutter.wav', 0.45)]),
        dict(key='B5', vo='B5', dur=vd('B5', 0.45), line='Abrazo de bienvenida.', icon='🤗', icon_x=190),
        dict(key='B6', vo='B6', dur=vd('B6', 0.4), line='El cambio: una piedra mineral sin perfume que no mancha la ropa.', sub_y=450,
             sfx=[(0.1, f'{AU}/sfx_glint.wav', 0.35), (2.2, f'{AU}/sfx_drip.wav', 0.40)]),
        dict(key='B7', vo='K6', dur=vd('K6', 1.2), line='Se llama GEODA, y te la enviamos gratis a toda Colombia. La pagas al recibir.',
             sfx=[(0.3, f'{AU}/sfx_2357.mp3', 0.35)]),
    ],
    cta=dict(row='B7', delay=0.2, l1='ENVÍO GRATIS A TODA COLOMBIA', l2='La pagas al recibir', pill='Llega a tu casa 🚚'),
)
K2A = 3.35   # 'Se llama GEODA: una piedra que sí se usa todos los días.' termina en 3,21 s de K2_t.wav
k2 = copy.deepcopy(base); k2['fmt'] = 'POV_K2'
k2['body'][-1] = dict(key='B7', vo='K2', dur=vd('K2', 0.7), sfx=[(K2A, f'{AU}/sfx_glint.wav', 0.3)], sub_y=600,   # arriba de la piedra, con margen
                      line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.')
k2['cta'] = dict(row='B7', delay=K2A, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def flash(shot, t0, d=0.22):
    """Destello blanco corto (flash de la selfie) sobre un plano ya renderizado."""
    import numpy as np
    src, dur = shot[0], shot[1]; out = src.replace('.mp4', '_fl.mp4'); W, H, FPS = 1080, 1920, 30
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-an', out], stdin=subprocess.PIPE)
    k = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        u = (k / FPS - t0) / d
        if 0 <= u < 1:
            a = 0.75 * (1 - u) ** 2
            raw = (np.frombuffer(raw, np.uint8).astype(np.float32) * (1 - a) + 255 * a).astype(np.uint8).tobytes()
        enc.stdin.write(raw); k += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    return (out,) + tuple(shot[1:])

def build_shots(cfg, hk):
    T = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    S = lambda name, src, dur, **kw: B.shot(T, f's52_{name}_{dur:.2f}', src, dur, **kw)
    hd_src = M.splice(k('k_p2_hd'), [(0.0, 0.45), (1.7, 4.0)], f'{T}/hd_splice.mp4')     # sin 0,5-1,6 s (Kling deforma los dedos al soltar la chaqueta)
    b4_src = M.vaiven(k('k_p2_b4'), 0.0, 0.85, f'{T}/b4_vaiven.mp4')                     # desde 1,2 s la cabeza del protagonista se tuerce raro
    g6 = 1.95
    if cfg['fmt'].endswith('K2'):
        nav = M.bajar(k('k_d3_hc'), f'{T}/d3_hc_bajo.mp4', 230)             # GEODA con moño (A3-03), bajada para que el subtítulo no toque la piedra
        xm = M.xmas(f'{T}/xmas_ec_bow.mp4')
        cta = [S('b7nav_a', nav, K2A, ss=0.2, z0=1.0, z1=1.04, fx=0.5, fy=0.2) + ([(230, 690, 860, 1800)],),
               S('b7nav_b', xm, d['B7'] - K2A, z0=1.0, z1=1.1, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    else:
        cta = [S('b7map', MAPA, d['B7'], z0=1.0, z1=1.08, fx=0.5, fy=0.6) + ([(630, 940, 910, 1580)],)]
    return {
        # el codo sube a mirar la axila entre 2,2 y 3,1 s del clip; la cara va tapada por el celular todo el tiempo
        # zoom anclado arriba: la cabeza baja y el texto del hook cabe encima del pelo; la mano en la axila queda libre
        'HA': [S('ha', k('k_p2_ha'), d['HA'], ss=1.7, speed=0.8, z0=1.10, z1=1.15, fx=0.5, fy=0.0) + ([(340, 545, 740, 1030)],)],
        'HB': [S('hb', k('k_p2_hb'), d['HB'], ss=0.0, z0=1.0, z1=1.08, fx=0.5, fy=0.55) + ([],)],
        'HC': [S('hc', k('k_p2_hc'), d['HC'], ss=0.5, z0=1.12, z1=1.18, fx=0.5, fy=0.85) + ([(330, 640, 760, 1100)],)],
        'HD': [S('hd', hd_src, d['HD'], speed=0.94, z0=1.0, z1=1.04) + ([(330, 0, 760, 250)],)],
        'B1': [S('b1', k('k_p2_b1'), d['B1'], ss=0.3, z0=1.10, z1=1.14, fx=0.5, fy=1.0) + ([],)],   # zoom anclado abajo: el mentón queda fuera del cuadro
        'B2': [S('b2', k('k_p2_b2'), d['B2'], ss=0.2, z0=1.0, z1=1.05) + ([(380, 300, 700, 620)],)],
        'B3': [S('b3', k('k_p2_b3'), d['B3'], ss=0.85, z0=1.0, z1=1.05, fx=0.6, fy=0.3) + ([(380, 60, 1000, 620)],)],
        'B4': [flash(S('b4', b4_src, d['B4'], z0=1.0, z1=1.05) + ([(330, 330, 1000, 760)],), 0.55)],
        'B5': [S('b5', k('k_p2_b5'), d['B5'], ss=0.3, z0=1.0, z1=1.06) + ([(330, 150, 900, 900)],)],          # caja = las dos cabezas (el ícono va a la izquierda)
        'B6': [S('b6a', k('k_a9_b2'), g6, ss=0.2, z0=1.0, z1=1.06, fx=0.48, fy=0.3) + ([(240, 540, 860, 1560)],),
               S('b6b', f'{KIT}/broll/k_grifo2_0.mp4', d['B6'] - g6, ss=0.2, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],)],
        'B7': cta,
    }

def entrega(mp4):
    """Audio de entrega: loudnorm en dos pasadas (I=-14, TP=-1.5, lineal) + limitador sin subir nivel (siempre al final).
    Si el limitador deja el nivel unas décimas abajo, se repite la segunda pasada con el objetivo corregido. Devuelve los LUFS."""
    import json
    def medir(f):
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-vn', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        return json.loads(e[e.rindex('{'):e.rindex('}') + 1])
    pre = mp4.replace('.mp4', '_pre.mp4'); os.replace(mp4, pre); m = medir(pre); tgt = -14.0
    for _ in range(3):
        af = (f"loudnorm=I={tgt:.2f}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
              f"measured_thresh={m['input_thresh']}:linear=true,aresample=48000,alimiter=limit=0.84:level=disabled")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', mp4], check=True)
        f = medir(mp4); err = -14.0 - float(f['input_i'])
        if abs(err) <= 0.08: break
        tgt += err
    os.remove(pre); print('  LUFS', m['input_i'], '->', f['input_i'], 'TP', f['input_tp'])
    return float(f['input_i'])

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        entrega(B.build(cfg, hk, build_shots(cfg, hk)))
