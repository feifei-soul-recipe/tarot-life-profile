"""葉子的貼圖：一張 1024×512，每一種葉子兩片。顏色、葉脈的凹凸、粗糙，還有沾在上面的雨珠"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
D = HERE + '/out/t/'; W, H = 1024, 512; S = 2; w, h = W * S, H * S; r = np.random.default_rng(8)
hx = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mx = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
def noise(ny, nx, fy, fx, seed): q = np.random.default_rng(seed).random((max(2, int(fy) + 3), max(2, int(fx) + 3))); from scipy.ndimage import zoom; z = zoom(q, (ny / (q.shape[0] - 2), nx / (q.shape[1] - 2)), order=3, mode='nearest')[:ny, :nx]; return np.pad(z, ((0, ny - z.shape[0]), (0, nx - z.shape[1])), mode='edge')
C = np.zeros((h, w, 3)) + hx('#3c5a34'); Ht = np.zeros((h, w)); R = np.full((h, w), .5); A = np.ones((h, w)); REG = {}
def put(name, x, y, cw, ch, f):
    x0, y0, a, b = x * S, y * S, cw * S, ch * S; t, s = np.meshgrid(np.linspace(1, 0, b), np.linspace(-1, 1, a), indexing='ij'); c, z, ro, al = f(s, t, b, a); C[y0:y0 + b, x0:x0 + a] = c; Ht[y0:y0 + b, x0:x0 + a] = z; R[y0:y0 + b, x0:x0 + a] = ro; A[y0:y0 + b, x0:x0 + a] = al; REG[name] = (x / W, y / H, (x + cw) / W, (y + ch) / H)
def snake(seed):
    def f(s, t, b, a):
        q = noise(b, a, 62, 2, seed) * .62 + noise(b, a, 120, 6, seed + 1) * .30 + noise(b, a, 14, 1, seed + 2) * .28; k = st(.50, .70, q) * .92; fib = noise(b, a, 6, 90, seed + 3); c = mx(hx('#8fa07c') + 0 * s[..., None], hx('#2f4a32'), k); c = c * (.86 + .28 * fib[..., None]); e = st(.76, .86, np.abs(s) + (noise(b, a, 40, 2, seed + 4) - .5) * .05); c = mx(c, hx('#c2b465') * (.85 + .3 * fib[..., None]), e); c = mx(c, hx('#6b5a35') + 0 * c, st(.965, 1, t) * .8); return c, (fib - .5) * 1.4 + (1 - np.abs(s) ** 3) * .8 - k * .4, .40 + .16 * fib, np.clip(.45 + 1.6 * t, 0, 1)
    return f
def aspi(seed):
    def f(s, t, b, a):
        v = np.abs(((s * 9 + .5) % 1) - .5) * 2; ve = st(.72, 1, v); mid = np.exp(-(s / .035) ** 2); fib = noise(b, a, 8, 120, seed); n = noise(b, a, 12, 4, seed + 1); c = mx(hx('#2b4f2b') + 0 * s[..., None], hx('#4a7a3c'), np.clip(n * .8 + .1, 0, 1)); c = c * (.88 + .24 * fib[..., None]); c = mx(c, c * 1.22 + .02, ve * .5); c = mx(c, hx('#9db36a') + 0 * c, mid * .75); br = st(.90, 1.0, t + (noise(b, a, 20, 6, seed + 2) - .5) * .10) + st(.90, 1.02, np.abs(s) + (noise(b, a, 26, 2, seed + 3) - .5) * .22) * .55; c = mx(c, hx('#8a7a3e') + 0 * c, np.clip(br, 0, 1) * .8); return c, np.cos(s * 9 * np.pi * 2) * .5 - mid * 2.2 + (fib - .5) * .8, .30 + .22 * n + .15 * br, np.clip(.45 + 1.8 * t, 0, 1)
    return f
def onion(seed):
    def f(s, t, b, a):
        fib = noise(b, a, 5, 40, seed); n = noise(b, a, 14, 3, seed + 1); c = np.stack([np.interp(t, [0, .07, .16, .28, .60, .92, 1], [hx(q)[i] for q in ('#ddd8c0', '#e2e2c4', '#a9c27c', '#5f9150', '#3f7446', '#5e8648', '#a59a5c')]) for i in range(3)], 2); c = c * (.82 + .34 * fib[..., None]) * (.90 + .2 * n[..., None]); return c, (fib - .5) * 1.6, .36 + .20 * n, np.clip(.55 + 3 * t, 0, 1)
    return f
def heart(seed):
    def f(s, t, b, a):
        mid = np.exp(-(s / .03) ** 2); ph = (t * 7 - np.abs(s) * 2.2); v = np.exp(-((ph % 1 - .5) / .07) ** 2) * st(.02, .10, np.abs(s)); n = noise(b, a, 18, 12, seed); va = noise(b, a, 9, 16, seed + 1) * .7 + noise(b, a, 34, 30, seed + 2) * .3; c = mx(hx('#3b6a2f') + 0 * s[..., None], hx('#6c9a40'), n); c = mx(c, hx('#c9c468') + 0 * c, st(.57, .68, va) * .85); c = mx(c, hx('#a8c070') + 0 * c, np.clip(mid + v * .4, 0, 1) * .6); return c, -mid * 2.2 - v * 1.3 + (n - .5) * 1.2, .28 + .18 * n, np.ones_like(s)
    return f
def tom(seed):
    def f(s, t, b, a):
        mid = np.exp(-(s / .045) ** 2); ph = (t * 6 - np.abs(s) * 1.8); v = np.exp(-((ph % 1 - .5) / .09) ** 2) * st(.03, .12, np.abs(s)); n = noise(b, a, 26, 14, seed); m = noise(b, a, 60, 34, seed + 1); c = mx(hx('#2f5426') + 0 * s[..., None], hx('#5d8a3a'), np.clip(n * .7 + m * .3, 0, 1)); c = mx(c, hx('#8fae5c') + 0 * c, np.clip(mid + v * .5, 0, 1) * .6); c = mx(c, hx('#97893c') + 0 * c, st(.84, 1.0, np.abs(s) * .5 + t * .5 + (n - .5) * .3) * .6); return c, -mid * 2.4 - v * 1.8 + (m - .5) * 2.2, .58 + .16 * n, np.ones_like(s)
    return f
def stem(seed):
    def f(s, t, b, a): n = noise(b, a, 60, 8, seed); fz = noise(b, a, 160, 40, seed + 1); c = mx(hx('#4f6b2f') + 0 * s[..., None], hx('#7c8a44'), n); c = mx(c, hx('#6b4a3a') + 0 * c, st(.55, .9, 1 - t + (n - .5) * .4) * .5); return c * (.8 + .4 * fz[..., None]), (fz - .5) * 1.4, .62 + .1 * n, np.ones_like(s)
    return f
put('snake0', 0, 0, 136, 512, snake(1)); put('snake1', 136, 0, 136, 512, snake(11)); put('aspi0', 272, 0, 176, 512, aspi(21)); put('aspi1', 448, 0, 176, 512, aspi(31)); put('on0', 624, 0, 56, 512, onion(41)); put('on1', 680, 0, 56, 512, onion(51)); put('heart0', 736, 0, 224, 256, heart(61)); put('heart1', 736, 256, 224, 256, heart(71)); put('stem', 960, 0, 64, 192, stem(81))
for i in range(2): put('tom%d' % i, 960, 192 + i * 160, 64, 160, tom(91 + i * 7))
# 雨珠：大大小小，圓的比較亮、邊緣有一點影子
drop = np.zeros((h, w)); rad = np.zeros((h, w)); 
for name, dens in (('snake0', 46), ('snake1', 40), ('aspi0', 92), ('aspi1', 80), ('heart0', 66), ('heart1', 60), ('tom0', 10), ('tom1', 10)):
    a, b, c_, d = [q * k for q, k in zip(REG[name], (w, h, w, h))]
    for _ in range(dens):
        q = 2.4 + 7.5 * r.random() ** 3.2; q *= S * .62; cx, cy = r.uniform(a + q + 2, c_ - q - 2), r.uniform(b + q + 2, d - q - 2); x0, x1, y0, y1 = int(cx - q - 2), int(cx + q + 3), int(cy - q - 2), int(cy + q + 3); Y, X = np.mgrid[y0:y1, x0:x1]; e = np.hypot(X - cx, (Y - cy) * .92) / q; z = np.sqrt(np.clip(1 - e * e, 0, 1)) * q * .55; m = z > drop[y0:y1, x0:x1]; drop[y0:y1, x0:x1][m] = z[m]
k = st(0, 1.2, drop); lo = lambda q: q.reshape(H, S, W, S, *q.shape[2:]).mean((1, 3)); G = gf(Ht, .8) * 1.1 * (1 - k) + drop * 1.15; gx, gy = (np.roll(G, -1, 1) - np.roll(G, 1, 1)) * .5, (np.roll(G, -1, 0) - np.roll(G, 1, 0)) * .5; N = np.stack([-gx, gy, np.ones_like(gx)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); C = C * (1 - .22 * k[..., None]) + .05 * (np.clip(-gy, 0, 1) * k)[..., None]; R = R * (1 - k) + .12 * k; N, C, R, A = lo(N), np.clip(lo(C), 0, 1), lo(R), lo(A); N /= np.linalg.norm(N, axis=2, keepdims=True)
os.makedirs(D, exist_ok=True); Image.fromarray((np.dstack([C, A]) * 255 + .5).astype('u1')).save(D + 'leafs_a.webp', quality=84, method=6); Image.fromarray((np.stack([N[..., 0] * .5 + .5, 1 - (N[..., 1] * .5 + .5), R], 2) * 255 + .5).astype('u1')).save(D + 'leafs_n.jpg', quality=84, subsampling=0, optimize=True)
import json; json.dump(REG, open(HERE + '/leafs.json', 'w')); print(os.path.getsize(D + 'leafs_a.webp') // 1024, os.path.getsize(D + 'leafs_n.jpg') // 1024, 'KB')
Image.fromarray((np.dstack([C]) * 255).astype('u1')).save(HERE + '/lf_a.png'); Image.open(D + 'leafs_n.jpg').save(HERE + '/lf_n.png')
