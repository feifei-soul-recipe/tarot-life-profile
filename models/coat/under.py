"""兩層布疊在一起的地方（前襟、後開衩、口袋蓋底下），走路時不要互相穿過去：python under.py
讀 full.npz、cut/near.bin，寫 cut/keep.bin（留下來的面）、cut/v2.bin（給 cut.mjs far）、press.npy（每一點往裡收多少）
走路時左右兩邊的擺動差很多，中間那 8 公分的布扭得最厲害；疊在一起的兩層只隔幾公釐，三角形一大，裡面那層就戳出來。所以：
1. 底下那層被蓋住、怎麼看都看不到的，只留靠近外層邊緣的一條，其他拿掉
2. 留下來的往裡面收 4 公釐，露在外面的地方慢慢收回零
檢查用 layers.py"""
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
EDGE = .015                                                                 # 外層的邊往裡留多少
def cull(P, g, I, edge=EDGE, gap=.09, k=4):
    T = P[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); B = BVHTree.FromPolygons(P.tolist(), I.tolist(), all_triangles=True); fg = g[I[:, 0]]
    b = np.array([[i, j, k - i - j] for i in range(k + 1) for j in range(k + 1 - i)], float); b = (b + .12) / (b + .12).sum(1, keepdims=True); m = len(b); X = np.einsum('kc,fcd->fkd', b, T); cov = np.full((len(I), m), 9.)
    for f in np.flatnonzero(fg < 4):                                          # 只看四片身片
        for q in range(m):
            o = X[f, q] + n[f] * .0004; left = gap
            for _ in range(6):
                h = B.ray_cast(o.tolist(), n[f].tolist(), left)
                if h[0] is None: break
                if n[h[2]] @ n[f] > .3 and fg[h[2]] in OVER and h[2] != f: cov[f, q] = gap - left + h[3]; break
                left -= h[3] + .0004; o = np.array(h[0]) + n[f] * .0004
                if left <= 0: break
    body = fg < 4; S = X[body].reshape(-1, 3); Sn = np.repeat(n[body], m, 0); Sd = cov[body].ravel(); Sc = Sd < 9; Sg = np.repeat(fg[body], m); Ug = Sg[~Sc]; U = S[~Sc]; Un = Sn[~Sc]; t = cKDTree(U); hid = Sc.copy(); idx = np.flatnonzero(Sc)
    for i, c in zip(idx, t.query_ball_point(S[idx], edge + 1.2 * Sd[idx])):      # 兩層隔得越開，斜斜看得越裡面，就留越多
        if c: c = np.array(c); d = (U[c] - S[i]) @ Sn[i]; hid[i] = not np.any((Ug[c] == Sg[i]) & (abs(d) < .006 + .25 * np.linalg.norm(U[c] - S[i], axis=1)) & (Un[c] @ Sn[i] > .3))      # 旁邊有露在外面的布（同一層）
    gone = np.zeros(len(I), bool); gone[body] = hid.reshape(-1, m).all(1)
    r = np.flatnonzero(fg == 14); c = X.reshape(-1, 3); ff = np.repeat(np.arange(len(I)), m); s = fg[ff] < 4; tr = cKDTree(c[s]); fs = ff[s]; q = tr.query(P[I[r]].reshape(-1, 3), k=6); near = gone[fs[q[1]]] | (q[0] > .012); gone[r] = near.all(1).reshape(-1, 3).all(1)                       # 往內摺的布邊：它包的那塊布沒了，就跟著拿掉
    return gone, cov
def press(P, F, g, d=.004, gap=.012, fade=.030):
    """貼著外層的那些點往裡面收 4 公釐，露出來的地方三公分內慢慢收回零：遠看的模型三角形大，兩層要隔開一點才不會穿過去"""
    T = P[F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); fg = g[F[:, 0]]; B = BVHTree.FromPolygons(P.tolist(), F.tolist(), all_triangles=True); w = np.zeros(len(P))
    vn = np.zeros((len(P), 3)); np.add.at(vn, F.ravel(), np.repeat(fn, 3, 0)); vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    for v in np.flatnonzero(g < 4):
        o = P[v] + vn[v] * .0006; left = gap
        for _ in range(5):
            h = B.ray_cast(o.tolist(), vn[v].tolist(), left)
            if h[0] is None: break
            if fn[h[2]] @ vn[v] > .3 and fg[h[2]] in OVER and fg[h[2]] != g[v]: w[v] = 1; break
            left -= h[3] + .0004; o = np.array(h[0]) + vn[v] * .0004
            if left <= 0: break
    for k in range(4):
        a, c = np.flatnonzero((g == k) & (w == 1)), np.flatnonzero((g == k) & (w < 1))
        if len(a) and len(c): q = cKDTree(P[a]).query(P[c])[0]; t = np.clip(1 - q / fade, 0, 1); w[c] = t * t * (3 - 2 * t)
    D = -vn * (d * w)[:, None]; b, r = np.flatnonzero(g < 4), np.flatnonzero(g == 14); i = cKDTree(P[b]).query(P[r])[1]; D[r] = D[b[i]]; return D, w
OVER = (0, 1, 2, 3, 10, 11)                                                 # 會蓋住別人的：四片身片、兩個口袋蓋
if __name__ == '__main__':
    Q = np.load('full.npz'); P, g = Q['P'], Q['g']; D, w = press(P, Q['F'], g); np.save('press.npy', D); V = np.fromfile('cut/v.bin', '<f4').reshape(len(P), -1); V[:, :3] += D; V.tofile('cut/v2.bin'); print('往裡收的', int((w == 1).sum()), '點，跟著收一點的', int(((w > 0) & (w < 1)).sum()))
    I = np.fromfile('cut/near.bin', '<u4').reshape(-1, 3).astype('i8'); gone, cov = cull(P, g, I); I[~gone].astype('<u4').tofile('cut/keep.bin'); fg = g[I[:, 0]]; print('拿掉', int(gone.sum()), '/', len(I), '面', {int(k): int((gone & (fg == k)).sum()) for k in np.unique(fg[gone])})
