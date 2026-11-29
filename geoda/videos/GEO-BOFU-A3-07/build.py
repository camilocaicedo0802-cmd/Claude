#!/usr/bin/env python3
"""GEO-BOFU-A3-07 · UGC con avatar IA (Isabela) · ~19-23 s · CTA principal K4 Se agota (solo si el inventario de verdad está bajo,
como el A1-06) + alterno K2 Navidad. Sin precio ('Paga 2, lleva 3'). Sin rótulo IA (regla de Camilo).
Voz en off: Isabela (M), Gemini TTS gemini-3.8-flash-tts, voz Sulafat, una toma (regla 47). B2 'Paga dos, lleva tres' sale del
mismo tramo dicho en K2 (en B2 sonaba 'llevo a tres').
Isabela nunca habla a cámara: labios cerrados en todos los tramos usados (regla 45).
Planos: avatar (Kling: recibo, domicilio, reciclaje, regalos), producto real (3 GEODA en la mano, A1-08) e insertos 3D
(regla 49, m3d/a307.js: tres piedras que caen y frascos que salen volando, contador de frascos, una para mí/esposo/hija,
sello 14 días, estante que se vacía). Cierre K2: GEODA real con moño (A2-02).
El brief repite el hook en el cuerpo (HA = B1, HB = B5): en HA no va B1 y en HB el cierre del frasco es 'Y los frascos, directo al reciclaje'."""
import os, sys, copy, subprocess
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a307'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo' if os.path.isdir(f'{AQUI}/vo') else f'{OUT}/vo'
M3 = f'{G}/m3d/out79'                       # escenas 3D (m3d/a307.js)
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
TRES = f'{HF}/k_m_tres_0.mp4'               # tres GEODA reales en la mano (A1-08)

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

def b5ab():   # HA: 'Este año dejé de comprar frascos.' + 'Y los frascos, directo al reciclaje.'
    out = f'{VO}/B5ab_t.wav'
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{VO}/HB_t.wav', '-i', f'{VO}/B5h_t.wav', '-filter_complex',
                        '[0:a]aresample=48000[a];aevalsrc=0:d=0.15:s=48000[z];[1:a]aresample=48000[b];[a][z][b]concat=n=3:v=0:a=1[o]', '-map', '[o]', '-ac', '1', out], check=True)
    return 'B5ab'

T = lambda *ts: [(x, f'{AU}/sfx_tap.wav', 0.35) for x in ts]
base = dict(
    id='GEO_BOFU_A3_07', fmt='UGC', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.08,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Paga 2, lleva 3:', 'tres piedras, cero frascos'),
                   line='Tres piedras, y cero frascos para la casa.', sfx=[(0.35, f'{AU}/sfx_thud.wav', 0.6), (0.45, f'{AU}/sfx_glint.wav', 0.3)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Una piedra,', 'cero frascos'),
                   line='Este año dejé de comprar frascos.', sfx=[(0.9, f'{AU}/sfx_scratch.wav', 0.35)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Ya resolví los regalos', 'de Navidad 🎁'),
                   line='Ya resolví los regalos de Navidad, y no son frascos.', sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.25)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('¿Cuántos frascos', 'compraste este año?'),
                   line='Haz la cuenta: ¿cuántos frascos compraste este año?', sfx=T(0.3, 0.5, 0.7, 0.9, 1.1, 1.3, 1.5, 1.7)),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Tres piedras y cero frascos para toda la casa.', head='3 piedras · 0 frascos',
             sfx=[(0.45, f'{AU}/sfx_thud.wav', 0.5)]),
        dict(key='B1b', vo='B1b', dur=vd('B1b'), line='Una para mí, una para mi esposo, y otra para mi hija.', sfx=T(0.45, 1.3, 2.35)),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Paga dos, lleva tres.', head='Paga 2 lleva 3'),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Envío gratis, y la pagas cuando te llegue.'),   # sin titular: repetiría el subtítulo
        dict(key='B4', vo='B4', dur=vd('B4'), line='Y tiene catorce días de garantía.', sfx=[(0.45, f'{AU}/sfx_thud.wav', 0.5)]),
        dict(key='B5', vo='HB', dur=vd('HB'), line='Este año dejé de comprar frascos.', head='Chao frascos 👋', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.35)]),
        dict(key='B6', vo='K4', dur=vd('K4', 0.5), line='Este lote se está yendo rápido. Asegura la tuya antes de que se agote.'),
    ],
    cta=dict(row='B6', delay=0.2, l1='ÚLTIMAS UNIDADES DEL LOTE', l2='Asegura la tuya'),
)
ha = copy.deepcopy(base); ha['body'] = [r for r in ha['body'] if r['key'] != 'B1']
ha['body'][4] = dict(key='B5', vo=b5ab(), dur=vd('B5ab'), line='Este año dejé de comprar frascos. Y los frascos, directo al reciclaje.', head='Chao frascos 👋',
                     sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.35)])
hb = copy.deepcopy(base)
hb['body'][5] = dict(key='B5', vo='B5h', dur=vd('B5h'), line='Y los frascos, directo al reciclaje.', head='Chao frascos 👋', sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.35)])
k2 = copy.deepcopy(base); k2['fmt'] = 'UGC_K2'
k2['body'][-1] = dict(key='B6', vo='K2', dur=vd('K2', 0.5), line='Regala algo que sí se usa, todos los días: GEODA. Paga dos, lleva tres, y repártelas en Navidad.')
k2['cta'] = dict(row='B6', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def build_shots(cfg, hk):
    T_ = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    m = lambda n: f'{M3}/m3_a307_{n}.mp4'; k = lambda n: f'{HF}/{n}_0.mp4'
    d.setdefault('B1', vd('B1'))   # en HA no va B1
    sh = {
        'HA': [B.shot(T_, f's37_ha_{d["HA"]:.2f}', m('ha'), d['HA'], z0=1.0, z1=1.02) + ([(0, 560, 1080, 1700)],)],
        'HB': [B.shot(T_, f's37_hb_{d["HB"]:.2f}', k('k_i7_recibo2'), d['HB'], ss=2.2, z0=1.16, z1=1.22, fy=0.0) + ([(150, 530, 820, 1050)],)],
        'HC': [B.shot(T_, f's37_hc_{d["HC"]:.2f}', k('k_i7_regalos2'), d['HC'], ss=1.8, z0=1.12, z1=1.18, fy=0.0) + ([(150, 560, 820, 1150)],)],
        'HD': [B.shot(T_, f's37_hd_{d["HD"]:.2f}', m('hd'), d['HD'], z0=1.0, z1=1.02) + ([(0, 600, 1080, 1700)],)],
        # B1: tres piedras que caen y frascos que salen volando (el mismo 3D del hook A; en HA no va B1)
        'B1': [B.shot(T_, f's37_b1_{d["B1"]:.2f}', m('ha'), d['B1'], speed=0.78, z0=1.02, z1=1.08) + ([(0, 620, 1080, 1700)],)],
        'B1b': [B.shot(T_, f's37_b1b_{d["B1b"]:.2f}', m('b1b'), d['B1b'], z0=1.0, z1=1.02) + ([(0, 980, 1080, 1750)],)],
        'B2': [B.shot(T_, f's37_b2_{d["B2"]:.2f}', TRES, d['B2'], ss=0.2, z0=1.0, z1=1.1, fy=0.6) + ([(30, 560, 1050, 1500)],)],
        'B3': [B.shot(T_, f's37_b3_{d["B3"]:.2f}', k('k_i7_puerta'), d['B3'], ss=1.6, z0=1.18, z1=1.24, fy=0.0) + ([(150, 650, 840, 1400)],)],
        'B4': [B.shot(T_, f's37_b4_{d["B4"]:.2f}', m('b4'), d['B4'], z0=1.0, z1=1.02) + ([(0, 640, 1080, 1800)],)],
        'B5': [B.shot(T_, f's37_b5_{d["B5"]:.2f}', k('k_i7_reciclaje2'), d['B5'], ss=0.0, speed=min(1.0, 4.9 / d['B5']), z0=1.1, z1=1.16, fy=0.0) + ([(150, 480, 840, 1060)],)],
    }
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B6'] = [B.shot(T_, f's37_b6nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B6'] = [B.shot(T_, f's37_b6k4_{dd:.2f}', m('k4'), dd, z0=1.0, z1=1.02) + ([(0, 640, 1080, 1750)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': ha, 'HB': hb, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
