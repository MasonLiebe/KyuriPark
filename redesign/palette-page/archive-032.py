# Archive's 032 with the cover's own label (pictures.py): "See Oct 7" and the 7 in ink on the lilac; the rest of the graded
# picture stays as it is. python archive-032.py <11772826.jpg> <cover.jpg> <032.jpg> (run once, on the committed picture)
import sys
import numpy as np
from PIL import Image, ImageFilter
orig, sofa, path = sys.argv[1:4]
box = (1600, 0, 4960, 4667); k = 3600/7000
o = Image.open(orig).convert('RGB').resize((3600, 2400), Image.LANCZOS)
cut = lambda i: i.crop(tuple(round(v*k) for v in box)).resize((1600, 2222), Image.LANCZOS)
was, now = (np.asarray(cut(i)).astype(float) for i in (o, Image.open(sofa).convert('RGB')))
old = Image.open(path); g = np.asarray(old.convert('RGB')).astype(float)
near = np.zeros(g.shape[:2], bool); near[1040:1240, 680:920] = True
diff = (np.abs(now-was).max(2) > 14) & near
m = Image.fromarray((diff*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
a = (np.asarray(m)/255.)[..., None]
lil = (abs(was-np.array([200, 179, 244])).max(2) < 22) & near
gain = np.median(g[lil], 0)/np.median(was[lil], 0)
new = g*(1-a) + (now*gain).clip(0, 255)*a
im = Image.fromarray(new.clip(0, 255).astype('uint8'))
im.save(path, quality=92, subsampling=0, **({'icc_profile': old.info['icc_profile']} if 'icc_profile' in old.info else {}))
im.resize((576, 800), Image.LANCZOS).save(path.replace('.jpg', '-small.jpg'), quality=88)
print('changed', int((a > .1).sum()), 'lilac', int(lil.sum()), gain)
