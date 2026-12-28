# Adobe XD's artboards as SVG, with the words put into English: python xd.py <unzipped .xd> <words.txt> <out> [name or id ...]
# Every shape, picture and size is the file's own; only the text is replaced (words.txt: Korean = English, "|" a new
# line, **bold**). id+300 is the artboard scrolled 300 down, its fixed bars in place. A text without an English line stays as it is and is listed at the end.
import base64, copy, glob, html, json, os, re, sys

root, words, out = sys.argv[1:4]
want = sys.argv[4:]
KO = re.compile('[가-힣]')
os.makedirs(out, exist_ok=True)
EN = {}
if os.path.exists(words):
    for line in open(words):
        if ' = ' in line and KO.search(line):
            k, v = line.rstrip('\n').split(' = ', 1)
            EN[k.strip()] = v
key = lambda t: re.sub(r'\s+', ' ', t).strip()
missing = {}

index = {}
def learn(n):
    if 'id' in n: index[n['id']] = n
    for k in ('group', 'artboard'):
        for c in n.get(k, {}).get('children', []): learn(c)
res = json.load(open(f'{root}/resources/graphics/graphicContent.agc'))
for s in res['resources']['meta']['ux'].get('symbols', []): learn(s)

def color(c):
    v = c.get('value')
    if isinstance(v, int):
        a, r, g, b = v >> 24 & 255, v >> 16 & 255, v >> 8 & 255, v & 255
        return f'rgb({r},{g},{b})', a / 255
    return f'rgb({v["r"]},{v["g"]},{v["b"]})', c.get('alpha', 1)
num = lambda x: f'{x:.3f}'.rstrip('0').rstrip('.')
def matrix(t):
    return '' if not t else f' transform="matrix({",".join(num(t.get(k, d)) for k, d in zip(("a","b","c","d","tx","ty"), (1,0,0,1,0,0)))})"'

class Board:
    def __init__(self): self.defs, self.n = [], 0
    def uid(self): self.n += 1; return f'{self.pre}{self.n}'
    def paint(self, style, shape):
        f = style.get('fill') or {}
        kind = f.get('type')
        if kind == 'solid':
            c, a = color(f['color']); return f' fill="{c}"' + (f' fill-opacity="{num(a)}"' if a < 1 else '')
        if kind == 'gradient':
            g = f['gradient']; r = g['meta']['ux']['gradientResources']; i = self.uid()
            stops = ''.join(f'<stop offset="{s["offset"]}" stop-color="{color(s["color"])[0]}" stop-opacity="{num(color(s["color"])[1])}"/>' for s in r['stops'])
            if r['type'] == 'linear': self.defs.append(f'<linearGradient id="{i}" x1="{g["x1"]}" y1="{g["y1"]}" x2="{g["x2"]}" y2="{g["y2"]}">{stops}</linearGradient>')
            else: self.defs.append(f'<radialGradient id="{i}" cx="{g.get("cx",.5)}" cy="{g.get("cy",.5)}" r="{g.get("r",.5)}">{stops}</radialGradient>')
            return f' fill="url(#{i})"'
        return ' fill="none"'
    def shape(self, n):
        s, st = n['shape'], n.get('style', {})
        k = s['type']
        if k == 'rect':
            r = s.get('r'); r = r if isinstance(r, list) else [r or 0] * 4
            x, y, w, h = s['x'], s['y'], s['width'], s['height']
            r = [min(v, w / 2, h / 2) for v in r]
            if len(set(r)) == 1: geo = f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{num(r[0])}"'
            else:
                a, b, c, d = r
                geo = f'<path d="M{x+a} {y}H{x+w-b}A{b} {b} 0 0 1 {x+w} {y+b}V{y+h-c}A{c} {c} 0 0 1 {x+w-c} {y+h}H{x+d}A{d} {d} 0 0 1 {x} {y+h-d}V{y+a}A{a} {a} 0 0 1 {x+a} {y}Z"'
        elif k == 'circle': geo = f'<circle cx="{num(s["cx"])}" cy="{num(s["cy"])}" r="{num(s["r"])}"'
        elif k == 'ellipse': geo = f'<ellipse cx="{num(s["cx"])}" cy="{num(s["cy"])}" rx="{num(s["rx"])}" ry="{num(s["ry"])}"'
        elif k == 'line': geo = f'<line x1="{num(s["x1"])}" y1="{num(s["y1"])}" x2="{num(s["x2"])}" y2="{num(s["y2"])}"'
        else: geo = f'<path d="{s["path"]}"'
        f = st.get('fill') or {}
        body = ''
        if f.get('type') == 'pattern':
            uid = f['pattern']['meta']['ux']['uid']; p = f'{root}/resources/{uid}'
            i = self.uid(); self.defs.append(f'<clipPath id="{i}">{geo}/></clipPath>')
            box = {'rect': lambda: (s['x'], s['y'], s['width'], s['height']), 'circle': lambda: (s['cx']-s['r'], s['cy']-s['r'], 2*s['r'], 2*s['r']), 'ellipse': lambda: (s['cx']-s['rx'], s['cy']-s['ry'], 2*s['rx'], 2*s['ry'])}
            if k in box: x, y, w, h = box[k]()
            else:
                v = [float(q) for q in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?', s['path'])]; x, y, w, h = min(v[::2]), min(v[1::2]), max(v[::2])-min(v[::2]), max(v[1::2])-min(v[1::2])
            data = base64.b64encode(open(p, 'rb').read()).decode()
            mime = 'image/png' if open(p, 'rb').read(4) == b'\x89PNG' else 'image/jpeg'
            fit = 'none' if f['pattern']['meta']['ux'].get('scaleBehavior') == 'stretch' else 'xMidYMid slice'
            body = f'<image clip-path="url(#{i})" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="{fit}" href="data:{mime};base64,{data}"/>'
        else: body = geo + self.paint(st, s) + '/>'
        k2 = st.get('stroke') or {}
        if k2.get('type') == 'solid' and k2.get('width'):
            c, a = color(k2['color']); w = k2['width']; al = k2.get('align', 'center')
            line = f' fill="none" stroke="{c}" stroke-opacity="{num(a)}" stroke-width="{num(w * (1 if al == "center" or k == "line" else 2))}" stroke-linecap="{k2.get("cap","butt")}" stroke-linejoin="{k2.get("join","miter")}"'
            if k2.get('dash'): line += f' stroke-dasharray="{" ".join(map(str, k2["dash"]))}"'
            if al == 'inside' and k != 'line':
                i = self.uid(); self.defs.append(f'<clipPath id="{i}">{geo}/></clipPath>'); line += f' clip-path="url(#{i})"'
            if al == 'outside' and k != 'line' and f.get('type') in ('solid', 'gradient', 'pattern'): body = geo + line + '/>' + body
            elif al == 'outside': body += geo + line.replace(num(w * 2), num(w), 1) + '/>'
            else: body += geo + line + '/>'
        return body
    def text(self, n):
        st, t = n.get('style', {}), n['text']
        raw = t['rawText']; at = st.get('textAttributes', {}); font = st['font']
        size, align = font['size'], at.get('paragraphAlign', 'left')
        frame = t.get('frame', {}); area = frame.get('type') != 'positioned'
        ranged = n.get('meta', {}).get('ux', {}).get('rangedStyles') or []
        weight = lambda f: next((w for name, w in (('black', 900), ('extrabold', 800), ('semibold', 600), ('demilight', 350), ('light', 300), ('medium', 500), ('bold', 700)) if name in (str(f.get('postscriptName')) + str(f.get('style')) + str(f.get('family'))).lower().replace(' ', '')), 400)
        base = {'size': size, 'w': weight(font), 'fill': self.paint(st, None)}
        styles = []
        for r in ranged:
            c, a = color({'value': r['fill']['value'], 'mode': 'RGB'}) if isinstance(r.get('fill', {}).get('value'), int) else (None, 1)
            styles += [{'size': r['fontSize'], 'w': weight({'postscriptName': r.get('postscriptName'), 'style': r.get('fontStyle'), 'family': r.get('fontFamily')}), 'fill': f' fill="{c}"' if c else base['fill']}] * r['length']
        at_i = lambda i: styles[i] if i < len(styles) else base
        lines = [l for p in t['paragraphs'] for l in p['lines']]
        space = float(at.get('letterSpacing', 0) or 0) / 1000
        def run(s, sty, latin):
            k = 1.08 if latin else 1
            sp = f' letter-spacing="{num(space * sty["size"])}"' if space and not latin else ''
            return f'<tspan font-size="{num(sty["size"] * k)}" font-weight="{sty["w"]}"{sty["fill"]}{sp}>{html.escape(s)}</tspan>'
        anchor = {'center': 'middle', 'right': 'end'}.get(align, 'start')
        x0 = {'center': frame.get('width', 0) / 2, 'right': frame.get('width', 0)}.get(align, 0) if area else 0
        en = EN.get(key(raw))
        res = ''
        if en is not None:
            if en == '-': return ''
            y = lines[0][0]['y']; lh = at.get('lineHeight') or size * 1.45
            opts = re.match(r'\{([\d.]+)\}', en); k = 1
            if opts: k = float(opts[1]); en = en[opts.end():]
            tops = [at_i(i) for i, ch in enumerate(raw) if not ch.isspace()] or [base]
            heavy = max(tops, key=lambda s: s['w']); plain = min(tops, key=lambda s: s['w']) if len({s['w'] for s in tops}) > 1 else tops[0]
            hue = next((s for s in tops if s['fill'] != tops[-1]['fill']), None)
            for j, l in enumerate(en.split('|')):
                parts = ''
                for seg in re.split(r'(\*\*.+?\*\*|~~.+?~~|\^\^.+?\^\^)', l):
                    if not seg: continue
                    sty = dict(plain)
                    if seg[:2] == '**': seg, sty = seg[2:-2], dict(heavy, w=max(700, heavy['w']))
                    elif seg[:2] == '~~': seg, sty = seg[2:-2], dict(hue or heavy)
                    elif seg[:2] == '^^': seg, sty = seg[2:-2], dict(max(tops, key=lambda s: s['size']))
                    sty['size'] *= k
                    parts += run(seg, sty, True)
                res += f'<text x="{num(x0)}" y="{num(y + j * lh)}" text-anchor="{anchor}" xml:space="preserve">{parts}</text>'
            return res
        if KO.search(raw): missing[key(raw)] = missing.get(key(raw), 0) + 1
        for l in lines:
            if not l: continue
            parts = ''
            for sg in l:
                i = sg['from']
                while i < sg['to']:
                    j = i
                    while j < sg['to'] and at_i(j) == at_i(i): j += 1
                    parts += run(raw[i:j].replace('\n', ''), at_i(i), not KO.search(raw)); i = j
            x = x0 if (align != 'left') else l[0].get('x', 0)
            res += f'<text x="{num(x)}" y="{num(l[0]["y"])}" text-anchor="{anchor}" xml:space="preserve">{parts}</text>'
        return res
    def node(self, n):
        if n.get('visible') is False: return ''
        if n.get('type') == 'syncRef':
            src = index.get(n['syncSourceGuid'])
            if not src: return ''
            m = copy.copy(src)
            for k in ('transform', 'style'):
                if k in n: m[k] = n[k]
            if 'group' in n and n['group'].get('children'): m['group'] = n['group']
            if 'shape' in n and 'type' in n['shape']: m['shape'] = n['shape']
            return self.node(m)
        st = n.get('style', {})
        kind = n.get('type')
        if kind == 'group':
            body = ''.join(self.node(c) for c in n['group'].get('children', []))
            clip = n.get('meta', {}).get('ux', {}).get('clipPathResources')
            if clip:
                i = self.uid(); c = clip['children'][0]
                b = Board(); b.pre = i + 'x'; g = b.shape(dict(c, style={'fill': {'type': 'solid', 'color': {'value': {'r': 0, 'g': 0, 'b': 0}}}}))
                g = re.sub(r'^<(\w+) ', lambda m: f'<{m[1]}{matrix(c.get("transform"))} ', g)
                self.defs.append(f'<clipPath id="{i}">{g}</clipPath>'); body = f'<g clip-path="url(#{i})">{body}</g>'
        elif kind == 'shape': body = self.shape(n)
        elif kind == 'text': body = self.text(n)
        else: return ''
        at = matrix(n.get('transform'))
        if st.get('opacity', 1) < 1: at += f' opacity="{num(st["opacity"])}"'
        for f in st.get('filters', []):
            if f.get('visible', True) and f['type'] == 'dropShadow':
                d = f['params']['dropShadows'][0]; c, a = color(d['color']); i = self.uid()
                self.defs.append(f'<filter id="{i}" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="{d["dx"]}" dy="{d["dy"]}" stdDeviation="{d["r"]}" flood-color="{c}" flood-opacity="{num(a)}"/></filter>')
                body = f'<g filter="url(#{i})">{body}</g>'; break
        return f'<g{at}>{body}</g>' if at else body

man = json.load(open(f'{root}/manifest')); boards = []
def walk(n):
    for c in n.get('children', []):
        if c.get('path', '').startswith('artboard-'): boards.append(c)
        walk(c)
walk(man)
for i, b in enumerate(boards):
    ident = b['path'][9:17]
    for w in ([ident] if not want else [w for w in want if w.split('+')[0] == ident]):
     down = int((w + '+0').split('+')[1])
     v = b['uxdesign#bounds']
     a = json.load(open(f'{root}/artwork/{b["path"]}/graphics/graphicContent.agc'))
     B = Board(); B.pre = 'x' + ident
     art = a['children'][0]
     bg = B.paint(art.get('style', {}), None)
     body = ''.join(B.node(c) if not down or c.get('meta', {}).get('ux', {}).get('fixed') else f'<g transform="translate(0,{-down})">{B.node(c)}</g>' for c in sorted(art['artboard']['children'], key=lambda c: bool(down and c.get('meta', {}).get('ux', {}).get('fixed'))))
     h = min(v['height'], int(os.environ.get('TALL', 844)))
     svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{v["width"]}" height="{h}" viewBox="{v["x"]} {v["y"]} {v["width"]} {h}" font-family="\'Source Sans 3\',\'Apple SD Gothic Neo\'"><defs>{"".join(B.defs)}</defs><rect x="{v["x"]}" y="{v["y"]}" width="{v["width"]}" height="{v["height"]}"{bg}/>{body}</svg>'
     open(f'{out}/{w}.svg', 'w').write(svg)
     print(i, w, b['name'])
if missing: open(f'{out}/missing.txt', 'w').write('\n'.join(missing))
