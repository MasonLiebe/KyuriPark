"""Home's hero: the persimmon whole (frame 0) to pulled apart along its axis (last), clear behind, lit for white paper.
The machine is the opening's (tools/opening/machine/mech.py). One render at a time on this Mac (mech.py holds the lock).
python apart.py out=DIR [cut=tall] [only=0,12] [n=32] [w=2000 h=1250 | cut=tall w=900 h=1110]
Then python pack.py DIR OUT: crops what is never used and writes the site's frames."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); T_ = HERE + '/../opening/machine/'
os.environ['TIMES'] = open(T_ + 'times.txt').read().strip()
_file, __file__ = __file__, T_ + 'mech.py'
exec(open(__file__).read().split('# -- the film')[0]); __file__ = _file
TALL = A.get('cut') == 'tall'; COUNT = 49


def place(loc, rot, size, order='XYZ'): return Matrix.Translation(loc) @ Euler([deg(v) for v in rot], order).to_matrix().to_4x4() @ Matrix.Scale(size, 4)
def mix(a, b, k): return a + (b - a) * k


SLIDE = {'stem': 3.0, 'stemcap': 3.4, 'leaf': 2.45, 'vein': 2.45, 'lp': 2.45, 'crown': 1.82, 'shell': 1.12, 'ss': 1.12, 'sm': 0, 'sb': -1.10, 'shelb': -1.10, 'arm': -1.68, 'hinge': -2.0, 'foot': -2.45}
def fruit(R_, e, open_, t, out):
    q = {}; kam(open_, t, q)
    for k, m_ in q.items():
        if e and k == 'mast': m_ = Matrix.Translation((0, 0, .15)) @ Matrix.Diagonal((.35, .35, 1 + 3.5 * e, 1)) @ Matrix.Translation((0, 0, -.15)) @ m_
        elif e: m_ = Matrix.Translation((0, 0, SLIDE.get(k, SLIDE.get(k.rstrip('0123456789'), 0)) * e)) @ m_
        out[k] = R_ @ m_


def state(i):
    out = {}; u = i / (COUNT - 1); lie, e = smooth(min(1, u / .62)), smooth(max(0, (u - .12) / .88))
    if TALL: R_ = place((0, 0, mix(0, -.17, e)), (mix(30, 27, lie), mix(-7, -13, lie), mix(20, 74, u)), mix(1.22, .64, e), 'ZXY')   # pulled apart upwards
    else: R_ = place((-.34 * e, 0, mix(.16, .30, lie)), (mix(30, 34, lie), mix(-7, 79, lie), mix(20, 74, u)), mix(.92, .68, e), 'ZXY')
    fruit(R_, e, lambda k: 0, u * 2.2, out); out['*'] = (mix(3, 7, e), R_ @ Vector((0, 0, -.05))); return out


back = w.node_tree.nodes['Background']; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
# a white room with dark flags, so that bright metal keeps its edges on paper
e = r_.color_ramp.elements
for q, (p, v) in zip(e, [(0, .55), (.26, .72), (.40, .16), (.47, .05), (.53, .60), (.68, 1.0), (.84, 1.25), (1, .9)]): q.position = p; q.color = (v, v, v * 1.01, 1)
back.inputs[1].default_value = get('env', .9)
LIT = [area((-3, -4, 5), (0, 0, 0), 2.2, 330, (1, .98, .95)), area((5, -1.5, 2.5), (0, 0, 0), .7, 130, (1, .95, .88), 6), area((-5, 1, 1), (0, 0, 0), .8, 130, (.9, .95, 1), 6)]
for k in range(8): PARTS[f'arm{k}'].data.materials[0] = M['satin']
if TALL: sc.camera.data.lens = get('lens', 85)
frames = [int(v) for v in A['only'].split(',')] if 'only' in A else range(COUNT); os.makedirs(A['out'], exist_ok=True)
for i in frames:
    f = f"{A['out']}/{i:03d}.png"
    if os.path.exists(f): continue
    a = state(i); lamp = a.pop('*', None)
    for k, o in PARTS.items():
        o.hide_render = k not in a
        if k in a: o.location, o.rotation_quaternion, o.scale = a[k].decompose()
    lo.hide_render = not lamp
    if lamp: gb.inputs['Emission Strength'].default_value = lamp[0]; lampl.energy = lamp[0] * 2.2; lo.location = lamp[1]
    sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True)
