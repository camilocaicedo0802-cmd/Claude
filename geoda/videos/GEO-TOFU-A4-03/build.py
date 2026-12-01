#!/usr/bin/env python3
"""GEO-TOFU-A4-03 · Claymation (stop-motion IA) · ~21-25 s · CTA principal K7 '1 piedra te dura 1 año' + alterno K2 Navidad.
Narrador (H) Gemini TTS, voz Umbriel, una toma (A4-02 fue voz de mujer: regla 12). Mismo set de plastilina del A3-02
(cl_ref: baño verde menta, frasco rosado genérico con carita, piedra blanca con ojos y SIN boca). Costo optimizado (regla 47):
se reutilizan las tomas pagadas del A3-02 (frasco nuevo / se vacía y llora, salta a la caneca, caneca rebosada, calendario que
vuela) y solo se generaron los 4 hooks, la piedra con gorrito de Navidad y el fondo del cierre. Producto real: GEODA cae en la
cama (A3-01) y el cierre K7 con la GEODA real compuesta cuadro a cuadro junto a los frascos de plastilina tachados.
Regla 38 (nada se repite): el HA dice 'Enero... febrero... marzo...', así que en esa versión se quitan 'Enero.' y 'Febrero.' y
'Marzo... abril...' pasa a 'Abril...' (frase grabada aparte en la misma toma); los demás planos se alargan un poco.
Versiones: HA y HB (hooks del brief) con K7; HC (carrera de un año) y HD (la piedra en la punta del árbol) con K2."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a403'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'          # GEODA real con moño junto al árbol (A2-02)
REBOTE = f'{G}/a301/tmp/m31_rebote.mp4'          # GEODA real (recorte) cae en la cama (A3-01); desde 0,3 s (ya bajo el subtítulo fijo arriba)
CTA_K7 = f'{OUT}/tmp/cta_k7_real.mp4'            # frascos de plastilina tachados + GEODA real compuesta (endcard_anim.py)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A4_03', fmt='CLAY', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Enero, febrero, marzo...', 'y sigue ahí'),
                   line='Enero... febrero... marzo...', sfx=[(0.1, f'{AU}/sfx_soplo.wav', 0.35), (1.0, f'{AU}/sfx_soplo.wav', 0.3)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('¿Cuántos frascos botas', 'en un año?'),
                   line='¿Cuántos frascos de desodorante botas en un año?', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.3)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Carrera de 1 año:', 'frasco vs. piedra'),
                   line='Una carrera de un año: el frasco contra la piedra.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.25) for x in (0.2, 0.5, 0.8, 1.1)] + [(2.0, f'{AU}/sfx_thud.wav', 0.4)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('Un regalo que dura hasta', 'la próxima Navidad 🎁'),
                   line='Un regalo que dura de esta Navidad... hasta la próxima.', sfx=[(0.4, f'{AU}/sfx_glint.wav', 0.35)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Enero.', sfx=[(0.1, f'{AU}/sfx_glint.wav', 0.3)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Febrero.', sfx=[(0.8, f'{AU}/sfx_thud.wav', 0.4)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Marzo, abril', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.35), (0.7, f'{AU}/sfx_thud.wav', 0.35)]),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Y la piedra, casi igual.', icon='🪨'),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Julio, agosto, septiembre', sfx=[(0.4, f'{AU}/sfx_soplo.wav', 0.3)]),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Diciembre. Y sigue ahí.', sfx=[(0.2, f'{AU}/sfx_chime.wav', 0.3)]),
        dict(key='B7', vo='B7', dur=vd('B7', 0.2), line='Una piedra dura un año.', sub_y=300, sfx=[(0.1, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B8', vo='K7', dur=vd('K7', 0.6), line='Se llama GEODA: una piedra te dura un año. Toca el link, y haz la cuenta.'),
    ],
    cta=dict(row='B8', delay=0.2, l1='1 PIEDRA = 1 AÑO', l2='Ahorra vs desodorante'),
)
# HA: el hook ya dice 'enero, febrero, marzo' (regla 38) -> sin B1/B2, 'Abril...' en vez de B3 y planos un poco más largos
ha = copy.deepcopy(base)
ha['body'] = [dict(key='B3', vo='B3A', dur=vd('B3A', 0.25), line='Abril', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.35)])] + \
             [dict(r, dur=round(r['dur'] + (0.8 if r['key'] == 'B8' else 0.25), 2)) for r in base['body'][3:]]
k2 = copy.deepcopy(base); k2['fmt'] = 'CLAY_K2'
k2['body'][-1] = dict(key='B8', vo='K2', dur=vd('K2', 0.5), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.')
k2['cta'] = dict(row='B8', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def build_shots(cfg, hk):
    T = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    clay = dict(stopmo=True)
    sp = {
        # HA: hojas del calendario contra la cámara ('Enero…') y el frasco que salta a la caneca ('…febrero… marzo…'), sin tramos quietos
        'HA': lambda: [B.shot(T, 's43_ha_a', k('k43_ha'), 2.5, ss=0.0, z0=1.0, z1=1.06, **clay) + ([(380, 780, 720, 1100)],),
                       B.shot(T, f's43_ha_b_{d["HA"]:.2f}', k('k_cl_b3'), d['HA'] - 2.5, ss=1.1, z0=1.0, z1=1.06, **clay) + ([(180, 720, 820, 1500)],)],
        'HB': lambda: [B.shot(T, f's43_hb_{d["HB"]:.2f}', k('k43_hb'), d['HB'], ss=0.2, z0=1.0, z1=1.12, **clay) + ([(150, 720, 930, 1220)],)],
        'HC': lambda: [B.shot(T, f's43_hc_{d["HC"]:.2f}', k('k43_hc'), d['HC'], ss=0.0, z0=1.0, z1=1.06, **clay) + ([(0, 880, 1080, 1520)],)],
        'HD': lambda: [B.shot(T, f's43_hd_{d["HD"]:.2f}', k('k43_hd'), d['HD'], ss=0.3, z0=1.0, z1=1.16, fy=0.45, **clay) + ([(300, 600, 820, 1650)],)],
        'B1': lambda: [B.shot(T, f's43_b1_{d["B1"]:.2f}', k('k_cl_b12'), d['B1'], ss=0.0, z0=1.0, z1=1.08, **clay) + ([(180, 720, 820, 1180)],)],
        'B2': lambda: [B.shot(T, f's43_b2_{d["B2"]:.2f}', k('k_cl_b3'), d['B2'], ss=1.1, z0=1.0, z1=1.06, **clay) + ([(180, 720, 820, 1500)],)],
        'B3': lambda: [B.shot(T, f's43_b3_{d["B3"]:.2f}', k('k_cl_ha'), d['B3'], ss=0.9, z0=1.0, z1=1.1, **clay) + ([(350, 560, 760, 900), (100, 900, 900, 1500)],)],
        'B4': lambda: [B.shot(T, f's43_b4_{d["B4"]:.2f}', k('k_cl_b12'), d['B4'], ss=3.0, z0=1.04, z1=1.2, fx=0.62, fy=0.45, **clay) + ([(180, 700, 900, 1220)],)],
        'B5': lambda: [B.shot(T, f's43_b5_{d["B5"]:.2f}', k('k_cl_b56'), d['B5'], ss=max(0.0, 4.6 - d['B5']), z0=1.0, z1=1.1, **clay) + ([(400, 560, 900, 1200)],)],
        'B6': lambda: [B.shot(T, f's43_b6_{d["B6"]:.2f}', k('k43_b6'), d['B6'], ss=0.2, z0=1.0, z1=1.16, fy=0.5, **clay) + ([(230, 660, 870, 1180)],)],
        'B7': lambda: [B.shot(T, f's43_b7_{d["B7"]:.2f}', REBOTE, d['B7'], ss=0.3, z0=1.0, z1=1.04) + ([(300, 760, 780, 1460)],)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B8']
    if cfg['fmt'].endswith('K2'):
        sh['B8'] = [B.shot(T, f's43_b8nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B8'] = [B.shot(T, f's43_b8k7_{dd:.2f}', CTA_K7, dd, z0=1.0, z1=1.03, fy=0.66) + ([(653, 732, 888, 1292), (60, 980, 640, 1320)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': ha, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]
        if hk == 'HB':   # el HB quedaba en 20,9 s (mínimo TOFU 21 s): cierre 0,35 s más largo
            cfg = copy.deepcopy(cfg); cfg['body'][-1]['dur'] = round(cfg['body'][-1]['dur'] + 0.35, 2)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
