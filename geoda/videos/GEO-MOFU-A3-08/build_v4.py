#!/usr/bin/env python3
"""GEO-MOFU-A3-08 v4 · Podcast 'ranking de desodorantes' con la MISMA estructura, ángulos y momentos del reel de referencia
(Camilo, 1-dic): un ENTREVISTADOR fuera de cuadro (voz de hombre de fondo, con sonido de sala) pregunta por cada producto; ella
está girada 3/4 hacia él (a la derecha del cuadro), lo escucha con la boca cerrada, mira a la cámara para dar la nota y vuelve a
mirarlo para explicar. Planos como la referencia: plano medio; acercamiento en la segunda mitad de la primera explicación;
plano medio; acercamiento suave en la tercera pregunta; plano medio hasta el final. Tarjeta del producto abajo a la izquierda
y la nota al lado (tarjetas.py del v3).
Voz de ella: su toma de Gemini (Sulafat, vo/carolina.wav, sin sus preguntas); entrevistador: Achird (vo/entrevistador.wav).
Labios: WAN 3.0 por referencia (10 tomas w48_*), con el audio que se mandó (a_*.wav) como voz final: coincide con el del clip
(correlación 0,98, sin desfase) y conserva los arranques que WAN apaga ('Se moja').
Duración MOFU <= 51 s: se quitó 'Y el frasco se me acababa en semanas'; en las versiones K2 tampoco va 'Y una sola piedra te
dura un año' (el corte se esconde con el cambio de plano)."""
import os, sys, json, copy, subprocess
G = os.environ.get('GEODA_WORK') or open(os.path.expanduser('~/.geoda_work')).read().strip()
sys.path.insert(0, G); sys.path.insert(0, f'{G}/tools')
import builder as B
from pauses import segments
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from tarjetas import componer
A = f'{G}/a308'; W4 = f'{A}/v4'; T = f'{W4}/tmp'; os.makedirs(T, exist_ok=True)
HF, AU, VO = f'{G}/hf', f'{G}/audio', f'{AQUI}/vo'
PLAN = {p['name']: p for p in json.load(open(f'{W4}/plan_v4.json'))['plan']}
QD = {k: B.dur_of(f'{VO}/{k}_t.wav') for k in ['Q1', 'Q2', 'Q3', 'Q4']}
QT = {'Q1': '¿Desodorante en aerosol con perfume?', 'Q2': '¿Desodorante en barra?', 'Q3': '¿Y el roll-on?', 'Q4': '¿Y la piedra de alumbre GEODA?'}
TXT = {'S4': 'Mmm... cuatro de diez.', 'L2': 'Huele rico al principio, pero a mí el perfume solo me tapaba el olor, y a media tarde... volvía.',
       'S5': 'Cinco de diez.', 'L5': 'Es práctico, ¿sí? Pero a mí me dejaba rayas blancas en la ropa negra.',
       'S6': 'Seis de diez.', 'L7': 'Funciona, pero me quedaba húmedo y tardaba en secar. Y en la mañana, con afán... no.',
       'S10': '¡Diez de diez!', 'L9': 'Es una piedra mineral sin perfume: ataca la bacteria que causa el olor, no lo tapa.',
       'L10': 'Se moja la piedra, no la axila, y no me mancha la ropa.', 'L11': 'Y una sola piedra te dura un año.',
       'L12': 'Y si en catorce días no te funciona, te devuelven la plata.',
       'K5': 'Si ves el botón aquí abajo, pídela hoy: la pagas cuando te llegue y el envío es gratis.',
       'K2': 'Si ves el botón aquí abajo, aprovecha: paga dos, lleva tres, y regala GEODA esta Navidad.',
       'HB': 'Le puse nota a todos los desodorantes que he usado. Solo uno sacó diez.',
       'HC': 'Desodorantes, del peor al mejor. El último te va a sorprender.',
       'HD': 'Probé de todo para el olor de las axilas. Esta es mi nota sincera.'}
# encuadres (coordenadas de la imagen r48_lado: cara ~ x 0,36-0,56, y 0,32-0,53)
MED = dict(z0=1.0, z1=1.03, fx=0.46, fy=0.45); FACE_MED = [(280, 600, 700, 1030)]
CLOSE = dict(z0=1.42, z1=1.48, fx=0.37, fy=0.16); FACE_CLOSE = [(300, 680, 790, 1420)]
PUSH = dict(z0=1.14, z1=1.22, fx=0.26, fy=0.0); FACE_PUSH = [(280, 620, 760, 1260)]
# tarjetas por clip (tiempo del clip): (t0, t1, producto, nota, momento de la nota, animada)
EV = {'p1': [(2.45, 10.0, 'aerosol', '4/10', 3.35)], 'p2': [(1.65, 7.0, 'barra', '5/10', 1.7)], 'p3': [(1.33, 8.0, 'rollon', '6/10', 1.38)],
      'p4a': [(2.5, 9.0, 'geoda', '10/10', 2.55)], 'p4b': [(0.0, 9.0, 'geoda', '10/10', -1, False)],
      'k5': [(0.0, 5.0, 'geoda', 'cta', None, False)], 'k2': [(0.0, 8.0, 'geoda', 'cta_regalo', None, False)]}
QIN = {'p1': 'Q1', 'p2': 'Q2', 'p3': 'Q3', 'p4a': 'Q4'}   # pregunta del entrevistador al inicio del clip (a los 0,10 s)

def tl(clip):
    return {lab: (a, b) for lab, a, b in PLAN[clip]['timeline']}

def row(key, clip, cuts, extra=0.0):
    """cuts: [(c0, c1, encuadre, caja)] tramos del clip (tiempo del clip) que forman la fila, en orden."""
    shots, words, t = [], [], 0.0
    src = f'{HF}/w48_{clip}_0.mp4'
    for i, (c0, c1, enc, box) in enumerate(cuts):
        d = c1 - c0 + (extra if i == len(cuts) - 1 else 0.0)
        name = f'v4_{key}_{clip}_{i}_{c0:.2f}_{d:.2f}'
        sh, dd = B.shot(T, name, src, d, ss=c0, **enc)
        ev = [(e[0] - c0, e[1] - c0, e[2], e[3], (e[4] - c0) if e[4] is not None else None, *(e[5:] or [True]))
              for e in EV.get(clip, []) if e[1] > c0 and e[0] < c0 + d]
        out = sh.replace('.mp4', '_c.mp4')
        if ev and (not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(sh)): componer(sh, out, ev)
        shots.append((out if ev else sh, dd, box))
        t += d
    # palabras: cada frase de ella que cae en los tramos de la fila (aunque cruce un cambio de plano) y la pregunta del entrevistador
    segs, acc = [], 0.0
    for (c0, c1, _, _), (_, dd, _) in zip(cuts, shots):
        segs.append((c0, c1, acc)); acc += dd
    for lab, (a, b) in tl(clip).items():
        parts = [(max(a, c0), min(b, c1), t0) for c0, c1, t0 in segs if min(b, c1) > max(a, c0)]
        if not parts or sum(p1 - p0 for p0, p1, _ in parts) < 0.6 * (b - a): continue
        ra = parts[0][2] + parts[0][0] - [s0 for s0, _, t0 in segs if t0 == parts[0][2]][0]
        rb = parts[-1][2] + parts[-1][1] - [s0 for s0, _, t0 in segs if t0 == parts[-1][2]][0]
        words += B.word_times(TXT[lab], ra, rb - ra)
    q = QIN.get(clip)
    if q and cuts[0][0] <= 0.11:
        words = B.word_times(QT[q], 0.10 - cuts[0][0], QD[q]) + words
    # audio de la fila: la voz que se mandó a WAN (a_<clip>.wav) en los mismos tramos + la pregunta del entrevistador
    w = shots[0][0].replace('.mp4', '.wav')
    fl = ';'.join(f'[0:a]atrim={c0:.3f}:{c1:.3f},asetpts=PTS-STARTPTS,aresample=48000[a{i}]' for i, (c0, c1, _, _) in enumerate(cuts))
    cat = ''.join(f'[a{i}]' for i in range(len(cuts))) + f'concat=n={len(cuts)}:v=0:a=1,apad=whole_dur={t:.3f}[her]'
    inputs = ['-i', f'{W4}/a_{clip}.wav']
    q = QIN.get(clip)
    if q and cuts[0][0] <= 0.11:
        inputs += ['-i', f'{VO}/{q}_t.wav']; dl = int((0.10 - cuts[0][0]) * 1000)
        flt = f'{fl};{cat};[1:a]aresample=48000,adelay={dl}|{dl}[q];[her][q]amix=inputs=2:normalize=0:duration=first[out]'
    else:
        flt = f'{fl};{cat};[her]anull[out]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', flt, '-map', '[out]', '-ac', '1', '-ar', '48000', w], check=True)
    return shots, round(t, 3), words

def plan(cta):
    S = {}
    P = PLAN
    S['P1q'] = row('P1q', 'p1', [(0.05, 4.45, MED, FACE_MED)])
    S['P1e'] = row('P1e', 'p1', [(4.45, 6.75, MED, FACE_MED), (6.75, 9.75, CLOSE, FACE_CLOSE)])   # acercamiento como la referencia (8,2-15 s)
    S['P2'] = row('P2', 'p2', [(0.05, 6.15, MED, FACE_MED)])
    S['P3'] = row('P3', 'p3', [(0.05, 4.6, PUSH, FACE_PUSH), (4.6, 7.2, MED, FACE_MED)])          # acercamiento suave en la tercera pregunta (30,5-38 s)
    S['P4a'] = row('P4a', 'p4a', [(0.05, 8.85, MED, FACE_MED)])
    if cta == 'K5':
        S['P4b'] = row('P4b', 'p4b', [(0.10, 3.45, MED, FACE_MED), (3.45, 8.85, dict(MED, z0=1.12, z1=1.16, fx=0.3, fy=0.1), FACE_PUSH)])
        S['CTA'] = row('CTA', 'k5', [(0.10, 4.62, MED, FACE_MED)], extra=0.45)
    else:   # sin 'Y una sola piedra te dura un año' (3,45-5,90): el corte cae en el cambio de plano
        S['P4b'] = row('P4b', 'p4b', [(0.10, 3.45, MED, FACE_MED), (5.92, 8.85, dict(MED, z0=1.12, z1=1.16, fx=0.3, fy=0.1), FACE_PUSH)])
        S['CTA'] = row('CTA', 'k2', [(0.10, 7.85, MED, FACE_MED)], extra=0.35)
    for h, clip, c1 in (('HB', 'hb', 5.30), ('HC', 'hc', 4.82), ('HD', 'hd', 4.25)):
        S[h] = row(h, clip, [(0.05, c1, MED, FACE_MED)])
    return S

HOOK_TXT = {'HA': ('Califiqué cada', 'desodorante que usé 👇'), 'HB': ('Solo uno sacó', '10 de 10 👇'),
            'HC': ('Desodorantes: del peor', 'al mejor 👇'), 'HD': ('Mi nota sincera a', 'cada desodorante')}

def cfg_for(S, cta, hk):
    def r(key, **kw):
        sh, d, wd = S[key]
        return dict(key=key, clip_audio=True, dur=d, words=wd, line=' '.join(w for w, _, _ in wd), **kw)
    hkey = 'P1q' if hk == 'HA' else hk
    hook = r(hkey, subs=False, text=HOOK_TXT[hk]); hook.pop('key')
    hook['hook_slots'] = [B.SAFE_TOP + 4 + B.hook_block(*HOOK_TXT[hk]).height // 2]
    body_keys = ['P1e', 'P2', 'P3', 'P4a', 'P4b', 'CTA'] if hk == 'HA' else ['P1q', 'P1e', 'P2', 'P3', 'P4a', 'P4b', 'CTA']
    body = [r(k, sub_y=470) for k in body_keys]
    ctad = (dict(row='CTA', delay=0.3, l1='PÍDELA HOY', l2='La pagas cuando te llegue', pill='Envío gratis a toda Colombia 🚚') if cta == 'K5'
            else dict(row='CTA', delay=0.3, l1='REGALA GEODA EN NAVIDAD', l2='Paga 2 lleva 3'))
    return dict(id='GEO_MOFU_A3_08', fmt='PODCAST' if cta == 'K5' else 'PODCAST_K2', version=4, tmp=T, out_dir=A, vo_dir=T,
                min_face=50, hook_text_until=3.0, ai_label=False, cut_sfx=True, cut_sfx_vol=0.06,
                music=f'{AU}/music_805.mp3', music_vol=0.045, hooks={hk: hook}, body=body, cta=ctad), hkey

if __name__ == '__main__':
    want = sys.argv[1:] or ['HA', 'HB', 'HC', 'HD']
    for cta, hks in (('K5', ['HA', 'HB']), ('K2', ['HC', 'HD'])):
        hks = [h for h in hks if h in want]
        if not hks: continue
        S = plan(cta)
        for hk in hks:
            cfg, hkey = cfg_for(S, cta, hk)
            shots = {k: S[k][0] for k in S}; shots[hk] = S[hkey][0]
            print(hk, 'duración: %.1f s' % (cfg['hooks'][hk]['dur'] + sum(x['dur'] for x in cfg['body'])))
            B.build(cfg, hk, shots)
