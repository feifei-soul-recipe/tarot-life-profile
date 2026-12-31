"""撐傘的人的貼圖（man_a、man_n）整理：python tidy.py 新的man.json 舊的man_a.webp 舊的man_n.jpg 目的資料夾
1. 舊大衣搬出去以後，貼圖裡空出來的地方塗成一片平的，檔案就變小。用到的地方不動
2. 手腕原本被舊袖子蓋住，陰影是一塊一塊的黑。新的袖口高一點，看得到那裡，所以整圈改成同一個深淺，往袖子裡慢慢暗下去"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import loadm
from PIL import Image, ImageDraw, JpegImagePlugin as Jp
from scipy.ndimage import binary_dilation, distance_transform_edt
J, FA, FN, OUT = sys.argv[1:5]; n = 1024; R = loadm.load(J); M = Image.new('L', (n, n), 0); D = ImageDraw.Draw(M)
for q in R.values():
    if q['g']['tex'] != 'own': continue
    for I in (q['I'], q.get('J', np.zeros((0, 3), int))):
        for t in q['U'][I] * n: D.polygon([tuple(p) for p in t], fill=255, outline=255)
m = np.asarray(M) > 0; m2 = binary_dilation(m, iterations=8); a = Image.open(FA); v = np.asarray(a.convert('RGBA')).copy(); w = v.copy(); w[~m2] = v[m].mean(0).astype(np.uint8); print('用到 %.0f%%，含邊 %.0f%%' % (m.mean() * 100, m2.mean() * 100))
# ---- 手腕：每一個貼圖格子在手的哪裡
q = R['man']; P, U, I = q['P'], q['U'], q['I']; X = np.zeros((n, n, 3)); H = np.zeros((n, n), bool); d2 = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
for t in I:
    u = U[t] * n - .5; A = d2(*u)
    if abs(A) < 1e-6: continue
    x0, y0 = np.floor(u.min(0)).astype(int) - 1; x1, y1 = np.ceil(u.max(0)).astype(int) + 1; gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, n - 1) + 1), np.arange(max(y0, 0), min(y1, n - 1) + 1)); b1 = ((gx - u[0][0]) * (u[2][1] - u[0][1]) - (gy - u[0][1]) * (u[2][0] - u[0][0])) / A; b2 = ((u[1][0] - u[0][0]) * (gy - u[0][1]) - (u[1][1] - u[0][1]) * (gx - u[0][0])) / A; e = .8 / max(abs(A) ** .5, 1.); k = (b1 > -e) & (b2 > -e) & (b1 + b2 < 1 + e)
    X[gy[k], gx[k]] = P[t[0]] + b1[k][:, None] * (P[t[1]] - P[t[0]]) + b2[k][:, None] * (P[t[2]] - P[t[0]]); H[gy[k], gx[k]] = True
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); al = v[..., 3].astype(float); L = X[..., 0] > 0; s = np.where(L, X[..., 1] - .862, (X - np.array([-.152, 1.172, .202])) @ np.array([-.47, -.55, -.69])); k = sm(-.105, -.055, s) * H; goal = 205 - 105 * sm(-.060, .002, s); new = al + (goal - al) * k; rgb = v[..., :3].astype(float); c0 = rgb[H & (s < -.07)].mean(0); rgb += (rgb * .35 + c0 * .65 - rgb) * k[..., None]
i = distance_transform_edt(~H, return_distances=False, return_indices=True); near = binary_dilation(H, iterations=6) & ~H; W_ = np.zeros((n, n), bool); W_[H] = (k > 0)[H]; near &= W_[i[0], i[1]]      # 手腕旁邊的空格子跟著改，拼塊的邊才不會有線
for o in (new, rgb): o[near] = o[i[0][near], i[1][near]]
W_ |= near; w[..., 3] = np.where(W_, new, w[..., 3]).round().clip(0, 255).astype(np.uint8); w[..., :3] = np.where(W_[..., None], rgb, w[..., :3]).round().clip(0, 255).astype(np.uint8); print('手腕放亮的格子', int((k > .05).sum()))
os.makedirs(OUT, exist_ok=True); Image.fromarray(w).save(OUT + '/man_a.webp', quality=88, alpha_quality=88, method=6, exact=True); j = Image.open(FN); b = np.asarray(j).copy(); b2 = b.copy(); b2[~m2] = (128, 128, int(b[m][:, 2].mean())); Image.fromarray(b2).save(OUT + '/man_n.jpg', qtables=j.quantization, subsampling=Jp.get_sampling(j), optimize=True); print({f: os.path.getsize(OUT + '/' + f) // 1024 for f in ('man_a.webp', 'man_n.jpg')}, 'KB')
