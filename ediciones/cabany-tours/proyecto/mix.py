"""Sound mix for the tour reels: Gemini voice + Mixkit music (edited on the beat) + client SFX + synthesized water/wind."""
import sys, os, math, json, subprocess, re
import numpy as np
from scipy import signal
import reels as R
SR = 48000; ROOT = R.ROOT; P = R.P; rng = np.random.default_rng(11)
SFXD = '/home/user/Claude/recursos/sfx/cliente'
HIT = dict(whoosh_corto=.18, whoosh_largo=.38, pop=.20, click=.11, cash_register=1.03, contador_ticks=.08, impacto_bajo=.16, riser=1.84, notificacion=.23)
T = lambda t: int(round(t * SR))
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.astype(np.float64)
def load(p): a = dec(p); return a / np.abs(a).max()
SFX = {k: load(f'{SFXD}/{k}.mp3') for k in HIT}
def filt(x, kind, f, o=2): return signal.sosfilt(signal.butter(o, np.array(f) / (SR / 2), kind, output='sos'), x)
def put(b, x, t, g=1.0, length=None, fade=.05):
    if x.ndim == 1: x = np.stack([x, x])
    if length: x = x[:, :T(length)].copy(); f = min(T(fade), x.shape[1]); x[:, -f:] *= np.linspace(1, 0, f)
    i = T(t); j = max(0, -i); x = x[:, j:]; i = max(i, 0); n = min(x.shape[1], b.shape[1] - i)
    if n > 0: b[:, i:i + n] += x[:, :n] * g
def ramp(n, pts): t = np.arange(n) / SR; return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
# ---------------- synthesized nature (not in the client library)
def slow(n, hz): m = max(4, int(n / SR * hz) + 3); return np.interp(np.arange(n), np.linspace(0, n, m), rng.standard_normal(m))
def rapids(d):
    n = T(d); return np.stack([(filt(rng.standard_normal(n), 'bandpass', (250, 5200), 1) * (1 + .25 * slow(n, 6)) + .5 * filt(rng.standard_normal(n), 'bandpass', (90, 500), 1) * (1 + .4 * slow(n, 3))) * .22 for _ in range(2)])
def stream(d, rate=26):
    n = T(d); o = np.stack([filt(rng.standard_normal(n), 'bandpass', (700, 4500), 1) * (1 + .3 * slow(n, 4)) * .05 for _ in range(2)])
    for _ in range(int(d * rate)):
        i = rng.integers(0, max(1, n - T(.12))); m = T(rng.uniform(.03, .10)); tt = np.arange(m) / SR; f = rng.uniform(380, 1500)
        x = np.sin(2 * np.pi * (f * tt + f * rng.uniform(1, 4) * tt ** 2)) * np.exp(-tt / rng.uniform(.012, .035)) * np.minimum(1, tt / .003) * rng.uniform(.03, .16); p = rng.uniform(.2, .8); o[0, i:i + m] += x * p; o[1, i:i + m] += x * (1 - p)
    return o
def wind(d): n = T(d); return np.stack([filt(rng.standard_normal(n), 'bandpass', (140, 850), 2) * (1 + .6 * slow(n, 1.2)) * .35 for _ in range(2)])
def birds(d, k):
    n = T(d); o = np.zeros((2, n))
    for _ in range(k):
        i = rng.uniform(0, max(.1, d - .8)); f = rng.uniform(2600, 4300); p = rng.uniform(.15, .85)
        for j in range(rng.integers(2, 5)):
            m = T(rng.uniform(.06, .13)); tt = np.arange(m) / m; x = np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(np.pi * tt * 1.5))) / SR) * np.sin(np.pi * tt) ** 2 * .10; a = T(i + j * .15)
            if a + m < n: o[0, a:a + m] += x * p; o[1, a:a + m] += x * (1 - p)
    return o
def splash(d=1.3):
    n = T(d); tt = np.arange(n) / SR; o = stream(d, 90) * np.exp(-tt / .5) * 2.2
    return o + np.stack([filt(rng.standard_normal(n), 'bandpass', (350, 6500), 1) * np.minimum(1, tt / .05) * np.exp(-np.maximum(0, tt - .05) / .26) * .42 for _ in range(2)])
def static(d=.35): n = T(d); g = (rng.random(int(d * 60) + 1) > .35).repeat(SR // 60)[:n]; g = np.pad(g, (0, n - len(g))); return filt(rng.standard_normal(n), 'bandpass', (900, 7000), 1) * g * .35
def thump(f=48, d=.42): n = T(d); tt = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f + 55 * np.exp(-tt / .03)) / SR) * np.exp(-tt / .13) * .9

class Mix:
    def __init__(s, k):
        s.k = k; s.dur = R.DUR[k]; s.n = T(s.dur); s.fx = np.zeros((2, s.n)); s.mu = np.zeros((2, s.n)); s.amb = np.zeros((2, s.n)); s.w = lambda i: R.VO[k][i][1]
    def S(s, name, t, g=.35, **kw): put(s.fx, SFX[name], t - HIT[name], g, **kw)
    def ms(s, src, a, b, f0, g=1.0, xi=.012, xo=.03):
        """music segment: out time a..b from file time f0"""
        x = src[:, T(f0 - xi):T(f0 + b - a + xo)].copy(); fi, fo = T(xi), T(xo); x[:, :fi] *= np.linspace(0, 1, fi); x[:, -fo:] *= np.linspace(1, 0, fo); put(s.mu, x, a - xi, g)
    def A(s, x, t, g, fi=.4, fo=.5):
        x = x.copy(); a, b = T(fi), T(fo); x[:, :a] *= np.linspace(0, 1, a); x[:, -b:] *= np.linspace(1, 0, b); put(s.amb, x, t, g)
    def auto(s, skip=(), g=1.0):
        """a sound for every cut, chosen from its transition"""
        for i, sh in enumerate(R.SH[s.k][1:]):
            t, tr = sh[0], sh[2]
            if any(abs(t - q) < .05 for q in skip): continue
            if tr.startswith('whip'): s.S('whoosh_corto', t, .30 * g)
            elif tr in ('zoom', 'punch'): s.S('whoosh_corto', t, .34 * g); s.S('impacto_bajo', t, .16 * g)
            elif tr == 'spin': s.S('whoosh_corto', t - .06, .34 * g); s.S('whoosh_corto', t + .10, .26 * g)
            elif tr == 'wave': put(s.fx, splash(), t - .04, .42 * g)
            elif tr == 'glitch': put(s.fx, static(), t - .12, .30 * g); s.S('impacto_bajo', t, .28 * g)
            elif tr == 'flash': s.S('whoosh_largo', t, .36 * g); s.S('impacto_bajo', t, .55 * g)
            elif tr == 'gold': s.S('whoosh_largo', t, .30 * g)
            elif tr == 'leak': s.S('whoosh_largo', t + .2, .12 * g)
    def typing(s, a, b, n, g=.17):
        for j in range(n): put(s.fx, SFX['click'][:, T(.07):T(.17)], a + j * (b - a) / n, g * rng.uniform(.8, 1.1))
    def flow(s, tm, g=1.0):
        s.S('whoosh_largo', tm['in'] + .15, .36 * g)
        if 'u0' in tm: s.typing(tm['u0'], tm['u1'], 16); s.S('whoosh_corto', tm['home'], .22 * g)
        for q in ('tt', 'tc', 'tr'):
            if q in tm: s.S('click', tm[q], .62 * g)
        if 's0' in tm: s.S('whoosh_corto', (tm['s0'] + tm['s1']) / 2, .20 * g)
        if 'det' in tm and tm['det'] > tm['in']: s.S('pop', tm['det'], .30 * g)
        if 'ok' in tm: s.S('notificacion', tm['ok'] + .06, .42 * g); s.S('pop', tm['ok'] + .1, .3 * g)
    def endcard(s, t0): s.S('impacto_bajo', t0 + .1, .5); s.S('pop', t0 + .75, .34); s.S('click', t0 + 1.62, .6)

def build(k):
    m = Mix(k); w = m.w; S = m.S; src = dec(f"{ROOT}/music/cand/{dict(G=474, V=607, R=836, A=662)[k]}.mp3"); n = m.n
    if k == 'G':
        J = 29.752; m.ms(src, 0, J, 9.902); m.ms(src, J, 39.669, 47.588); m.ms(src, 39.669, m.dur, 63.455)
        lift = [(0, .62), (5.9, .62), (6, .70), (29.6, .62), (29.8, 1.15), (39.6, 1.25), (39.7, .66), (m.dur - 1.1, .66), (m.dur - .05, 0)]; duck = 8.5
        m.auto(skip=(60 * P,)); S('riser', 5.9, .26); S('impacto_bajo', 1.55, .5); S('impacto_bajo', w(13) + .05, .45)
        for t in (4.30, 4.62, 4.94): S('pop', t + .05, .4)
        S('impacto_bajo', w(21), .45); S('pop', w(22) + .15, .36); put(m.fx, SFX['contador_ticks'], 17 * P + .05, .24, length=1.3, fade=.15); S('impacto_bajo', w(30), .42)
        S('riser', 22 * P, .22); S('impacto_bajo', w(34), .45); m.A(wind(3.4), 10.7, .22)
        S('pop', 27 * P + .08, .34); S('pop', 27 * P + .30, .34); S('impacto_bajo', w(45) + .1, .6); S('notificacion', w(45) + .16, .3)
        m.A(rapids(6.3), 15.6, .30); S('impacto_bajo', w(50), .4); S('pop', w(51) + .1, .36); S('impacto_bajo', w(60) + .05, .5); S('riser', 21.75, .25)
        m.A(stream(8.3), 21.7, .55); m.A(birds(8.3, 7), 21.9, .30); S('impacto_bajo', w(63), .34)
        S('impacto_bajo', 60 * P, .5); S('whoosh_corto', 60 * P, .34); S('pop', w(82), .36); m.flow(R.G_PH); S('pop', w(83), .34)
        for j in range(4): S('pop', w(95) + j * .16 + .06, .30)
        S('pop', w(97) + .05, .34); S('riser', 39.62, .42); [S('impacto_bajo', (76 + j) * P + .03, .42) for j in range(4)]; S('impacto_bajo', w(107), .45)
        for t in (80 * P + .15, 80 * P + .33, 80 * P + .51): S('pop', t, .3)
        S('pop', 42.9, .38); S('notificacion', 43.55, .3); th = [(60, .28, .30)]
    if k == 'V':
        m.ms(src, 0, 6.0, 10.5, 1, .02, .6); m.ms(src, 6.0, 18.0, 4.5, 1, .6, .01); m.ms(src, 18.0, m.dur, 16.5, 1, .004)
        lift = [(0, 4.6), (12, 5.2), (16.4, 6.0), (17.3, 2.2), (17.98, 1.2), (18.0, .72), (m.dur - 1.2, .66), (m.dur - .05, 0)]; duck = 8.5
        m.auto(skip=(18.0, 16.45)); S('impacto_bajo', .24, .45); m.A(wind(6), 0, .18); m.A(wind(5.2), 13.4, .36, .6, .2)
        for j in range(18): put(m.fx, thump(), 4.75 + j * .5 if j < 17 else 13.25, .16 + .012 * j)      # heartbeat towards the summit
        for j in range(6): put(m.fx, thump(), 13.6 + j * .5, .34)
        S('impacto_bajo', 4.78, .6); S('whoosh_largo', 4.8, .3); S('impacto_bajo', w(13), .5); S('impacto_bajo', w(18), .35)
        put(m.fx, SFX['contador_ticks'], 9.05, .30, length=1.85, fade=.15); S('impacto_bajo', 10.92, .5); S('impacto_bajo', w(29) + .05, .55); S('impacto_bajo', 13.62, .5); S('impacto_bajo', w(34), .32)
        S('riser', 17.98, .55); S('impacto_bajo', 18.0, .95); S('whoosh_largo', 18.02, .5); S('impacto_bajo', 18.44, .5); S('impacto_bajo', w(50), .45)
        S('pop', w(53) + .2, .34); S('pop', w(56) + .15, .34); S('impacto_bajo', w(60) + .05, .5); m.A(wind(1.6), 25.95, .4, .1, .2)
        S('pop', 28.58, .34); S('pop', 28.8, .34); S('impacto_bajo', w(65) + .25, .6); S('notificacion', w(65) + .3, .3); S('impacto_bajo', w(76) + .05, .6)
        m.flow({'in': 34.35, 'det': 34.0, 'tr': 35.45, 'ok': 35.68}); m.endcard(36.6); th = []
    if k == 'R':
        m.ms(src, 0, 14.0, 12.02, 1, .004); m.ms(src, 16.0, m.dur, 32.02, 1, .004)
        rv = src[:, T(18.02):T(26.02)][:, ::-1]; pos = np.cumsum(np.interp(np.arange(T(1.95)), [0, T(.3), T(1.2), T(1.95)], [.6, 3.2, 5.2, 2.2])); rv = np.stack([np.interp(pos, np.arange(rv.shape[1]), c) for c in rv]); rv = filt(rv, 'bandpass', (350, 5200)); rv[:, -T(.08):] *= np.linspace(1, 0, T(.08)); put(m.mu, rv, 14.0, .8)
        lift = [(0, 2.3), (3.9, 2.8), (3.99, 1.0), (4.0, .66), (12.6, .66), (13.95, .72), (14.0, .9), (15.95, .9), (16.0, .62), (m.dur - 1.0, .62), (m.dur - .05, 0)]; duck = 7.5
        m.auto(skip=(4.0,)); m.A(rapids(4.1), 0, .16, .3, .1); m.A(rapids(10.0), 4.0, .42, .02, .1); m.A(rapids(2.3), 16.0, .36, .05, .2); m.A(rapids(3.9), 21.6, .32, .05, .8)
        for i in (0, 1, 2, 4): S('impacto_bajo', w(i) + (0 if i in (1, 2) else -.05), .5)
        S('riser', 3.98, .5); S('impacto_bajo', 4.0, .95); S('whoosh_largo', 4.02, .45); put(m.fx, splash(1.6), 3.97, .8); S('impacto_bajo', w(8), .4); S('pop', w(14) + .1, .36)
        for i in (17, 18, 19): S('impacto_bajo', w(i) + .03, .5)
        S('whoosh_corto', 10.0, .4); put(m.fx, splash(), 10.22, .6); S('impacto_bajo', w(28) + .05, .75); S('whoosh_corto', w(28), .4); S('riser', 15.98, .45); S('impacto_bajo', 16.02, .85); put(m.fx, splash(1.6), 15.97, .7)
        for j in range(3): S('notificacion', 16.78 + j * .3, .30)
        m.flow({'in': 18.05, 'u0': 18.5, 'u1': 19.35, 'home': 19.45, 'tt': 20.22, 'list': 20.36, 's0': 20.45, 's1': 20.72, 'tc': 20.82, 'det': 20.92, 'tr': 21.25}); S('impacto_bajo', w(46), .6); put(m.fx, splash(1.6), 21.7, .8); m.endcard(22.75); th = [(28, .25, .42), (46, .25, .28)]
    if k == 'A':
        m.ms(src, 0, m.dur, 5.0); lift = [(0, .60), (4.9, .72), (5.0, .42), (m.dur - 2.2, .46), (m.dur - .05, 0)]; duck = 8
        m.auto(g=.6); m.A(stream(m.dur, 22), 0, .60, .8, 2.0); m.A(birds(31, 24), .3, .34, .5, 1)
        for t, x in ((5.75, .25), (15.8, .14), (16.04, .14), (16.28, .14), (16.52, .14), (16.76, .14), (w(17), .25), (w(41) - .05, .28)): S('pop', t + .04, x)
        S('whoosh_corto', w(41) + .36, .30)
        for j in range(3): S('notificacion', 21.95 + j * .16, .20)
        S('whoosh_corto', 23.0, .34); m.flow({'in': 28.35, 'list': 28.0, 's0': 28.75, 's1': 29.2, 'tc': 29.4, 'det': 29.55, 'tr': 30.15, 'ok': 30.4}, .75); S('pop', 32.1, .28); S('click', 32.97, .45); th = []
    # ---- voice chain
    v = np.fromfile(f'{ROOT}/voice/vo_{k}.f32', np.float32).astype(np.float64)[:n]; v = np.pad(v, (0, n - len(v))); v = filt(v, 'highpass', 85); v += .22 * filt(v, 'highpass', 4200, 1)
    lv = np.sqrt(signal.sosfiltfilt(signal.butter(1, 12 / (SR / 2), output='sos'), v ** 2).clip(1e-10)); act = lv > .02; ref = np.sqrt((v[act] ** 2).mean()); g = np.where(lv > ref, (lv / ref) ** -.45, 1); g = np.where((lv <= ref) & (lv > .02), (lv / ref) ** -.18, g); v = v * g
    v = v / np.sqrt((v[act] ** 2).mean()) * 10 ** (-16.0 / 20); v = np.tanh(v * 1.15) / 1.15
    env = signal.sosfiltfilt(signal.butter(1, 2.6 / (SR / 2), output='sos'), act.astype(float)).clip(0, 1); env = np.clip(env * 1.6, 0, 1)
    V = np.stack([v, v])
    for i, dl, g0 in th:      # echo throws on the punch words
        a, b = R.VO[k][i][1] - .03, R.VO[k][i][2] + .05; x = filt(v[T(a):T(b)], 'bandpass', (350, 4500))
        for q in range(1, 5): p = .5 + .35 * (-1) ** q; e = x * g0 * .62 ** (q - 1); put(V, np.stack([e * (1 - p), e * p]) * 1.4, a + q * dl * 2)
    mu = m.mu * ramp(n, lift) * 10 ** (-duck * env / 20) * {'G': 2.2, 'V': 2.0, 'R': 1.9, 'A': 2.0}[k]; fx = m.fx * 10 ** (-2.5 * env / 20) * .85; amb = m.amb * 10 ** (-3 * env / 20) * .5
    if k == 'A': mu = filt(mu, 'lowpass', 9000, 1)
    out = V + mu * .52 + fx + amb; f = T(.25); out[:, -f:] *= np.linspace(1, 0, f)
    act2 = act; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print(k, 'voice', round(db(V[:, act2]), 1), 'music under voice', round(db(mu[:, act2] * .52), 1), 'music elsewhere', round(db(mu[:, ~act2] * .52), 1), 'fx+amb', round(db((fx + amb)[:, act2]), 1))
    return master(out, k)
def lufs(p):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1]), float(re.search(r'LRA:\s+(-?[\d.]+)', e)[1])
def limit(x, ceil=.84):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    pk = np.abs(signal.resample_poly(x, 4, 1, axis=1)).max(0)[:x.shape[1] * 4].reshape(-1, 4).max(1); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); w = T(.006); g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w); return np.clip(x * g, -ceil, ceil)
def wr(x, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', p], input=x.T.astype(np.float32).tobytes(), check=True)
def master(x, k):
    os.makedirs(f'{ROOT}/mix', exist_ok=True); p = f'{ROOT}/mix/{k}.wav'; g = 1.0
    for _ in range(3): y = limit(x * g); wr(y, p); I, pk, lra = lufs(p); g *= 10 ** ((-14.0 - I) / 20)
    y = limit(x * g); wr(y, p); print(k, 'LUFS, peak, LRA', lufs(p), 'dur', y.shape[1] / SR)
if __name__ == '__main__':
    for k in sys.argv[1:]: build(k)
