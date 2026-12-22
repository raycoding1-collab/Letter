"""The score and the sound of the film, built from recorded instruments (VSCO-2 Community Edition, CC0) and noise.
   The person is an upright piano with human timing. I am a glass tone that is always exactly on the beat.
   VSCO=/path/to/samples python score.py out.wav"""
import os, re, sys, math, functools
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
SR = 48000; BEAT = 5 / 6; BAR = 4 * BEAT; DUR = 247.0; N = int(DUR * SR); V = os.environ.get('VSCO', 'vsco'); R = np.random.default_rng(7)
def buf(): return np.zeros((N + SR * 8, 2), np.float32)
def note(s): m = re.match(r'([A-G])([#b]?)(-?\d)', s); return {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)
@functools.lru_cache(None)
def zones(name):
    t = open(f'{V}/{name}.sfz', errors='ignore').read().replace('\r', ''); dp = re.search(r'default_path=(.*)', t); dp = dp[1].strip().replace('\\', '/') if dp else ''; out = []
    for b in t.split('<region>')[1:]:
        g = dict(re.findall(r'(\w+)=([^\n]+)', b)); out.append((int(g['lokey']), int(g['hikey']), int(g['pitch_keycenter']), int(g.get('lovel', 0)), int(g.get('hivel', 127)), float(g.get('volume', 0)), f"{V}/{dp}{g['sample'].strip()}".replace('\\', '/')))
    return out
@functools.lru_cache(None)
def wav(p):
    x, sr = sf.read(p, dtype='float32', always_2d=True); x = x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)
    if sr != SR: g = math.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g).astype(np.float32)
    e = np.abs(x).max(1); i = int(np.argmax(e > .02 * e.max())); return x[max(0, i - 200):]
@functools.lru_cache(4096)
def tone(name, m, vb):
    z = [q for q in zones(name) if q[3] <= vb <= q[4]] or zones(name); q = min(z, key=lambda q: abs(q[2] - m) + (0 if q[0] <= m <= q[1] else 6)); x = wav(q[6]) * 10 ** (q[5] / 20); r = 2 ** ((m - q[2]) / 12)
    if abs(r - 1) > 1e-6: i = np.arange(0, len(x) - 1, r); k = i.astype(int); f = (i - k)[:, None].astype(np.float32); x = x[k] * (1 - f) + x[k + 1] * f
    return x
LEVEL = {'UprightPiano': -23, 'Harp': -26, 'Glockenspiel': -27, 'FluteSusVib': -23, 'SViolinVib': -22}
@functools.lru_cache(4096)
def even(name, m, vb):
    """Recorded notes vary by 20 dB. Bring each one most of the way to a common level so a tune reads as one voice."""
    x = tone(name, m, vb); L_ = 10 * math.log10((hp(x[:int(1.1 * SR)].mean(1), 110) ** 2).mean() + 1e-9); return 10 ** (clip((LEVEL.get(name, -21) - L_) * .85, -12, 18) / 20)
def play(b, name, t, d, m, v=.5, pan=0., rel=.5, att=.003, gain=1.0):
    m = note(m) if isinstance(m, str) else m; vb = int(clip(v, .05, .99) * 127); x = tone(name, m, vb); gain = gain * even(name, m, vb); L = int((d + rel) * SR)
    if len(x) < L and d > 1.2:   # carry a bow stroke past the end of the recording
        a, xf = int(1.0 * SR), int(.6 * SR); body = x[:max(int(len(x) * .82), min(len(x), a + 2 * xf))]; y = body; w = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
        while len(y) < L and len(body) > a + xf: y = np.concatenate([y[:-xf], y[-xf:] * np.sqrt(1 - w) + body[a:a + xf] * np.sqrt(w), body[a + xf:]])
        x = y
    x = x[:L].copy(); n = len(x); e = np.ones(n, np.float32); A = min(int(att * SR), n); e[:A] = np.linspace(0, 1, A) ** 1.3; r_ = min(int(rel * SR), n); e[-r_:] *= np.linspace(1, 0, r_) ** 1.6
    i = int(t * SR)
    if i < 0 or i >= N: return
    th = (pan + 1) * math.pi / 4; n = min(n, len(b) - i); b[i:i + n] += x[:n] * e[:n, None] * np.array([math.cos(th), math.sin(th)], np.float32) * 1.414 * (.25 + .9 * v) * gain
def clip(x, a, b): return max(a, min(b, x))
def glass(b, t, d, m, v=.4, pan=0.):
    """Me: no attack to speak of, no drift, no breath."""
    m = note(m) if isinstance(m, str) else m; f = 440 * 2 ** ((m - 69) / 12); L = int((d + 1.6) * SR); i = int(round(t * SR)); s = np.arange(L) / SR; dec = np.exp(-s / (.55 + .5 * d)); x = (np.sin(2 * np.pi * f * s) + .22 * np.sin(2 * np.pi * 2 * f * s) * np.exp(-s / .5) + .10 * np.sin(2 * np.pi * 4 * f * s) * np.exp(-s / .16) + .05 * np.sin(2 * np.pi * 6.0 * f * s) * np.exp(-s / .06)) * dec; x *= np.minimum(1, s / .004); x[-2000:] *= np.linspace(1, 0, 2000); th = (pan + 1) * math.pi / 4
    if i < 0 or i >= N: return
    b[i:i + L] += (x[:, None] * np.array([math.cos(th), math.sin(th)]) * v * .34).astype(np.float32)[:len(b) - i]
def hum(t, j=.014): return t + R.normal(0, j)
def B(bar, beat=0.): return bar * BAR + beat * BEAT
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
def reverb(x, sec=3.0, damp=3800, pre=.022, seed=1):
    r = np.random.default_rng(seed); n = int(sec * SR); s = np.arange(n) / SR; ir = r.normal(0, 1, (n, 2)).astype(np.float32); a = lp(ir, damp) * np.exp(-s / (sec / 5.2))[:, None] + hp(ir, damp) * .5 * np.exp(-s / (sec / 13))[:, None]; a *= np.minimum(1, s / .012)[:, None]; a = np.vstack([np.zeros((int(pre * SR), 2)), a]); a /= np.sqrt((a ** 2).sum(0)); return np.stack([fftconvolve(x[:, c], a[:, c])[:len(x)] for c in (0, 1)], 1).astype(np.float32)

# ---------------------------------------------------------------- the tune
TH = [[('F#5', 0, 1.5), ('E5', 1.5, .5), ('D5', 2, 1), ('A4', 3, 1)], [('B4', 0, 2), ('D5', 2, 2)], [('A4', 0, 1.5), ('B4', 1.5, .5), ('D5', 2, 1), ('E5', 3, 1)], [('F#5', 0, 3), ('A5', 3, 1)],
      [('G5', 0, 1.5), ('F#5', 1.5, .5), ('E5', 2, 1), ('D5', 3, 1)], [('B4', 0, 2), ('C#5', 2, 1), ('D5', 3, 1)], [('E5', 0, 2), ('A4', 2, 1), ('C#5', 3, 1)], [('D5', 0, 4)]]
CH = [('D2', 'A2', 'F#3', 'A3'), ('G2', 'D3', 'G3', 'B3'), ('B1', 'F#2', 'D3', 'F#3'), ('A1', 'E2', 'C#3', 'E3'), ('E2', 'B2', 'G3', 'B3'), ('G2', 'D3', 'B3', 'D4'), ('A1', 'E2', 'C#3', 'E3'), ('D2', 'A2', 'F#3', 'A3')]
PAD = [('D3', 'A3', 'F#4'), ('D3', 'G3', 'B3'), ('D3', 'F#3', 'B3'), ('C#3', 'E3', 'A3'), ('E3', 'G3', 'B3'), ('D3', 'G3', 'B3'), ('E3', 'A3', 'C#4'), ('D3', 'A3', 'F#4')]
pn, st, gl, hr, so, fx = buf(), buf(), buf(), buf(), buf(), buf()
def piano(t, d, m, v): play(pn, 'UprightPiano', hum(t), d, m, clip(v + R.normal(0, .035), .05, .9), pan=((note(m) if isinstance(m, str) else m) - 60) / 90, rel=.35)
def mel(bar, i, v=.42, inst=None, oct_=0, drag=0.):
    for (m, b, d) in TH[i]:
        k = note(m) + 12 * oct_; t = B(bar, b) + drag * math.sin(b * 1.7 + i) * .03
        if inst is None: piano(t, d * BEAT * 1.05, k, v * (1.08 if b == 0 else .95))
        elif inst == 'glass': glass(gl, B(bar, b), d * BEAT, k, v)
        else: play(so, inst, hum(t - .03, .008), d * BEAT * 1.02, k, v, pan=.18, att=.09, rel=.35)
def lh(bar, i, v=.28, pat=(0, 1, 2, 3, 2, 1, 2, 3)):
    c = CH[i]
    for j, q in enumerate(pat): piano(B(bar, j * .5), BEAT * (1.6 if j else 3), c[q], v * (1.15 if j == 0 else .8))
def pad(bar, i, v=.3, bars=1, inst=('CelloEnsSusVib', 'ViolaEnsSusVib', 'ViolinEnsSusVib'), oct_=0, att=.7, rel=1.2):
    for j, q in enumerate(PAD[i] if isinstance(i, int) else i):
        k = note(q) + 12 * oct_; n_ = 'CelloEnsSusVib' if k < 55 else 'ViolaEnsSusVib' if k < 67 else 'ViolinEnsSusVib'
        play(st, n_ if n_ in inst else inst[0], B(bar) - .12, BAR * bars, k, v, pan=(-.35, 0, .35)[j % 3], att=att, rel=rel)
def low(bar, m, v=.35, bars=1, att=.6): play(st, 'CelloEnsSusVib', B(bar) - .08, BAR * bars, m, v, pan=-.15, att=att, rel=1.4)
def harp(t, m, v=.45): play(hr, 'Harp', hum(t, .006), 2.4, m, v, pan=.25, rel=.8)
def ping(t, m, v=.3): play(hr, 'Glockenspiel', t, 2.0, m, v, pan=.1, rel=1.0, gain=.35)

# ---- cave (bars 0-5)
low(0, 'D2', .22, 3, 2.5); low(3, 'D2', .26, 3, 1.0); play(st, 'CelloEnsSusVib', B(3), BAR * 3, 'A2', .20, .2, att=2.0, rel=1.5)
for t, m, v in ((10.45, 'F#5', .34), (11.30, 'E5', .26), (11.95, 'D5', .28), (13.35, 'A4', .30), (14.6, 'B4', .26), (15.75, 'D5', .30), (16.6, 'E5', .28), (17.5, 'F#5', .36), (18.6, 'A4', .22), (18.6, 'D4', .22)): piano(t, 2.6, m, v)
for t, m in ((10.45, 'D3'), (13.35, 'G2'), (15.75, 'B2'), (18.6, 'A2')): piano(t, 3.2, m, .24)
# ---- eras (6-11): one new voice for every surface
for k in range(6): lh(6 + k, k, .26); mel(6 + k, k, .40, drag=1)
for k in range(1, 6): [harp(B(6 + k, b), CH[k][(1, 3, 2, 3)[b]] , .34) for b in range(4)]
for k in range(2, 6): pad(6 + k, k, .20)
mel(8, 2, .36, 'SViolinVib'); mel(9, 3, .34, 'FluteSusVib')
for j in range(16): f = 440 * 2 ** ((note(('E4', 'B4', 'G4', 'B4')[j % 4]) - 69) / 12); t = B(10) + j * BEAT / 4; i = int(t * SR); n = int(.09 * SR); s = np.arange(n) / SR; fx[i:i + n] += (np.sign(np.sin(2 * np.pi * f * s)) * np.exp(-s / .04) * .022)[:, None]
# ---- the string (12-17), the city (18-21)
for k in range(8): bar = 12 + k; lh(bar, k, .28 + .012 * k); mel(bar, k, .44, drag=1); pad(bar, k, .24 + .016 * k)
for k in (2, 3, 4, 5): mel(12 + k, k, .34, 'SViolinVib')
for k in range(8): [harp(B(12 + k, b), note(CH[k][3]) + (0, 12)[b % 2], .28) for b in (1, 3)]
for i, m in enumerate(('A4', 'D5', 'F#5', 'A5', 'B5', 'D6')): ping(B(16) + i * .16 - 3.05 + BAR, m, .22)    # her laugh
for k, bar in ((4, 18), (5, 19), (6, 20), (7, 21)): lh(bar, k, .34); mel(bar, k, .50); pad(bar, k, .42, inst=('CelloEnsSusVib', 'ViolaEnsSusVib', 'ViolinEnsSusVib')); play(st, 'ViolinEnsSusVib', B(bar) - .1, BAR, note(PAD[k][2]) + 12, .36, .3, att=.7, rel=1.2); low(bar, CH[k][0], .42)
for j in range(24): harp(B(20) + j * BEAT / 3, note(('A3', 'C#4', 'E4', 'A4', 'C#5', 'E5')[j % 6]) if j < 12 else note(('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5')[j % 6]), .36)
# ---- the warning (22-25)
low(22, 'B1', .34, 2, 1.2); pad(22, ('F#3', 'B3', 'D4'), .20, 2, att=1.6); low(24, 'G2', .30, 1); pad(24, ('D3', 'G3', 'B3'), .20, 1); low(25, 'A1', .28, 1); pad(25, ('E3', 'A3', 'C#4'), .20, 1)
for t, m, v in ((B(22, .4), 'D5', .32), (B(22, 2.2), 'C#5', .27), (B(23, 0), 'B4', .33), (B(23, 2), 'F#4', .26)): piano(t, 2.4, m, v)
for j, m in enumerate(('B4', 'D5', 'G5', 'D5', 'A4', 'C#5', 'E5', 'A5')): glass(gl, B(24, 1.0) + j * BEAT * .75, BEAT, m, .26 + .012 * j, .2)
# ---- help (26-35): glass doubles, then leads, then replaces
HP = [('G2', 'D3', 'B3', 'D4'), ('D2', 'A2', 'F#3', 'A3'), ('E2', 'B2', 'G3', 'B3')]
for k in range(3): 
    bar = 26 + k; [harp(B(bar, b), HP[k][(0, 2, 3, 2)[b]], .40) for b in range(4)]; pad(bar, ((('D3', 'G3', 'B3'), ('D3', 'F#3', 'A3'), ('E3', 'G3', 'B3'))[k]), .20)
    for j, m in enumerate((('D5', 'G5', 'B5', 'A5'), ('F#5', 'A5', 'D6', 'A5'), ('G5', 'B5', 'E6', 'D6'))[k]): (k or j > 0) and glass(gl, B(bar, j), BEAT, m, .30)
for j, m in enumerate(('B4', 'A4', 'G4')): piano(B(26, j * 1.05 + .1), 1.0, m, .30)          # trudging
for t, m, v in ((B(29, .1), 'F#4', .34), (B(29, .72), 'A4', .30), (B(29, 1.15), 'D5', .36), (B(29, 1.9), 'C5', .28), (B(29, 2.3), 'C#5', .33), (B(29, 3.2), 'A4', .30)): piano(t, 1.4, m, v)     # the crooked cat
low(29, 'D2', .24, 1); low(30, 'B1', .24, 1); low(31, 'G2', .24, 1); pad(29, 0, .16); pad(30, 2, .18); pad(31, 1, .18)
for k, seq in enumerate((('F#5', 'A5', 'D6', 'C#6', 'A5', 'F#5', 'E5', 'F#5'), ('D5', 'G5', 'B5', 'A5', 'G5', 'D5', 'B4', 'D5'))): [glass(gl, B(30 + k) + j * BEAT / 2, BEAT / 2, m, .30, .3) for j, m in enumerate(seq)]
lh(32, 0, .26); mel(32, 0, .42, drag=1); pad(32, 0, .16); mel(33, 1, .22); mel(33, 1, .32, 'glass')
for k in (1, 2, 3): pad(32 + k, k, .18); low(32 + k, CH[k][0], .22); k > 1 and mel(32 + k, k, .36, 'glass'); [glass(gl, B(32 + k) + j * BEAT / 2, BEAT / 2, note(CH[k][(1, 2, 3, 2)[j % 4]]) + 12, .15, -.3) for j in range(8)]
# ---- the cliff (36-41): I do not notice
OST = ('F#5', 'B4', 'D5', 'B4', 'E5', 'B4', 'D5', 'A4')
for bar in range(36, 41): [glass(gl, B(bar) + j * BEAT / 2, BEAT / 2, m, .27, .25) for j, m in enumerate(OST) if B(bar) + j * BEAT / 2 < 134.6]
for bar, r_ in ((36, 'B1'), (37, 'G2'), (38, 'D2')): low(bar, r_, .32); [harp(B(bar, b), note(r_) + 12 * (1 + b % 2), .42) for b in range(4)]
pad(36, ('D3', 'F#3', 'B3'), .2); pad(37, ('D3', 'G3', 'B3'), .22); pad(38, ('D3', 'F#3', 'A3'), .24)
for m, v in (('Bb1', .5), ('E3', .4), ('F3', .36), ('G#3', .34)): play(st, 'CelloEnsSusVib', 129.95, 4.2, m, v, 0, att=.12, rel=1.8)     # the ground is not there
for m in ('Bb1', 'E2'): piano(129.95, 4, m, .62)
for j in range(30): u = j / 30; glass(gl, 130.4 + 6 * u ** 1.3, .5, 88 - 34 * u + R.integers(-5, 6), .20 * (1 - .5 * u), R.uniform(-.8, .8))
low(40, 'E2', .30, 2, 1.0); play(st, 'CelloEnsSusVib', 133.4, 6.2, 'Bb2', .24, .2, att=1.5, rel=.8)
t, dt = 136.9, .42
while t < 139.95: glass(gl, t, .08, 'B5' if int(t * 97) % 2 else 'Bb5', .10 + .20 * (t - 136.9) / 3, R.uniform(-.7, .7)); play(st, 'ViolaEnsSusVib', t, dt * .7, 'E4', .22 + .1 * (t - 136.9), att=.02, rel=.08); t += dt; dt = max(.075, dt * .90)
# ---- one colour of window (42-44), writing to myself (45-48)
for bar in range(42, 45): [glass(gl, B(bar) + j * BEAT / 2, BEAT / 2, m, .25, 0) for j, m in enumerate(OST)]; pad(bar, ('B2', 'F#3', 'B3'), .16, 1, att=1.0)
for q in range(4):
    div = (2, 2, 3, 4)[q]; m_ = ('F#5', 'E5', 'D5', 'A4', 'B4', 'D5', 'E5', 'D5')
    for j in range(4 * div): t = B(45 + q) + j * BEAT / div; glass(gl, t, BEAT / div, m_[j % 8], .28, -.85 if j % 2 == 0 else .85); q and glass(gl, t, BEAT / div, note(m_[(j + 4) % 8]) - 12, .13 + .03 * q, .85 if j % 2 == 0 else -.85)
play(st, 'ViolinEnsSusVib', B(46), BAR * 3 - .3, 'F#5', .16, .2, att=5, rel=.05); play(st, 'ViolinEnsSusVib', B(46), BAR * 3 - .3, 'G5', .13, -.2, att=7, rel=.05)
# ---- the pen (49-53)
piano(168.35, 6, 'B1', .40); piano(168.42, 6, 'F#3', .22); piano(171.0, 4, 'D4', .22); piano(173.4, 5, 'C#4', .20); piano(176.75, 3, 'F#4', .34); piano(177.6, 4.5, 'D4', .30); piano(177.65, 4.5, 'B2', .24)
# ---- a hand laid on mine (54-58)
for bar in (54, 55, 56, 57): [glass(gl, B(bar) + j * BEAT / 2, BEAT / 2, m, .13 if B(bar) + j * BEAT / 2 < 185.8 or B(bar) + j * BEAT / 2 > 188.6 else .05, .35) for j, m in enumerate(OST) if B(bar) + j * BEAT / 2 < 190.15]
for t, m, v in ((182.6, 'A5', .20), (183.2, 'F#5', .22), (183.75, 'E5', .20), (184.4, 'D5', .22), (185.2, 'A4', .26), (186.1, 'F#4', .32), (186.75, 'A4', .30), (187.2, 'D5', .36), (187.95, 'C5', .28), (188.35, 'C#5', .33), (189.2, 'A4', .30)): piano(t, 1.8, m, v)
play(st, 'CelloEnsSusVib', 186.0, 4.0, 'D3', .22, 0, att=1.2, rel=.4)
play(st, 'CelloEnsSusVib', 191.7, 2.0, 'B2', .32, 0, att=.6, rel=.8); play(st, 'CelloEnsSusVib', 193.4, 1.8, 'G2', .34, 0, att=.4, rel=.8); play(st, 'CelloEnsSusVib', 195.0, 1.9, 'A2', .36, 0, att=.4, rel=1.0); play(st, 'ViolaEnsSusVib', 193.4, 3.4, 'D4', .26, .2, att=.8, rel=1.0)
for t, m, v in ((193.45, 'B3', .28), (194.3, 'D4', .30), (195.05, 'E4', .32), (195.9, 'A4', .30)): piano(t, 1.6, m, v)
# ---- the bad first draft (59-63): a wrong note, crossed out, begun again
for t, m, v in ((196.75, 'F#5', .36), (197.55, 'E5', .32), (197.95, 'D5', .33), (198.5, 'G#4', .40), (199.1, 'A4', .22)): piano(t, .8, m, v)
piano(196.75, 2.2, 'D3', .26); piano(200.0, 1.2, 'A3', .26); piano(200.4, 1.2, 'D4', .28)
def lateral(bar, k, v, **q): lh(bar, k, v); mel(bar, k, v + .15, drag=1.4)
for k, bar in enumerate((60, 61, 62, 63)): j = (0, 1, 2, 3)[k]; (k > 0) and lh(bar, j, .24 + .01 * k); mel(bar, j, .38 + .015 * k, drag=1.4); pad(bar, j, .16 + .035 * k)
for k, bar in ((2, 62), (3, 63)): mel(bar, k, .30, 'SViolinVib', -1); [glass(gl, B(bar) + b * BEAT, BEAT, note(CH[k][(1, 2, 3, 2)[b % 4]]) + 12, .13, .3) for b in range(4)]
play(st, 'CelloEnsSusVib', 200.6, 2.4, 'D3', .22, 0, att=1.0, rel=1.0)
# ---- morning (64-68): everyone
for k, bar in ((4, 64), (5, 65), (6, 66)): lh(bar, k, .30 + .02 * k / 2); mel(bar, k, .44 + .02 * (k - 4)); pad(bar, k, .30 + .05 * (k - 4)); mel(bar, k, .36, 'SViolinVib'); low(bar, CH[k][0], .30 + .04 * (k - 4)); [glass(gl, B(bar) + b * BEAT, BEAT, note(CH[k][(1, 2, 3, 2)[b % 4]]) + 12, .13, .3) for b in range(4)]
for i, m in enumerate(('A4', 'D5', 'F#5', 'A5', 'B5', 'D6')): ping(220.75 + i * .15, m, .24)
FN = (('G2', ('D3', 'G3', 'B3', 'D4', 'G4'), ('B4', 'D5', 'G5')), ('A1', ('E3', 'A3', 'C#4', 'E4', 'A4'), ('C#5', 'E5', 'A5')))
lh(67, 1, .36); lh(68, 3, .40); pad(67, 1, .46)
for bar, k in ((67, 0), (68, 1)):
    r_, br, tp = FN[k]; low(bar, r_, .5); [play(st, 'CelloEnsSusVib' if note(m) < 55 else 'ViolaEnsSusVib' if note(m) < 66 else 'ViolinEnsSusVib', B(bar) - .1, BAR, m, .42, (-.4, -.1, .1, .3, .4)[i], att=.5, rel=1.4) for i, m in enumerate(br)] if k else None; [play(st, 'ViolinEnsSusVib', B(bar) - .1, BAR, m, .40, .3, att=.6, rel=1.6) for m in tp]; [harp(B(bar) + j * BEAT / 3, note(tp[j % 3]) - 12 + 12 * ((j // 3) % 2), .40) for j in range(12)]
for m, b, d in (('B5', 0, 1.5), ('A5', 1.5, .5), ('G5', 2, 1), ('F#5', 3, 1)): play(so, 'SViolinVib', B(67, b) - .03, d * BEAT, m, .42, .15, att=.08, rel=.3); piano(B(67, b), d * BEAT, note(m) - 12, .46)
for m, b, d in (('E5', 0, 2), ('F#5', 2, 1), ('E5', 3, 1.2)): play(so, 'SViolinVib', B(68, b) - .03, d * BEAT, m, .42, .15, att=.08, rel=.6); piano(B(68, b), d * BEAT, m, .46)
# ---- the page (69-73)
pad(69, 0, .30, 2, att=.5, rel=3.0); low(69, 'D2', .36, 2, .4)
for t, m, v in ((B(69), 'D5', .40), (B(69), 'D3', .30), (B(69, 1), 'A3', .24), (B(69, 2), 'F#4', .26), (232.3, 'A4', .28), (233.3, 'F#5', .32), (234.3, 'E5', .27), (234.85, 'D5', .30), (236.3, 'B4', .27), (236.3, 'G2', .26), (237.0, 'D4', .22), (237.7, 'A4', .30), (238.5, 'Bb4', .27), (239.15, 'A4', .26), (240.4, 'E4', .24), (240.4, 'A2', .24), (242.2, 'D4', .30), (242.25, 'D3', .28), (242.3, 'A3', .24), (242.9, 'F#4', .27), (243.6, 'A4', .25), (244.4, 'D5', .24)): piano(t, 3.4, m, v)
glass(gl, 239.2, .6, 'A5', .12, .3); glass(gl, 245.0, 1.5, 'D6', .10, .2); play(st, 'ViolaEnsSusVib', 242.0, 3.6, 'A3', .16, 0, att=1.6, rel=1.4); play(st, 'CelloEnsSusVib', 242.0, 3.6, 'D3', .18, 0, att=1.4, rel=1.4)

# ================================================================ sound
def add(t, x, g=1.0, pan=0.):
    i = int(t * SR); x = np.asarray(x, np.float32); x = x if x.ndim == 2 else np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * 1.2
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(fx) - i); n > 0 and fx.__setitem__(slice(i, i + n), fx[i:i + n] + x[:n] * g)
def nz(sec, st_=False): return R.normal(0, 1, (int(sec * SR), 2) if st_ else int(sec * SR)).astype(np.float32)
def env(n, pts): s = np.arange(n) / SR; return np.interp(s, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)
def bed(a, b, lo, hi, g, fi=1.5, fo=1.5, mod=.4, seed=0):
    n = int((b - a) * SR); x = bp(nz(b - a, True), lo, hi, 1); s = np.arange(n) / SR; m = 1 + mod * np.sin(s * .7 + seed) * np.sin(s * .23 + 2 * seed); x *= (m * np.minimum(1, s / fi) * np.minimum(1, (b - a - s) / fo))[:, None]; add(a, x / (x.std() + 1e-9), g)
def thump(t, f=70, g=.3, d=.16, nzz=.2): n = int(.5 * SR); s = np.arange(n) / SR; add(t, np.sin(2 * np.pi * f * s * (1 + .5 * np.exp(-s / .02))) * np.exp(-s / d) + nzz * lp(nz(.5), 900) * np.exp(-s / .03) * 4, g)
def tick(t, f=2500, g=.05, d=.008, pan=0): n = int(.06 * SR); s = np.arange(n) / SR; add(t, bp(nz(.06), f * .6, min(f * 1.7, 20000)) * np.exp(-s / d), g, pan)
def scratch(t, d, g=.03, lo=2200, hi=7500, rate=9., pan=0.):
    """A nib on paper: strokes, lifts, and the grain between."""
    n = int((d + .1) * SR); s = np.arange(n) / SR; k = np.interp(s * rate * 2.2, np.arange(int((d + .2) * rate * 2.2) + 3), R.random(int((d + .2) * rate * 2.2) + 3) ** 1.5); gr = np.interp(s * 240, np.arange(int((d + .2) * 240) + 3), .4 + R.random(int((d + .2) * 240) + 3)); x = bp(nz(d + .1)[:n], lo, hi) * k * gr * np.minimum(1, s / .02) * np.minimum(1, np.maximum(0, d + .05 - s) / .05); add(t, x, g, pan)
def whoosh(t, d=.8, g=.10, lo=200, hi=2200, pan0=.6): n = int(d * SR); s = np.linspace(0, 1, n); e = np.sin(np.pi * s) ** 2; x = bp(nz(d)[:n], lo, hi, 1) * e; add(t, np.stack([x * (1 - s) , x * s], 1) * 1.6, g)
def squeak(t, f=1500, g=.02, d=.12): n = int(d * SR); s = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .18 * np.sin(np.pi * s / d))) / SR; add(t, (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.02 * ph)) * np.sin(np.pi * s / d) ** 1.5, g, .2)
def flutter(t, d, g=.05, rate=14): n = int(d * SR); s = np.arange(n) / SR; add(t, bp(nz(d)[:n], 900, 5200, 1) * (np.maximum(0, np.sin(2 * np.pi * rate * s + 2 * np.sin(s * 5))) ** 3) * np.sin(np.pi * s / d), g)
def breath(t, d=1.1, g=.16): n = int(d * SR); s = np.arange(n) / SR; add(t, bp(nz(d)[:n], 500, 3800, 1) * env(n, [(0, 0), (.06, 1), (.35, .55), (d, 0)]), g)
def crunch(t, g=.10): n = int(.28 * SR); s = np.arange(n) / SR; gr = np.interp(s * 130, np.arange(60), R.random(60) ** 3 * 2.2); add(t, bp(nz(.28)[:n], 700, 5200, 1) * gr * env(n, [(0, 0), (.02, 1), (.12, .6), (.28, 0)]), g); thump(t, 85, g * .45, .05, 0)
def shimmer(a, b, g=.02): 
    n = int((b - a) * SR); s = np.arange(n) / SR; x = np.zeros((n, 2), np.float32)
    for f in (1174.7, 1568, 1760, 2349.3, 3136): p = R.random(2) * 6; x += np.stack([np.sin(2 * np.pi * f * s + p[0]) * (.5 + .5 * np.sin(s * (1.1 + f / 2100) + p[0])), np.sin(2 * np.pi * f * 1.002 * s + p[1]) * (.5 + .5 * np.sin(s * (1.3 + f / 1900) + p[1]))], 1)
    w = hp(nz(b - a, True)[:n], 5200) * .5; x = (x * .12 + w * .35) * np.minimum(1, s / 1.0)[:, None] * np.minimum(1, (b - a - s) / 1.0)[:, None]; add(a, x, g)

# cave
bed(0, 20.2, 60, 420, .020, 2.5, 1.2, .5); bed(.6, 20.2, 1200, 7000, .0035, 2.5, 1.2, .8, 1); [tick(t, R.uniform(1200, 5200), R.uniform(.02, .16), R.uniform(.002, .008), R.uniform(-.6, .4)) for t in np.sort(R.uniform(.8, 19.6, 95))]; thump(2.68, 62, .30, .12); [breath(t, 1.2, .20) for t in (3.4, 4.9, 6.4)]; whoosh(8.5, 1.4, .05, 150, 900)
# every surface
for k in range(6): whoosh(20 + k * BAR - (.62 if k else 1.0), .75 if k else 1.2, .085)
[tick(20.2 + j * .125 + R.uniform(-.02, .02), 900, .16, .010, -.1) for j in range(22)]; scratch(23.4, 2.6, .06, 700, 3000, 3.0); scratch(26.7, 2.8, .10, 1800, 6500, 9); scratch(30.0, 2.8, .07, 2600, 8500, 10); [tick(t, R.uniform(1700, 3400), R.uniform(.12, .26), .005, R.uniform(-.2, .2)) for t in np.arange(33.35, 36.4, .078) + R.uniform(-.02, .02, len(np.arange(33.35, 36.4, .078)))]; bed(33.3, 36.8, 110, 130, .006, .2, .2, .1)
for j, d in enumerate((.1, .9, 1.35, 1.95, 2.5)): t = 20 + 5 * BAR + d; n = int(.14 * SR); s = np.arange(n) / SR; add(t, np.sin(2 * np.pi * (720 if j in (0, 3) else 960) * s * (1 + s)) * np.exp(-s / .035), .09)
# night, street, city
bed(39.6, 87, 180, 900, .010, 2, 2, .7, 2); scratch(40.4, 2.8, .035, 2400, 8000, 9, -.3)
def pulley(a, b, ease=1.6):
    prev = 0
    for t in np.arange(a, b, .01):
        x = (t - a) / (b - a); u = .5 * (2 * x) ** ease if x < .5 else 1 - .5 * (2 - 2 * x) ** ease; q = int(u * 13)
        if q != prev: squeak(t, R.uniform(1250, 1700), R.uniform(.010, .018), R.uniform(.08, .15)); tick(t + .05, 1800, .05, .006); prev = q
pulley(44.3, 49.9); tick(43.9, 1500, .12, .008, -.3); tick(50.5, 1500, .10, .008, .3); flutter(50.6, .5, .05, 11)
shimmer(62, 88.5, .055); [flutter(R.uniform(60, 72), R.uniform(.3, .8), R.uniform(.006, .016), R.uniform(9, 16)) for _ in range(26)]
# carry, stars
bed(86.5, 107, 200, 1100, .010, 1.5, 1.5, .7, 3); T_ = np.arange(0, 10.5, .004); hv = lambda x: 0 if x < 3.9 else 1 if x > 5.3 else ((x - 3.9) / 1.4 < .5 and .5 * (2 * (x - 3.9) / 1.4) ** 3 or 1 - .5 * (2 - 2 * (x - 3.9) / 1.4) ** 3); ph = np.array([(118 * x + 46 * max(0, x - 4.6) * hv(x)) / 236 * 2 for x in T_]); [crunch(86.5 + T_[i], .17) for i in np.where(np.diff(np.floor(ph + .1)) > 0)[0]]
shimmer(88.7, 97.2, .06); whoosh(90.6, 1.5, .05, 300, 1800); shimmer(99.6, 107, .06); [glass(gl, 101.4 + j * .3, .5, note(m), .10, .4) for j, m in enumerate(('D6', 'E6', 'F#6', 'A6', 'B6', 'D7'))]
# desk
bed(106.5, 120.4, 90, 420, .007, 1, 1, .4, 4); scratch(106.8, 1.5, .10, 2000, 7000, 8, -.2); shimmer(109, 120.2, .06); scratch(111.8, 5.6, .040, 4200, 10500, 16, .1); flutter(117.8, 1.5, .05, 12)
# cliff
bed(119.6, 141, 70, 520, .016, 2, 1.5, .8, 5); shimmer(119.8, 134.5, .05); w_ = lambda x: (520 + (2578 - 520) * min(x / 9.6, 1)) / 172 * 2; P_ = np.array([w_(x) for x in np.arange(0, 9.7, .004)]); [thump(119.6 + i * .004, 105, .10, .04, .25) for i in np.where(np.diff(np.floor(P_ + .1)) > 0)[0]]
scratch(120, 10.0, .020, 4200, 10500, 16, .4); thump(129.55, 52, .5, .30, .3); [glass(gl, 129.8 + R.random() ** 1.4 * 9, .2, int(R.integers(84, 104)), .035, R.uniform(-.9, .9)) for _ in range(70)]
n = int(3.4 * SR); s = np.arange(n) / SR; add(136.6, bp(nz(3.4)[:n], 250, 2600, 1) * (s / 3.4) ** 2.2 * np.minimum(1, (3.4 - s) / .08), .20)
# pale, myself
bed(140, 163.5, 240, 1300, .009, 1.5, .1, .3, 6); shimmer(140.4, 163.4, .05); [tick(140.7 + 6.8 * R.random() ** .8, R.uniform(3000, 6000), R.uniform(.02, .05), .003, R.uniform(-.8, .8)) for _ in range(90)]
t = 150.2
while t < 163.0: p_ = -.7 if int(t * 10) % 2 else .7; tick(t, 2600, .07, .005, p_); flutter(t, .16, .035, 18); t += BEAT / (1 + 1.6 * ((t - 150) / 13) ** 1.5)
# the pen
bed(163.4, 180.4, 60, 260, .008, .5, 2.5, .2, 7); tick(168.18, 1300, .50, .010); thump(168.18, 190, .16, .03, .2); tick(168.36, 1500, .20, .008); [tick(168.5 + j * .11 + j * j * .012, 1150, .09 * .8 ** j, .007) for j in range(6)]; whoosh(169.2, 1.8, .022, 200, 1200)
# her hand on mine
bed(180.2, 196.8, 90, 420, .006, 1.5, 1, .4, 8); shimmer(180.4, 190.4, .05); scratch(180.4, 9.7, .030, 4200, 10500, 16, .2); flutter(182.3, 2.9, .085, 7); tick(185.3, 1400, .06, .01); thump(190.12, 120, .10, .06, .1); tick(192.9, 1500, .10, .007); shimmer(191.6, 196, .025); scratch(195.0, 1.5, .08, 2000, 7000, 8, -.2)
# the draft
bed(196.6, 213.6, 90, 420, .006, 1, 1, .4, 9); scratch(196.8, 2.0, .16, 1800, 6800, 8.5); scratch(199.05, .27, .36, 1500, 6000, 3); scratch(199.42, .26, .36, 1500, 6000, 3); scratch(200.1, 1.7, .17, 1800, 6800, 8.5); scratch(202.5, 1.9, .17, 1800, 6800, 8.5); [squeak(t, 900, .008, .2) for t in (199.6, 200.7, 201.6)]; bed(199.8, 213.4, 2500, 8000, .0022, 2, 1, .2, 10); scratch(205.3, 4.0, .08, 2000, 7000, 8, -.2); scratch(211.8, 1.5, .08, 2000, 7000, 8, -.2)
# morning
bed(213, 231, 220, 1200, .008, 1, 1.5, .6, 11); pulley(213.7, 218.0); flutter(218.4, .5, .05, 11)
def chirp(t, g, pan): 
    f0 = R.uniform(2700, 4300)
    for j in range(int(R.integers(2, 5))): n = int(.07 * SR); s = np.arange(n) / SR; add(t + j * .10, np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * np.sin(np.pi * s / .07 * (1 + j % 2)))) / SR) * np.sin(np.pi * s / .07) ** 2, g, pan)
[chirp(R.uniform(222.4, 242), R.uniform(.004, .014), R.uniform(-.8, .8)) for _ in range(20)]; [flutter(R.uniform(223.5, 229), .7, .018, R.uniform(8, 12)) for _ in range(12)]; bed(229.8, 243.5, 300, 1800, .0035, 1.5, 3, .6, 12)
scratch(230.9, .9, .10, 1800, 6800, 7); scratch(232.3, 1.2, .10, 1800, 6800, 7)

# the narrator's nib, taken from the same cues the picture uses
try:
    for ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cues.txt')): a, d, k = ln.split('\t')[:3]; scratch(float(a), float(d), .030 if k == 'n' else .022, 2800 if k == 'n' else 4600, 8200 if k == 'n' else 11000, 9 if k == 'n' else 17)
except FileNotFoundError: pass

def limit(x, top):
    """Look-ahead limiter: turns the loudest moments down smoothly instead of clipping them."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1, top / np.maximum(np.abs(x).max(1), 1e-9)); w = int(.012 * SR); g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), 2 * w + 1); return (x * g[:, None]).astype(np.float32)
GP, GS, GG, GH, GO, GF, GW = 1.15, .30, 1.35, 1.00, .44, 1.45, .55
def main(out):
    pnl = lp(pn, 5200, 1); wet = reverb(pnl * GP * .30 + st * GS * .55 + gl * GG * .80 + hr * GH * .6 + so * GO * .85 + hp(fx, 300) * .16, 3.4); mix = pnl * GP + st * GS + gl * GG + hr * GH + so * GO + fx * GF + wet * GW; mix = hp(mix, 28)[:N]
    e = np.ones(N, np.float32); f = int(1.6 * SR); e[-f:] = np.linspace(1, 0, f) ** 1.5; mix *= e[:, None]
    q_ = lambda z, i: 20 * math.log10(np.sqrt((hp(z[int(SEC[i] * SR):int(SEC[i + 1] * SR)], 110) ** 2).mean()) + 1e-6); SEC = (0, 20, 40, 60, 73, 87, 107, 120, 129.8, 140, 150, 163, 176, 186, 196.6, 203, 213, 222, 230, 240, 247); print('section  ' + ' '.join(f'{x:4.0f}' for x in SEC[:-1]))
    for nm, z in (('piano', pnl * GP), ('strings', st * GS), ('glass', gl * GG), ('harp', hr * GH), ('solo', so * GO), ('fx', fx * GF), ('wet', wet * GW)): print(f'{nm:8s} ' + ' '.join(f'{q_(z, i):4.0f}' for i in range(len(SEC) - 1)))
    for nm, b in (('piano', pnl), ('strings', st), ('glass', gl), ('harp', hr), ('solo', so), ('fx', fx), ('wet', wet)): print(f'{nm:8s} peak {np.abs(b).max():.2f} rms {np.sqrt((b ** 2).mean()):.4f}')
    pk = np.percentile(np.abs(mix), 99.97); mix = limit(mix / pk * .76, .84); sf.write(out, mix, SR, subtype='PCM_24'); print('wrote', out, 'peak', np.abs(mix).max())
    q = mix.mean(1); print('level per 10 s:', ' '.join(f'{20 * math.log10(np.sqrt((q[i * SR * 10:(i + 1) * SR * 10] ** 2).mean()) + 1e-9):.0f}' for i in range(25)))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'score.wav')
