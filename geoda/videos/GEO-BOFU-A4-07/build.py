#!/usr/bin/env python3
"""GEO-BOFU-A4-07 · 'Founder' adaptado: Julián, del equipo de GEODA (nunca 'fundador') · ~19-22 s · CTA principal K8 Combo 2x
para regalar + alterno K2 Navidad. El brief pide fundador real o clon con consentimiento; sin ese material se hace como el A4-05
(Camilo eligió 'persona del equipo'). Guion en brief_v2/guiones_bofu_extra.md. Sin precios: 'Pagas 3 y llevas 5 por $139.990' ->
'Pagas tres y llevas cinco.' y 'Sale a menos de $28.000 la piedra' -> 'Y cada piedra te dura un año.' (compliance A4).
Voz H (el A4-06 fue de mujer): Gemini TTS gemini-3.8-flash-tts, voz Achird, una toma (vo/narr.wav).
Labios: alibaba/wan-3.0/reference-to-video con la voz de cada clip (wan_audio/: HA, HC, HD y una toma larga del cuerpo
B1+B2+B4+B1A). Las frases con labios se cortan SIN comprimir pausas (los labios se correrían); en el HD la pausa de 0,49 s se
comprime en un corte de cámara (plano medio -> cerrado). Producto real: 5 GEODA reales (B3) y el cierre K8 con 3 GEODA reales
(2 con moño) compuestas sobre la mesa de la bodega (endcard_anim); K2 con la GEODA real con moño (A2-02). HB: las 5 GEODA reales
(regla 53, sin motion graphics).
Regla 38: HA = B1 -> en HA el B1 es 'Lo pensamos para la familia entera.'; HB ya dice 'Paga tres y lleva cinco' -> sin B3."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a407'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
CINCO = f'{TMP}/cinco_real.mp4'          # mesa de la bodega (Kling) + 5 GEODA reales
CTA_K8 = f'{TMP}/cta35_real.mp4'         # mesa de la bodega + 5 GEODA reales (3 atrás, 2 adelante): 'paga 3 lleva 5' (v2)
BOTON = f'{G}/m3d/out407/m3_a407_hb.mp4'
w = lambda n: f'{HF}/w47_{n}_0.mp4'

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

# punto del clip WAN donde arranca cada frase menos el arranque de la voz en la fila (hook +0,02/+0,08; cuerpo +0,11)
SS = dict(HA=0.27, HC=0.14, HD1=0.14, HD2=1.58, B1=0.15, B2=3.91, B4=8.46, B1A=0.11)
HD_CUT = 1.15
MED = dict(z0=1.0, z1=1.04, fx=0.5, fy=0.45)
CLOSE = dict(z0=1.3, z1=1.36, fx=0.5, fy=0.4, sharpen=True)

base = dict(
    id='GEO_BOFU_A4_07', fmt='FOUNDER', version=2, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, hook_slots=[290, 330, 360], music=f'{AU}/music_847.mp3', music_vol=0.08, cut_sfx_vol=0.14,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Por qué armamos', 'el combo familiar'),
                   line='Armamos este combo porque en una casa todos sudamos.', sfx=[(0.1, f'{AU}/sfx_thud.wav', 0.45)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Combo familiar:', 'paga 3, lleva 5'),
                   line='Paga tres, y lleva cinco piedras.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.3) for x in (0.2, 0.4, 0.6, 0.8, 1.0)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Diciembre', 'en la bodega 🎁'),
                   line='En diciembre, en esta bodega no paramos de empacar regalos.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿En tu casa', 'son 5?'),
                   line='¿En tu casa son cinco? Esto te sirve.', sfx=[(0.15, f'{AU}/sfx_tap.wav', 0.3)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Armamos este combo porque en una casa todos sudamos.', head='Todos sudamos'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Una para ti, tu pareja, los muchachos, y una de repuesto.',
             sfx=[(x, f'{AU}/sfx_tap.wav', 0.25) for x in (0.2, 1.0, 1.7, 3.0)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Pagas tres, y llevas cinco.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Y cada piedra te dura un año.'),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Y la pagas cuando te llegue, con catorce días de garantía.', sfx=[(0.6, f'{AU}/sfx_scratch.wav', 0.3)]),
        # v2 (Camilo, 2-dic): el final dice 'paga 3 lleva 5' (la oferta del cuerpo), no el K8 'paga 2 lleva 3'
        dict(key='B6', vo='K35', dur=vd('K35', 0.5), line='Paga tres y lleva cinco: una para cada uno en la casa. Pídelo hoy.',
             sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
    ],
    cta=dict(row='B6', delay=0.2, l1='PAGA 3 LLEVA 5', l2='Una para cada uno en casa'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'FOUNDER_K2'
k2['body'][-1] = dict(key='B6', vo='K235', dur=vd('K235', 0.5), line='Regala algo que sí se usa todos los días: GEODA. Paga tres, lleva cinco, y repártelas en Navidad.')
k2['cta'] = dict(row='B6', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 3 lleva 5')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    if hk == 'HA':   # regla 38: el hook es la frase del B1
        c['body'][0] = dict(key='B1', vo='B1A', dur=vd('B1A'), line='Lo pensamos para la familia entera.', head='Para toda la familia')
    if hk == 'HB':   # regla 38: el hook ya dice 'paga tres y lleva cinco'
        c['body'] = [r for r in c['body'] if r['key'] != 'B3']
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    b1 = next(r for r in cfg['body'] if r['key'] == 'B1')
    sp = {
        'HA': lambda: [B.shot(T, f's47_ha_{d["HA"]:.2f}', w('ha2'), d['HA'], ss=SS['HA'], **MED)],
        # HB: 5 GEODA reales en la mesa de la bodega (regla 53: nada de motion graphics; antes era un botón 3D '3 = 5')
        'HB': lambda: [B.shot(T, f's47_hb_{d["HB"]:.2f}', CINCO, d['HB'], ss=0.0, z0=1.0, z1=1.06, fy=0.6) + ([(100, 860, 1000, 1260)],)],
        'HC': lambda: [B.shot(T, f's47_hc_{d["HC"]:.2f}', w('hc'), d['HC'], ss=SS['HC'], **MED)],
        'HD': lambda: [B.shot(T, 's47_hd_a', w('hd'), HD_CUT, ss=SS['HD1'], **MED),
                       B.shot(T, f's47_hd_b_{d["HD"]:.2f}', w('hd'), d['HD'] - HD_CUT, ss=SS['HD2'], **CLOSE)],
        # B1A (solo HA): clip aparte w47_b1a (en la toma larga WAN se comió el inicio de 'Lo pensamos…')
        'B1': lambda: [B.shot(T, f's47_b1a_{d["B1"]:.2f}', w('b1a'), d['B1'], ss=SS['B1A'], **MED) if b1['vo'] == 'B1A' else
                       B.shot(T, f's47_b1_{d["B1"]:.2f}', w('body'), d['B1'], ss=SS['B1'], **MED)],
        'B2': lambda: [B.shot(T, f's47_b2_{d["B2"]:.2f}', w('body'), d['B2'], ss=SS['B2'], z0=1.04, z1=1.1, fx=0.5, fy=0.55)],
        'B3': lambda: [B.shot(T, f's47_b3_{d["B3"]:.2f}', CINCO, d['B3'], ss=0.3, z0=1.0, z1=1.04, fy=0.6) + ([(100, 860, 1000, 1260)],)],
        'B4': lambda: [B.shot(T, f's47_b4_{d["B4"]:.2f}', w('body'), d['B4'], ss=SS['B4'], **CLOSE)],
        'B5': lambda: [B.shot(T, f's47_b5_{d["B5"]:.2f}', f'{HF}/k47_cajas_0.mp4', d['B5'], ss=0.2, z0=1.0, z1=1.06)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    dd = d['B6']
    if cfg['fmt'].endswith('K2'):
        sh['B6'] = [B.shot(T, f's47_b6nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B6'] = [B.shot(T, f's47_b6k35_{dd:.2f}', CTA_K8, dd, z0=1.0, z1=1.03, fy=0.6) + ([(260, 800, 820, 1260)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
