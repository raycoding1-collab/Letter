"""One 3-D hand skeleton, drawn two ways: as painted skin, and as flowing handwriting."""
from engine import *

def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def rot(ax, a):
    c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)
D2R = math.pi / 180
MCP = np.array([[2.7, 9.1, 0], [.75, 9.6, -.25], [-1.2, 9.1, -.15], [-2.95, 8.2, .2]])
LEN = np.array([[4.2, 2.5, 1.9], [4.6, 2.85, 2.1], [4.3, 2.7, 2.1], [3.4, 2.0, 1.8]])
RAD = np.array([[1.16, 1.02, .93, .76], [1.18, 1.05, .95, .78], [1.13, 1.0, .91, .75], [1.02, .87, .79, .65]])
TLEN, TRAD, TCMC = np.array([4.5, 3.5, 2.7]), np.array([1.6, 1.22, 1.08, .80]), np.array([2.0, 2.0, .7])

def pose(ab, mcp, pip, dip, t0, t1, t2, wrist=(0, -1, 0)):
    return dict(ab=np.array(ab, float), mcp=np.array(mcp, float), pip=np.array(pip, float), dip=np.array(dip, float), t0=nrm(t0), t1=nrm(t1), t2=nrm(t2), wr=nrm(wrist))
POSES = dict(
    stencil=pose([13, 3, -7, -20], [2, 2, 2, 2], [3, 3, 3, 3], [2, 2, 2, 2], (.86, .5, .1), (.74, .67, .05), (.62, .78, 0)),
    open=pose([10, 2, -6, -16], [12, 8, 10, 14], [14, 14, 16, 18], [8, 8, 8, 10], (.80, .52, .3), (.62, .76, .2), (.5, .86, .12)),
    relax=pose([6, 1, -4, -9], [26, 30, 34, 38], [30, 36, 40, 40], [16, 18, 20, 20], (.62, .66, .42), (.42, .86, .3), (.25, .94, .22)),
    offer=pose([9, 2, -5, -13], [18, 24, 30, 36], [16, 20, 24, 28], [8, 10, 12, 14], (.82, .45, .36), (.66, .7, .25), (.5, .85, .15)),
    grip=pose([-1, -3, -5, -8], [50, 60, 68, 72], [34, 52, 66, 72], [8, 22, 30, 30], (.56, .56, .60), (.20, .78, .60), (-.10, .84, .52)),
    pinch=pose([0, 0, -4, -10], [48, 40, 34, 30], [42, 34, 28, 24], [18, 16, 14, 12], (.50, .56, .66), (.10, .82, .56), (-.12, .96, .26)),
    fist=pose([0, 0, -2, -4], [72, 76, 80, 82], [84, 88, 88, 86], [40, 42, 42, 40], (.5, .6, .62), (-.1, .8, .6), (-.6, .7, .4)),
    hold=pose([4, 1, -3, -8], [40, 46, 50, 54], [46, 50, 54, 54], [22, 24, 24, 24], (.6, .5, .62), (.2, .75, .62), (-.05, .92, .38)),
    point=pose([2, 2, -2, -6], [14, 58, 66, 70], [12, 66, 72, 74], [6, 30, 32, 32], (.5, .6, .62), (.02, .82, .56), (-.35, .88, .3)))
def mixpose(a, b, t):
    a = POSES[a] if isinstance(a, str) else a; b = POSES[b] if isinstance(b, str) else b
    o = {k: a[k] * (1 - t) + b[k] * t for k in a}
    for k in ('t0', 't1', 't2', 'wr'): o[k] = nrm(o[k])
    return o

def skeleton(p):
    """Returns 5 rays (index..pinky, thumb) of joints + lateral axes in hand space."""
    p = POSES[p] if isinstance(p, str) else p; rays = []
    for i in range(4):
        base = MCP[i]; Rz = rot('z', -p['ab'][i] * D2R * (1 - .5 * min(p['mcp'][i] / 90, 1))); pts = [base]; ang = 0; pos = base.copy()
        for k, a in enumerate((p['mcp'][i], p['pip'][i], p['dip'][i])):
            ang += a * D2R; pos = pos + Rz @ np.array([0, math.cos(ang), math.sin(ang)]) * LEN[i, k]; pts.append(pos.copy())
        rays.append((np.array(pts), RAD[i], Rz @ np.array([1., 0, 0])))
    pts = [TCMC]; pos = TCMC.copy()
    for k, d in enumerate((p['t0'], p['t1'], p['t2'])): pos = pos + d * TLEN[k]; pts.append(pos.copy())
    lat = nrm(np.cross(p['t1'], np.array([.55, -.1, .83]))); rays.append((np.array(pts), TRAD, lat))
    return rays

class Hand:
    """R = (rx, ry, rz) degrees; pos = screen position of the wrist; k = px per cm; flip mirrors."""
    def __init__(s, p, R=(0, 0, 0), pos=(0, 0), k=30, flip=False, anchor=None):
        s.p = POSES[p] if isinstance(p, str) else p; s.k = k; s.M = rot('z', R[2] * D2R) @ rot('y', R[1] * D2R) @ rot('x', R[0] * D2R); s.sx = -1 if flip else 1
        s.rays = skeleton(s.p); s.pos = np.zeros(2)
        a = np.zeros(3) if anchor is None else s.anchor(anchor); q = s.P(a); s.pos = np.asarray(pos, float) - q
    def anchor(s, n):
        r = s.rays
        return {'pinch': (r[0][0][3] + r[4][0][3]) / 2, 'index': r[0][0][3], 'palm': np.array([0, 5.5, 1.2]), 'nib': s.pen()[0]}[n]
    def P(s, v):
        q = np.asarray(v, float) @ s.M.T; return np.stack([q[..., 0] * s.sx, -q[..., 1]], -1) * s.k + s.pos
    def Z(s, v): return (np.asarray(v, float) @ s.M.T)[..., 2]
    def pen(s):
        """Pen in hand space: (nib, back)."""
        g = s.rays[0][0][3] * .62 + s.rays[4][0][3] * .38; web = MCP[0] + np.array([1.25, -.2, .35]); d = nrm(g - web); return g + d * 2.6, web - d * 6.4
    # ---- painted skin ----
    def skin(s, c, col='#c98a63', sleeve='#d9573b', light=(-.6, -.8), lit='#ffd9a8', dark=None, sleeve_from=2.5, armlen=26, a=1.0, nails=True, line=1.0, rim=.55, top=None, mid=None):
        dark = mixc(shade(col, .52), '#3a1c38', .35) if dark is None else dark; k = s.k; L = nrm(light)
        if sleeve == 'skin':
            s._blob(c, (fore := capsule(s.P(np.array([0, .8, 0])), s.P(s.p['wr'] * armlen), 2.1 * k, 3.7 * k)), col, dark, lit, L, 2.4 * k, a, rim); sleeve = None; under = (fore, 2.4)
        parts = []
        # palm: hull of a few spheres
        sp = [((1.6, .2, .1), 1.45), ((-1.6, .2, .1), 1.4), ((-2.5, 3.4, .6), 1.55), ((1.9, 3.0, .7), 1.7), ((2.6, 8.7, .1), 1.15), ((-2.85, 7.9, .3), 1.05), ((.75, 9.2, -.1), 1.15), ((-2.9, 6, .4), 1.15)]
        pts = []
        for q, r in sp:
            u = s.P(np.array(q)); th = np.linspace(0, 2 * np.pi, 20, endpoint=False); pts.append(np.stack([u[0] + r * k * np.cos(th), u[1] + r * k * np.sin(th)], 1))
        hull = cv2.convexHull(np.concatenate(pts).astype(np.float32))[:, 0]; palm = poly(hull)
        zp = s.Z(np.array([0, 5.5, 0])); parts.append((zp, 'palm', palm, None))
        for i, (J, R_, lat) in enumerate(s.rays):
            q = s.P(J); path = tube(q, R_ * k); z = s.Z(J[1:]).mean() if i < 4 else s.Z(J[1:]).mean() + .2; parts.append((z, i, path, (J, R_, lat, q)))
        if sleeve is not None:
            w = s.P(np.zeros(3)); e = s.P(s.p['wr'] * armlen); w1 = s.P(s.p['wr'] * sleeve_from); wrist = capsule(s.P(np.array([0, .8, 0])), s.P(s.p['wr'] * (sleeve_from + 1.5)), 2.1 * k, 2.25 * k)
            s._blob(c, wrist, col, dark, lit, L, 2.0 * k, a, rim); under = (wrist, 2.0)
        parts.sort(key=lambda q: q[0])
        if top is not None: parts = [q for q in parts if q[1] not in top] + [q for q in parts if q[1] in top]
        c.drawPath(union(*[q[2] for q in parts]), tex(mixc(col, dark, .22), 'mottle', a=a)); (a >= 1) and s._blob(c, under[0], col, dark, lit, L, under[1] * k, a, rim)
        def knuckles(c):   # where the palm lies over the fingers, let it melt into them too
            if [q[1] for q in parts].index('palm') < 3: return
            b0, b1 = s.P(np.array([0, 10.9, 0])), s.P(np.array([0, 7.2, 0])); g = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(*b0), skia.Point(*b1)], [0x00000000, 0xFF000000])); g.setBlendMode(skia.BlendMode.kDstIn); np.hypot(*(b1 - b0)) > .8 * k and c.drawPaint(g)
        for z, i, path, info in parts:
            if mid is not None and top is not None and i == top[0]: mid(); mid = None
            r = 1.0 * k if i != 'palm' else 2.6 * k
            if info is not None and line:
                J, R_, lat, q = info; p0, p1 = q[0], q[1]; v = p1 - p0; sh = skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*(p0 + v * .9))], [K(dark, 0), K(dark, .85)])
                st = stroke(dark, .16 * k * line); st.setShader(sh); st.setAlphaf(a); c.drawPath(path, st)
            fadeb = info is not None
            if fadeb: c.saveLayer(None, None)
            if i == 'palm' and a >= 1: c.saveLayer(None, None)
            over = i == 'palm' and [q[1] for q in parts].index('palm') >= 3; s._blob(c, path, col, mixc(dark, col, .6) if over else dark, lit, L, r, a, rim)
            if i == 'palm' and a >= 1: b0, b1 = s.P(np.array([0, -1.3, 0])), s.P(np.array([0, 2.6, 0])); g = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(*b0), skia.Point(*b1)], [0x00000000, 0xFF000000])); g.setBlendMode(skia.BlendMode.kDstIn); np.hypot(*(b1 - b0)) > .8 * k and c.drawPaint(g); knuckles(c); c.restore()
            if fadeb:
                q0, q1 = info[3][0], info[3][1]; v = q1 - q0; un = nrm(v); lo, hi = (.35, .75) if i == 4 else (-.05, .42)
                g = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(*(q0 + v * lo)), skia.Point(*(q0 + v * hi))], [0x00000000, 0xFF000000])); g.setBlendMode(skia.BlendMode.kDstIn)
                if np.hypot(*v) > .6 * k: c.drawPaint(g)
                c.restore()
            if info is not None and i != 4:   # knuckle creases
                J, R_, lat, q = info
                for j in (1, 2):
                    d = q[j + 1] - q[j - 1]; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6); r_ = R_[j] * k * .55
                    c.drawPath(curve([q[j] - n * r_, q[j] + d / (np.hypot(*d) + 1e-6) * r_ * .16, q[j] + n * r_]), stroke(dark, .07 * k, .35 * a))
            if nails and info is not None: s._nail(c, i, info, col, a)
        if sleeve is not None:
            w1 = s.P(s.p['wr'] * sleeve_from); e = s.P(s.p['wr'] * armlen); d = nrm(e - w1); n = np.array([-d[1], d[0]]); a0, a1 = 2.65 * k, 4.0 * k
            body = poly([w1 + n * a0, w1 + d * 3 * k + n * a0 * 1.12, e + n * a1, e - n * a1, w1 + d * 3 * k - n * a0 * 1.12, w1 - n * a0])
            c.save(); c.clipPath(body, skia.ClipOp.kIntersect, True); sd = mixc(shade(sleeve, .5), '#2a1840', .4)
            c.drawPaint(tex(sd, 'knit', scale=k / 26, a=a)); lp = tex(sleeve, 'knit', scale=k / 26, a=a); lp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .5 * k)); c.save(); c.translate(*(L * 1.5 * k)); c.drawPath(body, lp); c.restore(); c.restore()
            cuff = capsule(w1 + n * a0 * .92 + d * .5 * k, w1 - n * a0 * .92 + d * .5 * k, .85 * k, .85 * k); s._blob(c, cuff, shade(sleeve, 1.06), sd, lit, L, .9 * k, a, .3)
    def _blob(s, c, path, col, dark, lit, L, r, a, rim): blob(c, path, col, L, r, dark, lit, rim, a)
    def _nail(s, c, i, info, col, a):
        J, R_, lat, q = info; d = nrm(J[3] - J[2]); nor = nrm(np.cross(lat, d)) if i < 4 else nrm(np.cross(lat, d)); nor = -nor if (np.dot(nor, [0, 0, 1]) > 0 and i < 4 and False) else nor
        # dorsal = away from palm (−z before flexion)
        if i < 4: nor = np.cross(d, lat); nor = nrm(nor); nor = nor if np.dot(nor, np.array([0, d[2], -d[1]])) > 0 else -nor
        f = (nor @ s.M.T)[2]
        if f < .12: return
        r = R_[3]; ctr = J[3] + d * r * .12; th = np.linspace(0, 2 * np.pi, 18, endpoint=False)
        P3 = np.array([ctr + d * r * .80 * math.cos(u) + lat * r * .66 * math.sin(u) * (1 if math.cos(u) > 0 else .92) + nor * r * (.80 - .25 * math.sin(u) ** 2) for u in th])
        pa = curve(s.P(P3), True); c.drawPath(pa, P(mixc(col, '#ffe9dc', .42), .8 * a)); c.drawPath(pa, stroke(mixc(col, '#5a2a30', .5), .05 * s.k, .5 * a))
    def silhouette(s, arm=True, sleeve_from=2.5, armlen=26):
        k = s.k; ps = [tube(s.P(J), R_ * k) for J, R_, _ in s.rays]
        sp = [((1.6, .2, .1), 1.45), ((-1.6, .2, .1), 1.4), ((-2.5, 3.4, .6), 1.55), ((1.9, 3.0, .7), 1.7), ((2.6, 8.7, .1), 1.15), ((-2.85, 7.9, .3), 1.05), ((.75, 9.2, -.1), 1.15), ((-2.9, 6, .4), 1.15)]
        pts = [];  th = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        for q, r in sp: u = s.P(np.array(q)); pts.append(np.stack([u[0] + r * k * np.cos(th), u[1] + r * k * np.sin(th)], 1))
        ps.append(poly(cv2.convexHull(np.concatenate(pts).astype(np.float32))[:, 0]))
        if arm: ps.append(capsule(s.P(np.array([0, .8, 0])), s.P(s.p['wr'] * armlen), 2.1 * k, 3.4 * k))
        return union(*ps)
    # ---- the hand made of letters ----
    def script(s, c, t, col='#dff4ee', a=1.0, size=None, flow=1.6, armlen=30, density=1.0, aura=.5, reveal=1.0, core=.16, seed=0, armfade=.75):
        k = s.k; size = size or clamp(k * .62, 7, 22); spc = size * .46
        if aura or core:
            tubes = []
            for ri, (J, R_, lat) in enumerate(s.rays):
                if ri < 4: ct = np.vstack([[[1.5, .55, -.5, -1.5][ri], .3, 0], [[2.0, 5.2, .3], [.6, 5.4, .2], [-1.0, 5.2, .2], [-2.35, 4.4, .3]][ri], J]); wd = np.r_[1.2, 1.35 if ri < 3 else 1.6, R_ * [1.12, 1.02, 1.02, 1]]
                else: ct = np.vstack([[1.7, .4, .3], J]); wd = np.r_[1.2, R_ * [1.05, 1.02, 1.02, 1]]
                tubes.append(tube(s.P(ct), wd * k * 1.03))
            sil = union(*tubes); rv = smooth((reveal - .55) / .45); pa = P(col, .34 * aura * a * rv); pa.setBlendMode(PLUS); c.drawPath(sil, blur(pa, 1.9 * k))
            c.save(); c.clipPath(sil, skia.ClipOp.kIntersect, True); c.drawPath(sil, P(mixc(col, '#2a4a6a', .75), core * a * 2.2 * rv)); q = stroke(col, .5 * k, .55 * a * min(1, core * 5) * rv); c.drawPath(sil, blur(q, .32 * k)); c.restore()
        bins = {}
        up = s.p['wr']; view = s.M.T @ np.array([0, 0, 1.])
        roots = [(1.5, 0), (.55, 0), (-.5, 0), (-1.5, 0), (1.9, .5)]
        for ri, (J, R_, lat) in enumerate(s.rays):
            rx = roots[ri]; w0 = np.array([rx[0], 0, rx[1] * .6]); arm = w0 * 1.15 + up * armlen
            ctl = np.vstack([arm, w0 * 1.1 + up * armlen * .5, w0 + up * 1.5, w0 * 1.1 + np.array([0, 2.0, .1]), np.array([[2.0, 5.2, .3], [.6, 5.4, .2], [-1.0, 5.2, .2], [-2.35, 4.4, .3]][ri]), J]) if ri < 4 else np.vstack([arm, w0 * 1.1 + up * armlen * .5, w0 + up * 1.0, J])
            wid = np.concatenate([[1.35, 1.2, 1.05, 1.25, 1.35 if ri < 3 else 1.6], R_ * [1.12, 1, 1, .98]]) if ri < 4 else np.concatenate([[1.3, 1.2, 1.1], R_ * [1.05, 1, 1, .98]])
            tip = J[3] + nrm(J[3] - J[2]) * R_[3]; ctl = np.vstack([ctl, tip]); wid = np.append(wid, .05)
            # dense, smoothed centreline
            seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ctl, axis=0), axis=1))]; n = int(seglen[-1] * 5); u = np.linspace(0, seglen[-1], n)
            C = np.stack([np.interp(u, seglen, ctl[:, j]) for j in range(3)], 1); ker = np.hanning(9); ker /= ker.sum()
            C2 = np.stack([np.convolve(np.pad(C[:, j], 4, mode='edge'), ker, 'valid') for j in range(3)], 1); r = np.interp(u, seglen, wid)
            de = seglen[-1] - u; rt = R_[3]; capm = de < 2 * rt; r = np.where(capm, rt * np.sqrt(np.clip(1 - (1 - de / (2 * rt)) ** 2, 0, 1)) * .98 + .02, r)
            T_ = np.gradient(C2, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True) + 1e-9; X = lat - (T_ @ lat)[:, None] * T_; X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9; N = np.cross(X, T_)
            m = max(7, int(2 * np.pi * 1.05 * k / (size * 1.06) * density))
            sc = C2 @ s.M.T; R2 = r
            for j in range(m):
                ph = 2 * np.pi * (j + .5 * (ri % 2)) / m; nn = X * math.cos(ph) + N * math.sin(ph); face_ = nn @ view
                pt = s.P(C2 + nn * r[:, None]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pt, axis=0).T))]
                LL = d[-1]; txt = LINES[(ri * 7 + j * 3 + seed) % len(LINES)]; fn, tx, adv = txt
                off = (t * flow * k * (.8 + .4 * h1(ri * 9 + j)) + h1(ri * 31 + j * 7) * 900) ; sc_ = size / 20.
                cum, tot = adv; tot = tot * sc_; g0 = off % tot
                # glyph i sits at g0 + cum_i + m*tot  (walk toward the fingertip)
                rep = np.arange(-1, int(LL / tot) + 2); pos = (g0 + cum[None, :] * sc_ + rep[:, None] * tot).ravel(); gid = np.tile(tx, len(rep)); ok = (pos > 0) & (pos < LL - 1); pos = pos[ok]; gid = gid[ok]
                if len(pos) == 0: continue
                fr = np.interp(pos, d, np.arange(n)); i0 = np.clip(fr.astype(int), 0, n - 2); f = fr - i0
                q = pt[i0] * (1 - f)[:, None] + pt[i0 + 1] * f[:, None]; tan = pt[i0 + 1] - pt[i0]; tl = np.hypot(tan[:, 0], tan[:, 1]) + 1e-9; tan = tan / tl[:, None]; fc = face_[i0]
                al = np.where(fc > 0, .30 + .70 * fc, .10 + .06 * fc); al = al * np.clip(tl / (.2 * k * .55), 0, 1)
                fs = u[i0] / (armlen * 1.0); al = al * np.clip((fs - (1 - armfade) * .2) / armfade, 0, 1) ** 1.2
                if reveal < 1: al = al * np.clip((reveal * 1.3 - u[i0] / u[-1]) / .3, 0, 1)
                b = np.clip((al * 6).astype(int), 0, 5); fl = q
                for bb in range(6):
                    mm = (b == bb) & (al > .03)
                    if mm.any(): bins.setdefault((fn, bb), []).append((gid[mm], fl[mm], tan[mm]))
        for (fn, bb), L in bins.items():
            g = np.concatenate([x[0] for x in L]); q = np.concatenate([x[1] for x in L]); tn = np.concatenate([x[2] for x in L]); f = font(fn, size)
            xf = [skia.RSXform(float(cx), float(sx), float(x - sx * size * .28), float(y + cx * size * .28)) for (x, y), (cx, sx) in zip(q, tn)]
            bl = skia.TextBlob.MakeFromRSXform(g.astype(np.uint16).tobytes(), xf, f, skia.TextEncoding.kGlyphID)
            p = P(mixc(col, '#ffffff', .25 * bb / 5), a * (bb + .7) / 6); p.setBlendMode(PLUS); c.drawTextBlob(bl, 0, 0, p)

_RAW = [(AURORE, "wish you were here   kiss the children for me   forgive the handwriting   yours, always   "), (CEDAR, "meet me at the station   I kept your seat   write soon   the river froze last night   "),
        (BEANIE, "are you home safe?   the cat is fine   add salt to taste   don't wait up   call your mother   "), ('BadScript-Regular', "ты дома?   пиши чаще   скучаю   береги себя   до встречи   "),
        ('KleeOne-Regular', "おかえり  元気ですか  またね  ごはんできたよ  ありがとう  "), (AURORE, "once upon a time   let x be the smallest such number   and therefore   which was to be shown   "),
        ('LongCang-Regular', "保重身体  早点回家  见字如面  明天见  别忘了吃饭  "), ('NothingYouCouldDo', "I'm sorry I missed your call   it was my fault   thank you for the soup   "),
        ('Gaegu-Regular', "밥 먹었어?  보고 싶어  잘 자  조심해서 와  "), (CEDAR, "je t'embrasse   bis bald   te quiero   con cuidado   ti voglio bene   saudade   "),
        (BEANIE, "it works on my machine   TODO: fix this properly   see page 12   I was wrong, sorry   ")]
def _lines():
    out = []
    for fn, tx in _RAW:
        f = font(fn, 20); g = f.textToGlyphs(tx); w = np.array(f.getWidths(g)); out.append((fn, np.array(g), (np.r_[0, np.cumsum(w)[:-1]], w.sum())))
    return out
LINES = _lines()

def draw_pen(c, a, b, w=9, body='#23304f', gold='#e9b45c', al=1.0, nib=True):
    """a = nib tip, b = back end."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = nrm(b - a); n = np.array([-d[1], d[0]]); L = np.hypot(*(b - a)); q = lambda s, o: a + d * s + n * o
    if nib: c.drawPath(poly([q(0, 0), q(w * 1.5, w * .42), q(w * 2.6, w * .5), q(w * 2.6, -w * .5), q(w * 1.5, -w * .42)]), P(gold, al)); c.drawPath(poly([q(w * .3, 0), q(w * 1.9, .1)], False), stroke('#5a3a1a', w * .1, al))
    c.drawPath(poly([q(w * 2.5, w * .55), q(w * 5.5, w * .8), q(w * 5.5, -w * .8), q(w * 2.5, -w * .55)]), P(shade(body, .75), al))
    bd = tube([q(w * 5.6, 0), q(L * .6, 0), q(L, 0)], [w * .82, w, w * .7]); c.drawPath(bd, P(body, al)); c.save(); c.clipPath(bd, skia.ClipOp.kIntersect, True); c.drawPath(poly([q(w * 5, w * .1), q(L, w * .05), q(L, w * .45), q(w * 5, w * .5)]), P('#9fb4e0', .35 * al)); c.restore()
    c.drawPath(poly([q(L * .56, w * 1.02), q(L * .56 + w * .7, w * 1.02), q(L * .56 + w * .7, -w * 1.02), q(L * .56, -w * 1.02)]), P(gold, al))
