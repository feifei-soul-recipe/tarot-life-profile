"""紅白塑膠袋和一把蔥：python bag.py 新的bag.json crook.json [look]。原點在手指勾著的地方（street.js 的 GRIP），袋子往下垂，寬的那面朝著走路的方向。crook.json 是 wear.py 寫出來的。加 look 會多算一張預覽圖"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit2 import *; import pack, json
D = HERE + '/'; reset()
def quick(n, c, rough=.8, metal=0.0): m = Mat(n); m.done(col=c, rough=rough, metal=metal); return m.m
rng = np.random.default_rng(12); pl, gr = quick('plastic', '#d8d4cc', .4), quick('leaf', '#5f8f4a', .5)
na, nv = 120, 46; TOP, H = -.112, .232; vv = np.linspace(0, 1, nv); a = np.arange(na) / na * 2 * np.pi; Wz = np.interp(vv, [0, .08, .22, .5, .78, .92, .985, 1], [.062, .072, .088, .104, .107, .094, .070, .056]); Dx = np.interp(vv, [0, .08, .22, .5, .78, .92, .985, 1], [.020, .026, .040, .058, .062, .050, .030, .018]); G_ = np.zeros((na, nv, 3)); ph = rng.uniform(0, 6.28, 12); lump = [(-.030, .68, .75, .010), (2.6, .60, .8, .009), (1.3, .80, .5, .008), (4.4, .74, .6, .010), (5.6, .52, .5, .006)]
for i in range(na):
    for j in range(nv):
        v = vv[j]; c, s_ = math.cos(a[i]), math.sin(a[i]); e = .82; x, z = math.copysign(abs(c) ** e, c) * Dx[j], math.copysign(abs(s_) ** e, s_) * Wz[j]; r = 1.0
        pleat = .0052 * (1 - v) ** 1.6 * math.sin(a[i] * 13 + 2.2 * v + ph[0]) + .0030 * (1 - v) ** .8 * math.sin(a[i] * 21 + 3.0 * v + ph[1]) + .0022 * math.sin(a[i] * 5 + 7 * v + ph[2]) * v + .0016 * math.sin(a[i] * 9 - 13 * v + ph[3]) + .0011 * math.sin(a[i] * 17 + 23 * v + ph[4]); b = sum(k * math.exp(-(((a[i] - q + math.pi) % (2 * math.pi) - math.pi) / (.55 * w)) ** 2 - ((v - vq) / .16) ** 2) for q, vq, w, k in lump); n = np.array([c / max(Dx[j], .01), 0, s_ / max(Wz[j], .01)]); n /= np.linalg.norm(n); y = TOP - H * v - .010 * math.exp(-((v - 1) / .06) ** 2) * (c * c) + (.010 * abs(s_) ** 3 + .004 * math.sin(a[i] * 7 + ph[5])) * (1 - v) ** 8; G_[i, j] = np.array([x, y, z]) + n * (pleat + b)
G_[:, -1] = G_[:, -1] * .35 + G_[:, -1].mean(0) * .65
inn = np.stack([G_[:, 0] * [.93, 1, .95] + [0, -.0002, 0], G_[:, 2] * [.80, 1, .90], G_[:, 7] * [.55, 1, .75]], 1)[:, ::-1]; A_ = np.concatenate([inn, G_], 1); n2 = A_.shape[1]; l = np.concatenate([[-.05, -.02, -.0005], vv * H]); U_ = np.zeros((na, n2, 2)); per = 3.0
U_[..., 0] = (a / 6.2832 * per)[:, None]; U_[..., 1] = l[None] / .20
F_ = [(i * n2 + j, i * n2 + j + 1, (i + 1) % na * n2 + j + 1, (i + 1) % na * n2 + j) for i in range(na) for j in range(n2 - 1)] + [tuple(i * n2 + n2 - 1 for i in range(na))]; o = mesh('bag', A_.reshape(-1, 3), F_, pl, True, True); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); u = U_.reshape(-1, 2)[vi].copy()
for p in o.data.polygons:
    ii = [vi[q] // n2 for q in p.loop_indices]
    if len(ii) == 4 and max(ii) - min(ii) > na / 2:
        for q, i in zip(p.loop_indices, ii):
            if i == 0: u[q, 0] += per
set_uv(o, u)
with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
# 提把：前後各一條，從袋口往上收成一束，橫過四根手指（carry.py 算好的位置），再從另一邊下來
C4 = np.array(json.load(open(sys.argv[2]))); O4 = C4.mean(0); C4 = C4 - O4; hd = []
for sx in (-1, 1):
    off = np.array([sx * .0022, .0008 + .0010 * sx, 0]); a_, z_ = C4[0] + off, C4[-1] + off
    P = spline([(sx * .016, TOP - .006, .060), (sx * .013, TOP + .026, .057), (sx * .008 + a_[0] * .5, TOP * .42, .046 + .1 * a_[2]), a_ + [0, -.013, .0135], a_ + [0, -.0010, .0060], *(C4[1:-1] + off), z_ + [0, -.0010, -.0060], z_ + [0, -.013, -.0135], (sx * .008 + z_[0] * .5, TOP * .42, -.046 + .1 * z_[2]), (sx * .013, TOP + .026, -.057), (sx * .016, TOP - .006, -.060)], 46); n_ = len(P); t = np.linspace(0, 1, n_); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; w = np.interp(np.minimum(t, 1 - t), [0, .08, .20, .30, .5], [.022, .018, .0105, .0062, .0056]); m = 13; g = np.zeros((m, n_, 3)); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
    for k in range(m):
        y = -1 + 2 * k / (m - 1); fold = np.interp(w, [.0055, .022], [.0026, .0032]); wd = np.cross(T_, [1., 0, 0]); wd /= np.maximum(np.linalg.norm(wd, axis=1, keepdims=True), 1e-6); up_ = np.cross(wd, T_); mid = np.clip((np.minimum(t, 1 - t) - .22) / .08, 0, 1)[:, None]; across = wd * (1 - mid) + np.array([1., 0, 0]) * mid; across /= np.linalg.norm(across, axis=1, keepdims=True); thick = np.cross(T_, across); g[k] = P + across * (y * w)[:, None] + thick * (fold * np.sin(y * 8.5 + s_ * 40 + sx))[:, None]
    q = grid('h', n_ - 1, m - 1, lambda uu, vv_: tuple(g[np.round(vv_ * (m - 1)).astype(int), np.round(uu * (n_ - 1)).astype(int)].T), pl); mod(q, 'SOLIDIFY', thickness=.0011, offset=0); apply(q); vv2 = to_w(verts(q)); li = np.array([x.vertex_index for x in q.data.loops]); near = np.array([np.linalg.norm(g.reshape(-1, 3) - v, axis=1).argmin() for v in vv2]); yy = -1 + 2 * (near // n_) / (m - 1); ul = np.stack([.30 + yy[li] * .022 / .20 * 2.4, s_[near % n_][li] / .20], 1); set_uv(q, ul); hd.append(q)
bag = join([o] + hd, 'bag'); set_attr(bag, 'tint', np.full((len(bag.data.vertices), 3), .5))
# 蔥：蔥白在袋子裡，蔥綠冒出來，有幾根彎下來
gs = []; base = np.array([0, -.20, .020]); hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); ramp = np.array([hexc(h) for h in ('#e9ecd6', '#c3d79a', '#7fae5c', '#4b8445', '#39703f', '#4a7a44')])
for s_ in range(7):
    an = s_ / 7 * 6.2832 + .3; b0 = base + np.array([math.cos(an) * .010, 0, math.sin(an) * .012]); lean_ = np.array([.05 + .10 * math.cos(an), 1, .30 + .16 * math.sin(an)]); lean_ /= np.linalg.norm(lean_); st_ = b0 + lean_ * .150
    stem = tube('stem', spline([b0, b0 + lean_ * .07, st_], 6), [.0062, .0060, .0058, .0056, .0056, .0060], 7, gr); vv3 = to_w(verts(stem)); t = np.clip((vv3[:, 1] + .20) / .15, 0, 1); set_attr(stem, 'tint', np.stack([np.interp(t, np.linspace(0, 1, 6), ramp[[0, 0, 0, 1, 1, 2], k]) for k in range(3)], 1) * .5); gs.append(stem)
    for k in range(4 if s_ % 2 else 3):
        L = rng.uniform(.16, .27); az = an + rng.uniform(-1.3, 1.3); out = np.array([math.cos(az), 0, math.sin(az)]); d = lean_ + out * rng.uniform(.10, .26); d /= np.linalg.norm(d); P = [st_ - lean_ * .012]; p = P[0]; kink = rng.uniform(.45, .8) if rng.random() < .34 else 9
        for q in range(12): g = q / 11; d = d + np.array([0, -1, 0]) * (.030 + .10 * g * g) + out * .02 + (np.array([0, -1.5, 0]) + out * .5 if g > kink else 0) * .55; d /= np.linalg.norm(d); p = p + d * L / 12; P.append(p)
        P = np.array(P); r = np.interp(np.linspace(0, 1, 13), [0, .12, .5, .85, 1], [.0040, .0052, .0046, .0024, .0007]) * rng.uniform(.85, 1.15); f = tube('leaf', P, r, 6, gr); idx = np.arange(len(f.data.vertices)) // 6; t = np.clip(idx / 12, 0, 1); dk = rng.uniform(.85, 1.1); set_attr(f, 'tint', np.clip(np.stack([np.interp(t, [0, .10, .30, .60, .9, 1], ramp[[1, 2, 3, 4, 4, 5], k_]) for k_ in range(3)], 1) * .5 * dk, 0, 1)); gs.append(f)
for g in gs: set_uv(g, np.array([[(l_.vertex_index % 7) / 7 * .2, (l_.vertex_index // 7) * .05] for l_ in g.data.loops]))
tt = np.concatenate([attr(g, 'tint', 3)[:, :3] for g in gs]); greens = join(gs, 'greens'); set_attr(greens, 'tint', tt)
vertex_ao([bag, greens], n=24, dist=.06)
for x in (bag, greens): set_attr(x, 'ext', np.zeros((len(x.data.vertices), 2)))
if len(sys.argv) > 3:
    shot(D + 'pv_bag', (0, -.13, 0), [(1, .15, .25), (.3, .3, 1), (-1, .2, -.6)], .95, size=460, spp=12, world=True)
export('bag', [dict(o=bag, tex='bag', name='bag'), dict(o=greens, tex='glaze', name='greens')]); import subprocess; subprocess.run(['node', D + 'thin.mjs', D + 'out/m', 'none', D + 'out/thin', 'bag'], check=True, env={**os.environ, 'NEAR': '0.0005'}); json.dump(pack.pack(json.load(open(D + 'out/thin/bag.json'))), open(sys.argv[1], 'w'), separators=(',', ':'))
