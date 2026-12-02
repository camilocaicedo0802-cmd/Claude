#!/usr/bin/env python3
"""GEO-MOFU-A6-03 · Diario de 14 días (Lina) · ~45-48 s · CTA principal K8 'Paga 2 lleva 3' + alterno K2 Navidad (1-24 dic).
Sin precios, sin rótulo IA, SIN MOTION GRAPHICS (regla 53): el 'DÍA X' es el título del diario sobre video real; el calendario
del día 14 es una mano que tacha el 14 en un papel; la caja con candado es real (Kling).
Compliance A6: sin fotos de la axila; 'adaptación' (nunca 'detox'); experiencia en primera persona, sin resultados prometidos.
Voz en off: Lina (M), Gemini TTS gemini-3.1-flash-tts-preview (cuota del 3.8 agotada: respaldo de la regla 47), voz Laomedeia,
una sola toma. Lina nunca habla a cámara: labios cerrados en los tramos usados (regla 45).
Nada se repite entre hook y cuerpo (regla 38): con los hooks A y C (que ya dicen 'catorce días sin antitranspirante') el día uno
dice solo 'Día uno.'; con el hook B ('Día uno del reto') dice solo 'Catorce días sin antitranspirante.'; con el D, la frase completa.
Planos: Lina en video (Kling) cada día + producto real (grifo y pasada del kit, GEODA real con la tapa) + cierres reales:
tres GEODA con dos moños (K8, del A11-02 v1) / GEODA con moño junto al árbol (K2)."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/geo_mofu_a6_03'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'
K8 = f'{G}/geo_bofu_a11_02/tmp/k8_ec_bow.mp4'       # baño del kit + 3 GEODA reales + 2 moños (A11-02 v1; ver sus NOTAS)
XMAS = f'{G}/geo_tofu_a11_01/tmp/xmas_ec_bow.mp4'    # GEODA real con moño junto al árbol (A2-02 / A11-01)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

TAP = lambda *ts: [(x, f'{AU}/sfx_tap.wav', 0.3) for x in ts]
def dia(key, vo, line, head, **kw):
    return dict(key=key, vo=vo, dur=vd(vo), line=line, head=head, sfx=[(0.05, f'{AU}/sfx_shutter.wav', 0.25)], **kw)

base = dict(
    id='GEO_MOFU_A6_03', fmt='DIARIO', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.08,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, hook_maxw=840, text=('Reto: 14 días', 'sin antitranspirante 🔒'),
                   line='Reto: catorce días sin antitranspirante, solo con la piedra.', sfx=[(1.6, f'{AU}/sfx_thud.wav', 0.4), (2.4, f'{AU}/sfx_tap.wav', 0.4)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, hook_maxw=840, text=('14 días solo con piedra,', 'día por día'),
                   line='Día uno del reto. Vamos.', sfx=[(0.3, f'{AU}/sfx_scratch.wav', 0.35)]),
        # hooks nuevos para el CTA alterno (Navidad): escenas distintas al cuerpo y a los otros hooks (regla 42)
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, hook_maxw=840, text=('Mi reto antes de las fiestas:', '14 días sin antitranspirante'),
                   line='Me puse un reto antes de las fiestas: catorce días sin antitranspirante.', sfx=[(0.1, f'{AU}/sfx_chime.wav', 0.25)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, hook_maxw=840, text=('El día 3 casi me rindo', 'y no te imaginas por qué 😬'),
                   line='El día tres casi me rindo... y no te imaginas por qué.'),
    },
    body=[
        dia('B1', 'B1u', 'Día uno.', 'DÍA 1'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Solo la piedra: la mojo y la paso.', sfx=[(0.05, f'{AU}/sfx_drip.wav', 0.4)]),
        dia('B3', 'B3', 'Día dos. Normal, sin novedad.', 'DÍA 2'),
        dia('B4', 'B4', 'Día tres. Siento que sudo más. Raro.', 'DÍA 3 😬'),
        dict(key='B5', vo='B5', dur=vd('B5'), line='No me voy a rendir. Quiero ver qué pasa el día catorce.', head='¿Qué pasará?'),
        dia('B6', 'B6', 'Día cinco. Me la pongo también en la noche.', 'DÍA 5'),
        dia('B7', 'B7', 'Día siete. Mejor. Ya no lo pienso tanto.', 'DÍA 7'),
        dia('B8', 'B8', 'Día ocho. Gimnasio. Aquí sí sudé, obvio.', 'DÍA 8'),
        dict(key='B9', vo='B9', dur=vd('B9'), line='Pero después de la ducha, cero drama.'),
        dia('B10', 'B10', 'Día diez. Me siento normal.', 'DÍA 10'),
        dia('B11', 'B11', 'Día doce. Mi pareja ni notó el cambio.', 'DÍA 12'),
        dia('B12', 'B12', 'Día trece. Ya no extraño el frasco.', 'DÍA 13'),
        dict(key='B13', vo='B13', dur=vd('B13', 0.15), line='Día catorce.', head='DÍA 14 ✅', sfx=[(0.1, f'{AU}/sfx_scratch.wav', 0.35), (0.6, f'{AU}/sfx_chime.wav', 0.3)]),
        dict(key='B14', vo='B14', dur=vd('B14'), line='Mi conclusión: la primera semana es de adaptación. Después, normal.'),
        dict(key='B15', vo='B15', dur=vd('B15'), line='Si no te convence, tienes catorce días de garantía.', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.4)]),
        dict(key='B16', vo='K8', dur=vd('K8', 0.5), line='Paga dos y lleva tres: una para ti y dos para regalar. Pídelo hoy.', sfx=TAP(0.4, 0.7)),
    ],
    cta=dict(row='B16', delay=0.2, l1='PAGA 2 LLEVA 3', l2='Para ti y para regalar'),
)
hb = copy.deepcopy(base); hb['body'][0] = dia('B1', 'B1c', 'Catorce días sin antitranspirante.', 'DÍA 1')
k2 = copy.deepcopy(base); k2['fmt'] = 'DIARIO_K2'
k2['body'][-1] = dict(key='B16', vo='K2', dur=vd('K2', 0.3), line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y reparte en Navidad.',
                      sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.25)])
k2['cta'] = dict(row='B16', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')
hd = copy.deepcopy(k2); hd['body'][0] = dia('B1', 'B1', 'Día uno. Catorce días sin antitranspirante.', 'DÍA 1')

FACE = [(300, 560, 800, 1130)]   # cara de Lina (con pelo y flequillo) en las selfies: el 40 % de arriba es pared
def build_shots(cfg, hk):
    T_ = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    s = lambda key, clip, ss=0.3, z=(1.0, 1.04), box=FACE, fy=0.4: [B.shot(T_, f's63_{key.lower()}_{d[key]:.2f}', k(clip), d[key], ss=ss, z0=z[0], z1=z[1], fy=fy) + (box,)]
    b14 = 2.2
    sh = {
        'HA': s('HA', 'k63_ha', ss=0.0, box=[(80, 700, 1000, 1500)], fy=0.6),
        'HB': s('HB', 'k63_hb', ss=0.8, box=[(100, 640, 1000, 1150)], fy=0.4),
        'HC': s('HC', 'k63_hc', ss=0.2, box=[(300, 560, 800, 1130), (780, 980, 1060, 1300)]),
        'HD': s('HD', 'k63_hd', ss=0.2, box=[(320, 520, 780, 1100), (380, 1000, 700, 1300)]),
        'B1': s('B1', 'k63_b1', ss=0.4),
        'B2': [B.shot(T_, 's63_b2a', f'{KIT}/broll/k_grifo2_0.mp4', 1.2, ss=0.4, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],),
               B.shot(T_, f's63_b2b_{d["B2"]:.2f}', f'{KIT}/broll/k_brazo_seco_flip_0.mp4', d['B2'] - 1.2, ss=0.2, z0=1.0, z1=1.05) + ([(0, 380, 1080, 1300)],)],
        'B3': s('B3', 'k63_b3'), 'B4': s('B4', 'k63_b4'), 'B5': s('B5', 'k63_b5'),
        'B6': s('B6', 'k63_b6', box=[(300, 560, 800, 1130), (700, 800, 1000, 1350)]),
        'B7': s('B7', 'k63_b7'), 'B8': s('B8', 'k63_b8'), 'B9': s('B9', 'k63_b9', box=[(280, 360, 820, 1130)]),
        'B10': s('B10', 'k63_b10'), 'B11': s('B11', 'k63_b11', box=[(280, 560, 1000, 1150)]),
        'B12': s('B12', 'k63_b12', ss=0.5, box=[(250, 1050, 830, 1620)], fy=0.7),
        'B13': s('B13', 'k63_b13', ss=1.0, box=[(80, 700, 1000, 1250)], fy=0.5),
        'B14': [B.shot(T_, 's63_b14a', k('k63_b14'), b14, ss=0.2, z0=1.0, z1=1.03, fy=0.4) + (FACE,),
                B.shot(T_, f's63_b14b_{d["B14"]:.2f}', k('k63_b14'), d['B14'] - b14, ss=2.4, z0=1.22, z1=1.26, fy=0.4) + ([(220, 520, 880, 1300)],)],
        'B15': [B.shot(T_, f's63_b15_{d["B15"]:.2f}', f'{KIT}/broll/k_tapa_0.mp4', d['B15'], ss=0.0, z0=1.0, z1=1.1) + ([(300, 520, 780, 1460)],)],
    }
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B16'] = [B.shot(T_, f's63_b16nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B16'] = [B.shot(T_, f's63_b16k8_{dd:.2f}', K8, dd, z0=1.0, z1=1.08, fx=0.5, fy=0.7) + ([(120, 1040, 930, 1640)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': hb, 'HC': k2, 'HD': hd}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
