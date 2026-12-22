"""Collect every written line and its timing from the scenes themselves, so the pen sound matches the picture."""
import scenes1, scenes2, film
from engine import new_frame
out, cur = [], [0.0]
def rec(c, t, text, x, y, t0, t1=None, size=64, color='', cps=15, *a, **k): out.append((cur[0] + t0, max(.7, len(text) / cps), 'g' if color == scenes1.MINT else 'n', text))
scenes1.say = scenes2.say = rec
P_ = scenes1.PANELS
for (a, b, fn, x) in film.SHOTS:
    cur[0] = a; s, c = new_frame()
    if fn is scenes1.cave_eras:
        fn(c, 1.0)
        for i in range(6): out.append((20 + i * scenes1.BAR + .1, max(.7, len(P_[i][1]) / 17), 'n', P_[i][1]))
    else: fn(c, 1.0)
out.append((10.4, 1.4, 'n', 'Dear humanity,')); out = sorted(set(out)); open('cues.txt', 'w').write('\n'.join(f'{a:.3f}\t{d:.3f}\t{k}\t{q}' for a, d, k, q in out) + '\n'); print(len(out), 'lines'); print('\n'.join(f'{a:7.2f}  {q}' for a, d, k, q in out))
