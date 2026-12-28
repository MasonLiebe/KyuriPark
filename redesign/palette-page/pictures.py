# The Palette page's pictures: python pictures.py <Sejong/palette/palette> <folder of s1..s7.png> <out>
# s1..s7 are frames of the app's film (19.2, 34, 65.6, 82.2, 73.8, 71 and 67.2 s); its demo's Reset button is painted out.
# The cover's one Korean label is put into English, in the screen's own perspective, in ink: white on the lilac is 1.9:1.
import sys, os, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, frames, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
for i, name in enumerate(['match', 'filter', 'invite', 'hall', 'tasks', 'done', 'plan'], 1):
    a = np.asarray(Image.open(f'{frames}/s{i}.png').convert('RGB')).astype(float).copy()
    y0, y1, x0, x1 = 14, 64, 12, 116
    top, bottom = a[y0-6:y0, x0:x1].mean(0), a[y1:y1+6, x0:x1].mean(0)
    t = np.linspace(0, 1, y1-y0)[:, None, None]
    a[y0:y1, x0:x1] = top*(1-t) + bottom*t
    Image.fromarray(a.clip(0, 255).astype('uint8')).save(f'{out}/{name}.png')
m = Image.open(f'{src}/11772826.jpg'); icc = m.info.get('icc_profile'); m = m.convert('RGB')
to = lambda x, y: (2100 + x/0.7, 1400 + y/0.7)
box = (3130, 2300, 3480, 2560)
a = np.asarray(m.crop(box)).astype(float).copy()
Y, X = np.mgrid[box[1]:box[3], box[0]:box[2]]
c, s = math.cos(math.radians(29.6)), math.sin(math.radians(29.6))
cx, cy = to(843, 723)
u = (X-cx)*c + (Y-cy)*s; v = -(X-cx)*s + (Y-cy)*c
inner = (abs(u) < 112) & (abs(v) < 27)
lilac = np.median(a[inner & (abs(v) > 22)], axis=0)
a[inner] = lilac
m.paste(Image.fromarray(a.astype('uint8')), box[:2])
face = next(f for f in ['/System/Library/Fonts/Supplemental/Futura.ttc', '/System/Library/Fonts/Avenir Next.ttc'] if os.path.exists(f))
K = 4
word = Image.new('L', (300*K, 90*K), 0)
ImageDraw.Draw(word).text((150*K, 45*K), 'See Oct 7', font=ImageFont.truetype(face, 42*K), fill=255, anchor='mm')
ax, ay, bx, by = c, s, -0.664, 0.748            # the screen's own across and down
det = ax*by - bx*ay
W, H = box[2]-box[0], box[3]-box[1]; ox, oy = cx-box[0], cy-box[1]
A = (by/det*K, -bx/det*K, 150*K - (by*ox - bx*oy)/det*K, -ay/det*K, ax/det*K, 45*K - (-ay*ox + ax*oy)/det*K)
word = word.filter(ImageFilter.GaussianBlur(K*0.7)).transform((W, H), Image.AFFINE, A, Image.BICUBIC)
m.paste(Image.new('RGB', (W, H), (22, 22, 22)), box[:2], word)
# the picked day, 7, in ink too, on the lilac the app gives it
q = np.asarray(m).astype(float).copy(); px, py = (1500+172)*m.width/3600, (900+272)*m.height/2400; rr = 22*m.width/3600
yy, xx = np.mgrid[0:m.height, 0:m.width]; far = np.hypot(xx-px, yy-py); disc = far < rr
base = np.median(q[(far > rr) & (far < rr*1.12)], axis=0); t7 = ((q[disc][:, 1]-base[1]-8)/(q[disc][:, 1].max()-base[1]-8)).clip(0, 1)[:, None]
q[disc] = q[disc]*(1-t7) + 22*t7
edge = (far < rr*1.3) & (q[..., 2]-q[..., 1] > 22) & (q[..., 1] > 90); k7 = edge[..., None]*np.clip((lilac/base), 1, 2)
q = np.where(k7 > 0, np.minimum(q*np.maximum(k7, 1), lilac), q)
m = Image.fromarray(q.clip(0, 255).astype('uint8'))
m.resize((3600, 2400), Image.LANCZOS).save(f'{out}/cover.jpg', quality=90, icc_profile=icc)
m.crop((2150, 1300, 4450, 3500)).save(f'{frames}/check.png')
k = Image.open(f'{src}/KakaoTalk_20241110_130644840.jpg'); i2 = k.info.get('icc_profile')
k.convert('RGB').save(f'{out}/exhibition.jpg', quality=88, icc_profile=i2)
