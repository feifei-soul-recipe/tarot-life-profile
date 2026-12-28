"""22 號門口（第二夜也用）：保麗龍箱種的蔥、虎尾蘭、黃金葛、落水管、鐵捲門的邊 → front.json
   書店門口的葉蘭、窗台上的番茄和它的窗框 → plants.json。貼圖共用 front；葉子用 leafs 那張，番茄用食材的那一顆"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
import rd
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
GY, ZB, ZW = -1.02, -7.9, -1.905; D = HERE + '/'; rng = np.random.default_rng(9); reset(); REG = json.load(open(D + 'leafs.json')); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); U = rng.uniform
# ---------- 葉子：一片一片疊進同一個大模型
class Leaves:
    def __init__(s): s.V, s.F, s.U, s.A, s.T, s.n = [], [], [], [], [], 0
    def sheet(s, P, reg, ao, tint=(1, 1, 1), tube=False):
        """P：(長, 寬, 3)；reg：貼圖上的哪一格；ao：每一排的明暗"""
        nt, nx = P.shape[:2]; a, b, c, d = REG[reg]; e = .0012; u = np.linspace(a + e, c - e, nx); v = np.linspace(d - e, b + e, nt); s.V.append(P.reshape(-1, 3)); s.U.append(np.stack(np.broadcast_arrays(u[None], v[:, None]), -1).reshape(-1, 2)); s.A.append(np.repeat(ao, nx)); s.T.append(np.tile(np.array(tint) * .5, (nt * nx, 1)))
        for j in range(nt - 1):
            for i in range(nx - 1): q = s.n + j * nx + i; s.F.append((q, q + 1, q + nx + 1, q + nx))
        s.n += nt * nx
    def obj(s, name):
        o = mesh(name, np.concatenate(s.V), s.F, None, True, True); l = o.data.uv_layers.new(name='uv'); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); q = np.concatenate(s.U)[vi]; l.data.foreach_set('uv', np.stack([q[:, 0], 1 - q[:, 1]], 1).astype('f4').ravel()); set_attr(o, 'ao', np.concatenate(s.A)); set_attr(o, 'tint', np.clip(np.concatenate(s.T), 0, 1)); return o
def path(base, az, L, th, n, sag=0.0, wob=0.0):
    """從 base 往上長：th(t) 是跟垂直的夾角。回傳中心線、切線、往外的水平方向"""
    t = np.linspace(0, 1, n); a = np.array([th(x) for x in t]); w = az + wob * np.sin(t * 3.1 + az * 7); h = np.stack([np.cos(w), 0 * t, np.sin(w)], 1); d = h * np.sin(a)[:, None] + np.array([0, 1, 0]) * np.cos(a)[:, None]; p = np.array(base) + np.concatenate([[np.zeros(3)], np.cumsum((d[1:] + d[:-1]) / 2 * L / (n - 1), 0)]); return t, p, d, h
def blade(B, base, az, L, W, th, reg, wf, nt=11, nx=4, fold=.35, twist=0.0, wob=.12, tint=(1, 1, 1), ao0=.35, ripple=0.0):
    t, p, d, h = path(base, az, L, th, nt, wob=wob); side = np.cross(d, h + 1e-6); side = np.cross(h, [0, 1, 0]); side /= np.linalg.norm(side, axis=1, keepdims=True); nn = np.cross(side, d); a = twist * t; sd = side * np.cos(a)[:, None] + nn * np.sin(a)[:, None]; nn = np.cross(sd, d); x = np.linspace(-1, 1, nx + 1); w = W / 2 * wf(t); P = p[:, None] + sd[:, None] * (x[None, :, None] * w[:, None, None]) + nn[:, None] * ((np.abs(x)[None, :] ** 1.6 * w[:, None] * fold + ripple * np.sin(t * 15 + az * 9)[:, None] * x[None, :] ** 2 * np.sign(x)[None, :] * w[:, None])[..., None]); B.sheet(P, reg, ao0 + (1 - ao0) * st(0, .5, t), tint)
def pipe(B, p, r, reg, k=5, ao=None, tint=(1, 1, 1)):
    p = np.asarray(p, float); n = len(p); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); up = np.array([.31, .2, .93]); x = np.cross(d, up); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x); a = np.linspace(0, 2 * np.pi, k + 1); r = np.broadcast_to(r, (n,)); P = p[:, None] + (x[:, None] * np.cos(a)[None, :, None] + y[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]; B.sheet(P, reg, np.ones(n) if ao is None else ao, tint)
# ---------- 蔥
SCB, SC2 = [-1.17, GY + .045, -2.40], [-.66, GY + .300, -2.09]; ON = Leaves(); ys = SC2[1] - .040
for i in range(30):
    cx, cz = SCB[0] + .055 + (i % 8 + .5 + U(-.32, .32)) / 8 * .400, SCB[2] + .055 + (i // 8 + .5 + U(-.30, .30)) / 4 * .200; k = rng.integers(3, 5); hue = U(.86, 1.12)
    for j in range(k):
        az = j / k * 6.283 + U(-.5, .5); L = U(.20, .40) * (1 if j else 1.05); a0, a1 = U(.02, .14), U(.12, .60); kink = rng.random() < .22; tk = U(.52, .78); kk = U(1.1, 2.0); th = (lambda t, a0=a0, a1=a1, kink=kink, tk=tk, kk=kk: a0 + a1 * t ** 1.6 + (kk * float(st(tk - .03, tk + .03, t)) if kink else 0)); t, p, d, h = path((cx + math.cos(az) * .0035, ys - .012, cz + math.sin(az) * .0035), az, L, th, 10); r = .0050 * (1 - .10 * t) * np.clip((1.02 - t) / .30, .06, 1) ** .55
        if kink: r = r * (1 - .35 * np.exp(-((t - tk) / .05) ** 2))
        pipe(ON, p, r * U(.85, 1.1), 'on%d' % (j % 2), 5, .40 + .60 * st(0, .35, t), (hue, hue, hue * .96))
# ---------- 虎尾蘭
SN = Leaves(); pa = (.93, GY, -2.16)
for i in range(14):
    az = i * 2.4; r = .010 + .068 * math.sqrt(i / 14); L = U(.34, .66) * (1.06 - r * 4.0); q = U(.88, 1.12); ln = U(.04, .16) + r * 1.5; blade(SN, (pa[0] + math.cos(az) * r, GY + .162, pa[2] + math.sin(az) * r), az, L, U(.046, .060), lambda t, ln=ln, c=U(-.04, .14): ln + c * t, 'snake%d' % (i % 2), lambda t: np.clip(.62 + 1.1 * t, 0, 1) * np.clip((1.004 - t) / .34, .02, 1) ** .62, 12, 4, .42, U(-.7, .7), .05, (q, q, q), .30)
# ---------- 葉蘭：細的柄，長長的葉子往外垂
def aspi(B, c, k, n):
    for i in range(n):
        az = i * 2.4 + U(-.2, .2); u = math.sqrt((i + .5) / n); r = .012 + .066 * u * k; L = U(.36, .60) * k * (1.05 - .28 * u); a0 = .06 + .42 * u; a1 = U(.55, 1.15) * (.45 + .75 * u); q = U(.86, 1.12); base = (c[0] + math.cos(az) * r, c[1] + .196 * k, c[2] + math.sin(az) * r); wf = lambda t: np.where(t < .24, .085, .085 + .915 * np.sin(np.clip((t - .24) / .76, 0, 1) ** .78 * np.pi) ** .72); blade(B, base, az, L, U(.066, .092) * k, lambda t, a0=a0, a1=a1: a0 + a1 * t ** 1.5, 'aspi%d' % (i % 2), wf, 13, 4, .30, U(-.35, .35), .16, (q, q * U(.97, 1.03), q), .30, .08)
AS = Leaves(); aspi(AS, (-3.62, GY, -2.16), 1.0, 30); ST_ = Leaves(); aspi(ST_, (-7.22, GY, -2.18), 1.15, 30)
# ---------- 黃金葛：心形的葉子，幾條往盆子外面垂
pb = (1.17, GY, -2.06); PO = Leaves()
def heartleaf(B, tip, az, size, pitch, roll, q):
    t = np.linspace(0, 1, 8); x = np.linspace(-1, 1, 7); w = np.interp(t, [0, .06, .18, .34, .55, .78, .93, 1], [.30, .72, .98, 1.0, .80, .42, .13, .0]) * .47; h = np.array([math.cos(az), 0, math.sin(az)]); fwd = h * math.cos(pitch) + np.array([0, 1., 0]) * math.sin(pitch); sd = np.cross(h, [0, 1, 0]); nn = np.cross(sd, fwd); sd = sd * math.cos(roll) + nn * math.sin(roll); nn = np.cross(sd, fwd); back = np.abs(x)[None] * np.exp(-(t[:, None] / .16) ** 2) * .17; P = np.array(tip) + size * (fwd[None, None] * (t[:, None] - back)[..., None] + sd[None, None] * (x[None] * w[:, None])[..., None] + nn[None, None] * ((np.abs(x)[None] ** 1.4 * w[:, None] * .34 - .20 * t[:, None] ** 2)[..., None])); B.sheet(P, 'heart%d' % rng.integers(0, 2), .55 + .45 * st(0, .4, t), q)
for i in range(24):
    az = i * 2.4 + U(-.25, .25); u = math.sqrt((i + .5) / 24); r = .008 + .040 * u; L = U(.07, .13) * (1.15 - .3 * u); a0 = .15 + .75 * u; a1 = U(.1, .7); t, p, d, h = path((pb[0] + math.cos(az) * r, GY + .112, pb[2] + math.sin(az) * r), az, L, lambda t, a0=a0, a1=a1: a0 + a1 * t, 6); pipe(PO, p, .0016, 'stem', 4, .5 + .5 * t); q = U(.88, 1.10); heartleaf(PO, p[-1], az + U(-.4, .4), U(.052, .074), U(-.75, .10) - .35 * u, U(-.35, .35), (q, q, q))
for az, n in ((-1.9, 6), (-.75, 5), (-2.75, 4)):
    c = np.array([pb[0] + math.cos(az) * .05, GY + .118, pb[2] + math.sin(az) * .05]); h = np.array([math.cos(az), 0, math.sin(az)]); p = spline([c, c + h * .040 + [0, .034, 0], c + h * .064 + [0, .012, 0], c + h * .076 + [0, -.045, 0], c + h * .100 + [.01, -.098, 0], c + h * .150 + [.02, -.111, .01], c + h * .185 + [.045, -.110, .01]], 22); p[:, 1] = np.maximum(p[:, 1], GY + .005); pipe(PO, p, .0019, 'stem', 4)
    for j in range(n): q = p[int((j + 1.2) / (n + .4) * 21)]; s = 1 if j % 2 else -1; hh = U(.88, 1.1); heartleaf(PO, q + [0, .004, 0], az + s * U(.6, 1.2), U(.044, .064), U(-.2, .25) if q[1] < GY + .02 else U(-1.0, -.35), s * U(0, .3), (hh, hh, hh))
# ---------- 番茄：主莖綁在竹子上，一片葉子有好幾片小葉；果實掛在前面
def lflet(B, c, dr, up, size, q):
    dr = dr / np.linalg.norm(dr); sd = np.cross(dr, up); sd /= np.linalg.norm(sd); nn = np.cross(sd, dr); t = np.linspace(0, 1, 9); w = np.array([.05, .30, .27, .42, .33, .36, .22, .16, .0]) * U(.9, 1.1); x = np.array([-1, -.5, 0, .5, 1]); saw = np.array([0, .06, -.02, .07, -.02, .06, -.01, .02, 0]); P = np.array(c) + size * (dr[None, None] * (t[:, None] + saw[:, None] * np.abs(x)[None])[..., None] + sd[None, None] * (x[None] * w[:, None])[..., None] + nn[None, None] * ((np.abs(x)[None] * w[:, None] * .30 - .16 * t[:, None] ** 2 + .02 * np.sin(t * 19)[:, None] * np.abs(x)[None])[..., None])); B.sheet(P, 'tom%d' % rng.integers(0, 2), .60 + .40 * st(0, .5, t), q)
FR = []
def tomato(B, x, k, seed):
    z = ZB + .17; H_ = .46 * k; p = np.stack([x + .012 * np.sin(np.linspace(0, 5, 14) + seed), np.linspace(.125 * k, .125 * k + H_, 14), z + .010 * np.cos(np.linspace(0, 4, 14) + seed)], 1); pipe(B, p, np.linspace(.0052, .0026, 14), 'stem', 6)
    for i in range(13):
        f = .14 + .86 * i / 12; c = p[int(f * 13)]; az = i * 2.4 + seed; front = math.sin(az) > .2; L = U(.120, .175) * k * (1.12 - .45 * f); a0 = .75 - .30 * f; a1 = U(.7, 1.2); t, q, d, h = path(c, az, L, lambda t, a0=a0, a1=a1: a0 + a1 * t, 8, wob=.2); q[:, 2] = np.maximum(q[:, 2], ZB + .02); pipe(B, q, np.linspace(.0024, .0012, 8), 'stem', 4); g = U(.86, 1.12)
        for j, tt in ((0, .36), (1, .62), (2, .84)):
            m = int(tt * 7); sd = np.cross(h[m], [0, 1, 0])
            for s in (-1, 1): lflet(B, q[m], sd * s + d[m] * .45, np.array([0, 1., 0]) + h[m] * .3, U(.054, .072) * k * (1 - .18 * abs(j - 1)), (g, g, g))
        lflet(B, q[-1], d[-1], np.array([0, 1., 0]) + h[-1] * .4, U(.068, .086) * k, (g, g, g))
    for dx, dy, dz, r, ripe in ((.085, .215, .112, 1.0, 0), (-.074, .245, .118, .94, 0), (.012, .305, .108, .84, .5), (-.018, .178, .132, 1.04, 0), (.052, .165, .128, .78, 1)):
        c = np.array([x + dx * k, dy * k, z + dz * k]); j = p[np.argmin(np.abs(p[:, 1] - (c[1] + .055)))]; pipe(B, spline([j, (j + c) / 2 + [0, .038, 0], c + [0, .040, 0], c + [0, .0235 * r, 0]], 9), .0017, 'stem', 4); FR.append((c, r * .86, ripe))
tomato(ST_, 4.30, 1.0, .7); tomato(ST_, 4.64, .92, 3.1)
def from_site(name, box_, ratio):
    q = rd.load(HERE + '/../kitchen/assets/m/%s.json' % name)[0]; P_, I_, U_ = q['P'], q['I'], q['U']; w, k = np.unique(np.round(P_, 5), axis=0, return_inverse=True); k = k.ravel(); e_ = np.concatenate([k[I_[:, [0, 1]]], k[I_[:, [1, 2]]]]); lb = cc(coo_matrix((np.ones(len(e_)), (e_[:, 0], e_[:, 1])), (len(w), len(w))))[1]; keep = [c for c in range(lb.max() + 1) if all(box_[0][a] <= (w[lb == c].min(0)[a] + w[lb == c].max(0)[a]) / 2 <= box_[1][a] for a in range(3))]; f = np.isin(lb[k[I_[:, 0]]], keep) & (k[I_[:, 0]] != k[I_[:, 1]]) & (k[I_[:, 1]] != k[I_[:, 2]]) & (k[I_[:, 0]] != k[I_[:, 2]]); F_ = I_[f]; ids, inv = np.unique(k[F_].ravel(), return_inverse=True); o = mesh('food', w[ids], [tuple(t) for t in inv.reshape(-1, 3)], None, True, True); l = o.data.uv_layers.new(name='uv'); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', np.stack([U_[F_.ravel()][:, 0], 1 - U_[F_.ravel()][:, 1]], 1).astype('f4').ravel())
    if ratio < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; apply(o)
    return o
T0_ = from_site('f6', ((-.062, -.002, -.018), (.004, .062, .044)), .42); v_ = to_w(verts(T0_)); top = v_[:, 1].max(); bd = v_[v_[:, 1] < .046]; mid = (bd.min(0) + bd.max(0)) / 2; TO = []
for i, (c, r, ripe) in enumerate(FR):
    o = copy(T0_); a = i * 1.9; ca, sa = math.cos(a), math.sin(a); v = (v_ - mid) * r; v = np.stack([v[:, 0] * ca + v[:, 2] * sa, v[:, 1], -v[:, 0] * sa + v[:, 2] * ca], 1); set_verts(o, to_b(v + c)); n = len(v); body = v_[:, 1] < .0455; g = np.array([[1, 1, 1], [1.0, 1.25, .8], [.62, 1.9, .9]][0 if ripe == 0 else 1 if ripe == .5 else 2]); set_attr(o, 'tint', np.where(body[:, None], np.clip(g[None] * .5, 0, 1), .5)); TO.append(o)
drop(T0_)
# ---------- 盆子、箱子、土（烘焙）
def terra(name, y0):
    TER = Mat(name); w = TER.w(); n1, n2 = TER.noise(9, 5), TER.noise(120, 4, .6); e = TER.edge(.004); a = TER.ao(.03); c = TER.mix(n1 * .6 + n2 * .4, '#7e3f26', '#a9603c'); ring_ = (w[1] * 900 + n1 * 4).sin(); wh = (n1 * .7 + n2 * .5 + (w[1] - (y0 + .06)) * 1.2 - .1).step(.62, .86); c = TER.mix(wh * .42, c, '#c9b7a2'); c = TER.mix((e * 1.4 + (n2 - .5)).step(.55, .95) * .5, c, '#c98d68'); c = TER.mix((1 - a) * .7, c, '#2e1a12'); c = TER.mix((w[1] * -1 + (y0 + .035) + (n1 - .5) * .05).step(-.01, .012) * .55, c, '#33301f'); TER.done(col=c, rough=TER.mix(wh, .74, .88), height=ring_ * .00016 + n2 * .0007); return TER.m
TERM, TERS = terra('terra', GY), terra('terras', 0)
GLZ = painted('glz', '#4d6470', '#8b8a80', rough=.16, r=.002, wear=.5, peel=.2, dirt=.9); BRN = painted('brn', '#5b3a26', '#8d7a60', rough=.22, r=.002, wear=.5, peel=.25, dirt=1.0); WDS = wood('wds', '#6d5236', '#3a2817', 'x', .8, r=.003); BAM = wood('bam', '#a48a55', '#6a5230', 'y', .5, r=.001); TIE = plastic('tie', '#2c6b4a', .4, r=.0004, dirt=.4)
SO = Mat('soil'); n1, n2 = SO.noise(60, 6, .7), SO.noise(260, 4, .7); pe = SO.voro(150); c = SO.mix(n1 * .5 + n2 * .5, '#1a120c', '#4a3626'); c = SO.mix((pe * -1 + .16).step(0, .05) * SO.noise(40, 2).step(.55, .62), c, '#a8a293'); c = SO.mix((1 - SO.ao(.03)) * .6, c, '#0c0806'); SO.done(col=c, rough=.94, height=n1 * .004 + n2 * .002 - pe.step(.2, 0) * .001); SOIL = SO.m
FO = Mat('foam'); w = FO.w(); be = FO.voro(330); n1, n2 = FO.noise(7, 5), FO.noise(70, 4); c = FO.mix(n1 * .5 + n2 * .3, '#b9b8ae', '#d8d7cf'); lo_ = (w[1] * -1 + (GY + .115) + (n1 - .5) * .16).step(-.03, .05); c = FO.mix(lo_ * .55, c, '#6f6a55'); c = FO.mix((1 - FO.ao(.03)) * .7, c, '#3d3a30'); c = FO.mix((n2 * .6 + FO.noise(3, 2) * .6).step(.72, .84) * .35, c, '#8d8a6e'); FO.done(col=c, rough=.82, height=be.step(.0, .5) * -.0008 + n2 * .0008); FOAM = FO.m
G_, PA, PL, BAR = [], [], [], []   # 門口不動的、會轉的盆、書店和番茄、鐵捲門的底桿
def pot(L, c, prof, m, soil_y, soil_r, seg=40):
    L.append(lathe('pot', prof, c, seg, m)); n = 14; q = grid('soil', 26, 6, lambda u, v: (c[0] + np.cos(u * 6.2832) * soil_r * v, c[1] + soil_y + .006 * np.sin(u * 19 + v * 7) * v * (1 - v) + .005 * (1 - v) + .003 * np.sin(u * 44) * v * (1 - v), c[2] + np.sin(u * 6.2832) * soil_r * v), SOIL, wrap_u=True, flip=True); L.append(q)
    for i in range(7): a, r = U(0, 6.28), soil_r * math.sqrt(U(.1, .8)); L.append(blob('peb', (c[0] + math.cos(a) * r, c[1] + soil_y + .004, c[2] + math.sin(a) * r), (U(.004, .008), U(.003, .005), U(.004, .007)), 7, SOIL))
pot(PA, pa, [(0, .002), (.080, .002), (.086, 0), (.089, .003), (.1115, .176), (.1130, .180), (.1240, .1805), (.1262, .184), (.1285, .208), (.1275, .2130), (.1240, .2150), (.1185, .2145), (.1155, .2100), (.1085, .1600), (.105, .15)], TERM, .160, .1085)
pot(G_, pb, [(0, .002), (.062, .002), (.068, 0), (.071, .003), (.082, .060), (.0905, .118), (.0960, .124), (.0995, .134), (.0995, .146), (.0965, .1515), (.0915, .1505), (.0885, .144), (.0820, .110), (.080, .10)], GLZ, .112, .083)
for x, z, k in ((-3.62, -2.16, 1.0), (-7.22, -2.18, 1.15)): pot(PL, (x, GY, z), [(a * k, b * k) for a, b in ((0, .002), (.086, .002), (.092, 0), (.096, .004), (.108, .060), (.113, .064), (.113, .072), (.1095, .076), (.124, .190), (.128, .206), (.139, .212), (.1415, .222), (.1410, .240), (.1375, .249), (.1300, .250), (.1240, .244), (.1150, .200), (.112, .18))], BRN, .196 * k, .114 * k)
for x, k in ((4.30, 1.0), (4.64, .92)):
    pot(PL, (x, 0, ZB + .17), [(a * k, b * k) for a, b in ((0, .002), (.068, .002), (.074, 0), (.077, .003), (.0985, .146), (.1000, .149), (.1100, .1500), (.1120, .153), (.1140, .174), (.1130, .1790), (.1100, .1805), (.1050, .1800), (.1020, .176), (.0950, .135), (.092, .12))], TERS, .132 * k, .0945 * k); PL.append(tube('stake', [(x - .020, .10, ZB + .158), (x - .012, .36 * k, ZB + .160), (x - .006, .68 * k, ZB + .158)], .0052, 8, BAM))
    for y in (.30, .46): PL.append(ring('tie', (x - .006, y * k, ZB + .165), .0125, .0012, (0, 1, .15), 14, 4, TIE))
bx = box('foam', tuple(SCB), tuple(SC2), .011, 3, FOAM); cut(bx, box('h', (SCB[0] + .025, SCB[1] + .030, SCB[2] + .025), (SC2[0] - .025, SC2[1] + .1, SC2[2] - .025), .010, 2, FOAM)); cut(bx, blob('chip', (SC2[0] - .010, SC2[1] + .004, SCB[2] + .006), (.030, .014, .020), 10, FOAM)); cut(bx, blob('chip', (SCB[0] + .16, SC2[1] + .006, SCB[2] + .004), (.018, .011, .016), 9, FOAM)); cut(bx, lathe('h', [(0, -.05), (.007, -.05), (.007, .05), (0, .05)], (SC2[0] - .10, SCB[1] + .042, SCB[2] + .010), 12, FOAM, 'z')); G_.append(bx)
G_.append(grid('soil', 22, 12, lambda u, v: (SCB[0] + .024 + .462 * u, ys + .007 * np.sin(u * 21 + v * 5) * np.sin(v * 13 + 1) + .004 * np.sin(u * 47), SC2[2] - .024 - .262 * v), SOIL))
for i in range(12): G_.append(blob('peb', (U(SCB[0] + .04, SC2[0] - .04), ys + .003, U(SCB[2] + .04, SC2[2] - .04)), (U(.005, .010), U(.004, .006), U(.005, .009)), 7, SOIL))
for z0 in (SCB[2] + .05, SC2[2] - .11): G_.append(box('stick', (SCB[0] - .022, GY, z0), (SC2[0] + .022, GY + .0445, z0 + .060), .004, 2, WDS))
ST = steel('steel', '#a9adad', .32, 'n', dirt=1.3); GAL = steel('gal', '#9da3a3', .44, 'n', dirt=1.7); ALU = steel('alu', '#b9bdbc', .36, 'x', dirt=1.4); ALY = steel('aly', '#b9bdbc', .36, 'y', dirt=1.4); RUB = rubber('rub'); BLK = plastic('blk', '#17191b', .36, r=.0014); CASE = painted('case', '#9da39f', '#77756e', rough=.44, r=.003, wear=.7, peel=.7, dirt=1.4); PVC = plastic('pvc', '#8f938c', .44, r=.003, dirt=1.8); CONC = concrete('conc')
add = lambda *o: G_.extend(o); NZ = (0, 0, -1)
def screw(x, y, z, ax='z', s=1.0, m=None): return lathe('screw', [(0, .0020 * s), (.0042 * s, .0017 * s), (.0053 * s, 0)][::-1], (x, y, z), 8, m or ST, ax)
def rod(name, a, b, r, m, k=7): return tube(name, [a, b], r, k, m)
# ---- 落水管：接頭、管夾、底下斜切的口
px, pz = -1.92, ZW - .060; add(lathe('pipe', [(.0375, .02), (.0380, 0), (.0420, .001), (.0420, 1.20)], (px, GY + .115, pz), 24, PVC), lathe('pipe', [(.0420, 0), (.0420, 1.62)], (px, .28, pz), 24, PVC), lathe('pipe', [(.0420, 0), (.0420, 2.40)], (px, 1.90, pz), 24, PVC))
for y in (.22, 1.82): add(lathe('sock', [(.0425, -.050), (.0475, -.048), (.0480, -.044), (.0480, .044), (.0495, .046), (.0495, .056), (.0475, .058), (.0425, .058)], (px, y, pz), 26, PVC))
for y in (-.48, .92, 2.10):
    add(lathe('clamp', [(.0425, -.012), (.0450, -.012), (.0450, .012), (.0425, .012)], (px, y, pz), 26, GAL), rod('crod', (px, y, pz + .040), (px, y, ZW), .0050, GAL, 8), lathe('cfl', [(0, .006), (.010, .006), (.018, .004), (.019, 0)][::-1], (px, y, ZW - .001), 16, GAL, NZ))
    for s in (-1, 1): add(box('ear', (px + s * .044, y - .012, pz - .0045), (px + s * .066, y + .012, pz + .0045), .001, 1, GAL), screw(px + s * .057, y, pz - .0045, NZ, 1.3))
# ---- 鐵捲門：底桿跟著門動；軌道和箱子不動
import trim; shutter_bar, shutter_rail = trim.make(GAL, ALU, ST, CASE, RUB, BLK, screw); shutter_bar(1.42, 3.70, ZW, -1, BAR); shutter_rail(1.42, 3.70, 1.30, ZW, -1, G_)
# ---- 番茄的窗：鋁框、兩扇、橡膠條、月牙鎖；底下一塊有滴水線的窗台
def zb(name, x0, x1, y0, y1, z0, z1, *a): return box(name, (x0, y0, ZB + min(z0, z1)), (x1, y1, ZB + max(z0, z1)), *a)
W0, W1, H1 = 3.92, 5.08, 1.06
for x, s in ((W0, 1), (W1, -1)): PL.append(zb('fr', min(x, x + s * .034), max(x, x + s * .034), .002, H1, -.050, .026, .0025, 2, ALY)); PL.append(zb('trk', min(x + s * .034, x + s * .040), max(x + s * .034, x + s * .040), .030, H1 - .034, -.012, -.006, .0008, 1, ALY))
PL.append(zb('frh', W0 + .034, W1 - .034, H1 - .034, H1 - .0002, -.050, .026, .0025, 2, ALU)); PL.append(zb('frh', W0 + .034, W1 - .034, .0022, .030, -.050, .026, .0025, 2, ALU))
for z in (.016, -.011, -.037): PL.append(zb('trk', W0 + .034, W1 - .034, .030, .037, z - .002, z + .002, .0008, 1, ALU))
for a, b_, z in ((W0 + .038, 4.520, .004), (4.480, W1 - .038, -.024)):
    for x0, x1 in ((a, a + .034), (b_ - .034, b_)): PL.append(zb('sash', x0, x1, .034, H1 - .038, z - .010, z + .010, .0022, 2, ALY))
    for y0, y1 in ((.034, .078), (H1 - .070, H1 - .038)): PL.append(zb('sashh', a + .034, b_ - .034, y0, y1, z - .009, z + .009, .0022, 2, ALU))
    for x0, x1, y0, y1 in ((a + .034, a + .0375, .078, H1 - .070), (b_ - .0375, b_ - .034, .078, H1 - .070), (a + .0375, b_ - .0375, .078, .0815), (a + .0375, b_ - .0375, H1 - .0735, H1 - .070)): PL.append(zb('gsk', x0, x1, y0, y1, z - .004, z + .006, .0006, 1, RUB))
PL += [lathe('lk', [(0, .012), (.010, .012), (.013, .009), (.013, 0)][::-1], (4.503, .52, ZB + .014), 16, ST), zb('lkh', 4.500, 4.506, .52, .560, .020, .027, .0014, 2, ST)]
sl = box('sill', (3.82, -.078, ZB - .055), (5.18, -.0002, ZB + .32), .007, 3, CONC); cut(sl, box('h', (3.70, -.1, ZB + .284), (5.30, -.070, ZB + .296), .003, 1, CONC)); PL.append(sl)
if __name__ == '__main__':
    objs = dict(scallion=ON.obj('scl'), pot=SN.obj('snk'), pothos=PO.obj('pth'), leaves=AS.obj('asp'), tomato=ST_.obj('stt')); log({k: len(o.data.vertices) for k, o in objs.items()}, '盆', *[sum(len(o.data.vertices) for o in L) for L in (G_, PA, PL, BAR)], '果', sum(len(o.data.vertices) for o in TO))
    if sys.argv[1] == 'look':
        import bpy
        im = bpy.data.images.load(D + 'out/t/leafs_a.webp'); m = bpy.data.materials.new('lf'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .4; [o.data.materials.append(m) for o in objs.values()]; [o.data.materials.append(quick('tm', '#b02a18', .25)) for o in TO]
        V_ = {'a': ((-.915, -.62, -2.25), [(.2, .45, -1)], 1.25), 'b': ((1.05, -.62, -2.12), [(-.15, .35, -1)], 1.35), 'c': ((-3.62, -.62, -2.16), [(.2, .35, -1)], 1.35), 'd': ((4.47, .26, ZB + .17), [(.15, .25, 1)], 1.35), 'e': ((4.5, .45, ZB + .1), [(.35, .25, 1)], 2.0), 'f': ((1.9, -.2, -2.1), [(-.3, .25, -1)], 2.6)}; w_ = sys.argv[3]
        for i, k in enumerate(w_): at, dr, d = V_[k]; shot(D + sys.argv[2] + str(i), at, dr, d, size=560, spp=12)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; W_ = Image.new('RGB', (560 * len(im), 560)); [W_.paste(q, (560 * i, 0)) for i, q in enumerate(im)]; W_.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'bake':
        LV = list(objs.values()); [vertex_ao([o], floor=None, n=28, dist=.16, key='ao2') for o in LV]
        for o in LV: set_attr(o, 'ao', np.clip(np.asarray(attr(o, 'ao')).reshape(-1) * (.25 + .75 * np.asarray(attr(o, 'ao2')).reshape(-1)), 0, 1)); o.data.attributes.remove(o.data.attributes['ao2'])
        vertex_ao(TO, n=28, dist=.10, also=[objs['tomato']])
        for o in LV + TO: o.hide_render = True
        for o in G_ + PA + PL + BAR:
            n_ = o.name.split('.')[0]
            if n_ in ('pot', 'foam'): dense(1.25, o)
            elif n_ in ('hood_', 'guide', 'pipe', 'rubs', 'fr', 'frh', 'trk', 'sash', 'sashh', 'gsk'): dense(.5, o)
            elif n_ in ('bar', 'stick', 'stake', 'sill'): dense(.62, o)
        mv = lambda L, t: [set_verts(o, to_b(to_w(verts(o)) + np.array(t))) for o in L]; mv(PA, (0, 0, -3.0)); mv(BAR, (0, 0, -4.2))
        fl = [grid('floor', 2, 2, lambda u, v: (-9 + u * 18, GY + 0 * u, -7.7 + 6.5 * v), None), grid('wall', 2, 2, lambda u, v: (-9 + u * 18, GY + 7 * v, ZW + .09 + 0 * u), None, flip=True)]
        J, A, B = prop('front', G_, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('potA', PA), ('shutter', BAR), ('plants', PL)], floor=fl, q=74, nq=76, margin=.0018); mv([J[1]], (0, 0, 3.0)); mv([J[2]], (0, 0, 4.2))
        export('front', [dict(o=J[0], name='front'), dict(o=J[1], name='pot'), dict(o=J[2], name='shutter'), dict(o=objs['scallion'], tex='leafs', name='scallion'), dict(o=objs['pot'], tex='leafs', name='pot'), dict(o=objs['pothos'], tex='leafs', name='front')])
        export('plants', [dict(o=J[3], tex='front', name='plants'), dict(o=objs['leaves'], tex='leafs', name='leaves'), dict(o=objs['tomato'], tex='leafs', name='tomato'), dict(o=join(TO, 'toms'), tex='f6', name='tomato')])
