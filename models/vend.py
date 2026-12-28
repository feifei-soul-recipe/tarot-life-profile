"""販賣機、紅色塑膠椅、玻璃罐。座標就是巷子的座標"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
from mathutils.bvhtree import BVHTree
GY, ZB = -1.02, -7.9; X0, X1, VZ = 1.36, 2.36, ZB + .76; CX = (X0 + X1) / 2; D = HERE + '/'
reset()
RED = painted('red', '#8e2a20', '#7d766e', rough=.30, r=.004, wear=.9, peel=.5); CREAM = painted('cream', '#a9aca2', '#77756e', rough=.42, r=.004, wear=.9, peel=.9); ALU = steel('alu', '#c3c6c5', .30, 'n'); ST = steel('steel', '#a4a8a8', .26, 'n'); TRAY = steel('tray', '#83888a', .40, 'x', dirt=1.6)
BLK = plastic('blk', '#191b1d', .32, r=.002); FLAP = plastic('flap', '#26292c', .22, r=.002, grain=.2, scuff=1.6); RUB = rubber('rub'); GLS = plastic('gls', '#0b0d0f', .08, r=.001, grain=0, scuff=.4); GRN = glow('grn', '#3fae5c'); SCR = glow('scr', '#c8402c')
P = []; add = lambda *o: P.extend(o)
def plate(name, cx, cy, w, h, z0, th, m, r=.006, e=.0012, holes=(), seg=1): return poly(name, rrect(w, h, r, 5, (cx, cy)), th, z0, e, seg, m, holes=holes)
def hole(cx, cy, w, h, r=.004): return rrect(w, h, r, 4, (cx, cy))[::-1]
def screw(x, y, z, ax='z', s=1.0, m=None): return lathe('screw', [(0, .0020 * s), (.0036 * s, .0019 * s), (.0050 * s, .0010 * s), (.0053 * s, 0)][::-1], (x, y, z), 12, m or ST, ax)
# ---- 箱子：側面壓出來的框、鉚釘、散熱孔
add(box('cab', (X0 + .004, -.955, ZB + .02), (X1 - .004, .925, VZ - .060), .010, 2, CREAM), box('top', (X0 - .002, .915, ZB + .018), (X1 + .002, .934, VZ - .052), .004, 1, CREAM), box('gask', (X0 + .012, -.94, VZ - .062), (X1 - .012, .915, VZ - .048), 0, 1, RUB))
for q in P:
    if q.name.split('.')[0] in ('cab', 'gask'): cut(q, box('h', (X0 + .060, -.275, VZ - .185), (X1 - .060, .815, VZ), 0, 1, CREAM), box('h', (X0 + .150, -.856, VZ - .262), (X1 - .150, -.585, VZ), 0, 1, CREAM), box('h', (1.915, -.51, VZ - .10), (2.0, -.43, VZ), 0, 1, CREAM), box('h', (2.02, -.52, VZ - .10), (2.28, -.33, VZ), 0, 1, CREAM))
zc, zw = (ZB + .02 + VZ - .06) / 2, .58
for s, x in ((-1, X0 + .004), (1, X1 - .004)):
    for cy, h in ((.44, .80), (-.44, .84)):
        fr = poly('press', rrect(zw, h, .030, 5, (zc, cy)), .0040, 0, .0018, 1, CREAM, holes=[rrect(zw - .024, h - .024, .022, 5, (zc, cy))[::-1]]); v = to_w(verts(fr)); set_verts(fr, to_b(np.stack([x + s * v[:, 2], v[:, 1], v[:, 0]], 1)))
        with bm(fr) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
        add(fr)
    for k in range(7): y = -.70 + k * .026; add(box('vent', (min(x, x + s * .006), y, zc - .16), (max(x, x + s * .006), y + .010, zc + .16), .0025, 1, CREAM))
    for y in (-.90, -.45, .0, .45, .88):
        for z in (ZB + .05, VZ - .085): add(lathe('rivet', [(.0058, 0), (.0050, .0018), (0, .0026)], (x, y, z), 10, ST, (s, 0, 0)))
# ---- 門：一整片紅色的，挖出櫥窗、投錢的地方、出貨口
a, b_, c, d = X0 + .07, X1 - .07, -.26, .80; door = poly('door', rrect(X1 - X0, .925 + .955, .016, 6, (CX, -.015)), .048, VZ - .048, .0070, 3, RED, holes=[hole((a + b_) / 2, (c + d) / 2, b_ - a, d - c, .012), hole(CX, -.7195, .664, .247, .010), hole(2.150, -.425, .268, .196, .008)]); add(door)
bz = poly('bezel', rrect(b_ - a + .042, d - c + .042, .018, 6, ((a + b_) / 2, (c + d) / 2)), .012, VZ - .004, .0035, 2, ALU, holes=[hole((a + b_) / 2, (c + d) / 2, b_ - a - .006, d - c - .006, .008)]); add(bz)
for x in (a - .013, b_ + .013):
    for y in (c + .10, (c + d) / 2, d - .10): add(screw(x, y, VZ + .0078, s=.8))
# 投錢的那一塊
pc = (2.150, -.425); pn = plate('panel', *pc, .276, .204, VZ - .006, .010, ALU, .010, .0022, holes=[hole(2.075, -.392, .070, .052, .005), hole(2.086, -.478, .094, .036, .004)], seg=2); add(pn, plate('bill', 2.075, -.392, .078, .060, VZ - .0185, .018, BLK, .006, .001), plate('billin', 2.075, -.396, .056, .0055, VZ - .0010, .0012, GLS, .001, .0002), plate('billled', 2.075, -.378, .040, .0045, VZ - .0010, .0014, GRN, .001, .0003), plate('led', 2.086, -.478, .100, .042, VZ - .016, .010, GLS, .003, .0006))
for k in range(2):      # 小小的紅色數字：0 0
    x = 2.074 + k * .022
    for q in ((x, -.4665, .0090, .0020), (x, -.4895, .0090, .0020)): add(plate('seg', *q, VZ - .0062, .0010, SCR, .0004, 0))
    for sx in (-1, 1):
        for yy in (-.4722, -.4838): add(plate('seg', x + sx * .0055, yy, .0020, .0088, VZ - .0062, .0010, SCR, .0004, 0))
cs = plate('coin', 2.222, -.378, .062, .070, VZ + .003, .010, ST, .012, .0030, seg=2); cut(cs, poly('h', rrect(.0046, .034, .0018, 3, (2.222, -.374)), .03, VZ + .004)); add(cs, plate('coinin', 2.222, -.374, .014, .044, VZ + .0035, .0015, GLS, .002, 0)); add(lathe('lv0', [(0, .010), (.013, .010), (.0165, .006), (.0170, 0)][::-1], (2.222, -.462, VZ + .003), 22, ST, 'z'), box('lv', (2.2165, -.496, VZ + .010), (2.2275, -.458, VZ + .018), .0030, 2, ST))
for x in (2.026, 2.274):
    for y in (-.515, -.335): add(screw(x, y, VZ + .0035, s=.9))
# 找零的小碗、鎖、把手
cr = plate('ret', 1.955, -.470, .074, .074, VZ - .001, .010, ST, .010, .0030, seg=2); cut(cr, poly('h', rrect(.056, .054, .006, 4, (1.955, -.470)), .05, VZ - .02)); cut(door, poly('h', rrect(.060, .058, .006, 4, (1.955, -.470)), .06, VZ - .055)); add(cr, grid('bowl', 10, 8, lambda u, v: (1.955 + (u - .5) * .060, -.499 + .060 * v, VZ - .044 + .046 * (1 - np.sin(np.clip(v * 1.2, 0, 1) * np.pi / 2)) ** 1.4), TRAY))
add(lathe('lk0', [(0, .004), (.020, .004), (.0235, .0015), (.0240, 0)][::-1], (1.455, -.425, VZ), 26, ST, 'z'), lathe('lk1', [(0, .016), (.0092, .016), (.0108, .0135), (.0112, .003)][::-1], (1.455, -.425, VZ), 20, ST, 'z'), box('lkh', (1.4538, -.4310, VZ + .0155), (1.4562, -.4190, VZ + .0166), 0, 1, BLK))
hd = poly('hdl', rrect(.030, .150, .010, 5, (1.560, -.425)), .004, VZ - .0005, .0015, 1, ST); add(hd, tube('grip', spline([(1.560, -.370, VZ + .002), (1.560, -.374, VZ + .020), (1.560, -.392, VZ + .028), (1.560, -.458, VZ + .028), (1.560, -.476, VZ + .020), (1.560, -.480, VZ + .002)], 18), .0066, 10, ST))
# ---- 出貨口：黑色的框、往裡斜的底、會掀的門
add(poly('chute', rrect(.688, .272, .014, 5, (CX, -.7195)), .012, VZ - .003, .0035, 2, BLK, holes=[hole(CX, -.7195, .656, .238, .007)]))
y0, y1, z0 = -.840, -.598, VZ - .245
add(box('cfl', (X0 + .166, y0 - .012, z0), (X1 - .166, y0, VZ - .004), .002, 1, TRAY), box('cbk', (X0 + .166, y0, z0 - .010), (X1 - .166, y1 + .02, z0), 0, 1, TRAY), box('cl', (X0 + .160, y0, z0), (X0 + .168, y1 + .01, VZ - .006), 0, 1, TRAY), box('cr', (X1 - .168, y0, z0), (X1 - .160, y1 + .01, VZ - .006), 0, 1, TRAY), box('ctp', (X0 + .166, y1, z0), (X1 - .166, y1 + .008, VZ - .012), 0, 1, BLK))
for k in range(9): x = X0 + .20 + k * .075; add(box('ridge', (x, y0, z0 + .01), (x + .006, y0 + .004, VZ - .02), .0015, 1, TRAY))
# ---- 踢腳：百葉、四隻腳
add(box('kick', (X0 + .05, -.950, VZ - .008), (X1 - .05, -.868, VZ + .002), .003, 1, BLK))
for k in range(5): y = -.941 + k * .0145; add(box('slat', (X0 + .065, y, VZ - .002), (X1 - .065, y + .0085, VZ + .008), .0025, 1, BLK))
for x in (X0 + .07, X1 - .07):
    for z in (ZB + .09, VZ - .10): add(lathe('foot', [(.034, 0), (.036, .004), (.036, .012), (.014, .016), (.012, .070)], (x, GY, z), 18, ST, 'y'))
# 掀板（自己的座標：上面的軸是 0）
w2 = (X1 - X0) / 2 - .174; F = [box('flap', (-w2, -.232, -.0035), (w2, -.004, .0035), .0028, 2, FLAP), box('grip', (-w2 + .05, -.222, .002), (w2 - .05, -.208, .0115), .0035, 2, FLAP), tube('axle', [(-w2 - .004, 0, 0), (w2 + .004, 0, 0)], .0048, 8, ST)]
for sx in (-1, 1): F.append(box('rib', (sx * (w2 - .012) - .004, -.215, .002), (sx * (w2 - .012) + .004, -.016, .0065), .002, 1, FLAP))
F.append(box('mid', (-w2 + .05, -.125, .002), (w2 - .05, -.119, .0052), .0012, 1, FLAP))
# ---- 紅色塑膠椅：上面有一圈一圈的紋、中間一個洞、四隻腳往外開
PR = plastic('pred', '#b02a1c', .30, r=.0026, grain=.7, scuff=1.6, dirt=1.4); sx, sz = 2.90, -7.46; T = GY + .462; S_ = []
prof = [(.013, -.010), (.0135, -.002), (.016, .0005), (.050, .0005), (.052, -.0020), (.056, -.0020), (.058, .0005), (.092, .0005), (.094, -.0020), (.098, -.0020), (.100, .0005), (.128, 0), (.140, -.003), (.1475, -.010), (.1510, -.022), (.1535, -.052), (.1565, -.056), (.1570, -.064), (.1540, -.066), (.1500, -.056), (.1440, -.022), (.128, -.008), (.013, -.010)]
st_ = lathe('seat', prof, (sx, T, sz), 40, PR, 'y'); S_.append(st_)
with bm(st_) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
if to_w(normals(st_))[np.argmax(to_w(verts(st_))[:, 1])][1] < 0:
    with bm(st_) as b: bmesh.ops.reverse_faces(b, faces=b.faces)
for i in range(4):
    a_ = math.pi / 4 + i * math.pi / 2; ca, sa = math.cos(a_), math.sin(a_); n = 9; V, Q = [], []
    for j in range(n):
        t = j / (n - 1); y = T - .040 - (.422 - .001) * t; rr = .128 + .052 * t; w = .050 - .016 * t; dp = .026 - .008 * t; flare = 1 + .10 * max(0, t - .93) / .07
        sec = [(-w / 2, .0), (-w / 2 * .92, dp * .75), (-w / 2 * .55, dp), (w / 2 * .55, dp), (w / 2 * .92, dp * .75), (w / 2, .0), (w / 2 - .0036, .0), (w / 2 * .5, dp - .0036), (-w / 2 * .5, dp - .0036), (-w / 2 + .0036, .0)]
        for u, q in sec: q = (rr + (q - dp)) * 1.0; u *= flare; V.append((sx + ca * q - sa * u, y, sz + sa * q + ca * u))
    k = 10
    for j in range(n - 1):
        for i_ in range(k): Q.append((j * k + i_, j * k + (i_ + 1) % k, (j + 1) * k + (i_ + 1) % k, (j + 1) * k + i_))
    Q.append(tuple(range((n - 1) * k, n * k))); lg = mesh('leg', V, Q, PR, True, True)
    with bm(lg) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    mod(lg, 'BEVEL', width=.0022, segments=1, limit_method='ANGLE', angle_limit=math.radians(40)); apply(lg); S_.append(lg); S_.append(lathe('shoe', [(.020, 0), (.0215, .003), (.020, .010), (0, .010)], (sx + ca * .172, GY, sz + sa * .172), 14, PR, 'y'))
rg = [];
for i in range(4):
    a0, a1 = math.pi / 4 + i * math.pi / 2, math.pi / 4 + (i + 1) * math.pi / 2; r_ = .158; p, q = np.array([sx + math.cos(a0) * r_, GY + .190, sz + math.sin(a0) * r_]), np.array([sx + math.cos(a1) * r_, GY + .190, sz + math.sin(a1) * r_]); S_.append(tube('bar', [p * (1 - t) + q * t for t in (.06, .35, .65, .94)], .0085, 8, PR))
# ---- 玻璃罐：瓶身是另外畫的玻璃；裡面的蜂蜜、鐵蓋
JX, JY, JZ = sx - .045, T, sz; _h = Mat('honey'); _q = (_h.w()[1] - (GY + .462)).step(.0, .075); _h.done(col=_h.mix(_q, '#f2b24a', '#b8690f'), rough=.14); HON = _h.m; LID = painted('lid', '#8a6a3c', '#8d8f8c', rough=.34, r=.0012, wear=1.2)
hn = lathe('honey', [(0, .004), (.043, .004), (.0462, .008), (.0465, .066), (.0455, .0705), (.0440, .0695), (0, .0692)], (JX, JY, JZ), 28, HON, 'y'); S_.append(hn)
GP = [(0, .0025), (.044, .0025), (.0490, .0060), (.0500, .0120), (.0500, .0760), (.0480, .0850), (.0410, .0930), (.0385, .0960), (.0385, .1090), (.0372, .1095), (.0365, .1080), (.0365, .0965), (.0392, .0920), (.0462, .0835), (.0480, .0760), (.0480, .0100), (.0440, .0060), (0, .0055)]
glass = lathe('jar', GP, (JX, JY, JZ), 32, None, 'y')
k = 40; LD = lathe('lidc', [(.0398, .0000), (.0412, .0004), (.0414, .0030), (.0408, .0034), (.0410, .0128), (.0396, .0152), (.0370, .0160), (.0355, .0150), (0, .0150)], (0, 0, 0), k, LID, 'y'); v = to_w(verts(LD)); r_ = np.hypot(v[:, 0], v[:, 2]); an = np.arctan2(v[:, 2], v[:, 0]); on = (v[:, 1] > .003) & (v[:, 1] < .0140) & (r_ > .039); f = 1 + .016 * np.cos(an * 20) * on; v[:, 0] *= f; v[:, 2] *= f; set_verts(LD, to_b(v)); LDP = [LD]
# ---- 櫥窗裡面：白色的亮板、兩層架子、十罐飲料。顏色和字畫在網頁上，這裡只算每一點有多亮
PX = (b_ - a) / 900; U = lambda px: px / 900; Vv = lambda py: 1 - py / 1100; YY = lambda py: d - py * (d - c) / 1100; XX = lambda px: a + px * PX; LIT = []
def lit(o, f):
    """f(世界座標的點, 面的法線) → 畫布上的位置（像素）"""
    m = o.data; v = to_w(verts(o)); l = m.uv_layers.new(name='uv') if not m.uv_layers else m.uv_layers.active; vi = np.empty(len(m.loops), 'i4'); m.loops.foreach_get('vertex_index', vi); q = f(v)[vi]; l.data.foreach_set('uv', np.stack([q[:, 0] / 900, 1 - q[:, 1] / 1100], 1).astype('f4').ravel()); LIT.append(o); return o
def glowing(g, o): set_attr(o, 'glow', np.full(len(o.data.vertices), g)); return o
flat = lambda px, py: (lambda v: np.tile([[px, py]], (len(v), 1)).astype(float)); front = lambda v: np.stack([(v[:, 0] - a) / PX, (d - v[:, 1]) / (d - c) * 1100], 1); WH = flat(25, 177); GR = flat(25, 197)
Z1, Z0 = VZ - .020, VZ - .165
lit(grid('back', 14, 14, lambda u, v: (a + (b_ - a) * u, c + (YY(150) - c) * v, Z0 + 0 * u), None), WH)
for x, k_ in ((a + .0025, 1), (b_ - .0025, -1)): lit(grid('sd', 5, 16, lambda u, v: (x + 0 * u, c + (YY(150) - c) * v, Z0 + (Z1 - Z0) * (1 - u if k_ > 0 else u)), None), WH)
glowing(1.0, lit(grid('hd', 12, 3, lambda u, v: (a + (b_ - a) * u, YY(150) + (d - YY(150)) * v, Z1 + 0 * u), None), front)); lit(grid('hu', 12, 4, lambda u, v: (a + (b_ - a) * u, YY(150) + 0 * u, Z1 + (Z0 - Z1) * v), None), WH); glowing(.75, lit(grid('ft', 12, 3, lambda u, v: (a + (b_ - a) * u, c + (YY(985) - c) * v, Z1 + 0 * u), None), front))
for py in (506, 904):       # 層板、前面的價格條
    y = YY(py); lit(grid('sh', 16, 5, lambda u, v: (a + (b_ - a) * u, y + 0 * u, Z1 + (Z0 - Z1) * v), None), WH); glowing(.62, lit(grid('pr', 10, 3, lambda u, v: (a + (b_ - a) * u, YY(py + 76) + (y - YY(py + 76)) * v, Z1 + .002 * np.sin(v * np.pi)), None), front)); lit(grid('su', 12, 4, lambda u, v: (a + (b_ - a) * u, YY(py + 76) + 0 * u, Z0 + (Z1 - Z0) * v), None), WH)
Rn, SG = .0465, 20
for row, (py, h) in enumerate(((506, .262), (904, .240))):
    for i in range(5):
        cx, y = 110 + i * 170, YY(py) + .0005; x = XX(cx); zc_ = (Z0 + Z1) / 2 - .006
        body = lathe('can', [(.0400, .004), (.0430, .0020), (.0465, .0080), (.0465, .09), (.0465, .17), (.0465, h - .024), (.0452, h - .016), (.0408, h - .007)], (x, y, zc_), SG, None, 'y')
        top, bot = (210, 480) if row == 0 else (628, 878)
        def lab(v, x=x, y=y, zc_=zc_, h=h, cx=cx, top=top, bot=bot): an = np.arctan2(v[:, 0] - x, v[:, 2] - zc_); s = np.clip(an / 1.9, -1, 1); return np.stack([cx + 56 * s, bot - (np.clip((v[:, 1] - y - .008) / (h - .032), 0, 1)) * (bot - top - 4) - 2], 1)
        lit(body, lab); lit(lathe('rim', [(.0408, h - .007), (.0420, h - .005), (.0424, h - .001), (.0412, h), (.0400, h - .0015), (.0392, h - .006), (0, h - .006)], (x, y, zc_), SG, None, 'y'), GR); lit(lathe('btm', [(.0380, .0045), (.0385, .0008), (.0405, .0005), (.0432, .0026)], (x, y, zc_), SG, None, 'y'), GR)
        bt = lathe('btn', [(.0120, 0), (.0120, .0036), (.0108, .0052), (0, .0056)], (x + .052, YY(py + 27), Z1), 16, None, 'z'); glowing(1.5 if (row, i) != (1, 2) else .3, lit(bt, flat(25, 595 if (row, i) != (1, 2) else 615))); lit(ring('cup', (x + .052, YY(py + 27), Z1 + .0006), .0130, .0014, seg=18, k=6), GR)
def light():
    """每一點看出去：看到亮的背板、上面的燈管、外面的黑，各有多亮"""
    [set_attr(q_, 'glow', np.zeros(len(q_.data.vertices))) for q_ in LIT if attr(q_, 'glow') is None]; o = join(LIT, 'lit'); G_ = np.asarray(attr(o, 'glow')).reshape(-1); v = to_w(verts(o)); n = to_w(normals(o)); m = o.data; tr = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(q.vertices) for q in m.polygons]); rg_ = np.random.default_rng(5); N = 48; r1, r2 = (np.arange(N) + .5) / N, (np.arange(N) * .618034) % 1; loc = np.stack([np.sqrt(r1) * np.cos(6.28318 * r2), np.sqrt(r1) * np.sin(6.28318 * r2), np.sqrt(1 - r1)], 1); E = np.zeros(len(v))
    for i in range(len(v)):
        z = n[i]; x = np.cross(z, [.31, .82, .47]); x /= np.linalg.norm(x); y = np.cross(z, x); p = v[i] + z * .0012; e = 0
        for dx, dy, dz in loc:
            q = x * dx + y * dy + z * dz; h = tr.ray_cast(tuple(p), tuple(q), 1.6)
            if h[0] is None: e += .10; continue
            hz = h[0][2]; e += 1.25 if hz < Z0 + .003 else (.62 if h[0][1] < YY(150) - .004 else 2.4)
        E[i] = e / N
        for ytop in (YY(150) - .010, YY(582) - .008):            # 每一格上面藏著一支燈管，照罐子的正面
            if p[1] > ytop: continue
            for lx in np.linspace(a + .06, b_ - .06, 7):
                L_ = np.array([lx, ytop, Z1 - .012]) - p; d2 = L_ @ L_; L_ /= math.sqrt(d2); k_ = z @ L_
                if k_ > 0 and tr.ray_cast(tuple(p), tuple(L_), math.sqrt(d2) - .004)[0] is None: E[i] += k_ * .0145 / (d2 + .006)
            break
    return o, np.maximum(E, G_), v
for q in P:
    n_ = q.name.split('.')[0]
    if n_ in ('cab', 'press', 'top', 'vent', 'rivet', 'foot', 'gask'): dense(.42, q)
    elif n_ in ('cbk', 'cfl', 'cl', 'cr', 'ctp', 'ridge', 'kick', 'slat'): dense(.6, q)
    elif n_ not in ('door', 'bezel', 'chute'): dense(1.7, q)
dense(1.3, *S_); dense(1.5, *LDP)
TOT = lambda L: sum(len(o.data.vertices) for o in L)
if __name__ == '__main__':
    log('頂點', TOT(P), TOT(F), TOT(S_), TOT(LDP), TOT(LIT), TOT([glass]))
    if sys.argv[1] == 'look':
        for q in LIT: q.data.materials.clear(); q.data.materials.append(quick('w', '#e8ecec'))
        for o in F: v = to_w(verts(o)); set_verts(o, to_b(v + np.array([CX, -.602, VZ - .014])))
        v = to_w(verts(LD)); set_verts(LD, to_b(v + np.array([JX, GY + .544 + .010, JZ]))); drop(glass)
        shot(D + sys.argv[2], (CX + .2, -.10, VZ), [(-.25, .06, 1), (.75, .15, 1)], 2.9, size=640, spp=14); shot(D + sys.argv[2] + 'b', (2.06, -.52, VZ), [(-.25, .10, 1), (.35, .35, 1)], 1.05, size=640, spp=14)
    if sys.argv[1] == 'bake':
        o, E, v = light(); n = len(v); E = E / 1.0; log('櫥窗亮度', E.min(), np.median(E), E.max()); is_front = 0; set_attr(o, 'tint', np.clip(np.stack([E * .985, E, E * 1.01], 1) / 1.5, 0, 1) ** (1 / 2.2)); set_attr(o, 'sss', np.full(n, 13 / 255)); set_attr(o, 'ao', np.ones(n)); hide = [o]; o.hide_render = True
        for q in F: set_verts(q, to_b(to_w(verts(q)) + np.array([4, 1, 0])))
        for q in LDP: set_verts(q, to_b(to_w(verts(q)) + np.array([5, 1, 0])))
        fl = [grid('floor', 2, 2, lambda u, v: (1 + u * 3, GY + 0 * u, ZB + 2 * v), None), grid('wall', 2, 2, lambda u, v: (1 + u * 3, GY + 3 * v, ZB + 0 * u), None)]; glass.hide_render = True
        J, A, B = prop('vend', P + S_, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('flap', F), ('lid', LDP)], floor=fl, q=74, nq=76, margin=.0022); [set_verts(j, to_b(to_w(verts(j)) - np.array(t))) for j, t in ((J[1], (4, 1, 0)), (J[2], (5, 1, 0)))]
        set_attr(glass, 'tint', np.full((len(glass.data.vertices), 3), .5)); set_attr(glass, 'ao', np.ones(len(glass.data.vertices)))
        export('vend', [dict(o=J[0], name='vend'), dict(o=J[1], name='flap'), dict(o=J[2], name='lid'), dict(o=o, tex='none', name='vendlit'), dict(o=glass, tex='none', name='jarglass', kind='glass')])
