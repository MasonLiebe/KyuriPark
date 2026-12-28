"""The papers of 2025 staged for the page: their own words and drawings, on one ground, and yellow only on what led to
the answer. After originals.py:  python3 tools/self-checkout/staged.py redesign/self-checkout-work/cut assets/images/checkout"""
import sys
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]
PAPER, WHITE, CALL, FREE = (np.array(c, float) for c in ((241, 240, 237), (255, 255, 255), (255, 217, 94), (88, 169, 108)))
load = lambda n: np.asarray(Image.open(f'{src}/{n}.png').convert('RGB'), float)
def save(a, n):
    i = Image.fromarray(np.clip(a, 0, 255).round().astype('uint8')); i.save(f'{out}/{n}.png', optimize=True); print(n, i.size)
def runs(line, least):
    e = np.flatnonzero(np.diff(np.r_[0, line.astype(int), 0])); return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a > least]

a = load('wires'); H, W = a.shape[:2]                                             # fifteen screens: the call's own four stay clear
g = (abs(a - a[4, W // 2]).max(2) < 5); a[g] = PAPER; o = a * .38 + PAPER * .62
for c, r in ((0, 1), (1, 1), (2, 1), (4, 1)):
    l, t = int((.0165 + .1945 * c) * W), int((.384 + 0 * r) * H); w_, h_ = int(.187 * W), int(.252 * H)
    e = round(W * .0043); o[t - e:t + h_ + e, l - e:l + w_ + e] = CALL; o[t:t + h_, l:l + w_] = a[t:t + h_, l:l + w_]   # a yellow edge; the screen itself as it was
save(o, 'staged-screens')

a = load('queue'); a = np.minimum(a * (255 / 249.), 255); hi, lo = a.max(2), a.min(2); o = a * (PAPER / 255)
for m, to in (((hi - lo > 60) & (a[..., 0] > a[..., 2] + 60) & (a[..., 0] > 150), CALL), ((a[..., 1] - a[..., 0] > 45), FREE)):
    v = (hi / np.percentile(hi[m], 80))[..., None]; o[m] = (to * np.clip(v, 0, 1.04))[m]
save(o, 'staged-lights')

a = load('change-button'); H, W = a.shape[:2]                                     # the two bars, their right ends, nothing else
bar = runs((abs(a - 133).max(2) < 14)[:, int(.3 * W):int(.5 * W)].mean(1) > .8, 80)[:2]
l = int(.52 * W); bh = min(b - t for t, b in bar); z = bh / 132; gap = round(150 * z); pad = round(110 * z)
p = np.zeros((2 * bh + gap + 2 * pad, W - l, 3)) + PAPER
for k, (t, b) in enumerate(bar):
    s = a[t:t + bh, l:].copy(); d = round(34 * z); low = s[-d:]; body = s[-d - 6].copy()   # the drawn arrows' tips over the bars
    tip = low.max(2) < 95; low[tip] = np.broadcast_to(body, low.shape)[tip]
    c = round(16 * z)
    for x in (0, 1):                                                              # white round the corners is the ground's
        for y in (0, 1):
            q = s[::-1 if y else 1, ::-1 if x else 1][:c, :c]; w = q.min(2) > 200; q[w] = PAPER
    s[:, (s.min(2) > 235).mean(0) > .8] = PAPER
    p[pad + k * (bh + gap):pad + k * (bh + gap) + bh] = s
save(p, 'staged-button')

done = {}
for n in ('test-lights', 'test-numbers'):                                         # the staff's test, two moments of its recording
    a = load(n)[178:868, 40:1230]; a[a.min(2) > 243] = 255; o = a * (PAPER / 255)
    y = (a[..., 0] > 190) & (a[..., 1] > 170) & (a[..., 2] < 150); o[y] = CALL * (a[y].max(1) / 255)[:, None]
    g = a[..., 1] - a[..., 0] > 35; o[g] = (FREE * np.clip(a.max(2) / 150, 0, 1.05)[..., None])[g]
    done[n] = o
done['test-lights'][180:225, 625:675] = done['test-numbers'][180:225, 625:675]          # the pointer, in the one and in the other
done['test-numbers'][165:215, 1000:1050] = PAPER
for n, o in done.items(): save(o, n)
