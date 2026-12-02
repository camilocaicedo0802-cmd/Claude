#!/usr/bin/env python3
"""GEO-BOFU-A8-05 · POV con producto real (BOFU extra del lote A8, guion en brief_v2/guiones_bofu_extra.md) · ~19-22 s ·
CTA principal K5 'Pídela ya, la pagas cuando te llegue' + alterno K2 Navidad. Solo manos (sin caras). Voz interior en segunda
persona (M; el A8-04 es voz de hombre). La cuota diaria de gemini-3.8-flash-tts se agotó en el A8-03: TODO el video va con
gemini-3.1-flash-tts-preview, voz Sulafat (vo/narr.wav). Los CTA son una 2.ª toma del mismo modelo/voz/perfil (vo/rt1, -4 dB):
en la 1.ª decía 'G-uda' y 'Pide la uy'. La voz nunca dice 'POV' y el texto tampoco hace falta.
Costo de generación US$0: todo es producto real y planos ya pagados (A1-09, A2-08, A3-10, kit, A2-02).
Sin precios. B3 dice 'a las tres de la tarde' porque el reloj del plano marca las 3 (A1-09).
BOFU 18-24 s: las versiones K2 (HC, HD) no llevan el B2 ('Sin perfume, y sin manchas en la ropa') porque el K2 es largo."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'kit')
OUT = f'{G}/a805'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'                  # GEODA real con moño junto al árbol (A2-02)
BANO = f'{KIT}/producto/endcard_bano_anim.mp4'           # GEODA real en la repisa del baño
GRIFO = f'{KIT}/broll/k_grifo_m_0.mp4'
TAPA = f'{KIT}/broll/k_tapa_0.mp4'                        # la mano le pone la tapa a la GEODA real
AXILA = f'{HF}/k_p10_axila_0.mp4'                        # aplicación en axila de mujer (A3-10; solo 0,2-2,2 s)
k = lambda n: f'{HF}/{n}_0.mp4'

def vd(key, extra=0.0):
    return round(B.dur_of(f'{VO}/{key}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_BOFU_A8_05', fmt='POV', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('POV: te regalaron', 'una piedra 🎁'),
                   line='Te regalaron una piedra de alumbre, y piensas que es cuento.', sfx=[(0.2, f'{AU}/sfx_chime.wav', 0.3)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('POV: la primera vez', 'que ves esta piedra'), hook_slots=[364, 380],
                   line='Tú, la primera vez que ves una piedra de desodorante.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Un regalo inesperado', 'que todos van a usar'),
                   line='Vas a regalar algo que nadie espera, y que todos van a usar.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('La cara de tu familia', 'cuando abra esto'),
                   line='La cara de tu familia cuando abra esta piedra.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='La mojas, la pasas, y la dejas secar.', sfx=[(0.1, f'{AU}/sfx_drip.wav', 0.3)]),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Sin perfume, y sin manchas en la ropa.'),
        dict(key='B3', vo='B3', dur=vd('B3', 0.1), line='Y a las tres de la tarde, todavía nada.', sfx=[(0.2, f'{AU}/sfx_tap.wav', 0.25)]),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Se llama GEODA, y tienes catorce días de garantía.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
        dict(key='B5', vo='K5', dur=vd('K5', 0.6), line='Pídela ya: no pagas nada ahora, la pagas cuando te llegue.'),
    ],
    cta=dict(row='B5', delay=0.2, l1='PÍDELA YA', l2='La pagas cuando te llegue'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'POV_K2'
k2['body'] = [r for r in k2['body'] if r['key'] != 'B2']
k2['body'][-1] = dict(key='B5', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B5', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def variant(cfg, hk):
    return copy.deepcopy(cfg)

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    a1, a2 = 0.98, 0.97   # B1: 'la mojas' / 'la pasas' / 'y la dejas secar'
    sp = {
        'HA': lambda: [B.shot(T, f's85_ha_{d["HA"]:.2f}', k('k_a9_hc'), d['HA'], ss=0.0, z0=1.0, z1=1.06) + ([(330, 840, 760, 1600)],)],
        # HB: las manos sacan la GEODA de la caja y la giran (A2-08); zoom anclado arriba = la piedra baja, lejos del texto
        'HB': lambda: [B.shot(T, f's85_hb_{d["HB"]:.2f}', k('k_u_b3'), d['HB'], ss=0.0, z0=1.36, z1=1.38, fx=0.5, fy=0.0) + ([(30, 520, 1050, 1250)],)],
        'HC': lambda: [B.shot(T, f's85_hc_{d["HC"]:.2f}', k('k_u_hc'), d['HC'], ss=0.3, z0=1.0, z1=1.06, fy=0.6) + ([(150, 900, 1000, 1500)],)],
        'HD': lambda: [B.shot(T, f's85_hd_{d["HD"]:.2f}', k('k_p10_regalos'), d['HD'], ss=0.4, z0=1.0, z1=1.06, fy=0.65) + ([(0, 840, 1080, 1700)],)],
        'B1': lambda: [B.shot(T, 's85_b1a', GRIFO, a1, ss=0.3, z0=1.0, z1=1.05) + ([(330, 700, 760, 1500)],),
                       B.shot(T, 's85_b1b', AXILA, a2, ss=0.3, z0=1.02, z1=1.08) + ([(300, 900, 800, 1500)],),
                       B.shot(T, f's85_b1c_{d["B1"]:.2f}', TAPA, d['B1'] - a1 - a2, ss=0.6, z0=1.0, z1=1.05) + ([(250, 520, 830, 1500)],)],
        'B2': lambda: [B.shot(T, f's85_b2_{d["B2"]:.2f}', k('k_j_camisa'), d['B2'], ss=0.0, speed=min(1.0, 2.95 / d['B2']), z0=1.0, z1=1.06)],
        # B3: el reloj de pared marca las 3 (A1-09), zoom lento hacia el reloj
        'B3': lambda: [B.shot(T, f's85_b3_{d["B3"]:.2f}', k('k_a9_b1'), d['B3'], ss=0.3, z0=1.9, z1=2.15, fx=0.56, fy=0.05) + ([(250, 0, 950, 640)],)],
        'B4': lambda: [B.shot(T, f's85_b4_{d["B4"]:.2f}', k('k_a9_b2'), d['B4'], ss=0.3, z0=1.0, z1=1.05, fy=0.5) + ([(250, 520, 760, 1350)],)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B5']
    if cfg['fmt'].endswith('K2'):
        sh['B5'] = [B.shot(T, f's85_b5nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:   # domicilio real (manos reciben la GEODA en la puerta) y cierre con la GEODA real en el baño
        dom = 2.3
        sh['B5'] = [B.shot(T, 's85_b5dom', k('k_a9_dom'), dom, ss=1.2, z0=1.0, z1=1.05) + ([(380, 520, 1080, 1520)],),
                    B.shot(T, f's85_b5ec_{dd:.2f}', BANO, dd - dom, z0=1.0, z1=1.06, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
