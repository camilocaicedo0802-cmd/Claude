#!/usr/bin/env python3
"""GEO-TOFU-A11-01 · UGC con avatar IA (mamá) · ~26-31 s · CTA principal K7 '1 piedra = 1 año' + alterno K2 Navidad (1-24 dic).
Sin precios, sin edades, sin rótulo IA (reglas de Camilo). El menor siempre vestido (uniforme), sin planos del cuerpo.
Voz en off: Patricia, mamá (M), Gemini TTS gemini-3.8-flash-tts, voz Sulafat, una sola toma (reglas 47 y 51).
Patricia y Samuel nunca hablan a cámara: labios cerrados en todos los tramos usados (regla 45).
El brief repite el hook A en el primer plano (HA = B1): en HA no va B1 (regla 38).
Hook B: el brief dice 'mi hija' y el cuerpo 'mi hijo'; se grabó 'mi hijo' para que sea un solo personaje (HBx_t.wav = 'mi hija', por si se pide).
v2 (Camilo, 2-dic): SIN MOTION GRAPHICS (regla 53): el cierre K7 ya no es 3D; es la GEODA real junto a la pila de frascos vacíos.
Planos: Kling (mamá: camiseta del colegio, cocina, frasco genérico, baño con el hijo, café; hijo: maleta y puerta), producto real
(GEODA a contraluz del A1-09, grifo y tapa del kit) y cierres: GEODA real junto a los frascos vacíos / GEODA real con moño (Navidad)."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/geo_tofu_a11_01'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'
K7 = f'{TMP}/k7_real.mp4'                      # v2 (regla 53, sin motion graphics): baño con frascos vacíos (Kling) + GEODA real (endcard_anim.py)
XMAS = f'{TMP}/xmas_ec_bow.mp4'                # fondo k_p_xmas (A2-02) en ida y vuelta + endcard_anim.py + moño (ver NOTAS.md)
B4A = f'{TMP}/b4a_slow.mp4'                    # k11_b4 0-0,72 s a 0,6x con interpolación (después aparece una tapa inventada); ver NOTAS.md

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

T = lambda *ts: [(x, f'{AU}/sfx_tap.wav', 0.3) for x in ts]
base = dict(
    id='GEO_TOFU_A11_01', fmt='UGC', version=2, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, hook_maxw=840, text=('Mi hijo empezó a sudar', 'y no sabía qué ponerle'),
                   line='Mi hijo empezó a sudar y yo no sabía qué ponerle.', sfx=[(0.05, f'{AU}/sfx_1490.mp3', 0.3)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, hook_maxw=700, hook_cx=570, text=('El primer desodorante', 'de mi hijo'),
                   line='Este fue el primer desodorante de mi hijo.', sfx=[(0.1, f'{AU}/sfx_glint.wav', 0.35)]),
        # hooks nuevos para el CTA alterno (Navidad): escenas distintas al cuerpo y a los otros hooks (regla 42)
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, hook_maxw=820, text=('El cuarto de mi hijo', 'empezó a oler diferente 😬'),
                   line='El cuarto de mi hijo empezó a oler... diferente.', sfx=[(0.05, f'{AU}/sfx_1490.mp3', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, hook_maxw=820, text=('Esta Navidad le regalo', 'una piedra a mi hijo 🎁'),
                   line='Esta Navidad le voy a regalar una piedra a mi hijo.', sfx=[(0.2, f'{AU}/sfx_chime.wav', 0.25)]),
    },
    body=[
        dict(key='B1', vo='HA', dur=vd('HA'), line='Mi hijo empezó a sudar y yo no sabía qué ponerle.'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='No quería algo con perfume fuerte.'),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Descubrí una piedra mineral que se usa como desodorante. Sencilla.',
             sfx=[(0.5, f'{AU}/sfx_glint.wav', 0.35)]),
        # B4 va en dos filas (misma frase, cortada en su pausa) para que cada subtítulo se ubique según su plano
        dict(key='B4', vo='B4a', dur=vd('B4a'), line='Le enseñé:'),
        dict(key='B4b', vo='B4b', dur=vd('B4b'), line='se moja la piedra, no la axila.', sfx=[(0.1, f'{AU}/sfx_drip.wav', 0.4)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Ahora lo hace solo antes del colegio.'),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Y ya no tengo que recordarle nada.', icon='🙌', icon_x=520),
        dict(key='B7', vo='B7', dur=vd('B7'), line='Su primer desodorante fue una piedra.'),
        dict(key='B8', vo='K7', dur=vd('K7', 0.5), line='Se llama GEODA: una piedra te dura un año. Toca el link, y haz la cuenta.',
             sfx=T(*[0.5 + 0.28 * i for i in range(6)])),
    ],
    cta=dict(row='B8', delay=0.2, l1='1 PIEDRA = 1 AÑO', l2='Ahorra vs desodorante'),
)
ha = copy.deepcopy(base); ha['body'] = [r for r in ha['body'] if r['key'] != 'B1']      # regla 38: la frase va solo en el hook
k2 = copy.deepcopy(base); k2['fmt'] = 'UGC_K2'
k2['body'][-1] = dict(key='B8', vo='K2', dur=vd('K2', 0.5), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.',
                      sfx=[(0.3, f'{AU}/sfx_chime.wav', 0.25)])
k2['cta'] = dict(row='B8', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def build_shots(cfg, hk):
    T_ = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    d.setdefault('B1', vd('HA'))
    sh = {
        # hooks: 40 % de arriba libre para el título; cajas = cabeza (con pelo), producto
        'HA': [B.shot(T_, f's11_ha_{d["HA"]:.2f}', k('k11_ha'), d['HA'], ss=1.4, z0=1.0, z1=1.04, fy=0.0) + ([(170, 555, 630, 1090)],)],
        'HB': [B.shot(T_, f's11_hb_{d["HB"]:.2f}', k('k11_hb2'), d['HB'], ss=2.2, z0=1.15, z1=1.18, fx=1.0, fy=0.0)
               + ([(410, 555, 800, 970), (0, 300, 195, 1300), (350, 1090, 610, 1610)],)],
        'HC': [B.shot(T_, f's11_hc_{d["HC"]:.2f}', k('k11_hc'), d['HC'], ss=0.0, z0=1.0, z1=1.03, fy=0.0) + ([(90, 620, 820, 1320)],)],
        'HD': [B.shot(T_, f's11_hd_{d["HD"]:.2f}', k('k11_hd'), d['HD'], ss=0.3, z0=1.0, z1=1.03, fy=0.0)
               + ([(280, 680, 780, 1310), (590, 940, 1080, 1500)],)],
        'B1': [B.shot(T_, f's11_b1_{d["B1"]:.2f}', k('k11_b1'), d['B1'], ss=1.2, z0=1.25, z1=1.29, fy=1.0) + ([(280, 560, 740, 1130)],)],
        'B2': [B.shot(T_, f's11_b2_{d["B2"]:.2f}', k('k11_b2'), d['B2'], ss=2.3, z0=1.2, z1=1.24, fy=1.0) + ([(220, 470, 760, 1010)],)],
        'B3': [B.shot(T_, f's11_b3_{d["B3"]:.2f}', k('k_a9_b2'), d['B3'], ss=0.3, z0=1.0, z1=1.08, fy=0.0) + ([(240, 545, 1000, 1700)],)],
        # 'Le enseñé:' (mamá e hijo en el baño) | 'se moja la piedra, no la axila' (grifo real del kit)
        'B4': [B.shot(T_, f's11_b4a_{d["B4"]:.2f}', B4A, d['B4'], z0=1.15, z1=1.18, fx=0.6, fy=1.0)
               + ([(0, 250, 330, 720), (600, 200, 1080, 760), (590, 720, 800, 1090)],)],
        'B4b': [B.shot(T_, f's11_b4b_{d["B4b"]:.2f}', f'{KIT}/broll/k_grifo_m_0.mp4', d['B4b'], ss=0.3, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],)],
        'B5': [B.shot(T_, f's11_b5_{d["B5"]:.2f}', k('k11_b5'), d['B5'], ss=2.0, z0=1.0, z1=1.04, fy=0.3) + ([(450, 750, 1080, 1100)],)],
        # B6: sin acercar (la taza tapa la boca); subtítulo e ícono van arriba, en la pared libre
        'B6': [B.shot(T_, f's11_b6_{d["B6"]:.2f}', k('k11_b6'), d['B6'], ss=0.25, z0=1.0, z1=1.04, fy=0.0) + ([(300, 735, 770, 1460)],)],
        'B7': [B.shot(T_, f's11_b7_{d["B7"]:.2f}', f'{KIT}/broll/k_tapa_0.mp4', d['B7'], ss=0.3, z0=1.0, z1=1.1) + ([(300, 520, 780, 1460)],)],
    }
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K2'):
        sh['B8'] = [B.shot(T_, f's11_b8nav_{dd:.2f}', XMAS, dd, z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    else:
        sh['B8'] = [B.shot(T_, f's11_b8k7r_{dd:.2f}', K7, dd, z0=1.0, z1=1.15, fx=0.3, fy=0.75) + ([(120, 900, 1080, 1560)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': ha, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
