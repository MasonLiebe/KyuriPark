"""Home's film: the five things in turn. Each spins in fast, winds down like a top to a slow turn facing us, then is spun up and gives way to the next at the peak.
python film.py out=DIR [n=40] [w=1728 h=1728] [only=0,300] writes DIR/raw/*.png (one thing each, on nothing), DIR/frames/*.png (on white) and DIR/film.json; then node film.mjs DIR.
Nothing in it may look like a stutter: 60 frames a second all through, each drawn for its own moment and blurred over the whole of it (the peak is 20 degrees a frame),
and never so slow that it seems to stand (27 degrees a second at the least; at 11 the user found it tiresome). What moves in a thing (wings, rings, spring) keeps its own even pace."""
import json, os, sys
sys.argv += [a for a in ('what=bird,letter,light,key,book', 'f=1', 'n=40') if not any(b.startswith(a.split('=')[0] + '=') for b in sys.argv)]
if not any(a.startswith('w=') for a in sys.argv): sys.argv += ['w=1728', 'h=1728']
HERE_ = os.path.dirname(os.path.abspath(__file__)); __file__ = HERE_ + '/objects.py'
exec(open(__file__).read().split('import time\nfor g in WHICH:')[0])
import time
from PIL import Image
ORDER, FPS = ['bird', 'letter', 'light', 'key', 'book'], 60   # after the exec: objects.py has its own FPS
FIRST, STAY, CHANGE, FROM, TO = 1.0, 2.0, 1.0, .32, .66   # seconds; when in a change one melts into the next
SLOW, FAST, RISE, FALL = .075, 3.3, .34, .20   # turns a second at the least, and more at the peak; seconds to it, and how long the winding down is
INNER, BEATS, SHUTTER = .11, 1.6, 1.0
EVEN = dict(bird=.012, letter=-.041, light=-.136, key=0, book=.053)   # up or down, for each one's middle to be the frame's
BEST = dict(bird=.0375, letter=.025, light=-.047, key=0, book=0)   # the turn in the middle of each one's stay
clamp_ = lambda v: min(1, max(0, v)); ease_ = lambda v: clamp_(v) ** 2 * (3 - 2 * clamp_(v))
PEAK = CHANGE * (FROM + TO) / 2   # the melt's middle, where the spin is at its fastest


def speed(t):
    """Turns a second, t seconds into a change (its rest follows it, to the next change)."""
    s_ = t - PEAK; return SLOW + FAST * (ease_(1 + s_ / RISE) if s_ < 0 else (1 + s_ / FALL) * math.exp(-s_ / FALL))


DT, SUMS = 1 / 1920, {}


def run(i):
    """Turns made by thing i, at steps of DT from CHANGE before its rest to CHANGE after it."""
    if i in SUMS: return SUMS[i]
    stay = chapters[i]['change'] - chapters[i]['rest']; P = CHANGE + STAY; out, at = [0.], 0.
    for n in range(round((2 * CHANGE + stay) / DT) + 8):
        s_ = (n + .5) * DT - CHANGE
        if s_ < 0: v = speed(CHANGE + s_)
        elif s_ >= stay: v = speed(s_ - stay)
        else:
            m = ease_(s_ / stay) if stay < STAY else 0; v = speed(CHANGE + s_) * (1 - m) + speed(P - (stay - s_)) * m
        at += v * DT; out.append(at)
    SUMS[i] = out; return out


chapters, at_ = [], 0
for i, g in enumerate(ORDER):
    stay = STAY if i else FIRST; chapters.append(dict(thing=g, rest=at_, change=at_ + stay, next=at_ + stay + CHANGE * (FROM + TO) / 2)); at_ += stay + CHANGE
LONG = at_


def turn_of(i, t):
    """The turn of thing i, t seconds from its rest's start: below 0 it is coming."""
    c = chapters[i]; o = run(i); at = lambda s_: o[min(len(o) - 1, max(0, round((s_ + CHANGE) / DT)))]
    return BEST[c['thing']] + at(t) - at((c['change'] - c['rest']) / 2)


def shares(t):
    """What is seen at t: [(thing, seconds from its rest, share)], and the scale."""
    i = max(k for k, c in enumerate(chapters) if t >= c['rest'] - 1e-9); c = chapters[i]; k = (t - c['change']) / CHANGE
    if k <= 0: return [(i, t - c['rest'], 1)], 1
    m = ease_((k - FROM) / (TO - FROM)); j = (i + 1) % len(ORDER)
    return [p for p in ((i, t - c['rest'], 1 - m), (j, (k - 1) * CHANGE, m)) if p[2] > .002], 1 - .05 * math.sin(math.pi * k) ** 2


def places(i, t, s):
    g = ORDER[i]; q = {}; tip, size, up = VIEW[g]; W_ = Matrix.Scale(s, 4) @ T((0, 0, up + EVEN[g])) @ R(tip, 'X') @ Matrix.Scale(size, 4) @ R(START[g] + 360 * turn_of(i, t), 'Z'); p = INNER * t
    if g == 'bird': bird(TOP + tau_ * BEATS * t, 0, q); W_ = W_ @ R(16, 'X') @ T((.45, 0, -.05))
    else:
        for key, mx, mv in OBJ[g]: q[key] = (mv(p) @ mx) if mv and key != 'key.spring' else mx @ mv(p) if mv else mx
    return {k: W_ @ m for k, m in q.items()}


out_ = A['out']; os.makedirs(out_ + '/raw', exist_ok=True); os.makedirs(out_ + '/frames', exist_ok=True)
json.dump(dict(seconds=LONG, chapters=chapters), open(out_ + '/film.json', 'w'), indent=1); count = round(LONG * FPS); print('frames', count, flush=True)
cam.data.lens = 168   # close: a thing at its widest all but fills the frame, so its pixels go to the thing
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 1; sc.render.motion_blur_position = 'START'
lo.hide_render = True; gb.inputs['Emission Strength'].default_value = 5; lampl.energy = 6


def draw(n_, i, t, s):
    f = f'{out_}/raw/{n_:05d}-{ORDER[i]}.png'
    if os.path.exists(f): return f
    a, b = places(i, t, s), places(i, t + SHUTTER / FPS, s)
    for k, o in PARTS.items():
        o.animation_data_clear(); o.hide_render = k not in a
        if k not in a: continue
        q0 = None
        for fr, m_ in ((10, a[k]), (11, b[k])):
            l_, q_, s_ = m_.decompose()
            if q0 and q0.dot(q_) < 0: q_.negate()
            q0 = q_; o.location, o.rotation_quaternion, o.scale = l_, q_, s_
            for name in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(name, frame=fr)
    sc.frame_set(10); sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True); return f


for n_ in ([int(v_) for v_ in A['only'].split(',')] if 'only' in A else range(count)):
    f = f'{out_}/frames/{n_:05d}.png'
    if os.path.exists(f): continue
    t0 = time.time(); parts, s = shares(n_ / FPS); sheet = None
    for i, t, share in parts:
        im = Image.open(draw(n_, i, t, s)).convert('RGBA'); on = Image.new('RGBA', im.size, 'white'); on.alpha_composite(im); on = on.convert('RGB')
        sheet = on if sheet is None else Image.blend(sheet, on, share)
    sheet.save(f + '.part', 'PNG', compress_level=1); os.replace(f + '.part', f); print('done', n_, [ORDER[p[0]] for p in parts], round(time.time() - t0, 2), flush=True)
