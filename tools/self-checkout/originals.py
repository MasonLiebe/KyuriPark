"""The team's own papers of 2025 (reports and the last presentation) cut for the page, nothing redrawn:
   python3 tools/self-checkout/originals.py redesign/self-checkout-work/originals redesign/self-checkout-work/cut
(change-cancel goes to the page as it is, the others through staged.py)
Only cut: a title beside a picture and the white around it."""
import sys
from PIL import Image, ImageChops
src, out = sys.argv[1:3]
# picture: (left, top, right, bottom) as shares of the original; trim: take the white around it away
CUT = {
    'wires': ('wires', (.018, .121, .969, .947)), 'queue': ('queue', (.03, .13, .95, .94)),
    'button': ('change-button', (0, 0, 1, 1)), 'keys': ('change-cancel', (.339, .182, .661, .745)),
}
for name, (to, (l, t, r, b)) in CUT.items():
    i = Image.open(f'{src}/{name}.png').convert('RGB'); w, h = i.size
    i = i.crop((round(l * w), round(t * h), round(r * w), round(b * h)))
    if to not in ('wires', 'change-cancel', 'test-shopper', 'queue'):
        box = ImageChops.difference(i, Image.new('RGB', i.size, i.getpixel((2, 2)))).convert('L').point(lambda v: 255 * (v > 14)).getbbox()
        i = i.crop(box)
    i.save(f'{out}/{to}.png', optimize=True); print(to, i.size)
for n in ('test-lights', 'test-numbers'): Image.open(f'{src}/{n}.png').convert('RGB').save(f'{out}/{n}.png')   # moments 80 s and 270 s of video2363041039.mp4
