#!/usr/bin/env python3
"""GEO-MOFU-A3-05 · Faceless / motion graphics · ~33-40 s · CTA principal K6 Envío gratis a toda Colombia + alterno K2 Navidad.
Narrador en off (H, Gemini TTS gemini-3.8-flash-tts, voz Iapetus, perfil expresivo; regla 47). HD y K2 regrabados con la misma
voz y modelo (STT oía 'la alumbre' / 'reparten Navidad'); K2 = dos tomas unidas.
Todo animado en local (mg305.py): tabla comparativa que se llena fila por fila; producto = recorte REAL; empaques genéricos
'ALUMBRE' sin marca (cada fila es verdadera). Plano real: GEODA en la mano (A1-09). Cierres: mapa (A2-03) y Navidad (A2-02).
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
    id='GEO_MOFU_A3_05', fmt='MOTION', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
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
        dict(key='B3', vo='B3', dur=vd('B3'), line='Formato: el líquido viene en frasco; la piedra es sólida.', sfx=tap(0.1)),
        dict(key='B4', vo='B4', dur=vd('B4'), line='¿Se riega? El frasco puede regarse. La piedra, no.', sfx=tap(0.1) + [(1.3, f'{AU}/sfx_drip.wav', 0.35)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='¿Perfume? Depende del frasco. GEODA no lleva.', sfx=tap(0.1)),
        dict(key='B6', vo='B6', dur=vd('B6'), line='¿Cómo se usa? El spray se rocía; la piedra se moja, y se pasa.',
             sfx=tap(0.1) + [(1.5, f'{AU}/sfx_soplo.wav', 0.25), (2.7, f'{AU}/sfx_drip.wav', 0.35)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='Y la última diferencia... es la que más preguntan.', sfx=tap(0.2, 0.5, 0.8, v=0.3)),
        dict(key='B8', vo='B8', dur=vd('B8'), line='Cuánto dura: una piedra te dura un año.', head='1 piedra dura 1 año', sfx=[(2.2, f'{AU}/sfx_chime.wav', 0.3)]),
        dict(key='B9', vo='B9', dur=vd('B9'), line='Mientras tanto, cuídala: sécala, y guárdala fuera de la ducha.', sfx=[(0.9, f'{AU}/sfx_soplo.wav', 0.25)]),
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

TABLA = [(40, 505, 945, 1265)]
BOX = {'HA': [(40, 590, 1060, 1450)], 'HB': [(100, 640, 1080, 1560)], 'HC': [(240, 640, 840, 1560)], 'HD': [(90, 600, 1080, 1520)],
       'B1': [(50, 690, 1030, 1330)], 'B2': TABLA, 'B3': TABLA, 'B4': TABLA, 'B5': TABLA, 'B6': TABLA, 'B7': TABLA,
       'B8': [(40, 600, 960, 1300)], 'B9': [(60, 630, 1020, 1210)]}

def durs():
    rows = [dict(key=h, **base['hooks'][h]) for h in base['hooks']] + base['body']
    return {r['key']: r['dur'] for r in rows}

def render_mg():
    d = durs(); need = {k.lower(): d[k] for k in ['HA', 'HB', 'HC', 'HD', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9']}
    need['b3i'] = d['B3']
    todo = {k: v for k, v in need.items() if not os.path.exists(f'{TMP}/mg_305_{k}.mp4') or abs(B.dur_of(f'{TMP}/mg_305_{k}.mp4') - v) > 0.05}
    if todo:
        jf = f'{TMP}/durs.json'; json.dump(todo, open(jf, 'w'))
        subprocess.run([sys.executable, f'{AQUI}/mg305.py', 'todas', jf], check=True, cwd=AQUI)

def build_shots(cfg, hk):
    T = TMP; d = durs(); m = lambda k: f'{T}/mg_305_{k}.mp4'
    sh = {k: [B.shot(T, f's35_{k.lower()}_{d[k]:.2f}', m(k.lower()), d[k], z0=1.0, z1=1.04) + (BOX[k],)]
          for k in ['HA', 'HB', 'HC', 'HD', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9']}
    if hk == 'HA':   # sin B2: la tabla entra al empezar B3
        sh['B3'] = [B.shot(T, f's35_b3i_{d["B3"]:.2f}', m('b3i'), d['B3'], z0=1.0, z1=1.04) + (TABLA,)]
    sh['B10'] = [B.shot(T, f's35_b10_{d["B10"]:.2f}', MANO, d['B10'], ss=1.0, z0=1.0, z1=1.08, fy=0.55) + ([(240, 540, 1000, 1560)],)]
    if cfg['fmt'].endswith('K2'):
        sh['B11'] = [B.shot(T, f's35_b11nav_{cfg["body"][-1]["dur"]:.2f}', XMAS, cfg['body'][-1]['dur'], z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B11'] = [B.shot(T, f's35_b11map_{cfg["body"][-1]["dur"]:.2f}', CTA_MAPA, cfg['body'][-1]['dur'], z0=1.0, z1=1.08, fx=0.5, fy=0.6) + ([(630, 940, 910, 1580)],)]
    return sh

if __name__ == '__main__':
    render_mg()
    plan = {'HA': ha, 'HB': hb, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
