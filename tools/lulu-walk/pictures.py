# Lulu Walk's page, out of the user's own files: python pictures.py <Sejong/luluwalk> <version 3's folder>
# The interviews (lulu.tr, the PDF in English), the drawn faces and dogs, the three logos,
# the six answers of the usability test, the cover and the banner. The screens: xd.py.
import io, json, re, sys
import numpy as np, pymupdf
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
L, V = sys.argv[1:3]; out = f'{V}/assets/images/lulu-walk'; data = f'{V}/site/src/data'
d = pymupdf.open(f'{L}/Lulu-Walk-UX-EN.pdf')

# 1. the interviews: page 33 to 45, a part marked with ==
pages = {}; cur = None
for l in open(f'{V}/redesign/research-en/lulu.tr'):
    l = l.rstrip('\n')
    if l.startswith('@'): cur = pages.setdefault(int(l[1:].split()[0]), [])
    else: cur.append(l)
people = []
SCALE = ['', 'Very important', 'Important', 'Average']
for ps in ((33, 34), (36, 37), (39, 40, 41, 42), (44, 45)):
    qa = []
    for l in (l for p in ps for l in pages[p]):
        kind, t = l[0], l[2:]
        if kind == 'Q': n, q = re.match(r'(\d+)\. (.*)', t).groups(); qa.append([n, q, []])
        elif kind == 'S': qa[-1][2].append([[1, SCALE[int(t)] + '.']])
        else: qa[-1][2].append([[int(s.startswith('==')), s.strip('=')] for s in re.split(r'(==.+?==)', t.replace('**', '')) if s])
    people.append(qa)
print([len(p) for p in people]); json.dump(people, open(f'{data}/lulu-interviews.json', 'w'), ensure_ascii=False, indent=1)

def clip(page, box, z):
    x = d[page-1].get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(*box)); return Image.frombytes('RGB', (x.width, x.height), x.samples)

# 2. the drawn faces and dogs: each point is part white, part the PDF's blue, part the hair; the blue becomes ink
def parts(im, *colors):
    a = np.asarray(im).astype(float); base = np.array([(255, 255, 255), (65, 77, 239), *colors], float).T
    k = np.linalg.lstsq(np.vstack([base, np.full((1, base.shape[1]), 400.)]), np.concatenate([a, np.full(a.shape[:2] + (1,), 400.)], 2).reshape(-1, 4).T, rcond=None)[0]
    return np.clip(k, 0, 1).T.reshape(a.shape[0], a.shape[1], -1)
for i, (p, hair) in enumerate(((32, None), (35, None), (38, (165, 137, 97)), (43, (255, 189, 255)))):
    im = clip(p, (141.2, 190, 259.2, 308), 6); k = parts(im, *([hair] if hair else []))
    c = k @ np.array([(255, 255, 255), (22, 22, 22)] + ([hair] if hair else []), float)
    n = im.width; y, x = np.mgrid[:im.height, :n]; r = np.hypot(x - n/2, y - n/2); al = np.clip(n/2 - 1 - r, 0, 1) * 255
    Image.fromarray(np.dstack([c, al]).clip(0, 255).astype('uint8')).save(f'{out}/face-{i+1}.png')
for i, (p, x0, x1) in enumerate(((27, 121, 184), (28, 102, 206), (29, 121, 184), (30, 121, 184))):
    t = parts(clip(p, (x0, 382, x1, 445), 9))[..., 1]; m = np.full(t.shape + (4,), 22.); m[..., 3] = t * 255
    ys, xs = np.where(t > 0.05); Image.fromarray(m.astype('uint8')).crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1)).save(f'{out}/dog-{i+1}.png')

# 3. the logos: orange on nothing, the last in white
def mark(im, color, w=1400):
    a = 255 - np.asarray(im.convert('RGB'))[:, :, 2]; y, x = np.where(a > 40); a = a[y.min():y.max()+1, x.min():x.max()+1]
    m = Image.new('RGBA', a.shape[::-1], color); m.putalpha(Image.fromarray(a)); m.thumbnail((w, w), Image.LANCZOS); return m
def white(im):
    k = Image.new('RGB', im.size, 'white'); k.paste(im, (0, 0), im); return k
ORANGE = (255, 95, 0, 255)
mark(white(Image.open(f'{L}/3x/Artboard 6@3x.png').convert('RGBA').resize((2024, 1955), Image.LANCZOS)), ORANGE).save(f'{out}/logo-dog.png')
mark(clip(56, (346, 268, 414, 328), 40), ORANGE).save(f'{out}/logo-path.png')
z = pymupdf.open(f'{L}/UX/ux1_logo.ai', filetype='pdf')[0].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5))
mark(Image.frombytes('RGB', (z.width, z.height), z.samples), (255, 255, 255, 255)).save(f'{out}/logo-final.png')

# 4. the answer sheets: their light evened out, orange on the three who could not find Walk
src = pymupdf.open(f'{L}/UX/[C]메뉴트리+와이어프레임+GUI.pdf')
marks = [[(100, 197, 340, 226)], [(94, 98, 278, 122), (110, 544, 372, 572)]]
for i, x in enumerate(src[40].get_images()):
    m = Image.open(io.BytesIO(src.extract_image(x[0])['image'])).convert('L'); k = m.width / (587 if i == 0 else 575)
    a = np.asarray(m).astype(float); a = np.clip(a / np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(22))).astype(float), 0, 1)
    a = np.clip((a - 0.45) / 0.42, 0, 1)
    a = np.asarray(Image.fromarray((a*255).astype('uint8')).resize((m.width*2, m.height*2), Image.LANCZOS)).astype(float) / 255
    c = np.full(a.shape + (3,), 255.0)
    for b in marks[i]:
        q = [round(v*k*2) for v in b]; c[q[1]:q[3], q[0]:q[2]] = (255, 178, 128)
    Image.fromarray((22 + (c - 22) * a[..., None]).clip(0, 255).astype('uint8')).save(f'{out}/sheet-{i+1}.png')

# 5. the cover and the banner
Image.open(f'{L}/Free iPhone Pro on Path Mockup.png').convert('RGB').resize((3600, 2400), Image.LANCZOS).save(f'{out}/cover.jpg', quality=90)
Image.open(f'{L}/banner.png').convert('RGB').resize((2400, 3086), Image.LANCZOS).save(f'{out}/banner.jpg', quality=90)
