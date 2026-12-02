#!/usr/bin/env python3
"""GEO-TOFU-A8-02 · Estilo Pixar 3D: la piedra de la abuela · ~26-30 s · CTA principal K2 Navidad + alterno K3 Llévala hoy.
Personajes nuevos (película animada): ABUELA (72, paisa, cárdigan lila) · voz Gacrux; NICO, el nieto (16, buzo rojo) · voz Puck;
narrador (H) · voz Alnilam. Gemini TTS gemini-3.8-flash-tts, una toma por personaje. La 'piedra de la abuela' es Geo (kit, sin boca).
La abuela dijo 'mi hijo' (no 'mijo'): el subtítulo dice lo que se oye. Labios: WAN 3.0 reference-to-video con la voz de cada uno
(nieto B2 y B7, abuela B2B), frases cortadas sin comprimir pausas. Kling 3.0 para el resto (labios cerrados; en el B4 solo el
inicio: después el nieto bosteza). Producto real: cierre K2 con la GEODA real con moño (A2-02) y K3 con el domicilio real (A1-09).
Regla 38: HA ('Todos se reían de la piedra de la abuela') = B1 -> sin B1; HC ('¿La piedra de la abuela? Nadie le creía') ~ B1 -> sin B1."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a802'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
k = lambda n: f'{HF}/k82_{n}_0.mp4'
w = lambda n: f'{HF}/w82_{n}_0.mp4'
SS = 0.19   # medido con lagchk (0,15 daba -40 ms) · voz en la fila +0,05 (B7: +0,11) y en el clip WAN 0,2 (B7: 0,26)

def vd(key, extra=0.0):
    return round(B.dur_of(f'{VO}/{key}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A8_02', fmt='PIXAR', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_805.mp3', music_vol=0.1,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('La piedra de la abuela', 'tenía razón'),
                   line='Todos se reían de la piedra de la abuela.', sfx=[(0.2, f'{AU}/sfx_chime.wav', 0.35)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Todos se reían de', 'la piedra de la abuela'),
                   line='Hasta que el nieto la probó.', sfx=[(0.1, f'{AU}/sfx_tap.wav', 0.3)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('¿La piedra de la abuela?', 'Nadie le creía 😂'),
                   line='¿La piedra de la abuela? Nadie le creía.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('Juró que nunca', 'la usaría 🙅'),
                   line='El nieto juró que nunca usaría la piedra de la abuela.', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.3)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='En esta familia, todos se reían de la piedra de la abuela.', sub_y=430),
        dict(key='B2', vo='B2', dur=vd('B2'), line='¡Abuela! Eso es de los tiempos de antes.', sub_y=430),
        dict(key='B2B', vo='B2B', dur=vd('B2B'), line='Pruébala una semana, mi hijo.', sub_y=430),
        dict(key='B3', vo='B3', dur=vd('B3'), line='El nieto aceptó, de mala gana.', sub_y=430),
        dict(key='B4', vo='B4', dur=vd('B4'), line='La mojaba cada mañana.', sub_y=430, sfx=[(0.2, f'{AU}/sfx_drip.wav', 0.3)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Sábado. Partido de fútbol. Calor.', sub_y=430, sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.3)]),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Después del partido, abrazo de equipo, sin pena.', sub_y=430),
        dict(key='B7', vo='B7', dur=vd('B7'), line='Abuela, tenías razón.', sub_y=430),
        dict(key='B8', vo='K2', dur=vd('K2', 0.5), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.'),
    ],
    cta=dict(row='B8', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3'),
)
k3 = copy.deepcopy(base); k3['fmt'] = 'PIXAR_K3'
k3['body'][-1] = dict(key='B8', vo='K3', dur=vd('K3', 0.6), line='Se llama GEODA. Pruébala: pídela hoy, y la pagas cuando te llegue.')
k3['cta'] = dict(row='B8', delay=0.2, l1='LLÉVALA HOY', l2='Pagas al recibir')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    if hk in ('HA', 'HC'):
        c['body'] = [r for r in c['body'] if r['key'] != 'B1']
    # el título del hook sigue hasta el s3: en la primera fila el subtítulo no va fijo arriba (chocaría); lo ubica el montador
    if c['hooks'][hk]['dur'] < 3.0:
        c['body'][0].pop('sub_y', None)
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    sp = {
        'HA': lambda: [B.shot(T, f's82_ha_{d["HA"]:.2f}', k('ha'), d['HA'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'HB': lambda: [B.shot(T, f's82_hb_{d["HB"]:.2f}', k('hb'), d['HB'], ss=1.0, z0=1.0, z1=1.05, fy=0.6)],
        'HC': lambda: [B.shot(T, f's82_hc_{d["HC"]:.2f}', k('hc'), d['HC'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'HD': lambda: [B.shot(T, f's82_hd_{d["HD"]:.2f}', k('hd'), d['HD'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'B1': lambda: [B.shot(T, f's82_b1_{d["B1"]:.2f}', k('b1'), d['B1'], ss=0.3, z0=1.0, z1=1.06, fy=0.6) + ([(150, 700, 950, 1150), (380, 1250, 700, 1550)],)],
        'B2': lambda: [B.shot(T, f's82_b2_{d["B2"]:.2f}', w('b2'), d['B2'], ss=SS, z0=1.0, z1=1.04, fy=0.5) + ([(280, 580, 920, 1060), (0, 1100, 320, 1520)],)],
        'B2B': lambda: [B.shot(T, f's82_b2b_{d["B2B"]:.2f}', w('b2b'), d['B2B'], ss=SS, z0=1.0, z1=1.04, fy=0.5)],
        'B3': lambda: [B.shot(T, f's82_b3_{d["B3"]:.2f}', k('b3'), d['B3'], ss=0.5, z0=1.0, z1=1.05, fy=0.6)],
        'B4': lambda: [B.shot(T, f's82_b4_{d["B4"]:.2f}', k('b4'), d['B4'], ss=0.2, z0=1.0, z1=1.05, fy=0.6)],
        'B5': lambda: [B.shot(T, f's82_b5_{d["B5"]:.2f}', k('b5'), d['B5'], ss=0.5, z0=1.0, z1=1.05, fy=0.6)],
        'B6': lambda: [B.shot(T, f's82_b6_{d["B6"]:.2f}', k('b6'), d['B6'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'B7': lambda: [B.shot(T, f's82_b7_{d["B7"]:.2f}', w('b7'), d['B7'], ss=SS, z0=1.0, z1=1.04, fy=0.5)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B8']
    if cfg['fmt'].endswith('K3'):
        sh['B8'] = [B.shot(T, f's82_b8dom_{dd:.2f}', f'{HF}/k_a9_dom_0.mp4', dd, ss=0.4, z0=1.0, z1=1.06, fy=0.6) + ([(380, 760, 820, 1350)],)]
    else:
        sh['B8'] = [B.shot(T, f's82_b8nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k3, 'HD': k3}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
