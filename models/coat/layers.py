"""走路時，疊在一起的兩層布會不會穿過去：python layers.py walk.json near|far（在工作資料夾裡跑）
在外層的布上撒點（站著的時候，正後方三公分內還有另一層的地方），每個姿勢把大衣照網站的算法擺好，從外面往裡看：先碰到的要是外層自己。先碰到別片，就是裡面那層戳出來了"""
import sys, os, json, numpy as np
sys.dont_write_bytecode = True; R = os.path.dirname(os.path.abspath(__file__)) + '/..'; sys.path[:0] = [R + '/coat', R + '/walk', R]
import coat as W, unpk; W.hf = unpk; sys.path.insert(0, R + '/coat'); import legs, wearit
from mathutils.bvhtree import BVHTree
def load(k):
    """還沒寫成模型檔的：full.npz 的點（加上 under.py 往裡收的）、cut 裡的面。near 近看用的，far 遠看用的"""
    q = np.load('full.npz'); I = np.fromfile('cut/%s.bin' % dict(near='keep', far='far')[k], '<u4').reshape(-1, 3).astype('i8'); return dict(P=wearit.lean(q['P'] + np.load('press.npy'), q['w'], -wearit.LEAN), I=I, L=np.c_[q['w'], q['wr']], g=q['g'])
def samples(P, I, k=4):
    b = np.array([[i, j, k - i - j] for i in range(k + 1) for j in range(k + 1 - i)], float); b = (b + .33) / (b + .33).sum(1, keepdims=True); T = P[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; ok = ar > 1e-9; f = np.repeat(np.flatnonzero(ok), len(b)); return f, np.tile(b, (ok.sum(), 1)), np.repeat(ar[ok] / len(b), len(b))
def norm(P, I): T = P[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def at(P, I, f, b): return np.einsum('nk,nkd->nd', b, P[I[f]])
def outer(P, I, f, b, gap=.030):
    """外面看得到、後面三公分內還有同方向的另一層"""
    n = norm(P, I); T = BVHTree.FromPolygons(P.tolist(), I.tolist(), all_triangles=True); X = at(P, I, f, b); keep = np.zeros(len(f), bool)
    for i, (x, m, k) in enumerate(zip(X, n[f], f)):
        h = T.ray_cast((x + m * .03).tolist(), (-m).tolist(), .06)
        if h[0] is None or h[2] != k: continue
        o = x - m * .0004; h = T.ray_cast(o.tolist(), (-m).tolist(), gap); q = 0
        while h[0] is not None and q < 6:
            if n[h[2]] @ m > .3: keep[i] = True; break
            o = np.array(h[0]) - m * .0004; h = T.ray_cast(o.tolist(), (-m).tolist(), gap - np.linalg.norm(o - x)); q += 1
    return keep
def run(M, I, Q, verbose=1):
    P = M['P']; f, b, a = samples(P, I); k = outer(P, I, f, b); f, b, a = f[k], b[k], a[k]; X0 = at(P, I, f, b); G = M['g'][I[:, 0]]; bad = np.zeros(len(f)); cnt = np.zeros(len(f), int); per = []
    for q in Q:
        C, _ = legs.coatpose(M, q); n = norm(C, I); T = BVHTree.FromPolygons(C.tolist(), I.tolist(), all_triangles=True); X = at(C, I, f, b); s = 0.
        for i, (x, m, j) in enumerate(zip(X, n[f], f)):
            h = T.ray_cast((x + m * .015).tolist(), (-m).tolist(), .0147)                     # 比自己高 0.3 公釐以上才算
            if h[0] is not None and h[2] != j and not set(I[h[2]]) & set(I[j]):
                d = .015 - h[3]
                if n[h[2]] @ m > -.2 and G[h[2]] != G[j] and G[h[2]] != 14: bad[i] = max(bad[i], d); cnt[i] += 1; s += a[i]
        per.append((s * 1e4, q['name']))
    return X0, a, bad, cnt, per
if __name__ == '__main__':
    M = load(sys.argv[2]); Q = json.load(open(sys.argv[1]))[::int(os.environ.get('STEP', 1))]; I = M['I']; X, a, bad, cnt, per = run(M, I, Q)
    print(dict(near='近看', far='遠看')[sys.argv[2]], len(I), '面；疊兩層的點', len(X), '；有戳出來的', int((bad > 0).sum()), '；每個姿勢平均 %.2f 平方公分，最多 %.2f（%s）' % (np.mean([p[0] for p in per]), *max(per)))
    for nm, s in (('後開衩', (X[:, 2] < 0) & (abs(X[:, 0]) < .12) & (X[:, 1] < .85)), ('前襟', (X[:, 2] > 0) & (abs(X[:, 0]) < .12)), ('後腰帶', (X[:, 2] < 0) & (X[:, 1] > .95) & (X[:, 1] < 1.06)), ('領子', X[:, 1] > 1.25), ('口袋', (X[:, 1] > .83) & (X[:, 1] < .93) & (abs(X[:, 0]) > .08) & (X[:, 2] > .03)), ('袖口', (abs(X[:, 0]) > .22) | ((X[:, 0] < -.10) & (X[:, 2] > .15))), ('下襬', X[:, 1] < .43)):
        if s.any(): k = s & (bad > 0); print('  %s：%d 點裡 %d 點戳出來' % (nm, s.sum(), k.sum()))
