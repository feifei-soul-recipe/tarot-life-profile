"""布自己穿過自己的地方：python cross.py 名字。列出每一團的位置、大小、在哪一片"""
import numpy as np, sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def crossings(X, T):
    """邊穿過面：回傳 (邊的兩點, 面, 位置)"""
    E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); c = X[T].mean(1); m = (X[E[:, 0]] + X[E[:, 1]]) / 2; t = cKDTree(c); r = np.linalg.norm(X[T] - c[:, None], axis=2).max() + np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1).max() / 2; nb = t.query_ball_point(m, min(r, .016), workers=4); i = np.repeat(np.arange(len(E)), [len(b) for b in nb]); j = np.concatenate([np.array(b, int) for b in nb if b]) ; k = (E[i][:, :, None] != T[j][:, None, :]).all((1, 2)); i, j = i[k], j[k]
    a, b = X[E[i, 0]], X[E[i, 1]]; p, q, s = X[T[j, 0]], X[T[j, 1]], X[T[j, 2]]; d = b - a; e1, e2 = q - p, s - p; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-14; inv = 1 / np.where(ok, det, 1); w = a - p; u = (w * h).sum(1) * inv; g = np.cross(w, e1); v = (d * g).sum(1) * inv; t_ = (e2 * g).sum(1) * inv; ok &= (u >= 0) & (v >= 0) & (u + v <= 1) & (t_ >= 0) & (t_ <= 1); return E[i[ok]], j[ok], (a + d * t_[:, None])[ok]
def groups(p, r=.02):
    if not len(p): return []
    q = np.array(list(cKDTree(p).query_pairs(r)) or np.zeros((0, 2), int)).reshape(-1, 2); n, l = connected_components(coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), shape=(len(p), len(p))), directed=False); return sorted([(int((l == i).sum()), p[l == i].mean(0).round(3).tolist(), float(np.linalg.norm(p[l == i] - p[l == i].mean(0), axis=1).max())) for i in range(n)], reverse=True)
if __name__ == '__main__':
    import wearit as W
    z = np.load(sys.argv[1] + '.npz'); c = W.Coat(float(z['H'])); X = z['X'].astype(float)
    if len(sys.argv) > 2: import dress as D, trim_ as T; X = T.heal(c, X, D.HEAL, it=28)
    e, t, p = crossings(X, c.T); nm = np.array(c.names)[c.tp[t]]
    for n, q, r in groups(p)[:14]: d = np.linalg.norm(p - q, axis=1) <= r + 1e-6; print(n, '處', q, '半徑 %.3f' % r, sorted(set(nm[d])))
