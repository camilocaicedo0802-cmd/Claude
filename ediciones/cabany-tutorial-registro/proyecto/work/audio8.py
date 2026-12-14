"""YouTube tutorial audio: Gemini TTS male voice (Puck) + calm original bed (100 BPM, A major) + client SFX library."""
import os, sys, math, subprocess
os.environ.setdefault('FMT', 'v')
import numpy as np
import scipy.io.wavfile as wf
from scipy import signal
import reel8 as R

ROOT = R.ROOT
SR = 48000
DUR = R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(8)
T_ = R.T_
def T(t): return int(round(t * SR))
def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def noise(n): return rng.standard_normal(n)
def filt(x, kind, f, order=2):
    if kind == 'bp': s = signal.butter(order, [f[0] / (SR / 2), f[1] / (SR / 2)], 'bandpass', output='sos')
    else: s = signal.butter(order, f / (SR / 2), kind, output='sos')
    return signal.sosfilt(s, x)
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def add(buf, x, t, gain=1.0, pan=0.0):
    i = T(t)
    if i >= buf.shape[1] or i + len(x) <= 0: return
    j0 = max(0, -i); x = x[j0:]; i = max(i, 0)
    n = min(len(x), buf.shape[1] - i)
    l = math.cos((pan + 1) * math.pi / 4); r = math.sin((pan + 1) * math.pi / 4)
    buf[0, i:i + n] += x[:n] * gain * l * 1.414; buf[1, i:i + n] += x[:n] * gain * r * 1.414

# ------------------------------------------------------------- client SFX
REPO_SFX = '/home/user/Claude/recursos/sfx'
def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(np.float64)
    return a / (np.abs(a).max() + 1e-9)
SFX = {k: load(f'{REPO_SFX}/cliente/{k}.mp3') for k in
       ['whoosh_corto', 'whoosh_largo', 'pop', 'click', 'cash_register', 'contador_ticks', 'impacto_bajo', 'riser', 'notificacion']}
SFX['multitud'] = load(f'{REPO_SFX}/ambiente/multitud_celebra.mp3')
SFX['tick'] = np.stack([signal.resample(SFX['pop'][c], int(SFX['pop'].shape[1] / 1.5)) for c in range(2)])  # brighter pop for "done"
HIT = dict(whoosh_corto=0.18, whoosh_largo=0.38, pop=0.20, click=0.11, cash_register=1.03, contador_ticks=0.08,
           impacto_bajo=0.16, riser=1.84, notificacion=0.23, multitud=0.9, tick=0.133)
def put_st(buf, x, t, gain=1.0, length=None, fade=0.05):
    if length is not None:
        x = x[:, :T(length)].copy(); f = min(T(fade), x.shape[1]); x[:, -f:] *= np.linspace(1, 0, f)
    i = T(t)
    if i >= buf.shape[1]: return
    j0 = max(0, -i); x = x[:, j0:]; i = max(i, 0)
    n = min(x.shape[1], buf.shape[1] - i); buf[:, i:i + n] += x[:, :n] * gain
def S(buf, name, t, gain=1.0, **kw): put_st(buf, SFX[name], t - HIT[name], gain, **kw)
def key_click(buf, t, g=0.16): put_st(buf, SFX['click'][:, T(0.07):T(0.17)], t, g * rng.uniform(0.75, 1.1))
def click1(buf, t, g=0.6): put_st(buf, SFX['click'][:, :T(0.24)], t - HIT['click'], g)   # single click (file is a double click)
def typing(buf, a, b, n, g=0.15):
    n = max(3, min(int(n), int((b - a) * 24)))
    for k in range(n): key_click(buf, a + (k + rng.uniform(-0.2, 0.2)) * (b - a) / n, g)

def sfx():
    B = np.zeros((2, N))
    # ---------------- intro
    S(B, 'whoosh_largo', 0.25, 0.35); S(B, 'impacto_bajo', T_(0), 0.4)
    S(B, 'whoosh_corto', T_(1), 0.3); S(B, 'impacto_bajo', T_(3), 0.45); S(B, 'pop', T_(3) + 0.05, 0.3)
    for t0, clip, tw, *_ in R.TYPES:
        S(B, 'pop', t0 + 0.04, 0.3)
        S(B, 'whoosh_corto', tw, 0.22)
    S(B, 'whoosh_corto', T_(27), 0.3); S(B, 'impacto_bajo', T_(27) + 0.02, 0.3)
    for k in range(3): S(B, 'notificacion', T_(37) + k * 0.55 + 0.05, 0.26)
    S(B, 'pop', T_(40), 0.28)
    S(B, 'impacto_bajo', T_(49) + 0.08, 0.5); S(B, 'pop', T_(49) + 0.05, 0.3)
    S(B, 'whoosh_corto', T_(55), 0.3); S(B, 'pop', T_(56) + 0.2, 0.28)
    for tk in (T_(57), T_(65)): click1(B, tk, 0.35); S(B, 'tick', tk + 0.02, 0.22)
    S(B, 'pop', T_(71) + 0.05, 0.3)
    # ---------------- chapter cards
    for tc, ib in ((R.P1, 81), (R.P2, 297)):
        S(B, 'riser', tc, 0.3, length=2.1, fade=0.25); S(B, 'impacto_bajo', tc + 0.02, 0.55); S(B, 'pop', tc + 0.06, 0.3)
        S(B, 'whoosh_corto', T_(ib), 0.3)
    # ---------------- every scene cut and in-scene card swap
    for k, tc in enumerate(R.CUTS):
        if tc in (R.P1, R.P2): continue
        kind = k % 3
        if kind == 1: S(B, 'whoosh_largo', tc, 0.28)
        else: S(B, 'whoosh_corto', tc, 0.3)
        if kind == 2: S(B, 'impacto_bajo', tc + 0.02, 0.18)
    for ts in R.SOFT: S(B, 'whoosh_corto', ts, 0.2)
    STEPS = [T_(83), T_(98), T_(130), T_(196), T_(217), T_(250), T_(299), T_(316), T_(344), T_(389), T_(411), T_(447)]
    for ts in STEPS: S(B, 'pop', ts + 0.12, 0.26)            # PASO badge
    # ---------------- checklists: pop when an item shows, bright tick when it's done
    CHECK = [(T_(85), T_(88) + 0.5), (T_(94), T_(97) + 0.15)] + [(a, b) for a, b in R.F2] + \
            [(T_(137), R.S3_CLICK + 0.1), (T_(150), R.TY_DESC[1]), (T_(160), R.TY_PRICE[1]), (T_(170), R.SERV_T[3]), (T_(182), R.PHOTO_T[3]), (T_(188), R.AV_T[1])] + \
            [(T_(222), T_(227)), (T_(228), T_(234) + 0.1), (T_(240), T_(242) + 0.2), (T_(246), T_(248))] + \
            [(T_(255), T_(258)), (T_(262), T_(270) + 0.3), (T_(271), T_(280)), (T_(283), T_(292))] + \
            [(T_(301), T_(304) + 0.4), (T_(306), R.B1_CLICK + 0.1), (T_(310), T_(315) + 0.35)] + \
            [(T_(320), T_(329)), (T_(333), R.TIPO_CK[2])] + \
            [(T_(352), R.DW[1][0] + R.DW[1][1]), (T_(359), R.DW[2][0] + R.DW[2][1]), (T_(362), R.DW[5][0] + R.DW[5][1]), (T_(370), T_(377)), (T_(379), T_(388))] + \
            [(a, a + d) for a, d in R.UP] + [(T_(416), T_(416) + 0.8), (T_(422), R.B5_SEND + 0.1), (T_(427), R.B5_OK)] + \
            [(T_(455), T_(457)), (T_(463), T_(467)), (T_(470), T_(473) + 0.3), (T_(474), T_(478) + 0.3), (T_(480), T_(484)), (T_(485), T_(489))]
    for a, b in CHECK:
        S(B, 'pop', a + 0.03, 0.18)
        S(B, 'tick', b, 0.2)
    # ---------------- part 1: cabin
    typing(B, T_(87) - 0.1, T_(88) + 0.45, 16)                         # URL
    click1(B, T_(97) + 0.05)
    for a, b in R.F2: typing(B, a, b, 14)
    click1(B, T_(128) + 0.05); S(B, 'notificacion', T_(128) + 0.25, 0.3)
    click1(B, R.S3_CLICK)
    for a, b in (R.TY_NAME, R.TY_LOC, R.TY_DESC, R.TY_PRICE): typing(B, a, b, 40)
    click1(B, T_(160) + 0.2, 0.4)                                       # capacity dropdown
    for ts in R.SERV_T: click1(B, ts, 0.38)
    for ts in R.PHOTO_T: S(B, 'pop', ts + 0.02, 0.22)
    S(B, 'whoosh_corto', R.SCROLL_T[0] + 0.1, 0.18)
    for k in range(6): click1(B, R.AV_T[0] + k * (R.AV_T[1] - R.AV_T[0]) / 6, 0.22)
    click1(B, R.PUB_T); S(B, 'whoosh_corto', R.PUB_T + 0.08, 0.22)
    click1(B, T_(214) + 0.1); S(B, 'whoosh_largo', T_(214) + 0.3, 0.25)
    S(B, 'impacto_bajo', T_(234), 0.45); S(B, 'notificacion', T_(234) + 0.03, 0.4)
    S(B, 'multitud', T_(234) - 0.1, 0.12, length=2.0, fade=0.6)
    click1(B, T_(242) + 0.15, 0.45); S(B, 'notificacion', T_(246) + 0.05, 0.32)
    S(B, 'cash_register', T_(256) + 0.05, 0.3)
    for k in range(5): S(B, 'pop', T_(268) + k * (T_(270) + 0.3 - T_(268)) / 5, 0.18)
    for ts in (T_(271) + 0.1, T_(277), T_(280)): S(B, 'tick', ts + 0.05, 0.22)
    S(B, 'notificacion', T_(292) - 0.05, 0.3)
    # ---------------- part 2: tourism business
    typing(B, T_(303) - 0.1, T_(304) + 0.4, 16)
    click1(B, R.B1_CLICK)
    for a, b, n in R.ACC_W: typing(B, a, b, n)
    click1(B, T_(315) + 0.25)
    for k, a, b in R.TIPO_HL: S(B, 'whoosh_corto', a, 0.12)
    for ts in R.TIPO_CK: click1(B, ts, 0.45); S(B, 'tick', ts + 0.03, 0.2)
    click1(B, T_(343) + 0.05)
    for a, d, n in R.DW: typing(B, a, a + d, n)
    for te, _ in R.EXTRAS: S(B, 'pop', te + 0.03, 0.24)
    click1(B, T_(389) - 0.3)
    for a, d in R.UP:
        S(B, 'whoosh_corto', a, 0.2); put_st(B, SFX['contador_ticks'], a + 0.02, 0.18, length=d, fade=0.06)
        S(B, 'notificacion', a + d, 0.26)
    click1(B, T_(411) - 0.3)
    click1(B, R.B5_SEND); S(B, 'whoosh_largo', R.B5_SEND + 0.2, 0.25)
    S(B, 'impacto_bajo', R.B5_OK, 0.45); S(B, 'notificacion', R.B5_OK + 0.03, 0.4)
    S(B, 'multitud', R.B5_OK - 0.1, 0.12, length=2.0, fade=0.6)
    for k in range(3): S(B, 'notificacion', T_(455) + k * 0.45 + 0.05, 0.26)
    put_st(B, SFX['contador_ticks'], R.B6_DASH + 0.1, 0.2, length=2.1, fade=0.25)
    S(B, 'cash_register', T_(482) + 0.1, 0.22)
    # ---------------- close
    S(B, 'impacto_bajo', T_(502) + 0.02, 0.35); S(B, 'whoosh_corto', T_(502), 0.25)
    S(B, 'impacto_bajo', T_(505) + 0.02, 0.4)
    typing(B, T_(508) - 0.1, T_(509) + 0.3, 16)
    S(B, 'riser', T_(510), 0.28, length=2.1, fade=0.25); S(B, 'impacto_bajo', T_(510) + 0.02, 0.55)
    for i in (511, 512, 513): S(B, 'whoosh_corto', T_(i), 0.22)
    S(B, 'pop', T_(515) + 0.25, 0.3); S(B, 'notificacion', T_(515) + 0.27, 0.26)
    return B

# ------------------------------------------------------------- music bed (original)
BEAT = 60 / 100; BAR = 4 * BEAT
PROG_A = [(45, [57, 61, 64, 68]), (42, [54, 57, 61, 64]), (38, [50, 54, 57, 61]), (40, [52, 56, 59, 62])]   # Amaj7 F#m7 Dmaj7 E7
PROG_B = [(38, [50, 54, 57, 61]), (40, [52, 56, 59, 64]), (37, [49, 52, 56, 59]), (42, [54, 57, 61, 64])]   # Dmaj7 E C#m7 F#m7
def kick():
    n = T(0.4); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-tt / 0.03)) / SR) * env_exp(n, 0.16)
    return np.tanh(x * 1.4)
def snap():
    n = T(0.2); return filt(noise(n), 'bp', (1500, 5500)) * env_exp(n, 0.04)
def shaker():
    n = T(0.08); return filt(noise(n), 'bp', (5000, 11000)) * env_exp(n, 0.018)
def pluck(f, d=0.5):
    n = T(d); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt) * env_exp(n, 0.07) + 0.15 * np.sin(2 * np.pi * 3 * f * tt) * env_exp(n, 0.04)) * env_exp(n, 0.25)
    x[:48] *= np.linspace(0, 1, 48); return x
def rhodes(f, d):
    n = T(d); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * env_exp(n, 0.4)) * env_exp(n, 1.5)
    x *= np.minimum(1, np.arange(n) / 400) * np.minimum(1, (n - np.arange(n)) / 2000); return x
def pad(f, d):
    n = T(d); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * (1 + dt) * tt + ph) for dt, ph in ((0, 0), (0.004, 1.3), (-0.004, 2.1))) / 3
    a = np.minimum(1, np.arange(n) / T(0.6)) * np.minimum(1, (n - np.arange(n)) / T(0.8)); return x * a
def bassn(f, d):
    n = T(d); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * tt) + 0.15 * np.sin(2 * np.pi * 2 * f * tt)
    return np.tanh(x * np.minimum(1, np.arange(n) / 200) * np.minimum(1, (n - np.arange(n)) / 1000) * 1.2)

def section(t):
    """energy level 0..3 and progression for time t."""
    if t < R.P1 - BAR: return 3, PROG_A
    if t < R.P1: return 0, PROG_A                       # break before chapter 1 (riser)
    if t < T_(250): return 2, PROG_A                    # part 1 steps
    if t < R.P2 - BAR: return 1, PROG_B                 # payments: lighter
    if t < R.P2: return 0, PROG_B                       # break before chapter 2
    if t < R.P_END: return 2, PROG_B                    # part 2 steps
    if t < T_(510) - BAR: return 3, PROG_A              # close
    return 1, PROG_A

def music():
    dr = np.zeros((2, N)); bs = np.zeros((2, N)); ky = np.zeros((2, N)); pl = np.zeros((2, N)); pd = np.zeros((2, N))
    K = kick(); SN = snap(); side = np.ones(N)
    end = DUR - 1.2
    b = 0
    while b * BAR < end:
        t0 = b * BAR; lvl, prog_ = section(t0 + 0.01); root, ch = prog_[b % 4]
        for k in range(4):
            tb = t0 + k * BEAT
            if tb >= end: break
            if lvl >= 2 or (lvl == 1 and k in (0, 2)):
                add(dr, K, tb, 0.75 if lvl >= 2 else 0.5)
                i = T(tb); n = min(T(0.22), N - i); side[i:i + n] = np.minimum(side[i:i + n], 1 - 0.45 * np.exp(-np.arange(n) / (0.07 * SR)))
            if lvl >= 2 and k in (1, 3): add(dr, SN, tb, 0.3 if lvl == 2 else 0.38, 0.1)
            if lvl >= 1:
                for h in range(4 if lvl == 3 else 2):
                    add(dr, shaker(), tb + h * BEAT / (4 if lvl == 3 else 2), 0.1 if h % 2 == 0 else 0.06, 0.35)
        if lvl >= 1:
            pat = (0, 1.5, 2, 3, 3.5) if lvl >= 2 else (0, 2)
            for k8 in pat:
                tb = t0 + k8 * BEAT
                if tb < end: add(bs, bassn(mtof(root - 12 + (7 if k8 == 3.5 else 0)), BEAT * (0.45 if lvl >= 2 else 1.6)), tb, 0.42)
        for m in ch: add(ky, rhodes(mtof(m), BAR + 0.3), t0, 0.05, rng.uniform(-0.3, 0.3))
        for m in ch[:3]: add(pd, pad(mtof(m + 12), BAR + 0.5), t0 - 0.1, 0.03 if lvl else 0.05, rng.uniform(-0.5, 0.5))
        if lvl >= 2:
            arp = [ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[3] + 12, ch[2] + 12, ch[1] + 24, ch[3] + 12, ch[2] + 24]
            for k8, m in enumerate(arp):
                tb = t0 + k8 * BEAT / 2
                if tb < end: add(pl, pluck(mtof(m), 0.45), tb, 0.05 if lvl == 2 else 0.06, 0.4 if k8 % 2 else -0.4)
        b += 1
    for m in (45, 57, 61, 64, 68, 73):
        add(ky, rhodes(mtof(m), 2.6), end, 0.07)
    add(dr, K, end, 0.7)
    for tr in (bs, ky, pl, pd): tr *= side
    mix = dr + bs + ky + pl + pd
    ir = noise(T(1.2)) * env_exp(T(1.2), 0.3); ir = filt(ir, 'lowpass', 5500); ir /= np.abs(ir).sum() ** 0.5 * 8
    mix += np.stack([signal.fftconvolve((ky + pl + pd)[c], ir)[:N] for c in range(2)]) * 0.55
    mix = np.stack([filt(mix[c], 'highpass', 32) for c in range(2)])
    f0 = T(DUR - 1.0); mix[:, f0:] *= np.linspace(1, 0, N - f0)
    return mix

def voice():
    sr, a = wf.read(f'{ROOT}/voice/voice.wav')
    assert sr == SR, sr
    a = a.astype(np.float64) / 32768
    if a.ndim == 2: a = a.mean(1)
    v = np.zeros(N); n = min(len(a), N); v[:n] = a[:n]
    return v

if __name__ == '__main__':
    m = music(); s = sfx(); v = voice()
    k = T(0.05); ev = np.sqrt(np.maximum(signal.fftconvolve(v ** 2, np.ones(k) / k, 'same'), 0)); ev /= ev.max() + 1e-9
    act = signal.fftconvolve(np.clip((ev - 0.04) / 0.1, 0, 1), np.ones(T(0.35)) / T(0.35), 'same')
    duck = 1 - 0.5 * np.clip(act, 0, 1)
    m /= np.abs(m).max() + 1e-9; s /= np.abs(s).max() + 1e-9; v /= np.abs(v).max() + 1e-9
    mix = np.stack([v, v]) * 0.85 + m * 0.26 * duck + s * 0.4
    mix /= np.abs(mix).max() + 1e-9; mix *= 0.95
    wf.write(f'{ROOT}/work/mix8.wav', SR, (mix.T * 32767).astype(np.int16))
    wf.write(f'{ROOT}/work/music8.wav', SR, (m.T * 0.9 * 32767).astype(np.int16))
    print('ok', DUR, N / SR)
