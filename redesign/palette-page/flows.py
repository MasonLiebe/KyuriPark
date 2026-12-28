# The prototype's five flows, out of the user's own board (Untitled-2.ai: sharper than Artboard 1.png, on pure black):
# python flows.py <Untitled-2.ai> <images out>. Phones all at one size; the fourth phone of Network stands beside the
# third, as on Artboard 1; the long screens fade out under the phones, as there.
import io, sys, pymupdf
import numpy as np
from PIL import Image
d = pymupdf.open(sys.argv[1], filetype='pdf'); out = sys.argv[2]
im = [Image.open(io.BytesIO(d.extract_image(x[0])['image'])).convert('RGB') for x in d[0].get_images()]
from scipy import ndimage as nd
INK = np.array([22, 22, 22.])
def ink(m):
    """White words on the app's lilac are 1.5 to 1.9:1, on the numbers' 2.5: every one of them in ink instead (7 to 10:1).
    A lilac area is found by its hue; inside it, away from its edge, what is lighter than the area goes to ink as far as
    it was going to white. On the dark violet (Meeting, Edit Profile) white is 4.8 and stays; Save's is made as dark."""
    a = np.asarray(m).astype(float).copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hue = (b-g > 28) & (b-r > 12) & (r-g > 5)
    pale, dark = hue & (g > 142), hue & (g > 85)      # apart, as a number may touch a dark violet button
    n1, k1 = nd.label(nd.binary_closing(pale, iterations=1)); n2, _ = nd.label(nd.binary_closing(dark & ~nd.binary_dilation(pale, iterations=2), iterations=1))
    lab = np.where(n1 > 0, n1, np.where(n2 > 0, n2 + k1, 0))
    for i, s in enumerate(nd.find_objects(lab), 1):
        on = lab[s] == i
        if on.sum() < 150: continue
        p = a[s]; bg = np.median(p[on], axis=0)
        inner = nd.binary_erosion(nd.binary_fill_holes(on), iterations=2)
        if not inner.any(): continue
        t = (p[..., 1]-bg[1]) / (255-bg[1]); top = np.percentile(t[inner], 99.7)
        if bg[1] > 150 and top > .45:
            k = ((t-.07)/(top*.8-.07)).clip(0, 1)[..., None]
            p[inner] = (bg*(1-k) + INK*k)[inner]*(k[inner] > 0) + p[inner]*(k[inner] <= 0)
        elif 112 < bg[1] < 125 and on.sum() < 3500 and top > .8:      # Save
            k = ((t-.05)/(top-.05)).clip(0, 1)[..., None]; dark = np.array([112, 100, 140.])
            full = nd.binary_fill_holes(on); p[full] = (p*(1-k)*dark/bg + 255*k)[full]
        elif bg[1] < 112 and on.sum() > 20000:                          # Meeting: its gray second line in white
            y = slice(round(p.shape[0]*.36), round(p.shape[0]*.52)); q = p[y, 10:200]
            k = (abs(q-bg).sum(2) / max(1, np.percentile(abs(q-bg).sum(2), 99.5))).clip(0, 1)[..., None]; k = np.where(k < .15, 0, k)
            p[y, 10:200] = q*(k <= 0) + (bg*(1-k) + 245*k)*(k > 0)
    return Image.fromarray(a.clip(0, 255).astype('uint8'))
def trim(m, floor=26):
    a = np.asarray(m).max(2) > floor; y, x = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return m.crop((x[0], y[0], x[-1]+1, y[-1]+1))
def save(name, parts, gap=44, tall=None):
    tall = tall or max(p.height for p in parts); w = sum(p.width for p in parts) + gap*(len(parts)-1)
    s = Image.new('RGB', (w, tall)); x = 0
    for p in parts:
        if p.height > tall:
            a = np.asarray(p.crop((0, 0, p.width, tall))).astype(float); n = 220
            a[-n:] *= np.linspace(1, 0, n)[:, None, None]; p = Image.fromarray(a.astype('uint8'))
        s.paste(p, (x, 0)); x += p.width + gap
    s = ink(s); s.save(f'{out}/{name}.png'); print(name, s.size)
save('screens-explore', [trim(im[2])])
panel = trim(im[1]); three = im[0].crop((40, 0, 452, 1663)); three.paste((0, 0, 0), (374, 830, 412, 1663)); four = im[0].crop((437, 815, 850, 1610))
save('screens-network', [panel, trim(three), trim(four)], tall=panel.height + 20)
save('screens-message', [trim(im[7])])
panel = trim(im[4]); hall = trim(im[3]); k = 376/341; hall = hall.resize((round(hall.width*k), round(hall.height*k)), Image.LANCZOS)
save('screens-exhibit', [panel, hall], tall=max(panel.height, 1290))
save('screens-profile', [trim(im[5]), trim(im[6])])
