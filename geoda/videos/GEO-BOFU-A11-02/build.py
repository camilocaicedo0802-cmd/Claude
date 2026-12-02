#!/usr/bin/env python3
"""GEO-BOFU-A11-02 · UGC con avatar IA (familia) · ~20-24 s · v3 · cierre 'Paga 3 lleva 5' + alterno Navidad (1-24 dic).
v3 (Camilo, 2-dic): SIN MOTION GRAPHICS (regla 53). Los insertos 3D se cambiaron por escenas reales: cinco GEODA con nombre en el
lavamanos (hook A y B1), la caja del combo en la mesa (B2 y B4b), la GEODA real a contraluz (B3) y el papá con cinco regalos
bajo el árbol (hook D).
v2 (Camilo, 2-dic): UNA SOLA OFERTA en todo el video. El cierre ya no dice 'paga 2 y lleva 3' (K8/K2 del brief) sino 'paga 3,
lleva 5', igual que el cuerpo, con cinco GEODA reales en pantalla; y el sello de 14 días va en blanco sobre aguamarina.
SIN PRECIOS (Camilo, 2-dic): la fila '$139.990: menos de $28.000 por piedra' va como 'Y cada piedra te dura un año'.
Menores siempre vestidos, sin planos del cuerpo. Sin rótulo IA.
Voz en off: Julián, papá (H), Gemini TTS gemini-3.1-flash-tts-preview (la cuota diaria del 3.8 se agotó: respaldo de la regla 47,
todo el video con el mismo modelo), voz Sadachbia, una sola toma con ritmo pausado.
Nadie habla a cámara: labios cerrados en todos los tramos usados (regla 45).
El brief repite el hook A en el primer plano (HA = B1): en HA no va B1 (regla 38). En HD tampoco va B1 (el hook ya muestra
las cinco piedras; con B1 el video pasaba de 24 s).
Planos: todo en video con aspecto real (Kling 3.0 Turbo: familia, cinco GEODA con nombre, caja del combo, puerta, 'nadie comparte',
regalos bajo el árbol, hook C) + producto real (GEODA a contraluz, k_a9_b2 del A1-09). m3d_a112.js queda solo como historia (v1-v2).
Cierres con producto REAL: cinco GEODA en el baño / cinco GEODA con moño junto al árbol."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/geo_bofu_a11_02'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, VO = f'{G}/hf', f'{G}/audio', f'{AQUI}/vo'
HBS = f'{TMP}/hb_slow.mp4'                     # k12_hb 0-2,72 s a 0,75x con interpolación (después sonríen con dientes); ver NOTAS.md
K8 = f'{TMP}/k8_ec5.mp4'                       # baño animado del kit + 5 GEODA reales (endcard_anim.py ... tubo); ver NOTAS.md
CAJA_B4B = 4.0                                 # k13_caja: desde aquí las manos de la familia sacan cada una su GEODA (ver NOTAS.md)
XMAS = f'{TMP}/xmas_ec5_bow.mp4'               # sala con árbol (k_p_xmas del A2-02) + 5 GEODA reales + 5 moños

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

TH = lambda *ts: [(x, f'{AU}/sfx_thud.wav', 0.35) for x in ts]
base = dict(
    id='GEO_BOFU_A11_02', fmt='UGC', version=3, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.08,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, hook_maxw=760, text=('Una piedra para cada uno', 'en la casa'),
                   line='Una piedra para cada uno en la casa.', sfx=TH(0.34, 0.5, 0.66, 0.86, 1.02)),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, hook_maxw=760, hook_slots=[400], text=('Combo familiar:', 'paga 3, lleva 5'),
                   line='Paga tres, lleva cinco para toda la familia.', sfx=[(0.05, f'{AU}/sfx_1490.mp3', 0.3)]),
        # hooks nuevos para el CTA alterno (Navidad): escenas distintas al cuerpo y a los otros hooks (regla 42)
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, hook_maxw=760, text=('En mi casa todos', 'usaban mi desodorante 😬'),
                   line='En mi casa, todos usaban mi desodorante.', sfx=[(0.3, f'{AU}/sfx_tap.wav', 0.35), (0.6, f'{AU}/sfx_tap.wav', 0.35)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, hook_maxw=760, text=('5 regalos de Navidad', 'en un solo pedido 🎁'),
                   line='Cinco regalos de Navidad, resueltos con un solo pedido.',
                   sfx=[(0.2, f'{AU}/sfx_chime.wav', 0.25)] + [(0.55 + 0.25 * i, f'{AU}/sfx_tap.wav', 0.3) for i in range(5)]),
    },
    body=[
        dict(key='B1', vo='HA', dur=vd('HA'), line='Una piedra para cada uno en la casa.', sfx=[(0.2 + 0.22 * i, f'{AU}/sfx_tap.wav', 0.25) for i in range(5)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Combo familiar: paga tres, lleva cinco.', sfx=TH(2.1, 2.24), sub_y=600),   # v3: subtítulo arriba (caja con las GEODA abajo)
        dict(key='B3', vo='B3', dur=vd('B3'), line='Y cada piedra te dura un año.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.35)]),
        # B4 va en dos filas (misma frase, cortada en su pausa): la entrega en la puerta | el sello de 14 días
        dict(key='B4', vo='B4a', dur=vd('B4a'), line='Pagas cuando te llegue,'),
        dict(key='B4b', vo='B4b', dur=vd('B4b'), line='y tienes catorce días de garantía.', sfx=[(0.45, f'{AU}/sfx_tap.wav', 0.3)], sub_y=600),   # v3: sin tapar la GEODA que sacan de la caja
        dict(key='B5', vo='B5', dur=vd('B5'), line='Nadie tiene que compartir.', sub_y=1190, sub_cx=620),   # subtítulo a la derecha: no tapa a la hermana
        dict(key='B6', vo='K8', dur=vd('K8', 0.5), line='Paga tres y lleva cinco: una para ti y cuatro para tu familia. Pídelo hoy.',
             sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.25)]),
    ],
    cta=dict(row='B6', delay=0.2, l1='PAGA 3 LLEVA 5', l2='Para toda la familia'),
)
ha = copy.deepcopy(base); ha['body'] = [r for r in ha['body'] if r['key'] != 'B1']      # regla 38: la frase va solo en el hook
k2 = copy.deepcopy(base); k2['fmt'] = 'UGC_K2'
k2['body'][-1] = dict(key='B6', vo='K2', dur=vd('K2', 0.3), line='Regala algo que sí se usa todos los días: GEODA. Paga tres, lleva cinco, y reparte en Navidad.',
                      sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.25)])
k2['cta'] = dict(row='B6', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 3 lleva 5')
hd = copy.deepcopy(k2); hd['body'] = [r for r in hd['body'] if r['key'] != 'B1']         # el hook D ya muestra las cinco piedras

def build_shots(cfg, hk):
    T_ = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    d.setdefault('B1', vd('HA'))
    FILA = [(0, 900, 1080, 1420)]               # cinco GEODA con su nombre en cinta (k13_fila): ningún texto encima
    CAJA = [(140, 960, 940, 1560)]              # caja abierta con las cinco GEODA (k13_caja)
    sh = {
        'HA': [B.shot(T_, f's13_ha_{d["HA"]:.2f}', k('k13_fila'), d['HA'], ss=0.0, z0=1.0, z1=1.08, fy=0.7) + (FILA,)],   # zoom: el clip se mueve poco (3,8)
        # familia: acercado anclado arriba para bajar las cabezas y dejar el título sobre la pared
        'HB': [B.shot(T_, f's12_hb_{d["HB"]:.2f}', HBS, d['HB'], speed=0.99, z0=1.08, z1=1.12, fx=0.5, fy=0.0) + ([(0, 565, 1080, 1750)],)],
        'HC': [B.shot(T_, f's12_hc_{d["HC"]:.2f}', k('k12_hc'), d['HC'], ss=0.3, z0=1.0, z1=1.03, fy=0.0) + ([(220, 620, 1010, 1360)],)],
        'HD': [B.shot(T_, f's13_hd_{d["HD"]:.2f}', k('k13_hd'), d['HD'], ss=0.2, z0=1.0, z1=1.03, fy=0.0)
               + ([(360, 540, 780, 900), (700, 1000, 1080, 1700)],)],
        'B1': [B.shot(T_, f's13_b1_{d["B1"]:.2f}', k('k13_fila'), d['B1'], ss=1.6, z0=1.04, z1=1.08, fy=0.7) + (FILA,)],
        'B2': [B.shot(T_, f's13_b2_{d["B2"]:.2f}', k('k13_caja'), d['B2'], ss=0.0, z0=1.0, z1=1.05, fy=0.7) + (CAJA,)],
        'B3': [B.shot(T_, f's13_b3_{d["B3"]:.2f}', k('k_a9_b2'), d['B3'], ss=2.3, z0=1.02, z1=1.08, fy=0.0) + ([(240, 545, 1000, 1700)],)],
        'B4': [B.shot(T_, f's12_b4a_{d["B4"]:.2f}', k('k12_b4'), d['B4'], ss=0.2, z0=1.22, z1=1.26, fy=1.0) + ([(290, 490, 740, 1075)],)],
        'B4b': [B.shot(T_, f's13_b4b_{d["B4b"]:.2f}', k('k13_caja'), d['B4b'], ss=CAJA_B4B, z0=1.03, z1=1.08, fy=0.7) + (CAJA,)],
        'B5': [B.shot(T_, f's12_b5_{d["B5"]:.2f}', k('k12_b5'), d['B5'], ss=0.0, z0=1.0, z1=1.04, fy=0.3)
               + ([(460, 540, 840, 990), (540, 980, 780, 1120), (0, 800, 250, 1650)],)],
    }
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B6'] = [B.shot(T_, f's12_b6nav5_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.04, fx=0.5, fy=0.75) + ([(20, 1180, 1060, 1630)],)]
    else:
        sh['B6'] = [B.shot(T_, f's12_b6k8x5_{dd:.2f}', K8, dd, z0=1.0, z1=1.04, fx=0.5, fy=0.75) + ([(20, 1180, 1060, 1630)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': ha, 'HB': base, 'HC': k2, 'HD': hd}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
