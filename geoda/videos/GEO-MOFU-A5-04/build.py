#!/usr/bin/env python3
"""GEO-MOFU-A5-04 · Comparación piedra vs frasco · ~31-35 s · CTA principal K4 'Se agota' (confirmar inventario antes de pautar)
+ alterno K2 Navidad (Black Friday ya terminó).
Prueba con dos camisas negras iguales: a la izquierda un desodorante en barra genérico (raya blanca), a la derecha GEODA mojada (nada).
Cambio al guion: 'Prueba real, sin trucos' -> 'Haz la prueba en tu propia camisa' (las tomas son IA: no se puede decir que es una prueba
real; la frase nueva es cierta e invita a repetirla). Si Alberto graba la prueba de verdad, se vuelve a la frase del brief.
Voz en off (H; el A5-03 fue voz de mujer): Gemini TTS gemini-3.1-flash-tts-preview (la cuota del 3.8 estaba agotada), voz Achird, una toma.
Versiones: HA y HB (hooks del brief) con K4; HC y HD (hooks nuevos) con K2. Regla 38: el HA ('Misma camisa, dos productos') ~ B1 -> sin B1."""
import os, sys, copy, subprocess, json
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G)
import builder as B
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{AQUI}/../GEO-TOFU-A5-01')
import mg501 as M
OUT = f'{G}/a504'; TMP = f'{OUT}/tmp'; os.makedirs(TMP, exist_ok=True)
HF, AU, KIT, VO = f'{G}/hf', f'{G}/audio', f'{G}/kit', f'{AQUI}/vo'
CTA_K4 = f'{TMP}/cta_k4_real.mp4'   # estante casi vacío (k46_shelf del A4-06) + 2 GEODA reales:
# EC_TINT=1.0,0.95,0.88 python3 $G/tools/endcard_anim.py $G/hf/k46_shelf_0.mp4 cta_k4_real.mp4 6.5 360 1238 400,590 tubo

def vd(k, extra=0.0):
    return round(B.dur_of(f'{VO}/{k}_t.wav') + 0.12 + extra, 2)

base = dict(
    id='GEO_MOFU_A5_04', fmt='COMP', version=1, tmp=TMP, out_dir=OUT, vo_dir=VO,
    min_face=50, ai_label=False, hook_text_until=3.0, music=f'{AU}/music_821.mp3', music_vol=0.08,
    hooks={
        'HA': dict(vo='HA', dur=vd('HA'), subs=False, text=('Hice la prueba', 'en mi camisa negra'), hook_slots=[360],
                   line='Misma camisa, dos productos. Mira.', extras=[dict(type='text', text='?', size=260, x=820, y=760, t0=0.3)],
                   sfx=[(0.3, f'{AU}/sfx_thud.wav', 0.35)]),
        'HB': dict(vo='HB', dur=vd('HB'), subs=False, text=('Barra blanca vs piedra', 'en camisa negra'), hook_slots=[360],
                   line='Desodorante en barra contra piedra, en tela negra.', sfx=[(0.1, f'{AU}/sfx_tap.wav', 0.5), (1.0, f'{AU}/sfx_tap.wav', 0.5)]),
        'HC': dict(vo='HC', dur=vd('HC'), subs=False, text=('¿Tu desodorante pasa', 'esta prueba?'), hook_slots=[400],
                   line='¿Tu desodorante pasa la prueba de la camisa negra?', sfx=[(0.1, f'{AU}/sfx_clock.wav', 0.3)]),
        'HD': dict(vo='HD', dur=vd('HD', 0.1), subs=False, text=('Le eché desodorante', 'a mi camisa a propósito 😬'), hook_slots=[360],
                   line='Le eché desodorante a mi camisa favorita... a propósito.', sfx=[(2.4, f'{AU}/sfx_scratch.wav', 0.3)]),
    },
    body=[
        dict(key='B1', vo='B1', dur=vd('B1'), line='Misma camisa negra. Dos productos.'),
        dict(key='B2', vo='B2', dur=vd('B2'), line='A la izquierda, desodorante en barra genérico.', sfx=[(1.4, f'{AU}/sfx_scratch.wav', 0.25)]),
        dict(key='B3', vo='B3', dur=vd('B3'), line='A la derecha, la piedra GEODA mojada.', sfx=[(0.2, f'{AU}/sfx_drip.wav', 0.4)]),
        dict(key='B4', vo='B4', dur=vd('B4', 0.3), line='Dejamos secar diez minutos.', icon='⏱️', icon_x=820, sfx=[(0.1, f'{AU}/sfx_clock.wav', 0.3)]),
        dict(key='B5', vo='B5', dur=vd('B5'), line='¿Cuál crees que manchó? Comenta antes de ver.', icon='👇', icon_x=820),
        dict(key='B6', vo='B6', dur=vd('B6', 0.9), line='Destapamos.', sfx=[(0.3, f'{AU}/sfx_1489.mp3', 0.35)]),
        dict(key='B7', vo='B7', dur=vd('B7'), line='La barra dejó raya blanca.', sub_y=640),
        dict(key='B8', vo='B8', dur=vd('B8', 0.4), line='La piedra... nada.', icon='✅', icon_x=820, sfx=[(0.9, f'{AU}/sfx_glint.wav', 0.35)]),
        dict(key='B9', vo='B9', dur=vd('B9'), line='Haz la prueba en tu propia camisa.'),
        dict(key='CT', vo='K4', dur=vd('K4', 0.6), line='Este lote se está yendo rápido. Asegura la tuya antes de que se agote.'),
    ],
    cta=dict(row='CT', delay=0.2, l1='ÚLTIMAS UNIDADES DEL LOTE', l2='Asegura la tuya'),
)
K2A = 3.55   # 'Regala algo que sí se usa todos los días: GEODA.' (K2_t.wav)
k2 = copy.deepcopy(base); k2['fmt'] = 'COMP_K2'
k2['body'][-1] = dict(key='CT', vo='K2', dur=vd('K2', 0.7), sfx=[(K2A, f'{AU}/sfx_glint.wav', 0.3)], sub_y=600,
                      line='Regala algo que sí se usa todos los días: GEODA. Paga dos, lleva tres, y reparte en Navidad.')
k2['cta'] = dict(row='CT', delay=K2A, l1='REGALO DE NAVIDAD', l2='Paga 2 lleva 3')

def sin(cfg, *keys):
    c = copy.deepcopy(cfg); c['body'] = [r for r in c['body'] if r['key'] not in keys]; return c

def build_shots(cfg, hk):
    T = TMP; k = lambda n: f'{HF}/{n}_0.mp4'
    d = {r['key']: r['dur'] for r in [dict(key=h, **cfg['hooks'][h]) for h in cfg['hooks']] + cfg['body']}
    d.setdefault('B1', vd('B1'))
    S = lambda name, src, dur, **kw: B.shot(T, f's504_{name}_{dur:.2f}', src, dur, **kw)
    hb = M.vaiven(k('k4_hb'), 1.9, 4.0, f'{T}/hb_vaiven.mp4')                 # 0,5-1,5 s los productos salen volando
    tapa = M.reverso(k('k4_b5'), 1.6, 3.8, f'{T}/b6_destapa.mp4')             # destapar = la misma toma al revés
    b1v = M.vaiven(k('k_a5_b1'), 0.0, 1.45, f'{T}/b1_vaiven.mp4')             # raya blanca de cerca (A5-01)
    g3 = 1.2
    shirts = [(0, 560, 1080, 1700)]
    if cfg['fmt'].endswith('K2'):
        nav = M.bajar(k('k_d3_hc'), f'{T}/d3_hc_bajo.mp4', 230)
        xm = M.xmas(f'{T}/xmas_ec_bow.mp4')
        cta = [S('ctnav_a', nav, K2A, ss=0.2, z0=1.0, z1=1.04, fx=0.5, fy=0.2) + ([(230, 690, 860, 1800)],),
               S('ctnav_b', xm, d['CT'] - K2A, z0=1.0, z1=1.1, fx=0.5, fy=0.62) + ([(259, 940, 801, 1620)],)]
    else:
        cta = [S('ctk4', CTA_K4, d['CT'], z0=1.0, z1=1.04, fy=0.6) + ([(300, 860, 690, 1250)],)]
    b4 = (S('b4r', k('k4_ref'), d['B4'], ss=1.6, z0=1.05, z1=1.12, fy=0.6) + (shirts,) if hk == 'HC' else
          S('b4', k('k4_hc'), d['B4'], ss=0.6, z0=1.0, z1=1.06))
    return {
        'HA': [S('ha', k('k4_ha'), d['HA'], ss=0.0, z0=1.0, z1=1.05) + (shirts,)],
        'HB': [S('hb', hb, d['HB'], z0=1.0, z1=1.04)],
        'HC': [S('hc', k('k4_hc'), d['HC'], ss=0.0, z0=1.0, z1=1.05)],
        'HD': [S('hd', k('k4_hd'), d['HD'], ss=0.1, z0=1.0, z1=1.04)],
        'B1': [S('b1', k('k4_ref'), d['B1'], ss=0.0, z0=1.0, z1=1.06, fy=0.6) + (shirts,)],
        'B2': [S('b2', k('k4_b2'), d['B2'], ss=0.6, z0=1.0, z1=1.04)],
        'B3': [S('b3a', f'{KIT}/broll/k_grifo_m_0.mp4', g3, ss=0.3, z0=1.0, z1=1.05) + ([(350, 560, 960, 1560)],),   # GEODA real: agua en la punta
               S('b3b', k('k4_b3'), d['B3'] - g3, ss=0.6, z0=1.0, z1=1.04)],
        'B4': [b4],
        # toalla: encuadre anclado arriba (desde 2 s del clip asoma la cabeza de quien la sostiene, abajo)
        'B5': [S('b5', k('k4_b5'), d['B5'], ss=0.6, z0=1.22, z1=1.26, fx=0.5, fy=0.0)],
        # 'Destapamos': la toalla baja (toma al revés) y corte al resultado: raya a la izquierda, limpia a la derecha
        'B6': [S('b6a', tapa, 1.0, speed=2.0, z0=1.22, z1=1.22, fx=0.5, fy=0.0),
               S('b6b', k('k4_ha'), d['B6'] - 1.0, ss=0.4, z0=1.0, z1=1.04, fy=0.6) + (shirts,)],
        'B7': [S('b7', b1v, d['B7'], z0=1.0, z1=1.08, fx=0.55) + ([(380, 640, 800, 1230)],)],
        'B8': [S('b8', k('k_a5_b7'), d['B8'], ss=0.4, z0=1.0, z1=1.06)],
        'B9': [S('b9', k('k4_ha'), d['B9'], ss=1.6, z0=1.06, z1=1.12, fy=0.6) + (shirts,)],     # plano general: raya a la izquierda, limpia a la derecha
        'CT': cta,
    }

def entrega(mp4):
    """Audio de entrega: loudnorm en dos pasadas (I=-14, TP=-1.5, lineal) + limitador sin subir nivel; repite la segunda pasada si
    el limitador deja el nivel unas décimas abajo; ajuste fino final si queda fuera de ±0,1. Devuelve los LUFS."""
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
    if abs(err) > 0.1 and float(f['input_tp']) + err <= -1.0:
        tmp = mp4.replace('.mp4', '_v.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-c:v', 'copy', '-af', f'volume={err:.2f}dB', '-c:a', 'aac', '-b:a', '192k',
                        '-movflags', '+faststart', tmp], check=True); os.replace(tmp, mp4); f = medir(mp4)
    os.remove(pre); print('  LUFS', m['input_i'], '->', f['input_i'], 'TP', f['input_tp'])
    return float(f['input_i'])

if __name__ == '__main__':
    plan = {'HA': sin(base, 'B1'), 'HB': base, 'HC': k2, 'HD': k2}
    for hk in sys.argv[1:] or list(plan):
        cfg = copy.deepcopy(plan[hk]); cfg['hook_text_until'] = max(3.0, cfg['hooks'][hk]['dur'])
        print(hk, 'dur %.1f' % (cfg['hooks'][hk]['dur'] + sum(r['dur'] for r in cfg['body'])))
        entrega(B.build(cfg, hk, build_shots(cfg, hk)))
