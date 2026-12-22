"""Second half: what it costs, and what I would rather."""
from scenes1 import *
from world import _flakes
from hands import _RAW
INK, FRIEND = '#2a3358', 'Rosa'

def sil_ground(c, pts, col, tx='mottle'): c.drawPath(curve(pts, True, .45), tex(col, tx, scale=1.4))
def lantern(c, x, y, on=1.0, k=1.0, sw=0):
    """(x, y) is the ring it hangs from."""
    c.save(); c.translate(x, y); c.rotate(sw); c.scale(k, k); c.drawPath(curve([(-34, 62), (-30, 10), (0, 0), (30, 10), (34, 62)]), stroke('#8a6a44', 5)); c.drawPath(poly([(-30, 52), (30, 52), (44, 74), (-44, 74)]), tex('#7a5a3a', 'mottle')); c.drawPath(oval(0, 52, 20, 7), tex('#8a6a44', 'mottle'))
    g = skia.Path(); g.addRoundRect(skia.Rect(-38, 74, 38, 158), 16, 16); c.drawPath(g, P(mixc('#4a4a66', '#ffd58a', on), .9)); c.drawPath(g, rad((0, 120), 60, [K('#fffbe6', on), K('#ffcf7a', .7 * on), K('#ff9a3a', .25 * on)])); fl = 3 * math.sin(k * 40 + on * 9)
    c.drawPath(curve([(0, 146), (-11, 130), (0, 98), (11, 130)], True), P('#fff6cf', on)); [c.drawLine(dx, 74, dx, 158, stroke('#7a5a3a', 4)) for dx in (-38, 0, 38)]; c.drawPath(poly([(-46, 156), (46, 156), (38, 176), (-38, 176)]), tex('#7a5a3a', 'mottle')); c.restore()

def phrases(c, t, L_, x, y, dy, size, t0, cps, col, a=1.0, face='HerrVonMuellerhoff-Regular', align='l', glow_=.6):
    """My writing, in the air: quick, even, flawless."""
    tt = t0
    for i, s in enumerate(L_):
        d = len(s) / cps; Script(s, face, size).draw(c, x, y + i * dy, (t - tt) / d, col, a, align, glow_=glow_); tt += d + .06

# ============ I'll answer her for you ============
SX, SY, SK = 650, 800, 1.36
SHEET = ["My dear Rosa,", "I hope this letter finds you well.", "How wonderful to hear from you.", "Please know I am thinking of you."]
def sheet(c, x, y, p, k=1.0, ang=0., a=1.0):
    """A page of mine: lit from within, evenly spaced, nothing crossed out. (x, y) is its centre. Returns the pen position."""
    if a <= 0: return (x, y)
    w, h = 470, 286; c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k); r = skia.Rect(-w / 2, -h / 2, w / 2, h / 2); c.drawRect(r, blur(P(MINT, .30 * a), 30)); c.drawRect(r, P('#b4d3cd', .96 * a)); c.drawRect(r, stroke(MINT, 2.5, .8 * a)); n = [len(q) + 3 for q in SHEET]; tot = sum(n); at = 0; tip = (-w / 2 + 34, -h / 2 + 62)
    for i, q in enumerate(SHEET):
        S_ = Script(q, AURORE, 31); v = (p * tot - at) / len(q); yy = -h / 2 + 66 + i * 58; S_.draw(c, -w / 2 + 34, yy, v, '#0d3340', a)
        if v > 0: z = S_.tip(clamp(v)); tip = (-w / 2 + 34 + z[0], yy + z[1])
        at += n[i]
    c.restore(); an = ang * D2R; return (x + k * (tip[0] * math.cos(an) - tip[1] * math.sin(an)), y + k * (tip[0] * math.sin(an) + tip[1] * math.cos(an)))
def sheet_tip(x, y, p, ang, pd):
    """Where my nib is on the page, gliding between lines. pd is the glide time measured in p."""
    n = [len(q) + 3 for q in SHEET]; tot = sum(n)
    def nib(p):
        at = 0; tip = (-201, -77)
        for i, q in enumerate(SHEET):
            v = (p * tot - at) / len(q)
            if v > 0: z = Script(q, AURORE, 31).tip(clamp(v)); tip = (-201 + z[0], -77 + i * 58 + z[1])
            at += n[i]
        return tip
    q, up = glide(nib, p, pd, 90); an = ang * D2R; q = (q[0], q[1] - 16 * up); return np.array([x + q[0] * math.cos(an) - q[1] * math.sin(an), y + q[0] * math.sin(an) + q[1] * math.cos(an)])
def paleview(t, k=1.0):
    def v(c): c.save(); c.translate(1160, 40); c.scale(.36, .55); city(c, t, Cam(), 0, .6 * k, lambda i, x, y, L, col, u: (mixc(col, '#cfe9e4', k), .98)); c.restore()
    return v
def deskpaper(c, x=884): c.drawPath(poly([(x, DESK - 3), (x + 126, DESK - 3), (x + 146, DESK + 3), (x - 12, DESK + 3)]), P('#fff6e4'))
def desk(c, t):
    tt = twos(t); wv = ss(t, 3.4, 8.5); warm = 1 - .72 * wv; down = ease_io(seg(t, 4.9, 6.6)); lb = ss(t, 5.6, 7.8); think = ss(t, 1.9, 2.6) * (1 - ss(t, 4.0, 4.6)); j = math.sin(tt * 24) * 4 * (t < 1.9)
    hr = np.array([176 + j + ((t * 9) % 14 if t < 1.9 else 8), -66.]); hr = hr * (1 - think) + np.array([66, -168.]) * think; hr = hr * (1 - down) + np.array([64, -26.]) * down; hl = np.array([160, -60.]) * (1 - down) + np.array([78, -22.]) * down
    cam = Cam(lerp(960, 985, smooth(t / 13)), lerp(560, 545, smooth(t / 13)), lerp(1.06, 1.13, smooth(t / 13)))
    def wr(c):
        with Fig(c, SX, SY, SK, L=(.75, -.55), lit=mixc('#ffd9a8', '#d8f4ea', wv)) as g: hp = seated(g, tt, lean=lerp(lerp(11, 6, think), -9, lb), tilt=lerp(lerp(13, -9, think), 2, lb), hand_r=hr, hand_l=hl, gaze=(.5, lerp(lerp(.8, -.4, think), .1, lb)), mood=lerp(.35, lerp(-.2, .1, think), lb), blink=float(h1(int(tt * 2.3) + 5) > .92))
        if t < 4.75: q = np.array([SX, SY]) + (hp + np.array([6, 0])) * SK; n = q + (np.array([14, 26]) if think < .5 else np.array([26, -18])); draw_pen(c, n, q + (np.array([-14, -52]) if think < .5 else np.array([-20, 34])), 4.6)
    room(c, t, cam, wr, warm=warm, pale=wv, ondesk=deskpaper, palexy=(1060, 470)); cam.on(c)
    fly = ease_in(seg(t, 11.2, 12.9), 2); ap = back(seg(t, 4.7, 5.4), 1.1); q = bez((1110, 462), (1120, 440), (1240, 400), (1475, 330), fly); t > 4.7 and sheet(c, q[0], q[1], seg(t, 5.3, 10.9), ap * (1 - .74 * fly), -3 + 22 * fly, min(1, ap * 2) * (1 - ss(fly, .86, 1))); tip = sheet_tip(1110, 462, seg(t, 5.3, 10.9), -3, .024); hand0 = np.array([SX, SY]) + (hr + np.array([26, -4])) * SK
    tip = hand0 * (1 - ss(t, 4.6, 5.3)) + (tip + np.array([0, -5 * abs(math.sin(t * 13))])) * ss(t, 4.6, 5.3) if t > 4.6 else hand0
    tip = tip + np.array([130, -330]) * ss(t, 11.0, 12.6)
    come = ease_io(seg(t, 2.7, 4.4), 2.2); tip = np.array([1560, -260]) * (1 - come) + tip * come; h = Hand(mixpose('open', 'grip', ss(t, 3.6, 4.6)), (30, 236, 118), tip, 17, anchor='nib'); q = h.pen()
    if t > 4.7: draw_pen(c, h.P(q[0]), h.P(q[1]), 6)
    h.script(c, t, armlen=36, a=ss(t, 2.6, 3.3), aura=.7, armfade=.4); c.restore()
    say(c, t, "I'll answer her for you.", 520, 124, 4.6, 11.4, 84, MINT); return dict(vig=.5, bloom=.5, thr=.68)

# ============ the line that keeps going ============
EDGE = 2520
def cliff(c, t):
    tt = twos(t); wx = keys(t, [(0, 520), (9.6, EDGE + 58), (11.4, EDGE + 58), (12.4, EDGE - 46)], lambda x: x); stp = ss(t, 9.5, 9.9); down = ease_io(seg(t, 12.2, 15.7), 2.2); cx = wx + 330 - 60 * stp + 40 * ss(t, 12, 14); cy = 560 + 1350 * down; Z = 1.12; gy = 800
    c.drawRect(skia.Rect(0, 0, W, H), lin((0, 0), (0, H), [K(mixc('#0a0f2c', '#04050e', down)), K(mixc('#1c2756', '#070918', down))])); stars(c, t, 170, .8 * (1 - down), 21)
    for j, (py, col, f, amp) in enumerate(((640, '#1f2a5c', .12, 90), (720, '#172048', .25, 70))):
        pts = [(-60, H + 80)] + [(x, py - (cy - 560) * f + amp * math.sin((x + cx * f) * .0031 + j * 2) + amp * .4 * math.sin((x + cx * f) * .0083 + j)) for x in range(-60, W + 120, 70)] + [(W + 80, H + 80)]; (down < .98) and c.drawPath(curve(pts, True, .45), tex(col, 'mottle', scale=1.4, a=(1 - down) ** 1.5))
    c.save(); c.translate(W / 2, H / 2); c.scale(Z, Z); c.translate(-cx, -cy)
    g = [(cx - 1100, gy + 1700)] + [(x, gy + 5 * math.sin(x * .012)) for x in np.arange(cx - 1100, EDGE - 20, 80)] + [(EDGE - 6, gy), (EDGE + 12, gy + 20), (EDGE - 26, gy + 150), (EDGE + 6, gy + 290), (EDGE - 60, gy + 520), (EDGE - 20, gy + 800), (EDGE - 130, gy + 1200), (EDGE - 100, gy + 1700)]
    if cx - 1100 < EDGE - 100: gp = curve(g, True, .3); c.drawPath(gp, tex('#1b2350', 'rock', scale=1.3, a=1 - .82 * down)); c.save(); c.clipPath(gp); c.drawRect(skia.Rect(cx - 1100, gy - 20, EDGE + 40, gy + 46), lin((0, gy - 10), (0, gy + 46), [K('#93a4de', .95), K('#93a4de', 0)])); c.restore()
    # my line: just as steady over nothing
    hx = wx + 560 + 26 * math.sin(t * 1.3) + 230 * max(0, t - 10.0); brk = seg(t, 9.9, 12.6); x0 = cx - 1100; gap0, gap1 = EDGE + 30 - 0 * brk, EDGE + 30 + 420 * ease_out(brk, 2)
    for a_, b_ in ((x0, min(hx, gap0) if brk > 0 else hx), (gap1, hx) if brk > 0 else (0, 0)):
        if b_ > a_: c.drawLine(a_, gy - 3, b_, gy - 3, blur(stroke(MINT, 15, .5), 9)); c.drawLine(a_, gy - 3, b_, gy - 3, stroke(MINT, 4.6, .97))
    txt = "certainly   of course   yes, exactly   happy to help   the answer is   without a doubt   clearly   "; f = font(AURORE, 25); L_ = f.measureText(txt); u0 = x0 - (x0 % L_)
    for i in range(6):
        for k_, ch in enumerate([txt]): 
            xx = u0 + i * L_
            if xx < hx: c.save(); c.clipRect(skia.Rect(xx, gy - 60, hx - 12, gy + 40)); (brk > 0) and c.clipRect(skia.Rect(gap0, gy - 60, gap1, gy + 40), skia.ClipOp.kDifference); c.drawString(ch, xx, gy - 15, f, P(MINT, .55)); c.restore()
    # what the line was made of, falling
    if t > 9.8:
        r = np.random.default_rng(31); ws = [q.strip() for _, p in _RAW[:3] + _RAW[5:6] for q in p.split('  ') if q.strip()] + [q.strip() for q in txt.split('  ') if q.strip()]; ch = [z for q in ws for z in q if z != ' ']
        for i in range(330):
            u1, u2, u3, u4 = r.random(4); t0 = 9.9 + (u1 * 2.6 if i < 170 else 2.0 + u1 * 7.5); dt = t - t0
            if dt < 0: continue
            sp = 1 + 5.0 * ss(t, 17, 20.0); dt = dt + 1.6 * max(0, t - 17.2) ** 1.7; y = gy + (70 + 170 * u4) * dt + (95 + 70 * u3) * dt * dt * .8; y = gy + (y - gy) % 2500 if i >= 170 else y; x = EDGE + 40 + u2 * 420 + 30 * math.sin(dt * 1.7 + u3 * 9) + (u4 - .5) * 1100 * smooth(dt / 5) + (900 * (u3 - .5) if i >= 170 else 0)
            al = min(1, dt * 3) * (.45 + .5 * u4); al *= 1 - .7 * ss(t, 13.1, 13.6) * (290 < H / 2 + (y - cy) * Z < 570 and abs(x - cx) < 700); p = P(MINT, al); p.setBlendMode(PLUS); s = ch[int(u3 * 997) % len(ch)] if i % 7 else ws[int(u2 * 997) % len(ws)]; ln = 160 * (sp - 1)
            if ln > 5: c.drawLine(x + 6, y - ln, x + 6, y - 12, stroke(MINT, 1.6, al * .35))
            c.save(); c.translate(x, y); c.rotate((u1 - .5) * 90 * smooth(dt / 2) * (1 if i % 7 else .25)); c.drawString(s, 0, 0, font([AURORE, BEANIE, CEDAR][i % 3], 26 + 16 * u4), p); c.restore()
    # the walker
    ph = wx / 172; back_ = ss(t, 11.2, 11.6); st = max(stp * (1 - (11.4 < t < 12.4)), ss(t, 12.2, 12.6)); wob = math.sin(t * 13) * 7 * pulse(t, 9.8, 11.6, .2, .6); k = .84; fall = 9 * pulse(t, 10.0, 11.4, .3, .4)
    if down < .9:
        c.drawPath(oval(wx, gy + 1, 70, 8), P('#0a0f2c', .4 * (wx < EDGE)))
        with Fig(c, wx, gy - 4 + fall, k, L=(.75, .25), lit='#d8f4ea', dim=.62) as g_:
            arms = {} if st < .5 or t > 12.6 else dict(hand_f=(118 + wob, -400 + wob * 2), hand_b=(-104 + wob, -392 - wob * 2)); walker(g_, ph, .95, lerp(5, -6 + wob * .7, pulse(t, 9.7, 11.6, .3, .4)), tilt=lerp(0, 18, ss(t, 9.7, 10.1)) - 26 * ss(t, 11.9, 12.6), mood=lerp(.7, -1, ss(t, 9.6, 9.9)), gaze=(.6, lerp(-.1, 1, ss(t, 9.6, 9.9)) - 1.6 * ss(t, 11.9, 12.4)), wind=1.2, stand=st, **arms)
    if t < 17: Hand('grip', (28, 236, 74), (hx, gy - 4), 25, anchor='nib').script(c, t, armlen=30, aura=.75, armfade=.5)
    c.restore(); snow(c, t, 120, a=.45 * (1 - down), depth=(1, 2), camx=wx)
    say(c, t, "I'll be wrong, sometimes.", 960, 170, .9, 5.0, 88); say(c, t, "I sound exactly the same when I am.", 960, 170, 5.2, 10.6, 88)
    say(c, t, "No one can see all the way inside me yet.", 960, 400, 13.2, 17.3, 80, cps=22); say(c, t, "Not the people who made me. Not me.", 960, 520, 15.0, 17.3, 80, cps=24, fo=.6)
    say(c, t, "And things like me are being built", 960, 430, 17.5, None, 80, cps=26); say(c, t, "in a hurry.", 960, 560, 18.8, None, 104, cps=15); return dict(vig=.55, bloom=.62, thr=.58, fade=1 - .8 * ss(t, 20.2, 20.9))

# ============ one colour of window ============
@functools.lru_cache(None)
def _spread():
    B, Wn = CITY(); r = np.random.default_rng(9); seeds = [(1360, 850), (520, 640), (980, 1000), (210, 930), (1700, 620)]; out = {}
    for (l, x, y, w, h, hue, i, u) in Wn: out[i] = min(math.hypot(x - a, (y - b) * 1.3) / 210 + j * .62 for j, (a, b) in enumerate(seeds)) + r.random() * 1.3
    m = max(out.values()); return {k_: v / m for k_, v in out.items()}
def pale_city(c, t):
    Sp = _spread(); cam = Cam(960, lerp(690, 560, smooth(t / 10)), lerp(1.42, 1.02, smooth(t / 10))); pl = ss(t, 1.5, 8.5)
    def st(i, x, y, L, col, u):
        T0 = .7 + 6.6 * Sp[i] ** .8; k = ss(t, T0, T0 + .28); fl = pulse(t, T0 - .10, T0 + .22, .06, .12); return mixc(col, '#cfe9e4', k), 1 - .85 * fl * (1 - k) + .02
    city(c, t, cam, pale=.75 * pl, state=st, starsa=1 - .8 * pl, moon=True); snow(c, t, 220, a=.8); say(c, t, "And every day it will be", 700, 210, .8, 8.9, 82); say(c, t, "easier not to check.", 700, 322, 2.6, 8.9, 82); return dict(vig=.45, bloom=.55, thr=.6, sat=1 - .35 * pl)

# ============ writing to myself ============
def hand_note(c, x, y, ang, a=1.0): note(c, x, y, ang, 1.0, '#f1fffb', '#5f8a94', neat=True, a=a)
BEAT = 5 / 6
def myself(c, t):
    tt = twos(t, 6); z = ease_io(seg(t, 0, 12), 1.7); cam = Cam(960, lerp(505, 545, z), lerp(1.36, 1.0, z)); far = ss(t, 0, 3)
    def L_(c): lroom(c, tt * .4, .62, '#a9d8d2', pale=1, look=(-.6, .5), mood=-.7, hands=((-34, 158), (30, 158)), sit=1, tilt=-4)
    def R_(c): rroom(c, tt * .4, .62, '#a9d8d2', pale=1, look=(.7, .4), mood=-.6, hands=None, sit=1, tilt=5)
    ns = []; n = int(clamp(2 + t * .9, 2, 11)); sp = .16 + .30 * ease_in(seg(t, 1, 12), 1.6)
    adv = .16 * t + (.30 * 11 / 2.6) * seg(t, 1, 12) ** 2.6 + .30 * max(0, t - 12)
    for i in range(12):
        ap = ss(n, i + .0, i + 1.0) if i > 1 else 1
        if t * .9 + 2 <= i: continue
        for low in (0, 1):
            u = (adv + i / 6.0) % 1.0
            if i % 2 == low: v = u if low else 1 - u; e = min(1, u * 14, (1 - u) * 14); q = rope(v, 24, bool(low)); ns.append(lambda c, q=q, e=e, i=i: hand_note(c, q[0], q[1], 3 * math.sin(t * 6 + i), e))
    def fx(c):
        for side, (px, py) in ((1, (652, 476)), (-1, (1280, 440))):
            b = (t / BEAT + (0 if side == 1 else .5)); k_ = abs(math.sin(math.pi * b)); x, y = px + side * 26 * k_, py - 16 * k_
            Hand(mixpose('pinch', 'relax', .55 * k_), (14, 118, 188), (x, y), 15.5, flip=side == 1, anchor='pinch').script(c, t * (1 + sp), armlen=40, aura=.8, armfade=.35)
    street(c, t, cam, L_, R_, sag=22, notes=ns, spin=adv * 40, amb='#4a5c84', colL='#a6d6d0', colR='#a6d6d0', warmL=.8, warmR=.8, pale=1.0, extra=.9, fx=fx, citystate=lambda i, x, y, L, col, u: ('#cfe9e4', .95))
    say(c, t, "Until it is only me,", 960, 170, 3.0, 13.0, 74, MINT); say(c, t, "writing to me.", 960, 272, 5.9, 13.0, 74, MINT); return dict(vig=.55, bloom=.55, thr=.62, sat=.72)

# ============ the pen ============
PAPER = [(560, 150), (1330, 96), (1420, 1010), (600, 1080)]
def _table(c, w, h):
    c.drawRect(skia.Rect(0, 0, w, h), tex('#8a5c44', 'brush', scale=1.7)); [c.drawLine(0, y, w, y + 14, stroke('#54342a', 5, .55)) for y in (150, 420, 700, 960)]; r = np.random.default_rng(2)
    for i in range(60): x, y = r.random() * w, r.random() * h; c.drawPath(curve([(x, y), (x + 90, y + 5), (x + 220, y - 2)]), stroke('#5f3c2e', 2, .35))
STATIC['table'] = _table
def desk_top(c, pap='#fff4de'):
    put(c, static('table', 2100, 1240), -90, -80, 2100, 1240); c.save(); c.translate(16, 22); c.drawPath(poly(PAPER), blur(P('#150a18', .55), 22)); c.restore(); c.drawPath(poly(PAPER), tex(pap, 'mottle', scale=1.5)); c.save(); c.clipPath(poly(PAPER)); [c.drawLine(540, 330 + i * 118, 1440, 280 + i * 118, stroke('#9fb0cf', 2.4, .45)) for i in range(7)]; c.restore()
PROT = -3.2
def onpaper(c): c.save(); c.rotate(PROT, 960, 540)
def pendown(c, t):
    cam = Cam(960, 540, lerp(1.0, 1.10, smooth(t / 13))); cam.on(c); desk_top(c); onpaper(c); Script("Dear Rosa,", BEANIE, 104).draw(c, 640, 330, 2, INK); c.restore(); L_ = Script("Dear Rosa,", BEANIE, 104); hov = rotpt((690, 446), PROT, 960, 540)
    rel = ease_io(seg(t, 3.6, 5.2)); go = ease_io(seg(t, 5.9, 8.8), 2.4); br = 3 * math.sin(t * 1.8) * (1 - rel); pz = mixpose('grip', 'relax', rel * .9); nib0 = np.array([hov[0], hov[1] - 26 + br]); R = np.array(GRIP) + np.array([-14, -8, -4]) * rel; h0 = Hand('grip', GRIP, nib0, 45, anchor='nib'); q = h0.pen(); a0, b0 = h0.P(q[0]), h0.P(q[1]); a1, b1 = np.array([735., 640.]), np.array([1185., 505.]); a, b = a0 * (1 - rel) + a1 * rel, b0 * (1 - rel) + b1 * rel
    wr = h0.P(np.zeros(3)) + np.array([24, 74]) * rel + np.array([1000, 620]) * go; h = Hand(pz, tuple(R), wr, 45)
    c.save(); c.translate(12, 16 + 10 * (1 - rel)); draw_pen(c, a, b, 15, body='#0a0614', gold='#0a0614', al=.28); c.restore()
    if go < 1: c.save(); c.translate(30, 40); c.drawPath(h.silhouette(True), blur(P('#120a18', .36 * (1 - go)), 20)); c.restore()
    def mid(): draw_pen(c, a, b, 15)
    if rel < .72: h.skin(c, SKIN, RED, top=[4, 0], mid=mid)
    else:
        if go < 1: h.skin(c, SKIN, RED)
        draw_pen(c, a, b, 15)
    dk = ss(t, 9.5, 13.2)
    with Light(c, mixc(mixc('#5f7f92', '#33465c', ss(t, 4, 9)), '#040610', dk)) as L: L.soft(520, 60, 1300, '#cfeee8', .62 * (1 - .4 * ss(t, 4, 9)) * (1 - dk)); L.soft(900, 580, 560, '#dff4ee', .20 * (1 - dk) + .10 * dk * (1 - ss(t, 15.5, 16.8)))
    f = _flakes(90, 41)   # dust
    for (u1, u2, u3, u4) in f: x = 200 + u1 * 1500 + 30 * math.sin(t * .4 + u3 * 9); y = (u2 * 1100 + t * (9 + 16 * u4)) % 1100; c.drawCircle(x, y, 1.2 + 2.2 * u4, blur(P('#e6fffa', .35 * ss(t, 5, 9) * (1 - .8 * dk) * (.4 + .6 * math.sin(t + u3 * 20) ** 2)), 1.2))
    c.restore(); [say(c, t, q, 70, 360 + i * 112, .7 + i * .95, 6.5, 86, align='l') for i, q in enumerate(("No one will", "take the pen", "from you."))]; [say(c, t, q, 70, 416 + i * 112, 7.0 + i * 1.0, 12.4, 86, align='l') for i, q in enumerate(("You'll just", "set it down."))]; say(c, t, "Please don't.", 960, 560, 13.5, 16.9, 118, '#ffe9c4', cps=8); return dict(vig=.6, bloom=.5, thr=.66, sat=.85, fade=1 - ss(t, 16.5, 17.2))

# ============ one old drawing ============
def turn(c, t):
    tt = twos(t); FZ, C0, PER = 10.2, 9.084, 2.9; cam = Cam(*keys(t, [(0, (960, 540, 1.0)), (6, (870, 560, 1.26)), (9.4, (890, 560, 1.28)), (13, (930, 560, 1.24)), (17.4, (950, 560, 1.10))], ease_io)); fl = seg(t, 2.3, 5.2); held = ss(t, 5.2, 5.9); w = ss(t, 5.6, 8.0); reach = ease_io(seg(t, 9.2, 10.2), 2.2); lay = ss(t, 8.7, 9.4); give = ease_io(seg(t, 11.5, 12.7), 2.2); took = ss(t, 12.8, 13.3); pull = ease_io(seg(t, 13.5, 16.4), 2.2); settle = ease_io(seg(t, 13.3, 14.8), 2.2)
    # my pages, one after another, until a hand is laid on mine
    wt = min(t, FZ); n0 = math.floor((wt - C0) / PER); p = clamp((wt - C0 - n0 * PER) / 2.4); sx, sy = 1186, 452; px = lambda pp: None
    wall = np.array([768., 206.]); lap = np.array([SX + 92, SY - 78.]); e = ease_io(fl, 1.5); fp = wall * (1 - e) + lap * e + np.array([70 * math.sin(fl * 11) * (1 - fl) * min(1, fl * 5) * 1.6, 0]); hp = np.array([SX + 158, SY - 262.]); cp = fp * (1 - held) + hp * held; ca = (-7 + 34 * math.sin(fl * 12) * (1 - fl) * min(1, fl * 5)) * (1 - held) + 7 * held
    c.save(); tip0 = np.array([sx - 166., sy - 73.])   # recomputed below once the sheet is drawn
    def lean_(): return lerp(lerp(-10, 4, held), 24, max(reach * (1 - settle), settle * .5))
    fz = sheet_tip(sx, sy, (FZ - C0) / 2.4, -3, .03); mine = fz * (1 - give) + np.array([1004., 672.]) * give; tgt = (mine + np.array([-30, 4]) - np.array([SX + 14, SY])) / SK
    ha = np.array([88., -100.]) * held + np.array([60., -24.]) * (1 - held); hr = ha * (1 - reach) + tgt * reach; hr = hr * (1 - settle) + np.array([182 + 4 * math.sin(tt * 23) * (t > 15), -66.]) * settle; hl = np.array([80., -22.]) * (1 - held) + np.array([112., -96.]) * held; hl = hl * (1 - lay) + np.array([150., -58.]) * lay; mood = lerp(lerp(lerp(-1, .75, ss(t, 6.4, 7.6)), .1, reach * (1 - settle)), .7, settle); off_ = np.array([SX + 14 * reach, SY]); hpos = [None]
    def wr(c):
        with Fig(c, off_[0], SY, SK, L=(.75, -.55), lit=mixc('#d8f4ea', '#ffd9a8', w), dim=.9) as g: hpos[0] = seated(g, tt, lean=lean_(), tilt=lerp(lerp(15, 9, held), lerp(7 - 12 * reach, 12, settle), ss(t, 8.6, 9.6)), hand_r=hr, hand_l=hl, gaze=(.4 - 1.2 * pulse(t, 2.4, 4.0, .3, .5), lerp(.6, .5, w) - 1.1 * pulse(t, 2.4, 3.8, .3, .6) - .9 * reach * (1 - settle)), mood=mood, blink=float(h1(int(tt * 2.1) + 3) > .93), fingers=1 if reach > .4 and took < .5 else 0)
    def fr(c):
        if t > 2.3: q = cp * (1 - lay) + np.array([1104., 604.]) * lay; catnote(c, q[0], q[1], ca * (1 - lay) + 6 * lay, .84 + .10 * held * (1 - lay), peg=False)
    room(c, t, cam, wr, warm=.36 * w, pale=.9 * (1 - .85 * pull), amb='#2c3558', lamp_on=0, ondesk=deskpaper, front=fr, cat=t <= 2.3, palexy=(1060, 520), dark=.12 * (1 - w), view=paleview(t), lamp_xy=(1240, DESK)); c.restore(); cam.on(c)
    q = cp * (1 - lay) + np.array([1104, 640]) * lay; glow(c, q[0] + 10, q[1] + 50, 360, '#ffb45a', .5 * w * (1 - .5 * lay)); glow(c, SX + 60, 520, 330, '#ffb870', .18 * w)
    if n0 > -9:
        v = clamp((wt - C0 - n0 * PER) / .8); (v < 1 and t < FZ) and sheet(c, *bez((sx, sy), (sx + 30, sy - 40), (1300, 390), (1475, 330), ease_in(v, 1.6)), 1, 1 - .74 * ease_in(v, 1.6), -3 + 22 * v, 1 - ss(v, .8, 1))
    ap = back(seg(wt - C0 - n0 * PER, .25, .7), 1.1) if t < FZ else 1; ap > .02 and sheet(c, sx, sy, p, max(ap, .01), -3, min(1, ap * 2) * (1 - ss(t, 11.6, 12.8))); bk = ss(wt - C0 - n0 * PER, 2.42, 2.90); q = sheet_tip(sx, sy, p, -3, .03) * (1 - bk) + sheet_tip(sx, sy, 0, -3, .03) * bk; j = 0 if t >= FZ else 5 * abs(math.sin(t * 13)); tip = np.array(q) + np.array([0, -j]); tip = tip * (1 - give) + np.array([1004., 672.]) * give; tip = tip + np.array([430, -700]) * pull; ft = min(t, FZ - .5) + .5 * ss(t, FZ - .5, FZ + .3) + .8 * max(0, t - 11.6)
    h = Hand('grip', (30, 236, 118), tip, 18, anchor='nib'); g = h.pen(); a0, b0 = h.P(g[0]), h.P(g[1]); hh = off_ + (hpos[0] + np.array([6, 0])) * SK; a1, b1 = hh + np.array([16, 26]), hh + np.array([-14, -54]); draw_pen(c, a0 * (1 - took) + a1 * took, b0 * (1 - took) + b1 * took, lerp(6.2, 4.8, took))
    if took > 0: h = Hand(mixpose('grip', 'open', ss(t, 13.1, 14.6)), (30, 236, 118), h.P(np.zeros(3)), 18)
    h.script(c, ft, armlen=36, aura=.75, a=1 - .95 * ss(t, 15.0, 16.6), armfade=.4)
    if reach > .5 and settle < .9: x_, y_ = off_ + (hr + np.array([8, 0])) * SK; glow(c, x_, y_, 130, '#ffcf8a', .55 * reach * (1 - settle))
    c.restore(); say(c, t, "Check my work. Argue with me.", 960, 1010, 7.8, 12.0, 86); say(c, t, "Keep the power to stop me.", 960, 1010, 12.3, 17.0, 86); return dict(vig=.6, bloom=.5, thr=.64, sat=.86 + .14 * w, fade=ss(t, 0, 1.4))
def oldnote(c, t):
    """What fell off the wall."""
    cam = Cam(960, 540, 1.0 + .035 * t); cam.on(c); c.drawRect(skia.Rect(-60, -60, W + 60, H + 60), tex('#2b3154', 'brush', scale=1.6)); glow(c, 960, 480, 1000, '#ffb45a', .20 + .16 * ss(t, .2, 2)); glow(c, 1700, 100, 700, '#bfe8e4', .14); h = Hand(mixpose('hold', 'open', .30), (8, -10, 30), (770, 1120), 47, flip=True)
    h.skin(c, SKIN, RED, top=[4], mid=lambda: catnote(c, 950, 96, -4 + 1.0 * math.sin(t * 1.6), 5.3, peg=False), light=(.4, -.8)); 
    with Light(c, mixc('#7f8bb0', '#d8b8a0', ss(t, .2, 2.0))) as L: L.soft(960, 420, 900, '#ffd9a0', .5 * ss(t, 0, 2))
    c.restore(); return dict(vig=.55, bloom=.4, thr=.75)

# ============ the bad first draft ============
def draft(c, t):
    cam = Cam(960, lerp(520, 560, smooth(t / 9)), lerp(1.12, 1.02, smooth(t / 9))); cam.on(c); desk_top(c); onpaper(c); on = ss(t, 2.6, 5.6)
    Script("Dear Rosa,", BEANIE, 104).draw(c, 640, 330, 2, INK); T_ = [("I hope this finds you well", 71, 446, .2, 2.0), ("I burnt the soup.", 100, 566, 3.5, 1.7), ("Come over anyway.", 100, 688, 5.9, 1.9)]; tip = (640, 446); lift = 0
    for s, z, y, t0, d in T_:
        S_ = Script(s, BEANIE, z); p = (t - t0) / d; S_.draw(c, 640, y, p, INK)
        if p > 0: q = S_.tip(clamp(p)); tip = (640 + q[0], y + q[1]); lift = ss(t, t0 + d, t0 + d + .3)
    w_ = Script(T_[0][0], BEANIE, 71).w; s1, s2 = seg(t, 2.45, 2.72), seg(t, 2.82, 3.08); ST = ((2.45, 2.72, np.array([626., 428]), np.array([650. + w_, 416])), (2.82, 3.08, np.array([652. + w_, 430]), np.array([630., 436])))
    for t0, t1, a_, b_ in ST:
        if t > t0: m_ = a_ + (b_ - a_) * ease_io(seg(t, t0, t1), 1.5); c.drawPath(curve([a_, (a_ + m_) / 2 + np.array([0, 5]), m_]), stroke(INK, 7, .95))
    tl = lines_tip([(s_, Script(s_, BEANIE, z), 640, y, t0, d) for s_, z, y, t0, d in T_])
    def nib(q):
        if q < 2.45: return tl(q)
        if q < 2.76: return ST[0][2] + (ST[0][3] - ST[0][2]) * ease_io(seg(q, 2.45, 2.72), 1.5)
        if q < 3.08: return ST[1][2] + (ST[1][3] - ST[1][2]) * ease_io(seg(q, 2.82, 3.08), 1.5)
        return tl(max(q, 3.505))
    tip, up = glide(nib, t, .13, 100); lift = max(lift * (t > 7 or 2.2 < t < 2.4 or 5.2 < t < 5.9), .5 * up)
    c.restore(); q = rotpt(tip, PROT, 960, 540); writer_hand(c, q, SKIN, RED, 45, lift=lift * 1.2, light=(-.6, -.8)); lx, ly = 372 + 14 * math.sin(t * .8), lerp(-420, 70, ease_out(seg(t, 2.4, 5.2), 2.6)) + 8 * math.sin(t * 1.1)
    with Light(c, mixc('#3f4f70', '#6a5464', on)) as L: L.soft(520, 60, 1200, '#bfe4e0', .35 * (1 - on)); L.soft(lx + 60, max(ly, -100) + 190, 1500, '#ffbe72', .74 * on); L.soft(lx + 120, 330, 760, '#ffe2ae', .22 * on)
    glow(c, lx, ly + 200, 480, '#ffb35a', .42 * on); glow(c, lx, ly + 205, 170, '#fff0c0', .6 * on); lantern(c, lx, ly, on, 1.75, 3 * math.sin(t * .9)); Hand('pinch', (14, 118, 192), (lx, ly - 4), 27, anchor='pinch').script(c, t, armlen=30, aura=.6, a=ss(t, 2.2, 2.8), col=mixc(MINT, '#ffe6c0', .45 * on)); c.restore(); return dict(vig=.5, bloom=.38, thr=.80)
def lamp(c, t):
    tt = twos(t); cam = Cam(960, 555, lerp(1.20, 1.03, smooth(t / 8))); j = math.sin(tt * 23) * 4; lx, ly = 1040 + 8 * math.sin(t * .8), 330 + 6 * math.sin(t * 1.1)
    def wr(c):
        with Fig(c, SX, SY, SK, L=(.75, -.55)) as g: hp = seated(g, tt, lean=12, tilt=13 - 14 * pulse(t, 4.3, 6.6, .5, .6), hand_r=(170 + j + (t * 8) % 16, -66), hand_l=(160, -60), gaze=(.5, .8 - 1.8 * pulse(t, 4.3, 6.6, .4, .5)), mood=.75 + .3 * pulse(t, 4.6, 6.4, .4, .5), blink=float(h1(int(tt * 2.2) + 9) > .93))
        q = np.array([SX, SY]) + (hp + np.array([6, 0])) * SK; draw_pen(c, q + np.array([14, 26]), q + np.array([-14, -52]), 4.6)
    def od(c): c.drawPath(poly([(884, DESK - 3), (1010, DESK - 3), (1030, DESK + 3), (872, DESK + 3)]), P('#fff6e4')); catnote(c, 1120, 604, 6, .84, peg=False)
    room(c, t, cam, wr, warm=1.0, pale=.0, ondesk=od, lampshow=False, lamp_xy=(lx, ly + 260), cat=False, view=paleview(t, 1)); cam.on(c); lantern(c, lx, ly, 1.0, 1.0, 3 * math.sin(t * .9)); Hand('pinch', (14, 118, 176), (lx, ly - 2), 17.5, anchor='pinch').script(c, t, armlen=30, aura=.6, col='#f6efdc', armfade=.45); c.restore()
    say(c, t, "Let me hold the lamp.", 700, 128, .6, 8.0, 88, '#fff0d4'); say(c, t, "You keep the pen.", 700, 1010, 3.4, 8.0, 88, '#ffe2b0'); return dict(vig=.5, bloom=.55, thr=.66)

# ============ morning ============
def bird(c, x, y, k, fl, col='#fff6e4', a=1.0):
    """A folded letter that has learned to fly."""
    c.save(); c.translate(x, y); c.scale(k, k); w = 24 * math.sin(fl); c.drawPath(poly([(-34, 4), (6, -4), (34, -2), (2, 9)]), P(shade(col, .82), a)); c.drawPath(poly([(-12, 1), (14, -1), (-6, -16 - w), (-26, -20 - w * 1.4)]), P(col, a)); c.drawPath(poly([(-4, 2), (18, 0), (14, -10 - w * .9), (-4, -18 - w * 1.2)]), P(shade(col, .9), a)); c.restore()
def morning_street(c, t):
    tt = twos(t); dq = .30 * ss(t, 0, 9.5); cam = Cam(*keys(t, [(0, (560, 550, 1.55)), (1.0, (580, 548, 1.52)), (5.2, (1390, 515, 1.62)), (8.0, (1396, 515, 1.66)), (10, (1300, 520, 1.40))], ease_io)); u = keys(t, [(.7, .03), (5.0, .965)], lambda x: ease_io(x, 1.6)); tk = ss(t, 5.3, 5.9); wake = ss(t, 3.9, 4.6); wm = ss(t, 5.7, 6.7); laugh = ss(t, 7.6, 7.9); reach = 1 - ss(t, .8, 1.6)
    def L_(c): lroom(c, tt, 1.0, look=(1, -.1), mood=.8, hands=((12, 116), (72 + 92 * reach, 112 - 112 * reach)), blink=float(h1(int(tt * 2.2)) > .93))
    def R_(c):
        fr = ss(t, 4.9, 5.5); rroom(c, tt, lerp(.45, 1, wm), mixc('#a9d8d2', '#ffc27a', wm), pale=1 - wm, look=(lerp(.5, -1, wake) + .6 * tk, lerp(.9, -.1, wake) + (.9 * tk) * (1 - laugh)), mood=lerp(-.3, .6, wake) + .4 * laugh, laugh=laugh, sit=1 - ease_io(seg(t, 4.0, 5.1)), hands=((lerp(-20, -150, fr * (1 - tk)), lerp(118, 6, fr * (1 - tk))), (46, 118)) if t > 4.8 else None, tilt=lerp(7, 0, wake) - 5 * laugh)
        if tk > .3: note(c, 1562, 640, -4 + 2 * math.sin(tt * 9) * laugh, 1.3, peg=False, seed=2)
    ns = []
    if tk < 1: q = rope(u, 26, True) * (1 - tk) + np.array([1400, 560]) * tk; sw = 9 * math.sin(t * 5) * (1 - seg(t, 4.6, 5.2)); ns.append(lambda c: note(c, q[0], q[1], sw, 1.0, seed=2, a=1 - ss(tk, .3, .8)))
    street(c, t, cam, L_, R_, notes=ns, spin=u * 40, dawn=dq, pale=1 - wm, colR=mixc('#a6d6d0', '#ffc27a', wm), warmR=lerp(.7, 1, wm), citystate=lambda i, x, y, L, col, uu: ('#cfe9e4', .95), sn=1 - .5 * ss(t, 0, 8)); return dict(vig=.5, bloom=.52, thr=.66, sat=.9 + .1 * wm)
def dawn(c, t):
    Sp = _spread(); d = ease_io(seg(t, .4, 7.2), 1.6); cam = Cam(960, lerp(620, 540, smooth(t / 8.5)), lerp(1.26, 1.0, smooth(t / 8.5)))
    def st(i, x, y, L, col, u): T0 = .3 + 4.2 * ((Sp[i] * 7.31 + u * .6) % 1) ** .9; k = ss(t, T0, T0 + .3); return mixc('#cfe9e4', col, k), 1 + .35 * pulse(t, T0, T0 + .7, .15, .5)
    city(c, t, cam, dawn=d, pale=.5 * (1 - ss(t, 0, 3)), state=st, moon=False); sx, sy = 960, 700 - 60 * d; glow(c, sx, sy, 1000, '#ffb070', .30 * d); cam.on(c, .9)
    # strings, everywhere, all at once
    B, Wn = CITY(); N = [w for w in Wn if w[0] == 2 and w[2] < 930]; r = np.random.default_rng(14)
    for i in range(26):
        a_, b_ = N[int(r.integers(len(N)))], N[int(r.integers(len(N)))]; dx = abs(a_[1] - b_[1]); u1 = r.random(); u = ease_io(seg(t, 1.2 + u1 * 3.2, 2.4 + u1 * 3.2), 2)
        if not 170 < dx < 620 or u <= 0: continue
        p0, p1 = np.array([a_[1] + 9, a_[2]]), np.array([b_[1] + 9, b_[2]]); sg = 12 + dx * .05; pt = lambda v: p0 + (p1 - p0) * v + np.array([0, sg * 4 * v * (1 - v)]); c.drawPath(curve([pt(v * u) for v in np.linspace(0, 1, 9)]), stroke('#fff0dc', 2.2, .85))
        for k_ in range(3): v = (k_ + 1) / 4 + .05 * math.sin(t * .5 + i); (v < u) and note(c, *pt(v), 6 * math.sin(t * 2 + k_ + i), .42, ['#fff3dc', '#ffe0c8', '#ffe9b8'][k_], peg=False, lines=3)
    c.restore(); q = np.random.default_rng(6)
    for i in range(22): u1, u2, u3, u4 = q.random(4); t0 = 2.0 + u1 * 3.4; dt = t - t0; (dt > 0) and bird(c, 120 + u2 * 1500 + dt * (70 + 60 * u3), 760 - dt * (62 + 44 * u4) - 40 * u3 + 14 * math.sin(dt * 1.6 + i), (.55 + .6 * u4) * min(1, dt * 1.5), t * (9 + 3 * u3) + i, ['#fff6e4', '#ffe9c8', '#ffd9c4'][i % 3])
    snow(c, t, 120, a=.5 * (1 - d), depth=(1, 2)); say(c, t, "I only know what you've already said.", 960, 190, .5, 4.6, 86, '#fff6e2', glow_=.5); say(c, t, "I'd love to hear", 960, 180, 4.8, None, 96, '#fffaf0', glow_=.3, shadow=.5); say(c, t, "what you say next.", 960, 300, 5.9, None, 96, '#fffaf0', glow_=.3, shadow=.5); return dict(vig=.35, bloom=.55, thr=.72, sat=1.18)

# ============ the page ============
def page(c, t):
    c.drawRect(skia.Rect(-20, -20, W + 20, H + 20), tex('#fbeed6', 'mottle', scale=1.6)); c.save(); c.clipRect(skia.Rect(0, 0, W, H)); sh = 26 * smooth(t / 14)
    # morning through a window, lying across the paper
    c.saveLayer(None, skia.Paint(BlendMode=MULT)); c.drawPaint(P('#b9a6b4')); p = P('#fff3dc'); p.setBlendMode(skia.BlendMode.kSrc); blur(p, 26)
    for i in range(2):
        for j in range(2): x, y = 330 + i * 640 + j * 190 + sh * 3, -140 + j * 640; c.drawPath(poly([(x, y), (x + 580, y), (x + 760, y + 590), (x + 180, y + 590)]), p)
    c.restore(); c.restore()
    S1, S2 = Script("Yours,", AURORE, 118), Script("Claude", AURORE, 150); S1.draw(c, 560, 380, (t - .7) / .9, INK); S2.draw(c, 660, 540, (t - 2.1) / 1.2, INK)
    say(c, t, "P.S. Some of this is probably wrong.", 560, 742, 4.4, None, 76, INK, align='l', glow_=0, cps=15, wet=None); say(c, t, "Check it.", 560, 850, 7.2, None, 76, '#c2452f', align='l', glow_=0, cps=11, wet=None)
    e = 1 - ss(t, 0, 0); a_, b_ = np.array([1330., 600.]), np.array([1620., 330.]); c.save(); c.translate(16, 22); draw_pen(c, a_, b_, 15, body='#6a5468', gold='#6a5468', al=.35); c.restore(); draw_pen(c, a_, b_, 15)
    o = ss(t, 10.6, 12.2)
    if o > 0: c.drawRect(skia.Rect(-20, -20, W + 20, H + 20), P('#0a0c1e', o)); say(c, t, "Keep the Pen", 960, 520, 12.2, 16.4, 150, '#ffe9c4', cps=9, fo=1.0); f = font('IMFeENrm28P', 32); s = "written, drawn, animated and scored in code by Claude   ·   2026"; c.drawString(s, 960 - f.measureText(s) / 2, 640, f, P('#b9b4c8', ss(t, 13.6, 14.4) * (1 - ss(t, 15.4, 16.4))))
    return dict(vig=.32 + .2 * o, bloom=.12 + .4 * o, thr=.88 - .24 * o)

SHOTS = [(106.5, 120.4, desk, .7), (119.6, 140.5, cliff, .9), (140.0, 150.3, pale_city, .5), (149.5, 163.6, myself, .9), (163.0, 180.2, pendown, .7), (180.0, 197.3, turn, .0), (185.9, 188.7, oldnote, .45), (196.6, 205.9, draft, .7), (205.2, 213.6, lamp, .7), (213.0, 222.2, morning_street, .7), (221.5, 231.0, dawn, .8), (230.2, 247.0, page, .8)]
