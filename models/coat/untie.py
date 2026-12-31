"""布自己穿過自己的地方（彎起來的手肘內側）：只在那附近撫平，到沒有相交為止。python untie.py 讀 寫"""
import numpy as np, sys, time
import wearit as W, trim_ as T
from cross import crossings, groups
a, b = sys.argv[1:3]; z = np.load(a + '.npz'); c = W.Coat(float(z['H'])); X = z['X'].astype(float); S, dim, o, hs = W.fields(); t0 = time.time()
def uncross(X, top=6):
    for it in range(40):
        e, t, p = crossings(X, c.T); k = len(p)
        if not k: break
        w = np.zeros(c.n); v = np.unique(np.concatenate([e.ravel(), c.T[t].ravel()])); d = W.cKDTree(X[v]).query(X)[0]; w = np.clip(1 - d / .022, 0, 1) ** .7; w[[i for e_ in c.free for i in e_]] = 0
        i = np.concatenate([c.T[:, [0, 1]], c.T[:, [1, 2]], c.T[:, [2, 0]]]); i = np.r_[i, i[:, ::-1]]; n = np.bincount(i[:, 0], minlength=c.n)[:, None]
        for _ in range(12): q = np.zeros_like(X); np.add.at(q, i[:, 0], X[i[:, 1]]); X = X + (q / n - X) * (w * .8)[:, None]
        if it % 4 == 0: print('  撫平', it, '相交', k, '%.0fs' % (time.time() - t0), flush=True)
    return X, k
X, k = uncross(X); print('撫平以後相交', k)
np.savez(b + '.npz', X=X.astype(np.float32), V=z['V'] * 0, H=z['H']); print('%.0fs' % (time.time() - t0))
