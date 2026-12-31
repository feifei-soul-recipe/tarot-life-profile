"""把紙樣變成網格、車在一起、圍在身上（手臂張開的姿勢）、跑模擬"""
import numpy as np, ctypes, time, sys, math, os
from scipy.spatial import Delaunay, cKDTree
import draft
from draft import L, SC, WA, arc, length
lib = ctypes.CDLL(os.path.abspath('cloth.so')); fp = np.ctypeslib.ndpointer(np.float32, flags='C'); ip = np.ctypeslib.ndpointer(np.int32, flags='C')
lib.sdf.argtypes = [fp, ctypes.c_int, ip, ctypes.c_int, fp, ip, ctypes.c_float, ctypes.c_float, fp]; lib.sdf.restype = None
class Par(ctypes.Structure): _fields_ = [(k, ctypes.c_float) for k in ('g', 'damp', 'mu', 'thick', 'rself', 'muself', 'vmax', 'plast')] + [('selfon', ctypes.c_int), ('threads', ctypes.c_int)]
lib.run.argtypes = [ctypes.c_int, fp, fp, fp, ctypes.c_int, ip, fp, fp, fp, ctypes.c_int, ip, fp, fp, ctypes.c_int, ip, fp, fp, ip, fp, fp, ctypes.c_int, fp, ip, fp, ctypes.c_float, ctypes.c_float, ctypes.c_float, ctypes.c_int, ctypes.c_float, ctypes.POINTER(Par)]
PC = draft.pieces(); SIDES = ('L', 'R')                               # L 是這個人的左邊（x > 0），R 是撐傘的那隻手
# 車在一起的邊：(片, 邊, 要不要反過來走)。兩邊的點一樣多
SEAMS = [(('B%s' % s, 'shoulder', 0), ('F%s' % s, 'shoulder', 1)) for s in SIDES] + [(('B%s' % s, 'side', 0), ('F%s' % s, 'side', 1)) for s in SIDES] + [(('BL', 'cb', 0), ('BR', 'cb', 0))]
for s in SIDES: SEAMS += [(('T' + s, 'cap_b', 0), ('B' + s, 'arm_u', 0)), (('T' + s, 'cap_f', 0), ('F' + s, 'arm_u', 0)), (('U' + s, 'low_b', 0), ('B' + s, 'arm_l', 1)), (('U' + s, 'low_f', 0), ('F' + s, 'arm_l', 1)), (('T' + s, 'back', 0), ('U' + s, 'back', 0)), (('T' + s, 'front', 0), ('U' + s, 'front', 0))]
def inside(P, poly):
    x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool); q = poly
    for a, b in zip(q, np.roll(q, -1, 0)):
        m = (a[1] > y) != (b[1] > y); t = (b[0] - a[0]) * (y - a[1]) / np.where(b[1] == a[1], 1e-12, b[1] - a[1]) + a[0]; c ^= m & (x < t)
    return c
def piece(p, h, cnt, seed=1):
    """一片：邊界照 cnt 取點，裡面撒三角格的點。回傳 (點, 三角形, {邊: 點的編號})"""
    B, E = [], {}
    for k, c in p.items(): q = arc(c, np.linspace(0, 1, cnt[k] + 1)); i0 = len(B); B += list(q[:-1]); E[k] = list(range(i0, i0 + cnt[k])) + [i0 + cnt[k]]
    last = list(p)[-1]; E[last][-1] = 0; B = np.array(B)
    # 往回接的地方：每一段的最後一點就是下一段的第一點
    lo, hi = B.min(0) - h, B.max(0) + h; r = np.random.default_rng(seed); ys = np.arange(lo[1], hi[1], h * .866); G = np.concatenate([np.stack([np.arange(lo[0], hi[0], h) + (j % 2) * h / 2, np.full(len(np.arange(lo[0], hi[0], h)), y)], 1) for j, y in enumerate(ys)]); G += r.normal(0, h * .06, G.shape)
    G = G[inside(G, B)]; G = G[cKDTree(B).query(G)[0] > h * .62]; P = np.r_[B, G]; T = Delaunay(P).simplices; T = T[inside(P[T].mean(1), B)]; a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); T = T[np.abs(ar) > h * h * 1e-3]; ar = ar[np.abs(ar) > h * h * 1e-3]; T[ar < 0] = T[ar < 0][:, ::-1]; return P, T, E
class Coat:
    """h：點和點的距離"""
    def __init__(s, h):
        s.h = h; base = {k: {e: max(2, int(round(length(c) / h))) for e, c in p.items()} for k, p in PC.items()}
        for a, b in SEAMS: ka, kb = a[0], b[0]; m = max(base[ka][a[1]], base[kb][b[1]]); base[ka][a[1]] = base[kb][b[1]] = m
        s.names, s.P2, s.T2, s.E, s.off = [], [], [], [], []; n = 0
        for k in 'BFTU':
            for sd in SIDES: P, T, E = piece(PC[k + sd], h, base[k + sd]); s.names.append(k + sd); s.P2.append(P); s.T2.append(T); s.E.append(E); s.off.append(n); n += len(P)
        s.n0 = n; par = np.arange(n)
        def find(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for (a, ea, ra), (b, eb, rb) in SEAMS:
            ia, ib = s.edge(a, ea)[::-1 if ra else 1], s.edge(b, eb)[::-1 if rb else 1]
            for i, j in zip(ia, ib): par[find(i)] = find(j)
        root = np.array([find(i) for i in range(n)]); u, s.gid = np.unique(root, return_inverse=True); s.n = len(u)
        s.uv = np.concatenate(s.P2); s.pid = np.concatenate([np.full(len(p), i) for i, p in enumerate(s.P2)]); out = lambda nm: (nm[0] in 'FT') == (nm[1] == 'L')                 # 紙樣是從外面看還是從裡面看
        s.Tc = np.concatenate([t + o if out(nm) else (t + o)[:, ::-1] for t, o, nm in zip(s.T2, s.off, s.names)]); s.T = s.gid[s.Tc].astype(np.int32)
        s.tp = np.concatenate([np.full(len(t), i) for i, t in enumerate(s.T2)]); q = s.uv[s.Tc]; d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; s.A = np.abs(det) / 2
        # F·[直 橫] ：D 是 [d1 d2] 的反矩陣
        s.D = np.stack([d2[:, 1] / det, -d2[:, 0] / det, -d1[:, 1] / det, d1[:, 0] / det], 1).astype(np.float32); s.hinges()
    def edge(s, nm, e): i = s.names.index(nm); return np.array(s.E[i][e]) + s.off[i]
    def hinges(s):
        d = {}
        for t, (a, b, c) in enumerate(s.T):
            for i, j, k in ((a, b, c), (b, c, a), (c, a, b)): d.setdefault((min(i, j), max(i, j)), []).append((k, t, i, j))
        B, tt = [], []
        for (i, j), l in d.items():
            if len(l) == 2: (k1, t1, a, b), (k2, t2, _, _) = l; B.append((k1, k2, a, b)); tt.append((t1, t2))
        s.B = np.array(B, np.int32); s.Bt = np.array(tt); s.bseam = s.tp[s.Bt[:, 0]] != s.tp[s.Bt[:, 1]]; s.free = {k for k, l in d.items() if len(l) == 1}
    def glob(s, Q):
        """每一片各自的位置 → 車起來以後的位置（縫上的點取平均）"""
        X = np.zeros((s.n, 3)); c = np.zeros(s.n); np.add.at(X, s.gid, Q); np.add.at(c, s.gid, 1); return X / c[:, None]
def resample(a, xa, b):
    """粗的網格算好的位置，換到細的網格上（在紙樣上找位置）"""
    Q = np.zeros((b.n0, 3))
    for i, nm in enumerate(b.names):
        P, T = a.P2[i], a.T2[i]; tr = Delaunay(P); x = xa[a.gid[a.off[i]:a.off[i] + len(P)]]; q = b.P2[i]; k = tr.find_simplex(q); near = cKDTree(P).query(q)[1]; k = np.where(k < 0, 0, k); m = tr.transform[k]; w = np.einsum('nij,nj->ni', m[:, :2], q - m[:, 2]); w = np.c_[w, 1 - w.sum(1)]; ok = (tr.find_simplex(q) >= 0) & np.isfinite(w).all(1); r = np.where(ok[:, None], np.einsum('ni,nij->nj', np.nan_to_num(w), x[tr.simplices[k]]), x[near]); Q[b.off[i]:b.off[i] + len(q)] = r
    return b.glob(Q)
