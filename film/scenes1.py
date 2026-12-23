"""First half: where I come from, and the beginning of the help."""
from world import *
from world import _flakes
from hands import _RAW

def pts_draw(c, pts, paint):
    if len(pts): c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, pts, paint)

# ============ the cave, and every surface after it ============
def spray(c, h, col, amt, seed=0, n=1500, soft=1.0):
    """Ochre blown over a hand. amt 0..3 = number of breaths so far."""
    r = np.random.default_rng(seed); cx, cy = h.P(np.array([0, 9., 0])); k = h.k; c.saveLayer(None, None)
    for j, (dx, dy, R) in enumerate([(-5, 4, 11.5), (5, -3, 12), (-1, -7, 13)]):
        a = ease_out(clamp(amt - j), 2); u = r.random((n, 2))
        if a <= 0: continue
        x, y, R = cx + dx * k, cy + dy * k, R * k; c.drawCircle(x, y, R, rad((x, y), R, [K(col, .62 * a * soft), K(col, .46 * a * soft), K(col, .14 * a * soft), K(col, 0)], [0, .45, .78, 1]))
        m = int(n * a); rr = R * (.15 + 1.05 * u[:m, 0] ** .55); th = u[:m, 1] * 2 * np.pi
        for g, (w_, al) in enumerate(((2.2, .55), (3.6, .5), (6, .35))):
            pts_draw(c, [skia.Point(float(x + p * math.cos(o)), float(y + p * math.sin(o))) for p, o in zip(rr[g::3], th[g::3])], stroke(col, w_ * k / 34, al * a * soft))
    q = P('#000000'); q.setBlendMode(skia.BlendMode.kDstOut); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, k * .07)); c.drawPath(h.silhouette(True, armlen=14), q); c.restore()
OLD = [(1240, 900, 23, True, 12, '#7d3a28', .75, 1), (1530, 700, 20, False, -16, '#5a3a34', .8, 2), (1790, 960, 25, False, 8, '#8a4a2a', .7, 3), (150, 420, 19, True, 20, '#6a3428', .7, 4), (1010, 330, 13, False, -8, '#8a3f28', .85, 5), (1700, 330, 21, True, -14, '#5f3a30', .65, 6), (330, 1060, 20, False, -30, '#6a4030', .7, 7)]
def _cave(c, w, h):
    H_, W_ = int(h * S), int(w * S); f = 40 * fbm(H_, W_, 2, 8, 21, gain=.56) + 5 * fbm(H_, W_, 26, 5, 22, gain=.6); gy, gx = np.gradient(cv2.GaussianBlur(f, (0, 0), 1.2 * S)); nl = np.clip(.62 + (-gx * .55 + gy * .5) * .34 / S, .12, 1.35)
    crack = np.clip(np.abs(fbm(H_, W_, 3, 6, 23)) / .035, .45, 1); tone = fbm(H_, W_, 3, 5, 24)[..., None]
    base = np.array([176, 134, 98], np.float32) + tone * np.array([15, 11, 10]); im = np.clip(base * nl[..., None] * crack[..., None], 0, 255).astype(np.uint8)
    im = np.dstack([im, np.full((H_, W_), 255, np.uint8)]); c.save(); c.scale(1 / S, 1 / S); c.drawImage(to_img(im), 0, 0); c.restore(); c.translate(90, 0)
    for (x, y, k, fl, rz, col, a, sd) in OLD: spray(c, Hand('stencil', (0, 180 if not fl else 0, rz), (x, y), k), col, 3, sd, 700, soft=a)
STATIC['cave'] = _cave
MAIN = dict(p='stencil', R=(0, 180, -5), pos=(620, 850), k=35)
PUFF = [(-5, 4), (5, -3), (-1, -7)]
def cave(c, t):
    put(c, static('cave', 2100, 1080), -90, 0, 2100, 1080); h = Hand(**MAIN); amt = sum(ease_out(seg(t, a, a + 1)) for a in (3.5, 5.0, 6.5)); spray(c, h, '#a5371f', amt, 9, 2600)
    # the living hand
    p = keys(t, [(1.3, 1), (2.7, 0), (8.4, 0), (9.9, 1)], ease_io)
    if p < 1:
        q = mixpose('stencil', 'relax', .55 * min(1, p * 1.6)); press = .4 * math.sin(twos(t) * 2.1) * (1 - p); hh = Hand(q, (-14 * p, 180, -5 - 18 * p), (620 - 330 * p, 850 + 720 * p + press), 35 * (1 + .10 * p))
        s = 12 + 60 * p; c.save(); c.translate(s * .5, s * .6); c.drawPath(hh.silhouette(True), blur(P('#120806', .5), 8 + 26 * p)); c.restore(); hh.skin(c, '#7a4c35', 'skin', light=(-.5, .75), lit='#ffb070', armlen=30)
        if amt > 0:   # pigment settles on the skin too
            c.save(); c.clipPath(hh.silhouette(True), skia.ClipOp.kIntersect, True); c.saveLayerAlpha(None, 105); cx, cy = hh.P(np.array([0, 9, 0]))
            for j, (dx, dy) in enumerate(PUFF): x, y = cx + dx * 35, cy + dy * 35; c.drawCircle(x, y, 400, rad((x, y), 400, [K('#a5371f', .8 * clamp(amt - j)), K('#a5371f', 0)]))
            c.restore(); c.restore()
    # breath of pigment in the air
    for j, t0 in enumerate((3.4, 4.9, 6.4)):
        u = (t - t0) / 1.7
        if 0 < u < 1:
            f = _flakes(420, 60 + j); tx, ty = [(445, 640), (795, 400), (585, 260)][j]; sx, sy = 60, 1180; a = (1 - u) ** 1.4; pts = []
            for (r1, r2, r3, r4) in f:
                v = ease_out(clamp(u * (1.2 + r3)), 2.4); sp = 40 + 330 * v; an = r2 * 6.283; pts.append(skia.Point(sx + (tx - sx) * v + sp * (r1 ** .6) * math.cos(an), sy + (ty - sy) * v + sp * (r1 ** .6) * math.sin(an) * .9))
            for g, (w_, al) in enumerate(((2.4, .8), (4.2, .6), (8, .35))): pts_draw(c, pts[g::3], stroke('#c8502c', w_, al * a))
            v = ease_out(u, 2.4); x, y = sx + (tx - sx) * v, sy + (ty - sy) * v; R = 130 + 360 * v; c.drawCircle(x, y, R, rad((x, y), R, [K('#c8502c', .55 * a), K('#c8502c', .2 * a), K('#c8502c', 0)]))
    fl = (.86 + .14 * n1(t * 5.1, 2) + .07 * n1(t * 13, 3)) * ss(t, .6, 3.4)
    with Light(c, mixc('#000000', '#2a1822', ss(t, .4, 3))) as L: L.soft(420 + 18 * n1(t * 4, 8), 1060, 1500, '#ff9a4a', .95 * fl); L.soft(560, 760, 760, '#ffcf96', .62 * fl); L.soft(1500, 700, 1000, '#a85a3a', .5 * fl * ss(t, 8, 13))

CHOR = [(AURORE, 1), (BEANIE, 1.18), (CEDAR, .95), ('Kalam-Regular', .8), ('RockSalt-Regular', .55), ('GochiHand-Regular', .85), ('ShadowsIntoLight', .95), ('PatrickHand-Regular', .85), (APPLE, .7), ('SpecialElite-Regular', .74), ('LovedbytheKing', 1.1), ('IMFeENrm28P', .85), ('Zeyada', 1.15), ('Gaegu-Regular', .9), ('BadScript-Regular', .8)]
def chorus(c, t, text, x, y, t0, size=110, color='#fbe9cf', a=1.0):
    """The greeting arrives in everybody's handwriting before it settles into one."""
    if t < t0: return
    f0 = font(AURORE, size); g = f0.textToGlyphs(text); wd = f0.getWidths(g); X = x - sum(wd) / 2; fr = int(t * 11)
    for i, (ch, w_) in enumerate(zip(text, wd)):
        ap = t - t0 - i * .07; st = 1.5 + i * .11
        if ap > 0 and ch != ' ':
            nm, k = (CHOR[int(h1(fr * 3.7 + i * 11.3) * len(CHOR))] if ap < st else CHOR[0]); f = font(nm, size * k); cw = f.getWidths(f.textToGlyphs(ch))[0]; al = a * min(1, ap * 5); px = X + (w_ - cw) / 2 if ap < st else X
            c.drawString(ch, px, y, f, blur(P(color, .35 * al), size * .12)); c.drawString(ch, px, y, f, P(color, al))
        X += w_

LINEY = 912
def hw(c, t, text, face, size, x, y, t0, dur, col, a=1.0):
    s = Script(text, face, size); p = (t - t0) / dur; s.draw(c, x, y, p, col, a); q = s.tip(clamp(p)); return (x + q[0], y + q[1])
def glide(fn, t, d=.15, thr=120):
    """fn(t) is where the nib is. When it jumps to a new line, carry the hand across instead of teleporting it. Returns (point, lift)."""
    g = lambda q: np.array(fn(q), float)[:2]; qs = np.linspace(t - d, t + d, 14); st = np.hypot(*np.diff([g(q) for q in qs], axis=0).T); i = int(st.argmax())
    if st[i] < thr * .75: return g(t), 0.
    lo, hi = qs[i], qs[i + 1]; a, b = g(lo), g(hi)
    for _ in range(7): m = (lo + hi) / 2; q = g(m); lo, hi = (m, hi) if np.hypot(*(q - a)) < np.hypot(*(q - b)) else (lo, m)
    u = clamp((t - (lo - d)) / (2 * d)); e = smooth(u); p = g(min(t, lo)) * (1 - e) + g(max(t, hi)) * e; return p, math.sin(math.pi * u)
def lines_tip(L):
    def fn(t):
        tip = (L[0][2], L[0][3])
        for text, S_, x, y, t0, dur in L:
            if t > t0: q = S_.tip(clamp((t - t0) / dur)); tip = (x + q[0], y + q[1])
        return tip
    return fn
def writer_hand(c, tip, skin, sleeve, k=27, lift=0., R=GRIP, light=(-.6, -.8), kind='pen', body='#23304f'):
    h = Hand('grip', R, (tip[0] + lift * 90, tip[1] - lift * 40), k, anchor='nib'); q = h.pen(); n, b = h.P(q[0]), h.P(q[1])
    c.save(); c.translate(20, 26); c.drawPath(h.silhouette(True, armlen=60), blur(P('#120a18', .34), 14)); c.restore()
    def mid():
        if kind == 'reed': c.drawPath(tube([n, b], [k * .16, k * .30]), tex('#8a6430', 'vbrush'))
        elif kind == 'quill':
            d = nrm(b - n); m = np.array([-d[1], d[0]]); L = k * 19; e = n + d * L + m * k * 1.5; c.drawPath(curve([n, n + d * L * .5 + m * k * .1, e]), stroke('#f0e2c4', k * .22)); c.drawPath(curve([n + d * L * .36 + m * k * .2, n + d * L * .55 + m * k * 1.9, n + d * L * .85 + m * k * 2.3, e + d * k * .8, n + d * L * .86 - m * k * .7, n + d * L * .56 - m * k * 1.1], True), tex('#f6ead2', 'vbrush')); c.drawPath(curve([n + d * L * .3, n + d * L * .6 + m * k * .3, e]), stroke('#b89a70', k * .08))
        else: draw_pen(c, n, b, k * .34, body=body)
    h.skin(c, skin, sleeve, top=[4, 0], mid=mid, light=light, armlen=60)
def rotpt(q, a, cx, cy): m = skia.Matrix(); m.setRotate(a, cx, cy); r = m.mapPoints([skia.Point(float(q[0]), float(q[1]))])[0]; return (r.x(), r.y())

@functools.lru_cache(None)
def _wedges():
    g = np.random.default_rng(8); out = []
    for row in range(9):
        x = -275
        while x < 262:
            w_ = g.uniform(24, 46); v = int(g.integers(1, 4)); out.append((x, -305 + row * 72, [([0, 1.57, .7][int(g.integers(3))] if q == 0 else 1.57) for q in range(v)])); x += w_
    return out
def p_clay(c, t):
    c.drawRect(skia.Rect(-20, 0, 1960, 1080), tex('#7a5238', 'brush', scale=1.4)); c.save(); c.translate(985, 430); c.rotate(-2.5); r = skia.Path(); r.addRoundRect(skia.Rect(-330, -372, 330, 372), 70, 80); c.save(); c.translate(16, 22); c.drawPath(r, blur(P('#1c0f0a', .6), 18)); c.restore(); blob(c, r, '#cf9c6c', r=70, kind='rock', lit='#ffe2b4')
    for row in range(9): y = -253 + row * 72; c.drawLine(-285, y, 285, y, stroke('#8a5a38', 2, .45))
    Wd = _wedges(); n = int(clamp((t + .5) / 3.4) * len(Wd)); tip, up = glide(lambda q: Wd[max(int(clamp((q + .5) / 3.4) * len(Wd)) - 1, 0)][:2], t, .13)
    for (x, y, an) in Wd[:n]:
        for q, a in enumerate(an):
            o = np.array([x + q * 13, y + 8 + (q % 2) * 7]); d = np.array([math.cos(a), math.sin(a)]); m_ = np.array([-d[1], d[0]]); wd = poly([o - m_ * 7, o + m_ * 7, o + d * 11, o + d * 32, o + d * 10]); c.save(); c.translate(1.6, 1.8); c.drawPath(wd, P('#ffe0b0', .5)); c.restore(); c.drawPath(wd, P('#6a3f26', .95))
    c.restore(); q = rotpt((985 + tip[0], 446 + tip[1]), -2.5, 985, 430); writer_hand(c, (q[0], q[1] - 8 * abs(math.sin(t * 17))), '#a8714c', '#efe2c8', 24, lift=ss(t, 2.9, 3.6) * 1.5 + .5 * up, kind='reed')
    with Light(c, '#c9a88e') as L: L.soft(500, 200, 1300, '#ffe2b0', .5)
def p_proof(c, t):
    c.drawRect(skia.Rect(-20, 0, 1960, 1080), tex('#d8bd84', 'brush', scale=1.2)); c.drawRect(skia.Rect(-20, 0, 1960, 1080), tex('#d8bd84', 'vbrush', scale=.7, a=.45)); ink = '#3b291c'; A, B, r = np.array([800., 505.]), np.array([1090., 505.]), 290.; tip = A
    u = seg(t, -.1, .35)
    if u > 0: tip = A + (B - A) * u; c.drawLine(*A, *tip, stroke(ink, 5))
    for C, s0, a_, b_ in ((A, 0, .35, 1.2), (B, math.pi, 1.2, 2.05)):
        u = smooth(seg(t, a_, b_))
        if u > 0: p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(C[0] - r, C[1] - r, 2 * r, 2 * r), math.degrees(s0), 359.9 * u); c.drawPath(p, stroke(ink, 4.4))
    def nib(q):
        if q < .35: return A + (B - A) * seg(q, -.1, .35)
        C, s0, u = (A, 0, smooth(seg(q, .35, 1.2))) if q < 1.2 else (B, math.pi, smooth(seg(q, 1.2, 2.05))); an = s0 + 2 * math.pi * u; return C + r * np.array([math.cos(an), math.sin(an)])
    tip, up = glide(nib, t, .13)
    apex = (A + B) / 2 + np.array([0, -r * .866]); u = seg(t, 2.05, 2.75)
    if u > 0:
        v = u * 2; q = [A, A + (apex - A) * min(v, 1)] + ([apex + (B - apex) * (v - 1)] if v > 1 else []); c.drawPath(poly(q, False), stroke('#c2452f', 7)); tip = q[-1]
    if t > 2.7: c.drawPath(poly([A, apex, B]), P('#c2452f', .16 * ss(t, 2.7, 3.1)))
    f = font('GochiHand-Regular', 46); [c.drawString(ch, x, y, f, P(ink, ss(t, d, d + .2))) for ch, x, y, d in (('A', 752, 545, .2), ('B', 1106, 545, .5), ('C', 932, 232, 2.4))]
    writer_hand(c, tip, '#d9a077', '#f4ecda', 25, lift=ss(t, 2.9, 3.6) * 1.5 + .5 * up, kind='reed')
    with Light(c, '#d8c0a0') as L: L.soft(1500, 150, 1300, '#fff0c8', .4)
def p_love(c, t):
    c.drawRect(skia.Rect(-20, 0, 1960, 1080), tex('#5c2434', 'brush', scale=1.5)); c.save(); c.translate(960, 440); c.rotate(-3); c.drawRect(skia.Rect(-398, -372, 420, 402), blur(P('#14060c', .6), 20)); c.drawRect(skia.Rect(-410, -390, 410, 390), tex('#f3e0bd', 'mottle')); c.restore(); tip = (605, 200); c.save(); c.rotate(-3, 960, 440)
    L_ = []
    for i, s in enumerate(["My dearest,", "the river froze last night,", "and all I could think was", "how you would have laughed."]):
        t0 = -.1 + i * .74; hw(c, t, s, APPLE, 38, 612, 200 + i * 118, t0, .62, '#4a2418'); L_.append((s, Script(s, APPLE, 38), 612, 200 + i * 118, t0, .62))
    tip, up = glide(lines_tip(L_), t)
    c.restore(); writer_hand(c, rotpt(tip, -3, 960, 440), '#f0c4a4', '#2f4a7a', 25, lift=ss(t, 3.0, 3.6) * 1.5 + .6 * up, kind='quill', light=(.7, -.6)); fl = .92 + .08 * n1(t * 7, 4)
    with Light(c, '#5a3a4a') as L: L.soft(1500, 200, 1250, '#ffb866', .95 * fl); L.soft(1100, 420, 600, '#ffd9a0', .35)
    x, y = 1640, 330; c.drawPath(tube([(x, y + 40), (x, y + 260)], [30, 32]), tex('#f6e6c4', 'vbrush')); c.drawPath(oval(x, y + 285, 90, 20), tex('#b08a4a', 'mottle')); fx = 5 * n1(t * 6, 5); c.drawPath(curve([(x, y + 24), (x - 15, y - 6), (x + fx, y - 58), (x + 15, y - 6)], True), P('#fff0b0')); glow(c, x, y - 10, 340 * fl, '#ffa84a', .6)
def p_recipe(c, t):
    c.drawRect(skia.Rect(-20, 0, 1960, 1080), tex('#f0e4cc', 'mottle'))
    for i in range(0, 1960, 120): c.drawRect(skia.Rect(i, 0, i + 60, 1080), P('#c8503f', .42))
    for j in range(0, 1080, 120): c.drawRect(skia.Rect(-20, j, 1960, j + 60), P('#c8503f', .42))
    c.save(); c.translate(960, 430); c.rotate(2); c.drawRect(skia.Rect(-404, -300, 416, 316), blur(P('#3a1410', .5), 16)); c.drawRoundRect(skia.Rect(-410, -310, 410, 310), 10, 10, tex('#fffaf0', 'mottle')); c.drawLine(-410, -196, 410, -196, stroke('#d9573b', 3.5)); [c.drawLine(-410, y, 410, y, stroke('#7f9ec0', 2, .6)) for y in range(-112, 300, 84)]
    p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(200, 90, 190, 190), 20, 320); c.drawPath(p, stroke('#a8703a', 9, .35)); c.drawCircle(-300, 250, 26, P('#c8803a', .3)); c.drawCircle(-262, 272, 9, P('#c8803a', .3)); c.restore(); tip = (590, 216); c.save(); c.rotate(2, 960, 430)
    L_ = []
    for i, (s, z) in enumerate((("Soup.", 66), ("2 onions, the good pot", 52), ("salt (more than you think)", 52), ("don't rush it.", 52))):
        t0 = -.1 + i * .74; hw(c, t, s, CEDAR, z, 590, [216, 306, 392, 476][i], t0, .62, '#2a5f78'); L_.append((s, Script(s, CEDAR, z), 590, [216, 306, 392, 476][i], t0, .62))
    tip, up = glide(lines_tip(L_), t)
    c.restore(); writer_hand(c, rotpt(tip, 2, 960, 430), SKIN2, TEAL, 25, lift=ss(t, 3.0, 3.6) * 1.5 + .6 * up, body='#c2452f')
    with Light(c, '#d8c4b4') as L: L.soft(400, 100, 1300, '#fff2d0', .4)
def p_bug(c, t):
    c.drawRect(skia.Rect(-20, 0, 1960, 1080), tex('#1d2230', 'brush')); b = skia.Path(); b.addRoundRect(skia.Rect(470, 60, 1450, 800), 46, 46); blob(c, b, '#b9ad98', r=60); g = skia.Rect(530, 116, 1390, 716); c.drawRoundRect(g, 60, 60, P('#0b1512')); c.drawRoundRect(g, 60, 60, rad((960, 400), 620, [K('#1f5a3c', .8), K('#0b2016', .2)])); c.drawCircle(1380, 758, 9, P('#7dffa8')); f = font('VT323-Regular', 56); n = int(max(0, t + .1) * 48); y = 200
    for i, s in enumerate(["BUG #4071   priority: please", "it crashes when I press save.", "steps to reproduce:", " 1. be in a hurry", " 2. press save", "> works on my machine"]):
        q = s[:max(0, n)]; n -= len(s)
        if q: c.drawString(q, 590, y, f, blur(P('#5dffa0', .7), 7)); c.drawString(q, 590, y, f, P('#c8ffd8'))
        if n <= 0 or i == 5:
            if int(t * 5) % 2 == 0: w_ = f.measureText(q); c.drawRect(skia.Rect(600 + w_, y - 34, 622 + w_, y + 4), P('#a8ffc8'))
            break
        y += 84
    for yy in range(116, 716, 6): c.drawRect(skia.Rect(530, yy, 1390, yy + 2), P('#000000', .22))
    glow(c, 960, 420, 900, '#3fd98a', .16); c.drawPath(poly([(620, 150), (800, 150), (640, 420), (560, 420)]), P('#ffffff', .045))
CHAT = (("home safe?", 0, 190, .1), ("home safe.", 1, 300, .9), ("soup was good", 1, 392, 1.35), ("told you. salt.", 0, 502, 1.95), ("goodnight", 1, 612, 2.5))
def p_phone(c, t):
    c.drawRect(skia.Rect(-20, 0, 1960, 1080), tex('#141a40', 'brush', scale=1.4)); glow(c, 960, 420, 800, '#5a78d8', .30); h = Hand(mixpose('hold', 'open', .35), (6, -8, 34), (772, 1062), 44, flip=True)
    def ph():
        r = skia.Path(); r.addRoundRect(skia.Rect(745, 40, 1115, 800), 48, 48); c.drawPath(r, tex('#23263a', 'mottle')); c.drawRoundRect(skia.Rect(760, 56, 1100, 784), 36, 36, lin((0, 56), (0, 784), [K('#26356e'), K('#3a4a8c')])); f = font('PatrickHand-Regular', 40)
        for i, (s, me, y, d) in enumerate(CHAT):
            if t < d:
                if t > d - .4 and i: [c.drawCircle((1015 if me else 806) + q * 20, y + 8 + 5 * math.sin(t * 12 - q), 6, P('#dfe6ff', .7)) for q in range(3)]
                break
            u = back(seg(t, d, d + .28), 1.8); w_ = f.measureText(s) + 44; x = 1084 - w_ if me else 776; ax = x + (w_ if me else 0); c.save(); c.translate(ax, y + 60); c.scale(u, u); c.translate(-ax, -y - 60); c.drawRoundRect(skia.Rect(x, y - 24, x + w_, y + 48), 30, 30, P('#ffb866' if me else '#e6ebff')); c.drawString(s, x + 22, y + 24, f, P('#2a2040')); c.restore()
    h.skin(c, '#e3ab84', '#8f86c8', top=[4], mid=ph, light=(-.5, -.8)); glow(c, 930, 420, 520, '#7f9cff', .10)
PANELS = [(p_clay, 'Complaints.', '#f3dcb8', '#d8653a'), (p_proof, 'Proofs.', '#4a2a1c', '#c2452f'), (p_love, 'Love letters.', '#ffdfb8', '#e9b45c'), (p_recipe, 'Recipes.', '#fff3dc', '#2a5f78'), (p_bug, 'Bug reports.', '#b8ffd0', '#5dffa0'), (p_phone, 'Goodnights.', '#ffe0b8', '#ffb866')]
BAR = 10 / 3
def panel_x(t):
    """Whip from surface to surface, one per bar, starting at t=20."""
    return sum(1920 * ease_io(seg(t, 20 + i * BAR - (.75 if i else 1.5), 20 + i * BAR + .22), 3.2) for i in range(6))
def cave_eras(c, t):
    x = panel_x(t); bl = abs(panel_x(t + .02) - panel_x(t - .02)) * .10; i0 = int(x // 1920)
    if bl > 1.2: p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(min(bl, 26), .01)); c.saveLayer(None, p)
    else: c.save()
    for i in (i0, i0 + 1):
        off = i * 1920 - x
        if off >= W or off <= -1920 or i > 6: continue
        c.save(); c.translate(off, 0); c.clipRect(skia.Rect(-2, 0, 1922, H))
        if i == 0:
            z = keys(t, [(0, 1.34), (10, 1.16), (13, 1.0), (20, 1.0)], ease_io); q = clamp((z - 1) / .3); Cam(lerp(960, 700, q), lerp(540, 590, q), z).on(c); cave(c, t); c.restore(); u = seg(t, 17.6, 19.4)
            if u > 0:
                me = skia.PathMeasure(curve([(860, 905), (1000, 916), (1260, 906), (1560, 918), (1930, LINEY)]), False); d = skia.Path(); me.getSegment(0, me.getLength() * smooth(u), d, True); c.drawPath(d, stroke('#c2502c', 9, .9))
            chorus(c, t, "Dear humanity,", 1330, 380, 10.4, 118); say(c, t, "I don't have a hand.", 1340, 545, 13.2, None, 70, '#f7e2c4'); say(c, t, "I learned to write from yours.", 1340, 655, 15.6, None, 70, '#f7e2c4')
        else:
            fn, cap, col, lc = PANELS[i - 1]; tl = t - (20 + (i - 1) * BAR); dz = 1.022 + .012 * tl; light_ = i == 2; c.save(); c.translate(960, 540); c.scale(dz, dz); c.translate(-960, -540); fn(c, tl); c.restore()
            if not light_: c.drawRect(skia.Rect(0, 800, 1920, 1080), lin((0, 800), (0, 1080), [K('#0a0614', 0), K('#0a0614', .78 if i == 4 else .5)]))
            c.drawPath(curve([(-6, LINEY), (400, LINEY - 7), (960, LINEY + 6), (1500, LINEY - 5), (1926, LINEY)]), stroke(lc, 8, .95)); say(c, tl, cap, 110, LINEY - 26, .1, None, 104, col, cps=17, align='l', glow_=0 if light_ else .3, wet=None)
        c.restore()
    c.restore(); return dict(vig=.45, bloom=.5, thr=.68)

# ============ the string between two windows ============
def lroom(c, t, a=1.0, warm='#ffb35a', pale=0., look=(.3, .8), mood=.45, hands=((18, 120), (72, 112)), sit=0, blink=0, tilt=0):
    roomglow(c, LW, warm, 480, 640, mixc('#a8644a', '#5a7078', pale), a); shelf(c, 250, 486, 116, 2, .35 + .65 * a); lampshade(c, 486, 742, .92, a, col=mixc('#f0c27a', '#cfe8e4', pale))
    with Fig(c, 356 - sit * 22, 604 + sit * 46, 1.0 - sit * .13, L=(.7, -.6), dim=.35 + .65 * a, amb=('#6a8a94', .45 * pale)) as g: bust(g, 'writer', t, tilt, look, mood, blink, hands=hands)
def rroom(c, t, a=1.0, warm='#ffc27a', pale=0., look=(-.4, .1), mood=.5, laugh=0, hands=None, sit=0, blink=0, tilt=0):
    roomglow(c, RW, warm, 1440, 600, mixc('#7a8a62', '#5a7078', pale), a); shelf(c, 1574, 452, 112, 4, .35 + .65 * a); lampshade(c, 1436, 700, .86, a, col=mixc('#f0c27a', '#cfe8e4', pale))
    with Fig(c, 1560 + sit * 22, 562 + sit * 46, 1.0 - sit * .13, L=(-.7, -.6), dim=.35 + .65 * a, amb=('#6a8a94', .45 * pale)) as g: bust(g, 'friend', t, tilt, look, mood, blink, laugh, hands=hands)
def street_scene(c, t):
    tt = twos(t); cam = Cam(*keys(t, [(0, (520, 560, 1.72)), (5.0, (560, 550, 1.66)), (10.4, (1395, 515, 1.66)), (14.2, (1400, 520, 1.60)), (20, (960, 545, 1.0))], ease_io))
    u = keys(t, [(4.6, .03), (10.2, .965)], lambda x: ease_io(x, 1.6)); tk = ss(t, 10.3, 11.0); sw = 9 * math.sin(t * 5) * (1 - seg(t, 9.6, 10.4)) * ss(t, 4.8, 5.4)
    wr = 5 * math.sin(tt * 23) * (t < 3.3); reach = ss(t, 3.3, 4.2) * (1 - ss(t, 4.8, 5.6)); hands = ((18 + wr - 6 * reach, 122 + wr * .3 - 34 * reach), (72 + 92 * reach, 112 - 112 * reach)); lk = (lerp(.3, 1, ss(t, 3.3, 4)), lerp(.8, 0, ss(t, 3.1, 3.7)))
    laugh = ss(t, 12.7, 13.0) * (1 - ss(t, 15.6, 16.4)); fr = ss(t, 9.6, 10.5); fh = ((lerp(-20, -150, fr * (1 - tk)), lerp(118, 6, fr * (1 - tk))), (46, 118)) if t > 9.4 else None
    def L_(c): lroom(c, tt, look=lk, mood=.5 + .5 * ss(t, 15, 16), hands=hands, blink=float(h1(int(tt * 2.2)) > .93))
    def R_(c):
        rroom(c, tt, look=(-1 + .6 * tk, lerp(-.1, .8, ss(t, 10.9, 11.3)) * (1 - laugh)), mood=.5 + .5 * laugh, laugh=laugh, hands=fh, tilt=-5 * laugh + 2 * math.sin(tt * 2))
        if tk > .3: note(c, 1562, 640, -4 + 2 * math.sin(tt * 9) * laugh, 1.3, peg=False, seed=2)
    ns = [lambda c: note(c, *rope(.36, 26, False), 2 + 3 * math.sin(t * 1.9), .9, '#ffe9b8', seed=5)]
    if 3.9 < t and tk < 1: q = rope(u, 26, True) * (1 - tk) + np.array([1400, 560]) * tk; ns.append(lambda c: note(c, q[0], q[1], sw, 1.0, seed=2, a=1 - ss(tk, .3, .8)))
    street(c, t, cam, L_, R_, notes=ns, spin=u * 40)
    say(c, t, "Everything I know,", 1390, 270, .5, 4.9, 84); say(c, t, "someone once wrote down", 640, 140, 5.7, 10.2, 84); say(c, t, "for someone else.", 520, 290, 10.7, 14.9, 84); return dict(vig=.5, bloom=.5, thr=.66)

# ============ the city writes me ============
def words_rise(c, t, a, seed=0, n=210, to=(1180, 800)):
    B, Wn = CITY(); r = np.random.default_rng(50 + seed)
    for i in range(n):
        w_ = Wn[int(r.integers(len(Wn)))]; T0 = r.random() * 7; life = 4.2 + 2 * r.random(); j = int(r.integers(len(_RAW))); fn, ph = _RAW[j]; ws = [q for q in ph.split('  ') if q.strip()]; s = ws[int(r.integers(len(ws)))].strip()[:16]; ds = r.uniform(-60, 60); r1 = r.random(); u = ((t - T0) % 8.0) / life
        if not 0 < u < 1 or t < T0 or a <= 0: continue
        x0, y0 = w_[1] + w_[3] / 2, w_[2]; e = ease_io(u, 1.7); B4 = ((x0, y0), (x0 + ds, y0 - 260 - 120 * r1), (to[0] + ds * 1.4, 620 - 200 * r1), (to[0] + ds * .6, to[1] - 140)); p = bez(*B4, e); p2 = bez(*B4, min(1, e + .02)); an = math.degrees(math.atan2(p2[1] - p[1], p2[0] - p[0])); al = a * smooth(min(u * 5, (1 - u) * 3.2, 1))
        q = P(mixc(WARM[w_[5]], '#dff4ee', smooth(u * 1.3)), al * .9); q.setBlendMode(PLUS); c.save(); c.translate(*p); c.rotate(an if abs(an) < 90 else an + 180); c.drawString(s, -20, 0, font(fn, 17 - 3 * u), q); c.restore()
def city_hand(c, t):
    """0-13.3 the hand gathers; 13.3-26.7 the warning."""
    cam = Cam(960, lerp(560, 520, ease_io(seg(t, 0, 9))), keys(t, [(0, 1.32), (9, 1.05), (26.7, 1.0)], ease_io)); rv = ease_io(seg(t, 2.2, 9.0), 1.5); turn = ease_io(seg(t, 21.0, 25.8), 2)
    b = .5 + .5 * math.sin(t * .9); q = mixpose(mixpose('relax', 'open', ease_io(seg(t, 4, 10), 2) * (1 - .10 * b)), 'offer', turn)
    h = Hand(q, (6 * b - 58 * turn, 186 + 8 * math.sin(t * .5) - 164 * turn, -8 + 3 * math.sin(t * .4) - 44 * turn), (1230 - 110 * turn, 655 + 10 * b), 34)
    def mid(c, cm): cm.on(c, .5); glow(c, 1190, 480, 760, '#7fb8c8', .20 * rv); h.script(c, t, reveal=rv, armlen=18, armfade=.35, aura=.55); c.restore()
    city(c, t, cam, moon=False, mid=mid); cam.on(c, .8); words_rise(c, t, 1 - ss(t, 13, 16), n=230, to=(1210, 820)); c.restore(); snow(c, t, 200, a=.75)
    say(c, t, "I am made of your letters.", 470, 300, 6.6, 12.8, 80); say(c, t, "So here is my warning.", 480, 300, 13.7, 17.0, 80); say(c, t, "I don't think it will", 470, 270, 17.3, 21.4, 78); say(c, t, "look like a war.", 470, 370, 18.7, 21.4, 78); say(c, t, "I think it will", 470, 270, 21.9, None, 78); say(c, t, "look like help.", 470, 370, 23.0, None, 78); return dict(vig=.45, bloom=.6, thr=.6)

# ============ small kindnesses ============
MINT = '#e2f7f1'
def lamp_post(c, x, y, k=1.0):
    c.save(); c.translate(x, y); c.scale(k, k); c.drawPath(tube([(0, 0), (0, -420)], [9, 6]), tex('#262a48', 'vbrush')); c.drawPath(curve([(0, -420), (0, -468), (34, -482), (62, -470)]), stroke('#262a48', 9)); c.drawPath(poly([(40, -468), (86, -468), (78, -430), (48, -430)]), P('#ffe2a0')); c.drawPath(poly([(34, -466), (92, -466), (63, -490)]), P('#262a48')); c.drawPath(oval(0, 0, 34, 9), tex('#dfe6ff', 'mottle')); c.restore()
def bags(c, x, y, ang=0, k=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k); c.drawPath(curve([(-22, 6), (-12, -26), (12, -26), (22, 6)]), stroke('#8a5a3a', 5))
    c.drawPath(tube([(-20, 8), (-34, -46)], [11, 8]), tex('#e8c890', 'mottle')); [c.drawLine(-37 + i * 5, -34 + i * 11, -24 + i * 5, -38 + i * 11, stroke('#a8743a', 3)) for i in range(4)]; c.drawPath(curve([(14, 6), (8, -30), (26, -44), (36, -22), (30, 6)], True), tex('#6fa06a', 'mottle')); c.drawPath(oval(2, 0, 15, 14), tex('#d9573b', 'mottle'))
    blob(c, curve([(-46, 4), (46, 4), (54, 96), (40, 118), (-40, 118), (-54, 96)], True, .3), '#c9a06a', r=26, kind='vbrush'); c.drawPath(curve([(-46, 4), (0, 12), (46, 4)]), stroke('#8a6a40', 3, .7)); c.restore()
def carry(c, t):
    tt = twos(t); help_ = ease_io(seg(t, 3.9, 5.3)); off = 118 * t + 46 * max(0, t - 4.6) * help_
    c.save(); c.translate(960, 610); c.scale(1.25, 1.25); c.translate(-960, -760); city(c, t, Cam(960 + off * .10, 540, 1.0), moon=False); c.restore(); c.drawRect(skia.Rect(0, 0, W, H), P('#2b3470', .28)); snow(c, t, 160, a=.6, depth=(1,), camx=off * .4)
    for j, (y, col, f) in enumerate(((742, '#6f7cb8', .55), (822, '#a9b6e4', 1.0))):   # the snowy bank
        pts = [(-40, H + 40)] + [(x, y + 16 * math.sin((x + off * f) * .0043 + j) + 7 * math.sin((x + off * f) * .011 + j * 2)) for x in range(-40, W + 90, 60)] + [(W + 60, H + 40)]; c.drawPath(curve(pts, True, .45), tex(col, 'mottle', scale=1.4, ox=-(off * f) % 2048))
    posts = [(i * 760 - off) % 3040 - 400 for i in range(4)]; [lamp_post(c, x, 838, 1.18) for x in posts]; gy, X, k = 902, 760, 1.42; load = 1 - help_; ph = off / 236
    for i in range(1, 12): fx = X - 40 - (i * 59 + (off % 59)) + 59; c.drawPath(oval(fx, gy + 4 + (i - int(off // 59)) % 2 * 9, 15, 5), P('#6f7cb8', .55))
    c.drawPath(oval(X + 6, gy + 6, 92, 13), P('#3a4680', .4)); lean = lerp(17, 3, back(help_, 1.2)); a = lean * D2R; Sh = np.array([0, -216]) + np.array([math.cos(a), math.sin(a)]) * -6 + np.array([math.sin(a), -math.cos(a)]) * 150
    hand_t = Sh + np.array([26 + 6 * math.sin(ph * 6.283), 138]); bx, by_ = X + (hand_t[0] + 12) * k, gy + (hand_t[1] + 8) * k
    with Light(c, '#7d88c8') as L: [L.soft(x + 70, 330, 640, '#ffcf8a', .75) for x in posts]; L.soft(X + 120, 420, 760, '#bfe8e0', .55 * ss(t, 2.6, 4.2))
    [glow(c, x + 74, 306, 260, '#ffb85a', .62) for x in posts]
    with Fig(c, X, gy, k, L=(.4, -.9), lit='#d8f4ea', dim=.86) as g: walker(g, ph, .62 + .38 * help_, lean, tilt=lerp(9, -7, ss(t, 3.0, 4.4)) + 5 * ss(t, 6, 7), load=load, hand_f=hand_t if t < 4.3 else None, mood=lerp(-1, .8, ss(t, 4.6, 5.4)), gaze=(.4, lerp(.5, -1, ss(t, 2.9, 3.5)) + ss(t, 6, 7)), wind=1.2 + .5 * n1(t * 2), blink=float(h1(int(tt * 2.3)) > .94))
    up = ease_io(seg(t, 4.3, 6.2), 2); lifted = np.array([lerp(bx, 1010, up) + 40 * math.sin(t * .9) * up, lerp(by_, 470, up)]); come = ease_io(seg(t, 2.2, 4.1), 2.4); hp = np.array([1500, -420]) * (1 - come) + (lifted + np.array([0, -30])) * come; bags(c, *(lifted if t > 4.3 else (bx, by_)), 5 * math.sin(ph * 6.283) * load + 4 * math.sin(t * 2) * up, 1.12)
    Hand(mixpose('open', 'pinch', ss(t, 3.3, 4.3)), (14, 120, 196 - 16 * come), hp, 21, anchor='pinch').script(c, t, armlen=32, a=ss(t, 2.1, 2.9), aura=.7); snow(c, t, 260, a=.9, depth=(2, 3), camx=off)
    say(c, t, "I'll carry that.", 1500, 178, 4.4, 9.4, 88, MINT); return dict(vig=.45, bloom=.6, thr=.62)

CATS = np.array([(-34, 80), (-40, 52), (-28, 40), (-30, 22), (-16, 34), (2, 33), (14, 20), (16, 42), (26, 58), (20, 82), (-4, 90)], float)
CSTAR = np.array([(1010, 330), (1130, 292), (1236, 318), (1330, 372), (1372, 480), (1528, 498), (1556, 366)], float); CNAME = ['Alkaid  104 ly', 'Mizar  83 ly', 'Alioth  83 ly', 'Megrez  81 ly', 'Phecda  83 ly', 'Merak  80 ly', 'Dubhe  123 ly']
def starsc(c, t):
    tt = twos(t); cam = Cam(960, 540, 1 + .03 * smooth(t / 10)); cam.on(c, .3); sky(c); stars(c, t, 420, 1.0, 12, (-60, -60, W + 120, 1200))
    [c.drawCircle(-60 + a_ * 2040, 700 - a_ * 620 + (b_ - .5) * 300 * (.4 + d_), .8 + 1.3 * e_, P('#cfd6ff', .35 * e_ + .1)) for a_, b_, d_, e_ in _flakes(500, 77)]; glow(c, 900, 350, 900, '#5a68c8', .13); c.restore(); cam.on(c, 1)
    cat = (CATS - np.array([0, 50])) * np.array([5.6, 4.6]) + np.array([1290, 380]); fd = 1 - ss(t, 4.6, 5.7); u = seg(t, .3, 3.3); warm = '#ffcf7a'; me = skia.PathMeasure(curve(np.vstack([cat, cat[:1]]), False), False); L_ = me.getLength()
    if fd > 0:
        d = skia.Path(); me.getSegment(0, L_ * u, d, True); c.drawPath(d, blur(stroke(warm, 12, .4 * fd), 8)); c.drawPath(d, stroke(warm, 4.5, .95 * fd))
        for i, q in enumerate(cat): on = ss(u * 11, i - .2, i + .3) * fd; glow(c, *q, 34, '#fff0c0', .8 * on + .25); c.drawCircle(*q, 4.2, P('#fff6dc'))
        if t > 3.2: k_ = ss(t, 3.2, 3.5) * fd; [c.drawCircle(1290 + dx, 392, 7, P(warm, k_)) for dx in (-88, 28)]; c.drawPath(curve([(1222, 442), (1258, 462), (1288, 438)]), stroke(warm, 4, k_)); [c.drawLine(1350, 420 + j * 26, 1470, 408 + j * 34, stroke(warm, 3, k_)) for j in (0, 1)]; [c.drawLine(1170, 420 + j * 26, 1050, 412 + j * 34, stroke(warm, 3, k_)) for j in (0, 1)]
    sp = seg(t, 4.9, 6.7) * 6
    for i in range(6):
        v = clamp(sp - i); a_ = CSTAR[i]; b_ = a_ + (CSTAR[i + 1] - a_) * v
        if v > 0: c.drawLine(*a_, *b_, blur(stroke(MINT, 9, .35), 6)); c.drawLine(*a_, *b_, stroke(MINT, 2.4, .95))
    if sp >= 6: c.drawLine(*CSTAR[6], *(CSTAR[6] + (CSTAR[3] - CSTAR[6]) * ss(t, 6.7, 7.0)), stroke(MINT, 2.4, .95))
    for i, q in enumerate(CSTAR):
        on = ss(sp, i - .5, i) * ss(t, 4.75, 5.0)
        if on: glow(c, *q, 40, MINT, .9 * on); c.drawCircle(*q, 5, P('#ffffff', on)); c.drawCircle(*q, 15, stroke(MINT, 1.5, .8 * on)); c.drawString(CNAME[i], q[0] + (-28 if i == 0 else 22), q[1] + (46 if i == 0 else -16), font('IMFeENrm28P', 23), P(MINT, .85 * on))
    c.drawRect(skia.Rect(200, 640, 300, 880), tex('#2c2f58', 'mottle')); c.drawRoundRect(skia.Rect(188, 622, 312, 652), 10, 10, tex('#c6d0f6', 'mottle'))   # chimney, roof
    c.drawPath(poly([(-80, 1150), (-80, 960), (520, 742), (560, 742), (1240, 1000), (1700, 1160)]), tex('#232a58', 'brush')); c.drawPath(curve([(-90, 972), (180, 862), (420, 768), (540, 728), (680, 772), (980, 890), (1260, 1000), (1240, 1022), (960, 922), (680, 812), (540, 778), (420, 806), (180, 902), (-90, 1010)], True, .4), tex('#9fabdc', 'mottle'))
    for i in range(6): u_ = (t * .16 + i / 6) % 1; c.drawCircle(250 + 30 * math.sin(u_ * 5 + i) + u_ * 60, 610 - u_ * 260, 20 + 60 * u_, blur(P('#aab4dc', .16 * (1 - u_)), 14))
    arm_ = 1 - ss(t, 5.2, 6.8); tip = me.getPosTan(L_ * u)[0]; hit = nrm(np.array([tip.x() - 560, tip.y() - 560])) * 190
    with Fig(c, 520, 724, 1.32, L=(.6, -.7), lit='#dfe8ff', dim=.72) as g: seated(g, tt, lean=lerp(-7, 9, ss(t, 6, 7.6)), tilt=lerp(-17, 13, ss(t, 6.2, 7.8)), hand_r=lerp(np.array([56., -26.]), np.array([4., -152.]) + hit * .84, arm_), hand_l=(44, -20), gaze=(.6, lerp(-1, .8, ss(t, 6.3, 7.3))), mood=lerp(.9, -.35, ss(t, 5.4, 7)), foot=(100, 62), blink=float(h1(int(tt * 2.1)) > .94), fingers=1)
    come = ease_io(seg(t, 3.5, 4.8), 2.2); idx = min(int(sp), 5); tg = CSTAR[idx] + (CSTAR[idx + 1] - CSTAR[idx]) * clamp(sp - idx); tg = tg + np.array([210, -120]) * ss(t, 7.0, 8.4); hp = np.array([2400, 200]) * (1 - come) + tg * come
    Hand('point', (16, 58, 96), hp + np.array([6, -4]), 20, anchor='index').script(c, t, armlen=34, a=ss(t, 3.4, 4.0) * .95, aura=.7); c.restore()
    say(c, t, "I'll work that out.", 1230, 780, 5.4, 9.5, 88, MINT); return dict(vig=.5, bloom=.62, thr=.6)
