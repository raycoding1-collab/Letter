"""Places: the winter city, the street with a string across it, the room with the lamp."""
from people import *
from hands import _RAW
GRIP = (33, 240, 40)
WARM = ['#ffb84d', '#ffa050', '#ffd27a', '#f7a072', '#ffcf9e', '#ffb84d', '#f28482', '#ffe3a3', '#ffc46b', '#8fd3c8', '#d3a6ff', '#ffb3c1']
PALE = '#d7f0ea'

@functools.lru_cache(24)
def static(name, w, h, q=1.0, *args):
    import inspect
    fn = STATIC[name]; key = hashlib.md5((inspect.getsource(fn) + (inspect.getsource(CITY) + inspect.getsource(_roof) if name == 'city' else '') + f'{name}{w}{h}{q}{args}{S}').encode()).hexdigest(); pth = os.path.join(CACHE, f'st_{name}_{key}.npy')
    if os.path.exists(pth):
        try: return skia.Image.fromarray(np.load(pth), colorType=skia.kRGBA_8888_ColorType, copy=True)
        except Exception: pass
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(int(w * S * q), int(h * S * q), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)); c = s.getCanvas(); c.clear(0); c.scale(S * q, S * q); fn(c, w, h, *args); im = s.makeImageSnapshot(); tmp = pth + f'.{os.getpid()}.npy'; np.save(tmp, im.toarray(colorType=skia.kRGBA_8888_ColorType)); os.replace(tmp, pth); return im
def put(c, im, x, y, w, h, a=1.0, blend=None, filt=None):
    p = skia.Paint(AntiAlias=True); p.setAlphaf(clamp(a))
    if blend: p.setBlendMode(blend)
    if filt: p.setImageFilter(filt)
    c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)

class Light:
    """Multiply light map. Everything is painted in day colours, then lit."""
    def __init__(s, c, amb): s.c, s.amb = c, amb
    def __enter__(s):
        p = skia.Paint(); p.setBlendMode(MULT); s.c.saveLayer(None, p); s.c.drawPaint(P(s.amb)); return s
    def spot(s, x, y, r, col, a=1.0): glow(s.c, x, y, r, col, a)
    def soft(s, x, y, r, col, a=1.0):
        if a > 0: s.c.drawCircle(x, y, r, rad((x, y), r, [K(col, a), K(col, a * .72), K(col, a * .28), K(col, 0)], [0, .3, .66, 1], PLUS))
    def __exit__(s, *a): s.c.restore()

@functools.lru_cache(None)
def _flakes(n, seed): r = np.random.default_rng(seed); return r.random((n, 4))
def snow(c, t, n=260, wind=14, speed=52, a=.8, seed=1, depth=(1, 2, 3), camx=0, color='#f2f5ff', area=(-60, -60, W + 120, H + 120)):
    X0, Y0, AW, AH = area
    for d in depth:
        f = _flakes(n // d, seed * 10 + d); sp = speed * (.45 + .4 * d); sz = [0, 2.6, 4.4, 9][d]
        x = (f[:, 0] * AW + wind * d * t * .8 + np.sin(t * .7 + f[:, 2] * 40) * 9 * d - camx * (.3 + .35 * d)) % AW + X0; y = (f[:, 1] * AH + sp * t * (.7 + .6 * f[:, 3])) % AH + Y0
        p = stroke(color, sz, a * [0, .55, .75, .34][d]); 
        if d == 3: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.4))
        for g in range(2):
            m = (np.arange(len(x)) % 2) == g
            if g: p.setStrokeWidth(sz * .62)
            c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, [skia.Point(float(a_), float(b_)) for a_, b_ in zip(x[m], y[m])], p)

def stars(c, t, n=220, a=1.0, seed=3, box=(0, 0, W, 620)):
    f = _flakes(n, seed); X, Y, BW, BH = box
    for i in range(n):
        tw_ = .55 + .45 * math.sin(t * (1 + f[i, 2] * 2.4) + f[i, 3] * 30); y = f[i, 1] ** 1.2; r = .8 + 1.9 * f[i, 2] ** 5
        c.drawCircle(X + f[i, 0] * BW, Y + y * BH, r, P('#fff4dc' if f[i, 3] > .4 else '#cfdcff', a * tw_ * (1 - y * .7)))

def sky(c, dawn=0.0, pale=0.0, w=W, h=H, top=-200):
    n = ['#080c26', '#121a45', '#27305f', '#454878']; d = ['#3b4f8c', '#8b7fae', '#ef9f86', '#ffd6a0']; g = ['#10182c', '#1d2a40', '#33465a', '#5a7078']
    cols = [mixc(mixc(a, g_, pale), b, dawn) for a, b, g_ in zip(n, d, g)]
    c.drawRect(skia.Rect(-600, top - 600, w + 600, h + 600), lin((0, top), (0, h * .78), [K(q) for q in cols], [0, .4, .78, 1]))
    tx = skia.Paint(Shader=TEX('brush').makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Matrix.Scale(1.7, 1.7))); tx.setBlendMode(SOFT); tx.setAlphaf(.75); c.drawRect(skia.Rect(-600, top - 600, w + 600, h + 600), tx)

# ---------- city ----------
@functools.lru_cache(None)
def CITY(seed=4):
    """Layers of buildings with their windows: [(layer, x, w, top, roof)], [(layer, x, y, w, h, hue, id)]."""
    r = np.random.default_rng(seed); B, Wn, Cn = [], [], []
    for L, (base, var, wmin, wmax, ws) in enumerate([(640, 120, 70, 150, 7), (735, 130, 110, 210, 11), (850, 150, 190, 330, 18)]):
        x = -260
        while x < W + 260:
            w = r.uniform(wmin, wmax); top = base - r.random() ** 1.3 * var; roof = r.choice(['flat', 'gable', 'mansard', 'flat', 'gable'] if L else ['flat', 'gable', 'flat']); B.append((L, x, w, top, roof, r.random()))
            gx, gy = ws * 1.55, ws * 2.2; nx = int((w - ws * 1.6) / (ws + gx * .75)); y = top + ws * 2.0
            if nx > 0:
                step = (w - ws * 1.4) / nx
                while y < H + 40:
                    for i in range(nx):
                        if r.random() < [.42, .5, .55][L]: Wn.append((L, x + ws * .7 + step * (i + .5) - ws / 2, y, ws, ws * 1.45, int(r.integers(len(WARM))), len(Wn), r.random()))
                    y += ws * 1.45 + gy * .62
            x += w + (r.uniform(-4, 2) if r.random() < .75 else r.uniform(8, 34))
    return B, Wn
def _roof(x, w, top, roof, L):
    k = [16, 28, 46][L]
    if roof == 'gable': return poly([(x - 3, top), (x + w / 2, top - k * 1.5), (x + w + 3, top), (x + w, top + 6), (x, top + 6)])
    if roof == 'mansard': return poly([(x - 3, top), (x + w * .1, top - k), (x + w * .9, top - k), (x + w + 3, top), (x + w, top + 6), (x, top + 6)])
    return poly([(x - 3, top - k * .16), (x + w + 3, top - k * .16), (x + w + 3, top + 5), (x - 3, top + 5)])
def _citylayer(c, w, h, L, dawn10):
    dawn = dawn10 / 10; B, Wn = CITY(); c.translate(260, 0); r = np.random.default_rng(40 + L)
    base = [mixc('#333c70', '#c58f93', dawn), mixc('#252d5a', '#8c6e8c', dawn), mixc('#161c40', '#4e4a72', dawn)][L]; sn = [mixc('#7580b4', '#ffd9c0', dawn), mixc('#8d99cc', '#ffe3d0', dawn), mixc('#a3afdf', '#fff0e2', dawn)][L]
    for (l, x, bw, top, roof, u) in B:
        if l != L: continue
        col = shade(base, .9 + .22 * u); c.drawRect(skia.Rect(x, top, x + bw, h), tex(col, 'vbrush', scale=.8))
        c.drawRect(skia.Rect(x, top, x + bw * .13, h), P(shade(col, 1.3), .35)); c.drawRect(skia.Rect(x + bw * .8, top, x + bw, h), P('#05071c', .25))
        rp = _roof(x, bw, top, roof, L); c.drawPath(rp, tex(shade(col, .72), 'brush'))
        k = [16, 28, 46][L]
        # snow lying on the roof
        if roof == 'gable': s = curve([(x - 5, top + 1), (x + bw * .25, top - k * .78), (x + bw / 2, top - k * 1.6), (x + bw * .75, top - k * .78), (x + bw + 5, top + 1), (x + bw * .8, top - k * .28), (x + bw / 2, top - k * 1.02), (x + bw * .2, top - k * .28)], True, .3)
        else:
            y = top - k * (1 if roof == 'mansard' else .16); a_, b_ = (x + bw * .08, x + bw * .92) if roof == 'mansard' else (x - 4, x + bw + 4); n = 6; s = curve([(a_, y + 2)] + [(a_ + (b_ - a_) * i / n, y - k * (.16 + .12 * h1(i + x))) for i in range(n + 1)] + [(b_, y + 2), ((a_ + b_) / 2, y + 3)], True, .5)
        c.drawPath(s, tex(sn, 'mottle'))
        if L and r.random() < .8:   # chimney
            cx = x + bw * r.uniform(.2, .75); cw = k * .42; ty = top - k * r.uniform(1.1, 1.7); c.drawRect(skia.Rect(cx, ty, cx + cw, top), tex(shade(col, .62), 'vbrush')); c.drawRoundRect(skia.Rect(cx - 3, ty - 5, cx + cw + 3, ty + 2), 3, 3, P(sn))
        if L == 1 and r.random() < .22:   # water tower
            cx = x + bw * .5; ty = top - k * 1.9; c.drawPath(union(poly([(cx - 16, ty), (cx + 16, ty), (cx + 14, ty + 30), (cx - 14, ty + 30)]), poly([(cx - 18, ty), (cx, ty - 14), (cx + 18, ty)])), P(shade(col, .55)))
            for dx in (-11, 0, 11): c.drawLine(cx + dx, ty + 28, cx + dx * 1.3, top, stroke(shade(col, .5), 2.4))
        if L == 2 and r.random() < .5: cx = x + bw * .3; c.drawLine(cx, top - 80, cx, top, stroke('#0c1030', 2.5)); [c.drawLine(cx - 16 + j * 3, top - 74 + j * 12, cx + 16 - j * 3, top - 74 + j * 12, stroke('#0c1030', 2)) for j in range(3)]
    c.drawRect(skia.Rect(-260, h * .60, W + 260, h), lin((0, h * .60), (0, h), [K([mixc('#5a62a0', '#ffcfa8', dawn), mixc('#3b4482', '#d9a0a0', dawn), mixc('#1b2150', '#6a5a80', dawn)][L], 0), K([mixc('#5a62a0', '#ffcfa8', dawn), mixc('#3b4482', '#d9a0a0', dawn), mixc('#1b2150', '#6a5a80', dawn)][L], [.7, .55, .2][L])]))
STATIC = {'city': _citylayer}

def city(c, t, cam=None, dawn=0.0, pale=0.0, state=None, strings=True, starsa=1.0, moon=True, sparkle=True, mid=None):
    """state(id, x, y, layer) -> (colour, brightness). mid(c) draws between sky and skyline."""
    cam = cam or Cam(); cam.on(c, .12); sky(c, dawn, pale); 
    if starsa * (1 - dawn) > .02: stars(c, t, 260, starsa * (1 - dawn), box=(-300, -260, W + 600, 900))
    if moon: glow(c, 1490, 190, 190, '#cfd8ff', .28 * (1 - dawn)); c.drawCircle(1490, 190, 43, P(mixc('#eef0ff', '#fff2e0', dawn), 1 - dawn * .5)); [c.drawCircle(x_, y_, r_, blur(P('#aab2dc', .30 * (1 - dawn)), 3)) for x_, y_, r_ in ((1478, 180, 11), (1502, 199, 14), (1496, 172, 7))]
    c.restore()
    if mid: mid(c, cam)
    B, Wn = CITY(); dq = int(round(dawn * 10))
    for L in range(3):
        cam.on(c, [.35, .6, 1.0][L])
        lo, f = dawn * 10 - math.floor(dawn * 10), int(math.floor(dawn * 10)); put(c, static('city', W + 520, H + 120, 1.25, L, f), -260, 0, W + 520, H + 120)
        if lo > .02: put(c, static('city', W + 520, H + 120, 1.25, L, f + 1), -260, 0, W + 520, H + 120, lo)
        for (l, x, y, w, h, hue, i, u) in Wn:
            if l != L: continue
            col, br = state(i, x, y, L, WARM[hue], u) if state else (WARM[hue], 1.0)
            if br <= .02: c.drawRect(skia.Rect(x, y, x + w, y + h), P('#0a0e28', .55)); continue
            fl = 1 - .10 * abs(n1(t * .7 + u * 90, i % 17)); c.drawRect(skia.Rect(x, y, x + w, y + h), P(mixc('#0a0e28', col, clamp(br * fl))))
            if L == 2: 
                c.drawRect(skia.Rect(x - w * .5, y - h * .4, x + w * 1.5, y + h * 1.4), blur(P(col, .13 * br), 9)); c.drawLine(x + w / 2, y, x + w / 2, y + h, stroke('#1a1630', 1.6, .6)); c.drawLine(x, y + h * .42, x + w, y + h * .42, stroke('#1a1630', 1.6, .6)); c.drawRect(skia.Rect(x - 2, y + h, x + w + 2, y + h + 3), P('#b9c4ee', .7))
                if u < .24: c.drawCircle(x + w * .5, y + h * .62, w * .16, P('#2a1c30', .7 * br)); c.drawOval(skia.Rect.MakeXYWH(x + w * .25, y + h * .76, w * .5, h * .5), P('#2a1c30', .7 * br))
        c.restore()

# ---------- snow-covered street with two windows ----------
LW, RW = skia.Rect(236, 372, 536, 760), skia.Rect(1392, 330, 1692, 718); LP, RP = np.array([604., 470.]), np.array([1326., 430.])
def _facade(c, w, h, side):
    r = np.random.default_rng(11 + side); base = ['#8b5a5e', '#5f6a92'][side]; edge = 580 if side == 0 else 0
    X0, X1 = (0, w) ; c.drawRect(skia.Rect(0, 0, w, h), tex(base, 'mottle', scale=1.3))
    bh, bw = 17, 44
    for j in range(int(h / bh) + 1):
        for i in range(int(w / bw) + 2):
            x = i * bw - (bw / 2 if j % 2 else 0); u = r.random()
            if u < .5: c.drawRoundRect(skia.Rect(x + 1.5, j * bh + 1.5, x + bw - 1.5, j * bh + bh - 1.5), 2, 2, P(shade(base, .82 + .4 * r.random()), .55))
    c.drawRect(skia.Rect(0, 0, w, h), lin((0, 0), (w, 0), [K('#1a1636', .5), K('#1a1636', 0)] if side == 0 else [K('#1a1636', 0), K('#1a1636', .5)]))
    ex = w - 14 if side == 0 else 14   # quoins on the street corner
    for j in range(0, int(h / 46) + 1): q = 40 if j % 2 else 26; x = w - q if side == 0 else 0; c.drawRoundRect(skia.Rect(x, j * 46 + 2, x + q, j * 46 + 43), 3, 3, tex(shade(base, 1.32), 'mottle'))
STATIC['facade'] = _facade

def wframe(c, r, col='#efe2cc', inner=None, t=0, sill=True, transom=True, snowy=1.0):
    """Draw window: inner(c) paints the lit room, clipped to the glass."""
    c.drawRect(skia.Rect(r.left() - 26, r.top() - 40, r.right() + 26, r.top() - 14), tex(shade(col, .8), 'brush')); c.save(); c.clipRect(r, skia.ClipOp.kIntersect, True)
    if inner: inner(c)
    c.restore(); f = 13
    for q in (skia.Rect(r.left() - f, r.top() - f, r.right() + f, r.top()), skia.Rect(r.left() - f, r.bottom(), r.right() + f, r.bottom() + f), skia.Rect(r.left() - f, r.top(), r.left(), r.bottom()), skia.Rect(r.right(), r.top(), r.right() + f, r.bottom())): c.drawRect(q, tex(col, 'brush'))
    if transom: y = r.top() + 74; c.drawRect(skia.Rect(r.left(), y, r.right(), y + 9), tex(col, 'brush')); c.drawRect(skia.Rect(r.centerX() - 4, r.top(), r.centerX() + 4, y), tex(col, 'brush'))
    if sill:
        c.drawRect(skia.Rect(r.left() - 30, r.bottom() + 12, r.right() + 30, r.bottom() + 34), tex(shade(col, .86), 'brush')); c.drawRect(skia.Rect(r.left() - 30, r.bottom() + 30, r.right() + 30, r.bottom() + 40), P('#2a1c3a', .35))
        n = 9; y = r.bottom() + 13; c.drawPath(curve([(r.left() - 33, y + 6)] + [(r.left() - 32 + (r.width() + 64) * i / n, y - snowy * (7 + 8 * h1(i * 3.1 + r.left()))) for i in range(n + 1)] + [(r.right() + 33, y + 6), (r.centerX(), y + 8)], True, .5), tex('#eef2ff', 'mottle'))
        for i, u in enumerate((.12, .82)):
            if i == 0: continue
            x = r.left() + r.width() * u; c.drawPath(poly([(x - 17, y - 34), (x + 17, y - 34), (x + 13, y - 4), (x - 13, y - 4)]), tex('#c8684a', 'mottle')); [c.drawPath(curve([(x + dx * .2, y - 34), (x + dx * .7, y - 52 - abs(dx) * .3), (x + dx, y - 56 + abs(dx) * .5)]), stroke('#5f8f5f', 5)) for dx in (-22, -9, 8, 21)]

def pulley(c, p, side, spin):
    x, y = p; c.drawLine(x - side * 30, y - 26, x, y, stroke('#20182c', 7)); c.drawLine(x - side * 30, y + 16, x, y, stroke('#20182c', 5)); c.drawCircle(x, y, 17, tex('#7b6a58', 'mottle')); c.drawCircle(x, y, 17, stroke('#2a2030', 3))
    for i in range(3): a = spin + i * 2.094; c.drawLine(x, y, x + 13 * math.cos(a), y + 13 * math.sin(a), stroke('#2a2030', 3))
    c.drawCircle(x, y, 4, P('#e9b45c'))
def rope(u, sag=26, low=False):
    q = LP * (1 - u) + RP * u; q = q + np.array([0, (17 if low else -17) + math.sin(math.pi * u) * (sag + (16 if low else 0))]); return q
def draw_rope(c, sag=26, col='#e9dcc4', wsnow=0, a=1.0):
    for low in (False, True):
        pts = [rope(i / 24, sag, low) for i in range(25)]; c.drawPath(curve(pts), stroke('#15122a', 5, .35 * a)); c.drawPath(curve(pts), stroke(col, 3.0, a))
        if wsnow > 0: c.drawPath(curve([(x, y - 2 - wsnow * 2.2 * (.6 + .5 * h1(i))) for i, (x, y) in enumerate(pts)]), stroke('#f3f6ff', 5.5 * wsnow, a))
def note(c, x, y, ang=0, k=1.0, col='#fff3dc', ink='#3a3558', lines=4, peg=True, seed=0, a=1.0, neat=False, fold=0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k); w, h = 46, 58
    c.drawPath(poly([(-w / 2 + 4, 5), (w / 2 + 4, 6), (w / 2 + 3, h + 5), (-w / 2 + 5, h + 4)]), blur(P('#0a0820', .35 * a), 3)); pa = poly([(-w / 2, 0), (w / 2, 1), (w / 2 - 1, h), (-w / 2 + 1, h - 1)]); c.drawPath(pa, tex(col, 'mottle', a=a))
    for i in range(lines):
        yy = 13 + i * 10; n = 7; e = 1 if i < lines - 1 else .55; amp = 0 if neat else 1.8; c.drawPath(curve([(-w / 2 + 7 + (w - 14) * e * j / n, yy + amp * math.sin(j * 2.3 + i + seed)) for j in range(n + 1)]), stroke(ink, 1.9, .8 * a))
    if peg: c.drawRoundRect(skia.Rect(-4, -11, 4, 11), 2, 2, P('#c98a4e', a)); c.drawLine(-4, 1, 4, 1, stroke('#6a4426', 1.5, a))
    c.restore()

def roomglow(c, r, warm, lampx, lampy, wall='#a8644a', a=1.0):
    c.drawRect(r, tex(mixc(shade(wall, .35), wall, a), 'mottle')); c.drawRect(r, rad((lampx, lampy), r.height() * 1.05, [K(warm, .52 * a), K(warm, .24 * a), K(warm, .02 * a)], [0, .4, 1], PLUS))
def shelf(c, x, y, w, seed=0, dim=1.0):
    r = np.random.default_rng(seed); u = x + 4; cols = ['#c8684a', '#3f8f83', '#e9b45c', '#5a6aa0', '#8a4a6a', '#d8c8a8', '#4a5a4a']
    while u < x + w - 14:
        bw = r.uniform(8, 17); bh = r.uniform(40, 64); c.drawRect(skia.Rect(u, y - bh, u + bw, y), tex(shade(cols[int(r.integers(len(cols)))], dim), 'vbrush')); c.drawRect(skia.Rect(u, y - bh + 7, u + bw, y - bh + 10), P('#fff0d0', .3 * dim)); u += bw + (1 if r.random() < .85 else 12)
    c.drawRect(skia.Rect(x, y, x + w, y + 8), tex(shade('#7a4f38', dim), 'brush'))
def lampshade(c, x, y, k=1.0, on=1.0, base=True, col='#f0c27a', H_=150):
    """Lamp standing at (x, y) = foot of the lamp."""
    c.save(); c.translate(x, y); c.scale(k, k)
    if base: c.drawPath(oval(0, -5, 34, 8), tex('#5a4038', 'mottle')); c.drawPath(tube([(0, -8), (-10, -60), (4, -H_ + 34)], [5, 4.5, 4.5]), tex('#8a6a4a', 'mottle'))
    sh = curve([(-26, -H_ - 22), (26, -H_ - 22), (54, -H_ + 38), (0, -H_ + 44), (-54, -H_ + 38)], True, .12); c.drawPath(sh, tex(mixc('#6a5560', col, on), 'mottle'))
    if on: c.drawPath(sh, lin((0, -H_ - 22), (0, -H_ + 44), [K('#ffd890', .2 * on), K('#fff2c8', .95 * on)])); c.drawPath(oval(0, -H_ + 40, 48, 7), P('#fffbe8', on))
    c.restore()

def street(c, t, cam, left, right, sag=26, notes=(), spin=0., amb='#5a64a4', warmL=1.0, warmR=1.0, colL='#ffb35a', colR='#ffc27a', dawn=0., pale=0., wsnow=0., citystate=None, over=None, sn=1.0, extra=1.0, fx=None):
    """left/right: functions drawing each lit room (called clipped to the glass)."""
    cam.on(c, .3); c.save(); c.translate(W / 2, 640); c.scale(.92, .92); c.translate(-W / 2, -640); city(c, t, Cam(), dawn, pale, citystate, starsa=.9); c.restore(); c.drawRect(skia.Rect(-800, -400, W + 800, H + 500), P(mixc('#2b3470', '#ffcaa0', dawn), .24)); c.restore()
    snow(c, t, 150, a=.55 * sn, depth=(1,), camx=cam.x * .6)
    cam.on(c, 1.0)
    # facades live in one lit layer
    c.saveLayer(None, None)
    put(c, static('facade', 1180, 2100, 1, 0), -600, -520, 1180, 2100); put(c, static('facade', 1180, 2100, 1, 1), 1350, -520, 1180, 2100)
    for (r, i) in [(skia.Rect(236, -170, 536, 190), 1), (skia.Rect(236, 950, 536, 1330), 2), (skia.Rect(-230, 372, 70, 760), 3), (skia.Rect(1392, -200, 1692, 150), 4), (skia.Rect(1392, 910, 1692, 1290), 5), (skia.Rect(1850, 330, 2150, 718), 6)]:
        on = extra * [0, .75, .0, .8, .9, .5, .7][i]; q = WARM[i + 1]
        def inn(c, r=r, on=on, q=q): c.drawRect(r, P('#1a2048')); (on > 0) and c.drawRect(r, rad((r.centerX(), r.top() + 90), r.height() * .9, [K(mixc(q, PALE, pale), on), K(mixc(q, PALE, pale), on * .45)])); c.drawPath(curve([(r.left(), r.top()), (r.left() + 80, r.top()), (r.left() + 40, r.centerY()), (r.left() + 66, r.bottom()), (r.left(), r.bottom())], True, .3), P(mixc('#b86a5a', '#7f9aa0', pale), .5)); c.drawPath(curve([(r.right(), r.top()), (r.right() - 80, r.top()), (r.right() - 40, r.centerY()), (r.right() - 66, r.bottom()), (r.right(), r.bottom())], True, .3), P(mixc('#b86a5a', '#7f9aa0', pale), .5))
        wframe(c, r, '#cdbfae', inn)
    p = skia.Paint(); p.setBlendMode(skia.BlendMode.kSrcATop)
    m = skia.Paint(); m.setBlendMode(MULT); c.save(); c.clipPath(union(poly([(-700, -600), (580, -600), (580, 1700), (-700, 1700)]), poly([(1350, -600), (2600, -600), (2600, 1700), (1350, 1700)]))); c.saveLayer(None, m); c.drawPaint(P(mixc(amb, '#f2c6b4', dawn)))
    for (r, col, a) in ((LW, colL, warmL), (RW, colR, warmR)): glow(c, r.centerX(), r.centerY(), 640, col, .8 * a)
    c.restore(); c.restore(); c.restore()
    for (r, col, a, fn) in ((LW, colL, warmL, left), (RW, colR, warmR, right)): wframe(c, r, mixc('#8f8aa8', mixc('#ffe6c4', col, .35), .3 + .6 * a), fn); glow(c, r.centerX(), r.centerY(), 460, col, .13 * a)
    draw_rope(c, sag, mixc('#cfc8d8', '#fff0d8', dawn), wsnow)
    for n in notes: n(c)
    pulley(c, LP, 1, spin); pulley(c, RP, -1, spin)
    if fx: fx(c)
    c.restore()
    snow(c, t, 260, a=.85 * sn, depth=(2, 3), camx=cam.x)

# ---------- the room ----------
FLOOR, DESK = 972, 716
def _room(c, w, h):
    c.drawRect(skia.Rect(0, 0, w, h), tex('#a3909e', 'mottle', scale=1.6)); 
    r = np.random.default_rng(3)
    for i in range(0, int(w / 74) + 1):
        for j in range(14): x, y = i * 74 + (37 if j % 2 else 0), j * 74 + 20; c.drawPath(curve([(x, y - 9), (x + 6, y), (x, y + 9), (x - 6, y)], True), P('#c9b4bc', .40)); c.drawCircle(x, y, 1.8, P('#e9d8b0', .4))
    c.drawRect(skia.Rect(0, FLOOR - 74, w, FLOOR - 22), tex('#9a7a68', 'brush')); c.drawRect(skia.Rect(0, FLOOR - 80, w, FLOOR - 72), P('#5a4048', .6))
    c.drawRect(skia.Rect(0, FLOOR - 24, w, h), tex('#a5714f', 'brush')); 
    for i in range(7): y = FLOOR - 24 + i * i * 4 + i * 14; c.drawLine(0, y, w, y, stroke('#5a3a34', 2.4, .5))
    for i in range(26): y0 = FLOOR - 24 + (i % 5) * 30; x = r.random() * w; c.drawLine(x, y0, x + 6, y0 + 30, stroke('#5a3a34', 2, .4))
    c.drawPath(oval(900, FLOOR + 44, 560, 46), tex('#b5524a', 'knit')); c.drawPath(oval(900, FLOOR + 42, 500, 36), stroke('#f0d8a8', 5, .6)); c.drawPath(oval(900, FLOOR + 41, 440, 27), tex('#3f6f86', 'knit'))
STATIC['room'] = _room
ROOMWIN = skia.Rect(1270, 150, 1650, 610)
WALLNOTES = [(850, 250, -5, '#fff3dc', 0), (930, 236, 4, '#ffe0c8', 1), (1012, 262, -2, '#e8f0e0', 2), (884, 340, 3, '#ffe9b8', 3), (972, 350, -6, '#fff3dc', 4), (1060, 344, 7, '#f0e0ff', 5), (1100, 246, -4, '#ffe9b8', 6)]
def catnote(c, x, y, ang, k=1.0, a=1.0, glow_=0, peg=True):
    """The crooked drawing the friend once sent: a cat, and four words."""
    if glow_: glow(c, x, y + 40 * k, 190 * k, '#ffb45a', .6 * glow_)
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k); c.drawRect(skia.Rect(-56, 4, 62, 142), blur(P('#0a0820', .35 * a), 5)); c.drawPath(poly([(-60, 0), (60, 2), (58, 138), (-58, 136)]), tex('#fff3dc', 'mottle', a=a)); s = stroke('#c2452f', 3.6, a)
    c.save(); c.translate(0, 32); c.scale(.96, .96)
    c.drawPath(curve([(-34, 80), (-40, 52), (-28, 40), (-30, 22), (-16, 34), (2, 33), (14, 20), (16, 42), (26, 58), (20, 82), (-4, 90)], True), s); c.drawCircle(-16, 52, 2.8, P('#c2452f', a)); c.drawCircle(5, 51, 2.8, P('#c2452f', a)); c.drawPath(curve([(-12, 63), (-6, 67), (-1, 62)]), s)
    for dy in (0, 7): c.drawLine(12, 60 + dy, 34, 57 + dy * 1.6, stroke('#c2452f', 2, a)); c.drawLine(-22, 60 + dy, -44, 58 + dy * 1.5, stroke('#c2452f', 2, a))
    c.restore(); c.save(); c.scale(1 / k, 1 / k); Script('you owe me soup', BEANIE, round(18.5 * k, 1)).draw(c, 0, 36 * k, 2, '#3a3558', a, 'c'); c.restore(); peg and c.drawCircle(0, 7, 5, P('#d9573b', a)); c.restore()

def room(c, t, cam, writer, warm=1.0, pale=0., amb='#39426e', dawn=0., lamp_xy=(1210, DESK), lamp_on=None, view=None, onwall=True, ondesk=None, behind=None, front=None, notesa=1.0, palexy=(1050, 420), dark=0., lampshow=True, chair=True, cat=True):
    lamp_on = warm if lamp_on is None else lamp_on; cam.on(c); c.saveLayer(None, None)
    put(c, static('room', 2320, 1280, 1), -200, -100, 2320, 1280)
    # book shelf left
    for i, y in enumerate((250, 400)): shelf(c, 210 + i * 40, y, 330 - i * 60, 5 + i)
    c.drawPath(curve([(496, 250), (506, 196), (536, 176)]), stroke('#5f8f5f', 6)); c.drawPath(curve([(500, 250), (490, 200), (468, 184)]), stroke('#6f9f6a', 6)); c.drawPath(poly([(478, 212), (520, 212), (514, 250), (484, 250)]), tex('#e9b45c', 'mottle'))
    # window
    def inn(c):
        if view: view(c)
        else:
            c.save(); c.translate(1160, 40); c.scale(.36, .55); city(c, t, Cam(), dawn, pale * .6); c.restore()
    wframe(c, ROOMWIN, '#e4d6c0', inn, sill=False); c.drawRect(skia.Rect(ROOMWIN.left() - 34, ROOMWIN.bottom() + 13, ROOMWIN.right() + 34, ROOMWIN.bottom() + 30), tex('#d6c6ae', 'brush'))
    for sx, x in ((1, ROOMWIN.left() - 40), (-1, ROOMWIN.right() + 40)): sw = 4 * math.sin(t * .6 + sx); c.drawPath(curve([(x - sx * 26, 112), (x + sx * 74, 112), (x + sx * (46 + sw), 330), (x + sx * (22 + sw), 470), (x + sx * (56 + sw), 700), (x - sx * 34, 700)], True, .35), tex('#b5524a', 'vbrush')); [c.drawPath(curve([(x + sx * o, 116), (x + sx * (o * .7 + sw * .6), 400), (x + sx * (o * .9 + sw), 696)]), stroke('#7a2c38', 3, .45)) for o in (0, 22, 44)]
    c.drawPath(tube([(1190, 112), (1730, 112)], [7, 7]), tex('#7a5a40', 'brush'))
    if onwall:
        for (x, y, a_, col, s_) in WALLNOTES: note(c, x, y, a_ + .8 * math.sin(t * .8 + s_), 1.18, col, seed=s_, peg=False, a=notesa); c.drawCircle(x, y + 6, 4.5, P(['#d9573b', '#3f8f83', '#e9b45c'][s_ % 3], notesa))
    if cat: catnote(c, 768, 206, -7 + math.sin(t * .7), .84)
    if behind: behind(c)
    if chair:
        for q in ([(596, 770), (582, 560), (590, 520)], [(566, 770), (552, 566), (560, 524)]): c.drawPath(tube(q, [9, 8, 7]), tex('#7a4f38', 'vbrush'))
        for y in (556, 604, 652): c.drawPath(tube([(556, y), (590, y - 3)], [7, 7]), tex('#8a5c42', 'brush'))
        for q in ([(576, 812), (562, FLOOR)], [(700, 812), (714, FLOOR)]): c.drawPath(tube(q, [10, 8]), tex('#7a4f38', 'vbrush'))
        c.drawRoundRect(skia.Rect(548, 792, 742, 816), 10, 10, tex('#8a5c42', 'brush'))
    writer(c)
    # desk
    c.drawPath(tube([(870, DESK + 20), (862, FLOOR + 6)], [13, 10]), tex('#6f4632', 'vbrush')); c.drawPath(tube([(1390, DESK + 20), (1402, FLOOR + 6)], [13, 10]), tex('#6f4632', 'vbrush')); c.drawRect(skia.Rect(1180, DESK + 24, 1372, DESK + 92), tex('#82533b', 'brush')); c.drawRect(skia.Rect(1192, DESK + 34, 1360, DESK + 84), stroke('#54321f', 2.5, .8)); c.drawCircle(1276, DESK + 58, 6, P('#e9b45c'))
    c.drawRoundRect(skia.Rect(812, DESK, 1440, DESK + 26), 6, 6, tex('#9a6444', 'brush')); c.drawRect(skia.Rect(816, DESK + 1, 1436, DESK + 6), P('#ffdfb0', .35))
    for i, (w_, h_, q) in enumerate([(92, 17, '#3f8f83'), (80, 14, '#e9b45c'), (86, 16, '#8a4a6a')]): y = DESK - 17 - [0, 14, 30][i]; c.drawRoundRect(skia.Rect(1330 + i * 4, y - (h_ - 17) , 1330 + i * 4 + w_, y + 17), 3, 3, tex(q, 'brush'))
    if lampshow: lampshade(c, lamp_xy[0], lamp_xy[1], 1.12, lamp_on)
    if ondesk: ondesk(c)
    if front: front(c)
    # light
    m = skia.Paint(); m.setBlendMode(MULT); c.saveLayer(None, m); c.drawPaint(P(mixc(mixc(amb, '#ffd9c4', dawn), '#05060f', dark))); L = Light(c, amb); lx, ly = lamp_xy[0], lamp_xy[1] - 128
    L.soft(lx - 40, ly + 40, 900, '#ffb264', 1.0 * warm); L.soft(lx - 90, ly + 120, 470, '#ffdca0', .6 * warm); L.soft(palexy[0], palexy[1], 780, '#a9d8d6', .75 * pale); L.soft(ROOMWIN.centerX(), 380, 560, mixc('#7f90e0', '#ffc69a', dawn), .34 + .5 * dawn); c.restore(); c.restore()
    # glass and glow over the multiply
    if warm > 0: glow(c, lx, ly, 330, '#ffb35a', .42 * warm); glow(c, lx, ly + 10, 110, '#fff0c0', .55 * warm)
    c.restore()
