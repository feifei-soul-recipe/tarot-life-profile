"""鐵窗、瓦斯桶、綠色的鐵門、鐵捲門的軌道、一疊報紙、抽風機、水表。main：鐵窗；gap：空巷子那一節；gas：瓦斯桶（自己的座標）"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
GY, ZB, ZW = -1.02, -7.9, -1.905; D = HERE + '/'; rng = np.random.default_rng(5); reset()
GAL = steel('gal', '#9da3a3', .46, 'n', dirt=1.6); ALU = steel('alu', '#b9bdbc', .36, 'x', dirt=1.4); ALZ = steel('alz', '#aeb3b2', .34, 'z', dirt=1.4); ST = steel('steel', '#a9adad', .32, 'n', dirt=1.3); BRS = steel('brs', '#b08a4a', .30, 'n', dirt=1.7); CASE = painted('case', '#a9aba2', '#77756e', rough=.44, r=.003, wear=.7, peel=.7, dirt=1.4); BLK = plastic('blk', '#17191b', .36, r=.0014); RUB = rubber('rub'); GRN = painted('grn', '#35564a', '#6a6258', rough=.36, r=.0028, wear=1.1, peel=1.1, dirt=1.3); IRON = painted('iron', '#2c3b39', '#6d5a48', rough=.46, r=.0022, wear=1.0, peel=1.0, dirt=1.2)
GASA = painted('gasa', '#8b938c', '#6c6156', rough=.40, r=.004, wear=1.2, peel=1.0, dirt=1.5); GASB = painted('gasb', '#6f8390', '#6a5f55', rough=.40, r=.004, wear=1.2, peel=1.1, dirt=1.5); HOSE = plastic('hose', '#c2631d', .42, r=.0008, dirt=.9); REDP = plastic('redp', '#a32a1c', .36, r=.001, dirt=.6); GREYP = plastic('greyp', '#a9a99f', .42, r=.002, dirt=1.2); GLS = plastic('gls', '#10181c', .10, r=.0001, dirt=.5, scuff=0); CUR = plastic('cur', '#5e564a', .92, r=.001, dirt=1.0); CON = concrete('con'); STR = plastic('str', '#b9c4c4', .4, r=.0004, dirt=.5)
def newsprint():
    m = Mat('news'); w = m.w(); n = m.noise(40, 4); l = (w[1] * 2600 + m.noise(20, 3) * 5).sin(); a = m.ao(.02); c = m.mix(n * .5 + l * .22 + .25, '#7d7462', '#bdb39c'); c = m.mix((w[1] * -1 + (GY + .030) + (n - .5) * .03).step(-.008, .010) * .6, c, '#4a3f2e'); c = m.mix((1 - a) * .7, c, '#2a241b'); m.done(col=c, rough=.92, height=l * .00025 + n * .0006); return m.m
NEWS = newsprint()
def tl(o, t): set_verts(o, to_b(to_w(verts(o)) + np.array(t))); return o
def screw(x, y, z, ax='z', s=1.0, m=None): return lathe('screw', [(0, .0020 * s), (.0042 * s, .0017 * s), (.0053 * s, 0)][::-1], (x, y, z), 8, m or ST, ax)
def rod(name, a, b, r, m, k=7): return tube(name, [a, b], r, k, m)
import trim; shutter_bar, shutter_rail = trim.make(GAL, ALU, ST, CASE, RUB, BLK, screw)
def hole(cx, cy, w, h, r=.004): return rrect(w, h, r, 4, (cx, cy))[::-1]
def zbox(name, x0, x1, y0, y1, z0, z1, *a): return box(name, (x0, y0, min(z0, z1)), (x1, y1, max(z0, z1)), *a)
# ---------- 鋁窗：框、兩扇、玻璃、後面拉一半的窗簾；外面一座鐵窗花
def sash(x0, x1, y0, y1, z, d, L, curtain=True):
    f = lambda *q: zbox(q[0], q[1], q[2], q[3], q[4], z + d * q[5], z + d * q[6], .0018, 1, q[7]); w = x1 - x0; xm = (x0 + x1) / 2
    L += [f('wf', x0, x0 + .034, y0, y1, -.075, .008, ALZ), f('wf', x1 - .034, x1, y0, y1, -.075, .008, ALZ), f('wf', x0 + .0335, x1 - .0335, y1 - .034, y1, -.075, .0078, ALU), f('wf', x0 + .0335, x1 - .0335, y0, y0 + .030, -.075, .012, ALU), f('track', x0 + .03, x1 - .03, y0 + .028, y0 + .036, -.030, -.026, ALU), f('track', x0 + .03, x1 - .03, y0 + .028, y0 + .036, -.052, -.048, ALU)]
    for a, b, zz in ((x0 + .030, xm + .018, -.024), (xm - .018, x1 - .030, -.046)):
        ya, yb = y0 + .032, y1 - .030; L += [f('sf', a, a + .036, ya, yb, zz - .011, zz + .011, ALZ), f('sf', b - .036, b, ya, yb, zz - .011, zz + .011, ALZ), f('sf', a + .0355, b - .0355, ya, ya + .046, zz - .0108, zz + .0106, ALU), f('sf', a + .0355, b - .0355, yb - .036, yb, zz - .0108, zz + .0106, ALU), f('glass', a + .03, b - .03, ya + .04, yb - .03, zz - .003, zz + .001, GLS)]
    L += [f('latch', xm - .012, xm + .012, (y0 + y1) / 2 - .022, (y0 + y1) / 2 + .022, -.013, -.004, BLK), f('pullw', x0 + .042, x0 + .052, (y0 + y1) / 2 - .05, (y0 + y1) / 2 + .05, -.013, -.006, BLK)]
def grille(x0, x1, y0, y1, z, dep, d, L, rail=None):
    """鐵窗花：直的鐵條、中間一排圓圈、上面一排小拱；四個角接回牆上"""
    zf = z + d * dep; w = x1 - x0; h = y1 - y0; n = max(5, round(w / .118)); X = np.linspace(x0, x1, n + 1); rb = [rail] if rail else [y0]; ya, yb = y0 + h * .56, y0 + h * .56 + w / n * 1.02
    for y in (y0, ya, yb, y1): L.append(rod('gh', (x0 - .006, y, zf), (x1 + .006, y, zf), .0072 if y in (y0, y1) else .0055, IRON))
    if rail: L.append(rod('gh', (x0, rail, zf), (x1, rail, zf), .0055, IRON))
    for i, x in enumerate(X):
        e = i in (0, n); L.append(rod('gv', (x, y0, zf), (x, ya, zf), .0075 if e else .0052, IRON)); L.append(rod('gv', (x, yb, zf), (x, y1, zf), .0075 if e else .0052, IRON)); L.append(rod('gv', (x, ya, zf), (x, yb, zf), .0075 if e else .0045, IRON))
        if not e: L.append(blob('kn', (x, ya, zf), (.0085, .0085, .0085), 6, IRON)); L.append(blob('kn', (x, yb, zf), (.0085, .0085, .0085), 6, IRON))
    for i in range(n):
        cx = (X[i] + X[i + 1]) / 2; r = w / n * .5 - .006; L.append(ring('gc', (cx, (ya + yb) / 2, zf), r, .0042, 'z', 18, 5, IRON)); L.append(blob('gd', (cx, (ya + yb) / 2, zf), (.010, .010, .0055), 7, IRON))
        for s in range(4): a = s * math.pi / 2 + math.pi / 4; c = np.array([cx, (ya + yb) / 2, zf]); u = np.array([math.cos(a), math.sin(a), 0]); L.append(rod('gp', c + u * .008, c + u * r, .0028, IRON, 5))
        t = np.linspace(0, math.pi, 9); q = w / n * .5; L.append(tube('ga', np.stack([cx + np.cos(t) * q, y1 - .070 + np.sin(t) * min(q, .060), np.full(9, zf)], 1), .0036, 5, IRON))
    for x in (x0, x1):
        for y in (y0, y1): L.append(rod('gs', (x, y, z - d * .002), (x, y, zf), .0072, IRON)); L.append(zbox('pl', x - .020, x + .020, y - .020, y + .020, z, z + d * .004, .001, 1, IRON)); L.append(screw(x, y + .013, z + d * .004, (0, 0, d))); L.append(screw(x, y - .013, z + d * .004, (0, 0, d)))
MAIN = []; sash(-7.95, -6.95, .05, 1.05, ZB, 1, MAIN); grille(-8.0, -6.90, .0, 1.115, ZB, .13, 1, MAIN, rail=.069); MAIN.append(zbox('sill', -8.02, -6.88, -.012, .046, ZB - .02, ZB + .052, .006, 2, CON))
# ---------- 空巷子那一節
G_ = []; sash(-1.05, -.25, .25, .95, ZW, -1, G_); grille(-1.07, -.23, .222, .985, ZW, .10, -1, G_)
for x0, x1, y1, z, d in ((-4.70, -2.30, 1.25, ZW, -1), (1.70, 4.50, 1.30, ZW, -1), (2.50, 4.90, 1.28, ZB, 1)): shutter_bar(x0, x1, z, d, G_); shutter_rail(x0, x1, y1, z, d, G_)
# 綠色的鐵門：上半是欄杆和紗網，下半是壓出來的菱形
a, b_, y0, y1 = -3.447, -2.603, GY + .020, 1.048; cx, w = (a + b_) / 2, b_ - a; uy0, uy1 = -.02, .955
G_.append(poly('leaf', rrect(w, y1 - y0, .004, 3, (cx, (y0 + y1) / 2)), .030, ZB - .050, .0030, 2, GRN, holes=[hole(cx, (uy0 + uy1) / 2, w - .19, uy1 - uy0, .010)])); G_.append(poly('lip', rrect(w - .160, uy1 - uy0 + .030, .012, 4, (cx, (uy0 + uy1) / 2)), .0085, ZB - .0210, .003, 1, GRN, holes=[hole(cx, (uy0 + uy1) / 2, w - .196, uy1 - uy0 - .006, .008)])); G_.append(zbox('mesh_', a + .09, b_ - .09, uy0 - .005, uy1 + .005, ZB - .047, ZB - .044, 0, 1, BLK))
X = np.linspace(a + .098, b_ - .098, 9)
for i, x in enumerate(X): G_.append(rod('db', (x, uy0, ZB - .026), (x, uy1, ZB - .026), .0050, GRN, 6))
for y in (.20, .72): G_.append(zbox('dr', a + .094, b_ - .094, y - .007, y + .007, ZB - .031, ZB - .021, .001, 1, GRN))
for i in range(8):
    c = ((X[i] + X[i + 1]) / 2, .46, ZB - .026); t = np.linspace(0, 2 * math.pi, 15)[:-1]; G_.append(tube('sw', np.stack([c[0] + np.sin(t) * .034, c[1] + np.cos(t) * .150, np.full(14, c[2])], 1), .0034, 5, GRN, closed=True))
for y0_, y1_ in ((GY + .11, -.130),):
    cy = (y0_ + y1_) / 2; h = y1_ - y0_; G_.append(poly('pn', rrect(w - .16, h, .010, 4, (cx, cy)), .0090, ZB - .0215, .0040, 1, GRN, holes=[hole(cx, cy, w - .194, h - .034, .006)])); q = np.array([(cx - w * .30, cy), (cx, cy + h * .36), (cx + w * .30, cy), (cx, cy - h * .36)]); G_.append(poly('dia', [tuple(p) for p in q[::-1]], .0070, ZB - .0212, .0045, 1, GRN))
G_.append(zbox('kick', a + .012, b_ - .012, GY + .028, GY + .095, ZB - .0205, ZB - .0180, .0008, 1, ST)); [G_.append(screw(x, y, ZB - .0180)) for x in np.linspace(a + .04, b_ - .04, 5) for y in (GY + .042, GY + .082)]
kx = b_ - .052; G_ += [poly('lockb', rrect(.062, .150, .008, 4, (kx, -.055)), .026, ZB - .0205, .003, 2, ST), lathe('ro', [(0, .010), (.012, .010), (.024, .0065), (.0265, 0)][::-1], (kx, -.020, ZB + .0055), 22, BRS, 'z'), lathe('kb', [(.0075, .006), (.0080, .026), (.0200, .032), (.0245, .042), (.0225, .054), (.0120, .060), (0, .0605)], (kx, -.020, ZB + .0055), 22, BRS, 'z'), lathe('cy', [(0, .008), (.0085, .008), (.0100, .006), (.0105, 0)][::-1], (kx, -.098, ZB + .0055), 18, BRS, 'z'), zbox('kh', kx - .001, kx + .001, -.103, -.092, ZB + .0134, ZB + .0139, 0, 1, BLK)]
for y in (-.72, .02, .82): G_.append(lathe('hg', [(0, -.050), (.0090, -.050), (.0100, -.046), (.0100, .046), (.0090, .050), (0, .050)], (a + .003, y, ZB - .012), 12, ST))
# 一疊報紙：對折過，折的那邊是圓的
top = GY + .1115; y = GY + .001; k = 0
while y < top - .004:
    th = min(.0085 + .0055 * rng.random(), top - y); cxp, czp = -1.240 + rng.uniform(-.010, .010), -7.620 + rng.uniform(-.008, .008); rot = math.radians(rng.uniform(-5, 5)); last = top - y - th < .004
    if last: cxp, czp, rot = -1.240, -7.620, 0
    pr = [(-.180, 0), (.172, 0), (.1785, th * .22), (.1800, th * .5), (.1785, th * .78), (.172, th), (-.180, th), (-.1795, th * .72), (-.1788, th * .5), (-.1797, th * .28)]; q = poly('paper', pr, .238, -.119, .0004, 1, NEWS); v = to_w(verts(q)); sg = .0022 * np.sin(v[:, 0] * 9 + k) * np.cos(v[:, 2] * 12 + k) * (0 if last else 1); ca, sa = math.cos(rot), math.sin(rot); v = np.stack([cxp + v[:, 0] * ca - v[:, 2] * sa, y + v[:, 1] + sg * (v[:, 1] > th * .5), czp + v[:, 0] * sa + v[:, 2] * ca], 1); set_verts(q, to_b(v)); G_.append(q); y += th * .93; k += 1
for ax in (0, 1):
    hx, hz = .184, .123; pts = []
    if ax == 0: pts = [(-hx, .001), (-hx - .001, .060), (-hx + .002, .1128), (0, .1140), (hx - .002, .1128), (hx + .001, .060), (hx, .001)]; p3 = [(-1.24 + a_, GY + b, -7.612 + .004 * math.sin(a_ * 20)) for a_, b in pts]
    else: pts = [(-hz, .001), (-hz - .001, .060), (-hz + .002, .1130), (0, .1146), (hz - .002, .1130), (hz + .001, .060), (hz, .001)]; p3 = [(-1.232, GY + b, -7.62 + a_) for a_, b in pts]
    q = resample(np.array(p3), 40, False); G_.append(tube('twine', q, .0016, 5, STR))
c = np.array([-1.232, GY + .1150, -7.612]); G_ += [blob('tw', tuple(c), (.0060, .0040, .0050), 8, STR), tube('twine', spline([c, c + [.018, .008, .012], c + [.032, -.0005, .020], c + [.055, -.0005, .018]], 16), .0014, 5, STR), tube('twine', spline([c, c + [-.014, .009, .010], c + [-.030, .003, .018], c + [-.016, .000, .028], c], 16), .0014, 5, STR)]
# 抽風機：圓的框、葉片、鐵網，上面有遮雨的罩子
fc = np.array([-4.95, .62, ZB + .060]); R = .135; circ = [[(fc[0] + math.cos(q) * (R + .004), fc[1] + math.sin(q) * (R + .004)) for q in np.linspace(0, 2 * math.pi, 33)[:-1]][::-1]]; G_ += [poly('fanb', rrect(.300, .300, .006, 3, (fc[0], fc[1])), .0605, ZB + .0005, .001, 1, CASE, holes=circ), poly('fanp', rrect(.330, .330, .018, 5, (fc[0], fc[1])), .018, fc[2] + .001, .004, 2, CASE, holes=[[(fc[0] + math.cos(q) * R, fc[1] + math.sin(q) * R) for q in np.linspace(0, 2 * math.pi, 33)[:-1]][::-1]]), lathe('fanw', [(R + .003, .028), (R, .030), (R - .002, .010), (R - .004, -.050), (0, -.050)][::-1], fc, 34, BLK, 'z'), lathe('fanm', [(0, .006), (.022, .006), (.030, .001), (.030, -.045)][::-1], fc, 18, GREYP, 'z')]
for k in range(5):
    a0 = k * 2 * math.pi / 5
    def bl(u, v, a0=a0): r = .028 + (R - .040) * u; q = a0 + (v - .5) * (.95 - .2 * u); return fc[0] + np.cos(q) * r, fc[1] + np.sin(q) * r, fc[2] - .012 + (v - .5) * .030
    q = grid('fb', 5, 5, bl, GREYP); mod(q, 'SOLIDIFY', thickness=.0016); apply(q); G_.append(q)
for r in np.linspace(.030, R + .001, 5): G_.append(ring('fr', tuple(fc + [0, 0, .030]), r, .0016, 'z', 30, 4, ST))
for k in range(6): q = k * math.pi / 3; u = np.array([math.cos(q), math.sin(q), 0]); G_.append(rod('fs', fc + [0, 0, .031] + u * .024, fc + [0, 0, .031] + u * (R + .008), .0018, ST, 4))
hd = grid('hood', 14, 4, lambda u, v: (fc[0] - .185 + .370 * u, fc[1] + .185 - .095 * v ** 1.4 + 0 * u, ZB + .002 + .220 * v), CASE); mod(hd, 'SOLIDIFY', thickness=.0024); apply(hd); G_.append(hd)
for s in (-1, 1): q = poly('hs', [(ZB + .001, fc[1] + .185), (ZB + .224, fc[1] + .090), (ZB + .224, fc[1] + .070), (ZB + .001, fc[1] - .05)], .0022, 0, .0005, 1, CASE); v = to_w(verts(q)); set_verts(q, to_b(np.stack([fc[0] + s * .1845 + v[:, 2] - .0011, v[:, 1], v[:, 0]], 1)))
for s in (-1, 1): [G_.append(screw(fc[0] + s * .148, fc[1] + t * .148, fc[2] + .019, s=1.2)) for t in (-1, 1)]
for o in [o for o in bpy.context.scene.objects if o.name.startswith('hs')]:
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    G_.append(o)
stain = None
# 水表：地上一段管子、錶、開關
wx, wy, wz = -5.50, GY + .200, ZB + .055; G_ += [tube('wp', spline([(wx - .20, GY + .01, wz), (wx - .20, wy - .05, wz), (wx - .185, wy, wz), (wx - .06, wy, wz)], 18), .0125, 10, GAL), tube('wp', spline([(wx + .06, wy, wz), (wx + .185, wy, wz), (wx + .20, wy + .06, wz), (wx + .20, 1.62, wz), (wx + .20, 1.70, wz - .02), (wx + .20, 1.72, ZB)], 26), .0125, 10, GAL), lathe('wm', [(0, -.046), (.030, -.046), (.046, -.030), (.048, .002), (.050, .006), (.050, .020), (.046, .024), (.036, .025), (.035, .020), (0, .020)], (wx, wy + .012, wz), 26, BRS, 'y'), lathe('wg', [(0, .0205), (.0345, .0205)][::-1], (wx, wy + .0125, wz), 22, GLS, 'y'), lathe('wv', [(.017, -.020), (.019, -.016), (.019, .016), (.017, .020)], (wx - .110, wy, wz), 8, BRS, 'x'), lathe('wv', [(0, .054), (.010, .054), (.012, .050), (.008, .046), (.007, .016)][::-1], (wx - .110, wy, wz), 12, BRS, 'y'), rod('wh', (wx - .110 - .032, wy + .050, wz), (wx - .110 + .032, wy + .050, wz), .0048, REDP, 7)]
for s in (-1, 1): G_.append(lathe('un', [(.0130, -.014), (.0200, -.012), (.0200, .012), (.0130, .014)], (wx + s * .064, wy, wz), 6, BRS, 'x'))
for y in (-.55, .20, .95): G_ += [tube('strap', np.array([(wx + .20 - .028, y, ZB + .002), (wx + .20 - .016, y, ZB + .020)] + [(wx + .20 + math.cos(q) * .0145, y, wz + math.sin(q) * .0145) for q in np.linspace(math.pi, 0, 7)] + [(wx + .20 + .016, y, ZB + .020), (wx + .20 + .028, y, ZB + .002)]), .0022, 5, GAL), screw(wx + .175, y, ZB + .004), screw(wx + .225, y, ZB + .004)]
# ---------- 瓦斯桶（腳底中心是 0）
def cyl(M, L, hooked):
    L += [lathe('foot', [(.106, .062), (.112, .056), (.113, .006), (.116, 0), (.1215, .001), (.1235, .008), (.1200, .060), (.1190, .070)], (0, 0, 0), 40, M, 'y'), lathe('tank', [(0, .030), (.060, .036), (.105, .056), (.134, .088), (.1485, .130), (.1500, .150), (.1500, .287), (.1518, .289), (.1518, .295), (.1500, .297), (.1500, .432), (.1485, .455), (.134, .497), (.105, .528), (.060, .548), (.030, .554), (0, .555)], (0, 0, 0), 44, M, 'y')]
    def gd(u, v): t = math.radians(-128) + u * math.radians(256); r = .0905 - .006 * v; return np.sin(t) * -r, .536 + .144 * v + .0 * u, np.cos(t) * -r
    g = grid('guard', 44, 6, gd, M); mod(g, 'SOLIDIFY', thickness=.0034, offset=0); apply(g)
    for sx in (-1, 1): cut(g, box('hh', (min(sx * .05, sx * .12), .618, -.050), (max(sx * .05, sx * .12), .652, .034), .012, 3, M))
    cut(g, box('hb', (-.034, .600, -.13), (.034, .640, -.05), .010, 3, M)); L.append(g); t = np.radians(np.linspace(-128, 128, 34)); L.append(tube('gr', np.stack([-np.sin(t) * .0845, np.full(34, .681), -np.cos(t) * .0845], 1), .0052, 7, M))
    for q in (-128, -50, 50, 128): t_ = math.radians(q); L.append(blob('weld', (-math.sin(t_) * .0900, .540, -math.cos(t_) * .0900), (.010, .005, .010), 7, M))
    L += [lathe('neck', [(.0240, .546), (.0230, .560), (.0170, .566), (.0165, .572)], (0, 0, 0), 18, M, 'y'), lathe('vb', [(.0150, .568), (.0150, .580), (.0125, .584), (.0125, .612), (.0140, .616), (.0140, .630), (.0085, .636), (.0085, .648)], (0, 0, 0), 14, BRS, 'y'), lathe('vo', [(.0105, 0), (.0110, .012), (.0128, .014), (.0128, .030), (.0100, .032), (.0070, .032), (.0070, .026), (0, .026)], (0, .600, .010), 14, BRS, 'z'), lathe('vr', [(.0075, 0), (.0080, .012), (.0060, .016), (0, .016)], (0, .598, -.010), 10, BRS, (0, 0, -1))]
    n = 64; t = np.linspace(0, 2 * math.pi, n, endpoint=False); r = .0245 + .0024 * np.cos(t * 8); L += [poly('wheel', [tuple(p) for p in np.stack([np.cos(t) * r, np.sin(t) * r], 1)][::2], .0140, -.007, .0024, 1, REDP if hooked else BLK), ]; q = L[-1]; v = to_w(verts(q)); set_verts(q, to_b(np.stack([v[:, 0], v[:, 2] + .656, -v[:, 1]], 1)))
    with bm(q) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    L.append(screw(0, .663, 0, 'y'))
    if hooked:
        L += [lathe('nut', [(.0150, -.006), (.0165, -.004), (.0165, .010), (.0150, .012)], (0, .600, .040), 6, BRS, 'z'), lathe('reg', [(0, -.014), (.022, -.014), (.030, -.008), (.0335, -.004), (.0340, .003), (.0300, .006), (.0240, .012), (.0100, .015), (0, .015)], (0, .604, .072), 26, ST, (0, 1, .15)), lathe('regc', [(.0100, .014), (.0105, .022), (.0085, .025), (0, .025)], (0, .604, .072), 14, BLK, (0, 1, .15)), lathe('barb', [(.0070, 0), (.0070, .014), (.0088, .016), (.0068, .020), (.0086, .022), (.0066, .028), (0, .028)], (-.028, .600, .082), 10, BRS, (-1, -.05, .35))]
        L.append(tube('hose', spline([(-.045, .599, .088), (-.085, .585, .102), (-.135, .500, .085), (-.170, .360, .020), (-.178, .300, -.080), (-.165, .360, -.170), (-.150, .520, -.212), (-.146, .700, -.218), (-.146, .820, -.219), (-.146, .840, -.235)], 60), .0072, 8, HOSE)); L.append(ring('clip', (-.056, .5965, .0925), .0082, .0018, (-1, -.15, .35), 14, 5, ST))
        for yy in (.62, .76): L.append(tube('hc', np.array([(-.166, yy, -.222), (-.158, yy, -.214), (-.152, yy, -.208), (-.140, yy, -.208), (-.134, yy, -.214), (-.126, yy, -.222)]), .0020, 5, ST))
    else: L.append(lathe('cap', [(.0150, 0), (.0155, .018), (.0130, .022), (0, .0225)], (0, .600, .022), 16, REDP, 'z')); L.append(tube('capc', spline([(0, .606, .040), (.012, .590, .050), (.016, .566, .036), (.010, .575, .018)], 14), .0010, 4, REDP))
GA, GB = [], []; cyl(GASA, GA, True); cyl(GASB, GB, False)
if __name__ == '__main__':
    import collections
    for n, L in (('main', MAIN), ('gap', G_), ('gasA', GA), ('gasB', GB)): c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in L]; log(n, sum(c_.values()), c_.most_common(9))
    if sys.argv[1] == 'look':
        w_ = sys.argv[3]; keep = {'a': (MAIN, (-7.45, .52, ZB), [(.3, .1, 1)], 1.75), 'b': (G_, (-3.02, -.1, ZB), [(.3, .1, 1)], 2.2), 'c': (GA, (0, .36, 0), [(-.5, .55, 1)], 1.05), 'd': (GB, (0, .36, 0), [(.6, .6, 1)], 1.05), 'e': (G_, (-1.24, GY + .06, -7.62), [(.5, .8, 1)], .62), 'f': (G_, (-5.10, .1, ZB), [(.35, .1, 1)], 2.6), 'g': (G_, (-.65, .58, ZW), [(.35, .1, -1)], 1.5)}
        for i, k in enumerate(w_):
            L, at, dr, d = keep[k]; hid = [o for o in MAIN + G_ + GA + GB if o not in L]; shot(D + sys.argv[2] + str(i), at, dr, d, size=520, spp=10, hide=hid)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; W_ = Image.new('RGB', (520 * len(im), 520)); [W_.paste(q, (520 * i, 0)) for i, q in enumerate(im)]; W_.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'bake':
        which = sys.argv[4]
        if which == 'gap':
            [o.hide_set(False) for o in G_]; drop(*(GA + GB))
            for o in G_ + MAIN:
                n_ = o.name.split('.')[0]
                if n_ in ('hood_', 'guide', 'wf', 'rubs', 'mesh_', 'fanw', 'wp', 'glass'): dense(.42, o)
                elif n_ in ('leaf', 'bar', 'sf', 'sill', 'lip'): dense(.62, o)
                elif n_ in ('paper', 'kb', 'ro', 'lockb', 'wm', 'fb'): dense(1.3, o)
            fl = [grid('floor', 2, 2, lambda u, v: (-9 + u * 18, GY + 0 * u, ZB - .1 + 6.2 * v), None), grid('wall', 2, 2, lambda u, v: (-9 + u * 18, GY + 4 * v, ZB - .09 + 0 * u), None), grid('wall2', 2, 2, lambda u, v: (-9 + u * 18, GY + 4 * v, ZW + .09 + 0 * u), None, flip=True)]
            J, A, B = prop('gap', G_, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('win', MAIN)], floor=fl, q=74, nq=76, margin=.0018); export('gap', [dict(o=J[0], name='gap')]); export('win', [dict(o=J[1], tex='gap', name='win')])
        else:
            drop(*(G_ + MAIN)); [tl(o, (1.2, 0, 0)) for o in GB]
            for o in GA + GB:
                n_ = o.name.split('.')[0]
                if n_ in ('hose',): dense(.6, o)
                elif n_ in ('wheel', 'vb', 'vo', 'reg', 'cap'): dense(1.5, o)
            fl = [grid('floor', 2, 2, lambda u, v: (-3 + u * 6, 0 * u, -3 + 6 * v), None, flip=True)]
            J, A, B = prop('gas', GA, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('gasB', GB)], floor=fl, q=76, nq=78, margin=.003); tl(J[1], (-1.2, 0, 0)); export('gas', [dict(o=J[0], name='gasA'), dict(o=J[1], name='gasB')])
