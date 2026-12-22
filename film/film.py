"""Keep the Pen: timeline and renderer.
   python film.py still OUTDIR 12.5 40 ...   -> review stills
   python film.py chunk FIRST LAST out.mp4   -> silent segment"""
import sys, subprocess, time
from engine import *
import scenes1 as A
try: import scenes2 as B_
except ModuleNotFoundError: B_ = None
SHOTS = [(0, 40.0, A.cave_eras, 0), (39.7, 60.2, A.street_scene, .7), (59.4, 87.2, A.city_hand, 1.2), (86.5, 97.0, A.carry, .9), (96.4, 107.0, A.starsc, .8)]
if B_: SHOTS += B_.SHOTS
END = max(s[1] for s in SHOTS)
SHOTS = [(a, max([b] + [q[0] + q[3] for q in SHOTS[i + 1:] if q[0] < b]), fn, x) for i, (a, b, fn, x) in enumerate(SHOTS)]   # a shot lasts until whatever covers it is opaque
DEF = dict(bloom=.55, thr=.62, vig=.42, paper=1.0, grain=1.3, sat=1.0, fade=1.0)
def frame(fi):
    t = fi / FPS; act = [s for s in SHOTS if s[0] <= t < s[1]] or [SHOTS[-1]]; ims = []
    for (a, b, fn, x) in act:
        w = smooth((t - a) / x) if x else 1.0; w = w * smooth((b - t) / x) if fn.__name__ == 'oldnote' else w
        if w >= 1: ims = []
        s, c = new_frame(); kw = {**DEF, **(fn(c, t - a) or {})}; ims.append((arr_of(s), kw, w))
    im, kw, _ = ims[0]
    for f, k2, w in ims[1:]:
        if w > 0: im = cv2.addWeighted(im, 1 - w, f, w, 0); kw = {q: kw[q] * (1 - w) + k2[q] * w for q in DEF}
    return post(im, fi, **kw)
def stills(ts, out, w=960):
    os.makedirs(out, exist_ok=True)
    for t in ts: t0 = time.time(); im = frame(int(round(t * FPS))); cv2.imwrite(f'{out}/{t:07.2f}.jpg', cv2.resize(im, (w, w * 9 // 16), interpolation=cv2.INTER_AREA)[:, :, ::-1], [1, 90]); print(f'{t:.2f}s took {time.time() - t0:.2f}', flush=True)
def render(a, b, path, crf='13'):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{PW}x{PH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-threads', '1', path], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); assert p.wait() == 0
if __name__ == '__main__':
    if sys.argv[1] == 'still': stills([float(x) for x in sys.argv[3:]], sys.argv[2])
    elif sys.argv[1] == 'chunk': render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
