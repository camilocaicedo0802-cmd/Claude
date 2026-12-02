#!/usr/bin/env python3
"""GEO-TOFU-A8-01 · UGC con avatar IA (storytime) · ~33-38 s · CTA principal K7 '1 piedra te dura 1 año' + alterno K2 Navidad.
Avatar nueva Carolina (M, ~30, Bogotá; saco mostaza), voz en off (nunca habla a cámara): Gemini TTS gemini-3.8-flash-tts, voz
Achernar, una toma (vo/narr.wav). Guion del brief tal cual (sin precios). Kling 3.0 desde imágenes con el 40 % de arriba libre
(títulos lejos de las caras), labios cerrados. Producto real: grifo (kit), GEODA en la mano junto a la ventana (A1-09) y cierre K7
con la GEODA real compuesta junto a una fila de frascos genéricos tachados (endcard_anim + X rojas); K2 con la GEODA real con moño.
Regla 38: HA ('A las once ya olía') ~ B2 ('a media mañana ya sentía olor') -> sin B2 en HA; HB ('daba el abrazo de lado') ~ B3 ->
sin B3 en HB; HC ('Mi tía me regaló una piedra') -> el B5 es solo 'Yo pensé: eso es puro cuento.'."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'kit')
OUT = f'{G}/a801'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
CTA_K7 = f'{TMP}/cta_k7_real.mp4'
k = lambda n: f'{HF}/k81_{n}_0.mp4'

def vd(key, extra=0.0):
    return round(B.dur_of(f'{VO}/{key}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A8_01', fmt='UGC', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.08,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('A las 11 de la mañana', 'yo ya olía 😳'),
                   line='A las once de la mañana yo ya olía. Todos los días.', sfx=[(0.1, f'{AU}/sfx_alarma.wav', 0.25)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Hace años daba', 'el abrazo de lado'),
                   line='Hace años yo daba el abrazo de lado. Te cuento por qué.', sfx=[(0.4, f'{AU}/sfx_scratch.wav', 0.3)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Mi tía me regaló', 'una piedra 🎁'),
                   line='Mi tía me regaló una piedra, y yo pensé que era un chiste.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿La piedra funciona?', 'Yo tampoco lo creía'),
                   line='¿La piedra de alumbre funciona? Yo tampoco lo creía.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Te cuento algo que me daba mucha pena.'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Hace años, a media mañana yo ya sentía olor.'),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Daba los abrazos de lado. Siempre.'),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Probé de todo: frascos, barras, sprays.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.25) for x in (1.2, 1.9, 2.6)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Mi tía me dijo: usa la piedra. Yo pensé: eso es cuento.'),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Pero el problema era cómo la usaba.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.25)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='La usaba seca. Se moja la piedra, no la axila.', sfx=[(1.1, f'{AU}/sfx_drip.wav', 0.3)]),
        dict(key='B8', vo='B8', dur=vd('B8'), line='Y todos los días, sin saltarme ninguno.', sfx=[(0.5, f'{AU}/sfx_scratch.wav', 0.2)]),
        dict(key='B9', vo='B9', dur=vd('B9'), line='Hoy doy el abrazo completo.'),
        dict(key='B10', vo='B10', dur=vd('B10', 0.1), line='Esta es la piedra.', sfx=[(0.2, f'{AU}/sfx_glint.wav', 0.3)]),
        dict(key='B11', vo='K7', dur=vd('K7', 0.5), line='Se llama GEODA: una piedra te dura un año. Toca el link, y haz la cuenta.',
             sfx=[(0.35 + 0.25 * i, f'{AU}/sfx_tap.wav', 0.3) for i in range(4)]),
    ],
    cta=dict(row='B11', delay=0.2, l1='1 PIEDRA = 1 AÑO', l2='Ahorra vs desodorante'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'UGC_K2'
k2['body'][-1] = dict(key='B11', vo='K2', dur=vd('K2', 0.5), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.')
k2['cta'] = dict(row='B11', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    drop = {'HA': 'B2', 'HB': 'B3'}.get(hk)
    if drop:
        c['body'] = [r for r in c['body'] if r['key'] != drop]
    if hk == 'HC':
        for r in c['body']:
            if r['key'] == 'B5':
                r.update(vo='B5C', dur=vd('B5C'), line='Yo pensé: eso es puro cuento.')
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    b5 = next(r for r in cfg['body'] if r['key'] == 'B5')
    sp = {
        'HA': lambda: [B.shot(T, f's81_ha_{d["HA"]:.2f}', k('ha'), d['HA'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'HB': lambda: [B.shot(T, f's81_hb_{d["HB"]:.2f}', k('hb'), d['HB'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'HC': lambda: [B.shot(T, f's81_hc_{d["HC"]:.2f}', k('hc'), d['HC'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'HD': lambda: [B.shot(T, f's81_hd_{d["HD"]:.2f}', k('hd'), d['HD'], ss=0.0, z0=1.0, z1=1.05, fy=0.6)],
        'B1': lambda: [B.shot(T, f's81_b1_{d["B1"]:.2f}', k('b1'), d['B1'], ss=0.3, z0=1.0, z1=1.05, fy=0.6)],
        'B2': lambda: [B.shot(T, f's81_b2_{d["B2"]:.2f}', k('b2'), d['B2'], ss=0.2, z0=1.0, z1=1.05, fy=0.6)],
        'B3': lambda: [B.shot(T, f's81_b3_{d["B3"]:.2f}', k('hb'), d['B3'], ss=1.8, z0=1.04, z1=1.1, fy=0.6)],
        'B4': lambda: [B.shot(T, f's81_b4_{d["B4"]:.2f}', k('frascos'), d['B4'], ss=0.3, z0=1.25, z1=1.45, fx=0.4, fy=0.35)],   # fila de frascos genéricos
        'B5': lambda: [B.shot(T, f's81_b5_{d["B5"]:.2f}', k('b5'), d['B5'], ss=0.2, z0=1.0, z1=1.05, fy=0.6)] if b5['vo'] == 'B5' else
                      [B.shot(T, f's81_b5c_{d["B5"]:.2f}', k('hd'), d['B5'], ss=1.5, z0=1.04, z1=1.1, fy=0.6)],
        'B6': lambda: [B.shot(T, f's81_b6_{d["B6"]:.2f}', k('b6'), d['B6'], ss=0.2, z0=1.0, z1=1.05, fy=0.6)],
        'B7': lambda: [B.shot(T, f's81_b7_{d["B7"]:.2f}', f'{KIT}/broll/k_grifo_m_0.mp4', d['B7'], ss=0.0, speed=round(2.9 / d['B7'], 3), z0=1.0, z1=1.06) + ([(330, 700, 760, 1500)],)],
        'B8': lambda: [B.shot(T, f's81_b8_{d["B8"]:.2f}', k('b8'), d['B8'], ss=0.2, z0=1.0, z1=1.05, fy=0.6)],
        'B9': lambda: [B.shot(T, f's81_b9_{d["B9"]:.2f}', k('b9'), d['B9'], ss=2.8, z0=1.0, z1=1.05, fy=0.6)],   # desde 2,8 s: boca cerrada
        'B10': lambda: [B.shot(T, f's81_b10_{d["B10"]:.2f}', f'{HF}/k_a9_b2_0.mp4', d['B10'], ss=0.4, z0=1.0, z1=1.05, fy=0.5) + ([(250, 520, 760, 1350)],)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B11']
    if cfg['fmt'].endswith('K2'):
        sh['B11'] = [B.shot(T, f's81_b11nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:   # zoom anclado arriba: los frascos y la GEODA bajan, lejos de la tarjeta del CTA
        sh['B11'] = [B.shot(T, f's81_b11k7_{dd:.2f}', CTA_K7, dd, z0=1.22, z1=1.25, fx=0.5, fy=0.0) + ([(0, 650, 1080, 1260)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
