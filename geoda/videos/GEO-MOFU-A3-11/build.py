#!/usr/bin/env python3
"""GEO-MOFU-A3-11 · Rueda de prensa con un doctor (pedido especial de Camilo, 2-dic) · ~44-47 s · CTA principal K5 Paga contraentrega
+ alterno K2 Navidad.
El doctor es un personaje hecho con IA (cara: kit/personajes/doctor/doctor_ref.png, imagen IA que entregó Camilo). Por eso el video
no lleva rótulo en pantalla (v2, decisión de Camilo): al publicar se activa la etiqueta de IA de Meta/TikTok. Solo dice datos con sustento (sin 'tóxico', sin 'sin químicos', sin '100 % natural',
sin parabenos: la lista de ingredientes de GEODA no está confirmada). El doctor habla de la categoría (piedra de alumbre); el nombre de
la marca y la oferta los dice una voz de marca, no el doctor.
Voces Gemini TTS (regla 51), una toma por personaje: doctor Rasalgethi (3.1-flash-tts-preview; la cuota del 3.8 estaba agotada),
periodista (M) Aoede (3.8-flash-tts), periodista (H) Orus (3.1-flash-tts-preview), voz de marca Sulafat (3.1-flash-tts-preview).
Labios: alibaba/wan-3.0/reference-to-video con la voz del doctor (wan_audio/a_doc.wav = D1, D4, D6, D10 · a_doc2.wav = D6, D8, D10
desde un segundo ángulo); se usan D1 y D4 de la toma 1 y D6, D8 y D10 de la toma 2 (en la toma 1 sonreía mostrando los dientes).
Hooks: un periodista de espaldas pregunta con el micrófono (su boca no se ve); el doctor escucha con la boca cerrada (Kling).
Versiones: HA y HB con K5; HC y HD (hooks nuevos) con K2."""
import os, sys, copy, json
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{AQUI}/../GEO-TOFU-A5-01')
import mg501 as M
OUT = f'{G}/a311'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'
BACT = f'{G}/hf/k311_bact_0.mp4'              # v2 (Camilo): b-roll real de bacterias en la piel al microscopio (Kling), en vez de la animación
S1 = json.load(open(f'{AQUI}/wan_audio/a_doc_ss.json'))    # dónde empieza cada frase en el clip WAN 1 (w311_doc)
S2 = json.load(open(f'{AQUI}/wan_audio/a_doc2_ss.json'))   # ... y en el clip WAN 2 (w311_doc2, segundo ángulo)
LEAD = 0.05                                                # la voz de cada fila del cuerpo arranca 0,05 s después del corte

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

SH = [(0.0, f'{AU}/sfx_shutter.wav', 0.35), (0.55, f'{AU}/sfx_shutter.wav', 0.28), (1.4, f'{AU}/sfx_shutter.wav', 0.3)]   # cámaras de los fotógrafos
base = dict(
    id='GEO_MOFU_A3_11', fmt='PRENSA', version=3, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False,   # v2: sin rótulo en pantalla (Camilo); al publicar se activa la etiqueta de IA de Meta/TikTok
    hook_text_until=3.0, music=f'{AU}/music_805.mp3', music_vol=0.06, cut_sfx_vol=0.14,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('¿Qué te echas en la axila', 'todos los días?'), hook_slots=[1110], hook_scale=0.72,   # v3: más pequeño y abajo (sobre los micrófonos), el doctor se ve completo
                   line='Doctor, ¿qué es lo que realmente nos echamos en la axila todos los días?', sfx=SH),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('¿Por qué la gente', 'se pasa a la piedra?'), hook_slots=[1120], hook_scale=0.85,   # v3 (Camilo): no tapar al doctor -> abajo, sobre el público
                   line='Doctor, ¿por qué tanta gente está cambiando el desodorante por una piedra?', sfx=SH),
        'HC': dict(vo='HC', dur=vd('HC', 0.45), subs=False, text=('¿El perfume en la axila', 'sirve de algo?'), hook_slots=[1130], hook_scale=0.72,   # v3: más pequeño y abajo
                   line='Doctor, ¿el perfume en la axila sirve de algo?', sfx=SH),
        'HD': dict(vo='HD', dur=vd('HD', 0.1), subs=False, text=('¿Lo que huele', 'no es el sudor?'), hook_slots=[360],
                   line='Doctor, ¿es verdad que lo que huele no es el sudor?', sfx=SH),
    },
    body=[
        dict(key='D1', vo='D1', dur=vd('D1'), line='Mire, el sudor casi no huele.'),
        dict(key='D2', vo='D2', dur=vd('D2'), line='El olor lo producen las bacterias que viven en la piel.', sub_y=440),   # la colonia de bacterias (abajo) queda libre
        dict(key='D3', vo='D3', dur=vd('D3'), line='Muchos desodorantes lo que hacen es taparlo con perfume.'),
        dict(key='D4', vo='D4', dur=vd('D4'), line='Y ese perfume es una de las causas más comunes de alergia por cosméticos.', sub_y=1190),
        dict(key='D5', vo='D5', dur=vd('D5'), line='Además, muchos dejan rayas blancas y manchas amarillas en la ropa.', sub_y=640,
             sfx=[(0.2, f'{AU}/sfx_scratch.wav', 0.2)]),
        dict(key='D6', vo='D6', dur=vd('D6'), line='La piedra de alumbre funciona distinto.'),
        dict(key='D7', vo='D7', dur=vd('D7'), line='Es un mineral, no tiene perfume, y ataca la bacteria que causa el olor, en vez de taparlo.', sub_y=440,
             sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='D8', vo='D8', dur=vd('D8'), line='Usted sigue sudando normal, pero ayuda a neutralizar el olor.'),
        dict(key='D9', vo='D9', dur=vd('D9', 0.15), line='Y no le mancha la ropa.', icon='✅', icon_x=820, sfx=[(0.3, f'{AU}/sfx_glint.wav', 0.3)]),
        dict(key='D10', vo='D10', dur=vd('D10', 0.2), line='Bien cuidada, una sola piedra le dura un año.'),
        dict(key='CT', vo='K5', dur=vd('K5', 0.9), line='Se llama GEODA. No pagas nada ahora: la pagas cuando te llegue.'),
    ],
    cta=dict(row='CT', delay=0.2, l1='PAGA CONTRAENTREGA', l2='Pagas cuando te llegue'),
)
K2A = 3.35   # 'Se llama GEODA: una piedra que sí se usa todos los días.' termina hacia 3,2 s de K2_t.wav
k2 = copy.deepcopy(base); k2['fmt'] = 'PRENSA_K2'
k2['body'][-1] = dict(key='CT', vo='K2', dur=vd('K2', 0.7), sfx=[(K2A, f'{AU}/sfx_glint.wav', 0.3)], sub_y=600,
                      line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.')
k2['cta'] = dict(row='CT', delay=K2A, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def build_shots(cfg, hk):
    T = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    S = lambda name, src, dur, **kw: B.shot(T, f's311_{name}_{dur:.2f}', src, dur, **kw)
    W1, W2 = k('w311_doc'), k('w311_doc2')
    b1 = M.vaiven(k('k_a5_b1'), 0.0, 1.45, f'{T}/b1_vaiven.mp4')          # rayas blancas (A5-01; después de 1,7 s la raya se vuelve mancha maciza)
    rev = M.reverso(f'{KIT}/broll/k_tapa_0.mp4', 0.3, 2.7, f'{T}/tapa_rev.mp4')   # la mano destapa la piedra real a contraluz
    a4, a5, a7 = 2.3, 2.0, 2.4
    if cfg['fmt'].endswith('K2'):
        nav = M.bajar(k('k_d3_hc'), f'{T}/d3_hc_bajo.mp4', 230)
        xm = M.xmas(f'{T}/xmas_ec_bow.mp4')
        cta = [S('ctnav_a', nav, K2A, ss=0.2, z0=1.0, z1=1.04, fx=0.5, fy=0.2) + ([(230, 690, 860, 1800)],),
               S('ctnav_b', xm, d['CT'] - K2A, z0=1.0, z1=1.1, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    else:
        dom = 2.2
        cta = [S('ctdom', k('k_a9_dom'), dom, ss=1.2, z0=1.0, z1=1.06) + ([(380, 520, 1080, 1520)],),
               S('ctec', f'{KIT}/producto/endcard_bano_anim.mp4', d['CT'] - dom, z0=1.0, z1=1.08, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    return {
        # cajas = cara del doctor medida en cada plano (con el margen de B.protect: pelo arriba, mentón abajo) + la etiqueta del producto
        'HA': [S('ha', k('k311_ha'), d['HA'], ss=0.0, z0=1.0, z1=1.04) + ([B.protect((443, 367, 686, 622)), (640, 1150, 880, 1660)],)],
        'HB': [S('hb', k('k311_hb'), d['HB'], ss=0.2, z0=1.0, z1=1.06, fx=0.5, fy=0.3) + ([B.protect((484, 559, 583, 659))],)],
        'HC': [S('hc', k('k311_hc'), d['HC'], ss=0.2, z0=1.0, z1=1.04) + ([B.protect((403, 475, 628, 696)), (760, 1180, 900, 1480)],)],
        # solo 0-1,85 s en ida y vuelta: desde 2,2 s el doctor entreabre los labios mientras pregunta el periodista
        'HD': [S('hd2', M.vaiven(k('k311_hd'), 0.0, 1.85, f'{T}/hd_vaiven.mp4'), d['HD'], z0=1.0, z1=1.04) + ([B.protect((382, 689, 746, 1051))],)],
        # doctor hablando (labios = su propia voz): cada plano arranca donde empieza su frase en el clip WAN
        'D1': [S('d1', W1, d['D1'], ss=S1['D1'] - LEAD, z0=1.0, z1=1.03)],
        'D2': [S('d2b', BACT, d['D2'], ss=0.3, z0=1.0, z1=1.1, fx=0.5, fy=0.6)],
        'D3': [S('d3', k('k_d3_spray'), d['D3'], ss=1.3, z0=1.04, z1=1.14, fy=0.45)],
        'D4': [S('d4a', W1, a4, ss=S1['D4'] - LEAD, z0=1.02, z1=1.05),
               S('d4b', W1, d['D4'] - a4, ss=S1['D4'] - LEAD + a4, z0=1.32, z1=1.36, fx=0.5, fy=0.0, sharpen=True)],   # la etiqueta queda fuera del cuadro (no cortada)   # segunda cámara (más cerrado)
        'D5': [S('d5a', b1, a5, z0=1.0, z1=1.06, fx=0.55) + ([(380, 640, 800, 1230)],),
               S('d5b', k('k_a5_b2'), d['D5'] - a5, ss=0.6, z0=1.0, z1=1.04) + ([],)],
        'D6': [S('d6', W2, d['D6'], ss=S2['D6'] - LEAD, z0=1.0, z1=1.04, fx=0.5, fy=0.3)],
        'D7': [S('d7a', rev, a7, z0=1.0, z1=1.05) + ([(300, 420, 800, 1480)],),
               S('d7b', k('k_a9_b2'), d['D7'] - a7, ss=0.2, z0=1.06, z1=1.14, fx=0.48, fy=0.3) + ([(240, 540, 860, 1560)],)],
        'D8': [S('d8', W2, d['D8'], ss=S2['D8'] - LEAD, z0=1.06, z1=1.1, fx=0.5, fy=0.25)],
        'D9': [S('d9', k('k_a5_b7'), d['D9'], ss=0.6, z0=1.0, z1=1.05) + ([],)],
        'D10': [S('d10', W2, d['D10'], ss=S2['D10'] - LEAD, z0=1.0, z1=1.05, fx=0.5, fy=0.3)],
        'CT': cta,
    }

def entrega(mp4):
    """Audio de entrega: loudnorm en dos pasadas (I=-14, TP=-1.5, lineal) + limitador sin subir nivel; repite la segunda pasada si
    el limitador deja el nivel unas décimas abajo. Devuelve los LUFS."""
    import subprocess
    def medir(f):
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-vn', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        return json.loads(e[e.rindex('{'):e.rindex('}') + 1])
    pre = mp4.replace('.mp4', '_pre.mp4'); os.replace(mp4, pre); m = medir(pre); tgt = -14.0
    for _ in range(3):
        af = (f"loudnorm=I={tgt:.2f}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
              f"measured_thresh={m['input_thresh']}:linear=true,aresample=48000,alimiter=limit=0.84:level=disabled")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', mp4], check=True)
        f = medir(mp4); err = -14.0 - float(f['input_i'])
        if abs(err) <= 0.08: break
        tgt += err
    os.remove(pre); print('  LUFS', m['input_i'], '->', f['input_i'], 'TP', f['input_tp'])
    return float(f['input_i'])

if __name__ == '__main__':
    plan = {'HA': base, 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = copy.deepcopy(plan[hk]); cfg['hook_text_until'] = max(3.0, cfg['hooks'][hk]['dur'])   # el texto del hook dura toda la pregunta
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        entrega(B.build(cfg, hk, build_shots(cfg, hk)))
