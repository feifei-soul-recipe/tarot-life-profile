"""大衣的配件：領子、後腰帶、口袋蓋、反摺袖口、扣子、布邊的厚度。都貼著垂好的布面做，再加上自己的厚度。
每一件回傳 dict(P 位置, N 方向, F 面, U 貼圖上的位置（公尺，還沒擺進大圖）, w 跟著垂下來的手臂動多少, k 是哪一種)"""
import numpy as np, math
from scipy.spatial import Delaunay, cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
import draft, see
from draft import L, SC, WA, LAP, VENT, arc, length
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def heal(c, X, spots, it=60):
    """布上不自然的小凹洞：只在那附近把點往旁邊的平均拉"""
    i = np.concatenate([c.T[:, [0, 1]], c.T[:, [1, 2]], c.T[:, [2, 0]]]); i = np.r_[i, i[:, ::-1]]; n = np.bincount(i[:, 0], minlength=c.n)[:, None]; X = X.astype(float).copy(); w = np.zeros(c.n)
    for p, r in spots: w = np.maximum(w, sm(r, r * .45, np.linalg.norm(X - p, axis=1)))
    for e in c.free: w[list(e)] = 0
    for _ in range(it): q = np.zeros_like(X); np.add.at(q, i[:, 0], X[i[:, 1]]); X += (q / n - X) * (w * .7)[:, None]
    return X
class Skin:
    """紙樣上的一點，穿在身上以後在哪裡、朝哪邊"""
    def __init__(s, c, X):
        s.c, s.X = c, X.astype(float); s.N = see.vnorm(s.X, c.T)
        A = {}                                                          # 方向跟旁邊的點平均兩次
        i = np.concatenate([c.T[:, [0, 1]], c.T[:, [1, 2]], c.T[:, [2, 0]]]); i = np.r_[i, i[:, ::-1]]
        for _ in range(2): q = s.N * 2.0; n = np.full(c.n, 2.0); np.add.at(q, i[:, 0], s.N[i[:, 1]]); np.add.at(n, i[:, 0], 1); s.N = nz(q / n[:, None])
        s.tr = [Delaunay(p) for p in c.P2]; s.kd = [cKDTree(p) for p in c.P2]
    def at(s, nm, uv, val=None):
        i = s.c.names.index(nm); P = s.c.P2[i]; uv = np.atleast_2d(np.asarray(uv, float)); g = s.c.gid[s.c.off[i]:s.c.off[i] + len(P)]; k = s.tr[i].find_simplex(uv); q = uv.copy(); bad = k < 0
        if bad.any(): q[bad] = P[s.kd[i].query(uv[bad])[1]]; k = np.where(bad, s.tr[i].find_simplex(q * .9995 + P.mean(0) * .0005), k); k = np.maximum(k, 0)
        m = s.tr[i].transform[k]; w = np.einsum('nij,nj->ni', m[:, :2], q - m[:, 2]); w = np.clip(np.c_[w, 1 - w.sum(1)], 0, 1); w /= w.sum(1, keepdims=True); t = g[s.tr[i].simplices[k]]
        if val is not None: return np.einsum('ni,ni...->n...', w, val[t])
        return np.einsum('ni,nij->nj', w, s.X[t]), nz(np.einsum('ni,nij->nj', w, s.N[t]))
def grid(P, N, U, closed=False, flip=False, w=0.0, k='wool'):
    """(列, 行) 的點排成面"""
    a, b = P.shape[:2]; i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; F = F[:, ::-1] if flip else F; P, N, U = P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2)
    f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); d = (f * N[F].mean(1)).sum(); F = F[:, ::-1] if d < 0 else F; return dict(P=P, N=nz(N), F=F, U=U, w=np.full(len(P), w) if np.isscalar(w) else np.asarray(w).reshape(-1), k=np.full(len(P), k))
def join(*a):
    a = [q for q in a if len(q['P'])]; n = np.cumsum([0] + [len(q['P']) for q in a]); return {**{k: np.concatenate([q[k] for q in a]) for k in ('P', 'N', 'U', 'w', 'k')}, 'F': np.concatenate([q['F'] + o for q, o in zip(a, n)])}
def slab(P, N, U, th=.0045, rim=.0022, back=.016, w=0.0, sides=(1, 1, 1, 1)):
    """一片布：上面是 P（列 × 行），四邊圓圓地包下去，背面往裡面收 back。sides：上、下、左、右要不要包邊"""
    a, b = P.shape[:2]; out = [grid(P, N, U, w=w)]; id_ = np.arange(a * b).reshape(a, b); segs = [id_[0], id_[1:, -1], id_[-1, ::-1][1:], id_[::-1, 0][1:-1]]; on = [sides[0], sides[3], sides[1], sides[2]]; lp = np.concatenate(segs); ok = np.concatenate([np.full(len(q), bool(o)) for q, o in zip(segs, on)]); p, n, u = P.reshape(-1, 3)[lp], N.reshape(-1, 3)[lp], U.reshape(-1, 2)[lp]
    if not sides[2] and not sides[3]:                                    # 繞一圈接起來的（袖口）：上下兩條各自包
        for r, q in ((0, 1), (a - 1, a - 2)):
            if sides[0 if r == 0 else 1]: t = nz(P[r] - P[q]); out.append(_edge(P[r], N[r], nz(t - N[r] * (t * N[r]).sum(1, keepdims=True)), U[r], nz(U[r] - U[q]), th, rim, back, w))
        return join(*out)
    c = p.mean(0); t = nz(np.roll(p, -1, 0) - np.roll(p, 1, 0)); o = nz(np.cross(t, n)); o = o * np.sign(((p - c) * o).sum(1).sum() + 1e-9); tu = nz(np.roll(u, -1, 0) - np.roll(u, 1, 0)); du = np.stack([tu[:, 1], -tu[:, 0]], 1); du = du * np.sign(((u - u.mean(0)) * du).sum() + 1e-9)
    for k, q in ((0, len(segs[0])), (1, None), (2, None), (3, None)): pass
    m = len(lp); st = np.cumsum([0] + [len(q) for q in segs])
    if all(sides): idx = [np.r_[np.arange(m), 0]]
    else:                                                               # 只包其中幾邊：連著的一起走
        run = []; 
        for k in range(4):
            if on[k]: r = np.arange(st[k] - (0 if k == 0 else 1), min(st[k + 1] + (1 if k == 3 else 0), m + 1)) % m; run.append(r)
            else: run.append(None)
        idx = [r for r in run if r is not None]
    for r in idx: out.append(_edge(p[r], n[r], o[r], u[r], du[r], th, rim, back, w))
    return join(*out)
def _edge(p, n, t, u, du, th, rim, back, w):
    rows = [(0, 0, (.35, 1)), (rim * .75, -th * .28, (1, .55)), (rim * .75, -th * .72, (1, -.55)), (0, -th, (.3, -1)), (-back, -th, (0, -1))]; Q = np.stack([p + t * x + n * y for x, y, _ in rows]); M = np.stack([t * c[0] + n * c[1] for *_, c in rows]); e = np.array([0, .0022, .0045, .0065, .0065 + back])[:, None, None]; return grid(Q, M, u[None] + du * e, w=w if np.isscalar(w) else 0.0)
def roundrect(nu, nv, W, H, r, corners=(0, 0, 1, 1)):
    """圓角的格子：回傳 0..1 的 (s, t)，邊界剛好落在圓角的外框上。corners：左上、右上、左下、右下"""
    s, t = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); x, y = s * W, t * H
    for (cx, cy, on) in ((0, 0, corners[0]), (W, 0, corners[1]), (0, H, corners[2]), (W, H, corners[3])):
        if not on: continue
        dx, dy = np.abs(x - cx), np.abs(y - cy); m = (dx < r) & (dy < r); u, v = 1 - dx / r, 1 - dy / r; q = np.maximum(u, v); l = np.maximum(np.hypot(u, v), 1e-9); k = np.where(q > 0, q / l, 1); nx, ny = r * (1 - u * k), r * (1 - v * k); x = np.where(m, cx + np.sign(W / 2 - cx) * nx, x); y = np.where(m, cy + np.sign(H / 2 - cy) * ny, y)
    return x / W, y / H
# ---------------------------------------------------------------- 領子
def collar(K, n=84, rows=8):
    """翻領：從前中心繞過後頸到另一邊的前中心。上面藏在圍巾裡，露出來的是翻下來的那一截"""
    fr = draft.front['neck']; fr = fr[:int(np.argmin(np.abs(fr[:, 0] - .006))) + 1]; bk = draft.back['neck']                                 # 前：頸點 → 前中心；後：後中心 → 頸點
    lf, lb = length(fr), length(bk); S = np.linspace(-(lb + lf), lb + lf, n); sd = lambda v: v / np.linalg.norm(v); shF, shB = sd(np.array(draft.SF) - draft.NF), sd(np.array(draft.SB) - draft.NB)
    def nrm(c, q, sh, far):
        """往衣服裡面的方向；靠近頸點就順著肩線"""
        d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); m = np.stack([d[:, 1], -d[:, 0]], 1); m = np.where((m @ np.array([.25, -1.]))[:, None] < 0, -m, m); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; a /= a[-1]; v = np.stack([np.interp(q, a, m[:, k]) for k in (0, 1)], 1); w = sm(0, .055, far)[:, None]; return nz(sh * (1 - w) + v * w)
    a = np.abs(S); isB = a <= lb; do = .056 + .010 * sm(.04, lb + .03, a) + .022 * sm(lb + .05, lb + lf, a); T = np.r_[0, np.linspace(.10, 1, rows - 1)]; P = np.zeros((rows, n, 3)); N = P.copy(); U = np.zeros((rows, n, 2))
    for j, t in enumerate(T):
        d = t * do
        for side in (1, -1):
            for back in (True, False):
                m = (np.sign(S + 1e-9) == side) & (isB == back)
                if not m.any(): continue
                nm = ('B' if back else 'F') + ('L' if side > 0 else 'R')
                if back: q = a[m] / lb; base = arc(bk, q); dr = nrm(bk, q, shB, lb - a[m])
                else: q = (a[m] - lb) / lf; base = arc(fr, q); dr = nrm(fr, q, shF, a[m] - lb)
                uv = base + dr * d[m, None]; p, nn = K.at(nm, uv)
                if nm == 'FL':                                          # 左邊的前襟被右邊蓋住：領子要在最外面那一層上
                    k = sm(.105, .066, uv[:, 0]); p2, n2 = K.at('FR', uv * [-1, 1]); p = p * (1 - k[:, None]) + p2 * k[:, None]; nn = nz(nn * (1 - k[:, None]) + n2 * k[:, None])
                P[j, m], N[j, m] = p, nn
        U[j] = np.stack([S, -np.full(n, d)], 1)
    for _ in range(2): P = gaussian_filter1d(gaussian_filter1d(P, 1.3, axis=1, mode='nearest'), .7, axis=0, mode='nearest'); N = nz(gaussian_filter1d(gaussian_filter1d(N, 1.6, axis=1, mode='nearest'), .8, axis=0, mode='nearest'))
    lift = .0075 + .0125 * (1 - T) ** 1.6 + .0020 * sm(.75, 1, T); Q = P + N * lift[:, None, None]
    # 領子的底線往上立起來一截（藏在圍巾裡）
    up = Q[0] + np.array([0, .020, 0]) - N[0] * .010; top = up - N[0] * .012 + np.array([0, .004, 0]); Q = np.concatenate([top[None], up[None], Q]); M = np.concatenate([nz(N[:1] * .2 + [0, 1, 0]), nz(N[:1] + [0, .5, 0]), N]); U = np.concatenate([U[:1] + [0, .032], U[:1] + [0, .020], U]); ny = np.gradient(Q, axis=0); nx = np.gradient(Q, axis=1); G = nz(np.cross(nx, ny)); G = np.where((G * M).sum(-1, keepdims=True) < 0, -G, G); G[:2] = M[:2]; return slab(Q, G, U, th=.0050, back=.020, sides=(0, 1, 1, 1))
# ---------------------------------------------------------------- 後腰帶
def envelope(K, y, x, half=.024):
    """後背在這個高度、最外面到哪裡：帶子是拉直的，跨過一條一條的摺，不會陷進去"""
    m = (np.abs(K.X[:, 1] - y) < half) & (K.X[:, 2] < .01) & (np.abs(K.X[:, 0]) < .19) & (K.N[:, 2] < -.1); q = K.X[m]; o = np.argsort(q[:, 0]); q = q[o]; h = []
    for p in q[:, [0, 2]]:                                               # 下包絡（z 越小越外面）
        while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
        h.append(p)
    h = np.array(h); return np.interp(x, h[:, 0], h[:, 1])
def halfbelt(K, W=.262, H=.050, y0=1.012, nu=38, nv=6):
    s, t = roundrect(nu, nv, W, H, .014, (1, 1, 1, 1)); x = np.linspace(-.17, .17, 341); ys = np.linspace(y0 + H / 2, y0 - H / 2, 7); E = np.stack([envelope(K, y, x, .006) for y in ys]); dy = np.linspace(1, -1, 7)[:, None]; m0 = E.mean(0); sl = np.clip(gaussian_filter1d((E * dy).sum(0) / (dy ** 2).sum(), 16), -.010, .010); m0 = (E - sl * dy).min(0) * .8 + m0 * .2; m0 = gaussian_filter1d(np.minimum(m0, gaussian_filter1d(m0, 12)), 7); E = m0 + sl * dy; cx = -.004; P = np.zeros((nv, nu, 3))
    e = E[3]; d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(e)))]; mid = np.interp(cx, x, d); xs = np.interp(mid + (s - .5) * W, d, x); yy = y0 + H / 2 - t * H
    from scipy.ndimage import map_coordinates
    z = map_coordinates(E, [(y0 + H / 2 - yy) / H * 6, (xs + .17) / .34 * 340], order=1, mode='nearest'); P = np.stack([xs, yy + .0025 * (s - .5) * 2 * .6, z], -1); G = nz(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); G = np.where(G[..., 2:] > 0, -G, G); bow = .0016 * (1 - (2 * t - 1) ** 2); P = P + G * (.0052 + bow)[..., None]; G = nz(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); G = np.where(G[..., 2:] > 0, -G, G)
    U = np.stack([(s - .5) * W, -t * H], -1); b = slab(P, G, U, th=.0048, back=.012); pts = []
    for q in (.024 / W, 1 - .024 / W): j = int(round(q * (nu - 1))); pts.append((P[nv // 2 - 1:nv // 2 + 1, j].mean(0), nz(G[nv // 2 - 1:nv // 2 + 1, j].mean(0))))
    return b, pts
def press(X, b, W=.262, H=.050, y0=1.012, gap=.0062):
    """腰帶把底下的布壓住：布不會從帶子外面冒出來，離帶子遠一點才慢慢放開"""
    top = b['P'][:38 * 6].reshape(6, 38, 3); from scipy.interpolate import griddata
    m = (X[:, 2] < .02) & (np.abs(X[:, 1] - y0) < .08) & (np.abs(X[:, 0]) < .20); q = X[m]; Pf = top.reshape(-1, 3); near = cKDTree(Pf[:, :2]).query(q[:, :2]); z = Pf[near[1], 2]; lin = griddata(Pf[:, :2], Pf[:, 2], q[:, :2]); z = np.where(np.isnan(lin), z, lin); lim = z + gap - .9 * np.maximum(near[0] - .004, 0); Y = X.copy(); Y[m, 2] = np.where(q[:, 2] < lim, lim + (q[:, 2] - lim) * .08, q[:, 2]); return Y
# ---------------------------------------------------------------- 口袋蓋
FLAP = dict(u0=.098, u1=.252, v=.532, h=.062, slant=.012)
def flap(K, sd, nu=20, nv=7):
    f = FLAP; s, t = roundrect(nu, nv, f['u1'] - f['u0'], f['h'], .017); u = f['u0'] + s * (f['u1'] - f['u0']); v = f['v'] - f['slant'] * s - t * f['h']; P, N = K.at('F' + sd, np.stack([u, v], -1).reshape(-1, 2)); P, N = P.reshape(nv, nu, 3), N.reshape(nv, nu, 3); sg = lambda a: gaussian_filter(a, (1.2, 1.8, 0), mode='nearest'); Ps, N = sg(P), nz(sg(N)); d = ((P - Ps) * N).sum(-1); P = Ps + N * np.maximum(gaussian_filter(np.maximum(d, 0), 1.2) * 1.4, 0)[..., None]
    lift = .0022 + .0056 * np.sqrt(t) + .0010 * np.sin(s * 7 + (1 if sd == 'L' else 2.2)) * t; P = P + N * lift[..., None]; return slab(P, N, np.stack([s * (f['u1'] - f['u0']), -t * f['h']], -1), th=.0045, back=.014, sides=(0, 1, 1, 1))
# ---------------------------------------------------------------- 反摺的袖口
CUFFH = .068
def cuff(K, sd, w, n=44, nv=6):
    """繞袖口一圈：大袖從前縫到後縫，再接小袖"""
    tp, un = draft.SL[sd]; tb, tf, ub, uf = tp['back'], tp['front'], un['back'], un['front']; cu = draft.CUFFS[sd]; g = lambda c, x: np.interp(x, np.sort(c[:, 1]), c[np.argsort(c[:, 1]), 0]); P = np.zeros((nv, n, 3)); N = P.copy(); U = np.zeros((nv, n, 2)); wT, wU = .166, .122; a = np.linspace(0, 1, n) * (wT + wU)
    for j, t in enumerate(np.linspace(0, 1, nv)):
        dv = .004 + CUFFH * (1 - t)
        m = a <= wT; k = a[m] / wT; v = cu + dv + (.010 * k - .004 * (1 - k)); lt, rt = g(tf, v), g(tb, v); p, q = K.at('T' + sd, np.stack([lt + (rt - lt) * k, v], 1)); P[j, m], N[j, m] = p, q
        k = (a[~m] - wT) / wU; v = cu + dv + (.010 * (1 - k) - .004 * k); lt, rt = g(uf, v), g(ub, v); p, q = K.at('U' + sd, np.stack([rt + (lt - rt) * k, v], 1)); P[j, ~m], N[j, ~m] = p, q; U[j] = np.stack([a, -np.full(n, t * CUFFH)], 1)
    P[:, -1], N[:, -1] = P[:, 0], N[:, 0]; ring = lambda x, s: np.concatenate([gaussian_filter1d(x[:, :-1], s, axis=1, mode='wrap')] * 1, 1)
    def close(x): return np.concatenate([x, x[:, :1]], 1)
    P[-1] = P[-1] + (P[-1] - P[-2]) * .55; N[-1] = nz(N[-2] + N[-1])
    for _ in range(2): P, N = close(gaussian_filter1d(ring(P, 1.1), .6, axis=0, mode='nearest')), nz(close(gaussian_filter1d(ring(N, 1.4), .6, axis=0, mode='nearest')))
    t = np.linspace(0, 1, nv)[:, None]; P = P + N * (.0062 + .0016 * np.sin(np.pi * np.clip(t, 0, 1)) + .0014 * (1 - t))[..., None]; return slab(P, N, U, th=.0050, back=.010, w=w, sides=(1, 1, 0, 0))
# ---------------------------------------------------------------- 扣子
def button(p, n, r=.0118, w=0.0, seg=22, up=(0, 1, 0)):
    """牛角扣：外圈高、中間凹，四個洞和線畫在貼圖上。貼圖：中心 (0,0)，半徑 1"""
    n = nz(np.asarray(n, float)); a = nz(np.cross(np.asarray(up, float), n)); b = np.cross(n, a); pr = [(0, .0022, (0, 1)), (.58, .0021, (0, 1)), (.72, .0030, (-.5, 1)), (.84, .0035, (.1, 1)), (.955, .0030, (.75, .7)), (1., .0018, (1, 0)), (.93, .0002, (.8, -.6))]; th = np.linspace(0, 2 * math.pi, seg + 1); P, N, U = [], [], []
    for q, h, (nr, nh) in pr: d = np.cos(th)[:, None] * a + np.sin(th)[:, None] * b; P.append(np.asarray(p) + d * q * r + n * h * (r / .0118)); N.append(nz(d * nr + n * nh)); U.append(np.stack([np.cos(th) * min(q, 1), np.sin(th) * min(q, 1)], 1) * (1 if q > 0 else 0))
    return grid(np.array(P), np.array(N), np.array(U), w=w, k='button')
# ---------------------------------------------------------------- 布邊的厚度
def rim(K, wg, th=.0052, face=.045, skip=('neck',)):
    """下襬、門襟、開衩、袖口：邊上圓圓地包進去，裡面看得到往內摺的那一截"""
    c = K.c; T = np.zeros((c.n, 3)); E = []; tri = {}
    for a, b, d in c.T:
        for i, j, k in ((a, b, d), (b, d, a), (d, a, b)):
            if (min(i, j), max(i, j)) in c.free: tri[(i, j)] = k
    nk = np.concatenate([(lambda e, i: c.gid[e[(c.P2[i][e - c.off[i], 0] > .003) | (nm[0] == 'B')]])(c.edge(nm, 'neck'), c.names.index(nm)) for nm in c.names if nm[0] in 'BF']);      # 領子只車到前面正中間，再過去的前襟上緣是露出來的，要有布邊
    nk = set(nk.tolist())
    for (i, j), k in tri.items():
        if i in nk and j in nk: continue
        e = nz(K.X[j] - K.X[i]); m = (K.X[i] + K.X[j]) / 2 - K.X[k]; m = nz(m - e * (m @ e)); T[i] += m; T[j] += m; E.append((i, j))
    # 往內摺的那一截要貼著布走：布是彎的，直直伸進去會從外面戳出來
    pn = np.full(c.n, -1); G = [np.unique(c.gid[c.off[i]:c.off[i] + len(c.P2[i])]) for i in range(len(c.names))]
    for i, q in enumerate(G): pn[q] = i
    Tr = [cKDTree(K.X[q]) for q in G]
    def hug(v, q0, y):
        o = q0.copy(); k0 = np.bincount(pn[v]).argmax()
        for a, q in enumerate(q0): j = G[k0][Tr[k0].query(q, k=6)[1]]; n = nz(K.N[j].mean(0)); o[a] = q - n * ((q - K.X[j].mean(0)) @ n) + n * y
        return o
    T = nz(T - K.N * (T * K.N).sum(1, keepdims=True)); nx = {i: j for i, j in E}; pv = {j: i for i, j in E}; out = []; left = set(nx)
    while left:
        i = next((q for q in left if q not in pv), None); i = next(iter(left)) if i is None else i; ch = [i]
        while ch[-1] in nx and ch[-1] in left: left.discard(ch[-1]); ch.append(nx[ch[-1]])
        ch = np.array(ch); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K.X[ch], axis=0), axis=1))]
        for a0 in np.arange(0, s[-1], .28):                              # 貼圖上每 28 公分從頭開始
            m = np.nonzero((s >= a0 - 1e-9) & (s <= a0 + .28 + 1e-9))[0]
            if m[0] > 0 and a0 > 0: m = np.r_[m[0] - 1, m]
            if len(m) < 2: continue
            v = ch[m]; p, n, t = K.X[v], K.N[v], T[v]; rows = [(0, 0, (.25, 1)), (.0019, -th * .26, (1, .5)), (.0019, -th * .74, (1, -.5)), (0, -th, (.3, -1)), (-face * .5, -th - .0006, (0, -1)), (-face, -th - .0010, (0, -1))]; Q = np.stack([p + t * x + n * y for x, y, _ in rows]); [Q.__setitem__(r, hug(v, p + t * rows[r][0], rows[r][1])) for r in (4, 5)]; M = np.stack([t * a + n * b for *_, (a, b) in rows]); u = np.clip(s[m] - a0, -.012, .292); yy = [0, .0024, .0048, .0072, .0072 + face * .5, .0072 + face]; out.append(grid(Q, M, np.stack([np.stack([u, np.full(len(u), -y)], 1) for y in yy]), w=np.tile(wg[v], len(rows))))
    return join(*out)
