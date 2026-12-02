#!/usr/bin/env python3
"""GEO-BOFU-A4-06 · UGC con avatar IA (Valeria) · ~18-22 s · CTA principal K4 'Se agota' + alterno K2 Navidad.
Valeria (M, ~29, Bogotá) y su pareja Andrés (no habla). Voz en off (la avatar nunca habla): Gemini TTS gemini-3.8-flash-tts,
voz Laomedeia, una toma (vo/narr.wav). SIN PRECIOS (regla de Camilo): 'Paga 2, lleva 3 por $99.990' -> 'Paga dos, lleva tres.' y
'Sale a $33.330 cada piedra' -> 'Y cada piedra te dura un año.' (compliance del ángulo: decir '1 piedra dura 1 año', ninguna otra cifra).
K4 'Este lote se está yendo rápido…': el brief dice usarlo solo si el inventario de verdad está bajo -> confirmar antes de pautar.
Labios: Valeria y Andrés siempre con la boca cerrada; en el HA y la puerta Kling les puso sonrisa con dientes después de ~2,4 s y
~0,8 s -> solo se usan los tramos con boca cerrada (cámara lenta). Producto real: 3 GEODA en la mano (A1-08) y el cierre K4 con
2 GEODA reales compuestas en el estante casi vacío (endcard_anim). 3D local: botón '2 = 3' (HB, m3d_a406.js) y reutilizados:
pedestal '1 AÑO' (A4-04) y sello 14 días (A3-07).
Regla 38: HA = B1 del brief -> en HA el B1 es 'Las dejé en el baño: cada quien con la suya.'; HB ya dice 'Paga dos, lleva tres. Así
de fácil.' -> sin B2 y el B5 es 'Y listo: cada quien con la suya.'."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a406'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'                  # GEODA real con moño junto al árbol (A2-02)
CTA_K4 = f'{TMP}/cta_k4_real.mp4'                       # estante casi vacío (Kling) + 2 GEODA reales (endcard_anim)
TRES = f'{HF}/k_m_tres_0.mp4'                           # tres GEODA reales en la mano (A1-08)
PEDESTAL = f'{G}/m3d/out404/m3_a404_b5.mp4'             # GEODA 3D sube al pedestal '1 AÑO' (A4-04)
SELLO14 = f'{G}/m3d/out79/m3_a307_b4.mp4'               # sello '14 días de garantía' (A3-07)
BOTON = f'{G}/m3d/out406/m3_a406_hb.mp4'                # botón '2 = 3' (HB)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_BOFU_A4_06', fmt='UGC', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_805.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('3 piedras para', 'toda la casa'),
                   line='Pedí tres: una para mí, una para mi pareja y una de repuesto.', sfx=[(0.15, f'{AU}/sfx_glint.wav', 0.35)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Paga 2, lleva 3', '¡Así de fácil!'),
                   line='Paga dos, lleva tres. ¡Así de fácil!', sfx=[(0.17, f'{AU}/sfx_tap.wav', 0.5), (0.3, f'{AU}/sfx_glint.wav', 0.3), (0.75, f'{AU}/sfx_glint.wav', 0.3)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Regalo de Navidad:', 'resuelto 🎁'),
                   line='Ya resolví el regalo de Navidad de mi pareja y el mío.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('Me robaba', 'la piedra 😅'),
                   line='Mi pareja me robaba la piedra todos los días.', sfx=[(0.25, f'{AU}/sfx_scratch.wav', 0.3)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Pedí tres: una para mí, una para mi pareja y una de repuesto.', head='1 + 1 + repuesto',
             sfx=[(x, f'{AU}/sfx_tap.wav', 0.25) for x in (0.9, 2.0, 3.3)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Paga dos, lleva tres.', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.35)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Y cada piedra te dura un año.', sfx=[(0.4, f'{AU}/sfx_glint.wav', 0.3)]),
        dict(key='B4', vo='B4A', dur=vd('B4A'), line='Pagas al recibir,'),
        dict(key='B4b', vo='B4B', dur=vd('B4B'), line='y tienes catorce días de garantía.', sub_y=500, sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.4)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Así de fácil.'),
        dict(key='B6', vo='K4', dur=vd('K4', 0.5), line='Este lote se está yendo rápido. Asegura la tuya antes de que se agote.',
             sfx=[(0.2, f'{AU}/sfx_clock.wav', 0.2)]),
    ],
    cta=dict(row='B6', delay=0.2, l1='ÚLTIMAS UNIDADES DEL LOTE', l2='Asegura la tuya'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'UGC_K2'
k2['body'][-1] = dict(key='B6', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B6', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    if hk == 'HA':   # regla 38: el hook es la frase del B1
        c['body'][0] = dict(key='B1', vo='B1A', dur=vd('B1A'), line='Las dejé en el baño: cada quien con la suya.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.25) for x in (0.4, 1.0)])
    if hk == 'HB':   # regla 38: el hook ya dice 'Paga dos, lleva tres. Así de fácil.'
        c['body'] = [r for r in c['body'] if r['key'] != 'B2']
        for r in c['body']:
            if r['key'] == 'B5':
                r.update(vo='B5H', dur=vd('B5H'), line='Y listo: cada quien con la suya.')
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    k = lambda n: f'{HF}/k46_{n}_0.mp4'
    sp = {
        # HA: las tres GEODA saltan de la caja; solo 0-2,4 s (después Kling le pone risa con dientes) en cámara lenta
        #     (k46_ha2: espacio arriba para el título; boca cerrada solo hasta 1,6 s) + corte a un plano más cerrado (k46_ha, la atrapa)
        'HA': lambda: [B.shot(T, 's46_ha_a', k('ha2'), 3.0, ss=0.0, speed=0.54, z0=1.0, z1=1.05, fy=0.6),
                       B.shot(T, f's46_ha_b_{d["HA"]:.2f}', k('ha'), d['HA'] - 3.0, ss=2.4 - (d['HA'] - 3.0) * 0.95, speed=0.95, z0=1.0, z1=1.04, fy=0.55)],
        'HB': lambda: [B.shot(T, f's46_hb_{d["HB"]:.2f}', BOTON, d['HB'], ss=0.0, z0=1.0, z1=1.02) + ([(0, 700, 1080, 1650)],)],
        'HC': lambda: [B.shot(T, f's46_hc_{d["HC"]:.2f}', k('hc2'), d['HC'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'HD': lambda: [B.shot(T, f's46_hd_{d["HD"]:.2f}', k('hd2'), d['HD'], ss=0.2, z0=1.0, z1=1.05, fy=0.6)],
        'B1': lambda: [B.shot(T, f's46_b1_{d["B1"]:.2f}', k('b1'), d['B1'], ss=0.0, speed=min(1.0, 4.9 / d['B1']), z0=1.02, z1=1.08, fy=0.6)
                       + ([(174, 62, 746, 722), (300, 1150, 1050, 1650)],)],   # cara + las 3 GEODA en el mesón
        'B2': lambda: [B.shot(T, f's46_b2_{d["B2"]:.2f}', TRES, d['B2'], ss=0.2, z0=1.0, z1=1.1, fy=0.6) + ([(30, 560, 1050, 1500)],)],
        'B3': lambda: [B.shot(T, f's46_b3_{d["B3"]:.2f}', PEDESTAL, d['B3'], ss=0.3, z0=1.0, z1=1.03) + ([(200, 800, 880, 1650)],)],
        # B4: Valeria recibe la caja (0-0,75 s, boca cerrada, cámara lenta) · B4b: sello 14 días de garantía
        'B4': lambda: [B.shot(T, f's46_b4a_{d["B4"]:.2f}', k('b4'), d['B4'], ss=0.0, speed=round(0.75 / d['B4'], 3), z0=1.0, z1=1.05, fy=0.5)],
        'B4b': lambda: [B.shot(T, f's46_b4b_{d["B4b"]:.2f}', SELLO14, d['B4b'], ss=0.0, z0=1.0, z1=1.03) + ([(80, 640, 1000, 1500)],)],
        'B5': lambda: [B.shot(T, f's46_b5_{d["B5"]:.2f}', k('b5'), d['B5'], ss=0.15, z0=1.0, z1=1.05, fy=0.6)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B6']
    if cfg['fmt'].endswith('K2'):
        sh['B6'] = [B.shot(T, f's46_b6nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B6'] = [B.shot(T, f's46_b6k4_{dd:.2f}', CTA_K4, dd, z0=1.0, z1=1.03, fy=0.6) + ([(300, 860, 690, 1250)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
