"""葉子的工具：一片一片疊進同一個大模型，用 leafs 那張貼圖"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
from mats import *
D = HERE + '/'; REG = json.load(open(D + 'leafs.json')); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); rng = np.random.default_rng(5); U = rng.uniform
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
def heartleaf(B, tip, az, size, pitch, roll, q):
    t = np.linspace(0, 1, 8); x = np.linspace(-1, 1, 7); w = np.interp(t, [0, .06, .18, .34, .55, .78, .93, 1], [.30, .72, .98, 1.0, .80, .42, .13, .0]) * .47; h = np.array([math.cos(az), 0, math.sin(az)]); fwd = h * math.cos(pitch) + np.array([0, 1., 0]) * math.sin(pitch); sd = np.cross(h, [0, 1, 0]); nn = np.cross(sd, fwd); sd = sd * math.cos(roll) + nn * math.sin(roll); nn = np.cross(sd, fwd); back = np.abs(x)[None] * np.exp(-(t[:, None] / .16) ** 2) * .17; P = np.array(tip) + size * (fwd[None, None] * (t[:, None] - back)[..., None] + sd[None, None] * (x[None] * w[:, None])[..., None] + nn[None, None] * ((np.abs(x)[None] ** 1.4 * w[:, None] * .34 - .20 * t[:, None] ** 2)[..., None])); B.sheet(P, 'heart%d' % rng.integers(0, 2), .55 + .45 * st(0, .4, t), q)
