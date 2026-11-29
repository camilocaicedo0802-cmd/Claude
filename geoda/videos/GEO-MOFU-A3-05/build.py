#!/usr/bin/env python3
"""GEO-MOFU-A3-05 · Faceless / motion graphics 3D (v2) · ~33-40 s · CTA principal K6 Envío gratis a toda Colombia + alterno K2 Navidad.
Narrador en off (H, Gemini TTS gemini-3.8-flash-tts, voz Iapetus, perfil expresivo; regla 47). HD y K2 regrabados con la misma
voz y modelo (STT oía 'la alumbre' / 'reparten Navidad'); K2 = dos tomas unidas.
v2 (Camilo: motion más dinámicos, entretenidos y en 3D): todas las escenas en 3D real con Three.js en local (m3d/a305.js, render
m3d/runjobs.sh): GEODA modelada con la etiqueta REAL de la foto, empaques genéricos 'ALUMBRE' sin marca, arena Frasco vs Piedra con
tarjetas que giran, cámara siempre en movimiento. Plano real: GEODA en la mano (A1-09). Cierres: mapa 3D de Colombia (K6) y Navidad (A2-02).
Versiones: HA y HB (hooks del brief) con K6; HC y HD (hooks nuevos) con K2.
HA quita B2 ('Mira estas diferencias' repite 'mira esta diferencia'): B3 arranca con la tabla entrando. HB quita B1 (= hook B)."""
import os, sys, copy, json, subprocess
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a305'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo' if os.path.isdir(f'{AQUI}/vo') else f'{OUT}/vo'
CTA_MAPA = f'{G}/a203/tmp/cta_mapa.mp4'     # mapa de Colombia + pines + camión + producto real (A2-03)
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'      # GEODA real con moño junto al árbol (A2-02)
MANO = f'{HF}/k_a9_b2_0.mp4'                # GEODA real en la mano (A1-09)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

def tap(*ts, v=0.35): return [(x, f'{AU}/sfx_tap.wav', v) for x in ts]
base = dict(
    id='GEO_MOFU_A3_05', fmt='MOTION', version=2, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Piedra sólida vs', 'alumbre líquido: diferencias'),
                   line='Antes de comprar piedra de alumbre, mira esta diferencia.',
                   sfx=[(0.4, f'{AU}/sfx_thud.wav', 0.7), (0.45, f'{AU}/sfx_glint.wav', 0.35)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Antes de comprar', '“piedra de alumbre”, mira esto'),
                   line='No todo lo que dice alumbre es una piedra.',
                   sfx=[(0.85, f'{AU}/sfx_error.wav', 0.22)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('¿Vas a regalar alumbre? 🎁', 'Mira esto primero'),
                   line='¿Vas a regalar un desodorante de alumbre esta Navidad? Mira esto primero.',
                   sfx=[(0.75, f'{AU}/sfx_thud.wav', 0.5), (0.8, f'{AU}/sfx_chime.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿Alumbre en spray?', 'Mira esto 👀'),
                   line='¿Sabías que también venden alumbre en spray?',
                   sfx=[(0.15, f'{AU}/sfx_soplo.wav', 0.35)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='No todo lo que dice alumbre es una piedra.', head='No todo es piedra', sfx=tap(0.05, 0.3, 0.55)),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Mira estas diferencias.', sfx=[(0.1, f'{AU}/sfx_soplo.wav', 0.25)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Formato: el líquido viene en frasco; la piedra es sólida.', head='1 · Líquido vs sólido', sfx=tap(1.25, 2.45)),
        dict(key='B4', vo='B4', dur=vd('B4'), line='¿Se riega? El frasco puede regarse. La piedra, no.', head='2 · Derrames 💧', sfx=tap(1.1, 2.15) + [(1.2, f'{AU}/sfx_thud.wav', 0.45), (1.5, f'{AU}/sfx_drip.wav', 0.35)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='¿Perfume? Depende del frasco. GEODA no lleva.', head='3 · Sin perfume', sfx=tap(0.95, 1.85) + [(0.8, f'{AU}/sfx_soplo.wav', 0.25)]),
        dict(key='B6', vo='B6', dur=vd('B6'), line='¿Cómo se usa? El spray se rocía; la piedra se moja, y se pasa.', head='4 · Rocía vs moja',
             sfx=tap(1.35, 2.6) + [(1.35, f'{AU}/sfx_soplo.wav', 0.3), (2.45, f'{AU}/sfx_drip.wav', 0.4)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='Y la última diferencia... es la que más preguntan.', head='5 · La última 👀', sfx=tap(0.6, 0.8, 1.0, v=0.3)),
        dict(key='B8', vo='B8', dur=vd('B8'), line='Cuánto dura: una piedra te dura un año.', head='1 piedra dura 1 año', sfx=[(2.2, f'{AU}/sfx_chime.wav', 0.3)]),
        dict(key='B9', vo='B9', dur=vd('B9'), line='Mientras tanto, cuídala: sécala, y guárdala fuera de la ducha.', sfx=[(0.62, f'{AU}/sfx_soplo.wav', 0.25), (1.55, f'{AU}/sfx_error.wav', 0.18), (2.25, f'{AU}/sfx_thud.wav', 0.4)]),
        dict(key='B10', vo='B10', dur=vd('B10'), line='Si buscas la piedra de verdad... es esta.', head='La piedra de verdad ✅', sfx=[(1.6, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B11', vo='K6', dur=vd('K6', 0.5), line='Te la enviamos gratis a toda Colombia, y la pagas al recibir.'),
    ],
    cta=dict(row='B11', delay=0.2, l1='ENVÍO GRATIS A TODA COLOMBIA', l2='La pagas al recibir', pill='Llega a tu casa 🚚'),
)
ha = copy.deepcopy(base); ha['body'] = [r for r in ha['body'] if r['key'] != 'B2']
hb = copy.deepcopy(base); hb['body'] = [r for r in hb['body'] if r['key'] != 'B1']
k2 = copy.deepcopy(base); k2['fmt'] = 'MOTION_K2'
k2['body'][-1] = dict(key='B11', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa, todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B11', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

M3 = f'{OUT}/tmp3d'   # escenas 3D renderizadas con m3d/runjobs.sh (Three.js en local)
ARENA = [(0, 575, 1080, 1850)]
BOX = {'HA': [(0, 500, 1080, 1700)], 'HB': [(100, 540, 1080, 1700)], 'HC': [(0, 500, 1080, 1750)], 'HD': [(0, 640, 1080, 1700)],
       'B1': [(0, 740, 1080, 1700)], 'B2': ARENA, 'B3': ARENA, 'B4': ARENA, 'B5': ARENA, 'B6': ARENA, 'B7': ARENA,
       'B8': [(0, 560, 1080, 1850)], 'B9': [(0, 590, 1080, 1850)]}

def durs():
    rows = [dict(key=h, **base['hooks'][h]) for h in base['hooks']] + base['body']
    return {r['key']: r['dur'] for r in rows}

def build_shots(cfg, hk):
    T = TMP; d = durs(); m = lambda k: f'{M3}/m3_{k}.mp4'
    sh = {k: [B.shot(T, f's35v2_{k.lower()}_{d[k]:.2f}', m(k.lower()), d[k], z0=1.0, z1=1.02) + (BOX[k],)]
          for k in ['HA', 'HB', 'HC', 'HD', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9']}
    if hk == 'HA':   # sin B2: la arena sube al empezar B3
        sh['B3'] = [B.shot(T, f's35v2_b3i_{d["B3"]:.2f}', m('b3i'), d['B3'], z0=1.0, z1=1.02) + (ARENA,)]
    sh['B10'] = [B.shot(T, f's35_b10_{d["B10"]:.2f}', MANO, d['B10'], ss=1.0, z0=1.0, z1=1.08, fy=0.55) + ([(240, 540, 1000, 1560)],)]
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B11'] = [B.shot(T, f's35_b11nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:   # mapa 3D de Colombia con pines y camión + GEODA real (m3_k6)
        sh['B11'] = [B.shot(T, f's35v2_b11map_{dd:.2f}', m('k6'), dd, z0=1.0, z1=1.03) + ([(560, 1020, 920, 1660)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': ha, 'HB': hb, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
