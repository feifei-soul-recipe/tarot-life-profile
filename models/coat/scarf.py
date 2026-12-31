"""圍巾：尾巴重新垂在新大衣的背上，前面那一圈墊高到領子外面。寫 scarf_new.npy（跟原本的點一樣多、一樣的順序）"""
import numpy as np, sys, see, dressed as D, trim_ as T
from scipy.ndimage import gaussian_filter, minimum_filter
from trim_ import sm, nz
Q = np.load('full.npz'); P, F = Q['P'], Q['F']; O = D.OLD['scarf']; X, I = O['P'].copy(), O['I']; f4 = lambda a: np.ascontiguousarray(a, dtype=np.float32); G = .002; x0, y0, nx, ny = -.32, .98, 320, 260
def depth(V, tri, sg):
    """從背後（sg=-1）或前面（sg=1）看，最外面在哪裡。沒有東西的地方是 nan"""
    p = f4(np.stack([(V[:, 0] - x0) / G, (V[:, 1] - y0) / G, -V[:, 2] * sg], 1)); Z, N, ID = np.zeros(nx * ny, np.float32), np.zeros(nx * ny * 3, np.float32), np.zeros(nx * ny, np.int32); see._l.ras(p, p, np.ascontiguousarray(tri, np.int32), np.zeros(len(tri), np.int32), len(tri), nx, ny, Z, N, ID); Z = -Z.reshape(ny, nx) * sg; Z[ID.reshape(ny, nx) < 0] = np.nan; return Z
def samp(M, V): from scipy.ndimage import map_coordinates; return map_coordinates(M, [(V[:, 1] - y0) / G - .5, (V[:, 0] - x0) / G - .5], order=1, mode='nearest')
def solid(M, v): return np.where(np.isnan(M), v, M)
torso = F[(np.abs(P[F][:, :, 0]).max(1) < .24) & (P[F][:, :, 1].min(1) > .96)]
# ---- 背後的尾巴：最外面那一點往下直直垂，不會貼進腰裡
tail = (X[:, 2] < .0) & (X[:, 1] < 1.385); ti = I[tail[I].all(1)]; cb = solid(depth(P, torso, -1), .2); cb = -gaussian_filter(-minimum_filter(cb, 9), 3.0); hang = cb.copy()
for j in range(ny - 2, -1, -1): hang[j] = np.minimum(hang[j], hang[j + 1] + .10 * G)      # 往下走，最多慢慢靠回來一點點
inn = depth(X * [1, 1, -1], ti, -1) * -1.; m = ~np.isnan(inn); from scipy.ndimage import distance_transform_edt; k = distance_transform_edt(~m, return_indices=True)[1]; inn = gaussian_filter(inn[k[0], k[1]], 3.0)      # 尾巴朝身體的那一面
need = gaussian_filter(inn - (hang - .0035), 5.0); d = samp(need, X); w = sm(1.415, 1.345, X[:, 1]) * (X[:, 2] < .03); X[:, 2] -= np.where(tail | (w > 0), d * w, 0); print('尾巴往外最多 %.1f mm，往裡最多 %.1f mm' % (d[tail].max() * 1000, -d[tail].min() * 1000))
# ---- 前面那一圈：墊到領子外面
cf = solid(depth(P, torso, 1), -.2); cf = gaussian_filter(-minimum_filter(-cf, 7), 2.0); fr = (X[:, 2] > .05) & (X[:, 1] < 1.375); fi = I[fr[I].all(1)]; inf = depth(X * [1, 1, -1], fi, 1) * -1.; m = ~np.isnan(inf); k = distance_transform_edt(~m, return_indices=True)[1]; inf = gaussian_filter(inf[k[0], k[1]], 2.0); need = np.maximum((cf + .002) - inf, 0) * (cf > -.1); need = gaussian_filter(np.maximum(need, 0), 9.0) * 1.30; d = samp(need, X); w = sm(1.40, 1.33, X[:, 1]) * sm(.02, .08, X[:, 2]); X[:, 2] += d * w; print('前面往外最多 %.1f mm' % ((d * w).max() * 1000)); np.save('scarf_new.npy', X)
C = (128, 168, 205); o = [(P, F, C)] + [q if i != 1 else (X, q[1], q[2]) for i, q in enumerate(D.others())]; see.see('scarf.jpg', o, size=.80, at=(0, 1.22, .03), views=(see.BK, see.BQ, see.FR, (-.6, .15, 1)))
