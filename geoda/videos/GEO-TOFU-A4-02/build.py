#!/usr/bin/env python3
"""GEO-TOFU-A4-02 · Street interview · ~30-32 s · CTA principal K2 Navidad (Black Friday ya terminó) + alterno K5 contraentrega.
Calle de Medellín, micrófono de mano. Presentadora (M, ~30, paisa; voz Pulcherrima), entrevistada del centro comercial (Despina),
estudiante con mochila (Zubenelgenubi) y señora del mercado (Gacrux): Gemini TTS gemini-3.1-flash-tts-preview (el 3.8 no tenía
cupo: todo el video con el mismo modelo, regla 47), una toma por personaje. La voz se mandó como audio a WAN 3.0
reference-to-video (una toma por escena; las entrevistadas, una toma con sus dos frases): cada frase usa el audio DE SU PROPIO
clip (voz y labios salen juntos) y se verificó transcribiéndola sola.
Regla 41: los hooks abren con el plano completo (presentadora + entrevistado); solo ella mueve los labios. WAN hace que quien
escucha abra la boca al final de la pregunta: en el HA y el HD esas décimas van con un acercamiento a la presentadora
(misma toma, sus labios siguen sincronizados) y el entrevistado queda fuera de cuadro.
Producto real: la GEODA en la mano (imagen con las fotos reales + Kling, etiqueta revisada cuadro a cuadro), la demostración
del kit (grifo, axila, tapa) y los cierres reales (GEODA con moño de Navidad / domicilio + baño).
Versiones: HA y HB con K2 Navidad; HC y HD (hooks nuevos: la bolsa de la farmacia y la factura larguísima) con K5."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = f'{G}/a402'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU = f'{G}/hf', f'{G}/audio'
VO = f'{AQUI}/vo'
KIT = f'{G}/kit' if os.path.isdir(f'{G}/kit') else '/home/user/Claude/geoda/kit'
XMAS = f'{G}/a202/tmp/xmas_ec_bow.mp4'
AMB = f'{OUT}/amb'   # ambiente de calle (Epidemic Sound vía Higgsfield, una descarga por versión)
K2V = os.environ.get('A402_K2', 'K2')   # K2tmp / K5tmp = toma provisional ('Geuda') mientras se regraba el cierre
K5V = os.environ.get('A402_K5', 'K5')

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

# (clip, inicio de la voz en el clip): la voz de cada fila es el audio de su clip desde ese punto (vo/cortes_clips.json)
CL = {'HA': ('w42_ha', 0.25), 'HB': ('w42_hb2', 0.33), 'HC': ('w42_hc', 0.40), 'HD': ('w42_hd2', 0.20),
      'B1': ('w42_e1', 0.18), 'B2': ('w42_e2', 0.15), 'B3': ('w42_e3', 0.27), 'B4': ('w42_b4', 0.16),
      'B5': ('w42_e2', 4.84), 'B7': ('w42_e1', 4.06)}

base = dict(
    id='GEO_TOFU_A4_02', fmt='STREET', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_805.mp3', music_vol=0.07,
    hooks={
        'HA': dict(vo='HA', dur=round(B.dur_of(f'{VO}/HA_t.wav') + 0.02, 2), subs=False, text=('¿Cuántos desodorantes', 'compras al año?'),   # v2: termina con la pregunta (clip 0,23-2,44)
                   line='¿Cuántos desodorantes se compra usted en un año?'),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('¿Cuánto gastas en', 'desodorante al año? $$$'),
                   line='¿Cuánta plata se le va en desodorante al año?'),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('¿Y todo eso', 'te dura cuánto? 😬'),
                   line='¡Uy! ¿Y todo eso le dura cuánto?'),
        'HD': dict(vo='HD', dur=round(B.dur_of(f'{VO}/HD_t.wav') + 0.02, 2), subs=False,   # termina con la palabra (sin cuadros callada)
                    text=('Apuesto a que no sabes', 'cuántos compras al año'),
                   line='Le apuesto a que no sabe cuántos desodorantes compra al año.'),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Uff, como uno al mes.'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='Yo como dos al mes, sudo mucho.'),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Nunca lo había contado.'),
        dict(key='B4', vo='B4', dur=vd('B4', 0.1), line='¿Y si le digo que esta piedra le dura un año?', sub_y=300,   # sin titular (repetía la voz); subtítulo arriba, lejos de la piedra
             sfx=[(1.09, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='¿Una piedra? ¡No le creo!'),
        dict(key='B6', vo='B6', dur=vd('B6'), line='Se moja, se pasa y se guarda seca.', sfx=[(0.05, f'{AU}/sfx_drip.wav', 0.4)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='Ahora sí quiero hacer la cuenta.', sfx=[(0.35, f'{AU}/sfx_type.wav', 0.3)]),
        dict(key='B8', vo=K2V, dur=vd(K2V, 0.5), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.'),
    ],
    cta=dict(row='B8', delay=0.2, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3'),
)
k5 = copy.deepcopy(base); k5['fmt'] = 'STREET_K5'
k5['body'][-1] = dict(key='B8', vo=K5V, dur=vd(K5V, 0.6), line='Se llama GEODA, y no pagas nada ahora: la pagas cuando te llegue a la casa.')
k5['cta'] = dict(row='B8', delay=0.2, l1='LA PAGAS AL RECIBIR', l2='No pagas nada ahora')

# cajas protegidas (cabezas con pelo, micrófono, producto) en 1080x1920
BOX = {'HA': [(0, 560, 1080, 1100)], 'HA2': [(0, 540, 800, 1350)], 'HB': [(0, 820, 1080, 1320)], 'HC': [(0, 760, 1080, 1160)],
       'HD': [(0, 520, 1080, 920)], 'HD2': [(150, 480, 1080, 1450)], 'E1': [(200, 480, 880, 1250)], 'E2': [(200, 420, 880, 1250)],
       'E3': [(200, 420, 900, 1250)], 'P': [(180, 620, 820, 1150)], 'MANO': [(280, 400, 860, 1700)]}

def split_at(wav, lo=0.35, hi=0.7):
    """Mitad de la pausa más larga entre el 35 % y el 70 % de la frase (corte entre 'todos los días.' y 'Regálala…')."""
    sys.path.insert(0, f'{G}/tools'); from pauses import segments
    sg = segments(wav, 0.06, 0.04); D = B.dur_of(wav)
    gaps = [(b0 - a1, (a1 + b0) / 2) for (a0, a1), (b0, b1) in zip(sg, sg[1:]) if lo * D < (a1 + b0) / 2 < hi * D]
    return max(gaps)[1] if gaps else D / 2

def build_shots(cfg, hk):
    T = TMP; d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    w = lambda k: f'{HF}/{CL[k][0]}_0.mp4'
    ss = lambda k: round(CL[k][1] - (0.02 if k.startswith('H') else 0.05), 2)   # la voz entra +0,02 (hook) / +0,05 (cuerpo)
    sh = {}
    # HA v2 (Camilo): sin el acercamiento final (la presentadora salía callada); el plano completo termina con la pregunta,
    # antes de que el entrevistado abra la boca (2,45 s del clip)
    sh['HA'] = [B.shot(T, f's42_ha_{d["HA"]:.2f}', w('HA'), d['HA'], ss=ss('HA'), z0=1.0, z1=1.04) + (BOX['HA'],)]
    sh['HB'] = [B.shot(T, f's42_hb_{d["HB"]:.2f}', w('HB'), d['HB'], ss=ss('HB'), z0=1.0, z1=1.05) + (BOX['HB'],)]
    sh['HC'] = [B.shot(T, f's42_hc_{d["HC"]:.2f}', w('HC'), d['HC'], ss=ss('HC'), z0=1.0, z1=1.05) + (BOX['HC'],)]
    a = 3.35 - ss('HD')
    sh['HD'] = [B.shot(T, 's42_hd_a', w('HD'), a, ss=ss('HD'), z0=1.0, z1=1.03) + (BOX['HD'],),
                B.shot(T, f's42_hd_b_{d["HD"]:.2f}', w('HD'), d['HD'] - a, ss=3.35, z0=2.3, z1=2.36, fx=0.168, fy=0.25, sharpen=True) + (BOX['HD2'],)]
    sh['B1'] = [B.shot(T, f's42_b1_{d["B1"]:.2f}', w('B1'), d['B1'], ss=ss('B1'), z0=1.0, z1=1.05) + (BOX['E1'],)]
    sh['B2'] = [B.shot(T, f's42_b2_{d["B2"]:.2f}', w('B2'), d['B2'], ss=ss('B2'), z0=1.0, z1=1.06) + (BOX['E2'],)]
    sh['B3'] = [B.shot(T, f's42_b3_{d["B3"]:.2f}', w('B3'), d['B3'], ss=ss('B3'), z0=1.0, z1=1.05) + (BOX['E3'],)]
    c = 1.09   # '¿Y si le digo que…' (busca en el bolso) | GEODA real en la mano: '…esta piedra le dura un año?'
    sh['B4'] = [B.shot(T, 's42_b4a', w('B4'), c, ss=ss('B4'), z0=1.0, z1=1.04) + (BOX['P'],),
                B.shot(T, f's42_b4b_{d["B4"]:.2f}', f'{HF}/k42_hand_0.mp4', d['B4'] - c, ss=0.2, z0=1.0, z1=1.0) + (BOX['MANO'],)]
    sh['B5'] = [B.shot(T, f's42_b5_{d["B5"]:.2f}', w('B5'), d['B5'], ss=ss('B5'), z0=1.04, z1=1.1) + (BOX['E2'],)]
    g1, g2 = 0.95, 0.75   # 'se moja' | 'se pasa' | 'y se guarda seca'
    sh['B6'] = [B.shot(T, 's42_b6a', f'{KIT}/broll/k_grifo_m_0.mp4', g1, ss=0.3, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],),
                B.shot(T, 's42_b6b', f'{HF}/k_p10_axila_0.mp4', g2, ss=0.2, z0=1.0, z1=1.06, fy=0.5) + ([(150, 520, 1000, 1500)],),
                B.shot(T, f's42_b6c_{d["B6"]:.2f}', f'{KIT}/broll/k_tapa_0.mp4', d['B6'] - g1 - g2, ss=0.3, z0=1.0, z1=1.1) + ([(300, 520, 780, 1460)],)]
    sh['B7'] = [B.shot(T, f's42_b7_{d["B7"]:.2f}', w('B7'), d['B7'], ss=ss('B7'), z0=1.03, z1=1.08) + (BOX['E1'],)]
    dd = cfg['body'][-1]['dur']
    if cfg['fmt'].endswith('K5'):
        sh['B8'] = [B.shot(T, 's42_b8dom', f'{HF}/k_a9_dom_0.mp4', 2.2, ss=1.2, z0=1.0, z1=1.06) + ([(380, 520, 1080, 1520)],),
                    B.shot(T, f's42_b8ec_{dd:.2f}', f'{KIT}/producto/endcard_bano_anim.mp4', dd - 2.2, z0=1.0, z1=1.08, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    else:   # 'Se llama GEODA: una piedra que sí se usa todos los días.' (baño) | 'Regálala esta Navidad…' (GEODA con moño)
        k = split_at(f'{VO}/{K2V}_t.wav') + 0.05
        sh['B8'] = [B.shot(T, f's42_b8ec_{k:.2f}', f'{KIT}/producto/endcard_bano_anim.mp4', k, z0=1.0, z1=1.06, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],),
                    B.shot(T, f's42_b8nav_{dd:.2f}_{k:.2f}', XMAS, dd - k, z0=1.0, z1=1.1, fx=0.5, fy=0.62) + ([(320, 940, 880, 1620)],)]
    return sh

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k5, 'HD': k5}
    for hk in sys.argv[1:] or list(plan):
        cfg = copy.deepcopy(plan[hk]); cfg['sfx'] = {hk: [(0.0, f'{AMB}/amb_calle_{hk}.mp3', 0.30)]}
        # v2 (Camilo): las 4 versiones a 1,2x (imagen y voz juntas, sin cambiar el tono); el texto del hook sigue hasta el s3 real
        cfg.update(speed=1.2, hook_text_until=3.6, version=2)
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        B.build(cfg, hk, build_shots(cfg, hk))
