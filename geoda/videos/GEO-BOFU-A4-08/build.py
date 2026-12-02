#!/usr/bin/env python3
"""GEO-BOFU-A4-08 · POV con producto real (BOFU extra del ángulo A4, guion en brief_v2/guiones_bofu_extra.md) · ~21-23 s ·
CTA principal K3 'Llévala hoy' + alterno K2 Navidad. Solo manos (sin caras). Voz interior en segunda persona (M; el A4-07 es voz
de hombre): Gemini TTS gemini-3.8-flash-tts, voz Zephyr, una toma (vo/narr.wav). La voz nunca dice 'POV' (regla 50); el texto sí.
Sin precios; compliance A4: 'una piedra te dura un año' (bien cuidada) y ninguna otra cifra de duración.
Costo de generación US$0: todo es producto real ya hecho (kit + A1-09 + A1-08 + A3-10 + A2-02) y una escena 3D local
(m3d_a408.js: calendario que pasa febrero, junio, octubre junto a la GEODA).
Regla 38: el HD ya dice 'les dura todo el año' -> en esa versión el B4 es 'Solo hay que cuidarla bien.'."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'kit')
OUT = f'{G}/a408'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'                 # GEODA real con moño junto al árbol (A2-02)
TAPA_REV = f'{TMP}/tapa_rev.mp4'                       # kit/broll/k_tapa_0.mp4 al revés: la mano le QUITA la tapa a la GEODA
BANO = f'{KIT}/producto/endcard_bano_anim.mp4'          # GEODA real en la repisa del baño
GRIFO = f'{KIT}/broll/k_grifo_m_0.mp4'
AXILA = f'{HF}/k_p10_axila_0.mp4'                      # aplicación en axila de mujer (A3-10; solo 0,2-2,2 s)
CAL = f'{G}/m3d/out408/m3_a408_b2.mp4'
SELLO14 = f'{G}/m3d/out408/m3_a408_sello.mp4'   # v2: '14' blanco sólido sobre aguamarina (Camilo, 2-dic; el del A3-07 dejaba el 4 hueco)
k = lambda n: f'{HF}/{n}_0.mp4'

def vd(key, extra=0.0):
    return round(B.dur_of(f'{VO}/{key}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_BOFU_A4_08', fmt='POV', version=2, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('POV: tu único', 'desodorante del año'),
                   line='Es primero de enero, y abres el único desodorante que vas a necesitar en todo el año.', sfx=[(0.2, f'{AU}/sfx_glint.wav', 0.3)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('POV: tu última compra', 'de desodorante del año'),
                   line='Esta es la última vez que compras desodorante en todo el año.', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.3)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('POV: regalas algo', 'que sí se usa 🎁'),
                   line='Vas a regalar algo que sí se usa todos los días.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('POV: una piedra', 'para cada uno'),
                   line='Una piedra para cada uno en la casa, y les dura todo el año.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.25) for x in (0.4, 0.8, 1.2)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='La mojas, la pasas, y listo.', sfx=[(0.1, f'{AU}/sfx_drip.wav', 0.3)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Pasa febrero, pasa junio, pasa octubre.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.3) for x in (0.05, 1.1, 2.15)]),
        dict(key='B3', vo='B3', dur=vd('B3', 0.15), line='Y tu piedra sigue ahí.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Bien cuidada, una piedra te dura un año.'),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Y si no te funciona, tienes catorce días de garantía.', sfx=[(0.4, f'{AU}/sfx_thud.wav', 0.4)]),
        dict(key='B6', vo='K3', dur=vd('K3', 0.6), line='Llévala hoy: pídela ya, y la pagas cuando te llegue a la puerta.'),
    ],
    cta=dict(row='B6', delay=0.2, l1='LLÉVALA HOY', l2='Pagas al recibir'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'POV_K2'
k2['body'][-1] = dict(key='B6', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B6', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    if hk == 'HD':   # regla 38: el hook ya dice 'les dura todo el año'
        for r in c['body']:
            if r['key'] == 'B4':
                r.update(vo='B4D', dur=vd('B4D', 0.15), line='Solo hay que cuidarla bien.')
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    sp = {
        # HA: la mano le quita la tapa a la GEODA real (clip del kit al revés) y la sostiene junto a la ventana
        'HA': lambda: [B.shot(T, 's48_ha_a', TAPA_REV, 3.0, ss=0.0, z0=1.0, z1=1.06, fy=0.55) + ([(250, 520, 830, 1500)],),
                       B.shot(T, f's48_ha_b_{d["HA"]:.2f}', k('k_a9_b2'), d['HA'] - 3.0, ss=0.3, z0=1.0, z1=1.05, fy=0.5) + ([(250, 520, 760, 1350)],)],
        'HB': lambda: [B.shot(T, f's48_hb_{d["HB"]:.2f}', k('k_a9_dom'), d['HB'], ss=0.2, z0=1.0, z1=1.06, fy=0.6) + ([(380, 760, 820, 1350)],)],
        'HC': lambda: [B.shot(T, f's48_hc_{d["HC"]:.2f}', k('k_a9_hc'), d['HC'], ss=0.3, z0=1.0, z1=1.08, fy=0.6) + ([(380, 820, 800, 1420)],)],
        'HD': lambda: [B.shot(T, f's48_hd_{d["HD"]:.2f}', k('k_m_tres'), d['HD'], ss=0.0, speed=round(2.95 / d['HD'], 3), z0=1.0, z1=1.08, fy=0.6) + ([(30, 560, 1050, 1500)],)],
        'B1': lambda: [B.shot(T, 's48_b1a', GRIFO, 1.2, ss=0.3, z0=1.0, z1=1.05) + ([(330, 700, 760, 1500)],),
                       B.shot(T, f's48_b1b_{d["B1"]:.2f}', AXILA, d['B1'] - 1.2, ss=0.3, z0=1.02, z1=1.08) + ([(300, 900, 800, 1500)],)],
        'B2': lambda: [B.shot(T, f's48_b2_{d["B2"]:.2f}', CAL, d['B2'], ss=0.0, z0=1.0, z1=1.02) + ([(100, 520, 1000, 1500)],)],
        'B3': lambda: [B.shot(T, f's48_b3_{d["B3"]:.2f}', BANO, d['B3'], ss=0.5, z0=1.0, z1=1.05, fy=0.6)],
        'B4': lambda: [B.shot(T, f's48_b4_{d["B4"]:.2f}', k('k_a9_hd2'), d['B4'], ss=0.3, z0=1.0, z1=1.06, fy=0.55) + ([(330, 600, 760, 1420)],)],
        'B5': lambda: [B.shot(T, f's48_b5_{d["B5"]:.2f}', SELLO14, d['B5'], ss=0.0, z0=1.0, z1=1.03) + ([(80, 640, 1000, 1500)],)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B6']
    if cfg['fmt'].endswith('K2'):
        sh['B6'] = [B.shot(T, f's48_b6nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    elif hk == 'HB':   # el HB ya usa el domicilio: cierre con la GEODA real en el baño
        sh['B6'] = [B.shot(T, f's48_b6bano_{dd:.2f}', BANO, dd, ss=3.0, z0=1.0, z1=1.06, fy=0.6)]
    else:
        sh['B6'] = [B.shot(T, f's48_b6dom_{dd:.2f}', k('k_a9_dom'), dd, ss=0.6, speed=min(1.0, 4.4 / dd), z0=1.04, z1=1.1, fy=0.6) + ([(380, 760, 820, 1350)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
