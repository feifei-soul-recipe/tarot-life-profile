"""傘布上的水珠：會接起來的一小塊。R、G 是法線，B 是哪裡有水"""
import numpy as np, sys
from PIL import Image
N, MM = 512, 450.0; rng = np.random.default_rng(22); px = MM / N; H = np.zeros((N, N), 'f4'); occ = np.zeros((N, N), bool)
def drop(x, y, r, e=1.0, a=0.0, wob=0.0, k=.42):
    m = int(r * 1.7 * max(e, 1) / px) + 2; ix, iy = int(x / px), int(y / px); X, Y = np.meshgrid(np.arange(ix - m, ix + m + 1), np.arange(iy - m, iy + m + 1)); dx, dy = X * px + px / 2 - x, Y * px + px / 2 - y; c, s = np.cos(a), np.sin(a); u, v = (dx * c + dy * s) / e, -dx * s + dy * c; t = np.arctan2(v, u); q = np.hypot(u, v) / (r * (1 + wob * np.sin(t * 2 + a * 3) + wob * .6 * np.sin(t * 3 + a * 7))); h = np.where(q < 1, k * r * np.sqrt(np.maximum(0, 1 - q ** 2.6)), 0); return X % N, Y % N, h
def put(x, y, r, gap, **o):
    X, Y, h = drop(x, y, r + gap, **o)
    if (occ[Y, X] & (h > 0)).any(): return False
    X, Y, h = drop(x, y, r, **o); H[Y, X] = np.maximum(H[Y, X], h); occ[Y, X] |= h > 0; return True
def many(n, lo, hi, gap, e=(1, 1.15), wob=.05):
    c = 0
    for _ in range(n * 5):
        r = lo + (hi - lo) * rng.random() ** 2.2
        if put(rng.random() * MM, rng.random() * MM, r, gap, e=rng.uniform(*e), a=rng.random() * 6.28, wob=wob * rng.random()): c += 1
        if c >= n: break
many(16, 5.5, 8.5, 2.5, (1.0, 1.35), .10); many(60, 3.2, 5.2, 1.6, (1, 1.25), .08); many(340, 1.7, 3.0, .7); many(1500, .95, 1.6, .35); many(2600, .6, .95, .2)
from scipy.ndimage import gaussian_filter
S = gaussian_filter(H, .55, mode='wrap'); gx, gy = (np.roll(S, -1, 1) - np.roll(S, 1, 1)) / (2 * px), (np.roll(S, -1, 0) - np.roll(S, 1, 0)) / (2 * px); n = np.stack([-gx, -gy, np.ones_like(gx)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); B = np.clip(gaussian_filter((H > .05).astype('f4'), .5, mode='wrap'), 0, 1); im = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, B], 2); Image.fromarray((im * 255 + .5).astype('u1')).save(sys.argv[1], quality=84, subsampling=0, optimize=True); print('蓋住', round(float((H > 0).mean()), 3))
