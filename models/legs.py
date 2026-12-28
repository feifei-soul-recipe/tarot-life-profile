"""綁帶短靴和長褲：一條腿一個，另一條左右翻過來。原點在腳底正下方，y 朝上，腳尖朝 +z（人的前面），+x 是外側"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit2 import *
from scipy.interpolate import PchipInterpolator as PC
SOLE = .024
# 每一片斷面：中心 (y,z)、朝下的方向、上半長、下半長、半寬、往外偏
def stations():
    S = []
    for z, yb, yt, hw, ox in [(.1795, .026, .036, .010, .004), (.1770, .018, .047, .0225, .004), (.1690, .011, .057, .0325, .004), (.1540, .007, .064, .0395, .003), (.1300, .0045, .0685, .0448, .001), (.1020, .0035, .0735, .0468, -.001), (.0740, .004, .083, .0440, -.002), (.0500, .005, .098, .0390, -.002), (.0320, .006, .116, .0355, -.001)]:
        ym = yb + .34 * (yt - yb); S.append((ym, z, -1., 0., yt - ym, ym - yb, hw, ox))
    P = np.array([.140, .026])
    for a, near, far, hw in [(17, -.004, .143, .0342), (32, -.007, .162, .0332), (46, -.008, .1555, .0335), (60, -.008, .1230, .0350), (75, -.008, .1040, .0375), (90, -.008, .0955, .0400)]:
        t = math.radians(a); d = np.array([-math.cos(t), -math.sin(t)]); c = P + d * (near + (far - near) * .45); S.append((c[0], c[1], d[0], d[1], (far - near) * .45, (far - near) * .55, hw, 0.))
    for y, z0, z1, hw in [(.165, -.0715, .0345, .0425), (.190, -.0725, .0375, .0445), (.212, -.0730, .0395, .0455)]: c = z0 + .55 * (z1 - z0); S.append((y, c, 0., -1., z1 - c, c - z0, hw, 0.))
    return np.array(S)
def loft(ns=64, nt=40):
    S = stations(); c = S[:, :2]; k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1) + .004)]; k /= k[-1]; f = [PC(k, S[:, i]) for i in range(S.shape[1])]
    def at(s, th):
        s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float)); yc, zc, dy, dz, up, dn, hw, ox = [q(np.clip(s, 0, 1)) for q in f]; n = np.hypot(dy, dz); dy, dz = dy / n, dz / n; C, Q = np.cos(th), np.sin(th); fl = np.clip(1 - s / .62, 0, 1); lo = Q < 0; pq = np.where(lo, .66 + .34 * (1 - fl), 1.0); px = np.where(lo, .36 + .64 * (1 - fl), 1.04 + .10 * fl)
        X = ox + hw * np.sign(C) * np.abs(C) ** px; L = np.where(lo, dn, up) * np.sign(Q) * np.abs(Q) ** pq; return np.stack([X, np.maximum(yc - dy * L + SOLE - .0055, SOLE - .004), zc - dz * L], -1)
    return at
def boot(mats):
    at = loft(); ns, nt = 60, 44; s, t = np.meshgrid(np.linspace(0, 1, ns + 1) ** .92, np.arange(nt) / nt * 2 * np.pi, indexing='ij'); P = at(s, t); V = P.reshape(-1, 3); F = [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(ns) for j in range(nt)]; F.append(tuple(range(nt))[::-1]); o = mesh('upper', V, F, mats['leather'], world=True); set_attr(o, 'st', np.stack([s.ravel(), t.ravel()], 1))
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    parts = [o]
    # 鞋底：照著鞋面的輪廓往外一點，前掌和鞋跟分開
    zz = np.linspace(-.0755, .1865, 60); hw = PC([-.0765, -.0715, -.058, -.035, 0, .035, .075, .105, .135, .158, .174, .184, .188], [.003, .015, .0265, .0325, .0325, .0345, .0425, .0482, .0462, .0390, .0275, .0130, .002]); ox = PC([-.08, 0, .05, .10, .19], [0, 0, -.002, -.001, .005]); out = [(ox(z) + hw(z), z) for z in zz] + [(ox(z) - hw(z), z) for z in zz[::-1]]; out = resample(np.array(out), 90, True)
    def slab(name, pts, y0, y1, r, m, lift=True):
        q = poly(name, [(a, -b) for a, b in pts], y1 - y0, 0, r, 2, m, world=False); v = verts(q); v = np.stack([v[:, 0], v[:, 2] + y0, -v[:, 1]], 1)
        if lift: v[:, 1] += np.maximum(0, v[:, 2] - .095) ** 2 * 1.55
        set_verts(q, to_b(v)); 
        with bm(q) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
        return sharp(q, 40)
    parts.append(slab('sole', out, .010, SOLE - .004, .0022, mats['rubber'])); w = np.array(out); c = np.array([0, .05]); parts.append(slab('welt', [tuple(p) for p in w + (w - c) / np.linalg.norm(w - c, axis=1)[:, None] * .0022], SOLE - .0045, SOLE + .0012, .0016, mats['welt']))
    fr = [p for p in w * [.965, 1]]; heel = [p for p in fr if p[1] < -.012]; heel = sorted(heel, key=lambda p: math.atan2(p[0], -p[1] - .03)); parts.append(slab('heel', heel, .0, .012, .0016, mats['rubber']))
    for k in range(9): z = .030 + k * .0165; h = float(hw(z)) * .985; parts.append(slab('lug', [(ox(z) - h, z), (ox(z) + h, z), (ox(z + .010) + float(hw(z + .010)) * .985, z + .010), (ox(z + .010) - float(hw(z + .010)) * .985, z + .010)], .0035, .012, .0012, mats['rubber']))
    # 鞋舌、鞋眼、鞋帶
    N = lambda s_, t_: (lambda a, b, c: np.cross(b - a, c - a) / (np.linalg.norm(np.cross(b - a, c - a)) + 1e-12))(at(s_, t_), at(s_ + .004, t_), at(s_, t_ + .02)); sg = 1 if N(.45, np.pi / 2) @ np.array([0, 1, 1]) > 0 else -1; up = lambda s_, t_, h: at(s_, t_) + N(s_, t_) * sg * h
    rows = np.linspace(.335, .66, 6); gap = lambda s_: .30 + .13 * (s_ - .335) / .33; ey = {}
    for i, s_ in enumerate(rows):
        for q in (-1, 1): th = np.pi / 2 - q * gap(s_); p = up(s_, th, .0022); n = N(s_, th) * sg; ey[i, q] = (p, n, th); parts.append(ring('eyelet', p + n * .0002, .0026, .0008, axis=n, seg=12, k=6, mat=mats['brass']))
    for i in range(5):
        for q in (-1, 1):
            a, b = ey[i, q], ey[i + 1, -q]; m1 = up((rows[i] + rows[i + 1]) / 2, np.pi / 2, .0060 + (.0014 if q > 0 else 0)); parts.append(tube('lace', spline([a[0] - a[1] * .002, a[0] + a[1] * .0022, m1, b[0] + b[1] * .0022, b[0] - b[1] * .002], 11), .00155, 6, mats['lace']))
    a, b = ey[0, 1], ey[0, -1]; parts.append(tube('lace', spline([a[0], up(rows[0] - .006, np.pi / 2, .0045), b[0]], 9), .00155, 6, mats['lace']))
    top = up(rows[-1] + .012, np.pi / 2, .0075); parts.append(blob('knot', top, (.0052, .0040, .0044), 10, mats['lace']))
    for q in (-1, 1): parts.append(tube('bow', spline([top, top + [q * .014, .008, .008], top + [q * .026, .001, .013], top + [q * .021, -.009, .011], top + [q * .008, -.003, .004], top], 18), .0015, 6, mats['lace'])); parts.append(tube('end', spline([top, top + [q * .007, -.006, .007], top + [q * .013, -.022, .013], top + [q * .016, -.034, .013]], 12), .0014, 6, mats['lace']))
    return parts

def trousers(mat, nu=72, nv=96, top=.60, seed=5):
    """一截長褲：褲口蓋在鞋面上，上面堆幾道摺子，前後一條燙線"""
    rng = np.random.default_rng(seed); folds = []
    for i, y in enumerate([.098, .120, .143, .168, .196, .232, .280, .340]): folds.append((y, rng.uniform(-.010, .010) + (.012 if i % 2 else -.012) * (1 - i / 9), rng.uniform(0, 6.28), (.0075, .0085, .0080, .0068, .0055, .0042, .0032, .0025)[i], (.0085, .0095, .0105, .0120, .0140, .018, .024, .03)[i], (1.5 if i % 2 else -1.1) + rng.uniform(-.4, .4), rng.uniform(.9, 1.7)))
    def f(u, v):
        th = u * 2 * np.pi; y = top + (.078 - top) * v; k = np.clip((y - .078) / (top - .078), 0, 1); a, b = .0635 + .012 * k ** 1.2, .0660 + .014 * k ** 1.2; cz = -.0165 + .006 * np.exp(-((y - .30) / .16) ** 2) - .004 * np.exp(-((y - .09) / .04) ** 2); d = np.zeros_like(th)
        for y0, sl, ph, A, w, c, wd in folds: q = (y - y0 - sl * np.sin(th - ph) - .004 * np.sin(2 * th + ph)) / w; win = np.exp(-(((th - (np.pi * .5 + c) + np.pi) % (2 * np.pi) - np.pi) / wd) ** 2); d += A * win * (np.exp(-q * q) - .55 * np.exp(-((q + 1.15) / .85) ** 2))
        cr = .0022 * (np.exp(-((((th - np.pi / 2 + np.pi) % (2 * np.pi)) - np.pi) / .07) ** 2) + np.exp(-((((th + np.pi / 2 + np.pi) % (2 * np.pi)) - np.pi) / .07) ** 2)) * np.clip((y - .14) / .1, 0, 1); lift = .016 * np.maximum(0, np.sin(th)) ** 2 - .012 * np.maximum(0, -np.sin(th)) ** 2; yy = y + lift * np.clip(1 - (y - .078) / .07, 0, 1) ** 1.5; push = .013 * np.maximum(0, np.sin(th)) ** 1.5 * np.exp(-((y - .085) / .035) ** 2); r = 1 + (d + cr) / .068
        return np.cos(th) * a * r, yy, cz + np.sin(th) * b * r + push
    o = grid('trouser', nu, nv, f, mat, wrap_u=True); uu = np.tile(np.arange(nu) / nu, nv + 1); vv = np.repeat(np.linspace(0, 1, nv + 1), nu); set_attr(o, 'st', np.stack([uu, vv], 1))
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return o
if __name__ == '__main__':
    reset(); M = {}
    for k, c, r_ in (('leather', '#3a302b', .38), ('rubber', '#1c1a19', .7), ('welt', '#5a4636', .6), ('brass', '#a08a5a', .3), ('lace', '#4a4038', .8), ('cloth', '#34343a', .85)): m = Mat(k); m.done(col=c, rough=r_); M[k] = m.m
    p = boot(M); log(sum(len(o.data.vertices) for o in p)); t = trousers(M['cloth']); shot(HERE + '/' + sys.argv[1], (0, .20, .05), [(1, .25, .5), (.2, .2, -1), (.6, .3, 1)], .95, size=460)
