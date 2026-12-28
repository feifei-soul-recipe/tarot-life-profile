"""坐著的貓：身體、頭、耳朵、眼睛、鬍鬚、尾巴。臉朝 -z（跟巷子裡一樣），腳底 y=0。毛是一層一層疊出來的，長度記在 sss，毛往哪裡順記在 ext"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit2 import *
def ell(P, c, r, R=None):
    q = P - np.array(c); q = q @ R if R is not None else q; r = np.array(r); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / r ** 2, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def cap(P, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def path(P, pts, rs):
    o = np.full(P.shape[:-1], 9.0)
    for i in range(len(pts) - 1): o = np.minimum(o, cap(P, pts[i], pts[i + 1], rs[i], rs[i + 1]))
    return o
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k)      # a 挖掉 b
def rx(d): a = math.radians(d); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def rz(d): a = math.radians(d); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def ry(d): a = math.radians(d); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
HUB = np.array([0, .262, -.030]); EYE = np.array([.0195, .0030, -.0290]); RE = .0125
TAIL = spline([(0, .030, .098), (.030, .020, .118), (.070, .0165, .108), (.102, .0155, .070), (.112, .0150, .022), (.104, .0145, -.026), (.080, .0140, -.066), (.046, .0140, -.088), (.012, .0140, -.092), (-.010, .0145, -.086)], 40)
def body(P):
    m = P * np.array([-1, 1, 1]); o = ell(P, (0, .070, .046), (.060, .062, .066)); o = su(o, cap(P, (0, .085, .036), (0, .168, -.006), .056, .047), .03); o = su(o, ell(P, (0, .150, -.028), (.036, .048, .030)), .025)
    for q in (P, m):
        o = su(o, ell(q, (.049, .054, .014), (.027, .050, .056), rx(-18)), .016); o = su(o, ell(q, (.030, .140, -.022), (.019, .040, .026), rx(12)), .02); o = su(o, cap(q, (.027, .118, -.034), (.0225, .050, -.050), .0165, .0112), .014); o = su(o, cap(q, (.0225, .050, -.050), (.0222, .016, -.056), .0108, .0102), .008)
        o = su(o, cap(q, (.056, .016, .034), (.053, .0115, -.020), .014, .0105), .012); f = ell(q, (.0535, .0100, -.030), (.0130, .0095, .0170)); paw = ell(q, (.0222, .0105, -.0640), (.0138, .0100, .0165))
        for i, x in enumerate((-.0088, -.0030, .0030, .0088)): e = abs(i - 1.5); paw = su(paw, ell(q, (.0222 + x, .0088, -.0770 + e * .0026), (.0040, .0070, .0072)), .0022); f = su(f, ell(q, (.0535 + x * .95, .0084, -.0440 + e * .0026), (.0038, .0066, .0070)), .0022)
        o = su(su(o, paw, .005), f, .006)
    o = su(o, cap(P, (0, .172, -.014), (0, .238, -.024), .040, .031), .022); n = len(TAIL); r = np.interp(np.linspace(0, 1, n), [0, .15, .85, 1], [.0155, .0130, .0118, .0100]); o = su(o, path(P, TAIL, r), .006); return np.maximum(o, -P[..., 1] + .0006)
def head(P):
    """貓的臉是平的：額頭圓、鼻樑短、嘴邊兩團寬寬的，眼睛陷在裡面，眼皮蓋住上下"""
    m = P * np.array([-1, 1, 1]); o = ell(P, (0, .0065, .0070), (.0400, .0345, .0400)); o = su(o, ell(P, (0, .0040, -.0190), (.0290, .0240, .0190)), .012); o = su(o, ell(P, (0, -.0040, -.0335), (.0115, .0125, .0150), rx(24)), .008)
    for q in (P, m):
        o = su(o, ell(q, (.0250, -.0110, -.0070), (.0190, .0190, .0210)), .012); o = su(o, ell(q, (.0190, .0165, -.0240), (.0150, .0075, .0110), rz(-10)), .008)
        o = su(o, ell(q, (.0100, -.0165, -.0385), (.0125, .0098, .0120), rz(-6)), .0060)
    o = su(o, ell(P, (0, -.0262, -.0335), (.0112, .0072, .0100)), .0050); o = su(o, ell(P, (0, -.0215, -.0120), (.0210, .0120, .0230)), .010)
    for q in (P, m):
        w = q - EYE; o = su(o, np.linalg.norm(w - np.array([0, 0, .0012]), axis=-1) - (RE + .0030), .0040); R = rz(16); al = ell(w @ R, (0, .0002, -.0110), (.0118, .0088, .0170)); o = ss(o, al, .0010)
    o = ss(o, cap(P, (0, -.0125, -.0520), (0, -.0205, -.0500), .0010, .0010), .0018)
    for q in (P, m): o = ss(o, path(q, np.array([(0, -.0208, -.0500), (.0055, -.0234, -.0475), (.0118, -.0226, -.0410), (.0165, -.0192, -.0320)]), [.0008, .0008, .0007, .0004]), .0014)
    o = su(o, ell(P, (0, -.0078, -.0492), (.0052, .0036, .0034)), .0016); o = su(o, cap(P, (0, -.016, .008), (0, -.050, .012), .0300, .0330), .02); return o
def ear(s):
    """一片彎起來的耳朵：前面開口，邊緣收薄；回傳外面和裡面兩層"""
    def f(u, v, t):
        a = (u - .5) * 2 * 1.80; h = v ** .92; w = .0250 * (1 - h ** 1.7) ** .85 + .0008; d = .0135 * (1 - h ** 1.2) ** .9 + .0004; k = np.cos(a); p = np.stack([np.sin(a) * w * (1 - .10 * np.abs(u - .5) * 2), h * .0480, d * k - .0040 * h], -1); return p
    U, V = 21, 15; u, v = np.meshgrid(np.linspace(0, 1, U), np.linspace(0, 1, V)); A = f(u, v, 0); du = np.gradient(A, axis=1); dv = np.gradient(A, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); th = .0016 * (1 - v ** 3)[..., None] * np.clip((.5 - np.abs(u - .5)) * 9, 0, 1)[..., None] + .00012; B = A - n * th * np.sign((n[V // 3, U // 2] @ np.array([0, 0, 1])) or 1)
    R = ry(-22) @ rz(-20) @ rx(-14); at = np.array([.0245, .0240, .0060]); g = lambda X: (X.reshape(-1, 3) @ R.T + at) * np.array([s, 1, 1]); F = []; n0 = U * V
    for j in range(V - 1):
        for i in range(U - 1): a, b, c, d = j * U + i, j * U + i + 1, (j + 1) * U + i + 1, (j + 1) * U + i; F += [(a, b, c, d)] if s > 0 else [(d, c, b, a)]; F += [(n0 + d, n0 + c, n0 + b, n0 + a)] if s > 0 else [(n0 + a, n0 + b, n0 + c, n0 + d)]
    return np.r_[g(A), g(B)], F, n0
def mk(name, f, lo, hi, step, faces):
    o = sdf(name, f, lo, hi, step); mod(o, 'SMOOTH', factor=.5, iterations=2); apply(o); return lowres(o, faces=faces)
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def nz(P, f, s=0): return np.sin(P[:, 0] * f + 1.3 * s) * np.sin(P[:, 1] * f * 1.13 + 2.1 + s) * np.sin(P[:, 2] * f * .93 + 4.2 + 2 * s)
def pack(rgb): return np.clip(rgb, 0, 1) * .5                                          # tint：0.5 是原來的亮度，這裡直接當顏色用（著色器乘 2）
DARK, WARM, CREAM, PINK = np.array([.250, .225, .218]), np.array([.335, .285, .260]), np.array([.80, .755, .69]), np.array([.62, .40, .37])
def dress_body(o):
    P = to_w(verts(o)); N = to_w(normals(o)); x, y, z = P.T; j = nz(P, 95) * .5 + nz(P, 210, 1) * .35; T = TAIL; d = np.linalg.norm(P[:, None] - T[None], axis=2); k = d.argmin(1); near = d.min(1); tail = st(.026, .016, near) * st(1, 6, k)
    leg = st(.100, .070, y) * st(.0, -.034, z) * (1 - tail) * (np.abs(x) < .045); paw = st(.030, .016, y) * st(.004, -.024, z) * (1 - tail)
    L = .0095 + .0045 * st(.10, .16, y) * st(-.01, -.04, z) + .0035 * st(.185, .235, y) + .002 * st(.0, .06, z); L = L * (1 - leg) + .0042 * leg; L = L * (1 - paw) + .0020 * paw; L = L * (1 - tail) + .0125 * tail; L *= 1 + .12 * j; under = st(-.3, -.8, N[:, 1]) * st(.03, .008, y); L *= 1 - .7 * under
    bib = st(.030 + .012 * st(.19, .23, y), .016 + .012 * st(.19, .23, y), np.abs(x) + .006 * j) * st(-.012 + .02 * st(.19, .23, y), -.040 + .02 * st(.19, .23, y), z + .010 * j) * st(.060, .105, y + .008 * j); toe = st(.036, .024, y + .012 * j) * st(.012, -.012, z) * (1 - tail); w = np.clip(np.maximum(bib, toe), 0, 1)[:, None]; c = DARK + (WARM - DARK) * np.clip(.5 + .5 * nz(P, 30, 3), 0, 1)[:, None] * st(.02, .2, y)[:, None]; c = c * (1 - w) + CREAM * w
    g = np.stack([x * 1.5, np.full(len(x), -1.0), .30 + 1.2 * st(.16, .06, y) * st(-.01, .05, z)], 1); g = g * (1 - paw[:, None]) + np.array([0, -.5, -1.0]) * paw[:, None]; tt = np.gradient(T, axis=0)[k]; tt /= np.linalg.norm(tt, axis=1, keepdims=True); g = g * (1 - tail[:, None]) + tt * tail[:, None]; g += .22 * np.stack([nz(P, 60, 5), nz(P, 70, 6), nz(P, 65, 7)], 1); g -= (g * N).sum(1, keepdims=True) * N; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
    set_attr(o, 'tint', pack(c)); set_attr(o, 'sss', np.clip(L / .020, 0, 1)); set_attr(o, 'ext', octa(g))
def dress_head(o):
    P = to_w(verts(o)) - HUB; N = to_w(normals(o)); x, y, z = P.T; ax = np.abs(x); j = nz(P, 160) * .5 + nz(P, 330, 1) * .35; e = np.linalg.norm((np.stack([ax, y, z], 1) - EYE) * np.array([1, 1.15, .6]), axis=1); rim = st(.0165, .0128, e); nose = st(.0068, .0048, np.linalg.norm((P - np.array([0, -.0072, -.0515])) * np.array([.85, 1.15, 1]), axis=1))
    muz = st(.026, .013, np.linalg.norm((np.stack([ax, y, z], 1) - np.array([.0075, -.019, -.044])) * np.array([1, 1.0, .8]), axis=1) + .004 * j); ruff = st(.024, .036, ax) * st(.012, -.012, y) + st(-.018, -.034, y); L = .0036 + .0022 * st(-.005, .02, z) + .0060 * np.clip(ruff, 0, 1) * st(-.040, -.006, z); L = L * (1 - muz) + .0016 * muz; L *= (1 - .85 * rim) * (1 - nose); L *= 1 + .12 * j
    ear_at = np.linalg.norm(np.stack([ax, y, z], 1) - np.array([.027, .030, .004]), axis=1); L += .003 * st(.020, .010, ear_at); blaze = st(.0050, .0015, ax + .002 * j) * st(.030, .004, y) * st(-.02, -.03, z) * 0; w = np.clip(np.maximum(muz * st(.004, -.006, y + .004 * j), st(-.018, -.026, y + .006 * j) * st(.022, -.004, z)), 0, 1)[:, None]
    c = DARK + (WARM - DARK) * np.clip(.4 + .5 * nz(P, 70, 3), 0, 1)[:, None]; c = c * (1 - w) + CREAM * w; c = c * (1 - rim[:, None]) + np.array([.07, .055, .05]) * rim[:, None]; c = c * (1 - nose[:, None]) + PINK * nose[:, None]; MP = np.array([(0, -.0150), (0, -.0208), (.0055, -.0234), (.0118, -.0226), (.0165, -.0192)]); md = np.min([np.linalg.norm(np.stack([ax, y], 1) - (p0 + np.clip(((np.stack([ax, y], 1) - p0) @ (p1 - p0)) / ((p1 - p0) @ (p1 - p0)), 0, 1)[:, None] * (p1 - p0)), axis=1) for p0, p1 in zip(MP, MP[1:])], axis=0); mouth = st(.0015, .0005, md) * st(-.030, -.036, z); c *= 1 - .75 * mouth[:, None]; L *= 1 - .8 * mouth
    g = P - np.array([0, -.004, -.058]); g += np.stack([np.sign(x) * .010 * st(.01, .03, ax), -.030 * np.clip(ruff, 0, 1), np.zeros(len(x))], 1); g -= (g * N).sum(1, keepdims=True) * N; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); g += .18 * np.stack([nz(P, 120, 5), nz(P, 140, 6), nz(P, 130, 7)], 1)
    set_attr(o, 'tint', pack(c)); set_attr(o, 'sss', np.clip(L / .020, 0, 1)); set_attr(o, 'ext', octa(g))
def dress_ear(o, s, n0):
    P = to_w(verts(o)) - HUB; N = to_w(normals(o)); n = len(P); inside = np.arange(n) >= n0; tip = np.array([s * .043, .076, .001]); h = np.clip((P[:, 1] - .026) / .05, 0, 1); i = np.arange(n) % n0; u = (i % 21) / 20; edge = np.abs(u - .5) * 2; out = ~inside if o['flip'] else inside; L = np.where(out, .0019, .0011 + .0085 * st(.45, .95, edge) * (1 - h) ** .7 * (s * (u - .5) < .6)); c = np.where(out[:, None], DARK * .95, PINK * 1.05 * (1 - .30 * h[:, None])); lt = (~out) * st(.55, .95, edge) * (1 - h * .6); c = c * (1 - lt[:, None]) + np.array([.52, .47, .44]) * lt[:, None]; g = tip - P; g -= (g * N).sum(1, keepdims=True) * N; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); set_attr(o, 'tint', pack(c)); set_attr(o, 'sss', np.clip(L / .020, 0, 1)); set_attr(o, 'ext', octa(g))
def fur_tex(path, n=256, seed=4):
    """一根一根的毛：紅色是這裡的毛有多高，綠色是深淺，藍色是大一點的一撮一撮"""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    rg = np.random.default_rng(seed); H = np.zeros((n, n)); S_ = np.full((n, n), .5); m = 1500; yy, xx = np.mgrid[-4:5, -4:5]
    for q in range(m): cx, cy, r, h, s_ = rg.random() * n, rg.random() * n, 2.1 + 1.5 * rg.random(), .45 + .55 * rg.random() ** .7, rg.random(); ix, iy = int(cx), int(cy); d = np.hypot(xx - (cx - ix), yy - (cy - iy)) / r; v = h * np.clip(1 - d ** 1.6, 0, 1); a, b = (iy + yy) % n, (ix + xx) % n; t = v > H[a, b]; H[a, b] = np.where(t, v, H[a, b]); S_[a, b] = np.where(t, s_, S_[a, b])
    c = gaussian_filter(rg.random((n, n)), 9, mode='wrap'); c = (c - c.min()) / (c.max() - c.min()); Image.fromarray((np.stack([H, S_, c], 2) * 255).astype('u1')).save(path, quality=88, method=6); log('毛', os.path.getsize(path) // 1024, 'KB')
def lid():
    """眼皮：半顆比眼睛大一點的球，也長短短的毛；邊緣收成一圈深色的眼線。閉起來的時候，上下兩片碰在一起就是一道彎彎的縫"""
    r = 1.125 * RE; T = np.r_[np.linspace(0, 1.12, 10), 1.20, 1.28, 1.35, 1.42]; l = lathe('lid', ([(r * math.sin(t), r * math.cos(t)) for t in T] + [(1.10 * RE * math.sin(1.47), 1.10 * RE * math.cos(1.47)), (1.03 * RE * math.sin(1.44), 1.03 * RE * math.cos(1.44))])[::-1], (0, 0, 0), 30, None, (0, 1, 0))
    v = to_w(verts(l)); n = v / np.linalg.norm(v, axis=1, keepdims=True); th = np.arccos(np.clip(n[:, 1], -1, 1)); an = np.arctan2(n[:, 2], n[:, 0]); e = st(.96, 1.26, th); m = len(v)
    q = np.empty(len(l.data.loops), 'i4'); l.data.loops.foreach_get('vertex_index', q); set_uv(l, (np.stack([r * th * np.cos(an), r * th * np.sin(an)], 1) / .030)[q]); set_attr(l, 'tint', DARK * .70 * (1 - e[:, None]) + np.array([.055, .043, .040]) * e[:, None]); set_attr(l, 'sss', .105 * (1 - st(1.05, 1.30, th))); set_attr(l, 'ao', .92 - .30 * st(.5, 1.3, th))
    d = np.array([0, .74, .67]); d = d - n * (n @ d)[:, None]; set_attr(l, 'ext', octa(d)); return l
if __name__ == '__main__':
    reset(); D = HERE + '/'; b = mk('body', body, (-.10, -.002, -.115), (.14, .285, .140), .0030, 7600); h = mk('head', head, (-.056, -.062, -.066), (.056, .052, .058), .0015, 7600); set_verts(h, to_b(to_w(verts(h)) + HUB)); ears, eyes, lids = [], [], []
    for s in (-1, 1): V, F, n0 = ear(s); q = mesh('ear', V + HUB, F, None, True, True); a = to_w(normals(q)); q['flip'] = int(a[n0 // 2][2] > 0); ears.append((q, s, n0))
    for o in (b, h): o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    whi = []; rg = np.random.default_rng(3)
    for s in (-1, 1):
        for r_ in range(3):
            for c_ in range(4): a = HUB + np.array([s * (.0105 + .0030 * c_), -.0135 - .0032 * r_, -.0495 + .0034 * c_]); L_ = .040 + .018 * rg.random(); d = np.array([s * (.9 + .1 * c_), .20 - .20 * r_ + .1 * rg.random(), -.22 + .30 * c_ + .1 * rg.random()]); d /= np.linalg.norm(d); t = np.linspace(0, 1, 7)[:, None]; whi.append(tube('w', a + d * L_ * t + np.array([0, -.012, .010]) * t ** 2, .00030 * (1 - t[:, 0] * .8), 4, None))
        for c_ in range(2): a = HUB + np.array([s * (.0165 + .003 * c_), .0200, -.0320]); t = np.linspace(0, 1, 6)[:, None]; whi.append(tube('w', a + np.array([s * .35, 1, -.45]) * .026 * t + np.array([0, -.006, .012]) * t ** 2, 0.00016 * (1 - t[:, 0] * .8), 4, None))
    W = join(whi, 'whisker'); n = len(W.data.vertices); set_attr(W, 'tint', np.where((to_w(verts(W))[:, 1] > HUB[1] + .012)[:, None], .38, .80) * np.ones((n, 3))); set_attr(W, 'sss', np.full(n, 16 / 255)); set_attr(W, 'ext', np.tile([.35, 0.0], (n, 1)))
    dress_body(b); dress_head(h); [dress_ear(q, s, n0) for q, s, n0 in ears]; H = [h] + [e[0] for e in ears]
    for o in [b, *H]: unwrap(o, 'smart', 70, .002, pack=True); metres(o, .030)
    vertex_ao([b], floor=0.0, n=32, dist=.09); vertex_ao(H, n=32, dist=.07); [set_attr(e[0], 'ao', .55 + .45 * attr(e[0], 'ao')) for e in ears]; log('遮蔽好了')
    for s in (-1, 1):
        q = lathe('eye', [(RE * math.sin(t), RE * math.cos(t)) for t in np.linspace(0, 1.75, 14)], (0, 0, 0), 28, None, (0, 0, -1)); v = to_w(verts(q)); th = np.arccos(np.clip(-v[:, 2] / RE, -1, 1)); an = np.arctan2(v[:, 1], v[:, 0]); bul = 1 + .10 * np.exp(-(th / .55) ** 2); m = len(v); set_attr(q, 'ext', np.stack([.5 + .5 * np.cos(an) * th / 1.8, .5 + .5 * np.sin(an) * th / 1.8], 1)); set_attr(q, 'tint', np.tile([.80, .56, .20], (m, 1))); set_attr(q, 'sss', np.full(m, 18 / 255)); R = ry(-s * 9) @ rx(2); set_verts(q, to_b(v * bul[:, None] @ R.T + HUB + EYE * np.array([s, 1, 1]))); eyes.append(q)
        lids.append(lid())
    for q in eyes: 
        v = to_w(verts(q)); y = (v[:, 1] - HUB[1] - EYE[1]) / RE; set_attr(q, 'ao', np.clip(1 - .75 * st(.15, .95, y) - .25 * st(-.4, -.95, y), .1, 1))
    HE = join(H, 'cat_head'); EY = join(eyes, 'cat_eye'); set_verts(HE, to_b(to_w(verts(HE)) - HUB)); set_verts(EY, to_b(to_w(verts(EY)) - HUB)); set_verts(W, to_b(to_w(verts(W)) - HUB)); drop(lids[1])
    export('cat', [dict(o=b, tex='none', name='cat_body'), dict(o=HE, tex='none', name='cat_head'), dict(o=EY, tex='none', name='cat_eye'), dict(o=W, tex='none', name='cat_whisker'), dict(o=lids[0], tex='none', name='cat_lid')]); fur_tex(OUT + '/t/fur.webp'); json.dump(dict(hub=HUB.tolist(), eye=EYE.tolist(), re=RE), open(D + 'cat_info.json', 'w'))
