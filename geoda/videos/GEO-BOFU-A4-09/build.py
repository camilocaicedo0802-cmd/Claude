#!/usr/bin/env python3
"""GEO-BOFU-A4-09 · Estilo Pixar 3D con Geo, la piedra (BOFU extra del ángulo A4, guion en brief_v2/guiones_bofu_extra.md) ·
~18-19 s · CTA principal K8 Combo 2x para regalar + alterno K2 Navidad. Geo = personaje del kit (kit/personajes/pixar/geo_ref.png,
sin boca). Narrador H (el A4-08 fue voz de mujer): Gemini TTS gemini-3.8-flash-tts, voz Charon (el narrador Pixar del A2-02), una
toma (vo/narr.wav). En la 1.ª toma decía 'Geo' a la inglesa ('Yeo'): se regrabó escribiendo 'Jeo' (vo/narr_t1.wav = toma 1). Sin precios; compliance A4: 'una piedra te dura un año'.
Kling 3.0 desde imágenes estilo película animada (g49_*); frascos genéricos sin marca. Cierre con producto real: domicilio real
(A1-09) en el B4 y K8 con 3 GEODA reales (2 con moño) en la mesa de la bodega del A4-07; K2 con la GEODA real con moño (A2-02).
En el HC, Geo salía con boca y se estiraba (k49_hc) -> se regeneró (k49_hc2)."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a409'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
CTA_K8 = f'{G}/a407/tmp/cta_k8_real.mp4'       # 3 GEODA reales, 2 con moño (A4-07)
k = lambda n: f'{HF}/k49_{n}_0.mp4'

def vd(key, extra=0.0):
    return round(B.dur_of(f'{VO}/{key}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_BOFU_A4_09', fmt='PIXAR', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_805.mp3', music_vol=0.1,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Geo vs.', '12 frascos'),
                   line='Este es Geo, y acaba de ver pasar doce frascos de desodorante.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.2) for x in (0.3, 0.6, 0.9, 1.2, 1.5)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('12 frascos a la caneca…', 'y Geo sigue aquí'),
                   line='Doce frascos se fueron a la caneca, y Geo sigue aquí.', sfx=[(0.5, f'{AU}/sfx_thud.wav', 0.35)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Este año, Geo', 'se va de regalo 🎁'),
                   line='Este año, Geo se va de regalo de Navidad.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿Qué regalo dura', 'hasta la otra Navidad?'),
                   line='¿Qué regalo dura hasta la próxima Navidad?', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Cada mes, un frasco nuevo se acababa.', sub_y=430, sfx=[(x, f'{AU}/sfx_soplo.wav', 0.25) for x in (0.3, 1.2)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Y Geo, ahí, día tras día.', sub_y=430, sfx=[(0.4, f'{AU}/sfx_chime.wav', 0.2)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Bien cuidada, una piedra te dura un año.', sub_y=430),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Y la pagas cuando te llegue, con catorce días de garantía.'),
        dict(key='B5', vo='K8', dur=vd('K8', 0.5), line='Paga dos y lleva tres: una para ti y dos para regalar. Pídelo hoy.',
             sfx=[(0.38, f'{AU}/sfx_glint.wav', 0.3), (0.63, f'{AU}/sfx_glint.wav', 0.3)]),
    ],
    cta=dict(row='B5', delay=0.2, l1='PAGA 2 LLEVA 3', l2='Una para ti y dos para regalar'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'PIXAR_K2'
k2['body'][-1] = dict(key='B5', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B5', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    sp = {
        'HA': lambda: [B.shot(T, f's49_ha_{d["HA"]:.2f}', k('ha'), d['HA'], ss=0.0, speed=0.95, z0=1.0, z1=1.06, fy=0.6)],
        'HB': lambda: [B.shot(T, f's49_hb_{d["HB"]:.2f}', k('hb'), d['HB'], ss=0.3, z0=1.0, z1=1.06, fy=0.6)],
        'HC': lambda: [B.shot(T, f's49_hc_{d["HC"]:.2f}', k('hc2'), d['HC'], ss=0.0, z0=1.0, z1=1.06, fy=0.6)],
        'HD': lambda: [B.shot(T, f's49_hd_{d["HD"]:.2f}', k('hd'), d['HD'], ss=0.0, z0=1.0, z1=1.06, fy=0.6)],
        'B1': lambda: [B.shot(T, f's49_b1_{d["B1"]:.2f}', k('b1'), d['B1'], ss=0.2, speed=1.8, z0=1.0, z1=1.05, fy=0.6)],
        'B2': lambda: [B.shot(T, f's49_b2_{d["B2"]:.2f}', k('b2'), d['B2'], ss=0.0, speed=1.8, z0=1.0, z1=1.05, fy=0.6)],
        'B3': lambda: [B.shot(T, f's49_b3_{d["B3"]:.2f}', k('b3'), d['B3'], ss=0.4, speed=1.3, z0=1.0, z1=1.05, fy=0.6)],
        'B4': lambda: [B.shot(T, f's49_b4_{d["B4"]:.2f}', f'{HF}/k_a9_dom_0.mp4', d['B4'], ss=0.4, z0=1.0, z1=1.06, fy=0.6) + ([(380, 760, 820, 1350)],)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B5']
    if cfg['fmt'].endswith('K2'):
        sh['B5'] = [B.shot(T, f's49_b5nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B5'] = [B.shot(T, f's49_b5k8_{dd:.2f}', CTA_K8, dd, z0=1.0, z1=1.03, fy=0.6) + ([(200, 640, 880, 1260)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
