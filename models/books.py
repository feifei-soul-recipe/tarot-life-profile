"""使用手冊的那間書店。
   shopf：門面（玫瑰木、櫥窗、門、洗石子台階、條紋布篷、燈箱的鐵盒）→ 用巷子的光來照。
   shopr：裡面（書架、一本一本的書、22 罐材料、桌布、疊著的書、燈罩）→ 燈光、影子、反彈的光都先算好，烘進貼圖。
   翻開的手冊和招牌上的字是另外畫的，所以這裡沒有字。座標就是巷子的座標"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
import bpy, kit2
kit2_out = lambda: kit2.OUT
GY, ZW = -1.02, -1.905; D = HERE + '/'; rng = np.random.default_rng(221); reset(); U = rng.uniform
W0, W1, WY0, WY1 = -5.62, -3.98, -.30, 1.14; D0, D1, DY1 = -6.90, -6.02, 1.14
F, R = [], []; fa = lambda *o: F.extend(o); ra = lambda *o: R.extend(o)
def bx(name, a, b, r, s, m): return box(name, tuple(min(p, q) for p, q in zip(a, b)), tuple(max(p, q) for p, q in zip(a, b)), r, s, m)
def rod(name, a, b, r, m, k=8): return tube(name, [tuple(a), tuple(b)], r, k, m)
# ==================== 門面 ====================
RX = wood('rx', '#6d4334', '#2f1a13', 'x', .52, r=.0032, paint='#a5776a'); RY = wood('ry', '#6d4334', '#2f1a13', 'y', .52, r=.0032, paint='#a5776a'); BR = steel('br', '#b48a44', .26, 'n', dirt=1.5); IR = painted('ir', '#3a3836', '#7a4a30', rough=.52, r=.0016, wear=1.1, peel=1.0, dirt=1.2); BLK = plastic('blk', '#1a1a1b', .5, r=.001); GAL = steel('gal', '#9aa0a0', .42, 'n', dirt=1.8)
def pebble(name, y0):
    m = Mat(name); w = m.w(); g = m.voro(96); n1, n2 = m.noise(7, 5, .6), m.noise(48, 5, .6); a = m.ao(.08); e = m.edge(.005); st1 = (g * -1 + .40).step(0, .13); c0 = m.mix(n2, '#5f5a55', '#7d766c'); s1 = m.mix(m.noise(70, 2).step(.40, .60), '#9a8f80', '#4e4640'); s1 = m.mix(m.noise(83, 2).step(.54, .60), s1, '#8a5347'); c = m.mix(st1, c0, s1); c = m.mix(((1 - a) * 1.5 + (n1 - .56) * 1.2).max(0).min(1) * .75, c, '#22201b'); c = m.mix((e * 1.3 + (n2 - .5) * .8).step(.55, .95) * .4, c, '#a29a8c'); m.done(col=c, rough=m.mix(st1, .84, .46), height=st1 * .0010 + n1 * .0012, normal=m.round(.006, 6)); return m.m
PEB = pebble('peb', GY)
def canvas(name):
    m = Mat(name); w = m.w(); n1, n2 = m.noise(5, 5, .6), m.noise(40, 5); f = m.noise(1, 2, .6, p=w * (900, 900, 900)); s = m.attr('st'); a = m.ao(.05); c = m.mix(s, '#a5645b', '#e6d9bf'); c = c * (f * .3 + .85); c = m.mix((n1 * .6 + n2 * .5).step(.52, .80) * .45, c, '#5a5046'); c = m.mix(((1 - a) * 1.2).min(1) * .5, c, '#2c2420'); m.done(col=c, rough=.92, height=f * .0003 + n2 * .0004); return m.m
CAN = canvas('can'); ZF = ZW - .055
def panel(x0, x1, y0, y1, z, d=.014, m=RX):      # 凸起來的門芯板：外面一圈線板，裡面斜斜地高起來
    out = [bx('mold', (x0, y0, z - d * .9), (x1, y0 + .016, z + .003), .0045, 3, RX), bx('mold', (x0, y1 - .016, z - d * .9), (x1, y1, z + .003), .0045, 3, RX), bx('mold', (x0, y0 + .016, z - d * .9), (x0 + .016, y1 - .016, z + .003), .0045, 3, RY), bx('mold', (x1 - .016, y0 + .016, z - d * .9), (x1, y1 - .016, z + .003), .0045, 3, RY)]
    a, b, c, e = x0 + .030, x1 - .030, y0 + .030, y1 - .030; k = .022; V = [(a, c, z + .001), (b, c, z + .001), (b, e, z + .001), (a, e, z + .001), (a + k, c + k, z - d), (b - k, c + k, z - d), (b - k, e - k, z - d), (a + k, e - k, z - d)]; return out + [mesh('raise', np.array(V), [(4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m, False, True)]
fa(bx('base', (W0 - .002, GY + .012, ZF), (W1 + .110, WY0 - .020, ZW + .020), .003, 2, RX)); fa(bx('skirt', (W0 + .001, GY, ZF - .020), (W1 + .118, GY + .105, ZF + .004), .006, 3, RX))
for i in range(3): a, b = W0 + (W1 - W0) * i / 3 + .045, W0 + (W1 - W0) * (i + 1) / 3 - .045; F += panel(a, b, GY + .150, WY0 - .075, ZF)
for x0, x1 in ((D0 - .110, D0), (D1, W0), (W1, W1 + .110)):
    fa(bx('pil', (x0, GY + .10, ZF - .012), (x1, WY1 + .001, ZW + .040), .004, 3, RY)); fa(bx('plinth', (x0 - .010, GY, ZF - .034), (x1 + .010, GY + .150, ZW + .010), .006, 3, RX)); fa(bx('capt', (x0 - .008, WY1 - .060, ZF - .024), (x1 + .008, WY1 - .034, ZF), .005, 3, RX))
    if x1 - x0 < .2:
        for k in (-1, 0, 1): fa(bx('flut', ((x0 + x1) / 2 + k * .026 - .006, GY + .20, ZF - .0165), ((x0 + x1) / 2 + k * .026 + .006, WY1 - .10, ZF - .010), .0045, 3, RY))
F += panel(D1 + .060, W0 - .060, -.18, .98, ZF - .012, .012, RY) + panel(D1 + .060, W0 - .060, -.80, -.27, ZF - .012, .012, RY)
fa(bx('fas', (D0 - .130, WY1, ZF - .020), (W1 + .130, WY1 + .130, ZW + .040), .004, 3, RX)); fa(bx('corn', (D0 - .150, WY1 + .128, ZF - .062), (W1 + .150, WY1 + .154, ZW + .02), .008, 4, RX)); fa(bx('corn2', (D0 - .140, WY1 + .108, ZF - .040), (W1 + .140, WY1 + .1295, ZW + .02), .007, 4, RX)); fa(bx('corn3', (D0 - .134, WY1 + .012, ZF - .028), (W1 + .134, WY1 + .026, ZW + .02), .005, 3, RX))
fa(bx('wsill', (W0 - .030, WY0 - .036, ZF - .058), (W1 + .030, WY0 + .008, ZW + .050), .008, 4, RX)); fa(bx('wsill2', (W0 - .020, WY0 - .060, ZF - .034), (W1 + .020, WY0 - .035, ZW), .006, 3, RX))
xm = (W0 + W1) / 2
for a, b, m in (((xm - .016, WY0 + .008, ZW - .024), (xm + .016, WY1, ZW + .020), RY), ((W0, .832, ZW - .022), (xm - .016, .860, ZW + .018), RX), ((xm + .016, .832, ZW - .022), (W1, .860, ZW + .018), RX)): fa(bx('mul', a, b, .0055, 3, m))
for x0, x1 in ((W0, xm - .016), (xm + .016, W1)):
    for y0, y1 in ((WY0 + .008, .832), (.860, WY1)):
        for a, b, m in (((x0, y0, 0), (x0 + .009, y1, 0), RY), ((x1 - .009, y0, 0), (x1, y1, 0), RY), ((x0 + .009, y0, 0), (x1 - .009, y0 + .009, 0), RX), ((x0 + .009, y1 - .009, 0), (x1 - .009, y1, 0), RX)): fa(bx('bead', (a[0], a[1], ZW - .010), (b[0], b[1], ZW + .004), .0035, 2, m))
# 門：四邊的框、下面的門芯板、銅把手、投信口、踢腳的銅板
for a, b, m in (((D0 + .004, GY + .106, -1.902), (D0 + .092, DY1 - .003, -1.862), RY), ((D1 - .092, GY + .106, -1.902), (D1 - .004, DY1 - .003, -1.862), RY), ((D0 + .092, GY + .106, -1.901), (D1 - .092, GY + .240, -1.862), RX), ((D0 + .092, -.500, -1.901), (D1 - .092, -.418, -1.862), RX), ((D0 + .092, 1.052, -1.901), (D1 - .092, DY1 - .003, -1.862), RX)): fa(bx('dr', a, b, .0036, 3, m))
fa(bx('dpan', (D0 + .090, GY + .238, -1.888), (D1 - .090, -.498, -1.868), 0, 1, RY)); F += panel(D0 + .096, D1 - .096, GY + .245, -.505, -1.886, .011, RY)
for a, b, m in (((D0 + .092, -.418, 0), (D0 + .101, 1.052, 0), RY), ((D1 - .101, -.418, 0), (D1 - .092, 1.052, 0), RY), ((D0 + .101, -.418, 0), (D1 - .101, -.409, 0), RX), ((D0 + .101, 1.043, 0), (D1 - .101, 1.052, 0), RX)): fa(bx('bead', (a[0], a[1], -1.897), (b[0], b[1], -1.884), .0035, 2, m))
fa(bx('kick', (D0 + .030, GY + .122, -1.9050), (D1 - .030, GY + .222, -1.9005), .001, 1, BR)); [fa(lathe('scr', [(0, .0016), (.0030, .0012), (.0040, 0)][::-1], (x, y, -1.9050), 8, BR, (0, 0, -1))) for x in (D0 + .040, (D0 + D1) / 2, D1 - .040) for y in (GY + .131, GY + .213)]
hx = D1 - .046
for y in (-.150, .250): fa(lathe('rose', [(0, .007), (.012, .007), (.019, .004), (.021, 0)][::-1], (hx, y, -1.9015), 20, BR, (0, 0, -1)), rod('hst', (hx, y, -1.906), (hx, y, -1.944), .0068, BR, 12))
fa(tube('hbar', spline([(hx, -.205, -1.940), (hx, -.180, -1.949), (hx, -.10, -1.951), (hx, .05, -1.953), (hx, .20, -1.951), (hx, .280, -1.949), (hx, .305, -1.940)], 30), .0098, 14, BR)); fa(lathe('cyl', [(0, .005), (.010, .005), (.0140, .003), (.0145, 0)][::-1], (hx, -.300, -1.9015), 18, BR, (0, 0, -1)))
fa(bx('slot', (-6.56, -.478, -1.9055), (-6.36, -.440, -1.900), .0025, 2, BR)); fa(bx('slotf', (-6.545, -.471, -1.9085), (-6.375, -.449, -1.9045), .002, 2, BR))
for y in (-.70, .20, .92): fa(rod('hinge', (D0 + .004, y - .040, -1.9035), (D0 + .004, y + .040, -1.9035), .0058, BR, 8))
# 台階：洗石子，前緣一條磨亮的銅條
sp = bx('step', (D0 - .150, GY - .006, -2.220), (D1 + .100, GY + .100, ZW + .010), .010, 4, PEB); fa(sp); fa(bx('nose', (D0 - .140, GY + .0985, -2.196), (D1 + .090, GY + .1022, -2.176), .001, 1, BR)); fa(bx('thr', (D0 + .002, GY + .096, -1.925), (D1 - .002, GY + .112, -1.858), .004, 2, BR))
# ---- 布篷：鐵架撐著，布在兩支撐之間垂一點；前面一排扇形的邊
A0, A1, ST = D0 - .160, W1 + .160, 26; w_ = (A1 - A0) / ST; yy = lambda x, v: 1.600 - .270 * v - .024 * np.sin(np.pi * v) * (1 + .35 * np.sin((x - A0) / (A1 - A0) * np.pi * 4) ** 2); zz = lambda v: ZW - .010 - .607 * v
def strip(name, f, nu, nv, flip, th=0):
    g = grid(name, nu * ST, nv, f, CAN, flip=flip); x = to_w(verts(g))[:, 0]; k = np.floor(np.clip((x - A0) / (A1 - A0), 0, .99999) * ST).astype(int); return g
def cut_strips(name, f, nv, flip):      # 每一條布自己一塊，顏色才切得乾淨
    out = []
    for i in range(ST):
        a, b = A0 + w_ * i, A0 + w_ * (i + 1); g = grid(name, 2, nv, lambda u, v, a=a, b=b: f(a + (b - a) * u, u, v), CAN, flip=flip); set_attr(g, 'st', np.full(len(g.data.vertices), float(i % 2 == 1))); out.append(g)
    return join(out, name)
AWC = [cut_strips('awt', lambda x, u, v: (x, yy(x, v) + .0012, zz(v)), 8, True), cut_strips('awb', lambda x, u, v: (x, yy(x, v), zz(v)), 8, False)]
vl = lambda x, u, v, d=0.0: (x, 1.330 - (.108 + .040 * np.sin(u * np.pi)) * v, ZW - .619 - d - .006 * np.sin(v * 2.4) + .004 * np.sin(x * 23) * v)
def val(d, flip):
    out = []
    for i in range(ST): a, b = A0 + w_ * i, A0 + w_ * (i + 1); g = grid('val', 8, 4, lambda u, v, a=a, b=b: vl(a + (b - a) * u, u, v, d), CAN, flip=flip); set_attr(g, 'st', np.full(len(g.data.vertices), float(i % 2 == 1))); out.append(g)
    return join(out, 'val')
AWC += [val(.0012, True), val(0, False)]
fa(bx('awr', (A0 - .010, 1.585, ZW - .040), (A1 + .010, 1.625, ZW + .002), .006, 3, IR)); fa(rod('awf', (A0 - .004, 1.322, ZW - .604), (A1 + .004, 1.322, ZW - .604), .0110, IR, 10)); [fa(blob('awe', (x, 1.322, ZW - .604), (.012, .015, .015), 10, IR)) for x in (A0 - .006, A1 + .006)]
for x in (A0 + .020, (A0 + A1) / 2, A1 - .020):
    fa(rod('arm', (x, 1.572, ZW - .008), (x, 1.316, ZW - .600), .0075, IR, 8)); fa(tube('arm2', spline([(x, 1.215, ZW - .006), (x, 1.255, ZW - .180), (x, 1.306, ZW - .420), (x, 1.316, ZW - .596)], 10), .0070, 8, IR)); fa(bx('apl', (x - .020, 1.180, ZF - .024), (x + .020, 1.250, ZW), .002, 2, IR))
# ---- 燈箱：鐵皮盒子、邊框、上面兩支吊桿、電線
fa(bx('lbx', (-6.262, 1.668, ZW - .1120), (-4.538, 2.072, ZW + .002), .006, 3, IR))
for a, b in (((-6.262, 1.668), (-4.538, 1.698)), ((-6.262, 2.042), (-4.538, 2.072)), ((-6.262, 1.698), (-6.222, 2.042)), ((-4.578, 1.698), (-4.538, 2.042))): fa(bx('lfr', (a[0], a[1], ZW - .1235), (b[0], b[1], ZW - .1115), .0030, 2, IR))
for x in (-6.05, -4.75): fa(rod('lhg', (x, 2.066, ZW - .058), (x, 2.215, ZW - .004), .0060, IR, 7)); fa(bx('lpl', (x - .018, 2.190, ZW - .005), (x + .018, 2.240, ZW + .001), .001, 1, IR))
for x in np.linspace(-6.20, -4.60, 7): [fa(lathe('scr', [(0, .0016), (.0034, .0012), (.0044, 0)][::-1], (float(x), y, ZW - .1235), 7, GAL, (0, 0, -1))) for y in (1.683, 2.057)]
fa(tube('lwr', spline([(-4.545, 1.72, ZW - .050), (-4.49, 1.70, ZW - .030), (-4.47, 1.82, ZW - .012), (-4.47, 2.20, ZW - .010), (-4.43, 2.262, ZW - .010)], 20), .0045, 6, BLK))
# ==================== 裡面 ====================
X0, X1, Z0, Z1, Y1 = -7.0, -3.85, -1.86, -.25, 1.75; WNX = wood('wnx', '#6b4128', '#2c170c', 'x', .44, r=.0035, scale=.8); WNY = wood('wny', '#6b4128', '#2c170c', 'y', .44, r=.0035, scale=.8); FLR = wood('flr', '#5b3a24', '#2a170c', 'z', .40, r=.002)
def flat(name, a, b, k=10): m = Mat(name); n, n2 = m.noise(k, 5, .6), m.noise(180, 3); m.done(col=m.mix(n * .7 + n2 * .3, a, b), rough=.86, height=n2 * .0003 + n * .001); return m.m
WALL = flat('wallr', '#6a4438', '#83594a', 4); CEI = flat('cei', '#8a7664', '#a08c78', 4)
def book_mat():
    m = Mat('book'); w = m.w(); c0, v, s, pg = m.attr('bc', True), m.attr('bv'), m.attr('bs'), m.attr('bp'); f = m.noise(1, 2, .6, p=w * (520, 520, 520)); n1, n2 = m.noise(30, 4), m.noise(9, 3); a = m.ao(.02); e = m.edge(.0022)
    bd = lambda c, h: ((v - c).abs() * -1 + h).step(-.002, .002); k = s.step(.30, .3001); lab = bd(.74, .055) * k; gold = (bd(.665, .006) + bd(.815, .006) + bd(.085, .005) + bd(.115, .003) + bd(.94, .005) + bd(.30, .004) * (1 - k)).min(1); tick = (bd(.75, .012) * ((w[0] * 330 + s * 40).sin() * (w[1] * 210).sin()).step(-.1, .2) + bd(.72, .006)).min(1) * k; rib = (bd(.22, .012) + bd(.42, .012) + bd(.58, .012)) * (1 - k)
    c = c0 * (f * .22 + n1 * .30 + .68); c = m.mix(lab, c, c0 * .34); c = m.mix(gold.max(tick) * .85, c, '#c8963e'); c = m.mix((e * 1.3 + (n1 - .5)).step(.55, .95) * .45, c, tuple(x for x in lin('#b7a07e'))); c = m.mix(((1 - a) * 1.3).min(1) * .5, c, '#140c08'); pl = m.noise(1, 2, .6, p=w * (1500, 30, 30)); pc = m.mix(pl, '#a8946c', '#d9c8a0'); c = m.mix(pg, c, pc); m.done(col=c, rough=m.mix(pg, m.mix(gold, .62, .34), .92), height=(f * .00012 + rib * .0022 + lab * .0003) * (1 - pg) + pl * pg * .0004); return m.m
BK = book_mat(); PAL = [lin(x) for x in ('#7e2f2a', '#b39a6e', '#2f5358', '#9a722c', '#5a2429', '#55623f', '#a8695a', '#2c2a3a', '#3f5a48', '#8a4a2c', '#6d6b72', '#c2b48c', '#45303a', '#1f4048')]
def book(x, y, z, w, h, d, col, seed, lean=0.0, flat_=False, yaw=0.0):
    """書背朝 -z 的一本書：圓背、兩片書殼、裡面的紙。w 厚、h 高、d 深"""
    V, Fa, bv, bp = [], [], [], []; n = 5; A = np.linspace(-1, 1, n + 1)
    def quadstrip(P, vv, pg):
        i0 = len(V); r, c = P.shape[:2]; V.extend(P.reshape(-1, 3)); bv.extend(np.repeat(vv, c)); bp.extend([pg] * (r * c)); Fa.extend([(i0 + j * c + i, i0 + j * c + i + 1, i0 + (j + 1) * c + i + 1, i0 + (j + 1) * c + i) for j in range(r - 1) for i in range(c - 1)])
    t = .0026; sx = np.concatenate([[1, 1], A[::-1], [-1, -1]]) * w / 2; sz = np.concatenate([[d, .004], .004 - .007 * (1 - A[::-1] ** 2) * min(1, w / .03), [.004, d]]); lv = np.array([0, 1.0]); quadstrip(np.array([[(a, h * l, b) for a, b in zip(sx, sz)] for l in lv]), lv, 0.0)           # 外殼
    ix = np.concatenate([[1, 1], A[::-1], [-1, -1]]) * (w / 2 - t); iz = np.concatenate([[d, .007], .007 - .005 * (1 - A[::-1] ** 2), [.007, d]])
    for l, s in ((1.0, 1), (0.0, -1)): quadstrip(np.array([[(a, h * l, b) for a, b in zip(sx, sz)], [(a, h * l, b) for a, b in zip(ix, iz)]])[::s], np.array([l, l]), 0.0)
    py = h - .006; quadstrip(np.array([[(w / 2 - t, py, .006), (w / 2 - t, py, d - .006)], [(-w / 2 + t, py, .006), (-w / 2 + t, py, d - .006)]]), np.array([1, 1]), 1.0); quadstrip(np.array([[(w / 2 - t, .004, d - .006), (w / 2 - t, py, d - .006)], [(-w / 2 + t, .004, d - .006), (-w / 2 + t, py, d - .006)]])[::-1], np.array([1, 1]), 1.0)
    P = np.array(V, float); 
    if flat_: P = np.stack([P[:, 1] - h / 2, w / 2 - P[:, 0], P[:, 2]], 1)
    c, s = math.cos(lean), math.sin(lean); P = np.stack([P[:, 0] * c + P[:, 1] * s, -P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1); c, s = math.cos(yaw), math.sin(yaw); P = np.stack([P[:, 0] * c + P[:, 2] * s, P[:, 1], -P[:, 0] * s + P[:, 2] * c], 1)
    o = mesh('book', P + np.array([x, y, z]), Fa, BK, True, True); nn = len(P); set_attr(o, 'bc', np.tile(np.array(col), (nn, 1))); set_attr(o, 'bv', np.array(bv)); set_attr(o, 'bs', np.full(nn, seed)); set_attr(o, 'bp', np.array(bp)); return o
# 房間、書架
def paper():
    """老壁紙：一排一排錯開的小枝葉"""
    m = Mat('wpap'); w = m.w(); n, n2 = m.noise(6, 5, .6), m.noise(160, 3); g = w[1] * (1 / .085); fy = g.fract(); iy = g - fy; fz = (w[2] * (1 / .085) + iy * .5).fract() - .5; fy = fy - .5; E = None
    for sg in (-1, 1):
        for y0, k in ((-.10, 1.0), (.12, .82)): u = fz * (sg * .80) + (fy - y0) * .60; v = fz * (sg * -.60) + (fy - y0) * .80; e = ((u - .15 * k) / (.15 * k)) ** 2 + (v / (.060 * k)) ** 2; E = e if E is None else E.min(e)
    E = E.min((fz / .055) ** 2 + ((fy - .30) / .12) ** 2); st_ = ((fz.abs() * -1 + .012).step(-.004, .004) * (fy + .40).step(0, .02) * (fy * -1 + .26).step(0, .02)); f = E.step(1.12, .88).max(st_); c = m.mix(n * .7 + n2 * .3, '#57644f', '#6c7962'); c = m.mix(f * .50, c, '#a5a884'); ao = m.ao(.12); c = m.mix((1 - ao) * .6, c, '#2a2a1e'); m.done(col=c, rough=.88, height=f * .0002 + n2 * .0002); return m.m
WALP = paper()
ra(grid('floor_', 2, 2, lambda u, v: (X0 + (X1 - X0) * u, GY + 0 * u, Z0 + (Z1 - Z0) * v), FLR, flip=True), grid('ceil_', 2, 2, lambda u, v: (X0 + (X1 - X0) * u, Y1 + 0 * u, Z0 + (Z1 - Z0) * v), CEI), grid('side_', 2, 2, lambda u, v: (X1 + 0 * u, GY + (Y1 - GY) * v, Z0 + (Z1 - Z0) * u), WALP), grid('side_', 2, 2, lambda u, v: (X0 + 0 * u, GY + (Y1 - GY) * v, Z0 + (Z1 - Z0) * u), WALP, flip=True), grid('back_', 2, 2, lambda u, v: (X0 + (X1 - X0) * u, GY + (Y1 - GY) * v, Z1 + 0 * u), WNY))
for o in R: 
    c = to_w(verts(o)).mean(0); n = np.array([-5.4, .3, -1.0]) - c; o.data.update(); q = np.array([o.data.polygons[0].normal[0], o.data.polygons[0].normal[2], -o.data.polygons[0].normal[1]])
    if q @ n < 0: o.data.flip_normals()
UP = [X0 + .10 + .735 * i for i in range(5)]; SH = [GY + .08 + .43 * k for k in range(6)]; ZS = Z1 - .305
for x in UP: ra(bx('upr', (x - .019, GY, ZS - .006), (x + .019, SH[-1] + .06, Z1 - .002), .004, 3, WNY))
for i in range(4):
    for y in SH: ra(bx('shl', (UP[i] + .019, y - .026, ZS), (UP[i + 1] - .019, y, Z1 - .004), .004, 3, WNX))
ra(bx('crn', (UP[0] - .035, SH[-1] + .058, ZS - .034), (UP[-1] + .035, SH[-1] + .090, Z1), .010, 4, WNX)); ra(bx('bse', (UP[0] - .012, GY, ZS - .014), (UP[-1] + .012, GY + .055, ZS), .004, 2, WNX))
# 22 罐材料：排在眼睛的高度，每一罐顏色不一樣
JC = ['#e8e0cc', '#d9b13a', '#9a6a3a', '#b8351f', '#6f8a3a', '#d98a2c', '#c9433a', '#e3d9b0', '#4f7040', '#a35a2a', '#7a2f3a', '#d8a25a', '#8fae5a', '#e9e4d8', '#5a3a22', '#c7702c', '#b7a13a', '#8c3b4a', '#dcc48a', '#3f5a34', '#b0522a', '#cfae7a']
def jar(L, x, y, z, r, h, col, lid=True, seed=0, seg=18):
    m = Mat('jr%d' % len(L)); w = m.w(); g = m.voro(150 + 40 * (seed % 3)); n = m.noise(90, 4); a = m.ao(.012); c0 = tuple(q * .62 + .02 for q in lin(col)); c = m.mix(g * 1.2, tuple(min(1, q * 1.25) for q in c0), tuple(q * .30 for q in c0)); c = m.mix((n - .5).max(0), c, tuple(q * .6 for q in c0)); m.done(col=c, rough=.14, height=g * -.0004); GL = m.m
    q = flat('lb%d' % len(L), '#c9b98f', '#e4d8b4', 60) if lid else None; L.append(lathe('jar', [(0, .001), (r * .92, .001), (r, .006), (r, h * .80), (r * .97, h * .86), (r * .80, h * .93), (r * .78, h)], (x, y, z), seg, GL))
    if lid: L.append(lathe('jlid', [(r * .86, h * .955), (r * .90, h * .965), (r * .90, h + .016), (r * .84, h + .022), (0, h + .023)], (x, y, z), seg, WNX)); L.append(grid('lab', 7, 1, lambda u, v: (x + math.sin(0) + np.sin((u - .5) * 1.7) * (r + .0006), y + h * (.24 + .34 * v), z - np.cos((u - .5) * 1.7) * (r + .0006)), q, flip=True))
yj = SH[3]; xs = []
for i in (2, 3): a, b = UP[i] + .019, UP[i + 1] - .019; xs += [a + (b - a) * (j + .5) / 11 for j in range(11)]
for k, x in enumerate(xs): jar(R, x + U(-.003, .003), yj, ZS + .062 + U(-.004, .004), .0265, .118 + .014 * ((k * 7) % 3), JC[k], True, k, 14)
# 書：一格一格擺；有幾本斜著靠、有幾疊躺著
def fill(i, y, hmax, z0=0.0, skip=()):
    x, xe = UP[i] + .024, UP[i + 1] - .024; first = True
    while x < xe - .022:
        if rng.random() < .10 and x < xe - .20 and not first:
            yy_, w2 = y, U(.19, .24)
            for k in range(rng.integers(2, 5)): t = U(.020, .038); ra(book(x + .105 + U(-.010, .010), yy_, ZS + .035 + U(0, .02), t, w2 - k * .012, U(.15, .19), PAL[rng.integers(0, 14)], rng.random(), 0, True, U(-.10, .10))); yy_ += t + .0004
            x += .225; first = True; continue
        w = U(.016, .048); h = min(hmax, U(.200, .345) if w > .02 else U(.18, .27)); d = U(.16, .235)
        if x + w > xe: break
        if rng.random() < .055 and x < xe - .12: l = U(.16, .26); ra(book(x + w / 2 + .004, y + .5 * w * math.sin(l), ZS + .022 + U(0, .02), w, h, d, PAL[rng.integers(0, 14)], rng.random(), l)); x += w * math.cos(l) + h * math.sin(l) + .004; first = False; continue
        ra(book(x + w / 2, y, ZS + .012 + U(0, .030), w, h, d, PAL[rng.integers(0, 14)], rng.random())); x += w + .0016; first = False
for i in range(4):
    for k in range(5):
        if k == 3 and i in (2, 3): continue
        fill(i, SH[k], .350)
# 梯子（從門看得到）、牆上的乾燥花、小相框
for s in (-1, 1): ra(rod('lad', (-6.42 + s * .165, GY, -.80), (-6.42 + s * .150, SH[-1] + .02, ZS - .034), .0135, WNY, 8))
for i in range(7): t = (i + .7) / 7.4; q0 = np.array([-6.42, GY + (SH[-1] + .02 - GY) * t, -.80 + (ZS - .034 + .80) * t]); ra(rod('rung', q0 - [.160, 0, 0], q0 + [.160, 0, 0], .0105, WNX, 7))
PRT, INK, INK2 = flat('prt', '#cdbf9c', '#e4d9ba', 40), flat('ink', '#4f5b34', '#6d7a45', 60), flat('ink2', '#7a3a30', '#a5604a', 60)
def frame_(x, y, z, w, h, d, sd):      # 牆上一格一格的壓花：木框、米色的底、一枝一枝的葉子
    q = np.random.default_rng(sd); t = .016
    for a, b, c_, e in ((z - w / 2 - t, z + w / 2 + t, y - h / 2 - t, y - h / 2), (z - w / 2 - t, z + w / 2 + t, y + h / 2, y + h / 2 + t), (z - w / 2 - t, z - w / 2, y - h / 2, y + h / 2), (z + w / 2, z + w / 2 + t, y - h / 2, y + h / 2)): ra(bx('pfr', (x, c_, a), (x + d * .020, e, b), .003, 2, WNX))
    ra(bx('prt', (x, y - h / 2, z - w / 2), (x + d * .006, y + h / 2, z + w / 2), 0, 1, PRT)); X_ = x + d * .0068; P_ = [np.array([X_, y - h * .36, z + q.uniform(-.01, .01)])]; an = q.uniform(-.12, .12)
    for i in range(9): an += q.uniform(-.10, .10); P_.append(P_[-1] + np.array([0, math.cos(an), math.sin(an)]) * h * .078)
    ra(tube('pst', P_, .0016, 4, INK))
    for i in range(2, 10):
        for s_ in ((-1, 1) if i < 9 else (0,)):
            l, a2 = h * q.uniform(.10, .15) * (1.15 - i * .06), an + s_ * q.uniform(.7, 1.0); dv = np.array([0, math.cos(a2), math.sin(a2)]); nv_ = np.array([0, -dv[2], dv[1]]); g_ = grid('plf', 5, 2, lambda u, v: tuple((P_[i] + dv * (l * u)[..., None] + nv_ * ((v - .5) * l * .46 * np.sin(np.clip(u, .02, .98) * np.pi) ** .75)[..., None] + np.array([d * .0006, 0, 0]))[..., k] for k in range(3)), INK2 if (i + sd) % 4 == 0 else INK); f0 = to_w(verts(g_)); nn = np.cross(f0[1] - f0[0], f0[6] - f0[0]) if len(f0) > 6 else np.array([d, 0, 0])
            if g_.data.polygons[7].normal[0] * d < 0: g_.data.flip_normals()
            ra(g_)
for x, d_ in ((X0, 1), (X1, -1)):
    z = Z0 + .004; k = 0
    while z < Z1 - .02: w_2 = .118; ra(bx('wsc', (x, GY + .09, z), (x + d_ * .014, GY + .93, min(z + w_2, Z1) - .0015), .003, 2, WNY)); z += w_2; k += 1
    ra(bx('wcp', (x, GY + .928, Z0), (x + d_ * .034, GY + .958, Z1), .006, 3, WNX), bx('wcb', (x, GY, Z0), (x + d_ * .022, GY + .092, Z1), .005, 3, WNX), bx('wrl', (x, 1.30, Z0), (x + d_ * .020, 1.33, Z1), .005, 3, WNX))
frame_(X0, .60, -1.52, .24, .34, 1, 3); frame_(X0, .64, -1.10, .30, .42, 1, 8); frame_(X0, .60, -.68, .24, .34, 1, 5); frame_(X1, .52, -1.56, .22, .30, -1, 12)
DRY = flat('dry', '#8a7a4a', '#b8a46a', 90); DR2 = flat('dr2', '#8c4a44', '#b87a62', 90)
hc = np.array([X1 - .055, 1.12, -1.05])
for i in range(26): a, l = U(0, 6.28), U(.16, .30); e = hc + [-abs(math.cos(a)) * l * .30 * U(.2, 1), -l, math.sin(a) * l * .34 * U(.2, 1)]; ra(tube('hrb', spline([tuple(hc), tuple((hc + e) / 2 + [-.004, -.01, 0]), tuple(e)], 5), .0014, 3, DRY)); ra(blob('hbf', tuple(e), (.011, .016, .011), 6, DR2 if i % 3 else DRY))
ra(rod('hnail', hc + [.055, .02, 0], hc + [0, .012, 0], .003, BR, 6))
# 櫥窗平台：木板、垂下來的亞麻布、書架子、四本疊著的書、三罐、乾燥花、眼鏡
YP = -.285; ra(bx('plat', (-5.665, YP - .034, Z0), (-3.935, YP - .003, -1.290), .004, 3, WNX))
def linen():
    m = Mat('linen_'); w = m.w(); a_ = (w[0] * 1500).sin() * (w[2] * 1500).sin(); f = m.noise(1, 2, .6, p=w * (420, 420, 420)); n = m.noise(12, 4); ao = m.ao(.03); st_ = ((w[2] + 1.348).abs() * -1 + .006).step(-.001, .001); c = m.mix(f * .5 + n * .3, '#7d705c', '#a39478'); c = m.mix(st_ * .8, c, '#8a3f36'); c = m.mix((1 - ao) * .5, c, '#3a2a20'); m.done(col=c, rough=.92, height=f * .0004 + a_ * .0001); return m.m
LIN = linen()
def drape(u, v):
    x = -5.55 + 1.50 * u; s = v * .640; top = .500; bend = .02; f = np.sin(u * 47) * .0075 + np.sin(u * 23 + 1) * .0065; k = np.clip((s - top) / .10, 0, 1); z = np.where(s < top, -1.800 + s, -1.300 + .010 + f * k + .012 * k); y = np.where(s < top, YP + .0012 + .0010 * np.sin(u * 31 + v * 9) + .0018 * np.exp(-((u * 5) % 1 - .5) ** 2 * 60), YP - (s - top)); return x, y, z
g = grid('drape', 110, 30, drape, LIN, flip=True); ra(g)
ra(bx('stnd', (-5.170, YP, -1.665), (-4.550, YP + .032, -1.335), .006, 3, WNX))
bk, tl_ = np.array([-4.86, YP + .035, -1.60]), .95; up, nn = np.array([0, math.sin(tl_), math.cos(tl_)]), np.array([0, math.cos(tl_), -math.sin(tl_)]); H, WD = .46, .34
def slab(name, a0, a1, b0, b1, t0, t1, m): V = [bk + np.array([a, 0, 0]) + up * b + nn * t for t in (t0, t1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; o = mesh(name, np.array(V), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m, False, True); b = o.modifiers.new('b', 'BEVEL'); b.width = .0018; b.segments = 2; apply(o); return o
CLO = flat('clo', '#6b2824', '#8a3a32', 120); PAG = Mat('pag'); w = PAG.w(); PAG.done(col=PAG.mix(PAG.noise(1, 2, .6, p=w * (40, 900, 900)), '#a8946c', '#dccca4'), rough=.92); PAG = PAG.m
ra(slab('cov', -WD - .018, WD + .018, -.012, H + .012, -.0100, -.0050, CLO)); [ra(slab('pgs', s * .010 if s > 0 else -WD + .003, WD - .003 if s > 0 else -.010, .003, H - .003, -.0048, .0012, PAG)) for s in (-1, 1)]
y = YP + .0015
for i, (t, l, c) in enumerate(((.050, .34, 2), (.040, .33, 1), (.046, .31, 4), (.034, .27, 9))): ra(book(-5.36 + U(-.008, .008), y, -1.690 + U(0, .012), t, l, .235, PAL[c], .1 + .22 * i, 0, True, U(-.10, .10))); y += t + .0004
fr = np.array([-5.35, y + .004, -1.60])                    # 疊著的書上，一副圓框眼鏡
for s in (-1, 1): ra(ring('gls', tuple(fr + [s * .031, .0215, -.040]), .0215, .0014, (0, .12, 1), 22, 5, BR)); ra(tube('glt', spline([tuple(fr + [s * .053, .026, -.040]), tuple(fr + [s * .056, .026, .020]), tuple(fr + [s * .052, .018, .064]), tuple(fr + [s * .049, .000, .078])], 10), .0012, 4, BR))
ra(tube('glb', spline([tuple(fr + [-.0098, .024, -.040]), tuple(fr + [0, .029, -.042]), tuple(fr + [.0098, .024, -.040])], 6), .0013, 5, BR))
JA = []
def bigjar(x, z, r, h, cols, size, fill_, seed, lid=True):
    """櫥窗前面的大玻璃罐：肩膀是圓的，裡面裝到七分滿，上面空的一截看得到後面，玻璃邊邊有厚度；標籤上畫一枝草"""
    y0 = YP + .0015; m = Mat('bj%d' % seed); w = m.w(); nx = (w[0] - x) * (1 / r); hh = (w[1] - y0) * (1 / h); n = m.noise(14, 3); n2 = m.noise(60, 4); g = m.voro(size); g2 = m.voro(size * 1.9); G_ = lambda q, s_: ((q / s_) ** 2 * -1).exp()
    lv = hh + (n - .5) * .05; full = lv.step(fill_ + .012, fill_ - .012); a_, b_, c_ = (lin(q) for q in cols); c = m.mix(n2.step(.40, .60), a_, b_); c = m.mix((g * size * .0 + g * 1.35).step(.25, .95), c, c_); c = m.mix(g2.step(.35, .8) * .35, c, c_); up = m.mix(hh.step(fill_, 1.0), '#2a1710', '#54301d'); up = m.mix(G_(lv - fill_ - .010, .008) * .8, up, a_); c = m.mix(full, up, c); e = nx.abs(); c = m.mix(e.step(.72, .96) * .72, c, '#160c08'); c = m.mix(G_(e - .965, .018) * .55, c, '#e9c79a')
    hl = G_(nx + .56, .075) * hh.step(.08, .13) * hh.step(.80, .72) * ((hh - .46).abs()).step(.012, .030) * .50 + G_(nx - .70, .035) * hh.step(.10, .2) * hh.step(.78, .66) * .24; c = m.mix(hl.min(1), c, '#fff0d4'); m.done(col=c, rough=.10, height=g * -.0003 * full, metal=full * .5)
    ra(lathe('bjar', [(0, .001), (r * .90, .001), (r * .97, .003), (r, .009), (r, h * .74), (r * .985, h * .80), (r * .93, h * .86), (r * .84, h * .905), (r * .775, h * .93), (r * .76, h * .95), (r * .80, h * .97), (r * .80, h)], (x, y0, z), 28, m.m))
    q = Mat('bl%d' % seed); u, v = q.attr('lu'), q.attr('lv'); G2 = lambda k, s_: ((k / s_) ** 2 * -1).exp(); nn = q.noise(70, 4); bd = lambda k, t: ((u - k).abs().min((u - (1 - k)).abs())).step(t, t * .4) * v.step(k * 1.2 - .01, k * 1.2) * (v * -1 + 1).step(k * 1.2 - .01, k * 1.2) + ((v - k * 1.2).abs().min((v - (1 - k * 1.2)).abs())).step(t * 1.3, t * .5) * u.step(k - .01, k) * (u * -1 + 1).step(k - .01, k); ink = bd(.065, .010).min(1) * .8 + bd(.10, .005).min(1) * .5; su = u - .5 - (v - .5) * .10; stem = su.abs().step(.012, .005) * v.step(.20, .22) * (v * -1 + 1).step(.17, .19)
    for i in range(6): sg = 1 if i % 2 else -1; p, t = su * sg - .085, v - (.34 + i * .082) - su * sg * .75; ink = ink + ((p / (.095 - i * .006)) ** 2 + (t / .030) ** 2).step(1.15, .85) * .85
    pc = q.mix(nn, '#cdb98c', '#e8dab4'); pc = q.mix((ink + stem).min(1) * .82, pc, '#5b2f1e'); pc = q.mix(((v - .5).abs() * 2).step(.86, 1.0) * .25, pc, '#9a7c50'); q.done(col=pc, rough=.75, height=nn * .0001); lb = grid('blab', 9, 3, lambda a, b: (x - np.sin((a - .5) * 1.9) * (r + .0007), y0 + h * (.17 + .42 * b), z - np.cos((a - .5) * 1.9) * (r + .0007)), q.m); set_attr(lb, 'lu', np.tile(np.linspace(0, 1, 10), 4)); set_attr(lb, 'lv', np.repeat(np.linspace(0, 1, 4), 10)); ra(lb)
    if lid: ra(lathe('bjl', [(r * .82, h * .955), (r * .90, h * .960), (r * .915, h * .975), (r * .915, h + .014), (r * .88, h + .020), (r * .80, h + .0225), (0, h + .023)], (x, y0, z), 26, WNX))
bigjar(-4.24, -1.58, .052, .170, ('#c98a2e', '#a8641f', '#3a1c0a'), 95, .76, 3, False); bigjar(-4.10, -1.58, .046, .130, ('#b0392a', '#7e241c', '#2c0b08'), 120, .72, 5); bigjar(-4.36, -1.58, .046, .120, ('#7f8f4a', '#59692f', '#1d2410'), 150, .74, 8)
JA.append(lathe('jlid', [(.0405, -.010), (.0400, .002), (.0480, .004), (.0490, .008), (.0490, .024), (.0460, .0285), (0, .0295)], (-4.24, YP + .170, -1.58), 26, WNX))
va = np.array([-4.395, YP + .0015, -1.42]); ra(lathe('vase', [(0, .001), (.024, .001), (.030, .010), (.034, .040), (.026, .080), (.014, .104), (.016, .118), (.013, .117), (.011, .104), (0, .09)], tuple(va), 22, flat('vs', '#3d5a5e', '#587a7a', 30)))
for i in range(15): a, l = i * 2.4, U(.13, .25); e = va + [math.cos(a) * l * .30, .105 + l, math.sin(a) * l * .28]; ra(tube('hrb', spline([tuple(va + [0, .09, 0]), tuple(va + [math.cos(a) * l * .10, .105 + l * .5, math.sin(a) * l * .09]), tuple(e)], 5), .0011, 3, DRY)); ra(blob('hbf', tuple(e), (.0085, .013, .0085), 6, DR2 if i % 2 else DRY))
# 吊燈：搪瓷的紅燈罩
L_ = np.array([-4.86, .80, -1.28]); RED = painted('red', '#7c2f28', '#3b3a38', rough=.26, r=.002, wear=.4, rain=False); WHT = plastic('wht', '#e6dcc6', .3, r=.001, dirt=.4)
ra(lathe('shd', [(.0245, .128), (.040, .112), (.150, .030), (.1525, .025), (.1505, .0215)][::-1], tuple(L_), 36, RED), lathe('shi', [(.1495, .022), (.147, .027), (.038, .108), (.020, .118), (0, .119)][::-1], tuple(L_), 36, WHT), lathe('skt', [(0, .160), (.016, .160), (.021, .150), (.022, .126), (.018, .124)][::-1], tuple(L_), 18, BR), lathe('skb', [(.017, .118), (.018, .060), (.012, .046), (0, .046)][::-1], tuple(L_), 16, BR), rod('crd', L_ + [0, .158, 0], (L_[0], Y1, L_[2]), .0032, BLK, 6), lathe('rse', [(0, -.022), (.028, -.020), (.034, -.006), (.034, 0)], (L_[0], Y1, L_[2]), 18, WNX))
def cull(objs, n=70):
    """從巷子裡怎麼看都看不到的面（書和書貼著的那一面、櫃子後面、太高的地方）拿掉。視線只能從櫥窗或門的玻璃進來"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V, Fc, at = [], [], 0
    for o in objs: v = to_w(verts(o)); V.append(v); Fc += [[i + at for i in p.vertices] for p in o.data.polygons]; at += len(v)
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), Fc); r = np.random.default_rng(1); AP = ((W0, W1, WY0, WY1), (D0 + .09, D1 - .09, -.42, 1.052)); K = 6000; C = np.stack([r.uniform(-8.3, -2.6, K), r.uniform(-.55, 1.35, K), ZW - np.concatenate([r.uniform(.03, .5, K // 2), r.uniform(.3, 5.2, K - K // 2)])], 1); tot = gone = 0; at = 0
    for o, v in zip(objs, V):
        keep = np.zeros(len(o.data.polygons), bool)
        for i, p in enumerate(o.data.polygons):
            q = v[list(p.vertices)]; m = q.mean(0); nr = p.normal; N = np.array([nr[0], nr[2], -nr[1]]); S = np.concatenate([[m], m + (q - m) * .82])
            pick = r.integers(0, K, n * 5); c = C[pick]; s_ = S[r.integers(0, len(S), n * 5)] + N * .0006; d = c - s_; t = (ZW - s_[:, 2]) / np.where(abs(d[:, 2]) < 1e-6, 1e-6, d[:, 2]); h = s_ + d * t[:, None]; ok = (d @ N > 0) & np.any([(h[:, 0] > a[0]) & (h[:, 0] < a[1]) & (h[:, 1] > a[2]) & (h[:, 1] < a[3]) for a in AP], 0)
            for j in np.nonzero(ok)[0][:n]:
                L = float(np.linalg.norm(d[j])); u = d[j] / L
                if T.ray_cast(Vector(s_[j]), Vector(u), L * float(t[j]) - .002)[0] is None: keep[i] = True; break
        tot += len(keep); gone += int((~keep).sum())
        if keep.all(): continue
        import bmesh
        b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(~keep)[0]], context='FACES'); b.to_mesh(o.data); b.free()
    log('看不到的面', gone, '/', tot); return [o for o in objs if len(o.data.polygons)]
def look_light(e=14, r=.030, bulb=True):
    d = bpy.data.lights.new('bulb', 'POINT'); d.energy = e; d.shadow_soft_size = r; d.color = (1, .66, .36); o = bpy.data.objects.new('bulb', d); o.location = to_b(L_ + [0, -.012, 0]); link(o); return o
def lit_bake(j, size, energy):
    """暖燈泡照出來的光。直射的（影子清楚）和反彈的（很平滑）分開算，各自把雜訊抹掉。燈罩裡面那一圈反光太強，會變成一塊一塊的光斑，所以算光的時候當它是黑的"""
    import cv2
    s = bpy.context.scene; look_light(energy); w = s.world; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (1, .62, .40, 1); bg.inputs[1].default_value = .010; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 3; s.cycles.sample_clamp_indirect = 1.5
    for m in j.data.materials:
        if m.name.split('.')[0] in ('wht', 'red', 'br'):
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    for q in ('Base Color', 'Metallic'):
                        for l in list(n.inputs[q].links): m.node_tree.links.remove(l)
                    n.inputs['Base Color'].default_value = (.01, .01, .01, 1); n.inputs['Metallic'].default_value = 0
    ar = bpy.data.lights.new('win', 'AREA'); ar.shape = 'RECTANGLE'; ar.size, ar.size_y = 1.5, 1.2; ar.energy = energy * .55; ar.color = (1, .84, .66); ao_ = bpy.data.objects.new('win', ar); ao_.location = to_b(np.array([-5.05, .75, -2.35])); link(ao_); ao_.rotation_euler = (math.radians(-90 + 14), 0, 0); bpy.context.view_layer.update(); log('  窗外的光朝', to_w(np.array(ao_.matrix_world.to_3x3() @ Vector((0, 0, -1)))[None])[0])
    def one(kind, sz, spp, sig):
        im = bpy.data.images.new('lt', sz, sz, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; tmp = []; t = time.time()
        for m in j.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; tmp.append((m, n))
        s.cycles.samples = spp; s.cycles.use_adaptive_sampling = False; only(j); bpy.ops.object.bake(type='DIFFUSE', pass_filter={kind}, margin=6, margin_type='EXTEND', use_clear=True); a = np.empty(sz * sz * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(sz, sz, 4)[::-1, :, :3].copy()
        for m, n in tmp: m.node_tree.nodes.remove(n)
        c = np.log(np.maximum(a, 0) + .02).astype('f4'); c = cv2.bilateralFilter(c, *sig); log('  光', kind, '%.0fs' % (time.time() - t)); return cv2.resize(np.exp(c) - .02, (size, size), interpolation=cv2.INTER_LINEAR)
    return one('DIRECT', size // 2, 24, (5, .22, 1.3)), one('INDIRECT', size // 3, 110, (9, .55, 2.6))
if __name__ == '__main__':
    import collections
    for nm, L in (('門面', F + AWC), ('裡面', R + JA)): c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in L]; log(nm, sum(c_.values()), c_.most_common(14))
    if sys.argv[1] == 'look':
        w_ = sys.argv[3]; V_ = {'q': ((-4.23, -.215, -1.58), [(.10, .12, -1)], .46), 'a': ((-5.45, .15, ZW), [(.12, .04, -1)], 5.2), 'b': ((-6.45, .10, ZW), [(.25, .05, -1)], 2.4), 'c': ((-5.0, 1.45, ZW - .3), [(.25, -.35, -1)], 2.6), 'i': ((-4.75, .22, -1.2), [(.10, .06, -1)], 2.0), 'j': ((-4.70, .50, -.55), [(.05, .02, -1)], 1.25), 'k': ((-4.6, -.12, -1.5), [(.18, .28, -1)], 1.0), 'w': ((-7.0, .35, -1.1), [(1, .04, -.55)], 2.2)}
        if any(k in 'ijkwq' for k in w_): 
            look_light(9)
            for o in F + AWC: o.hide_render = True
        for i, k in enumerate(w_): at, dr, d = V_[k]; shot(D + sys.argv[2] + str(i), at, dr, d, size=700, spp=20 if k in 'ijkwq' else 12, light=.02 if k in 'ijkwq' else 1.0)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; W2 = Image.new('RGB', (700 * len(im), 700)); [W2.paste(q, (700 * i, 0)) for i, q in enumerate(im)]; W2.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'front':
        for o in F + AWC:
            n_ = o.name.split('.')[0]; dense(.55 if n_ in ('awt', 'arm', 'arm2', 'awf', 'awr', 'lbx', 'lhg', 'lwr') else .42 if n_ == 'awb' else .5 if n_ == 'val' else 1.2 if n_ in ('hbar', 'rose', 'slot', 'slotf', 'cyl') else .85, o)
        fl = [grid('floor', 2, 2, lambda u, v: (-8 + u * 6, GY + 0 * u, -4.5 + 3 * v), None), grid('wall', 2, 2, lambda u, v: (-8 + u * 6, GY + 6 * v, ZW + .05 + 0 * u), None, flip=True)]
        J, A, B = prop('shopf', F, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('awn', AWC)], floor=fl, q=74, nq=76, margin=.0016); export('shopf', [dict(o=J[0], name='shopf'), dict(o=J[1], name='awn', glow=.5)])
    if sys.argv[1] == 'room':
        S_ = int(sys.argv[2])
        T0 = time.time(); R[:] = cull(R); log('挑完 %.0fs' % (time.time() - T0), sum(len(o.data.vertices) for o in R))
        for o in R + JA:
            n_ = o.name.split('.')[0]; dense(3.2 if n_ == 'blab' else .16 if n_ in ('ceil_', 'floor_') else .30 if n_ in ('side_', 'wsc') else .20 if n_ == 'back_' else .42 if n_ in ('upr', 'shl', 'crn', 'bse', 'plat', 'lad', 'rung') else .3 if n_ in ('hrb', 'crd') else 2.3 if n_ == 'bjar' else 1.4 if n_ in ('bjl', 'jlid') else 1.25 if n_ in ('jar', 'lab', 'gls') else .8, o)
        for o in F + AWC: o.hide_render = True
        J, A, B = prop('shopr', R, S_, nsize=256, keep=[('jarlid', JA)], q=74, nq=72, margin=.0016, aospp=16, wn=True)
        J[1].hide_render = True; [setattr(o, 'hide_render', o is not A) for o in bpy.context.scene.objects if o.type == 'MESH']; T1 = time.time(); Ld, Li = lit_bake(A, S_, 9); Lt = Ld * (.55 + .45 * B['ao'][..., None]) + Li * B['ao'][..., None] * 1.25; log('光', '%.0fs' % (time.time() - T1)); C = B['col'] * Lt; k = float(np.percentile(C[C.max(2) > 1e-4].max(1), 99.3)); mt_ = B['metal'] if B['metal'].ndim == 2 else B['metal'][..., 0]; tr_ = np.clip(1 - np.abs(mt_ - .5) / .2, 0, 1); C = C + B['col'] * (tr_ * k)[..., None] * np.array([.62, .44, .26]); log('最亮', k); B2 = dict(B); B2['col'] = np.clip(C / k * .92, 0, 1); B2['ao'] = np.clip(1 - B['rough'], 0, 1) * np.clip(B['ao'] * 1.2 - .1, 0, 1); save_tex('shopr', B2, 256, 80, 60, aoq=60, cavity=0)
        export('shopr', [dict(o=J[0], name='shopr'), dict(o=J[1], name='jarlid')])
        f = kit2_out() + '/m/shopr.json'; j_ = json.load(open(f)); [g.update(flat=1) for g in j_['g']]; json.dump(j_, open(f, 'w'), separators=(',', ':'))
