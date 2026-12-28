"""米行門口：燈、米袋、磅秤和木箱、紙箱、一網洋蔥。座標就是巷子的座標；會動的幾塊用自己的座標"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *; from mats import _streak
from mathutils.bvhtree import BVHTree
GY, ZB = -1.02, -7.9; D = HERE + '/'; OUTT = D + 'out/t/'
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rng = np.random.default_rng(22)
def jute(n=256, k=26, seed=3):
    """粗麻布：一上一下的線，會接起來"""
    from PIL import Image
    from scipy.ndimage import gaussian_filter as gf
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] / n; w = lambda: (lambda q: (q - q.mean()) / q.std())(gf(r.random((n, n)), 9, mode='wrap')); jx, jy = w() * .10, w() * .10; a, b = x * k + jx, y * k + jy; ia, ib = np.floor(a).astype(int) % k, np.floor(b).astype(int) % k; fa, fb = a % 1 - .5, b % 1 - .5; th = .74 + .20 * r.random((k, 2)); ov = ((ia + ib) % 2) == 0
    warp = np.sqrt(np.clip(1 - (fa * 2 / th[ia, 0]) ** 2, 0, 1)) * (.55 + .45 * np.cos(fb * np.pi) * np.where(ov, 1, -.6)); weft = np.sqrt(np.clip(1 - (fb * 2 / th[ib, 1]) ** 2, 0, 1)) * (.55 + .45 * np.cos(fa * np.pi) * np.where(ov, -.6, 1)); H = np.maximum(warp, weft); tw = np.where(warp > weft, np.sin((fb * 3.2 + fa * 1.2) * 6.28), np.sin((fa * 3.2 + fb * 1.2) * 6.28)); H = H + .06 * tw * (H > .1); H = gf(H, .5, mode='wrap'); tone = np.where(warp > weft, r.random(k)[ia], r.random(k)[ib]); gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 1.5, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 1.5; N = np.stack([-gx, gy, np.ones_like(gx)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True)
    c = (.52 + .22 * tone + .10 * tw * .5) * (.45 + .55 * np.clip(H, 0, 1)); col = np.clip(np.stack([c * 1.02, c * .97, c * .88], 2), 0, 1); al = np.clip(.45 + .55 * H, 0, 1); im = np.dstack([col, al]); Image.fromarray((im * 255 + .5).astype('u1')).save(OUTT + 'jute_a.webp', quality=82, method=6); nr = np.stack([N[..., 0] * .5 + .5, 1 - (N[..., 1] * .5 + .5), np.full((n, n), .92)], 2); Image.fromarray((nr * 255 + .5).astype('u1')).save(OUTT + 'jute_n.jpg', quality=84, subsampling=0, optimize=True); log('麻布', os.path.getsize(OUTT + 'jute_a.webp') // 1024, os.path.getsize(OUTT + 'jute_n.jpg') // 1024)
reset()
GREEN = painted('green', '#2f4f45', '#5b5a55', rough=.30, r=.0022, wear=.9); WHITEE = painted('whitee', '#d9d6c8', '#3b3a38', rough=.26, r=.002, wear=.7); IRON = painted('iron', '#33312f', '#6a625a', rough=.52, r=.002, wear=.8); SC = painted('scale', '#46695f', '#77756e', rough=.32, r=.0030, wear=1.2, peel=.9); ST = steel('steel', '#b9bcba', .30, 'n', dirt=1.3); CHR = steel('chr', '#d2d4d3', .16, 'n', dirt=.6); RUB = rubber('rub'); POR = plastic('por', '#e6e2d6', .22, r=.001)
WD = wood('wd', '#8d7049', '#4d3823', 'x', .74, r=.003); WZ = wood('wz', '#80653f', '#46331f', 'z', .76, r=.003); WY = wood('wy', '#7a5f3c', '#46331f', 'y', .76, r=.003); NAIL = steel('nail', '#6d6660', .55, 'n', dirt=1.6); ROPE = None
def card(name):
    """紙板：一條一條的瓦楞、磨白的邊、底下吸了水"""
    m = Mat(name); w = m.w(); n1, n2, n3 = m.noise(5, 5), m.noise(60, 5, .65), m.noise(420, 3); fl = ((w[0] + w[2]) * (1 / .0066) * 6.28318).sin(); e = m.edge(.004); a = m.ao(.03); c = m.mix(n1 * .6 + n2 * .4, '#8a6438', '#b48a57'); c = m.mix(fl.step(-.2, 1) * .10, c, '#c39a66'); c = m.mix((e * 1.3 + (n2 - .5) * 1.2).step(.5, .95) * .55, c, '#d3b88f'); wt = (w[1] * -1 + (GY + .055) + (m.noise(16, 4) - .5) * .06).step(-.012, .012); c = m.mix(wt * .62, c, '#3f2b17'); c = m.mix((1 - a) * .6, c, '#2c1f12'); fz = n3 * .5 + n2 * .5; c = m.mix((fz - .5).abs() * .30, c, '#6d4d2b'); m.done(col=c, rough=m.mix(wt, .84, .55), height=fl * .00022 + n2 * .0005, normal=None); return m.m
CARD = card('card'); _t = Mat('tape'); _n = _t.noise(30, 4); _w = _t.w(); _t.done(col=_t.mix(_n, '#a88850', '#c7a96e'), rough=.24, height=_n * .0005 + ((_w[0] * 260 + _t.noise(9, 3) * 5).sin()) * .00012); TAPE = _t.m
def skin(name):
    """洋蔥皮：一條一條直的脈，乾的地方翹起來"""
    m = Mat(name); a = m.attr('oth'); h = m.attr('ohh'); s = m.attr('osd'); q = m.vec(a.sin() * 2 + s, (a * 1.0 + 1.5708).sin() * 2, h * .25); n1 = m.noise(9, 4, .6, q); n2 = m.noise(3, 3, .5, q); c = m.mix(n1, '#8a4a1e', '#d49a50'); c = m.mix(n2.step(.52, .75) * .6, c, '#e2b878'); c = m.mix(h.step(.72, .98), c, '#6b4a2a'); c = m.mix((1 - m.ao(.02)) * .8, c, '#3a1e10'); m.done(col=c, rough=(n1 - .5) * .2 + .34, height=n1 * .0008); return m.m
ONI = skin('onion'); NETM = plastic('netm', '#b8432a', .38, r=.0004, dirt=.3, scuff=0); RED = plastic('redn', '#b0301e', .35, r=.0006, dirt=.5)
P = []; add = lambda *o: P.extend(o)
def tl(o, t): set_verts(o, to_b(to_w(verts(o)) + np.array(t))); return o
def screw(x, y, z, ax='z', s=1.0, m=None): return lathe('screw', [(0, .0020 * s), (.0036 * s, .0019 * s), (.0050 * s, .0010 * s), (.0053 * s, 0)][::-1], (x, y, z), 10, m or ST, ax)
def nail(x, y, z, ax='z'): return lathe('nail', [(0, .0012), (.0030, .0010), (.0034, 0)][::-1], (x, y, z), 8, NAIL, ax)
# ---- 米行的燈：鵝頸管、搪瓷燈罩（外面綠、裡面白）
rx, ry_, rz_ = -5.075, 1.50, ZB + .36
shade = [(.024, .118), (.026, .104), (.040, .092), (.062, .070), (.096, .030), (.1105, .010), (.1135, .004), (.1135, .0005), (.1115, -.0010), (.1095, .0005)]; ins = [(.1095, .0005), (.1090, .0060), (.094, .0270), (.060, .0665), (.038, .0880), (.022, .0960), (0, .0965)]
add(lathe('shade', shade, (rx, ry_ + .02, rz_), 40, GREEN), lathe('inner', ins, (rx, ry_ + .02, rz_), 40, WHITEE), lathe('neck', [(0, .150), (.0165, .150), (.0190, .146), (.0190, .128), (.0240, .124), (.0250, .114)], (rx, ry_ + .02, rz_), 22, IRON), lathe('socket', [(.0175, .096), (.0185, .080), (.0185, .052), (.0165, .046), (.0140, .046)], (rx, ry_ + .02, rz_), 20, POR))
t = np.linspace(0, 1, 22) * math.pi / 2; gp = [(rx, ry_ + .16, rz_)] + [(rx, ry_ + .175 + math.sin(a) * .085, (rz_ - .085) + math.cos(a) * .085 if False else rz_ - .085 * (1 - math.cos(a))) for a in t] + [(rx, ry_ + .26, ZB + .02)]; add(tube('goose', spline(gp, 40), .0095, 10, IRON), lathe('flange', [(.0125, .016), (.0150, .012), (.0400, .009), (.0430, .005), (.0430, 0)], (rx, ry_ + .26, ZB + .003), 24, IRON, 'z'))
for a in range(3): q = a * 2.094 + .5; add(screw(rx + math.cos(q) * .030, ry_ + .26 + math.sin(q) * .030, ZB + .0125, s=1.1))
for k in (-1, 1): add(tube('cond', [(rx + .010 * k, ry_ + .30, ZB + .012), (rx + .010 * k, ry_ + .36, ZB + .010)], .0035, 6, RUB))
# ---- 磅秤
kx, ky, kz = -4.60, GY + .42, -7.45; dy, dz = ky + .155, kz + .128
bd = box('body', (kx - .150, ky + .012, kz - .112), (kx + .150, ky + .298, kz + .112), .016, 3, SC); v = to_w(verts(bd)); f = 1 - .235 * np.clip((v[:, 1] - ky - .02) / .28, 0, 1); v[:, 0] = kx + (v[:, 0] - kx) * f; v[:, 2] = kz + (v[:, 2] - kz) * f; set_verts(bd, to_b(v)); add(bd, box('foot', (kx - .158, ky + .006, kz - .120), (kx + .158, ky + .030, kz + .120), .006, 2, SC))
for sx in (-1, 1):
    for sz in (-1, 1): add(lathe('pad', [(.012, 0), (.015, .001), (.0155, .008), (.010, .009)], (kx + sx * .130, ky - .001, kz + sz * .092), 14, RUB))
add(lathe('drum', [(.1225, -.050), (.1225, -.006), (.1205, -.0035), (.1130, -.0035)], (kx, dy, dz), 44, SC, 'z'), lathe('dialbed', [(.1132, -.0030), (.060, -.0030), (0, -.0030)], (kx, dy, dz), 44, WHITEE, 'z'), ring('bezel', (kx, dy, dz + .0035), .1155, .0062, 'z', 48, 8, CHR), ring('bezel2', (kx, dy, dz - .004), .1225, .0030, 'z', 48, 6, CHR))
for sx in (-1, 1): add(screw(kx + sx * .118, ky + .055, kz + .1105, s=1.2), screw(kx + sx * .096, ky + .275, kz + .0905, s=1.2))
add(lathe('zero', [(0, .016), (.0075, .016), (.0088, .014), (.0092, .002), (.0092, 0)][::-1], (kx + .100, ky + .115, kz + .098), 18, CHR, 'z'))
add(lathe('stem', [(.0240, 0), (.0240, .012), (.0180, .018), (.0170, .046), (.0420, .050)], (kx, ky + .296, kz), 20, ST), lathe('pan', [(0, .0495), (.118, .0500), (.135, .0540), (.158, .0720), (.1700, .0835), (.1745, .0860), (.1760, .0845), (.1740, .0810), (.1615, .0690), (.138, .0510), (.120, .0465), (.040, .0460)][::-1], (kx, ky + .300, kz), 48, ST))
# 指針（自己的座標）
RN = plastic('needle', '#a52318', .34, r=.0006, dirt=.2); nd = poly('nd', [(-.0040, -.030), (.0040, -.030), (.0034, -.010), (.0030, 0), (.0008, .0880), (0, .0900), (-.0008, .0880), (-.0030, 0), (-.0034, -.010)], .0014, .0032, .0003, 1, RN); NEED = [nd, lathe('cap', [(.0085, .0015), (.0088, .0050), (.0072, .0072), (0, .0080)], (0, 0, 0), 18, CHR, 'z'), lathe('cw', [(.0075, .0030), (.0078, .0050), (.0060, .0056), (0, .0056)], (0, -.0300, 0), 14, RN, 'z')]
# ---- 秤底下的木箱：前面四條、側面三條、上面三片，釘子
def slat(name, lo, hi, m, tilt=0.0, ax=2):
    q = box(name, lo, hi, .0032, 2, m); v = to_w(verts(q)); c = (np.array(lo) + np.array(hi)) / 2; v += (np.sin(v[:, 0] * 9 + rng.random() * 6) * .0010)[:, None] * np.array([0, 1, .6]); a = math.radians(tilt); d_ = v - c; i, j = [(1, 2), (0, 2), (0, 1)][ax]; r_ = d_.copy(); r_[:, i] = d_[:, i] * math.cos(a) - d_[:, j] * math.sin(a); r_[:, j] = d_[:, i] * math.sin(a) + d_[:, j] * math.cos(a); set_verts(q, to_b(r_ + c)); return q
for i in range(4): y = GY + .018 + i * .1010; add(slat('front', (kx - .282, y, kz + .190), (kx + .282, y + .084 - .006 * rng.random(), kz + .2035), WD, rng.uniform(-.5, .5))); [add(nail(kx + sx * (.262 + .004 * rng.random()), y + yy, kz + .2035)) for sx in (-1, 1) for yy in (.020, .062)]
for sx in (-1, 1):
    for i in range(4): y = GY + .016 + i * .1010; x0, x1 = sorted((kx + sx * .268, kx + sx * .281)); add(slat('sideb', (x0, y, kz - .195), (x1, y + .084, kz + .1890), WZ, rng.uniform(-.5, .5), 0))
    for sz in (-1, 1): add(box('post', (kx + sx * .252 - .016, GY, kz + sz * .172 - .016), (kx + sx * .252 + .016, ky - .018, kz + sz * .172 + .016), .003, 1, WY))
for i in range(4): z = kz - .200 + i * .1045; add(slat('lid', (kx - .290, ky - .0165, z), (kx + .290, ky - .0015, z + .0985), WD, rng.uniform(-.15, .15), 0)); [add(nail(kx + sx * .255, ky - .0015, z + zz, 'y')) for sx in (-1, 1) for zz in (.024, .074)]
add(box('hollow', (kx - .262, GY + .01, kz - .185), (kx + .262, ky - .02, kz + .184), 0, 1, RUB))
# ---- 紙箱：四面、底、封箱膠帶
x, y, z = .98, GY, -7.50; hw, hd, h, t_ = .21, .15, .25, .0055
bx = box('cbox', (x - hw, y, z - hd), (x + hw, y + h, z + hd), .0045, 2, CARD); cut(bx, box('in', (x - hw + t_, y + .006, z - hd + t_), (x + hw - t_, y + h + .1, z + hd - t_), 0, 1, CARD)); v = to_w(verts(bx)); bulge = np.sin(np.clip((v[:, 1] - y) / h, 0, 1) * math.pi) * .0035; v[:, 2] += np.sign(v[:, 2] - z) * bulge * np.cos((v[:, 0] - x) / hw * 1.5); set_verts(bx, to_b(v)); add(bx)
for sx in (-1, 1): xx = x + sx * hw; add(box('tp', (min(xx, xx + sx * .0007), y + h - .068, z - .025), (max(xx, xx + sx * .0007), y + h + .001, z + .025), 0, 1, TAPE))
for k, (yy, w_) in enumerate(((.004, .05),)): add(box('tpb', (x - .02, y + yy, z + hd + .0001), (x + .03, y + yy + .034, z + hd + .0010), 0, 1, TAPE))
FA, FB = [], []
for F_, s in ((FA, -1), (FB, 1)):
    q = box('fl', (-hw + .001, .0002, min(0, s * (hd - .0006))), (hw - .001, .0054, max(0, s * (hd - .0006))), .0018, 1, CARD); F_.append(q)
    for sx in (-1, 1): F_.append(box('crease', (sx * hw * .985 - .002, .0050, min(0, s * hd * .98)), (sx * hw * .985 + .002, .0058, max(0, s * hd * .98)), 0, 1, CARD))
FA.append(box('tape', (-hw + .0005, .0056, -hd - .024), (hw - .0005, .0063, -hd + .0245), 0, 1, TAPE))
# ---- 洋蔥網（自己的座標：勾子在 0）
N_ = []; OB = []
def from_site(name, box_, ratio):
    """把食材的模型讀回來，只留 box_ 裡的那一塊；UV 照原來的，貼圖就可以共用"""
    import rd; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    q = rd.load(HERE + '/../kitchen/assets/m/%s.json' % name)[0]; P_, I_, U_ = q['P'], q['I'], q['U']; k = np.unique(np.round(P_, 5), axis=0, return_inverse=True); w, k = k[0], k[1].ravel(); e_ = np.concatenate([k[I_[:, [0, 1]]], k[I_[:, [1, 2]]]]); lb = cc(coo_matrix((np.ones(len(e_)), (e_[:, 0], e_[:, 1])), (len(w), len(w))))[1]; keep = []
    for c in range(lb.max() + 1):
        m = w[lb == c]; ce = (m.min(0) + m.max(0)) / 2
        if all(box_[0][a] <= ce[a] <= box_[1][a] for a in range(3)): keep.append(c)
    f = np.isin(lb[k[I_[:, 0]]], keep) & (k[I_[:, 0]] != k[I_[:, 1]]) & (k[I_[:, 1]] != k[I_[:, 2]]) & (k[I_[:, 0]] != k[I_[:, 2]]); F_ = I_[f]; ids, inv = np.unique(k[F_].ravel(), return_inverse=True); o = mesh('food', w[ids], [tuple(t) for t in inv.reshape(-1, 3)], None, True, True); l = o.data.uv_layers.new(name='uv'); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', np.stack([U_[F_.ravel()][:, 0], 1 - U_[F_.ravel()][:, 1]], 1).astype('f4').ravel())
    if ratio < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; apply(o)
    return o
ON0 = from_site('f12', ((-.07, -.01, -.05), (.012, .09, .04)), .34); _c = to_w(verts(ON0)); _m = (_c.min(0) + _c.max(0)) / 2
log('洋蔥', len(ON0.data.vertices), _c.min(0).round(3), _c.max(0).round(3))
for i, (px, py, pz, r) in enumerate(((0, -.205, 0, .040), (-.036, -.262, .010, .043), (.038, -.268, -.006, .042), (.002, -.300, .034, .041), (.000, -.335, -.012, .043), (-.004, -.262, -.040, .038), (.030, -.232, .034, .034))):
    q = copy(ON0); v = to_w(verts(q)) - _m; ax = np.array([rng.uniform(-.7, .7), 1, rng.uniform(-.7, .7)]); ax /= np.linalg.norm(ax); tw = rng.random() * 6.28; ca, sa = math.cos(tw), math.sin(tw); v = np.stack([v[:, 0] * ca + v[:, 2] * sa, v[:, 1], -v[:, 0] * sa + v[:, 2] * ca], 1); R_ = rot_to(ax); v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) @ R_.T; set_verts(q, to_b(v * (r / .0365) + np.array([px, py, pz]))); OB.append(q)
drop(ON0)
VV = np.concatenate([to_w(verts(q)) for q in OB]); FF = []; at = 0
for q in OB: FF += [tuple(at + i for i in p.vertices) for p in q.data.polygons]; at += len(q.data.vertices)
tr = BVHTree.FromPolygons([tuple(p) for p in VV], FF); nt, ny = 72, 60; Y = np.linspace(-.392, -.150, ny); RR = np.zeros((ny, nt)); cx = np.array([.001, 0, .000])
for j, yy in enumerate(Y):
    for i in range(nt):
        a = i / nt * 2 * math.pi; d_ = np.array([math.cos(a), 0, math.sin(a)]); hit = tr.ray_cast(tuple(cx + d_ * .2 + np.array([0, yy, 0])), tuple(-d_), .2); RR[j, i] = 0 if hit[0] is None else .2 - hit[3]
from scipy.ndimage import maximum_filter, gaussian_filter
E_ = maximum_filter(RR, size=(9, 13), mode=('nearest', 'wrap')); E_ = gaussian_filter(E_, (3, 3.4), mode=('nearest', 'wrap')); E_ = np.maximum(E_, RR + .0012); top = st(-.215, -.158, Y)[:, None]; E_ = E_ * (1 - top) + .0060 * top; bot = st(-.376, -.392, Y)[:, None]; E_ = E_ * (1 - bot) + .0050 * bot
def env(a, yy): i = (a / (2 * math.pi) * nt) % nt; j = np.clip((yy - Y[0]) / (Y[-1] - Y[0]) * (ny - 1), 0, ny - 1.001); i0, j0 = int(i), int(j); fi, fj = i - i0, j - j0; g = lambda jj, ii: E_[jj, ii % nt]; return (g(j0, i0) * (1 - fi) + g(j0, i0 + 1) * fi) * (1 - fj) + (g(j0 + 1, i0) * (1 - fi) + g(j0 + 1, i0 + 1) * fi) * fj
M_ = 13
for s in (-1, 1):
    for k in range(M_):
        pts = [];
        for t in np.linspace(0, 1, 40): yy = -.1505 - .241 * t; a = k / M_ * 2 * math.pi + s * t * 2.1; r = env(a, yy) + .0012 + (.0005 if s > 0 else 0); pts.append((cx[0] + math.cos(a) * r, yy, cx[2] + math.sin(a) * r))
        N_.append(tube('net', np.array(pts), .00085, 3, NETM, caps=False))
N_ += [tube('neck', [(0, -.152, 0), (.001, -.120, 0), (0, -.082, 0)], [.0062, .0046, .0050], 10, RED), lathe('clip', [(.0062, 0), (.0072, .001), (.0072, .009), (.0062, .010)], (0, -.150, 0), 14, ST), tube('tail', spline([(.002, -.150, .004), (.012, -.160, .012), (.015, -.178, .015)], 8), .0028, 6, RED), tube('cord', spline([(0, -.084, 0), (.004, -.060, .001), (.003, -.030, 0), (0, -.012, 0)], 12), .0022, 6, RED), tube('sh', spline([(0, -.012, .000), (0, -.018, .006), (0, -.010, .0085), (0, -.001, .0065), (0, .008, .0078), (0, .0180, .0070), (0, .0222, 0), (0, .0165, -.0072), (0, .0090, -.0068)], 26), .0017, 7, ST)]
# ---- 米袋：一條一條往袋口收的摺子、綁繩；印的字貼著摺子走
sx_, sy_, sz_ = -5.92, GY, -7.50; YS = [0, .004, .03, .08, .16, .26, .36, .44, .50, .545, .575, .605, .640, .668]; RS = [.150, .182, .212, .230, .238, .233, .215, .180, .128, .072, .049, .066, .094, .108]
def sackp(u, v):
    th = u * 2 * math.pi; yy = np.interp(v, np.linspace(0, 1, len(YS)), YS); R0 = np.interp(v, np.linspace(0, 1, len(YS)), RS); k = st(.26, .53, yy); m_ = st(.575, .64, yy); f = np.zeros_like(th)
    for n, ph, a in ((9, .3, 1.0), (14, 1.7, .55), (5, 4.0, .5), (21, 2.2, .22)): f = f + a * np.sin(n * th + ph + .5 * np.sin(th * 2 + ph))
    R0 = R0 + f * (.0075 * k * (1 - st(.52, .575, yy)) + .0040 * st(.50, .575, yy) + .0095 * m_) + .006 * np.sin(2 * th + 1.1) * np.sin(yy * 9) + .004 * np.sin(3 * th + yy * 14) + .0022 * np.sin(8 * th + yy * 30) * st(.3, .05, yy); sag = .010 * np.sin(yy / .6 * math.pi); lean = .030 * st(.35, .66, yy); return sx_ + np.cos(th) * R0 * 1.05 + lean * .5, sy_ + yy + .010 * f * m_ + .006 * np.sin(th * 3) * m_, sz_ + np.sin(th) * R0 * .97 + sag - lean * .4
def cloth_uv(o, nu, nv, tiles, vs):
    """一圈剛好 tiles 格，接縫才對得起來；vs：每一排的高度（公尺）"""
    l = o.data.uv_layers.new(name='uv'); U = np.zeros((nu * nv * 4, 2), 'f4'); k = 0
    for j in range(nv):
        n = tiles(j)
        for i in range(nu): U[k:k + 4] = [(i / nu * n, vs[j] / .058), ((i + 1) / nu * n, vs[j] / .058), ((i + 1) / nu * n, vs[j + 1] / .058), (i / nu * n, vs[j + 1] / .058)]; k += 4
    l.data.foreach_set('uv', U.ravel())
SK = grid('sack', 64, 46, lambda u, v: sackp(u, v), None, wrap_u=True)
_y = np.interp(np.linspace(0, 1, 47), np.linspace(0, 1, len(YS)), YS); _r = np.interp(np.linspace(0, 1, 47), np.linspace(0, 1, len(YS)), RS); _L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_y), np.diff(_r)))]); cloth_uv(SK, 64, 46, lambda j: 25 if _y[j] < .572 else 10, _L)
with bm(SK) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
IN_ = grid('sackin', 64, 5, lambda u, v: (lambda p, q: tuple(np.array(p[i]) * (1 - .06) + q[i] * .06 for i in range(3)))(sackp(u, 1 - v * .20), (sx_ + .015, sy_ + .60, sz_ - .012)), None, wrap_u=True); cloth_uv(IN_, 64, 5, lambda j: 10, np.linspace(0, .12, 6))
rp = plastic('rope', '#7a2c1c', .85, r=.0004, dirt=.8, grain=2.0); ROP = []
for k in range(3): tt = np.linspace(0, 1, 40); ROP.append(tube('rope', np.stack([sx_ + .0145 + np.cos(tt * 6.283) * (.0530 + .0012 * k), sy_ + .568 + .0060 * k + .0025 * np.sin(tt * 6.283 + k), sz_ - .0115 + np.sin(tt * 6.283) * (.0500 + .001 * k)], 1), .0036, 7, rp, closed=False))
kn = np.array([sx_ + .012, sy_ + .574, sz_ + .044]); ROP += [blob('knot', tuple(kn), (.0100, .0085, .0085), 12, rp), tube('tail', spline([kn, kn + [.020, .004, .014], kn + [.036, -.026, .022], kn + [.034, -.075, .030], kn + [.040, -.120, .040]], 22), .0032, 7, rp), tube('tail', spline([kn, kn + [-.018, .002, .014], kn + [-.034, -.024, .020], kn + [-.040, -.062, .026], kn + [-.036, -.098, .036]], 20), .0032, 7, rp), tube('loop', spline([kn, kn + [-.022, .014, .008], kn + [-.042, .006, .012], kn + [-.030, -.012, .014], kn], 18), .0030, 7, rp)]; P += ROP
stree = BVHTree.FromPolygons([tuple(p) for p in to_w(verts(SK))], [tuple(q.vertices) for q in SK.data.polygons])
def labp(u, v):
    X, Y_, Z = [], [], []
    for uu, vv in zip(np.ravel(u), np.ravel(v)):
        a = 2.45 + (.69 - 2.45) * uu; d_ = np.array([math.cos(a), 0, math.sin(a)]); c = np.array([sx_, sy_ + .10 + vv * .30, sz_]); hit = stree.ray_cast(tuple(c + d_ * .5), tuple(-d_), .6); p = np.array(hit[0]) + d_ * .0014; X.append(p[0]); Y_.append(p[1]); Z.append(p[2])
    return np.array(X).reshape(np.shape(u)), np.array(Y_).reshape(np.shape(u)), np.array(Z).reshape(np.shape(u))
LB = grid('sacklab', 24, 14, labp, None); e = 1.5 / 2048; u0, u1, v0, v1 = .75 + e, 1 - e, .5 + e, .75 - e
uu, vv = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 15)); lu = np.stack([u0 + (u1 - u0) * uu.ravel(), 1 - (v1 + (v0 - v1) * vv.ravel())], 1)
if __name__ == '__main__':
    log('頂點', sum(len(o.data.vertices) for o in P), sum(len(o.data.vertices) for o in N_), len(SK.data.vertices), {k: sum(len(o.data.vertices) for o in L) for k, L in (('A', FA), ('B', FB), ('針', NEED))})
    import collections; c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in P + N_ + OB]; log(c_.most_common(24))
    if sys.argv[1] == 'look':
        [q.data.materials.append(quick('on', '#c08a4a', .4)) for q in OB]; N_ += OB; SK.data.materials.append(quick('jt', '#a8946a', .9)); IN_.data.materials.append(quick('jt2', '#5a4c34', .9)); LB.data.materials.append(quick('lb', '#c9b98f', .9)); [tl(o, (kx, dy, dz)) for o in NEED]; [tl(o, (-7.06, .055, ZB + .13)) for o in N_]; [tl(o, (x, y + .25, z + (.15 if o in FA else -.15))) for o in FA + FB]
        if len(sys.argv) > 3 and sys.argv[3] == 'n': shot(D + sys.argv[2], (-7.06, -.20, ZB + .13), [(.3, .1, 1)], .52, size=620, spp=14); sys.exit()
        w_ = sys.argv[3] if len(sys.argv) > 3 else 'a'
        if w_ == 'a': shot(D + sys.argv[2], (-4.60, -.56, -7.45), [(.35, .30, 1)], 1.15, size=620, spp=14); shot(D + sys.argv[2] + 'b', (-5.92, -.68, -7.50), [(-.2, .35, 1)], 1.05, size=620, spp=14)
        if w_ == 'b': shot(D + sys.argv[2], (.98, -.88, -7.50), [(-.35, .55, 1)], .95, size=620, spp=14); shot(D + sys.argv[2] + 'b', (-5.075, 1.60, ZB + .3), [(.6, -.45, 1)], .75, size=620, spp=14)
    if sys.argv[1] == 'bake':
        jute(); FAR_ = {'needle': (3, 1, 0), 'net': (4, 1, 0), 'flapA': (5, 1, 0), 'flapB': (6, 1, 0)}; SETS = [('needle', NEED), ('net', N_), ('flapA', FA), ('flapB', FB)]
        for k, L in SETS: [tl(o, FAR_[k]) for o in L]
        vertex_ao(OB, n=40, dist=.10, also=()); [tl(o, FAR_['net']) for o in OB]
        for o in P:
            n_ = o.name.split('.')[0]
            if n_ in ('hollow',): dense(.10, o)
            elif n_ in ('sideb', 'post', 'goose'): dense(.6, o)
            elif n_ in ('cbox',): dense(.8, o)
        for o in FA + FB: dense(.8, o)
        for o in N_ + NEED: dense(1.2, o)
        JT = np.array([.74, .62, .42]);
        for q in (SK, IN_):
            v = to_w(verts(q)); n = len(v); dirt = st(.10, .0, v[:, 1] - sy_); c = JT[None] * (1 - .55 * dirt[:, None]) * (1 - .10 * (.5 + .5 * np.sin(v[:, 0:1] * 23 + v[:, 1:2] * 17))); c *= .55 if q is IN_ else 1; set_attr(q, 'tint', np.clip(c * .86, 0, 1) ** 1.0 * .5 / .55)
        fl = [grid('floor', 2, 2, lambda u, v: (-8 + u * 10, GY + 0 * u, ZB + 2 * v), None), grid('wall', 2, 2, lambda u, v: (-8 + u * 10, GY + 3 * v, ZB + 0 * u), None)]
        vertex_ao([SK, IN_], floor=GY, n=40, dist=.22, also=[o for o in P if o.name.startswith(('rope', 'knot', 'front', 'sideb'))]); LB.hide_render = SK.hide_render = IN_.hide_render = True
        J, A, B = prop('shop', P, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=SETS, floor=fl, q=74, nq=76, margin=.0022)
        for j, (k, _) in zip(J[1:], SETS): tl(j, tuple(-np.array(FAR_[k])))
        l = LB.data.uv_layers.new(name='uv') if not LB.data.uv_layers else LB.data.uv_layers.active; vi = np.empty(len(LB.data.loops), 'i4'); LB.data.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', lu[vi].astype('f4').ravel()); n = len(LB.data.vertices); set_attr(LB, 'sss', np.full(n, 18 / 255)); set_attr(LB, 'tint', np.full((n, 3), .5)); set_attr(LB, 'ao', np.ones(n))
        SK2 = join([SK, IN_], 'sack'); OJ = join(OB, 'onions'); tl(OJ, tuple(-np.array(FAR_['net'])))
        export('shop', [dict(o=J[0], name='shop'), *[dict(o=j, name=k) for j, (k, _) in zip(J[1:], SETS)], dict(o=OJ, tex='f12', name='net'), dict(o=SK2, tex='jute', name='sack'), dict(o=LB, tex='none', name='sacklab')])
