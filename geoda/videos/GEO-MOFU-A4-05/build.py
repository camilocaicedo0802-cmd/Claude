#!/usr/bin/env python3
"""GEO-MOFU-A4-05 · Podcast · ~30-32 s · CTA principal K8 'Paga 2 lleva 3: una para ti y dos para regalar' + alterno K2 Navidad.
Invitada = PERSONA DEL EQUIPO DE GEODA (Camilo, 1-dic: nunca 'fundador'; no se inventa al fundador). Sin cifras de báscula: el
'¿Y tienen prueba? / La estamos pesando cada mes' del brief se cambió por '¿Un año entero?' / 'Sí. Bien cuidada, una piedra te
dura un año.' (compliance: '1 piedra dura 1 año' siempre con las condiciones de cuidado). Sin precios.
Voces Gemini TTS (regla 51): host (H) Sadaltager y la persona del equipo (M) Kore, una toma cada uno (vo/host.wav, vo/guest.wav).
Labios: alibaba/wan-3.0/reference-to-video con la voz de cada clip (wan_audio/, 0,2 s de silencio al inicio); la voz final es el
audio de entrada cortado por frase (vo/<K>_t.wav) y cada plano arranca en el punto del clip donde empieza esa frase (SS abajo).
Insertos: aplicación (A3-03 + A3-10), toalla (kit), ducha con X (Kling), caída en cámara lenta (3D local, m3d_a405.js), cierre K8 con
3 GEODA reales sobre la mesa del podcast (2 con moño) y K2 con la GEODA real con moño (A2-02).
Regla 38: el HA ya pregunta '¿de verdad dura un año?' -> sin B1; el HB ya dice 'sin rodeos' -> B1 solo '¿De verdad dura un año?';
el HC ya dice '¿Un año con una sola piedra?' -> sin B7 ('¿Un año entero?')."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a405'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'                 # GEODA real con moño junto al árbol (A2-02)
CTA_K8 = f'{TMP}/cta_k8_real.mp4'                      # mesa del podcast (Kling) + 3 GEODA reales (endcard_anim) + 2 moños
DUCHA_X = f'{TMP}/ducha_x.mp4'                         # ducha (Kling, a 0,65x) + X roja
AXILA_H = f'{G}/a303/tmp/axila_vaiven.mp4'             # GEODA real (etiqueta) en la axila
AXILA_M = f'{HF}/k_p10_axila_0.mp4'                    # pasadas suaves (A3-10)
TOALLA = f'{os.path.dirname(os.path.dirname(AQUI))}/kit/broll/k_toalla_0.mp4'
TAPA = f'{os.path.dirname(os.path.dirname(AQUI))}/kit/broll/k_tapa_0.mp4'   # GEODA real con la tapa puesta (piedra intacta)
# toalla: solo 0,45-1,5 s (desde ~1,6 s la cúpula se ve como crema, deformada: Camilo 2-dic) y se completa con la tapa
CAIDA = f'{G}/m3d/out405/m3_a405_b6.mp4'

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

# punto del clip WAN donde arranca cada frase (voz en el clip: 0,2 s de silencio + tramo) menos el arranque de la voz en la fila
SS = dict(HA=0.22, HB=0.15, HC=0.14, HD=0.18, B2=0.15, B8=2.33, B10=5.92, B7=3.48, B9=5.07, B1A=0.11, B1B=1.47)
B1_CUT, B1B_SS = 1.06, 1.49     # B1: corte de cámara en la pausa comprimida ('Vamos sin rodeos' | '¿De verdad dura un año?')
MED = dict(z0=1.0, z1=1.04, fx=0.5, fy=0.4)
CLOSE_H = dict(z0=1.28, z1=1.34, fx=0.46, fy=0.3, sharpen=True)       # host más cerrado (segunda cámara)
CLOSE_G = dict(z0=1.12, z1=1.18, fx=0.5, fy=0.32, sharpen=True)

base = dict(
    id='GEO_MOFU_A4_05', fmt='PODCAST', version=2, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.08, cut_sfx_vol=0.12,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('¿De verdad una piedra', 'dura un año?'),
                   line='Vamos a lo que todo el mundo pregunta: ¿de verdad dura un año?',
                   sfx=[(0.22, f'{AU}/sfx_thud.wav', 0.4), (0.5, f'{AU}/sfx_clock.wav', 0.25)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Le pregunté al equipo', 'cuánto dura'),
                   line='Le pregunté al equipo de GEODA cuánto dura la piedra, sin rodeos.',
                   extras=[dict(type='stamp', text='SIN RODEOS', size=100, angle=-8, x=540, y=640, t0=2.4)],
                   sfx=[(2.45, f'{AU}/sfx_thud.wav', 0.45)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('¿1 año con 1 sola piedra?', 'Yo tampoco lo creía'),
                   line='¿Un año con una sola piedra? Eso no me la creía.', sfx=[(x, f'{AU}/sfx_tap.wav', 0.2) for x in (0.3, 0.6, 0.9)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿La vas a regalar?', 'Haz que dure 1 año 🎁'),
                   line='Si la vas a regalar esta Navidad, mira cómo hacer que dure.', sfx=[(0.35, f'{AU}/sfx_glint.wav', 0.35)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Vamos sin rodeos. ¿De verdad dura un año?'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Depende de cómo la cuides.'),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Uno: úsala todos los días, con pasadas suaves.', big='1', big_y=330, icon_x=880),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Dos: sécala después de usarla.', big='2', big_y=330, icon_x=915, sub_y=440),   # subtítulo arriba: nunca sobre la piedra ni la tapa
        dict(key='B5', vo='B5', dur=vd('B5'), line='Tres: nunca la dejes en la ducha.', big='3', big_y=330, icon_x=880,
             sfx=[(0.0, f'{AU}/amb_ducha.wav', 0.35), (0.38, f'{AU}/sfx_error.wav', 0.3)]),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Y cuatro: que no se te caiga, porque se parte.', big='4', big_y=330, icon_x=200, sub_cx=300, sub_scale=0.9, sub_y=740,
             sfx=[(1.3, f'{AU}/sfx_error.wav', 0.25)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='¿Un año entero?'),
        dict(key='B8', vo='B8', dur=vd('B8'), line='Sí. Bien cuidada, una piedra te dura un año.'),
        dict(key='B9', vo='B9', dur=vd('B9'), line='¿Y si no me funciona?'),
        dict(key='B10', vo='B10', dur=vd('B10'), line='Tienes catorce días para devolverla.'),
        dict(key='B11', vo='K8', dur=vd('K8', 0.6), line='Paga dos y lleva tres: una para ti y dos para regalar. Pídelo hoy.',
             sfx=[(0.38, f'{AU}/sfx_glint.wav', 0.3), (0.63, f'{AU}/sfx_glint.wav', 0.3)]),
    ],
    cta=dict(row='B11', delay=0.2, l1='PAGA 2 LLEVA 3', l2='Una para ti y dos para regalar'),
)
k2 = copy.deepcopy(base); k2['fmt'] = 'PODCAST_K2'
k2['body'][-1] = dict(key='B11', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B11', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def variant(cfg, hk):
    c = copy.deepcopy(cfg)
    if hk == 'HA':     # regla 38: sin B1; el cierre (tarjeta K8) 0,9 s más largo para llegar a 30 s sin pausas en la voz
        c['body'] = [r for r in c['body'] if r['key'] != 'B1']
        for r in c['body']:
            r['dur'] = round(r['dur'] + {'B11': 0.9}.get(r['key'], 0.0), 2)
    if hk == 'HB':     # el hook ya dice 'sin rodeos': solo la pregunta
        for r in c['body']:
            if r['key'] == 'B1':
                r.update(vo='B1B', dur=vd('B1B'), line='¿De verdad dura un año?')
    if hk == 'HC':     # el hook ya pregunta '¿un año con una sola piedra?'
        c['body'] = [r for r in c['body'] if r['key'] != 'B7']
    return c

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    w = lambda n: f'{HF}/w45_{n}_0.mp4'
    hb1 = next((r for r in cfg['body'] if r['key'] == 'B1'), None)
    sp = {
        'HA': lambda: [B.shot(T, f's45_ha_{d["HA"]:.2f}', w('ha'), d['HA'], ss=SS['HA'], z0=1.0, z1=1.06, fx=0.45, fy=0.5) + (None,)],
        'HB': lambda: [B.shot(T, f's45_hb_{d["HB"]:.2f}', w('hb'), d['HB'], ss=SS['HB'], z0=1.0, z1=1.06, fx=0.45, fy=0.5) + (None,)],
        'HC': lambda: [B.shot(T, f's45_hc_{d["HC"]:.2f}', w('hc'), d['HC'], ss=SS['HC'], z0=1.06, z1=1.14, fx=0.45, fy=0.45) + (None,)],
        'HD': lambda: [B.shot(T, f's45_hd_{d["HD"]:.2f}', w('hd'), d['HD'], ss=SS['HD'], z0=1.06, z1=1.14, fx=0.45, fy=0.45) + (None,)],
        'B1': lambda: ([B.shot(T, 's45_b1a', w('host'), B1_CUT, ss=SS['B1A'], **MED) + (None,),
                        B.shot(T, f's45_b1b_{d["B1"]:.2f}', w('host'), d['B1'] - B1_CUT, ss=B1B_SS, **CLOSE_H) + (None,)]
                       if hb1['vo'] == 'B1' else
                       [B.shot(T, f's45_b1q_{d["B1"]:.2f}', w('host'), d['B1'], ss=SS['B1B'], **CLOSE_H) + (None,)]),
        'B2': lambda: [B.shot(T, f's45_b2_{d["B2"]:.2f}', w('guest'), d['B2'], ss=SS['B2'], **MED) + (None,)],
        'B3': lambda: [B.shot(T, 's45_b3a', AXILA_H, 1.75, ss=0.0, speed=0.85, z0=1.0, z1=1.06) + (None,),
                       B.shot(T, f's45_b3b_{d["B3"]:.2f}', AXILA_M, d['B3'] - 1.75, ss=0.4, z0=1.02, z1=1.08) + (None,)],
        'B4': lambda: [B.shot(T, 's45_b4a', TOALLA, 1.6, ss=0.45, speed=0.65, z0=1.0, z1=1.05) + (None,),
                       B.shot(T, f's45_b4b_{d["B4"]:.2f}', TAPA, d['B4'] - 1.6, ss=1.2, z0=1.04, z1=1.08) + (None,)],
        'B5': lambda: [B.shot(T, f's45_b5_{d["B5"]:.2f}', DUCHA_X, d['B5'], ss=0.0, z0=1.0, z1=1.03, fy=0.43) + ([(310, 590, 770, 1050)],)],
        'B6': lambda: [B.shot(T, f's45_b6_{d["B6"]:.2f}', CAIDA, d['B6'], ss=0.0, z0=1.0, z1=1.02) + ([(590, 450, 900, 1500), (390, 820, 900, 1500), (100, 1020, 360, 1330)],)],
        'B7': lambda: [B.shot(T, f's45_b7_{d["B7"]:.2f}', w('host'), d['B7'], ss=SS['B7'], **CLOSE_H) + (None,)],
        'B8': lambda: [B.shot(T, f's45_b8_{d["B8"]:.2f}', w('guest'), d['B8'], ss=SS['B8'], **CLOSE_G) + (None,)],
        'B9': lambda: [B.shot(T, f's45_b9_{d["B9"]:.2f}', w('host'), d['B9'], ss=SS['B9'], **MED) + (None,)],
        'B10': lambda: [B.shot(T, f's45_b10_{d["B10"]:.2f}', w('guest'), d['B10'], ss=SS['B10'], **MED) + (None,)],
    }
    sh = {kk: f() for kk, f in sp.items() if kk in d and (kk == hk or not kk.startswith('H'))}
    # quitar el None (= detección automática de caras en el montador)
    sh = {kk: [it[:2] if it[2] is None else it for it in v] for kk, v in sh.items()}
    dd = d['B11']
    if cfg['fmt'].endswith('K2'):
        sh['B11'] = [B.shot(T, f's45_b11nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B11'] = [B.shot(T, f's45_b11k8_{dd:.2f}', CTA_K8, dd, z0=1.0, z1=1.03, fy=0.55) + ([(200, 650, 880, 1180)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = variant(plan[hk], hk)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
