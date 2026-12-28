"""濕地板的細節：水泥磨掉一層以後露出來的小石子、砂粒、氣孔。四邊接得起來。
輸出 grit.jpg：R G 是法線（x、z），B 是高低。一張貼 0.62 公尺。
用法：python grit.py 輸出資料夾"""
import sys, numpy as np, cv2
N, L = 768, 0.62; mm = N / (L * 1000); rng = np.random.default_rng(22); out = sys.argv[1]
fx = np.fft.fftfreq(N)[:, None] * N; fy = np.fft.fftfreq(N)[None] * N; fr = np.hypot(fx, fy); fr[0, 0] = 1
def cloud(b, lo, hi, seed):
    """四邊接得起來的雜訊；lo、hi 是一張裡面有幾個起伏"""
    r = np.random.default_rng(seed); s = np.fft.fft2(r.standard_normal((N, N))) * fr ** (-b / 2) * (fr >= lo) * (fr <= hi); f = np.real(np.fft.ifft2(s)); return (f - f.mean()) / f.std()
h = np.zeros((N, N)); worn = np.clip(0.55 + 0.42 * cloud(2.4, 2, 30, 1), 0, 1)               # 磨損的地方石子露得多
def stones(cell, r0, r1, tall, seed, thin):
    r = np.random.default_rng(seed); n = int(round(L * 1000 / cell)); c = N / n; k = np.zeros((N, N)); m = int(np.ceil(r1 * mm)) + 2; g = np.arange(-m, m + 1); Y, X = np.meshgrid(g, g, indexing='ij')
    for i in range(n):
        for j in range(n):
            if r.random() < thin: continue
            y, x = (i + 0.15 + 0.7 * r.random()) * c, (j + 0.15 + 0.7 * r.random()) * c; iy, ix = int(y), int(x); a = r.random() * 6.283; e = 0.62 + 0.38 * r.random(); R = (r0 + (r1 - r0) * r.random() ** 1.6) * mm
            u = (X - (x - ix)) * np.cos(a) + (Y - (y - iy)) * np.sin(a); v = (-(X - (x - ix)) * np.sin(a) + (Y - (y - iy)) * np.cos(a)) / e
            t = np.arctan2(v, u); q = np.hypot(u, v) / (R * (1 + 0.10 * np.sin(t * 3 + r.random() * 6) + 0.07 * np.sin(t * 5 + r.random() * 6))); b = np.clip(1 - q ** 2.6, 0, 1) ** 0.62 * tall * (0.45 + 0.75 * r.random())
            yy = (iy + g) % N; xx = (ix + g) % N; w = worn[iy % N, ix % N]; s = k[np.ix_(yy, xx)]; k[np.ix_(yy, xx)] = np.maximum(s, b * np.clip(w * 1.5 - 0.25, 0, 1))
    return k
big = stones(9.5, 2.1, 4.9, 1.15, 5, 0.22); small = stones(3.9, 0.8, 1.9, 0.55, 6, 0.15)
h = np.maximum(big, small) + 0.42 * worn * 0 + 0.105 * cloud(0.9, 60, 384, 7) + 0.16 * cloud(2.2, 4, 90, 8)
pit = np.zeros((N, N)); r = np.random.default_rng(9)                                          # 氣孔
for _ in range(620):
    R = (0.7 + 2.1 * r.random() ** 2.2) * mm; y, x = r.random(2) * N; m = int(R) + 3; g = np.arange(-m, m + 1); Y, X = np.meshgrid(g, g, indexing='ij'); d = np.hypot(X, Y * (0.8 + 0.4 * r.random())) / R; b = np.clip(1.15 - d, 0, 1) ** 0.6; iy = (int(y) + g) % N; ix = (int(x) + g) % N; pit[np.ix_(iy, ix)] = np.maximum(pit[np.ix_(iy, ix)], b * min(1.6, 0.5 + R / mm * 0.4))
h = h - pit * 0.75; h = np.real(np.fft.ifft2(np.fft.fft2(h) * np.exp(-(fr / 330.0) ** 4)))     # 最細的一層收掉，才不會閃
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * mm; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * mm      # 高低的單位是公釐，所以斜率就是真的斜率
s = 0.85; nx, ny = -gx * s, -gy * s; l = np.sqrt(nx ** 2 + ny ** 2 + 1); nx /= l; ny /= l; lo, hi = np.percentile(h, [0.3, 99.7]); z = np.clip((h - lo) / (hi - lo), 0, 1)
im = np.stack([z, ny * 0.5 + 0.5, nx * 0.5 + 0.5], -1); cv2.imwrite(out + '/grit.jpg', np.uint8(np.round(im * 255)), [cv2.IMWRITE_JPEG_QUALITY, 86, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print('坡度', np.abs(gx).mean().round(3), '高低', lo.round(2), hi.round(2), '平均', z.mean().round(3), z.std().round(3))
