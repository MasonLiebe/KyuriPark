# Out of the English research PDF: python interviews.py <Palette-User-Research-EN.pdf> <4x folder> <site> <images out>
# 1. the three interviews, each answer in parts, 1 where the PDF marks the words; 2. the three drawn faces, as SVG;
# 3. the personas' portraits; 4. the three apps' marks, off the board.
import io, sys, re, json, pymupdf
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
pdf, boards, site, pics = sys.argv[1:5]
d = pymupdf.open(pdf); out = []
clean = lambda t: re.sub(r'\s+', ' ', t.replace('\u2011', '-').replace('\u00a0', ' '))
for ps in [(6, 7), (9, 10), (12, 13)]:
    qa = []
    for i in ps:
        for b in d[i].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                for s in l['spans']:
                    t = clean(s['text'])
                    if not t.strip() or t.strip() in ('PERSONAS', 'INTERVIEW', 'NEEDS ANALYSIS'): continue
                    bold = 'Bold' in s['font']; m = re.match(r'(\d+(?:-\d)?)\.\s*(\D.*)', t) if bold else None
                    if m: qa.append([m[1], m[2].strip(), []]); continue
                    parts = qa[-1][2]
                    if parts and parts[-1][0] == int(bold): parts[-1][1] = parts[-1][1].rstrip() + ' ' + t.strip() + (' ' if t.endswith(' ') else '') if new else parts[-1][1] + t
                    else:
                        if parts and new and not parts[-1][1].endswith(' '): parts[-1][1] += ' '
                        parts.append([int(bold), t])
                    new = False
                new = True
    for q in qa: q[2][-1][1] = q[2][-1][1].rstrip()
    assert len(qa) == 11 and all(q[2] and q[1].endswith('?') for q in qa), [q[:2] for q in qa]
    out.append(qa)
whole = json.load(open(f'{site}/src/data/palette-interviews.json'))
flat = lambda q: re.sub(r'\s+', '', q[2] if isinstance(q[2], str) else ''.join(p[1] for p in q[2]))
assert [[flat(q) for q in p] for p in whole] == [[flat(q) for q in p] for p in out]
json.dump(out, open(f'{site}/src/data/palette-interviews.json', 'w'), ensure_ascii=False, indent=1)
print('marked', [sum(p[0] for q in one for p in q[2]) for one in out])
faces = []
for i in (5, 8, 11):
    svg = ''
    for g in d[i].get_drawings():
        r = g['rect']
        if r.x1 > 215 or r.x0 < 80 or r.y0 < 258 or r.y1 > 385: continue
        path = ''; at = None
        for it in g['items']:
            f = lambda p: f'{p.x-88:.2f} {p.y-261:.2f}'
            if it[0] == 'l': pts = [it[1], it[2]]; op = 'L' + f(it[2])
            elif it[0] == 'c': pts = [it[1], it[4]]; op = 'C' + ' '.join(map(f, it[2:5]))
            else: q = it[1]; path += f'M{q.x0-88:.2f} {q.y0-261:.2f}H{q.x1-88:.2f}V{q.y1-261:.2f}H{q.x0-88:.2f}Z'; continue
            if at is None or abs(at.x-pts[0].x)+abs(at.y-pts[0].y) > 0.02: path += 'M' + f(pts[0])
            path += op; at = pts[1]
        c = g['fill'] or (0, 0, 0)
        tone = '#161616' if c[2] > c[0] and c[0] < 0.3 else '#a09c9a' if max(c) < 0.1 else '#%02x%02x%02x' % tuple(round(v*255) for v in c)
        rule = ' fill-rule="evenodd"' if g.get('even_odd') else ''
        part = f'<path fill="{tone}"{rule} d="{path}"/>'
        svg = svg + part if tone == '#161616' else part + svg       # the hair under the line
    faces.append(svg)
json.dump(faces, open(f'{site}/src/data/palette-faces.json', 'w'))
for i, name in ((1, 'tom'), (2, 'allison'), (3, 'rita')):
    raw = d.extract_image(d[i].get_images()[0][0])['image']
    Image.open(io.BytesIO(raw)).convert('RGB').save(f'{pics}/{name}.jpg', quality=94)
m = Image.open(f'{boards}/../palette/Artboard 6 copy 3_4x.png').convert('RGBA'); k = Image.new('RGBA', m.size, 'black'); k.alpha_composite(m); k = k.convert('RGB'); u = m.size[0]/1817
for name, x in (('behance', 337), ('slack', 909), ('bumble', 1473)):
    k.crop(tuple(int(v*u) for v in (x-95, 440, x+95, 630))).resize((400, 400), Image.LANCZOS).save(f'{pics}/{name}.png')
