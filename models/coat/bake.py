"""烘大衣的貼圖。python bake.py 名字
讀 full.npz（很密的）、cut/near.bin（網站用的面），寫 coat_n.jpg（凹凸＋粗糙）、coat_a.webp（顏色＋縫隙的暗）、cone.npy（每一點從哪邊看得到天空）"""
import numpy as np, sys, math, time, cv2
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
import dress as Dr, draft, see, trim_ as T, wearit as W, dressed as Old
from dress import S, TW, SIDE, NAMES, log, BR
from trim_ import sm, nz
Q = np.load('full.npz'); P, N, U, w, g, F = [Q[k] for k in ('P', 'N', 'U', 'w', 'g', 'F')]; Fg = g[F[:, 0]]; near = np.fromfile('cut/near.bin', '<u4').reshape(-1, 3).astype(np.int64); f4 = lambda a: np.ascontiguousarray(a, dtype=np.float32)
def rast(uv, tri, val, n):
    """把每個面畫進貼圖：每一格的值（三個數），和是哪一個面（-1 是空的）"""
    Z, NN, ID = np.zeros(n * n, np.float32), np.zeros(n * n * 3, np.float32), np.zeros(n * n, np.int32); p = f4(np.c_[uv / SIDE * n, np.zeros(len(uv))]); see._l.ras(p, f4(val), np.ascontiguousarray(tri, np.int32), np.arange(len(tri), dtype=np.int32), len(tri), n, n, Z, NN, ID); return NN.reshape(n, n, 3), ID.reshape(n, n)
def fill(a, m, r=14):
    """往島外面推 r 格，縮小看的時候邊上才不會滲進別的顏色"""
    d, i = distance_transform_edt(~m, return_indices=True); b = a.copy(); k = (d > 0) & (d <= r); b[k] = a[i[0][k], i[1][k]]; return b, m | k
# ---------------------------------------------------------------- 一、細的摺：很密的那一版，和網站用的那一版，方向差多少
def base(n):
    Nf, idf = rast(U, F, N, n); Nl, idl = rast(U, near, N, n); m = (idf >= 0) & (idl >= 0); Nf, Nl = nz(Nf), nz(Nl)
    t = near; e1, e2 = P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]; ng = nz(np.cross(e1, e2)); a = nz(e1); b = np.cross(ng, a); M = np.stack([np.stack([(e1 * a).sum(1), (e1 * b).sum(1)], 1), np.stack([(e2 * a).sum(1), (e2 * b).sum(1)], 1)], 1); d = np.stack([U[t[:, 1]] - U[t[:, 0]], U[t[:, 2]] - U[t[:, 0]]], 1); det = M[:, 0, 0] * M[:, 1, 1] - M[:, 0, 1] * M[:, 1, 0]; det = np.where(np.abs(det) < 1e-14, 1e-14, det); inv = np.stack([np.stack([M[:, 1, 1], -M[:, 0, 1]], 1), np.stack([-M[:, 1, 0], M[:, 0, 0]], 1)], 1) / det[:, None, None]; J = np.einsum('nij,njk->nik', inv, d)      # J[i] = 沿著 a（或 b）走一公尺，貼圖走多少
    i = np.maximum(idl, 0); A, B, j = a[i], b[i], J[i]; c2, c1 = np.cross(B, Nl), np.cross(Nl, A); Tx = c2 * j[..., 0, 0, None] + c1 * j[..., 1, 0, None]; Ty = c2 * j[..., 0, 1, None] + c1 * j[..., 1, 1, None]; im = 1 / np.sqrt(np.maximum(np.maximum((Tx ** 2).sum(-1), (Ty ** 2).sum(-1)), 1e-20)); Tx, Ty = Tx * im[..., None], Ty * im[..., None]      # 跟 outside.js 的算法一樣
    aa, ab, bb, ra, rb = (Tx * Tx).sum(-1), (Tx * Ty).sum(-1), (Ty * Ty).sum(-1), (Nf * Tx).sum(-1), (Nf * Ty).sum(-1); dt = aa * bb - ab * ab; dt = np.where(np.abs(dt) < .05, 1e9, dt); mm = np.stack([(ra * bb - rb * ab) / dt, (rb * aa - ra * ab) / dt], -1); mm[~m] = 0; return mm, m, idf
# ---------------------------------------------------------------- 二、接縫、車線、壓痕
def rnd(seed, shape, sig): r = np.random.default_rng(seed).normal(size=[int(math.ceil(s / 2)) + 1 for s in shape]).astype(np.float32); a = gaussian_filter(r, sig / 2, mode='wrap'); a /= a.std() + 1e-9; return cv2.resize(a, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)
def wave(s, seed, lam=(.011, .017, .026)):
    r = np.random.default_rng(seed); return sum(np.sin(s / l * 6.2832 * r.uniform(.8, 1.2) + r.uniform(0, 6.28)) * a for l, a in zip(lam, (.45, .7, .6)))
groove = lambda d, r: np.exp(-(d / r) ** 2)
def stitch(d, s, at=.0068, L=.0040):
    """車線：一條淺溝，溝裡一針一針"""
    k = np.exp(-((d - at) / .00105) ** 2); f = np.abs((s / L) % 1 - .5) * 2; pin = sm(.86, 1., f); return -.00042 * k * (1 + .9 * pin) - .00016 * np.exp(-((d - at) / .0030) ** 2), k * (1 - pin)
def curve(p, names, step=.0008):
    out, si, o = [], [], 0.
    for k in names: c = p[k]; L = draft.length(c); n = max(2, int(L / step)); out.append(draft.arc(c, np.linspace(0, 1, n))); si.append(o + np.linspace(0, L, n)); o += L + 1.
    return np.concatenate(out), np.concatenate(si)
def seams(nm, u, v, seed):
    """這一片上每一格的高低（公尺）、車線在哪裡、縫有多深"""
    p = draft.pieces()[nm]; X = np.stack([u, v], -1).reshape(-1, 2); H = np.zeros(len(X)); st = np.zeros(len(X)); gr = np.zeros(len(X)); q = lambda names: (lambda c, s: (lambda d, i: (d, s[i]))(*cKDTree(c).query(X, distance_upper_bound=.05)))(*(lambda c, s: (c, np.r_[s, 0.]))(*curve(p, names)))
    def seam(names, pk, puff=0.):
        d, s = q(names); d = np.minimum(d, .05); h = -.0010 * groove(d, .0014) + .00020 * (1 - sm(.0105, .0145, d)) + pk * wave(s, seed + len(names[0])) * np.exp(-(d / .012) ** 1.5) * sm(0, .002, d)
        if puff: h = h + puff * (sm(0, .0055, d) - 1) + puff * .4 * np.exp(-((d - .011) / .006) ** 2)
        return h, groove(d, .0016)
    def add(r): nonlocal H, gr; H = H + r[0]; gr = np.maximum(gr, r[1])
    def edge_(names, top=True, m=0.):
        nonlocal H, st, gr; d, s = q(names); d = np.minimum(d + m, .05); H = H - .0010 * groove(d, .0022)
        if top: a, b = stitch(d, s); H = H + a + .00013 * wave(s, seed + 9, (.007, .012, .019)) * np.exp(-((d - .008) / .006) ** 2); st = np.maximum(st, b)
    if nm[0] == 'B': add(seam(['shoulder'], .00016)); add(seam(['side'], .00012)); add(seam(['cb'], .00014)); add(seam(['arm_u', 'arm_l'], .00014)); edge_(['vent', 'ventt'])
    if nm[0] == 'F':
        add(seam(['shoulder'], .00016)); add(seam(['side'], .00012)); add(seam(['arm_l', 'arm_u'], .00014)); edge_(['edge']); edge_(['neck'], m=.05 * sm(-.002, .012, X[:, 0]))
        dc = draft.path([(.150, .745), (.143, .66), (.137, .56), (.136, .525)], 200); d, i = cKDTree(dc).query(X, distance_upper_bound=.03); d = np.minimum(d, .03); k = sm(.745, .73, X[:, 1]); H = H - .00075 * groove(d, .0013) * k + .00010 * wave(X[:, 1], seed + 3) * np.exp(-(d / .009) ** 1.5) * k; gr = np.maximum(gr, .8 * groove(d, .0018) * k)      # 胸前收進去的那一道褶
        if nm == 'FR':                                                  # 扣子把布壓下去，旁邊拉出細紋；靠邊那一排看得到扣眼
            for y in (1.135, 1.010, .885):
                for x in (-.060, .060):
                    a = X - [x, y - W.Y0 + .004]; r_ = np.hypot(*a.T); t = np.arctan2(a[:, 1], a[:, 0]); H = H - .0011 * np.exp(-(r_ / .0145) ** 2) + .00030 * np.sin(t * 9 + x * 60 + y * 7) * np.exp(-((r_ - .021) / .009) ** 2)
                    if x < 0: z = np.maximum(np.abs(a[:, 0] + .008) - .015, 0); e = np.hypot(z, a[:, 1]); H = H + .00055 * np.exp(-((e - .0022) / .0012) ** 2) - .0008 * groove(e, .0009); st = np.maximum(st, .8 * np.exp(-((e - .0022) / .0014) ** 2))
    if nm[0] == 'T': add(seam(['cap_f', 'cap_b'], .00034, .0010)); add(seam(['back'], .00022)); add(seam(['front'], .00018))
    if nm[0] == 'U': add(seam(['low_f', 'low_b'], .00026, .0007)); add(seam(['back'], .00022)); add(seam(['front'], .00018))
    if nm[0] in 'BF': d, s = q(['hem']); d = np.minimum(d, .05); H = H - .0008 * groove(d, .0024) + .00026 * (1 - sm(.0375, .0425, d)) + .00009 * wave(s, seed + 5, (.021, .034, .055)) * np.exp(-((d - .040) / .010) ** 2)      # 下襬摺進去四公分，外面隱約看得到一道
    sh = u.shape; return H.reshape(sh), st.reshape(sh), gr.reshape(sh)
def detail(n, idf):
    k = n / SIDE; H = np.zeros((n, n), np.float32); st = H.copy(); gr = H.copy(); gmap = np.where(idf >= 0, Fg[np.maximum(idf, 0)], -1); A = Dr.atlas(W.Coat(float(np.load(sys.argv[1] + '.npz')['H']))); jobs = []
    def one(i):
        nm = NAMES[i]; ys, xs = np.nonzero(gmap == i); y0, y1, x0, x1 = max(ys.min() - 4, 0), min(ys.max() + 5, n), max(xs.min() - 4, 0), min(xs.max() + 5, n); yy, xx = np.mgrid[y0:y1, x0:x1]; ox, oy = A[nm]; u, v = (xx + .5) / k - ox, oy - (yy + .5) / k; m = gmap[y0:y1, x0:x1] == i; h = np.zeros(u.shape); s_ = h * 0; g_ = h * 0
        if i < 8: h, s_, g_ = seams(nm, u, v, 11 * i)
        elif nm in ('collar', 'belt', 'flapL', 'flapR', 'cuffL', 'cuffR'):
            nf = dict(collar=(83 * 9), belt=(37 * 5), flapL=(19 * 6), flapR=(19 * 6), cuffL=(43 * 5), cuffR=(43 * 5))[nm] * 2; tri = F[Fg == i][:nf]; _, idt = rast(U, tri, N, n); q = idt[y0:y1, x0:x1] >= 0; q = cv2.morphologyEx(q.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0; d = distance_transform_edt(np.pad(q, 2))[2:-2, 2:-2] / k
            if nm[:4] == 'cuff': d = np.where(q, -v, 0.); d2 = np.minimum(np.abs(u), np.minimum(np.abs(u - .166), np.abs(u - .288))); h = -.0008 * groove(d2, .0014) * q; g_ = groove(d2, .0020) * q
            if nm[:4] == 'flap': d = np.where(-v < .006, np.minimum(d, 9), d)
            c = u if nm != 'cuff' else u; s = np.where(np.abs(np.gradient(d, axis=0)) > np.abs(np.gradient(d, axis=1)), u, v); a, b = stitch(d, s, .0072); h = h + a * q - .0009 * groove(d, .0022) * q + .00012 * wave(s, 40 + i, (.008, .013, .021)) * np.exp(-((d - .008) / .006) ** 2) * q; s_ = b * q
            if nm == 'collar': d3 = np.abs(-v - .003); h = h
        return i, (y0, y1, x0, x1), m, h, s_, g_
    with ThreadPoolExecutor(4) as ex:
        for i, (y0, y1, x0, x1), m, h, s_, g_ in ex.map(one, range(15)):
            for a, b in ((H, h), (st, s_), (gr, g_)): a[y0:y1, x0:x1][m] = b[m]
    return H, st, gr, gmap, A
# ---------------------------------------------------------------- 三、從每一點往四面八方看，有沒有被擋住
def dirs(n): i = np.arange(n) + .5; y = 1 - 2 * i / n; r = np.sqrt(1 - y * y); t = i * math.pi * (3 - math.sqrt(5)); return np.stack([np.cos(t) * r, y, np.sin(t) * r], 1)
def scene():
    """會擋光的東西：大衣自己、圍巾、帽子、頭、兩隻手、褲子。袋子會晃，不算"""
    o = [(P, F)] + [(p, f) for p, f, *_ in SCARF()]; V, I, n = [], [], 0
    for p, f in o: V.append(p); I.append(f + n); n += len(p)
    return np.concatenate(V), np.concatenate(I)
def SCARF():
    import os; O = Old.others(True); keep = [0, 1, 2, 3, 4, 7, 8]; r = [O[i] for i in keep]
    if os.path.exists('scarf_new.npy'): r[1] = (np.load('scarf_new.npy'), r[1][1], r[1][2])
    return r
def visible(X, Nn, nd=220, R=640, span=2.0, full=False, sc=None):
    """回傳：被擋掉以後還剩幾成（照角度算）、看得到的方向的平均、每個方向看不看得到（只留前面幾千點驗算）"""
    V, I = sc or scene(); D = dirs(nd); c = np.array([0, .86, .02]); k = R / span; idt = np.zeros(len(I), np.int32); X0 = X + Nn * .0024; ao = np.zeros(len(X)); wt = ao.copy(); bent = np.zeros((len(X), 3)); keep = np.zeros((len(X) if full else min(6000, len(X)), nd), bool); sel = np.linspace(0, len(X) - 1, len(keep)).astype(int)
    def one(j):
        f = D[j]; up = np.array([0, 1., 0]) if abs(f[1]) < .9 else np.array([1., 0, 0]); r = nz(np.cross(up, f)); u = np.cross(f, r); p = f4(np.stack([(V - c) @ r * k + R / 2, (V - c) @ u * k + R / 2, -(V - c) @ f], 1)); Z, NN, ID = np.zeros(R * R, np.float32), np.zeros(R * R * 3, np.float32), np.zeros(R * R, np.int32); see._l.ras(p, p, np.ascontiguousarray(I, np.int32), idt, len(I), R, R, Z, NN, ID); Z = Z.reshape(R, R); nl = Nn @ f; q = X0 - c; x, y, z = q @ r * k + R / 2, q @ u * k + R / 2, -(q @ f); b = .0030 + .0032 * np.minimum(np.sqrt(np.maximum(1 - nl * nl, 0)) / np.maximum(nl, .18), 4.5)
        ix, iy = np.clip(np.floor(x - .5).astype(np.int32), 0, R - 2), np.clip(np.floor(y - .5).astype(np.int32), 0, R - 2); fx, fy = np.clip(x - .5 - ix, 0, 1), np.clip(y - .5 - iy, 0, 1); t = lambda a, b_: (Z[iy + b_, ix + a] > z - b).astype(np.float32); s = (t(0, 0) * (1 - fx) + t(1, 0) * fx) * (1 - fy) + (t(0, 1) * (1 - fx) + t(1, 1) * fx) * fy; return j, np.maximum(nl, 0), s
    with ThreadPoolExecutor(4) as ex:
        for j, nl, s in ex.map(one, range(nd)): a = nl * s; ao += a; wt += nl; bent += a[:, None] * D[j]; keep[:, j] = s[sel] > .5
    return ao / np.maximum(wt, 1e-6), bent / np.maximum(wt, 1e-6)[:, None], keep, D, sel
def opened(n=None, ids=None, m=None):
    """疊住的那一段（開衩、前襟、下襬裡面），改用走路掀開時的亮度：六個姿勢裡看得到最多的那一個"""
    O = np.load('open.npz'); best = None
    for C, V in zip(O['C'].astype(float), O['V'].astype(float)):
        sc = (np.concatenate([C, V]), np.concatenate([F, O['F'] + len(C)])); Nc = see.vnorm(C, F); Nc = see_smooth(Nc)
        if n: X = rast(U, F, C, n)[0][m].astype(float); Nn = nz(rast(U, F, Nc, n)[0][m].astype(float)); r = visible(X, Nn, 160, sc=sc)[:1]
        else: r = visible(C[ids], Nc[ids], full=True, sc=sc)
        if best is None: best = [a.copy() for a in r[:3]]
        else: k = r[0] > best[0]; [b.__setitem__(k, a[k]) for a, b in zip(r[:3], best)]
    return best
def over(X, Nn, ao, rim, far=.030):
    """朝外、卻被另一片壓在底下的地方：壓在上面的是哪一點。走路轉彎時底下那片會冒出一小角，明暗跟著上面那片，就看不出來。rim：布邊那條幾公釐寬的厚度，夾在兩層中間，也一樣跟著旁邊"""
    rad = nz(X * [1, 0, 1]); c = np.flatnonzero((ao < .32) & (rim | (((Nn * rad).sum(1) > .25) & (X[:, 1] < .93)))); o = np.flatnonzero(ao > .38); T = cKDTree(np.c_[X[o], Nn[o] * .03]); T4 = cKDTree(np.c_[X[o], Nn[o] * .004]); d, i = T.query(np.c_[X[c], Nn[c] * .03]); d4, i4 = T4.query(np.c_[X[c], Nn[c] * .004]); d, i = np.where(rim[c], d4, d), np.where(rim[c], i4, i); k = d < far; return c[k], o[i[k]]
_Q = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].ravel()
def see_smooth(Nc): a = np.zeros((_Q.max() + 1, 3)); np.add.at(a, _Q, Nc); b = nz(a)[_Q]; return np.where(((b * Nc).sum(1) > .5)[:, None], b, Nc)      # 同一個位置的點合起來算方向，貼圖的邊界才不會有一條線
if __name__ == '__main__':
    n = int(sys.argv[2]) if len(sys.argv) > 2 else TW; mm, m, idf = base(n); log('細的摺', 'P95 %.3f' % np.percentile(np.hypot(*np.moveaxis(mm[m], -1, 0)), 95)); H, st, gr, gmap, A = detail(n, idf); log('接縫車線')
    k = n / SIDE; wool = (gmap >= 0) & (gmap < 15); bt = gmap == 15; H = H + (.00010 * rnd(3, H.shape, .016 * k) + .000060 * rnd(4, H.shape, .0055 * k) + .000022 * rnd(5, H.shape, .0014 * k)) * wool
    # 扣子：四個洞、線、中間一圈凹
    ox, oy = A['button']; yy, xx = np.mgrid[0:n, 0:n]; bu, bv = ((xx + .5) / k - ox) / BR, ((yy + .5) / k - oy) / BR; r = np.hypot(bu, bv); hole = np.zeros((n, n)); thr = hole.copy()
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): hole = np.maximum(hole, sm(.135, .095, np.hypot(bu - a * .19, bv - b * .19)))
    for b in (-1, 1): thr = np.maximum(thr, sm(.075, .045, np.hypot(np.maximum(np.abs(bu) - .19, 0), bv - b * .19)))
    HB = (-.0020 * hole + .0022 * thr - .0012 * np.exp(-((r - .665) / .05) ** 2)) * bt * .8; H = H + HB
    gx, gy = np.gradient(H, axis=1) * k, np.gradient(H, axis=0) * k; mm = mm - np.stack([gx, gy], -1) * m[..., None]; l = np.hypot(mm[..., 0], mm[..., 1]); mm *= np.minimum(1, .92 / np.maximum(l, 1e-6))[..., None]
    rough = np.where(bt, .30 + .5 * thr, .93); out = np.concatenate([mm * .5 + .5, rough[..., None]], -1); out[~m] = 0; ok = m; out, ok2 = fill(out, ok, 16); out[~ok2] = (.5, .5, .93); cv2.imwrite('coat_n.jpg', (np.clip(out[..., ::-1], 0, 1) * 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); log('凹凸圖')
    # ---- 顏色
    h = n // 2; Pm, idp = rast(U, F, P, h); Nm, _ = rast(U, F, N, h); mh = idp >= 0; X = Pm[mh].astype(float); Nn = nz(Nm[mh].astype(float)); ao, bent, *_ = visible(X, Nn); AO = np.zeros((h, h)); AO[mh] = ao; log('縫隙的暗', '平均 %.2f' % ao.mean())
    cv = mh & (AO < .30) & (Pm[..., 1] < .93); a2 = opened(h, m=cv)[0] * .78; a1 = AO[cv]; AO[cv] = np.maximum(a1, a2 + (a1 - a2) * sm(.05, .30, a1)); ci, oi = over(X, Nn, ao, gmap[::2, ::2][:h, :h][mh] == 14); v = AO[mh]; v[ci] = np.maximum(v[ci], v[oi] * .88); AO[mh] = np.where(gmap[::2, ::2][:h, :h][mh] == 14, np.maximum(v, .38), v); log('壓在底下的', len(ci), '格 → %.2f' % v[ci].mean()); log('掀開才看得到的', int(cv.sum()), '格，平均 %.2f → %.2f' % (a1.mean(), AO[cv].mean()))
    half = lambda a: cv2.resize(a.astype(np.float32), (h, h), interpolation=cv2.INTER_AREA); st2, gr2, hl2, th2, bt2 = map(half, (st, gr, hole * bt, thr * bt, bt)); lin = lambda c: (np.array(c) / 255.) ** 2.2; y = Pm[..., 1]; tone = 1 + .012 * rnd(21, (h, h), .034 * h / SIDE) + .012 * rnd(22, (h, h), .009 * h / SIDE) + .022 * rnd(23, (h, h), .0032 * h / SIDE); per = 1 + np.random.default_rng(8).uniform(-.022, .022, 17); gm = gmap[::2, ::2][:h, :h]; tone = tone * per[gm]
    C = lin((168, 131, 90))[None, None] * tone[..., None]; warmth = 1 + .02 * rnd(31, (h, h), .05 * h / SIDE); C = C * np.stack([warmth, np.ones_like(warmth), 2 - warmth], -1)
    lo = Pm[..., 1] - (W.Y0 + .008) + .018 * rnd(33, (h, h), .022 * h / SIDE) + .010 * rnd(34, (h, h), .007 * h / SIDE); damp = sm(.085, .006, lo) * np.isin(gm, (0, 1, 2, 3, 14)); C = C * (1 - damp[..., None] * np.array([.26, .29, .32]))      # 下襬濕了一截
    r_ = np.random.default_rng(77); dots = np.zeros((h * 2, h * 2), np.float32)                                                                                                                                    # 濺到的雨點
    for _ in range(5200): x_, y_ = r_.integers(0, h * 2, 2); cv2.circle(dots, (int(x_), int(y_)), int(r_.choice([1, 1, 1, 2, 2, 3])), float(r_.uniform(.35, 1)), -1, cv2.LINE_AA)
    dots = half(cv2.GaussianBlur(dots, (0, 0), .8)); wet = sm(1.0, .45, y) * .9 + .22; C = C * (1 - (dots * wet * .24 * (gm < 14))[..., None])
    C = C * (1 - .40 * gr2 - .20 * st2)[..., None] ** 1.0; C = C * (1 + .05 * (gm < 14) * sm(.004, 0, 0 * y + 1))[..., None]
    streak = .5 + .5 * np.tanh(rnd(41, (h, h), .010 * h / SIDE) + .6 * rnd(42, (h, h), .003 * h / SIDE)); horn = lin((52, 34, 25))[None, None] * (1 - streak[..., None]) + lin((104, 70, 44))[None, None] * streak[..., None]; horn = horn * (1 - .8 * hl2[..., None]) * (1 - th2[..., None]) + lin((122, 92, 62)) * th2[..., None]; C = C * (1 - bt2[..., None]) + horn * bt2[..., None]
    Fm = rast(U, F, np.repeat(Q['fm'][:, None], 3, 1) * 1000, h)[0][..., 0]; AO2 = AO * np.where(gm < 8, 1 - .44 * sm(0., -8., Fm), 1); img = np.concatenate([np.clip(C, 0, 1) ** (1 / 2.2), AO2[..., None]], -1); img[~mh] = 0; img, ok3 = fill(img, mh, 10); img[~ok3] = (*(np.array([168, 131, 90]) / 255.), 1); from PIL import Image; Image.fromarray((np.clip(img, 0, 1) * 255).round().astype(np.uint8)).save('coat_a.webp', quality=86, alpha_quality=88, method=6, exact=True); log('顏色')
    # ---- 每一點：看得到的方向
    ids = np.unique(near); C_ = np.zeros((len(P), 4)); C_[:, 3] = 1; ao, bent, K_, D, sel = visible(P[ids], N[ids], full=True); cv = np.flatnonzero((ao < .30) & (P[ids][:, 1] < .93)); a2, _, K2 = opened(ids=ids[cv]); k = a2 * .78 > ao[cv]; K_[cv[k]] = K2[k]; ci, oi = over(P[ids], N[ids], ao, g[ids] == 14); K_[ci] = K_[oi]; log('掀開的點', int(k.sum()), '壓在底下的點', len(ci)); w_ = np.maximum(N[ids] @ D.T, 0) + 1e-4; A4 = np.c_[np.ones(len(D)), D]; M4 = np.einsum('vd,di,dj->vij', w_, A4, A4) + np.diag([0, 1, 1, 1]) * (w_.sum(1) * 1e-3)[:, None, None]; r4 = np.einsum('vd,vd,di->vi', w_, K_.astype(float), A4); co = np.linalg.solve(M4, r4[..., None])[..., 0]; C_[ids] = np.c_[co[:, 1:], co[:, 0]]; np.save('cone.npy', C_); log('方向', np.percentile(co, [1, 50, 99], axis=0).round(2).tolist()); import os; print({f: os.path.getsize(f) // 1024 for f in ('coat_n.jpg', 'coat_a.webp')}, 'KB')
