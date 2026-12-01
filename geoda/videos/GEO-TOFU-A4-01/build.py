#!/usr/bin/env python3
"""GEO-TOFU-A4-01 · Duración / báscula · ~30-31 s · CTA principal K7 1 piedra = 1 año (ahorro) + alterno K2 Navidad.
SIN CIFRAS (Camilo, 30-nov: no hay gramos reales): la báscula 3D nunca muestra gramos; el visor dice 'DÍA 1' / 'DÍA 30' y la voz
dice 'Día treinta: casi no baja de peso' (v2, 1-dic: antes decía 'bajó'). Black Friday terminó: alternos con Navidad (1-24 dic).
Voz en off: Felipe, creador (H), Gemini TTS gemini-3.8-flash-tts, voz Sadachbia, una toma; B1 regrabada ('compraba' sonaba 'compro');
B6 v2 con el respaldo de la regla 47 (gemini-3.1-flash-tts, misma voz Sadachbia, atempo 1,1): en 3.8 'baja' se oía 'bajo/bajé'.
Felipe nunca habla a cámara (labios cerrados); del clip solo 0-1,7 s (después levanta un frasco con letras falsas).
Planos: escenas 3D (regla 49, m3d/a401.js: montaña de frascos + calculadora, billetera con billetes, repisa de frascos vacíos,
calculadora '$___', báscula día 1 y día 30, cierre 1 piedra = 1 año) + producto real (GEODA a contraluz y en el baño, grifo,
axila, tapa) + cierre K2 real (GEODA con moño)."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a401'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo' if os.path.isdir(f'{AQUI}/vo') else f'{OUT}/vo'
KIT = f'{G}/kit' if os.path.isdir(f'{G}/kit') else '/home/user/Claude/geoda/kit'
M3 = f'{G}/m3d/out401'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
AXILA = f'{G}/a303/tmp/axila_vaiven.mp4'

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A4_01', fmt='BASCULA', version=2, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('¿Cuánta plata se te va', 'en desodorante al año?'),
                   line='¿Cuánta plata se te va en desodorante al año? Yo hice la cuenta.', sfx=[(0.1, f'{AU}/sfx_thud.wav', 0.4), (0.5, f'{AU}/sfx_thud.wav', 0.4), (1.45, f'{AU}/sfx_chime.wav', 0.3)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Hice la cuenta de mi desodorante', 'y me asusté 😳'),
                   line='Hice la cuenta de lo que gasto en desodorante, y me asusté.', sfx=[(0.35, f'{AU}/sfx_soplo.wav', 0.35)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('El regalo que dura', 'todo el año 🎁'),
                   line='El regalo de Navidad que dura todo el año, cabe en tu mano.', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.4), (1.0, f'{AU}/sfx_glint.wav', 0.35)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿Cuántos desodorantes', 'el próximo año?'),
                   line='¿Cuántos desodorantes vas a comprar el próximo año? Yo, uno solo.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.3) for x in (0.3, 0.64, 0.98, 1.32, 1.66, 2.0)] + [(2.6, f'{AU}/sfx_glint.wav', 0.35)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Antes, yo compraba un desodorante casi cada mes.', head='1 frasco al mes', sfx=[(x, f'{AU}/sfx_tap.wav', 0.25) for x in (0.4, 1.2, 2.0, 2.8)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Haz la cuenta de lo que gastas tú en un año.', head='Tu gasto: $____', sfx=[(x, f'{AU}/sfx_tap.wav', 0.3) for x in (0.15, 0.41, 0.67, 0.93, 1.19, 1.45)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Ahí descubrí esto: una piedra mineral que se usa como desodorante.', head='Una piedra mineral', sfx=[(1.2, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B4', vo='B4', dur=vd('B4'), line='La marca dice que una piedra dura un año. La puse en la báscula.', head='A la báscula', sfx=[(2.6, f'{AU}/sfx_thud.wav', 0.45), (2.65, f'{AU}/sfx_chime.wav', 0.25)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Se moja, se pasa, se guarda seca. Todos los días.', head='Uso diario', sfx=[(0.05, f'{AU}/sfx_drip.wav', 0.4), (1.5, f'{AU}/sfx_tap.wav', 0.35)]),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Día treinta: casi no baja de peso.', head='Día 30: casi igual', sfx=[(0.95, f'{AU}/sfx_chime.wav', 0.3)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='Por eso una piedra dura un año. Lo actualizo cada mes.', head='1 piedra = 1 año 🔁'),
        dict(key='B8', vo='K7', dur=vd('K7', 0.5), line='Se llama GEODA: una piedra te dura un año. Toca el link, y haz la cuenta.', sfx=[(0.5 + 0.28 * i, f'{AU}/sfx_tap.wav', 0.25) for i in range(6)]),
    ],
    cta=dict(row='B8', delay=0.2, l1='1 PIEDRA = 1 AÑO', l2='Ahorra vs desodorante'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'BASCULA_K2'
k2['body'][-1] = dict(key='B8', vo='K2', dur=vd('K2', 0.5), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.')
k2['cta'] = dict(row='B8', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

BOX = {'HA': [(0, 520, 1080, 1800)], 'HB': [(0, 560, 1080, 1800)], 'HC': [(0, 480, 1080, 1800)], 'HD': [(0, 640, 1080, 1800)],
       'B1': [(0, 760, 1080, 1800)], 'B2': [(0, 760, 1080, 1800)], 'B4': [(0, 660, 1080, 1850)], 'B6': [(0, 640, 1080, 1850)]}

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    m = lambda n: f'{M3}/m3_a401_{n}.mp4'; k = lambda n: f'{HF}/{n}_0.mp4'
    sh = {kk: [B.shot(T, f's41_{kk.lower()}_{d[kk]:.2f}', m(kk.lower()), d[kk], z0=1.0, z1=1.02) + (BOX[kk],)] for kk in BOX}
    sh['B3'] = [B.shot(T, f's41_b3_{d["B3"]:.2f}', k('k_a9_b2'), d['B3'], ss=0.3, z0=1.0, z1=1.08, fy=0.0) + ([(240, 545, 1000, 1700)],)]
    g1, g2 = 0.75, 0.7   # 'se moja' | 'se pasa' | 'se guarda seca. Todos los días.'
    sh['B5'] = [B.shot(T, 's41_b5a', f'{KIT}/broll/k_grifo_m_0.mp4', g1, ss=0.3, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],),
                B.shot(T, 's41_b5b', AXILA, g2, z0=1.02, z1=1.08, fx=0.4, fy=0.6) + ([(330, 760, 900, 1500)],),
                B.shot(T, f's41_b5c_{d["B5"]:.2f}', f'{KIT}/broll/k_tapa_0.mp4', d['B5'] - g1 - g2, ss=0.3, z0=1.0, z1=1.1) + ([(300, 520, 780, 1460)],)]
    c1 = 1.7   # Felipe a cámara (labios cerrados) y GEODA real en el baño
    sh['B7'] = [B.shot(T, 's41_b7a', k('k_f41'), c1, ss=0.0, z0=1.15, z1=1.2, fy=0.0) + ([(230, 540, 850, 1200)],),
                B.shot(T, f's41_b7b_{d["B7"]:.2f}', f'{KIT}/producto/endcard_bano_anim.mp4', d['B7'] - c1, ss=1.0, z0=1.0, z1=1.08, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B8'] = [B.shot(T, f's41_b8nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B8'] = [B.shot(T, f's41_b8k7_{dd:.2f}', m('k7'), dd, z0=1.0, z1=1.02) + ([(0, 700, 600, 1700), (600, 900, 1080, 1500)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
