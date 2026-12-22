"""The writer and her friend across the street."""
from hands import *

SKIN, HAIR, RED, TROU, BOOT = '#c98a63', '#2e2338', '#d9573b', '#34406b', '#3a2a30'
SKIN2, HAIR2, TEAL, GLASS = '#8f5a42', '#ece6e4', '#3f8f83', '#2a2333'

class Fig:
    """Side view. Local units are px at scale 1 (a standing figure is ~470 tall). face=+1 looks right."""
    def __init__(s, c, x, y, k=1.0, face=1, L=(-.6, -.8), lit='#ffd9a8', rim=.5, dim=1.0, amb=None):
        s.c, s.x, s.y, s.k, s.f, s.lit, s.rim, s.dim, s.amb = c, x, y, k, face, lit, rim, dim, amb; s.L = np.array([L[0] * face, L[1]])
    def col(s, q):
        q = rgb(q) * s.dim; return mixc(q, s.amb[0], s.amb[1]) if s.amb else q
    def b(s, path, col, r, kind='mottle', rim=None, core=.62): blob(s.c, path, s.col(col), s.L, r, lit=s.lit, rim=s.rim if rim is None else rim, kind=kind, core=core, dark=mixc(shade(s.col(col), .5), '#2c1a44', .4) if s.dim > .3 else shade(s.col(col), .55))
    def __enter__(s): s.c.save(); s.c.translate(s.x, s.y); s.c.scale(s.k * s.f, s.k); return s
    def __exit__(s, *a): s.c.restore()

def head(g, at, tilt=0, gaze=(0, 0), blink=0, mood=0, wind=0, scarf=False, hat=False):
    """at = base of skull/neck top. mood: -1 tired .. 1 smiling."""
    c = g.c; c.save(); c.translate(*at); c.rotate(tilt); c.translate(4, -44)
    neck = capsule((-6, 34), (-12, 62), 14, 16); g.b(neck, SKIN, 14)
    if not hat: g.b(poly_circle(-50, -44 + wind * 1.5, 23), HAIR, 22, rim=.35)
    face = curve([(-10, -50), (20, -47), (38, -28), (42, -9), (53, 7), (46, 15), (44, 23), (43, 31), (30, 47), (8, 49), (-14, 40), (-30, 20), (-40, -10)], True)
    g.b(face, SKIN, 26)
    bl = P('#e2564a', .26); bl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)); c.drawOval(skia.Rect.MakeXYWH(14, 8, 24, 16), bl)
    # ear, hair
    hair = curve([(37, -34), (24, -56), (-10, -65), (-44, -48), (-58, -12), (-54 - wind, 20), (-42 - wind, 43), (-24, 44), (-17, 30), (-14, 6), (-2, -14), (16, -24), (36, -27)], True); g.b(hair, HAIR, 26, rim=.35)
    c.drawPath(curve([(30, -40), (4, -46), (-24, -34), (-40, -8)]), stroke(shade(HAIR, 1.7), 2, .35)); c.drawPath(curve([(22, -48), (-8, -56), (-36, -40), (-50, -8)]), stroke(shade(HAIR, 1.7), 2, .3))
    g.b(poly_circle(-10, 6, 8.5), SKIN, 9)
    ex, ey = 27 + gaze[0] * 2.5, -2 + gaze[1] * 2.5
    if blink > .5 or mood > .9: c.drawPath(curve([(21, ey + (1 if mood < .9 else 3)), (27, ey + (4 if mood < .9 else -2)), (33, ey + (1 if mood < .9 else 3))]), stroke('#241826', 2.6))
    else: c.drawOval(skia.Rect.MakeXYWH(ex - 3.1, ey - 5, 6.2, 10), P('#241826')); c.drawCircle(ex + 1, ey - 2, 1.3, P('#ffffff', .8))
    c.drawPath(curve([(20, -17 - mood * 2), (27, -20 - mood * 1.5), (35, -16 + mood * 1)]), stroke(HAIR, 3, .9))
    c.drawPath(curve([(33, 27 - mood * 3), (38, 29 + mood * 1.2), (43, 27 - mood * 2.5)] if mood >= 0 else [(34, 31), (39, 28.5), (43, 30)]), stroke('#6a2b2f', 2.4, .9))
    if hat: g.b(curve([(-54, -22), (-50, -58), (-10, -78), (30, -62), (42, -32), (10, -30), (-26, -24)], True), TEAL, 24, 'knit'); g.b(capsule((-52, -22), (40, -34), 9, 9), shade(TEAL, 1.1), 10, 'knit'); g.b(poly_circle(-16, -84, 14), '#f0e6d0', 14)
    if scarf: 
        pass
    c.restore()

def poly_circle(x, y, r): p = skia.Path(); p.addCircle(x, y, r); return p
def oval(x, y, rx, ry): p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry)); return p

def arm(g, S_, target, col=RED, bend=1, l1=82, l2=80, back=False, hand=True, kind='knit', fingers=0):
    e, w = ik(S_, target, l1, l2, bend); q = shade(col, .78) if back else col
    d = nrm(w - e); hp = w + d * 9
    if hand:
        g.b(capsule(w - d * 4, hp, 10, 11.5), shade(SKIN, .85) if back else SKIN, 10)
        if fingers: n = np.array([-d[1], d[0]]); g.b(capsule(hp, hp + d * 11 + n * 3, 5, 3.6), SKIN, 5); g.b(capsule(hp + n * 5, hp + d * 7 + n * 9, 4.5, 3.4), SKIN, 5)
    g.b(tube([S_, e, w - d * 6], [23, 21, 16.5]), q, 20, kind); g.b(capsule(w - d * 8 + np.array([-d[1], d[0]]) * 11, w - d * 8 - np.array([-d[1], d[0]]) * 11, 6, 6), shade(q, 1.06), 7, kind)
    return hp

def torso(g, hip, lean, col=RED, breathe=0, coat=False, kind='knit'):
    """lean in degrees (positive = toward facing). Returns neck point, shoulder point."""
    a = lean * D2R; up = np.array([math.sin(a), -math.cos(a)]); fr = np.array([math.cos(a), math.sin(a)]); q = lambda v, u: np.asarray(hip, float) + fr * v + up * u; br = breathe * 2.5
    low = -46 if coat else -14
    pts = [q(-40, low), q(-49, 34), q(-49, 104), q(-38, 150), q(-15, 178), q(12, 178), q(33 + br, 140), q(43 + br, 70), q(41, low), q(0, low - 8)]
    g.b(curve(pts, True), col, 34, kind)
    g.b(capsule(q(-17, 176), q(12, 175), 10, 10), shade(col, 1.08), 10, kind)
    return q(-4, 182), q(-6, 150)

def leg(g, hip, foot, col=TROU, bend=-1, l1=107, l2=101, back=False, boot=True, flat=0.):
    k_, f = ik(hip, foot, l1, l2, bend); q = shade(col, .72) if back else col
    if boot:
        a = flat * D2R; d = np.array([math.cos(a), math.sin(a)]); u = np.array([d[1], -d[0]]); b = shade(BOOT, .8) if back else BOOT
        g.b(curve([f - d * 14 + u * 20, f + d * 13 + u * 20, f + d * 17 + u * 2, f + d * 38 - u * 5, f + d * 40 - u * 16, f - d * 16 - u * 16, f - d * 19 - u * 2], True, .4), b, 14)
    g.b(tube([hip, k_, f + (k_ - f) * .08], [31, 23, 17.5]), q, 24)

def seated(g, t, lean=8, tilt=8, hand_r=(120, -70), hand_l=(105, -62), gaze=(0, .6), blink=0, mood=0, knee=(100, 6), look=None, seat=True, bend=1, back_first=True, foot=(92, 118), fingers=0):
    """Hip at origin."""
    br = math.sin(t * 1.7) * .5 + .5
    leg(g, (4, -6), (foot[0] + 14, foot[1] - 2), back=True); 
    N, Sh = (None, None)
    a = lean * D2R; up = np.array([math.sin(a), -math.cos(a)]); fr = np.array([math.cos(a), math.sin(a)]); Sh = fr * -6 + up * (150 + br); 
    arm(g, Sh + np.array([10, 2]), hand_l, back=True, bend=bend)
    leg(g, (-4, 0), foot)
    N, Sh = torso(g, (0, 0), lean, breathe=br); head(g, N + np.array([0, -br]), tilt, gaze, blink, mood)
    return arm(g, Sh, hand_r, bend=bend, fingers=fingers)

def walker(g, ph, speed=1.0, lean=4, tilt=0, load=0, hand_f=None, hand_b=None, mood=0, blink=0, gaze=(0, 0), wind=0, col=RED, stand=0):
    """Walk cycle: ph in cycles. Ground is y=0; hip about -205."""
    w = 2 * math.pi * ph; stride = 58 * speed * (1 - stand); lift = 30 * speed * (1 - stand); hipy = -216 + 5 * math.cos(2 * w) * (1 - stand) + load * 10; hip = np.array([0, hipy])
    def foot(p):
        p = p % 1
        if p < .5: x = stride * (1 - 4 * p); return (x, -16 - 0, 0)
        u = (p - .5) * 2; return (-stride + 2 * stride * smooth(u), -16 - lift * math.sin(math.pi * u), 26 * math.sin(math.pi * u) * (1 if u < .5 else -.6))
    f1, f2 = foot(ph), foot(ph + .5); sw = math.sin(w + math.pi / 2)
    a = lean * D2R; up = np.array([math.sin(a), -math.cos(a)]); fr = np.array([math.cos(a), math.sin(a)]); Sh = hip + fr * -6 + up * 150
    hb = np.array(hand_b, float) if hand_b is not None else Sh + np.array([34 * sw * speed + 14, 142]); hf = np.array(hand_f, float) if hand_f is not None else Sh + np.array([-34 * sw * speed + 14, 142])
    arm(g, Sh + np.array([8, 2]), hb, col, back=True, bend=1)
    leg(g, hip + np.array([5, -2]), (f2[0] + 4, f2[1]), back=True, flat=f2[2]); leg(g, hip, (f1[0], f1[1]), flat=f1[2])
    N, Sh2 = torso(g, hip, lean, col, coat=True); head(g, N, tilt, gaze, blink, mood, wind=wind, hat=True)
    # scarf
    sc = '#e9b45c'; g.b(capsule(N + np.array([-20, 6]), N + np.array([18, 8]), 14, 13), sc, 14, 'knit'); fl = [N + np.array([-18, 10]), N + np.array([-40 - wind * 5, 22 + 5 * math.sin(w)]), N + np.array([-62 - wind * 12, 34 + 9 * math.sin(w - 1)]), N + np.array([-80 - wind * 18, 40 + 14 * math.sin(w - 2)])]
    g.c.drawPath(curve(fl), stroke(g.col(shade(sc, .82)), 17, cap='butt')); g.c.drawPath(curve(fl), stroke(g.col(sc), 9, .6, cap='butt'))
    return arm(g, Sh2, hf, col, bend=1), Sh2

def bust(g, who, t, tilt=0, look=(0, 0), mood=0, blink=0, laugh=0, hands=None, rise=0):
    """Front view from the chest up, for windows. Origin is the chin line; shoulders below."""
    c = g.c; old = who == 'friend'; sk, hr, cl = (SKIN2, HAIR2, TEAL) if old else (SKIN, HAIR, RED); dy = -abs(math.sin(t * 15)) * 5 * laugh
    c.save(); c.translate(0, dy + rise)
    g.b(curve([(-104, 190), (-98, 84), (-66, 46), (-22, 30), (22, 30), (66, 46), (98, 84), (104, 190)], True, .45), cl, 46, 'knit'); g.b(capsule((-26, 32), (26, 32), 13, 13), shade(cl, 1.1), 12, 'knit')
    c.save(); c.rotate(tilt); g.b(capsule((0, -8), (0, 28), 17, 18), shade(sk, .85), 14)
    if old: g.b(union(oval(0, -118, 27, 23), oval(0, -66, 62, 58)), hr, 30, rim=.3)
    else: g.b(union(oval(16, -128, 25, 24), oval(0, -62, 60, 62), capsule((-46, -40), (-44, 4), 14, 10), capsule((46, -40), (44, 4), 14, 10)), hr, 30, rim=.3)
    g.b(oval(-46, -46, 8, 12), sk, 8); g.b(oval(46, -46, 8, 12), sk, 8)
    g.b(curve([(0, -104), (32, -94), (45, -62), (42, -30), (26, -6), (0, 4), (-26, -6), (-42, -30), (-45, -62), (-32, -94)], True), sk, 30)
    if old: g.b(curve([(-48, -66), (-40, -98), (0, -114), (40, -98), (48, -66), (28, -86), (0, -92), (-28, -86)], True), hr, 16, rim=.3)
    else: g.b(curve([(-48, -56), (-44, -98), (0, -118), (44, -98), (48, -56), (36, -80), (8, -92), (-20, -78), (-40, -66)], True), hr, 16, rim=.3)
    lx, ly = look[0] * 5, look[1] * 4
    for sx in (-1, 1):
        x = sx * 18 + lx; y = -48 + ly
        if blink > .5 or laugh > .4 or mood > .95: c.drawPath(curve([(x - 7, y + 2), (x, y - 3), (x + 7, y + 2)]), stroke('#241826', 3))
        elif look[1] > .7: c.drawPath(curve([(x - 7, y), (x, y + 3.5), (x + 7, y)]), stroke('#241826', 3))
        else: c.drawOval(skia.Rect.MakeXYWH(x - 3.6, y - 5, 7.2, 10.5), P('#241826')); c.drawCircle(x + 1.2, y - 2, 1.4, P('#ffffff', .8))
        c.drawPath(curve([(x - 9, y - 17 - mood * 2), (x, y - 21 - mood * 2), (x + 9, y - 17 - mood * 2)]), stroke(shade(hr, .7) if old else hr, 3.4, .9))
        bl = P('#e2564a', .22 + .1 * mood); bl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)); c.drawOval(skia.Rect.MakeXYWH(sx * 27 + lx * .5 - 11, -33, 22, 15), bl)
        if old: c.drawCircle(x, y, 14.5, stroke(GLASS, 2.6)); c.drawCircle(x, y, 13, P('#cfe6ff', .10))
    if old: c.drawLine(lx - 4, -48 + ly, lx + 4, -48 + ly, stroke(GLASS, 2.6)); c.drawPath(curve([(-32, -22), (-28, -14), (-22, -10)]), stroke(shade(sk, .6), 1.8, .5)); c.drawPath(curve([(32, -22), (28, -14), (22, -10)]), stroke(shade(sk, .6), 1.8, .5))
    c.drawPath(curve([(lx * 1.1 - 3, -42), (lx * 1.2 + 3, -33), (lx * 1.1 - 2, -30)]), stroke(shade(sk, .62), 2.4, .7))
    if laugh > .4: mp = curve([(lx - 13, -21), (lx, -18), (lx + 13, -21), (lx + 7, -8), (lx, -6), (lx - 7, -8)], True, .4); c.drawPath(mp, P('#6a2030')); c.save(); c.clipPath(mp); c.drawRect(skia.Rect(lx - 13, -23, lx + 13, -16), P('#fff4ea')); c.restore()
    else: c.drawPath(curve([(lx - 10, -18 - mood * 3), (lx, -16 + mood * 2.4), (lx + 10, -18 - mood * 3)]), stroke('#6a2b2f', 2.8))
    c.restore()
    if hands:
        for (hx, hy), sx in zip(hands, (-1, 1)):
            slv = tube([(sx * 84, 110), (hx + sx * 36, hy + 52), (hx, hy + 16)], [26, 22, 17]); v = nrm(np.array([hx, hy + 16]) - np.array([hx + sx * 36, hy + 52])); n = np.array([-v[1], v[0]]); w = np.array([hx, hy + 16.])
            c.save(); c.clipPath(slv, skia.ClipOp.kDifference, True); c.translate(0, 5); c.drawPath(slv, blur(P(mixc(shade(g.col(cl), .35), '#2c1a44', .4), .5), 9)); c.restore()
            h0, h1 = w + v * 12, w + v * 28; g.b(capsule(h0, h1, 11.5, 12.5), sk, 11); g.b(capsule(h0 + v * 6 - n * sx * 7, h1 + v * 1 - n * sx * 13, 5.5, 4.4), sk, 5); g.b(slv, cl, 20, 'knit'); g.b(capsule(w + v * 9 + n * 12, w + v * 9 - n * 12, 6.5, 6.5), shade(cl, 1.1), 7, 'knit')
    c.restore()
