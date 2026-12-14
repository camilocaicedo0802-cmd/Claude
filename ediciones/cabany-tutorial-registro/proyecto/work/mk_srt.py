"""Builds YouTube captions (SRT) from the word timings of the Gemini voice, with the brand spellings fixed."""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(f'{ROOT}/voice/words.json'))
FIX = [(r'Hola, bienvenido a Cabani, Panamá\.', '¡Hola! Bienvenido a Cabany Panamá.'), (r'(?i)cavanipanamá ?\.com|cabanipanamá ?\.com', 'cabanypanama.com'),
       (r'Cavani|Cabani', 'Cabany'), (r'touroperador', 'tour operador'), (r'\bRUK\b', 'RUC'), (r'Y lo mejor,', 'Y lo mejor:'),
       (r'Wi-Fi', 'wifi'), (r'Comienza a crecer\.', '¡Comienza a crecer!'), (r'Cabany\. Descubre\. Reserva\. Y vive Panamá\.', 'Cabany: descubre, reserva y vive Panamá.')]
def fix(s):
    for a, b in FIX: s = re.sub(a, b, s)
    return s.strip()
words = [dict(w) for s in d['segs'] for w in s['words']]
TOK = {' Cavani.': ' Cabany:', ' Descubre.': ' descubre,', ' Reserva.': ' reserva'}
for w in words[-6:]:
    w['w'] = TOK.get(w['w'], w['w'])
for w in words[-4:]:
    if w['w'] == ' Y': w['w'] = ' y'
# phrases split at punctuation, then packed into cues of <= 42 characters
phr, cur = [], []
for i, w in enumerate(words):
    cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
    if nxt is None or w['w'].strip()[-1] in '.,?!:' or nxt['s'] - w['e'] > 0.55:
        phr.append(cur); cur = []
def txt(ws): return ''.join(x['w'] for x in ws).strip()
pieces = []
for ph in phr:
    if len(txt(ph)) <= 42: pieces.append(ph); continue
    n = -(-len(txt(ph)) // 40); k = -(-len(ph) // n)
    best = []; acc = []
    for w in ph:   # split long phrase into n chunks of similar length
        acc.append(w)
        if len(txt(acc)) >= len(txt(ph)) / n and len(best) < n - 1: best.append(acc); acc = []
    if acc: best.append(acc)
    pieces += best
cues, cur = [], []
for pc in pieces:
    if cur and (len(txt(cur + pc)) > 42 or (txt(cur)[-1] in '.?!:' and len(txt(cur)) > 10) or pc[0]['s'] - cur[-1]['e'] > 0.55 or pc[-1]['e'] - cur[0]['s'] > 4.0):
        cues.append((cur[0]['s'], cur[-1]['e'], txt(cur))); cur = []
    cur = cur + pc
if cur: cues.append((cur[0]['s'], cur[-1]['e'], txt(cur)))
def ts(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
# merge text fixes that span cues: fix on the joined transcript, then re-split by cue lengths is overkill; fix per cue + a few joins
out = []
for k, (a, b, t) in enumerate(cues):
    b2 = min(b + 0.35, cues[k + 1][0] - 0.02) if k + 1 < len(cues) else b + 0.8
    out.append(f'{k + 1}\n{ts(a)} --> {ts(b2)}\n{fix(t)}\n')
open(sys.argv[1], 'w').write('\n'.join(out))
print(len(out), 'cues')
