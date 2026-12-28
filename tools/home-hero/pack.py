"""The site's frames from apart.py's: python pack.py WIDE_DIR TALL_DIR
Each is cut to what is in it (its place is kept) and written to site/public/v/hero/<cut>.<hash>/, a new name whenever
one changes; their places go to site/src/data/hero.json. The wide cut comes in two sizes, for sharp screens and others."""
import glob, hashlib, io, json, os, shutil, sys
from PIL import Image
SITE = os.path.dirname(os.path.abspath(__file__)) + '/../../site/'; OUT = SITE + 'public/v/hero/'; data = {}
for name, src, k in (('wide', sys.argv[1], 1), ('small', sys.argv[1], .6), ('tall', sys.argv[2], 1)):
    files, places, key = [], [], hashlib.sha256()
    for f in sorted(glob.glob(src + '/*.png')):
        im = Image.open(f).convert('RGBA')
        if k != 1: im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        W, H = im.size; x0, y0, x1, y1 = im.getchannel('A').point(lambda a: 255 if a > 3 else 0).getbbox(); b = io.BytesIO()
        im.crop((x0, y0, x1, y1)).save(b, 'WEBP', quality=82, alpha_quality=90, method=6); files.append(b.getvalue()); places.append([x0, y0, x1 - x0, y1 - y0]); key.update(files[-1])
    d = f'{name}.{key.hexdigest()[:8]}'
    for old in glob.glob(OUT + name + '.*'): shutil.rmtree(old)
    os.makedirs(OUT + d)
    for i, b in enumerate(files): open(f'{OUT}{d}/{i:02d}.webp', 'wb').write(b)
    data[name] = dict(dir=f'/v/hero/{d}/', width=W, height=H, frames=places); print(d, len(files), sum(map(len, files)) // 1024, 'KB')
json.dump(data, open(SITE + 'src/data/hero.json', 'w')); open(SITE + 'src/data/hero.json', 'a').write('\n')
