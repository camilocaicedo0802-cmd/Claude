#!/usr/bin/env python3
"""GEO-TOFU-A5-01 · Demo de producto · ~29-32 s · CTA principal K3 'Llévala hoy' + alterno K2 Navidad (Black Friday ya terminó).
Voz en off: Paula (M), Gemini TTS gemini-3.8-flash-tts, voz Laomedeia, una sola toma (vo/narr.wav), frases verificadas.
Sin caras en todo el video (manos y planos del cuello hacia abajo): no hay labios que sincronizar.
Versiones: HA y HB (hooks del brief) con K3; HC y HD (hooks nuevos) con K2.
Piezas locales (mg501.py): sellos de hora, reloj 7->3 del hook A, botón Comprar del cierre K3 y cierre de Navidad con producto real."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import mg501 as M
OUT = f'{G}/a501'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A5_01', fmt='DEMO', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA', 0.2), subs=True, text=('Mi camisa negra', 'después de 8 horas'),
                   line='Me puse la piedra a las 7. Mira mi camisa negra a las 3.', sfx=[(0.0, f'{AU}/sfx_clock.wav', 0.30)],
                   # tiempos reales de HA_t.wav; 'a las 7' va como una sola ficha para que el subtítulo corte al final de la frase
                   words=[('Me', 0.02, 0.17), ('puse', 0.17, 0.40), ('la', 0.40, 0.50), ('piedra', 0.50, 0.85), ('a las 7', 0.85, 1.25),
                          ('Mira', 1.59, 1.85), ('mi', 1.85, 1.97), ('camisa', 1.97, 2.35), ('negra', 2.35, 2.65), ('a las 3', 2.65, 3.33)]),
        'HB': dict(vo='HB', dur=vd('HB', 0.17), subs=False, text=('¿Cuántas camisas', 'blancas has botado?'),
                   line='¿Cuántas camisas blancas has botado por la mancha amarilla?', sfx=[(0.35, f'{AU}/sfx_thud.wav', 0.30), (1.7, f'{AU}/sfx_thud.wav', 0.25)]),
        'HC': dict(vo='HC', dur=vd('HC', 0.2), subs=False, text=('Estreno camisa negra', '¡y no la pienso manchar!'),
                   line='Este diciembre estreno camisa negra... y no la pienso manchar.', sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.30)]),
        # el texto del hook ya dice la primera frase: el subtítulo solo muestra '¿La razón?' (tiempos medidos en HD_t.wav)
        'HD': dict(vo='HD', dur=vd('HD', 0.15), subs=True, text=('Me cambié de camisa', '3 veces antes de salir'),
                   line='Me cambié de camisa tres veces antes de salir. ¿La razón?', words=[('¿La', 2.91, 3.10), ('razón?', 3.10, 3.60)],
                   sfx=[(0.75, f'{AU}/sfx_thud.wav', 0.30), (2.2, f'{AU}/sfx_thud.wav', 0.28)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Mi desodorante me dejaba rayas blancas en la ropa negra.', icon='😩', icon_x=800,
             sfx=[(0.15, f'{AU}/sfx_scratch.wav', 0.25)]),
        dict(key='B2', vo='B2', dur=vd('B2', 0.2), line='Y manchas amarillas en las camisas blancas.', sub_y=640,   # la mancha queda libre
             sfx=[(0.1, f'{AU}/sfx_error.wav', 0.18)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='Probé una piedra mineral que se usa como desodorante, sin perfume.', sub_y=440,   # encima del producto
             sfx=[(0.5, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B4', vo='B4', dur=vd('B4'), line='Siete de la mañana: la mojo, la paso y me pongo la camisa negra.', sub_y=520,
             words=[('Siete', 0.12, 0.45), ('de', 0.45, 0.55), ('la mañana', 0.55, 1.08), ('la mojo', 1.26, 1.87), ('la paso', 2.03, 2.58),
                    ('y', 2.74, 2.85), ('me', 2.85, 3.00), ('pongo', 3.06, 3.35), ('la', 3.35, 3.45), ('camisa', 3.45, 3.75), ('negra', 3.75, 3.98)],
             sfx=[(0.0, f'{AU}/sfx_chime.wav', 0.22), (1.2, f'{AU}/sfx_drip.wav', 0.40)]),
        dict(key='B5', vo='B5', dur=vd('B5', 0.1), line='Bus, oficina, almuerzo al sol.',
             words=[('Bus', 0.12, 0.70), ('oficina', 0.87, 1.42), ('almuerzo', 1.56, 1.98), ('al', 1.98, 2.10), ('sol', 2.10, 2.40)]),
        dict(key='B6', vo='B6', dur=vd('B6', 0.3), line='Tres de la tarde. Mira por dentro.',
             words=[('Tres', 0.12, 0.35), ('de', 0.35, 0.45), ('la tarde', 0.45, 0.90), ('Mira', 1.08, 1.35), ('por', 1.35, 1.50), ('dentro', 1.50, 1.92)], sfx=[(0.0, f'{AU}/sfx_chime.wav', 0.22)]),
        dict(key='B7', vo='B7', dur=vd('B7', 0.55), line='¡Ni una raya blanca!', icon='✅', icon_x=800, sfx=[(0.35, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B8', vo='K3', dur=vd('K3', 0.9), line='Se llama GEODA. Pruébala: pídela hoy y la pagas cuando te llegue.',
             sfx=[(2.0, f'{AU}/sfx_tap.wav', 0.5), (3.7, f'{AU}/sfx_tap.wav', 0.5)]),
    ],
    cta=dict(row='B8', delay=0.2, l1='LLÉVALA HOY', l2='Pagas al recibir'),
)
K2A = 3.65   # 'Se llama GEODA: una piedra que sí se usa todos los días.' termina en 3,53 s de K2_t.wav
k2 = copy.deepcopy(base); k2['fmt'] = 'DEMO_K2'
k2['body'][-1] = dict(key='B8', vo='K2', dur=vd('K2', 0.6), sfx=[(K2A, f'{AU}/sfx_glint.wav', 0.3)], sub_y=600,   # arriba de la piedra, con margen
                      line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.')
k2['cta'] = dict(row='B8', delay=K2A, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def build_shots(cfg, hk):
    T = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    S = lambda name, src, dur, **kw: B.shot(T, f's51_{name}_{dur:.2f}', src, dur, **kw)
    # --- hooks
    hb_src = M.splice(k('k_a5_hb'), [(0.0, 1.45), (2.45, 3.75)], f'{T}/hb_splice.mp4')        # sin el tiempo muerto entre las dos tandas de camisas
    hd_src = M.splice(k('k_a5_hd'), [(0.0, 1.6), (2.55, 5.0)], f'{T}/hd_splice.mp4')        # tres camisas seguidas
    # --- cuerpo
    b1_src = M.vaiven(k('k_a5_b1'), 0.0, 1.45, f'{T}/b1_vaiven.mp4')       # desde 1,7 s Kling vuelve la raya una mancha blanca maciza
    rev = M.reverso(f'{KIT}/broll/k_tapa_0.mp4', 0.3, 2.7, f'{T}/tapa_rev.mp4')   # la mano destapa la piedra a contraluz
    r3 = 2.05
    a4, b4 = 1.93, 0.75                                                      # 'Siete de la mañana: la mojo,' / 'la paso' / 'y me pongo la camisa negra'
    c5a, c5b = 0.74, 0.75                                                    # 'Bus,' / 'oficina,' / 'almuerzo al sol.'
    a6 = 0.98                                                                # 'Tres de la tarde.' / 'Mira por dentro.'
    B4 = [S('b4a', f'{KIT}/broll/k_grifo_m_0.mp4', a4, ss=0.3, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],),
          S('b4b', k('k_a5_apl2'), b4, ss=0.1, z0=1.0, z1=1.03) + ([],),     # solo 0,1-0,85 s: la punta sigue oculta bajo el brazo y la piel limpia
          S('b4c', k('k_a5_cam'), d['B4'] - a4 - b4, ss=0.1, z0=1.0, z1=1.04) + ([],)]
    B4 = [M.badge(s, '7:00 a. m.', 7, pop=(i == 0)) for i, s in enumerate(B4)]
    B5 = [M.badge(S('b5a', k('k_a5_bus'), c5a, ss=0.4, z0=1.02, z1=1.06) + ([],), '8:00', 8),
          M.badge(S('b5b', k('k_a5_ofi'), c5b, ss=0.2, z0=1.0, z1=1.04) + ([],), '11:00', 11),
          M.badge(S('b5c', k('k_a5_alm'), d['B5'] - c5a - c5b, ss=0.5, z0=1.0, z1=1.05) + ([],), '1:00 ☀️', 13)]
    B6 = [M.badge(S('b6a', k('k_a5_ofi'), a6, ss=1.9, z0=1.04, z1=1.08) + ([],), '3:00 p. m.', 15),
          M.badge(S('b6b', k('k_a5_b6'), d['B6'] - a6, ss=0.25, z0=1.0, z1=1.06) + ([],), '3:00 p. m.', 15, pop=False)]
    if cfg['fmt'].endswith('K2'):
        xm = M.xmas(f'{T}/xmas_ec_bow.mp4')
        nav = M.bajar(k('k_d3_hc'), f'{T}/d3_hc_bajo.mp4', 230)             # GEODA con moño (A3-03), 230 px más abajo: el subtítulo va arriba, lejos de la piedra
        cta = [S('b8nav_a', nav, K2A, ss=0.2, z0=1.0, z1=1.04, fx=0.5, fy=0.2) + ([(230, 690, 860, 1800)],),
               S('b8nav_b', xm, d['B8'] - K2A, z0=1.0, z1=1.1, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    else:
        ck = f'{T}/cta_k3.mp4'
        if not os.path.exists(ck) or B.dur_of(ck) < d['B8']:
            M.cta_k3(d['B8'] + 0.3, ck)
        cta = [S('b8k3', ck, d['B8'], z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620), (300, 720, 780, 860)],)]
    ha = S('ha', k('k_a5_ha'), d['HA'], ss=0.0, z0=1.0, z1=1.05) + ([],)
    return {
        'HA': [M.ha_clock(ha, 2.5, 3.1, cy=770, r=120)],                                  # gira a las 3 cuando la voz dice 'a las tres'
        'HB': [S('hb', hb_src, d['HB'], speed=0.95, z0=1.0, z1=1.05) + ([],)],                 # (en 3,8 s del clip la caneca cambia de forma: no se usa)
        'HC': [S('hc', k('k_a5_hc'), d['HC'], ss=0.9, speed=1.08, z0=1.0, z1=1.05) + ([],)],
        'HD': [S('hd', hd_src, d['HD'], z0=1.0, z1=1.04) + ([],)],
        'B1': [S('b1', b1_src, d['B1'], z0=1.0, z1=1.08, fx=0.55, fy=0.5) + ([(380, 640, 800, 1230)],)],   # caja = las rayas (el ícono no las tapa)
        'B2': [S('b2', k('k_a5_b2'), d['B2'], ss=0.2, z0=1.0, z1=1.04) + ([],)],
        'B3': [S('b3a', rev, r3, z0=1.0, z1=1.05) + ([(300, 420, 800, 1480)],),
               S('b3b', k('k_a9_b2'), d['B3'] - r3, ss=0.2, z0=1.08, z1=1.14, fx=0.48, fy=0.3) + ([(240, 520, 860, 1560)],)],
        'B4': B4, 'B5': B5, 'B6': B6,
        'B7': [S('b7', k('k_a5_b7'), d['B7'], ss=0.3, z0=1.0, z1=1.06) + ([],)],
        'B8': cta,
    }

def entrega(mp4):
    """Audio de entrega: loudnorm en dos pasadas (I=-14, TP=-1.5, lineal) + limitador sin subir nivel. Devuelve los LUFS finales."""
    import subprocess, json, re
    def medir(f, extra=''):
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', f'{extra}loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-vn', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        return json.loads(e[e.rindex('{'):e.rindex('}') + 1])
    m = medir(mp4); tmp = mp4.replace('.mp4', '_ln.mp4')
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,alimiter=limit=0.84:level=disabled")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, mp4); f = medir(mp4); print('  LUFS', m['input_i'], '->', f['input_i'], 'TP', f['input_tp'])
    return float(f['input_i'])

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = plan[hk]; print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        entrega(B.build(cfg, hk, build_shots(cfg, hk)))
