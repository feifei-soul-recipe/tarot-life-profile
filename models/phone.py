"""公用電話和它的罩子。原點在牆面上、電話亭的正中間：x 往右、y 朝上、z 往外（朝看的人）"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
reset(); TEAL = painted('teal', '#1d6468', '#8b8f8c', rough=.34, r=.004); CASE = painted('case', '#b4b8b3', '#6f716f', rough=.42, r=.005, peel=1.2, wear=.7); PLATE = steel('plate', '#c4c8c6', .36, 'y'); ST = steel('steel', '#9da1a1', .28, 'n'); KEY = steel('key', '#dcdedb', .34, 'n', dirt=1.1); BLK = plastic('black', '#17191a', .30, r=.0025); PAD = plastic('pad', '#22282b', .55); TRAY = steel('tray', '#8f9393', .38, 'x'); RUB = rubber('rub'); BLUE = plastic('blue', '#1f5f8c', .35); GRN = plastic('grn', '#2f7a4c', .35); PAPER = Mat('paper'); BOOK = plastic('book', '#a08240', .70, grain=2.0, scuff=1.6)
w = PAPER.w(); ln = (w[1] * 900 + PAPER.noise(40, 2) * 2).fract(); PAPER.done(col=PAPER.mix(ln.step(.2, .8), '#d8c48e', '#a08c58'), rough=.9, height=ln * .00025)
P = []; add = lambda *o: P.extend(o); X, Y0, Y1 = .32, -.34, .92
# ---- 罩子
add(poly('back', rrect(2 * X, Y1 - Y0, .02, 4, (0, (Y0 + Y1) / 2)), .020, 0, .003, 1, TEAL))
side = [(0, Y0), (.255, Y0), (.300, Y0 + .012), (.335, Y0 + .045), (.350, Y0 + .10), (.372, .35), (.392, .72), (.398, .84), (.398, Y1), (0, Y1)]; win = rrect(.215, .60, .05, 6, (.190, .40))
for s in (-1, 1):
    q = poly('side', resample(np.array(side), 72, True), .018, 0, .004, 2, TEAL, holes=[win[::-1]]); v = to_w(verts(q)); set_verts(q, to_b(np.stack([s * (X - .001) + (v[:, 2] - .009), v[:, 1], v[:, 0]], 1))); 
    with bm(q) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    add(q); fr = np.array([(s * (X - .001), b_, a) for a, b_ in win]); add(tube('gasket', fr, .0052, 6, RUB, closed=True)); 
    ed = np.array([(s * (X - .001), b_, a) for a, b_ in resample(np.array(side[1:9]), 26)]); add(tube('trim', ed, .0118, 8, ST))
add(box('roof', (-.345, .912, 0), (.345, 1.004, .425), .012, 3, TEAL), box('lip', (-.349, 1.000, 0), (.349, 1.010, .430), .003, 1, TEAL), box('signbed', (-.300, .924, .424), (.300, .992, .4275), .002, 1, BLK), box('lamp', (-.235, .890, .125), (.235, .914, .235), .006, 2, CASE))
add(box('tray', (-.309, -.372, .004), (.309, -.342, .362), .004, 2, TRAY), tube('traylip', np.array([(-.305, -.338, .020), (-.305, -.338, .352), (-.298, -.338, .359), (.298, -.338, .359), (.305, -.338, .352), (.305, -.338, .020)]), .0052, 8, TRAY))
for x in (-.278, .278):
    for y in (-.30, .28, .86): add(lathe('washer', [(0, 0), (.0125, 0), (.0125, .0016), (.0070, .0020)], (x, y, .020), 14, ST, 'z'), lathe('bolt', [(.0072, .001), (.0072, .0045), (.0055, .0062), (0, .0062)], (x, y, .020), 6, ST, 'z'))
# ---- 話機
case = poly('case', rrect(.38, .64, .024, 6, (0, .19)), .130, .021, .010, 3, CASE); gr = poly('g', rrect(.082, .392, .016, 5, (-.135, .245)), .08, .118, 0, 1, BLK); plate = poly('plate', rrect(.350, .610, .014, 5, (0, .19)), .0035, .1505, .0012, 1, PLATE); g2 = copy(gr); cut(case, gr); cut(plate, g2); add(case, plate)
def bore(o, *t): return cut(o, *t)
bore(plate, poly('h', rrect(.158, .046, .005, 3, (.008, .385)), .02, .14), poly('h', rrect(.136, .146, .006, 3, (-.005, .2625)), .02, .14), poly('h', rrect(.086, .056, .007, 4, (.095, -.070)), .02, .14)); bore(case, poly('h', rrect(.086, .056, .007, 4, (.095, -.070)), .07, .095), poly('h', rrect(.136, .146, .006, 3, (-.005, .2625)), .012, .144), poly('h', rrect(.158, .046, .005, 3, (.008, .385)), .012, .143))
add(poly('lcdbed', rrect(.157, .045, .005, 3, (.008, .385)), .006, .1425, .001, 1, BLK), poly('padbed', rrect(.135, .145, .006, 3, (-.005, .2625)), .0045, .1445, .0008, 1, PAD), poly('cradle', rrect(.080, .390, .015, 5, (-.135, .245)), .004, .118, 0, 1, PLATE))
for r_ in range(4):
    for c in range(3): k = poly('key', rrect(.0315, .0265, .0045, 4, (-.045 + c * .040, .315 - r_ * .035)), .0085, .1475, .0018, 2, KEY); v = to_w(verts(k)); d = np.hypot((v[:, 0] + .045 - c * .040) / .014, (v[:, 1] - .315 + r_ * .035) / .012); v[:, 2] -= np.where(v[:, 2] > .155, .0009 * np.clip(1 - d, 0, 1), 0); set_verts(k, to_b(v)); add(k)
for y, m in ((.318, GRN), (.284, BLUE), (.250, BLUE)): add(ring('cup', (.100, y, .1545), .0112, .0016, seg=20, k=6, mat=ST), lathe('btn', [(0, .0052), (.006, .0050), (.0092, .0036), (.0098, 0)][::-1], (.100, y, .1535), 18, m, 'z'))
# 投幣口、退幣桿、卡片口
cs = poly('coin', rrect(.036, .084, .008, 5, (.146, .372)), .009, .1535, .0024, 2, ST); bore(cs, poly('h', rrect(.0042, .040, .0018, 3, (.146, .378)), .03, .150)); add(cs, poly('coinin', rrect(.012, .05, .002, 2, (.146, .378)), .002, .1522, 0, 1, BLK), lathe('lever0', [(0, .006), (.010, .006), (.0125, .003), (.0125, 0)][::-1], (.146, .290, .1535), 20, ST, 'z'), box('lever', (.1425, .262, .158), (.1495, .294, .165), .002, 2, ST))
sl = poly('card', rrect(.118, .026, .006, 4, (-.005, .150)), .008, .1535, .002, 2, BLUE); bore(sl, poly('h', rrect(.090, .0042, .0012, 2, (-.005, .150)), .03, .150)); add(sl, poly('cardin', rrect(.10, .010, .002, 2, (-.005, .150)), .002, .1522, 0, 1, BLK))
# 退幣口：一個凹進去的小碗，上面一片會掀的鐵片
bz = poly('bezel', rrect(.106, .076, .011, 5, (.095, -.070)), .0075, .1535, .0026, 2, ST); bore(bz, poly('h', rrect(.082, .052, .006, 4, (.095, -.070)), .03, .145)); add(bz, grid('bowl', 14, 10, lambda u, v: (.095 + (u - .5) * .088, -.099 + .058 * v, .100 + .050 * (1 - np.sin(np.clip(v * 1.25, 0, 1) * np.pi / 2)) ** 1.3 * 1.0), ST)); fl = box('flap', (.0565, -.0755, -.0012), (.1335, -.0455, .0012), .001, 1, ST); v = to_w(verts(fl)); t = math.radians(-24); y, z = v[:, 1] + .0455, v[:, 2]; set_verts(fl, to_b(np.stack([v[:, 0], -.0455 + y * math.cos(t) - z * math.sin(t), .150 + y * math.sin(t) + z * math.cos(t)], 1))); add(fl)
# 掛話筒的地方：上面兩根叉子，下面一個托
for x in (-.157, -.113): add(tube('fork', spline([(x, .335, .115), (x, .334, .150), (x, .336, .170), (x * .98 + -.135 * .02, .344, .180)], 9), .0048, 8, ST))
add(box('hook', (-.163, .322, .118), (-.107, .334, .128), .003, 1, ST)); cup = lathe('rest', [(.0335, -.006), (.0375, -.004), (.0385, .010), (.0360, .014), (.0335, .011), (.0325, .002), (0, .002)], (-.135, .118, .122), 28, BLK, 'z'); add(cup)
for x in (-.160, .160):
    for y in (-.098, .478): add(lathe('screw', [(0, .0022), (.0040, .0020), (.0052, .0010), (.0054, 0)][::-1], (x if y > 0 or x > 0 else -.160, y, .1538), 14, ST, 'z'))
add(lathe('lock', [(0, .008), (.0085, .008), (.0110, .006), (.0115, 0)][::-1], (.190, .10, .085), 20, ST, 'x'), box('keyh', (.1975, .092, .0838), (.1987, .108, .0862), 0, 1, BLK), box('label', (-.074, .058, .1538), (.166, .106, .1550), .0005, 1, PAD), box('title', (-.082, .430, .1538), (.112, .478, .1550), .0005, 1, TEAL))
gl = lathe('gland', [(.0128, 0), (.0128, .010), (.0100, .014), (.0092, .030), (.0074, .034)], (-.165, -.128, .085), 16, RUB, (0, -1, .10)); add(gl)
# 架子上的電話簿
bk = box('pages', (.092, -.340, .085), (.282, -.300, .325), .002, 1, PAPER.m); cv = [box('cov', (.090, -.342, .080), (.285, -.3385, .328), .001, 1, BOOK), box('cov2', (.090, -.3005, .080), (.285, -.2970, .328), .001, 1, BOOK), box('spine', (.0885, -.342, .080), (.0925, -.297, .328), .001, 1, BOOK)]; L = [bk, *cv]
for o_ in L: v = to_w(verts(o_)); a = math.radians(-9); x, z = v[:, 0] - .187, v[:, 2] - .205; set_verts(o_, to_b(np.stack([.187 + x * math.cos(a) + z * math.sin(a), v[:, 1], .205 - x * math.sin(a) + z * math.cos(a)], 1)))
add(*L)
# ---- 話筒（自己的座標：中間是 0，y 是長的方向，z 往外）
H = []; n = 40; t = np.linspace(-1, 1, n); ys = t * .1275; zc = .044 + .012 * np.cos(t * 1.45) - .010 * np.abs(t) ** 6; hw = .0148 + .0135 * np.exp(-((np.abs(t) - .88) / .17) ** 2); hz = .0118 + .0050 * np.exp(-((np.abs(t) - .90) / .16) ** 2); e = np.clip((1 - np.abs(t)) / .07, 0, 1) ** .5; hw, hz = hw * (.35 + .65 * e), hz * (.35 + .65 * e); K = 20; a = np.arange(K) / K * 2 * np.pi; sg = lambda c, p: np.sign(c) * np.abs(c) ** p; V = np.stack([sg(np.cos(a), .72)[None] * hw[:, None], np.repeat(ys[:, None], K, 1), zc[:, None] + sg(np.sin(a), .80)[None] * hz[:, None]], -1).reshape(-1, 3); F = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n - 1) for j in range(K)] + [tuple(range(K))[::-1], tuple((n - 1) * K + j for j in range(K))]; hb = mesh('grip', V, F, BLK, True, True)
with bm(hb) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
H.append(hb)
for s in (-1, 1): ax = np.array([0, -s * .22, -1.]); c = np.array([0, s * .1010, .040]); H.append(lathe('capsule', [(.0225, -.012), (.0262, -.002), (.0282, .008), (.0292, .017), (.0296, .022), (.0286, .0255), (.0255, .0265), (.0245, .0245), (.0120, .0238), (0, .0238)], c, 30, BLK, ax)); A_ = rot_to(ax); [H.append(lathe('hole', [(0, .0003), (.0016, .0003), (.0018, -.0004)][::-1], c + A_ @ np.array([math.cos(q) * r0, .0239, math.sin(q) * r0]), 6, PAD, ax)) for r0, m in ((0, 1), (.0068, 6), (.0135, 11)) for q in np.arange(m) / m * 2 * np.pi]
H.append(lathe('strain', [(.0100, 0), (.0100, .008), (.0082, .012), (.0076, .026), (.0060, .029)], (0, -.1235, .040), 14, RUB, (0, -1, .15)))
if __name__ == '__main__':
    log('頂點', sum(len(o.data.vertices) for o in P), sum(len(o.data.vertices) for o in H)); D = HERE + '/'
    if sys.argv[1] == 'bake':
        fl = []; J, A, B = prop('phone', P, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('handset', H)], floor=[], q=74, nq=76); drop(A) if len(J) > 1 else None; export('phone', [dict(o=J[0], name='booth'), dict(o=J[1], name='handset')])
    if sys.argv[1] == 'look':
        off = [copy(o) for o in H]; j = join(off, 'hs'); v = to_w(verts(j)); set_verts(j, to_b(v + np.array([-.135, .245, .125]))); drop(*H); shot(D + sys.argv[2], (0, .32, .2), [(0, .05, 1), (-.75, .15, 1), (.7, .25, 1)], 2.2, size=560, spp=16)
        shot(D + sys.argv[2] + 'b', (0, .2, .15), [(-.35, .12, 1), (.35, -.2, 1), (.45, .3, 1)], 1.05, size=560, spp=16)
