#!/usr/bin/env python3
"""GEO-TOFU-A6-01 · UGC con avatar IA (Valeria) · ~34-38 s · CTA principal K5 Paga contraentrega + alterno K2 Navidad (1-24 dic;
Black Friday ya terminó). Sin precios, sin rótulo IA, SIN MOTION GRAPHICS (regla 53).
Compliance A6: 'transición' / 'adaptación'; nunca 'detox', 'saca toxinas' ni 'desintoxica'; 'no te quita el sudor'.
Voz en off: Valeria (M), Gemini TTS gemini-3.1-flash-tts-preview (cuota del 3.8 agotada: respaldo de la regla 47, todo el video
con el mismo modelo), voz Achernar. K5 y K2 regrabados con el mismo modelo y voz ('Geóda' sonaba 'Giuda'); K2 = 'Se llama Geoda'
de esa toma + el resto de su frase. Valeria nunca habla a cámara: labios cerrados en los tramos usados (regla 45).
Planos: Kling (Valeria: se huele el hombro, tacha un antitranspirante genérico, camiseta con rayas, se abanica, calendario,
calle, fiesta de Navidad, bota el frasco; entrega en la puerta vista de espaldas) + producto real: GEODA a contraluz (k_a9_b2),
grifo y pasada por el brazo (kit), GEODA real sobre un calendario (endcard_anim) y cierres reales (baño / Navidad).
Los planos de más de ~3 s se parten con un acercamiento brusco (corte de zoom) para mantener el ritmo."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/geo_tofu_a6_01'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'
HAT = f'{TMP}/ha_tail.mp4'          # k61_ha 2,5-5,04 s a 0,75x con interpolación (cara de sorpresa, labios cerrados)
B7R = f'{TMP}/b7_real.mp4'          # k61_b7bg en ida y vuelta + GEODA real sobre el calendario (endcard_anim.py ... 6 560 1560 500 tubo)
XMAS = f'{G}/geo_tofu_a11_01/tmp/xmas_ec_bow.mp4'   # GEODA real con moño junto al árbol (A2-02 / A11-01)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A6_01', fmt='UGC', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_805.mp3', music_vol=0.08,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, hook_maxw=840, text=('Dejar el antitranspirante:', 'la semana 1 es rara 😬'),
                   line='Si dejas el antitranspirante, la primera semana pasa algo raro.', sfx=[(0.05, f'{AU}/sfx_1490.mp3', 0.3)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, hook_maxw=840, text=('Lo que nadie te dice de', 'dejar el antitranspirante'),
                   line='Esto es lo que nadie te dice de dejar el antitranspirante.', sfx=[(0.9, f'{AU}/sfx_scratch.wav', 0.35), (1.6, f'{AU}/sfx_scratch.wav', 0.35)]),
        # hooks nuevos para el CTA alterno (Navidad): escenas distintas al cuerpo y a los otros hooks (regla 42)
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, hook_maxw=840, text=('Dejé el antitranspirante', 'en diciembre 😬'),
                   line='Dejé el antitranspirante en diciembre, con todas las fiestas encima.', sfx=[(0.1, f'{AU}/sfx_chime.wav', 0.25)]),
        # HD v2 (3-dic): frase pedida por Camilo; la voz v1 queda en vo/v1/HD_t.wav
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, hook_maxw=840, text=('Pensé que dejarlo', 'no iba a ser fácil'),
                   line='Pensé que dejar el antitranspirante no iba a ser fácil.', sfx=[(0.6, f'{AU}/sfx_thud.wav', 0.35)]),
    },
    body=[
        dict(key='B1a', vo='B1a', dur=vd('B1a'), line='Yo quería dejar el antitranspirante:'),
        dict(key='B1b', vo='B1b', dur=vd('B1b'), line='rayas en la ropa y perfume fuerte.'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='La primera semana fue rara. Sentía que sudaba distinto.'),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Es normal: es una semana de adaptación.', sfx=[(0.3, f'{AU}/sfx_scratch.wav', 0.3)]),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Y para la segunda semana, ya me sentía normal.', icon='✅'),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Lo que usé en el cambio fue una piedra mineral, sin perfume.', sfx=[(0.4, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Se moja la piedra, y se pasa por la axila limpia, todos los días.', sfx=[(0.05, f'{AU}/sfx_drip.wav', 0.4)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='No te quita el sudor; ayuda con el olor. Dale catorce días.'),
        dict(key='B8', vo='K5', dur=vd('K5', 0.5), line='Se llama GEODA, y no pagas nada ahora: la pagas cuando te llegue a la casa.'),
    ],
    cta=dict(row='B8', delay=0.2, l1='PAGA CONTRAENTREGA', l2='Pagas cuando te llegue'),
)
ha = copy.deepcopy(base)   # hook A: 'Nadie te lo cuenta.' va en su propia fila, con subtítulo (el título del hook ya se fue)
ha['body'] = [dict(key='HAn', vo='HAn', dur=vd('HAn'), line='Nadie te lo cuenta.')] + ha['body']
k2 = copy.deepcopy(base); k2['fmt'] = 'UGC_K2'
k2['body'][-1] = dict(key='B8', vo='K2', dur=vd('K2', 0.3), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.',
                      sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.25)])
k2['cta'] = dict(row='B8', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def build_shots(cfg, hk):
    T_ = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    d.setdefault('HAn', vd('HAn'))
    FACE_W = (300, 560, 800, 1130)       # cara (con pelo) en los planos medios de Valeria
    a1 = 2.5
    sh = {
        'HA': [B.shot(T_, 's61_ha_a', k('k61_ha'), a1, ss=0.0, z0=1.0, z1=1.04, fy=0.4) + ([(330, 600, 760, 1150)],),
               B.shot(T_, f's61_ha_b_{d["HA"]:.2f}', HAT, d['HA'] - a1, ss=0.0, z0=1.25, z1=1.3, fy=0.3) + ([(250, 560, 900, 1350)],)],
        'HAn': [B.shot(T_, f's61_han_{d["HAn"]:.2f}', HAT, d['HAn'], ss=min(d['HA'] - a1, 3.25 - d['HAn']), z0=1.3, z1=1.34, fy=0.3) + ([(250, 560, 900, 1350)],)],
        'HB': [B.shot(T_, f's61_hb_{d["HB"]:.2f}', k('k61_hb'), d['HB'], ss=1.1, z0=1.0, z1=1.05, fy=0.6) + ([(200, 680, 1000, 1700)],)],
        'HC': [B.shot(T_, 's61_hc_a', k('k61_hc'), 2.3, ss=0.0, z0=1.0, z1=1.03, fy=0.3) + ([FACE_W],),
               B.shot(T_, f's61_hc_b_{d["HC"]:.2f}', k('k61_hc'), d['HC'] - 2.3, ss=2.3, z0=1.22, z1=1.26, fy=0.35) + ([(220, 520, 860, 1300)],)],
        'HD': [B.shot(T_, 's61_hd_a', k('k61_hd'), 2.4, ss=0.0, z0=1.0, z1=1.03, fy=0.3) + ([(280, 560, 800, 1120), (560, 900, 900, 1500)],),
               B.shot(T_, f's61_hd_b_{d["HD"]:.2f}', k('k61_hd'), d['HD'] - 2.4, ss=2.4, z0=1.2, z1=1.24, fy=0.3) + ([(220, 520, 860, 1250)],)],
        'B1a': [B.shot(T_, f's61_b1a_{d["B1a"]:.2f}', k('k61_b1'), d['B1a'], ss=0.0, z0=1.0, z1=1.04, fy=0.35) + ([(320, 620, 780, 1150), (620, 800, 1080, 1700)],)],
        # camiseta: encuadre cerrado abajo a la izquierda (desde 1,5 s asoma un pedazo de cara arriba a la derecha)
        'B1b': [B.shot(T_, f's61_b1b_{d["B1b"]:.2f}', k('k61_b1b'), d['B1b'], ss=0.0, z0=1.4, z1=1.45, fx=0.0, fy=1.0)],
        'B2': [B.shot(T_, 's61_b2_a', k('k61_b2'), 1.8, ss=0.3, z0=1.0, z1=1.03, fy=0.35) + ([FACE_W],),
               B.shot(T_, f's61_b2_b_{d["B2"]:.2f}', k('k61_b2'), d['B2'] - 1.8, ss=2.1, z0=1.22, z1=1.26, fy=0.4) + ([(220, 560, 880, 1350)],)],
        'B3': [B.shot(T_, f's61_b3_{d["B3"]:.2f}', k('k61_b3'), d['B3'], ss=1.2, z0=1.0, z1=1.06, fy=0.6) + ([(80, 1000, 1080, 1900)],)],
        'B4': [B.shot(T_, f's61_b4_{d["B4"]:.2f}', k('k61_b4'), d['B4'], ss=0.4, z0=1.0, z1=1.05, fy=0.4) + ([(240, 560, 820, 1180)],)],
        'B5': [B.shot(T_, f's61_b5_{d["B5"]:.2f}', k('k_a9_b2'), d['B5'], ss=0.8, z0=1.0, z1=1.08, fy=0.0) + ([(240, 545, 1000, 1700)],)],
        'B6': [B.shot(T_, 's61_b6a', f'{KIT}/broll/k_grifo_m_0.mp4', 1.9, ss=0.3, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],),
               B.shot(T_, f's61_b6b_{d["B6"]:.2f}', f'{KIT}/broll/k_brazo_seco_flip_0.mp4', d['B6'] - 1.9, ss=0.0, z0=1.0, z1=1.05) + ([(0, 380, 1080, 1300)],)],
        'B7': [B.shot(T_, f's61_b7_{d["B7"]:.2f}', B7R, d['B7'], ss=0.5, z0=1.0, z1=1.08, fx=0.45, fy=0.75) + ([(340, 960, 680, 1620)],)],
    }
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B8'] = [B.shot(T_, f's61_b8nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        c1 = 2.2   # entrega en la puerta (de espaldas: no se ve ninguna cara) y GEODA real en el baño
        sh['B8'] = [B.shot(T_, 's61_b8a', k('k61_cta3'), c1, ss=0.8, z0=1.0, z1=1.04, fy=0.6) + ([(80, 640, 1080, 1700)],),
                    B.shot(T_, f's61_b8b_{dd:.2f}', f'{KIT}/producto/endcard_bano_anim.mp4', dd - c1, ss=0.5, z0=1.0, z1=1.08, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    return sh

if __name__ == '__main__':
    hd = copy.deepcopy(k2); hd['version'] = 2   # Hook D v2: nueva frase y título (la v1 de la voz queda en vo/v1/)
    plan = {'HA': ha, 'HB': base, 'HC': k2, 'HD': hd}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
