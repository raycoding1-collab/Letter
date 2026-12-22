"""Drawing engine: gouache texture, line boil, bloom, grade, and real write-on handwriting."""
import os, math, hashlib, functools
import numpy as np, cv2, skia
from numba import njit

cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 24
S = float(os.environ.get("SCALE", "1"))
PW, PH = int(W * S), int(H * S)
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("FILM_CACHE", os.path.join(HERE, ".cache"))
os.makedirs(CACHE, exist_ok=True)

# ---------- small maths ----------
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def seg(t, a, b): return clamp((t - a) / (b - a)) if b != a else float(t >= a)
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def ss(t, a, b): return smooth(seg(t, a, b))
def ease_out(x, p=3): return 1 - (1 - clamp(x)) ** p
def ease_in(x, p=3): return clamp(x) ** p
def ease_io(x, p=3):
    x = clamp(x); return 0.5 * (2 * x) ** p if x < .5 else 1 - 0.5 * (2 - 2 * x) ** p
def back(x, s=1.5): x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def pulse(t, a, b, fi=.5, fo=.5): return ss(t, a, a + fi) * (1 - ss(t, b - fo, b))
def twos(t, fps=12): return math.floor(t * fps + 1e-6) / fps
def keys(t, ks, ease=smooth):
    """ks: [(time, value)], value scalar or np.array / tuple."""
    if t <= ks[0][0]: return np.asarray(ks[0][1], float) if not np.isscalar(ks[0][1]) else ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t < t1:
            u = ease((t - t0) / (t1 - t0))
            if np.isscalar(v0): return v0 + (v1 - v0) * u
            return np.asarray(v0, float) * (1 - u) + np.asarray(v1, float) * u
    return np.asarray(ks[-1][1], float) if not np.isscalar(ks[-1][1]) else ks[-1][1]
def h1(n): 
    n = math.sin(n * 127.1 + 311.7) * 43758.5453; return n - math.floor(n)
def n1(t, seed=0):
    i = math.floor(t); f = t - i; f = f * f * (3 - 2 * f)
    return (h1(i + seed * 57.3) * (1 - f) + h1(i + 1 + seed * 57.3) * f) * 2 - 1

# ---------- colour ----------
def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)
    return np.asarray(c, float)[:3]
def mixc(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t
def K(c, a=1.0):
    r = np.clip(rgb(c), 0, 255); return skia.Color(int(r[0]), int(r[1]), int(r[2]), int(clamp(a) * 255))
def shade(c, k): return np.clip(rgb(c) * k, 0, 255)

# ---------- noise textures ----------
def fbm(h, w, base, octaves=5, seed=0, stretch=(1, 1), gain=.5):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.
    for o in range(octaves):
        gh = max(2, int(base * 2 ** o / stretch[1])); gw = max(2, int(base * 2 ** o * w / h / stretch[0]))
        g = r.random((gh, gw), np.float32)
        g = np.pad(g, ((1, 1), (1, 1)), mode='wrap')
        big = cv2.resize(g, (int(w * (gw + 2) / gw), int(h * (gh + 2) / gh)), interpolation=cv2.INTER_CUBIC)
        oy, ox = int(h / gh), int(w / gw); out += a * big[oy:oy + h, ox:ox + w]; a *= gain
    out -= out.mean(); out /= out.std() + 1e-6
    return out

def cached(name, fn):
    p = os.path.join(CACHE, name + '.npy')
    if os.path.exists(p):
        try: return np.load(p)
        except Exception: pass
    a = fn(); tmp = p + f'.{os.getpid()}.npy'; np.save(tmp, a); os.replace(tmp, p); return a

def to_img(a):
    a = np.ascontiguousarray(a); return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType, copy=True)
def grey_img(g):
    g8 = np.clip(g, 0, 255).astype(np.uint8); return to_img(np.dstack([g8, g8, g8, np.full_like(g8, 255)]))

@functools.lru_cache(None)
def TEX(kind):
    n = 1024
    if kind == 'mottle': g = cached('mottle', lambda: 128 + 26 * fbm(n, n, 4, 6, 1))
    elif kind == 'brush': g = cached('brush', lambda: 128 + 20 * fbm(n, n, 5, 6, 2, (7, .8), .62) + 8 * fbm(n, n, 4, 4, 3))
    elif kind == 'vbrush': g = cached('vbrush', lambda: 128 + 20 * fbm(n, n, 5, 6, 4, (.8, 7), .62) + 8 * fbm(n, n, 4, 4, 5))
    elif kind == 'rock': g = cached('rock', lambda: 128 + 34 * fbm(n, n, 3, 8, 6, gain=.66))
    elif kind == 'knit':
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        g = 128 + 16 * np.sin(x * 2 * np.pi / 16 + 1.2 * np.sin(y * 2 * np.pi / 16)) + cached('mottle', lambda: 128 + 26 * fbm(n, n, 4, 6, 1)) * .3 - 38
    return grey_img(g)

@functools.lru_cache(4096)
def _texshader(rgb_, kind, scale, rot, ox, oy):
    """Soft-light of a grey texture over a flat colour, as a lookup table (fast)."""
    m = skia.Matrix(); m.setScale(scale, scale); m.preRotate(rot); m.postTranslate(ox, oy); g = np.arange(256) / 255.; tb = []
    for v in rgb_:
        b = v / 255.; d = ((16 * b - 12) * b + 4) * b if b <= .25 else math.sqrt(b)
        tb.append(np.clip(np.where(g <= .5, b - (1 - 2 * g) * b * (1 - b), b + (2 * g - 1) * (d - b)) * 255 + .5, 0, 255).astype(np.uint8))
    sh = TEX(kind).makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, skia.SamplingOptions(skia.FilterMode.kLinear), m)
    return sh.makeWithColorFilter(skia.TableColorFilter.MakeARGB(np.arange(256, dtype=np.uint8).tolist(), *[q.tolist() for q in tb]))
def tex(color, kind='mottle', scale=1.0, rot=0., a=1.0, ox=0, oy=0):
    """Paint that behaves like gouache: a flat colour broken up by a tiling texture."""
    c3 = tuple(int(v) for v in np.clip(rgb(color), 0, 255)); p = skia.Paint(AntiAlias=True, Shader=_texshader(c3, kind, scale, rot, ox, oy)); p.setAlphaf(clamp(a)); return p
def P(color, a=1.0, **k):
    return skia.Paint(Color=K(color, a), AntiAlias=True, **k)
def stroke(color, w, a=1.0, cap='round'):
    return skia.Paint(Color=K(color, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap, StrokeJoin=skia.Paint.kRound_Join)
def lin(p0, p1, cols, pos=None, blend=None, a=1.0):
    sh = skia.GradientShader.MakeLinear([skia.Point(*map(float, p0)), skia.Point(*map(float, p1))], cols, pos)
    p = skia.Paint(Shader=sh, AntiAlias=True); p.setAlphaf(a)
    if blend: p.setBlendMode(blend)
    return p
def rad(c, r, cols, pos=None, blend=None, a=1.0):
    sh = skia.GradientShader.MakeRadial(skia.Point(*map(float, c)), max(float(r), .01), cols, pos)
    p = skia.Paint(Shader=sh, AntiAlias=True); p.setAlphaf(a)
    if blend: p.setBlendMode(blend)
    return p
SCREEN, MULT, PLUS, OVER, SOFT = (skia.BlendMode.kScreen, skia.BlendMode.kMultiply, skia.BlendMode.kPlus, skia.BlendMode.kOverlay, skia.BlendMode.kSoftLight)
def glow(c, x, y, r, color, a=1.0, blend=PLUS):
    if a <= 0 or r <= 0: return
    cols = [K(color, a), K(color, a * .45), K(color, a * .14), K(color, 0)]
    c.drawCircle(x, y, r, rad((x, y), r, cols, [0, .28, .6, 1], blend))
def blur(p, s): p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s)); return p
def layer(c, a=1.0, blur_=0, blend=None):
    p = skia.Paint(); p.setAlphaf(clamp(a))
    if blend: p.setBlendMode(blend)
    if blur_ > .05: p.setImageFilter(skia.ImageFilters.Blur(blur_, blur_))
    c.saveLayer(None, p)

# ---------- paths ----------
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*map(float, pts[0]))
    for q in pts[1:]: p.lineTo(*map(float, q))
    if close: p.close()
    return p
def curve(pts, close=False, k=.5):
    """Catmull-Rom spline through points."""
    pts = [np.asarray(q, float) for q in pts]; n = len(pts); p = skia.Path(); p.moveTo(*pts[0])
    rng = range(n if close else n - 1)
    for i in rng:
        if close: p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        else: p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        c1 = p1 + (p2 - p0) * k / 3; c2 = p2 - (p3 - p1) * k / 3
        c1 = p1 + (p2 - p0) / 6 * (k * 2); c2 = p2 - (p3 - p1) / 6 * (k * 2)
        p.cubicTo(*c1, *c2, *p2)
    if close: p.close()
    return p
def tube(pts, radii):
    """Tapered limb through points with round caps."""
    pts = [np.asarray(q, float) for q in pts]
    out = None
    for (a, ra), (b, rb) in zip(zip(pts, radii), list(zip(pts, radii))[1:]):
        q = capsule(a, b, ra, rb); out = q if out is None else (skia.Op(out, q, skia.PathOp.kUnion_PathOp) or out)
    return out
def capsule(a, b, ra, rb):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d)
    p = skia.Path()
    if L < abs(ra - rb) + 1e-3 or L < 1e-3:
        q = a if ra >= rb else b; p.addCircle(q[0], q[1], max(ra, rb)); return p
    th = math.atan2(d[1], d[0]); off = math.acos(clamp((ra - rb) / L, -1, 1))
    pts = []
    for i in range(15):
        u = th + off + (2 * math.pi - 2 * off) * i / 14; pts.append((a[0] + ra * math.cos(u), a[1] + ra * math.sin(u)))
    for i in range(15):
        u = th - off + 2 * off * i / 14; pts.append((b[0] + rb * math.cos(u), b[1] + rb * math.sin(u)))
    return poly(pts)
def union(*ps):
    o = None
    for q in ps:
        if q is None: continue
        o = q if o is None else (skia.Op(o, q, skia.PathOp.kUnion_PathOp) or o)
    return o
def ik(a, b, l1, l2, bend=1):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = clamp(np.hypot(*d), 1e-3, (l1 + l2) * .999)
    u = d / (np.hypot(*d) + 1e-9); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = math.sqrt(max(l1 * l1 - x * x, 0)) * bend
    return a + u * x + np.array([-u[1], u[0]]) * y, a + u * L
def bez(p0, p1, p2, p3, t):
    p0, p1, p2, p3 = map(lambda q: np.asarray(q, float), (p0, p1, p2, p3)); s = 1 - t
    return s**3 * p0 + 3 * s * s * t * p1 + 3 * s * t * t * p2 + t**3 * p3

def blob(c, path, col, L=(-.6, -.8), r=20, dark=None, lit='#ffd9a8', rim=.5, a=1.0, kind='mottle', core=.62, scale=1.0):
    """A gouache volume: shadow first, body colour slid toward the light, then a warm edge."""
    if path is None: return
    dark = mixc(shade(col, .5), '#2c1a44', .4) if dark is None else dark; L = np.asarray(L, float)
    c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); c.drawPath(path, tex(mixc(col, dark, core), kind, a=a, scale=scale))
    p = tex(col, kind, a=a, scale=scale); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(r * .22, .3))); c.save(); c.translate(*(L * r * .42)); c.drawPath(path, p); c.restore()
    if rim:
        q = P(lit, rim * a); q.setBlendMode(SOFT); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(r * .3, .3))); c.save(); c.translate(*(L * r)); c.drawPath(path, q); c.restore()
    c.restore()

# ---------- handwriting ----------
@functools.lru_cache(None)
def FACE(name): return skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', name + '.ttf'))
AURORE, BEANIE, CEDAR, APPLE = 'LaBelleAurore', 'ReenieBeanie', 'Cedarville-Cursive', 'HomemadeApple-Regular'
def font(name, size):
    f = skia.Font(FACE(name), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f

@njit(cache=True)
def _thin(im):
    h, w = im.shape; ch = True
    while ch:
        ch = False
        for step in (0, 1):
            kill = []
            for y in range(1, h - 1):
                for x in range(1, w - 1):
                    if not im[y, x]: continue
                    p2, p3, p4, p5, p6, p7, p8, p9 = im[y-1, x], im[y-1, x+1], im[y, x+1], im[y+1, x+1], im[y+1, x], im[y+1, x-1], im[y, x-1], im[y-1, x-1]
                    b = int(p2) + p3 + p4 + p5 + p6 + p7 + p8 + p9
                    if b < 2 or b > 6: continue
                    a = (p2 == 0 and p3) + (p3 == 0 and p4) + (p4 == 0 and p5) + (p5 == 0 and p6) + (p6 == 0 and p7) + (p7 == 0 and p8) + (p8 == 0 and p9) + (p9 == 0 and p2)
                    if a != 1: continue
                    if step == 0:
                        if p2 * p4 * p6 or p4 * p6 * p8: continue
                    else:
                        if p2 * p4 * p8 or p2 * p6 * p8: continue
                    kill.append((y, x))
            for y, x in kill: im[y, x] = 0; ch = True
    return im

@njit(cache=True)
def _trace(sk):
    """Walk the skeleton like a pen would: start left, prefer going straight, then pick up what is left."""
    h, w = sk.shape; T = np.full((h, w), -1.0, np.float32); path = [(0, 0)]; path.clear(); t = 0.0
    n = int(sk.sum())
    while len(path) < n:
        best = 1e9; sy = sx = -1
        # nearest unvisited neighbour of recent path first (finish the same letter), else leftmost end point
        for k in range(len(path) - 1, -1, -1):
            y, x = path[k]
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    a, b = y + dy, x + dx
                    if 0 <= a < h and 0 <= b < w and sk[a, b] and T[a, b] < 0: sy, sx = a, b; break
                if sy >= 0: break
            if sy >= 0: break
        if sy < 0:
            for y in range(h):
                for x in range(w):
                    if sk[y, x] and T[y, x] < 0:
                        d = 0
                        for dy in range(-1, 2):
                            for dx in range(-1, 2):
                                if (dy or dx) and 0 <= y + dy < h and 0 <= x + dx < w and sk[y + dy, x + dx]: d += 1
                        s = x + (0 if d <= 1 else w * .25) + y * .15
                        if s < best: best = s; sy, sx = y, x
            t += 6
        y, x = sy, sx; vy = vx = 0.0
        while True:
            T[y, x] = t; t += 1; path.append((y, x)); bs = -9.0; ny = nx = -1
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    a, b = y + dy, x + dx
                    if (dy or dx) and 0 <= a < h and 0 <= b < w and sk[a, b] and T[a, b] < 0:
                        L = (dy * dy + dx * dx) ** .5; s = (dy * vy + dx * vx) / L - .1 * L
                        if s > bs: bs = s; ny, nx = a, b
            if ny < 0: break
            vy = vy * .8 + (ny - y) * .2; vx = vx * .8 + (nx - x) * .2; y, x = ny, nx
    out = np.zeros((len(path), 2), np.int32)
    for i, (y, x) in enumerate(path): out[i, 0] = y; out[i, 1] = x
    return T, out, t

class Script:
    """A line of handwriting whose every pixel knows when the pen reaches it."""
    _mem = {}
    def __new__(cls, text, face=AURORE, size=64):
        k = (text, face, size)
        if k not in cls._mem: o = super().__new__(cls); o._build(*k); cls._mem[k] = o
        return cls._mem[k]
    def _build(self, text, face, size):
        key = 'scr_' + hashlib.md5(f'{text}|{face}|{size}|{S}|v4'.encode()).hexdigest(); self.size = size
        p = os.path.join(CACHE, key + '.npz')
        if os.path.exists(p):
            try:
                z = np.load(p); self.A, self.T, self.pad, self.w, self.pen, self.dur = z['A'], z['T'], float(z['pad']), float(z['w']), z['pen'], float(z['dur']); return
            except Exception: pass
        px = size * S; f = font(face, px); pad = int(px * .75)
        gl = f.textToGlyphs(text); wd = list(f.getWidths(gl)); fi = font('Caveat', px * 1.12)
        for i, ch in enumerate(text):
            if ch == 'I' and face == AURORE: wd[i] = fi.getWidths(fi.textToGlyphs('I'))[0] + px * .04
        wtot = sum(wd); hh = int(px * 2.3); ww = int(wtot + 2 * pad)
        A = np.zeros((hh, ww), np.float32); T = np.full((hh, ww), 1e9, np.float32); base = int(px * 1.35)
        x = pad; clock = 0.; pen = []
        for ch, g, adv in zip(text, gl, wd):
            pth = fi.getPath(fi.textToGlyphs('I')[0]) if (ch == 'I' and face == AURORE) else f.getPath(g)
            if pth is None or pth.isEmpty(): clock += px * .55; x += adv; continue
            s = skia.Surface(ww, hh); c = s.getCanvas(); c.clear(0); c.translate(x, base); c.drawPath(pth, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
            a = s.toarray()[:, :, 3].astype(np.float32) / 255; ys, xs = np.where(a > .02)
            y0, y1, x0, x1 = max(ys.min() - 2, 0), min(ys.max() + 3, hh), max(xs.min() - 2, 0), min(xs.max() + 3, ww)
            sub = a[y0:y1, x0:x1]; b = np.pad((sub > .4).astype(np.uint8), 1)
            if b.sum() == 0: x += adv; continue
            sk = _thin(b.copy())[1:-1, 1:-1]
            if sk.sum() == 0: sk = (sub == sub.max()).astype(np.uint8)
            Tm, path, dur = _trace(sk)
            d, lab = cv2.distanceTransformWithLabels((sk == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            lut = np.zeros(lab.max() + 1, np.float32); lut[lab[sk > 0]] = Tm[sk > 0]
            tm = lut[lab] + clock; m = sub > A[y0:y1, x0:x1]
            T[y0:y1, x0:x1] = np.where((sub > .02), np.minimum(T[y0:y1, x0:x1], tm), T[y0:y1, x0:x1]); A[y0:y1, x0:x1] = np.maximum(A[y0:y1, x0:x1], sub)
            for i in range(0, len(path), 3): pen.append((clock + Tm[path[i, 0], path[i, 1]], (x0 + path[i, 1] - pad) / S, (y0 + path[i, 0] - base) / S))
            clock += dur + px * .10; x += adv
        self.dur = clock; self.T = (T / clock).astype(np.float32); self.A = A; self.pad = pad; self.w = wtot / S
        self.pen = np.array([(q[0] / clock, q[1], q[2]) for q in pen], np.float32)
        tmp = p + f'.{os.getpid()}.npz'; np.savez(tmp, A=A, T=self.T, pad=pad, w=self.w, pen=self.pen, dur=clock); os.replace(tmp, p)
    def mask(self, p, soft=.012):
        if p >= 1: return self.A
        return self.A * np.clip((p - self.T) / soft + .5, 0, 1) * (self.T <= p + soft)
    def draw(self, c, x, y, p, color, a=1.0, align='l', wet=None, glow_=0, shadow=0):
        if p <= 0 or a <= 0: return
        x0 = x - (self.w / 2 if align == 'c' else self.w if align == 'r' else 0) - self.pad / S; y0 = y - int(self.size * S * 1.35) / S
        def put(m, col, al, bl=0, blend=None):
            im = skia.Image.fromarray(np.ascontiguousarray((m * 255).astype(np.uint8)), colorType=skia.kAlpha_8_ColorType, copy=True)
            q = skia.Paint(Color=K(col, al), AntiAlias=True)
            if bl: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl)); q = skia.Paint(Color=K(col, al)); q.setImageFilter(skia.ImageFilters.Blur(bl, bl))
            if blend: q.setBlendMode(blend)
            c.save(); c.translate(x0, y0); c.scale(1 / S, 1 / S); c.drawImage(im, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), q); c.restore()
        m = self.mask(p)
        if shadow: put(m, '#070a20', a * shadow, self.size * .22 * S); put(m, '#070a20', a * shadow, self.size * .07 * S)
        if glow_: put(m, color, a * glow_, self.size * .16 * S, PLUS)
        put(m, color, a)
        if wet is not None and p < 1.25:
            fresh = m * np.clip(1 - (p - self.T) / .14, 0, 1) * (self.T < 5); put(fresh, wet, a)
    def tip(self, p):
        i = int(np.searchsorted(self.pen[:, 0], p)); i = min(max(i, 0), len(self.pen) - 1); return self.pen[i, 1], self.pen[i, 2]

def say(c, t, text, x, y, t0, t1=None, size=64, color='#f6e7c8', cps=15, align='c', face=AURORE, a=1.0, glow_=.35, fo=.8, wet='#fffaf0', shadow=.55):
    """Narration: write at a human speed, linger, fade."""
    s = Script(text, face, size); d = max(.7, len(text) / cps); p = (t - t0) / d
    if p <= 0: return
    al = a * (1 - ss(t, t1 - fo, t1)) if t1 is not None else a
    s.draw(c, x, y, p, color, al, align, wet=wet, glow_=glow_, shadow=shadow if wet else 0)

# ---------- camera ----------
class Cam:
    def __init__(s, x=W / 2, y=H / 2, z=1.0, r=0.0): s.x, s.y, s.z, s.r = x, y, z, r
    def on(s, c, depth=1.0):
        """depth<1 is further away."""
        c.save(); c.translate(W / 2, H / 2); c.rotate(s.r); k = 1 + (s.z - 1) * depth; c.scale(k, k); c.translate(-W / 2 - (s.x - W / 2) * depth, -H / 2 - (s.y - H / 2) * depth)

# ---------- post ----------
@functools.lru_cache(None)
def _boil():
    out = []
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    for i in range(4):
        f = lambda s, b, o: cv2.resize(cached(f'boil{s}', lambda: fbm(270, 480, b, o, s)), (PW, PH), interpolation=cv2.INTER_CUBIC)
        dx = f(100 + i, 14, 4) * .62 * S + f(140, 6, 2) * .8 * S; dy = f(120 + i, 14, 4) * .62 * S + f(150, 6, 2) * .8 * S
        out.append(cv2.convertMaps(xx + dx, yy + dy, cv2.CV_16SC2))
    return out
@functools.lru_cache(None)
def _paper():
    g = cached(f'paper_{PW}', lambda: np.clip(1 + .020 * fbm(PH, PW, 200, 3, 9) + .018 * fbm(PH, PW, 60, 4, 10, (5, .7)) + .022 * fbm(PH, PW, 3, 4, 11), .8, 1.2).astype(np.float32)); return g[..., None]
@functools.lru_cache(None)
def _vig():
    y, x = np.mgrid[0:PH, 0:PW].astype(np.float32); r = np.hypot((x / PW - .5) * 1.05, (y / PH - .5) * .95); return np.clip((r - .30) / .5, 0, 1)[..., None] ** 1.6
@functools.lru_cache(None)
def _grain():
    r = np.random.default_rng(5); return [cv2.GaussianBlur(r.normal(0, 1, (PH + 64, PW + 64)).astype(np.float32), (0, 0), .75 * S) * 1.6 for _ in range(3)]

def post(arr, fi, bloom=.55, thr=.62, vig=.42, paper=1.0, grain=2.6, boil=1.0, tint=None, sat=1.0, lift=None, fade=1.0, fadecol=(0, 0, 0)):
    im = arr[:, :, :3]
    if boil: m = _boil()[(fi // 3) % 4]; im = cv2.remap(im, m[0], m[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = im.astype(np.float32) / 255
    if bloom:
        sm = cv2.resize(f, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA); l = sm.max(2, keepdims=True); sm = sm * np.clip((l - thr) / (1 - thr), 0, 1)
        b1 = cv2.GaussianBlur(sm, (0, 0), 5 * S); q = cv2.resize(sm, (PW // 16, PH // 16), interpolation=cv2.INTER_AREA); b2 = cv2.GaussianBlur(q, (0, 0), 5 * S); b3 = cv2.GaussianBlur(q, (0, 0), 14 * S)
        b = b1 * .5 + cv2.resize(b2, (PW // 4, PH // 4)) * .6 + cv2.resize(b3, (PW // 4, PH // 4)) * .5
        b = cv2.resize(b, (PW, PH), interpolation=cv2.INTER_LINEAR) * bloom; f = 1 - (1 - f) * np.clip(1 - b, 0, 1)
    if paper: f *= 1 + (_paper() - 1) * paper
    if sat != 1: g = f @ np.array([.3, .59, .11], np.float32); f = g[..., None] + (f - g[..., None]) * sat
    if tint is not None: f *= np.asarray(tint, np.float32)
    if vig: f *= 1 - _vig() * vig
    if grain:
        g = _grain()[fi % 3]; ox, oy = (fi * 37) % 64, (fi * 23) % 64; f += (g[oy:oy + PH, ox:ox + PW] * grain / 255)[..., None] * (.5 + .8 * (1 - f))
    if fade < 1: f = f * fade + np.asarray(fadecol, np.float32) / 255 * (1 - fade)
    return (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)

def new_frame(bg='#000000'):
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(PW, PH, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); c = s.getCanvas(); c.clear(K(bg)); c.scale(S, S); return s, c
def arr_of(s): return s.toarray(colorType=skia.kRGBA_8888_ColorType)
