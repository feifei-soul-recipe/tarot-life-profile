"""穿上去、擺姿勢、讓布自己垂。python wearit.py 名字 粗細(公尺) ..."""
import numpy as np, ctypes, time, sys, os, math
from scipy.spatial import ConvexHull
from sew import *
import see
d = np.load('poses.npz'); BP, BT = d['P'], d['T'].astype(np.int32); ARM, HAND, HEAD = d['arm'], d['hand'], d['head']; K = len(BP); Y0 = .372
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
LEAN, PIV = .092, np.array([.165, 1.330])                               # 網站上提著袋子的那隻手會往外開這麼多（gait.js 的 arm[2]），照那個姿勢垂，輸出的時候再轉回來
def lean(p, w, a):
    """繞著肩膀往外開 a·w（弧度）"""
    t = a * w; c, s_ = np.cos(t), np.sin(t); q = p.copy(); x, y = p[..., 0] - PIV[0], p[..., 1] - PIV[1]; q[..., 0] = PIV[0] + x * c - y * s_; q[..., 1] = PIV[1] + x * s_ + y * c; return q
TRUE0 = BP[0].copy(); wL = smooth(.30, .72, ARM) * (BP[0][:, 0] > 0); BP = np.stack([lean(BP[k], wL, LEAN * k / (K - 1)) for k in range(K)]).astype(np.float32)
for sd in ('L', 'R'):                                                 # 手掌縮小一點：袖口才不會勾在虎口上翻出去
    m = (HAND > .2) & (np.sign(TRUE0[:, 0]) == (1 if sd == 'L' else -1)); w_ = np.clip((HAND[m] - .2) / .6, 0, 1)[None, :, None]; c_ = d['J_wrist.' + sd][:, None].copy()
    if sd == 'L': c_ = np.stack([lean(c_[k], np.ones(1), LEAN * k / (K - 1)) for k in range(K)])
    BP[:, m] = BP[:, m] + (c_ + (BP[:, m] - c_) * .62 - BP[:, m]) * w_
TRUE = d['P']                       # Y0：下襬離地多高
def fields(hs=.008, band=.05, sweater=.010, cache='sdf.npz'):
    """十七個姿勢的距離場。衣服底下還有毛衣：身體先胖一公分；肩膀墊一點"""
    o = np.array([-.60, .28, -.30], np.float32); n = np.array([151, 153, 94], np.int32)
    if os.path.exists(cache): z = np.load(cache); return z['S'], n, o, hs
    from scipy.ndimage import gaussian_filter
    S = np.zeros((K,) + (n[1], n[0], n[2]), np.float32); X, Y, Z = np.meshgrid(o[0] + np.arange(n[0]) * hs, o[1] + np.arange(n[1]) * hs, o[2] + np.arange(n[2]) * hs, indexing='ij'); X, Y, Z = [q.transpose(1, 0, 2) for q in (X, Y, Z)]
    for k in range(K):
        t = time.time(); f = np.zeros(int(np.prod(n)), np.float32); lib.sdf(BP[k].copy(), len(BP[k]), BT, len(BT), o, n, hs, band, f); f = f.reshape(n[1], n[0], n[2]); f = gaussian_filter(f, 1.1)
        thin = smooth(.018, .055, np.zeros(1))  # 佔位
        S[k] = f - sweater
        # 墊肩：肩點外面一點、扁扁的一片
        for sd, sg in (('L', 1), ('R', -1)):
            j = d['J_upperarm01.' + sd][k]; c = np.array([sg * .165, 1.330, j[2] - .008]); ax_ = (X - c[0]) * sg; q = np.sqrt((ax_ / .050) ** 2 + ((Y - c[1] + .34 * ax_) / .020) ** 2 + ((Z - c[2]) / .068) ** 2); S[k] = np.minimum(S[k], np.maximum((q - 1) * .020, -band))
            a_, b_ = j.astype(float), d['J_lowerarm01.' + sd][k].astype(float)
            if sg > 0: a_, b_ = [lean(q_[None], np.ones(1), LEAN * k / (K - 1))[0] for q_ in (a_, b_)]
            ab = b_ - a_; t_ = np.clip(((X - a_[0]) * ab[0] + (Y - a_[1]) * ab[1] + (Z - a_[2]) * ab[2]) / (ab @ ab), 0, 1); r_ = np.sqrt((X - a_[0] - ab[0] * t_) ** 2 + (Y - a_[1] - ab[1] * t_) ** 2 + (Z - a_[2] - ab[2] * t_) ** 2); S[k] = np.minimum(S[k], np.clip(r_ - (.067 - .012 * t_), -band, band))
        if k in (0, K - 1): print('距離場', k, '%.1fs' % (time.time() - t), flush=True)
    np.savez(cache, S=S.astype(np.float32)); return S, n, o, hs
# ---- 一開始怎麼圍：照高度量身體一圈，往外放到跟紙樣一樣大
B0 = BP[0]; TOR = (ARM < .25) & (HEAD < .5)
def ring(y): q = B0[TOR & (np.abs(B0[:, 1] - y) < .016)][:, [0, 2]]; h = ConvexHull(q); return q[h.vertices]
def contour(y, half, s):
    """高度 y 的一圈，半圈長 half；從背後中間往旁邊走 s，走到哪裡。小於 0 或超過前中心，就走到另一邊去"""
    p = ring(y); p = np.r_[p, p * [-1, 1]]; p = p[ConvexHull(p).vertices]; per = np.linalg.norm(p - np.roll(p, 1, 0), axis=1).sum(); m = max(.012, (2 * half - per) / (2 * math.pi)); a = np.linspace(0, 2 * math.pi, 48, endpoint=False); q = (p[:, None] + m * np.stack([np.cos(a), np.sin(a)], 1)[None]).reshape(-1, 2); q = q[ConvexHull(q).vertices]
    zc = (q[:, 1].min() + q[:, 1].max()) / 2; r = q[q[:, 0] > 1e-4]; r = r[np.argsort(np.arctan2(r[:, 0], -(r[:, 1] - zc)))]; q = np.r_[[[0, r[0, 1]]], r, [[0, r[-1, 1]]]]; D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.asarray(s, float) * D[-1] / half; t = np.abs(s); t = np.where(t > D[-1], 2 * D[-1] - t, t); sg = np.where((s < 0) | (s > D[-1]), -1, 1); return np.stack([np.interp(t, D, q[:, 0]) * sg, np.interp(t, D, q[:, 1])], -1)
SB_, SF_ = draft.back['side'], draft.front['side']; wb = lambda v: np.interp(v, SB_[::-1, 1], SB_[::-1, 0]); wf = lambda v: np.interp(v, SF_[::-1, 1], SF_[::-1, 0])
def torso(kind, uv, lift=0.0):
    """前後片的初始位置（人的左半邊，x > 0）"""
    u, v = uv[:, 0], uv[:, 1]; vc = np.minimum(v, .925 - 0.0); W = wb(np.minimum(vc, SC)) + wf(np.minimum(vc, SC)); s = u if kind == 'B' else W - u; P = np.zeros((len(uv), 3)); y = v + Y0 + .012; lv = np.round(np.minimum(y, .925 + Y0 + .012) / .01) * .01
    for l in np.unique(lv): m = lv == l; h = W[m].mean(); P[m][:, [0, 2]] = 0; q = contour(l, h, s[m] / W[m] * h); P[m, 0] = q[:, 0]; P[m, 2] = q[:, 1]
    P[:, 1] = y; t = np.clip((v - .90) / .125, 0, 1); zs = .012; P[:, 2] = zs + (P[:, 2] - zs) * np.sqrt(np.maximum(1 - t ** 2.2 * .97, 0)); P[:, 0] = P[:, 0] * (1 - t) + np.sign(u + 1e-9) * np.abs(u) * .97 * t; n = np.stack([P[:, 0], 0 * P[:, 0], P[:, 2] - .02], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); return P + n * lift
def sleeve(kind, uv, sd, rad=1.0):
    """袖子：套在張開的手臂上的一根管子"""
    tp, un = draft.SL[sd]; tb, tf_, ub, uf = tp['back'], tp['front'][::-1], un['back'], un['front'][::-1]
    S0, E0, W0 = (d[k][0].astype(float) for k in ('J_upperarm01.L', 'J_lowerarm01.L', 'J_wrist.L')); a1 = (E0 - S0) / np.linalg.norm(E0 - S0); a2 = (W0 - E0) / np.linalg.norm(W0 - E0); S1 = S0 - a1 * .052 + np.array([.0, .012, 0]); L1 = np.linalg.norm(E0 - S1); u, v = uv[:, 0], uv[:, 1]; t = draft.CAP - v; w = smooth(L1 - .05, L1 + .05, t)[:, None]; ax = a1 * (1 - w) + a2 * w; ax /= np.linalg.norm(ax, axis=1, keepdims=True); C = S1 + a1 * np.minimum(t, L1)[:, None] + a2 * np.maximum(t - L1, 0)[:, None]
    lat = np.array([.72, .69, 0]) ; o = lat - ax * (ax @ lat)[:, None]; o /= np.linalg.norm(o, axis=1, keepdims=True); f = np.cross(ax, o); f = np.where((f[:, 2] < 0)[:, None], -f, f)
    gT = lambda c, x: np.interp(x, c[::-1, 1], c[::-1, 0]); lt, rt, lu, ru = gT(tf_, v), gT(tb, v), gT(uf, v), gT(ub, v); wT, wU = rt - lt, ru - lu; g = wT + wU; phT = math.pi * wT / g
    if kind == 'T': ph = phT - (u - lt) / g * 2 * math.pi
    else: ph = phT + (u - lu) / g * 2 * math.pi
    R = g / (2 * math.pi) * rad; return C + (o * np.cos(ph)[:, None] + f * np.sin(ph)[:, None]) * R[:, None]
def place(c):
    Q = np.zeros((c.n0, 3))
    for i, nm in enumerate(c.names):
        lift = {'FL': .002, 'FR': .024, 'BL': .022, 'BR': .002}.get(nm, 0); uv = c.P2[i]; p = torso(nm[0], uv, 0) if nm[0] in 'BF' else sleeve(nm[0], uv, nm[1])
        if nm[0] in 'BF': k = smooth(.075, .045, uv[:, 0]) * smooth(draft.VENT + .06, draft.VENT, uv[:, 1]) if nm[0] == 'B' else smooth(.15, .095, uv[:, 0]); n = np.stack([p[:, 0], 0 * p[:, 0], p[:, 2] - .02], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); p = p + n * (lift * k)[:, None]
        if nm[1] == 'R': p = p * [-1, 1, 1]
        Q[c.off[i]:c.off[i] + len(uv)] = p
    return c.glob(Q)
class Sim:
    def __init__(s, c, X, V=None, B=2.2e-4, kt=(2600, 2200, 260), rho=.62):
        s.c, s.X, s.V = c, X.astype(np.float32).copy(), np.zeros((c.n, 3), np.float32) if V is None else V.astype(np.float32); m = np.zeros(c.n); [np.add.at(m, c.T[:, k], c.A * rho / 3) for k in range(3)]; s.w = (1 / m).astype(np.float32); s.K = np.tile(np.array(kt, np.float32), (len(c.T), 1)); s.A = c.A.astype(np.float32)
        uv = c.uv[c.Tc].mean(1); nm = np.array([n[0] for n in c.names])[c.tp]; stiff = np.ones(len(c.T)); hemd = np.where(np.isin(nm, ['B', 'F']), uv[:, 1], 9); sd_ = np.array([n[1] for n in c.names])[c.tp]; cuff = np.where(np.isin(nm, ['T', 'U']), uv[:, 1] - np.where(sd_ == 'L', draft.CUFFS['L'], draft.CUFFS['R']), 9); stiff *= 1 + 2.0 * smooth(.055, .03, hemd) + 2.0 * smooth(.06, .03, cuff); stiff *= 1 + 2.5 * ((nm == 'F') * smooth(.03, -.02, uv[:, 0]) + (nm == 'B') * smooth(0, -.02, uv[:, 0])) + 2.0 * np.isin(nm, ['B', 'F']) * smooth(.93, .985, uv[:, 1]) + 1.2 * (nm == 'F') * smooth(.70, .86, uv[:, 1])      # 下襬、袖口、門襟、肩膀有襯，比較挺
        s.s0 = stiff; e = s.X[c.B[:, 3]] - s.X[c.B[:, 2]]; tri2 = c.uv[c.Tc]; el = []
        # 摺邊在紙樣上的長度
        P = {}
        for k in range(3): P[k] = np.linalg.norm(tri2[:, k] - tri2[:, (k + 1) % 3], axis=1)
        L_ = np.zeros(len(c.B)); T1 = c.T[c.Bt[:, 0]]
        for k in range(3): m = ((T1[:, k] == c.B[:, 2]) & (T1[:, (k + 1) % 3] == c.B[:, 3])) | ((T1[:, k] == c.B[:, 3]) & (T1[:, (k + 1) % 3] == c.B[:, 2])); L_[m] = P[k][c.Bt[m, 0]]
        st = (stiff[c.Bt[:, 0]] + stiff[c.Bt[:, 1]]) / 2; s.kb = (B * st * (1 + 5.0 * c.bseam) * 3 * L_ ** 2 / (c.A[c.Bt[:, 0]] + c.A[c.Bt[:, 1]])).astype(np.float32); s.th = np.zeros(len(c.B), np.float32); s.links = []; s.pinw = np.zeros(c.n, np.float32); s.pinp = s.X.copy(); s.t = 0
    def near(s, nm, uv): i = s.c.names.index(nm); return s.c.gid[s.c.off[i] + cKDTree(s.c.P2[i]).query(np.atleast_2d(uv))[1]]
    def run(s, S, dim, o, hs, k0, k1, sec, h=4e-4, g=9.8, damp=3., mu=.35, selfon=1, plast=0., thick=.004, vmax=1.6, threads=4, quiet=False):
        c = s.c; L = s.links; lk = np.array([[a, b] for a, b, *_ in L] or [[0, 0]], np.int32); ll = np.array([q[2] for q in L] or [0], np.float32); lq = np.array([q[3] for q in L] or [0], np.float32); lt = np.array([q[4] for q in L] or [0], np.int32); p = Par(g, damp, mu, thick, s.c.h * .72, .25, vmax, plast, selfon, threads); st = int(round(sec / h)); t = time.time(); i0 = int(min(max(math.floor(min(k0, k1)), 0), K - 2)); 
        bad = lib.run(c.n, s.X, s.V, s.w, len(c.T), c.T, c.D, s.A, s.K, len(c.B), c.B, s.th, s.kb, len(L), lk, ll, lq, lt, s.pinw, s.pinp, K, S, dim, o, hs, k0, k1, st, h, ctypes.byref(p)); s.t += sec; v = np.linalg.norm(s.V, axis=1); quiet or print('  %.2f 秒：姿勢 %.1f→%.1f，平均速度 %.3f，y %.3f..%.3f，壞點 %d（%.0fs）' % (s.t, k0, k1, v.mean(), s.X[:, 1].min(), s.X[:, 1].max(), bad, time.time() - t), flush=True)
    def strain(s): x = s.X[s.c.T].astype(float); d1, d2 = x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]; D = s.c.D; fu = d1 * D[:, :1] + d2 * D[:, 2:3]; fv = d1 * D[:, 1:2] + d2 * D[:, 3:4]; return np.linalg.norm(fu, axis=1), np.linalg.norm(fv, axis=1)
COL = (128, 168, 205)
def shot(fn, s, k, **kw): body = (HEAD > .3) | (HAND > .3) | (BP[int(k)][:, 1] < .55); see.see(fn, [(s.X, s.c.T, COL), (BP[int(k)], BT[body[BT].all(1)], (120, 130, 150))], **kw)
def fasten(s, stage=1.0):
    """扣子把兩片前襟扣在一起；後腰帶把腰收進來"""
    L = []; b = draft.LAP - .018
    for y in (1.135, 1.010, .885):
        v = y - Y0 + .004
        for u in (b, -b): i, j = s.near('FR', (-u, v))[0], s.near('FL', (u, v))[0]; L.append((i, j, .009, 4e3, 0))
    i, j = s.near('FL', (-draft.LAP + .01, L_ - .085))[0], s.near('FR', (draft.LAP - .01, L_ - .085))[0]; L.append((i, j, .009, 4e3, 0)); i, j = s.near('FR', (-draft.LAP + .01, L_ - .085))[0], s.near('FL', (draft.LAP - .01, L_ - .085))[0]; L.append((i, j, .009, 4e3, 0))
    U = (-.128, -.092, -.056, -.019, .019, .056, .092, .128); k = 1 - (1 - GATHER) * stage     # 後腰帶：底下的布照間隔縮進去，擠出細褶
    for v in (WAIST - .015, WAIST + .015):
        q = [s.near('BR', (-u, v))[0] if u < 0 else s.near('BL', (u, v))[0] for u in U]
        for (a, b_), (ua, ub) in zip(zip(q, q[1:]), zip(U, U[1:])): L.append((a, b_, (ub - ua) * k, 5e3, 1))
    s.links = L
GATHER = .70; L_ = draft.L; WAIST = 1.012 - Y0 + .004
def blow(s, S, dim, o, hs, sec, w=(-.35, 0, -1.), a=2.6, n=20, **k):
    """迎面的風：把前襟吹得貼在腿上，後面鼓起來。布面正對風的地方受力大"""
    w = np.array(w); r = np.random.default_rng(5); ph = r.uniform(0, 6.28, 6); T = s.c.T
    for i in range(n):
        e1, e2 = s.X[T[:, 1]] - s.X[T[:, 0]], s.X[T[:, 2]] - s.X[T[:, 0]]; f = np.cross(e1, e2); N = np.zeros((s.c.n, 3)); [np.add.at(N, T[:, q], f) for q in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); d_ = N @ w; x, y = s.X[:, 0], s.X[:, 1]; k_ = smooth(1.12, .80, y) * (np.abs(x) < .36)
        g_ = 1 + .55 * np.sin(x * 21 + ph[0] + y * 3) * np.sin(y * 5 + ph[1]) + .35 * np.sin(x * 34 + ph[2]); s.V += (N * (d_ * np.where(d_ < 0, 1, .12) * k_ * g_ * a * (sec / n))[:, None]).astype(np.float32); s.run(S, dim, o, hs, 16, 16, sec / n, quiet=i < n - 1, **k)
def info(s): print('    伸縮 直 %s 橫 %s' % tuple(np.percentile(q, [2, 50, 98]).round(3) for q in s.strain()), flush=True)
if __name__ == '__main__':
    name = sys.argv[1]; H = float(sys.argv[2]); O = dict(q.split('=') for q in sys.argv[3:]); f = lambda k, v: float(O.get(k, v)); S, dim, o, hs = fields(); c = Coat(H); print(c.n, '點', len(c.T), '面', flush=True); X = place(c); s = Sim(c, X, B=f('B', 2.2e-4), kt=(2600, 2200, f('shear', 260))); shot(name + '_0.jpg', s, 0, size=1.45, at=(0, .87, .03)); fasten(s, 0); R = dict(h=f('h', 4e-4))
    G2 = dict(threads=int(f('thr', 4)), **R); s.run(S, dim, o, hs, 0, 0, .3, g=1.0, damp=25, **G2); fasten(s, .5); s.run(S, dim, o, hs, 0, 0, .25, damp=8, **G2); fasten(s); s.run(S, dim, o, hs, 0, 0, .4, damp=8, **G2); s.run(S, dim, o, hs, 0, 16, 1.5, damp=5, mu=.12, plast=f('pl', 0), **G2)
    def stir(w, z): y = s.X[:, 1]; k = smooth(.95, .55, y)[:, None]; s.V += (np.stack([w * (s.X[:, 2] - .03), 0 * y, -w * s.X[:, 0] + z], 1) * k).astype(np.float32)      # 走動的時候下襬會甩，停下來就留下不對稱的摺
    stir(2.2, .35); s.run(S, dim, o, hs, 16, 16, .35, damp=2, mu=.3, **G2); stir(-2.8, -.2); s.run(S, dim, o, hs, 16, 16, .45, damp=3, mu=.35, **G2); blow(s, S, dim, o, hs, .8, a=f('wind', 2.6), damp=3, mu=.3, **G2); blow(s, S, dim, o, hs, f('rest', .9), a=f('wind', 2.6) * .45, damp=4.5, mu=.4, **G2); info(s); np.savez(name + '.npz', X=s.X, V=s.V, H=H); shot(name + '.jpg', s, 16)
