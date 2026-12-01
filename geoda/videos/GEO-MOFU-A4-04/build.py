#!/usr/bin/env python3
"""GEO-MOFU-A4-04 · Faceless / motion graphics 3D (regla 49) · ~30-34 s · CTA principal K7 '1 piedra te dura 1 año' + alterno K2 Navidad.
SIN precios de GEODA (Camilo, 1-dic): la cuenta la pone el espectador ('$ ____', '× ___', '= ?'), sin $79.990 / $6.666 / $33.330.
Narradora (M; el A4-03 fue voz de hombre) Gemini TTS gemini-3.8-flash-tts, voz Erinome, una toma (vo/narr.wav). En el K2 la voz dijo
'Queoda': se pegó el 'Geoda' bien dicho de la frase B5 (misma toma).
Escenas 3D locales (m3d_a404.js, costo US$0) + producto real: la GEODA real en la mano (k42_hand, A4-02) y el cierre K7 con la
GEODA real compuesta sobre el pedestal junto a los frascos que se tachan (endcard_anim.py); el K2 con la GEODA real con moño.
Regla 38: el HA es la frase del B1 y el HC ya dice 'haz esta cuenta' -> en esas versiones no va el B1."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a404'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
M3 = f'{G}/m3d/out404'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
CTA_K7 = f'{OUT}/tmp/cta_k7_real.mp4'   # k7bg (3D, cámara quieta) + GEODA real sobre el pedestal (endcard_anim.py)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_MOFU_A4_04', fmt='MOTION', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('La cuenta que', 'nadie hace'), line='Haz esta cuenta antes de comprar otro desodorante.',
                   sfx=[(x, f'{AU}/sfx_tap.wav', 0.3) for x in (0.1, 0.27, 0.44, 0.61, 0.78, 0.95, 1.12, 1.29)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Frasco vs. piedra:', 'haz la cuenta'), line='¿Cuánto te cuesta oler bien cada mes?',
                   sfx=[(0.75, f'{AU}/sfx_crack.wav', 0.45)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Antes de los regalos,', 'haz esta cuenta 🎁'), line='Antes de comprar los regalos de Navidad, haz esta cuenta.',
                   sfx=[(0.45, f'{AU}/sfx_glint.wav', 0.35), (0.65, f'{AU}/sfx_thud.wav', 0.35)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('1 frasco al mes', '¿o 1 piedra al año?'), line='Un desodorante al mes... ¿o una piedra al año?',
                   sfx=[(0.1 + 0.18 * i, f'{AU}/sfx_tap.wav', 0.2) for i in range(12)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Haz esta cuenta antes de comprar otro desodorante.', sfx=[(0.5, f'{AU}/sfx_chime.wav', 0.25)]),
        dict(key='B2', vo='B2', dur=vd('B2', 0.5), line='¿Cuánto pagas por tu desodorante? Pon tu número.', sfx=[(x, f'{AU}/sfx_type.wav', 0.2) for x in (1.6, 2.1)]),
        dict(key='B3', vo='B3', dur=vd('B3', 0.4), line='¿Cuántos compras al año?', sfx=[(0.1, f'{AU}/sfx_thud.wav', 0.35)]),
        dict(key='B4', vo='B4', dur=vd('B4', 0.3), line='Ese es tu gasto anual.', sfx=[(0.3, f'{AU}/sfx_error.wav', 0.2)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Ahora, GEODA: una sola piedra para todo el año.', sfx=[(0.5, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Divide su precio entre doce meses, porque una piedra dura un año.', sfx=[(3.5, f'{AU}/sfx_chime.wav', 0.3)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='Y en el paga dos, lleva tres, cada piedra te sale todavía más barata.',
             sfx=[(0.5, f'{AU}/sfx_thud.wav', 0.35), (0.9, f'{AU}/sfx_thud.wav', 0.35), (1.3, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B8', vo='B8', dur=vd('B8', 0.3), line='Compara los dos números.'),
        dict(key='B9', vo='B9', dur=vd('B9'), line='Tú haces la cuenta. Nosotros ponemos la piedra.'),
        dict(key='B10', vo='K7', dur=vd('K7', 0.8), line='Una piedra te dura un año. Haz la cuenta de cuántos frascos te ahorras.'),
    ],
    cta=dict(row='B10', delay=0.2, l1='1 PIEDRA = 1 AÑO', l2='Ahorra vs desodorante'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'MOTION_K2'
k2['body'][-1] = dict(key='B10', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B10', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    if hk in ('HA', 'HC'):   # regla 38: el hook ya dice 'haz esta cuenta'
        c['body'] = [r for r in c['body'] if r['key'] != 'B1']
    if hk == 'HA':           # sin el B1 queda en ~29,7 s: planos con acción un poco más largos (MOFU >= 30 s)
        for r in c['body']:
            r['dur'] = round(r['dur'] + {'B5': 0.2, 'B6': 0.2, 'B9': 0.2, 'B10': 0.5}.get(r['key'], 0.0), 2)
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    m = lambda n: f'{M3}/m3_a404_{n}.mp4'
    sh = {hk: [B.shot(T, f's44_{hk.lower()}_{d[hk]:.2f}', m(hk.lower()), d[hk], z0=1.0, z1=1.03) + ([],)]}
    # cajas protegidas de las escenas 3D: la GEODA 3D (piedra y etiqueta), las 3 piedras, el '÷ 12' y las barras (el subtítulo va a la zona libre)
    BOX = {'B5': [(230, 740, 850, 1530)], 'B6': [(60, 230, 1020, 520), (280, 1060, 800, 1530)], 'B7': [(0, 860, 1080, 1490)],
           'B8': [(0, 480, 1080, 1460)], 'B2': [(380, 650, 1080, 1100)], 'B4': [(560, 330, 1080, 1100)]}
    for k, n in (('B1', 'b1'), ('B2', 'b2'), ('B3', 'b3'), ('B4', 'b4'), ('B5', 'b5'), ('B6', 'b6'), ('B7', 'b7'), ('B8', 'b8')):
        if k in d: sh[k] = [B.shot(T, f's44_{n}_{d[k]:.2f}', m(n), d[k], z0=1.0, z1=1.03) + (BOX.get(k, []),)]
    sh['B9'] = [B.shot(T, f's44_b9_{d["B9"]:.2f}', f'{HF}/k42_hand_0.mp4', d['B9'], ss=0.2, z0=1.0, z1=1.04) + ([(280, 400, 860, 1700)],)]   # GEODA real en la mano
    dd = d['B10']
    if cfg['fmt'].endswith('K2'):
        sh['B10'] = [B.shot(T, f's44_b10nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B10'] = [B.shot(T, f's44_b10k7_{dd:.2f}', CTA_K7, dd, z0=1.0, z1=1.02, fy=0.7) + ([(700, 880, 990, 1480)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
