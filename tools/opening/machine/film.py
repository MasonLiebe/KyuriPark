"""The film as the site would play it, without its words (the page sets them): python film.py SCRATCH wide|tall OUT.mp4
drama.py's frames in SCRATCH/fin-wide (2880x1800) or fin-tall (1040x2250); the star's in SCRATCH/star-60 (star.py sixty), each named by this film's own count."""
import os, sys, math, subprocess, functools
from multiprocessing import Pool
import numpy as np
from PIL import Image
import imageio_ffmpeg
from scipy.ndimage import gaussian_filter
S, cut, out = sys.argv[1:4]; W, H = (2880, 1800) if cut == 'wide' else (1040, 2250); U = W / 1440 if cut == 'wide' else H / 900
here = os.path.dirname(os.path.abspath(__file__)); FPS = 60; D = 10 / 24; BURST = float(open(here + '/times.txt').read().split(',')[-1]) + D; END = round((142 / 24 + D) * FPS)
smooth = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
F32 = np.float32


@functools.lru_cache(12)
def ghost(j):
    a = np.asarray(Image.open(f'{S}/fin-{cut}/all-{j:03d}.png'), F32) / 255; t = j / FPS
    return a[..., :3] ** F32(2.2) * a[..., 3:] * F32(smooth((t - 1.40) / .2) * smooth((2.42 - t) / .3))


def up(g): return np.stack([np.asarray(Image.fromarray(g[..., c].astype(F32)).resize((W, H), Image.BICUBIC)) for c in range(3)], -1)


def frame(i):
    t = i / FPS; lin = np.zeros((H, W, 3), F32); f = f'{S}/fin-{cut}/all-{i:03d}.png'
    if os.path.exists(f):
        a = np.asarray(Image.open(f), F32) / 255; rgb, a = a[..., :3] ** F32(2.2) * a[..., 3:], a[..., 3:]; trail = np.zeros_like(rgb)
        for j in range(math.ceil(1.46 * FPS), i):                             # the exposures left behind, going out
            at = j / FPS
            if j % 5 or not 1.46 < at < 2.36: continue
            w = .46 * math.exp(-((t - at) / .34) ** 1.6)
            if w > .01: trail = 1 - (1 - trail) * (1 - ghost(j) * F32(w))
        lin = rgb + trail * (1 - a)
        if t > 3.45:                                                          # the lamp's glow through the joints
            k = smooth((t - 3.45) / .3); q = 8 if cut == 'wide' else 10; h, w = H // q, W // q
            hot = (np.clip(lin, 0, 1) ** 2).reshape(h, q, w, q, 3).mean((1, 3))
            for r, v in ((6, .40), (24, .38)): lin = lin + up(gaussian_filter(hot, (r * 4 * U / q, r * 4 * U / q, 0))) * np.array((1, .74, .5), F32) * F32(v * k)
        lin = lin * F32(smooth((t + .06) / .16))
    img = np.clip(lin, 0, 1) ** F32(1 / 2.2)
    if t >= BURST:                                                            # the star comes from the lamp, the machine lost in its light
        star = Image.open(f'{S}/star-60/{i:04d}.png').convert('RGB')
        star = star.resize((W, H), Image.LANCZOS) if cut == 'wide' else star.crop(((3600 - W) // 2, 0, (3600 + W) // 2, H))
        img = 1 - (1 - np.asarray(star, F32) / 255) * (1 - img * F32(1 - smooth((t - BURST) / .19)))
    if t < 5.08: img = img + ((np.random.default_rng(i).random((H, W, 1)) - .5) / 255).astype(F32)
    return img


def raw(i): return (np.clip(frame(i), 0, 1) * 255 + .5).astype(np.uint8).tobytes()


if __name__ == '__main__':
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-crf', '14', '-preset', 'medium', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(5) as pool:
        for b in pool.imap(raw, range(END), chunksize=4): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
