"""紅白塑膠袋的貼圖：細細的紅直條、裝了東西被撐開的長皺褶、幾道折痕。python bagtex.py 輸出資料夾"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
N = 512; r = np.random.default_rng(8); y, x = np.mgrid[0:N, 0:N] / N; n = lambda z: (z - z.mean()) / z.std(); f = lambda a, b: n(nd.gaussian_filter(r.normal(size=(N, N)), (a, b), mode='wrap')); lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
K = 11; wob = f(90, 16) * .0016; d = np.abs(((x + wob) * K) % 1 - .5); red = np.clip((.215 - d) / .022, 0, 1); ink = np.clip(1 - .05 * np.clip(f(5, 1.2), 0, 3), 0, 1); w = np.array([.905, .890, .865]); c = np.array([.735, .085, .080]); m = (red * ink)[..., None]; a = w * (1 - m) + c * m
long = np.abs(f(70, 7)) ** .8; mid = np.abs(f(34, 11)); u = (x * 3 + y * 1.0 + .06 * f(60, 60)) % 1; v = (x * 2 - y * 2.0 + .05 * f(50, 50) + .3) % 1; fold = np.exp(-(np.abs(u - .5) / .010) ** 1.2) * np.clip(f(40, 40), 0, 1) + np.exp(-(np.abs(v - .5) / .009) ** 1.2) * np.clip(f(44, 44), 0, 1)
h = nd.gaussian_filter(long * .9 + mid * .5 + fold * .55 + .05 * f(3, 3), 1.6, mode='wrap'); a = a * (1 - .045 * np.clip(n(nd.gaussian_filter(-h, 3, mode='wrap')), -.5, 2))[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(sys.argv[1] + '/bag_a.webp', quality=86)
k = 1.7; dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); print('凹凸最斜', np.percentile(np.hypot(dx, dy) / l, [50, 90, 99]).round(2)); ro = np.clip(.42 + .03 * f(12, 12), 0, 1); Image.fromarray((np.stack([.5 - dx / l * .5, .5 + dy / l * .5, ro], -1) * 255).astype('u1')).save(sys.argv[1] + '/bag_n.jpg', quality=86)
