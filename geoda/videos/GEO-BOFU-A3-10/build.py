#!/usr/bin/env python3
"""GEO-BOFU-A3-10 (BOFU extra, regla 46) · POV con producto real (solo manos) · ~19-21 s · CTA K5 Paga contraentrega + alterno K2 Navidad.
Voz POV (M): Gemini TTS gemini-3.8-flash-tts, voz Vindemiatrix, una toma (regla 47). 'POV' se escribe 'Pob:' para el TTS (A1-06).
Costo optimizado: 3 imágenes + 3 clips Kling nuevos (bolso regado, regalos bajo el árbol, axila); el resto es producto real ya pagado
(GEODA en la mano y domicilio del A1-09, tapa y grifo del kit, aerosoles genéricos del A3-03, cierres) + 1 plano nuevo de
aplicación en axila de mujer (la voz POV es de mujer; los del kit son de hombre)."""
import os, sys, copy, subprocess
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a310'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo' if os.path.isdir(f'{AQUI}/vo') else f'{OUT}/vo'
KIT = f'{G}/kit' if os.path.isdir(f'{G}/kit') else '/home/user/Claude/geoda/kit'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
AXILA = f'{G}/a303/tmp/axila_vaiven.mp4'

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_BOFU_A3_10', fmt='POV', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_805.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('POV: por fin tienes una', 'piedra de alumbre de verdad'),
                   line='Pov: por fin tienes una piedra de alumbre de verdad.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.35)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('POV: otra vez se regó', 'el desodorante 😩'),
                   line='Pov: abriste el bolso... y otra vez se regó el desodorante.', sfx=[(0.6, f'{AU}/sfx_drip.wav', 0.4)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('POV: ya tienes los regalos', 'de toda la familia 🎁'),
                   line='Pov: ya tienes los regalos de Navidad de toda la familia.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.25)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('POV: te llegó el pedido', 'y lo pagaste al recibirlo'),
                   line='Pov: te llegó el pedido, y lo pagaste al recibirlo.'),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Antes compraba frascos cada mes, y olía más a perfume que a limpio.', head='Antes: un frasco cada mes',
             sfx=[(0.2, f'{AU}/sfx_soplo.wav', 0.35)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Ahora uso GEODA: piedra de alumbre natural, sin perfume.', head='Ahora: piedra de alumbre',
             sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='La mojo, me la paso por la axila limpia, y listo.', icon='💧', sfx=[(0.1, f'{AU}/sfx_drip.wav', 0.4)]),
        dict(key='B4', vo='K5', dur=vd('K5', 0.5), line='Pídela hoy: la pagas cuando te llegue, y tienes catorce días de garantía.'),
    ],
    cta=dict(row='B4', delay=0.2, l1='PÍDELA HOY', l2='La pagas cuando te llegue'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'POV_K2'
k2['body'][-1] = dict(key='B4', vo='K2', dur=vd('K2', 0.5), line='Regálala esta Navidad: paga dos, lleva tres, y la pagas cuando te llegue.')
k2['cta'] = dict(row='B4', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    k = lambda n: f'{HF}/{n}_0.mp4'; g = 1.0
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        cta = [B.shot(T, f's310_b4nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        cta = [B.shot(T, 's310_b4dom', k('k_a9_dom'), 2.2, ss=1.2, z0=1.0, z1=1.06) + ([(380, 520, 1080, 1520)],),
               B.shot(T, f's310_b4ec_{dd:.2f}', f'{KIT}/producto/endcard_bano_anim.mp4', dd - 2.2, z0=1.0, z1=1.08, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    return {
        'HA': [B.shot(T, f's310_ha_{d["HA"]:.2f}', k('k_a9_b2'), d['HA'], ss=0.0, z0=1.0, z1=1.08, fy=0.55) + ([(240, 560, 1000, 1560)],)],
        'HB': [B.shot(T, f's310_hb_{d["HB"]:.2f}', k('k_p10_bolso'), d['HB'], ss=1.0, z0=1.0, z1=1.06, fy=0.6) + ([(0, 620, 1080, 1750)],)],
        'HC': [B.shot(T, f's310_hc_{d["HC"]:.2f}', k('k_p10_regalos'), d['HC'], ss=0.4, z0=1.0, z1=1.06, fy=0.65) + ([(0, 840, 1080, 1700)],)],
        'HD': [B.shot(T, f's310_hd_{d["HD"]:.2f}', k('k_a9_dom'), d['HD'], ss=0.4, z0=1.0, z1=1.06) + ([(380, 520, 1080, 1520)],)],
        # B1: mano que presiona un aerosol genérico (A3-03) + la nube de perfume (A3-03), sin tramos quietos
        'B1': [B.shot(T, 's310_b1a', k('k_c_b3'), 1.9, ss=2.2, z0=1.0, z1=1.08) + ([(300, 560, 780, 1460)],),
               B.shot(T, f's310_b1b_{d["B1"]:.2f}', k('k_d3_spray'), d['B1'] - 1.9, ss=1.5, z0=1.04, z1=1.2, fy=0.4) + ([(300, 560, 780, 1300)],)],
        'B2': [B.shot(T, f's310_b2_{d["B2"]:.2f}', f'{KIT}/broll/k_tapa_0.mp4', d['B2'], ss=0.2, speed=min(1.0, 4.7 / d['B2']), z0=1.0, z1=1.12) + ([(300, 520, 780, 1460)],)],
        'B3': [B.shot(T, 's310_b3a', f'{KIT}/broll/k_grifo_m_0.mp4', g, ss=0.3, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],),
               # axila de mujer (voz POV de mujer): solo 0,2-2,2 s; desde 2,5 s Kling pinta una raya blanca (la piedra no deja residuo)
               B.shot(T, f's310_b3b_{d["B3"]:.2f}', k('k_p10_axila'), d['B3'] - g, ss=0.2, z0=1.0, z1=1.08, fy=0.5) + ([(150, 520, 1000, 1500)],)],
        'B4': cta,
    }

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
