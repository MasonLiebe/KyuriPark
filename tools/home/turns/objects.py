"""Seven things as the opening's machines, each on nothing, one whole turn that ends where it began:
python objects.py out=DIR [what=key,letter] [f=96] [only=0,24] [n=24] [w=720 h=720]
bird and kam are the opening's own (tools/opening/machine); letter TypeLab, key Clack, light Light Life, globe NBCUniversal, book Editorial."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); T_ = os.path.abspath(HERE + '/../..')
WHICH = next((a[5:] for a in sys.argv if a.startswith('what=')), 'key,letter,light,globe,book,kam,bird').split(','); sys.argv = [a for a in sys.argv if not a.startswith('what=')]
_f = __file__; __file__ = T_ + '/about/machine/about.py'
exec(open(__file__).read().split('GROUPS = {')[0]); __file__ = _f
N = int(get('f', 96)); I = Matrix(); T = Matrix.Translation
R = lambda a, ax: Matrix.Rotation(deg(a), 4, ax)
UP = R(90, 'X')                                                               # a flat thing stood up, its face to -y
paint('yellow', (.86, .60, .02), .4); paint('blue', (.02, .09, .55), .4); paint('paper', (.80, .79, .76), .5); paint('cyan', (.0, .30, .42), .3)
OBJ = {}
def add(g, key, me, mx=I, move=None): part(f'{g}.{key}', me); OBJ.setdefault(g, []).append((f'{g}.{key}', mx, move))
def cyc(x): return .5 - .5 * math.cos(tau_ * x)                               # 0, 1, 0 round one turn
def bump(x, at, w): d = (x - at + .5) % 1 - .5; return math.exp(-(d / w) ** 2)
def torus(r, q, m): return ring(r, r, q, m, 96, 12)                           # round x
def ball(r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=40, ring_count=20); o = bpy.context.object; me = o.data; me.materials.append(M[m])
    for q in me.polygons: q.use_smooth = True
    bpy.data.objects.remove(o); return me

if 'key' in WHICH:                                                            # Clack: a key on its switch; it is pressed twice as it turns
    press = lambda x: -.17 * (bump(x, .30, .035) + bump(x, .42, .035) + bump(x, .86, .04))
    down = lambda x: T((0, 0, press(x)))
    k_ = keycap(); big_ = Matrix.Scale(1.75, 4); add('key', 'cap', k_, T((0, 0, .12)) @ big_, down)
    add('key', 'C', letter('C', .30, .03, 'white')[0], T((0, 0, .12)) @ big_ @ T((0, .02, .315)), down)
    add('key', 'stem', slab(box_(.20, .20, .03, 3), .62, 'pin', bevel=.008), T((0, 0, .02)), down)
    add('key', 'plate', slab(box_(1.30, 1.30, .16), .055, 'silver', [box_(.66, .66, .06, 3)] + [disc(.045, 20, sx * .53, sy * .53) for sx in (-1, 1) for sy in (-1, 1)], .008), T((0, 0, -.36)))
    add('key', 'house', slab(box_(.84, .84, .10), .34, 'gun', bevel=.02), T((0, 0, -.60))); add('key', 'base', slab(box_(1.12, 1.12, .14), .05, 'satin', bevel=.008), T((0, 0, -.80)))
    for i, (sx, sy) in enumerate([(a, b) for a in (-1, 1) for b in (-1, 1)]): add('key', f'post{i}', rod(.030, 'satin'), along(Vector((sx * .47, sy * .47, -.79)), Vector((sx * .47, sy * .47, -.36)))); add('key', f'nut{i}', slab(disc(.062, 6), .05, 'pin', bevel=.006), T((sx * .53, sy * .53, -.32)))
    v = []; turns_, k2, q2 = 5, 200, 12                                      # the spring, a unit high
    for i in range(k2):
        a = tau_ * turns_ * i / (k2 - 1); c_ = Vector((.27 * math.cos(a), .27 * math.sin(a), i / (k2 - 1)))
        for j in range(q2): b_ = tau_ * j / q2; v.append(c_ + Vector((math.cos(a) * math.cos(b_), math.sin(a) * math.cos(b_), 0)) * .030 + Z * (.030 * math.sin(b_) / .52))
    add('key', 'spring', bake(raw(v, grid(k2, q2, True) + [tuple(range(q2)), tuple(range((k2 - 1) * q2, k2 * q2))], 'copper'), 0), T((0, 0, -.34)), lambda x: Matrix.Diagonal((1, 1, .52 + press(x), 1)))

if 'letter' in WHICH:                                                         # TypeLab: a letter with its points, its handles, and the circles it was drawn from
    r_, rx, ry = letter('R', 2.15, .30, 'silver'); add('letter', 'R', r_, UP)
    pt = slab(box_(.115, .115, .012, 2), .42, 'lime', bevel=.006); P_ = [(-1, 1), (-1, -1), (-.30, -1), (.05, 1), (.99, -.96), (.30, -.02)]
    for i, (x, y) in enumerate(P_): add('letter', f'p{i}', pt, UP @ T((x * rx, y * ry, 0)))
    for i, (x, y, a, L) in enumerate(((.05, 1, 0, .62), (.99, -.96, 62, .52), (.30, -.02, 8, .62))):
        c_ = Vector((x * rx, y * ry, 0)); d_ = Vector((math.cos(deg(a)), math.sin(deg(a)), 0))
        sw = (lambda c_, i: lambda x_: UP @ T(c_) @ R(16 * math.sin(tau_ * (2 * x_ + i / 3)), 'Z') @ T(-c_) @ UP.inverted())(c_, i)
        add('letter', f'h{i}', rod(.016, 'pin'), UP @ along(c_, c_ + d_ * L), sw); add('letter', f'hb{i}', ball(.062, 'pin'), UP @ T(c_ + d_ * L), sw)
    add('letter', 'c0', torus(.47, .011, 'copper'), UP @ T((.13 * rx, .50 * ry, 0)) @ R(90, 'Y'), None)
    add('letter', 'c1', torus(1.10, .011, 'satin'), I, lambda x_: UP @ R(90, 'Y') @ R(360 * x_, 'Z') @ R(14, 'Y'))
    for i, y in enumerate((-1, 1)): add('letter', f'g{i}', rod(.009, 'satin'), UP @ along(Vector((-1.12, y * ry, 0)), Vector((1.12, y * ry, 0))))

if 'light' in WHICH:                                                          # Light Life: the head lifts and is set down on its ribbed base
    s_ = .98; nod = lambda x: T((0, 0, -.30)) @ R(13 * math.sin(tau_ * x), 'Y') @ T((0, 0, .30))
    add('light', 'case', slab(box_(1.14, 1.14, .25), .74, 'satin', [disc(.47, 72)], .02), T((0, 0, .30)) @ UP, nod)
    add('light', 'disc', drum(.468, .60, 'sun', .02), T((0, 0, .30)) @ UP, nod); add('light', 'rim', torus(.475, .016, 'silver'), T((0, -.372, .30)) @ R(90, 'Z'), nod)
    add('light', 'back', drum(.485, .03, 'gun', .008), T((0, .378, .30)) @ UP, nod); add('light', 'cap', gear(.20, 30, 'pin', .05, 6), T((0, .40, .30)) @ UP, nod)
    for i in range(9):
        q = -1 + 2 * i / 8; h_ = .50; half = .60 - .14 * abs(q) ** 2.6; add('light', f'rib{i}', slab(oblong(-half, half, .60, k=14), .034, 'gun', bevel=.007), T((0, 0, -.58 - q * .20)))
        if 0 < i < 8: add('light', f'glow{i}', slab(oblong(-half + .06, half - .06, .54, k=14), .020, 'amber'), T((0, 0, -.58 - q * .20 + .025)))
    for s in (-1, 1): add('light', f'pin{s}', drum(.052, .66, 'pin', .008), T((s * .40, 0, -.58)) @ UP)

if 'globe' in WHICH:                                                          # NBCUniversal: a globe of rings, its axis leant, driven from its foot
    lean = T((0, 0, .14)) @ R(23.4, 'Y'); G = .80; go = lambda x: lean @ R(720 * x, 'Z') @ lean.inverted()
    for i in range(9): add('globe', f'm{i}', torus(G, .0125, 'silver'), lean @ R(20 * i, 'Z'), go)
    for i, a in enumerate((-60, -40, -20, 20, 40, 60)): add('globe', f'l{i}', torus(G * math.cos(deg(a)), .0095, 'satin'), lean @ T((0, 0, G * math.sin(deg(a)))) @ R(90, 'Y'), go)
    add('globe', 'eq', gear(G + .045, 84, 'copper', .060, 0) if False else slab([((G + .07 + (.018 if (i // 2) % 2 else -.018)) * math.cos(tau_ * i / 192), (G + .07 + (.018 if (i // 2) % 2 else -.018)) * math.sin(tau_ * i / 192)) for i in range(192)], .075, 'copper', [disc(G - .012, 96)], .004), lean, go)
    add('globe', 'core', ball(.20, 'glow'), lean); add('globe', 'cage', torus(.30, .012, 'brass'), lean, lambda x: lean @ R(-720 * x, 'X') @ lean.inverted()); add('globe', 'cage2', torus(.35, .010, 'brass'), lean @ R(90, 'Z'), lambda x: lean @ R(720 * x, 'Y') @ lean.inverted())
    add('globe', 'axis', rod(.020, 'gun'), lean @ along(Vector((0, 0, -1.03)), Vector((0, 0, 1.03))))
    for s in (-1, 1): add('globe', f'cap{s}', drum(.055, .07, 'pin', .008), lean @ T((0, 0, s * 1.0)))
    v = []; k2, q2 = 60, 12
    for i in range(k2):
        a = deg(-90 + 180 * i / (k2 - 1)); 
        for j in range(q2): b_ = tau_ * j / q2; v.append(((1.0 + .024 * math.cos(b_)) * math.cos(a), .042 * math.sin(b_), (1.0 + .024 * math.cos(b_)) * math.sin(a)))
    add('globe', 'arc', bake(raw(v, grid(k2, q2, True) + [tuple(range(q2)), tuple(range((k2 - 1) * q2, k2 * q2))], 'silver'), 0), lean)
    add('globe', 'mast', rod(.045, 'satin'), along(Vector((.20, 0, -1.10)), Vector((.40, 0, -.77)))); add('globe', 'foot', drum(.50, .07, 'gun', .02), T((.12, 0, -1.13))); add('globe', 'foot2', gear(.34, 44, 'brass', .04, 6), T((.12, 0, -1.075)), lambda x: T((.12, 0, 0)) @ R(-360 * x, 'Z') @ T((-.12, 0, 0)))

if 'book' in WHICH:                                                           # Editorial: a book stood open right round its spine; the leaves breathe
    PW, PH = .86, 1.50
    def page(m, holes=()): o_ = [(x + PW / 2 + .07, y) for x, y in box_(PW, PH, .025, 3)]; return slab(o_, .016, m, holes, .003)
    cx = PW / 2 + .07
    ray = [[(cx + x * math.cos(a) - y * math.sin(a), .30 + x * math.sin(a) + y * math.cos(a)) for x, y in oblong(.10, .27, .034)] for a in [tau_ * i / 12 for i in range(12)]]
    bars = [oblong(cx - .30, cx + .30 - .11 * i, .050, -.18 - .11 * i) for i in range(4)]
    dots = [disc(.052 - .006 * abs(j - 2), 20, cx - .26 + .13 * i, -.42 + .21 * j) for i in range(5) for j in range(5)]
    rings_ = [[(cx + r * math.cos(a), .22 + r * math.sin(a)) for a in lin(.35, 2.6, 24)] + [(cx + (r - .035) * math.cos(a), .22 + (r - .035) * math.sin(a)) for a in lin(2.6, .35, 24)] for r in (.14, .22, .30)]
    def big(ch):
        me, mx_, my_ = letter(ch, .78, .030, 'gun'); return me
    kinds = [('red', ray + bars), ('silver', ()), ('blue', dots), ('paper', ()), ('yellow', rings_ + bars), ('silver', ray), ('red', ()), ('paper', dots), ('blue', bars), ('silver', ())]
    made = {}
    for i, (m, h_) in enumerate(kinds):
        a = 36 * i; mv = (lambda a, i: lambda x: R(9 * math.sin(tau_ * (x + i / 5)), 'Z'))(a, i)
        add('book', f'p{i}', page(m, h_), R(a, 'Z') @ UP, mv)
        if not h_:
            for s in (0, 1): add('book', f't{i}.{s}', big('KTGAR'[i % 5]), R(a, 'Z') @ UP @ T((cx, 0, 0)) @ R(180 * s, 'Y'), mv)
    add('book', 'spine', rod(.032, 'gun'), along(Vector((0, 0, -.84)), Vector((0, 0, .84))))
    for i in range(9): add('book', f'r{i}', torus(.075, .015, 'pin'), T((0, 0, -.64 + .16 * i)) @ R(90, 'Y'))
    for s in (-1, 1): add('book', f'n{s}', gear(.10, 18, 'pin', .05, 0), T((0, 0, s * .82)))

VIEW = dict(key=(26, .92, .10), letter=(8, .84, 0), light=(9, .98, .10), globe=(7, .84, .02), book=(13, .98, 0), kam=(22, .92, 0), bird=(16, .60, -.05))   # looked down on by, size, up
START = dict(key=28, letter=-24, light=24, globe=0, book=14, kam=20, bird=-28)
TOP = min((linkage(tau_ * i / 360)[0], tau_ * i / 360) for i in range(360))[1]


def state(g, x):
    out = {}; tip, size, up = VIEW[g]; W_ = T((0, 0, up)) @ R(tip, 'X') @ Matrix.Scale(size, 4) @ R(START[g] + 360 * x, 'Z')
    if g == 'bird': bird(TOP + tau_ * 6 * x, 0, out); W_ = W_ @ R(16, 'X') @ T((.25, 0, -.05))
    elif g == 'kam':
        o_ = .62 * smooth(cyc(x) * 1.5 - .3); kam(lambda k: o_, 0, out)
        for k in range(3): out[f'gim{k}'] = T((0, 0, -.05)) @ Matrix.Rotation(tau_ * x * (1, -1, 1)[k] + k, 4, 'XYZ'[k]) @ R(90 * (k == 2), 'Y')
    else:
        for key, mx, mv in OBJ[g]: out[key] = (mv(x) @ mx) if mv and key != 'key.spring' else mx @ mv(x) if mv else mx
    return {k: W_ @ m for k, m in out.items()}, W_


sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.cycles.samples = int(get('n', 24)); sc.render.use_persistent_data = True
sc.render.use_motion_blur = False; w.node_tree.nodes['Background'].inputs[1].default_value = 1.15
area((-1.5, 4, 4.5), (0, 0, .2), 2, 380); area((5, -1.5, 2.5), (0, 0, 0), .7, 170, (1, .93, .82), 6); area((-5, -3, 1), (0, 0, 0), .6, 190, (.86, .92, 1), 6)
area((0, -6, 5), (0, 0, 0), 5, 200, sy=.8); area((1, -5, -4), (0, 0, 0), 3, 110, (1, .9, .8)).visible_glossy = False
cam = sc.camera; cam.location = (0, -12, 0); cam.data.lens = get('lens', 146)
import time
for g in WHICH:
    os.makedirs(f"{A['out']}/{g}", exist_ok=True)
    for i in ([int(v) for v in A['only'].split(',')] if 'only' in A else range(N)):
        f = f"{A['out']}/{g}/{i:03d}.png"
        if os.path.exists(f): continue
        t0 = time.time(); u = i / N; s, W_ = state(g, u if g in ('bird', 'kam') else u - .78 * math.sin(tau_ * u) / tau_)  # most frames where its face is seen: the page turns it evenly through them
        for k, o in PARTS.items():
            on = k in s; o.hide_render = not on
            if on: o.matrix_world = s[k]
        lo.hide_render = g not in ('kam', 'globe'); lo.location = W_ @ Vector((0, 0, .14 if g == 'globe' else -.05)); gb.inputs['Emission Strength'].default_value = 7 if g == 'kam' else 5; lampl.energy = 14 if g == 'kam' else 6
        sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True); print('done', g, i, round(time.time() - t0, 2), flush=True)
