#!/usr/bin/env python3
"""GEO-TOFU-A5-03 · Estilo Pixar (3D) · ~28-31 s · CTA principal K2 Navidad + alterno K3 'Llévala hoy' (Black Friday ya terminó).
Historia del brief: en el clóset las camisas viven con miedo (rayas blancas, manchas amarillas) hasta que llega Geo; salen felices a la
calle; corte a GEODA real; cierre con producto real.
Personajes sin boca (regla 45: nadie mueve labios): camisa blanca, camisa negra (ojos y cejas en el pecho) y Geo (la piedra del A2-02,
kit/personajes/pixar/geo_ref.png). Voces Gemini TTS (regla 51), una toma por personaje: narradora Erinome (3.8-flash-tts), camisa
blanca Leda (3.1-flash-tts-preview), camisa negra Algenib (3.8-flash-tts), Geo Puck (3.1-flash-tts-preview; la cuota del 3.8 se agotó).
Imagen maestra c5_ref (clóset con las dos camisas) como referencia de todas las escenas.
Versiones: HA y HB (hooks del brief) con K2; HC y HD (hooks nuevos) con K3. Regla 38: el HA dice la frase de B1 -> sin B1."""
import os, sys, copy
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{AQUI}/../GEO-TOFU-A5-01')
import mg501 as M
OUT = f'{G}/a503'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'
TOP = 560        # subtítulos arriba: en todas las escenas Pixar la parte alta está libre y las caras (ojos en el pecho) van abajo

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_TOFU_A5_03', fmt='PIXAR', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_847.mp3', music_vol=0.09,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Las camisas blancas', 'tienen un enemigo'), hook_slots=[360],
                   line='En este clóset, las camisas vivían con miedo.', sfx=[(0.05, f'{AU}/sfx_thud.wav', 0.45)]),
        'HB': dict(vo='HB', dur=vd('HB', 0.5), subs=False, text=('La camisa que', 'lloraba manchas'), hook_slots=[360],
                   line='Esta camisa ya no quería salir de casa.', sfx=[(0.3, f'{AU}/sfx_drip.wav', 0.4), (1.3, f'{AU}/sfx_drip.wav', 0.35)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('Se miró al espejo', 'y casi se desmaya 😱'), hook_slots=[360],
                   line='Esta camisa negra se miró al espejo... y casi se desmaya.', sfx=[(3.35, f'{AU}/sfx_thud.wav', 0.4)]),
        'HD': dict(vo='HD', dur=vd('HD'), subs=False, text=('3 lavadas esta semana', 'y la mancha sigue ahí'), hook_slots=[360],
                   line='Tercera vez en la lavadora esta semana... y la mancha sigue ahí.', sfx=[(0.1, f'{AU}/splash_1180.mp3', 0.25)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='En este clóset, las camisas vivían con miedo.', sub_y=TOP, icon='😨', icon_x=820),
        dict(key='B2', vo='B2', dur=vd('B2', 0.4), line='¿Hoy me toca salir?', sub_y=TOP),
        dict(key='B3', vo='B3', dur=vd('B3'), line='A mí me dejan rayas blancas.', sub_y=TOP),
        dict(key='B4', vo='B4', dur=vd('B4', 0.3), line='Hasta que llegó alguien nuevo.', sub_y=TOP, sfx=[(0.1, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='Tranquilas... yo no mancho.', sub_y=TOP),
        dict(key='B6', vo='B6', dur=vd('B6', 0.3), line='Y las camisas salieron felices a la calle.', sub_y=TOP, icon='🎉', icon_x=820),
        dict(key='B7', vo='B7', dur=vd('B7', 2.0), line='¡Por fin!', sfx=[(1.65, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='CT', vo='K2', dur=vd('K2', 0.7), line='Se llama GEODA: una piedra que sí se usa todos los días. Regálala esta Navidad: paga dos, lleva tres.',
             sub_y=600),
    ],
    cta=dict(row='CT', delay=3.7, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3'),
)
k3 = copy.deepcopy(base); k3['fmt'] = 'PIXAR_K3'
k3['body'][-1] = dict(key='CT', vo='K3', dur=vd('K3', 0.9), line='Se llama GEODA. Pruébala: pídela hoy y la pagas cuando te llegue.',
                      sfx=[(2.0, f'{AU}/sfx_tap.wav', 0.5), (3.7, f'{AU}/sfx_tap.wav', 0.5)])
k3['cta'] = dict(row='CT', delay=0.2, l1='LLÉVALA HOY', l2='Pagas al recibir')
K2A = 3.7

def sin(cfg, *keys):
    c = copy.deepcopy(cfg); c['body'] = [r for r in c['body'] if r['key'] not in keys]; return c

def build_shots(cfg, hk):
    T = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    d.setdefault('B1', vd('B1'))
    S = lambda name, src, dur, **kw: B.shot(T, f's503_{name}_{dur:.2f}', src, dur, **kw)
    ha = M.vaiven(k('k5_ha'), 0.0, 1.3, f'{T}/ha_vaiven.mp4')                 # desde 1,5 s la camisa pierde la cara
    b5 = M.vaiven(k('k5_b5b'), 2.55, 3.95, f'{T}/b5_vaiven.mp4')              # Geo sin boca y sin estirarse (0,8-2,4 s se estira con 'patas')
    b7 = M.splice(k('k5_b7'), [(0.0, 0.75), (1.25, 1.95)], f'{T}/b7_splice.mp4')   # el salto con la cara a la vista (después pierde la cara)
    p7 = vd('B7')
    if cfg['fmt'].endswith('K3'):
        ck = f'{T}/cta_k3.mp4'
        if not os.path.exists(ck) or B.dur_of(ck) < d['CT']:
            M.cta_k3(d['CT'] + 0.3, ck)
        cta = [S('ctk3', ck, d['CT'], z0=1.0, z1=1.12, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620), (300, 720, 780, 860)],)]
    else:
        nav = M.bajar(k('k_d3_hc'), f'{T}/d3_hc_bajo.mp4', 230)
        xm = M.xmas(f'{T}/xmas_ec_bow.mp4')
        cta = [S('ctnav_a', nav, K2A, ss=0.2, z0=1.0, z1=1.04, fx=0.5, fy=0.2) + ([(230, 690, 860, 1800)],),
               S('ctnav_b', xm, d['CT'] - K2A, z0=1.0, z1=1.1, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    LOW = [(0, 900, 1080, 1920)]            # caras de las camisas (ojos en el pecho) en la parte baja del cuadro
    return {
        'HA': [S('ha', ha, d['HA'], speed=0.8, z0=1.0, z1=1.05) + (LOW,)],
        'HB': [S('hb', k('k5_hb'), d['HB'], ss=0.4, z0=1.0, z1=1.04) + (LOW,)],
        'HC': [S('hc', k('k5_hc'), d['HC'], ss=0.0, z0=1.0, z1=1.03) + ([(0, 780, 1080, 1920)],)],
        'HD': [S('hd', k('k5_hd'), d['HD'], ss=0.0, z0=1.0, z1=1.04) + ([(80, 820, 1000, 1700)],)],
        'B1': [S('b1', k('k5_ref'), d['B1'], ss=0.2, z0=1.02, z1=1.07) + (LOW,)],
        'B2': [S('b2', k('k5_b2'), d['B2'], ss=0.6, z0=1.0, z1=1.06, fx=0.45, fy=0.7) + (LOW,)],
        'B3': [S('b3', k('k5_b3'), d['B3'], ss=0.0, z0=1.0, z1=1.05, fx=0.55, fy=0.7) + (LOW,)],     # desde 3,4 s aparecen manos humanas
        'B4': [S('b4', k('k5_b4'), d['B4'], ss=0.0, z0=1.0, z1=1.05) + ([(0, 850, 1080, 1920)],)],
        'B5': [S('b5', b5, d['B5'], speed=0.76, z0=1.0, z1=1.04) + (LOW,)],
        'B6': [S('b6', k('k5_b6'), d['B6'], ss=0.0, z0=1.0, z1=1.04) + ([(0, 700, 1080, 1700)],)],
        # '¡Por fin!' (la camisa salta) y corte a la GEODA real en la mano (A1-09), 2 s
        'B7': [S('b7a', b7, p7, speed=0.88, z0=1.0, z1=1.04) + ([(250, 250, 830, 1000), (0, 1350, 1080, 1920)],),
               S('b7b', k('k_a9_b2'), d['B7'] - p7, ss=0.2, z0=1.06, z1=1.12, fx=0.48, fy=0.3) + ([(240, 540, 860, 1560)],)],
        'CT': cta,
    }

def entrega(mp4):
    """Audio de entrega: loudnorm en dos pasadas (I=-14, TP=-1.5, lineal) + limitador sin subir nivel; repite la segunda pasada si
    el limitador deja el nivel unas décimas abajo. Devuelve los LUFS."""
    import subprocess, json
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
    plan = {'HA': sin(base, 'B1'), 'HB': base, 'HC': k3, 'HD': k3}
    for hk in sys.argv[1:] or list(plan):
        cfg = copy.deepcopy(plan[hk]); cfg['hook_text_until'] = max(3.0, cfg['hooks'][hk]['dur'])
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        entrega(B.build(cfg, hk, build_shots(cfg, hk)))
