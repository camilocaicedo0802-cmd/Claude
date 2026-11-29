#!/usr/bin/env python3
"""GEO-BOFU-A3-09 (BOFU extra, regla 46) · Motion graphics 3D (regla 49) · ~18-21 s · CTA K6 Envío gratis a toda Colombia + alterno K2 Navidad.
Narrador H: Gemini TTS gemini-3.8-flash-tts, voz Algieba, una toma (regla 47). Todo en 3D local (m3d/a309.js), costo US$0:
GEODA 3D con la etiqueta real, frascos genéricos sin marca. Versiones: HA y HB con K6; HC y HD (hooks nuevos) con K2."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a309'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
AU = f'{G}/audio'
VO = f'{AQUI}/vo' if os.path.isdir(f'{AQUI}/vo') else f'{OUT}/vo'
M3 = f'{G}/m3d/out79'

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_BOFU_A3_09', fmt='MOTION', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Si se riega,', 'no es una piedra'), line='Si se riega, no es una piedra.',
                   sfx=[(0.5, f'{AU}/sfx_drip.wav', 0.4), (1.28, f'{AU}/sfx_thud.wav', 0.7)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('La piedra de verdad', 'no se acaba en un mes'), line='La piedra de verdad no se acaba en un mes.',
                   sfx=[(1.4, f'{AU}/sfx_chime.wav', 0.3)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Antes de regalar alumbre,', 'revisa que sea piedra 🎁'), line='Antes de regalar alumbre, revisa que sea piedra.',
                   sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.4), (0.95, f'{AU}/sfx_error.wav', 0.2), (1.9, f'{AU}/sfx_glint.wav', 0.35)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿Regalo para toda la casa?', 'Que no sea otro frasco'), line='¿Regalo para toda la casa? Que no sea otro frasco.',
                   sfx=[(1.15, f'{AU}/sfx_crack.wav', 0.5), (1.2, f'{AU}/sfx_thud.wav', 0.5)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Los frascos se riegan, se acaban rápido, y te llenan de perfume.', sub_y=1180,   # abajo, sobre los frascos genéricos: arriba sigue el título del hook
            
             sfx=[(0.75, f'{AU}/sfx_tap.wav', 0.35), (1.85, f'{AU}/sfx_tap.wav', 0.35), (2.9, f'{AU}/sfx_tap.wav', 0.35), (2.9, f'{AU}/sfx_soplo.wav', 0.25)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='GEODA es piedra de alumbre de verdad: sólida, y sin perfume.', head='La piedra de verdad',
             sfx=[(0.6, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Una piedra te dura un año, y tienes catorce días de garantía.', head='1 piedra dura 1 año',
             sfx=[(2.6, f'{AU}/sfx_thud.wav', 0.45)]),
        dict(key='B4', vo='K6', dur=vd('K6', 0.5), line='Te la enviamos gratis a toda Colombia, y la pagas al recibir.'),
    ],
    cta=dict(row='B4', delay=0.2, l1='ENVÍO GRATIS A TODA COLOMBIA', l2='La pagas al recibir', pill='Llega a tu casa 🚚'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'MOTION_K2'
k2['body'][-1] = dict(key='B4', vo='K2', dur=vd('K2', 0.5), line='Regálala esta Navidad: paga dos, lleva tres, y la pagas cuando te llegue.')
k2['cta'] = dict(row='B4', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

BOX = {'HA': [(0, 640, 1080, 1800)], 'HB': [(0, 575, 1080, 1850)], 'HC': [(0, 540, 1080, 1750)], 'HD': [(0, 560, 1080, 1750)],
       'B1': [(0, 600, 1080, 1750)], 'B2': [(0, 600, 1080, 1850)], 'B3': [(0, 560, 1080, 1850)]}

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    m = lambda n: f'{M3}/m3_a309_{n}.mp4'
    sh = {k: [B.shot(T, f's39_{k.lower()}_{d[k]:.2f}', m(k.lower()), d[k], z0=1.0, z1=1.02) + (BOX[k],)] for k in BOX}
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B4'] = [B.shot(T, f's39_b4nav_{dd:.2f}', m('k2'), dd, z0=1.0, z1=1.02) + ([(380, 1000, 1000, 1750)],)]
    else:
        sh['B4'] = [B.shot(T, f's39_b4map_{dd:.2f}', m('k6'), dd, z0=1.0, z1=1.03) + ([(560, 1020, 920, 1660)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
