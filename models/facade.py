"""對面牆上的東西：電表箱、21 號的紅鐵門、門牌、冷氣、轉角的圓鏡、車庫鐵捲門的底桿。座標就是巷子的座標"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
GY, ZB = -1.02, -7.9; D = HERE + '/'
rng = np.random.default_rng(21); reset()
GREY = painted('grey', '#8f9694', '#6b6d6b', rough=.40, r=.0024, wear=1.0, peel=.9); RED = painted('dred', '#7a231b', '#5f5850', rough=.34, r=.0028, wear=1.1, peel=1.0, dirt=1.2); CASE = painted('case', '#bdbcb0', '#77756e', rough=.44, r=.003, wear=.7, peel=.7, dirt=1.4); ORG = painted('org', '#c4561c', '#9a948a', rough=.32, r=.003, wear=.8, peel=.8); ST = steel('steel', '#a9adad', .32, 'n', dirt=1.3); GAL = steel('gal', '#9da3a3', .46, 'n', dirt=1.6); ALU = steel('alu', '#b9bdbc', .36, 'x', dirt=1.4); BRS = steel('brs', '#b08a4a', .26, 'n', dirt=1.5); BLK = plastic('blk', '#17191b', .36, r=.0014); FIN = steel('fin', '#7f8687', .5, 'y', dirt=1.8); RUB = rubber('rub'); PVC = plastic('pvc', '#b8b6a8', .46, r=.002, dirt=1.6); FOAM = plastic('foam', '#d0cbbb', .85, r=.004, dirt=1.6, grain=1.4); ENA = painted('ena', '#12544c', '#3b3a38', rough=.24, r=.0014, wear=.8, peel=.4); YEL = plastic('yel', '#d9a520', .4, r=.0004); COP = steel('cop', '#a5643a', .4, 'n', dirt=1.5)
P = []; add = lambda *o: P.extend(o)
def tl(o, t): set_verts(o, to_b(to_w(verts(o)) + np.array(t))); return o
def screw(x, y, z, ax='z', s=1.0, m=None): return lathe('screw', [(0, .0020 * s), (.0042 * s, .0017 * s), (.0053 * s, 0)][::-1], (x, y, z), 8, m or ST, ax)
def bolt(x, y, z, ax='z', s=1.0, m=None): c = np.array([x, y, z]); a = np.array([0, 0, 1.] if ax == 'z' else [1., 0, 0] if ax == 'x' else [0, 1., 0]); return [lathe('washer', [(0, .0016 * s), (.0110 * s, .0016 * s), (.0116 * s, 0)][::-1], c, 14, m or ST, ax), lathe('bolt', [(0, .0068 * s), (.0052 * s, .0068 * s), (.0066 * s, .0052 * s), (.0066 * s, .0012 * s)][::-1], c, 6, m or ST, ax)]
def panel(name, cx, cy, w, h, z0, th, m, r=.006, e=.0012, holes=(), seg=1): return poly(name, rrect(w, h, r, 5, (cx, cy)), th, z0, e, seg, m, holes=holes)
def hole(cx, cy, w, h, r=.004): return rrect(w, h, r, 4, (cx, cy))[::-1]
# ---- 電表箱：箱子、遮雨的簷、裡面的開關和線；門是另外一塊
ex, ey = .86, .22; z1 = ZB + .13
bx = box('mbox', (ex - .012, ey - .012, ZB + .001), (ex + .322, ey + .432, z1), .005, 2, GREY); cut(bx, box('h', (ex + .004, ey + .004, ZB + .012), (ex + .306, ey + .416, z1 + .05), .002, 1, GREY)); add(bx)
rf = poly('eaves', [(ZB, ey + .428), (ZB, ey + .448), (z1 + .030, ey + .436), (z1 + .030, ey + .428), (z1 + .024, ey + .428), (z1 + .024, ey + .432)], .356, 0, .0012, 1, GREY); v = to_w(verts(rf)); set_verts(rf, to_b(np.stack([ex - .023 + v[:, 2], v[:, 1], v[:, 0]], 1)))
with bm(rf) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
add(rf); add(box('rail', (ex + .03, ey + .335, ZB + .012), (ex + .28, ey + .370, ZB + .020), .001, 1, ST))
for i in range(5): xx = ex + .048 + i * .044; add(box('brk', (xx, ey + .305, ZB + .018), (xx + .040, ey + .400, ZB + .066), .003, 2, BLK), box('lev', (xx + .013, ey + .342, ZB + .062), (xx + .027, ey + .368, ZB + .078), .003, 1, YEL if i == 0 else BLK)); [add(screw(xx + .02, yy, ZB + .066, s=.6)) for yy in (ey + .316, ey + .389)]
for i, c_ in enumerate((RUB, YEL, RUB, COP)): x0 = ex + .068 + i * .044; add(tube('wire', spline([(x0, ey + .305, ZB + .04), (x0, ey + .285, ZB + .045), (ex + .286 - i * .005, ey + .245, ZB + .030), (ex + .290 - i * .006, ey + .10, ZB + .026), (ex + .285 - i * .006, ey + .005, ZB + .026)], 22), .0030, 6, c_))
for sy in (.05, .37): add(lathe('hinge', [(0, -.020), (.0058, -.020), (.0058, .020), (0, .020)], (ex + .000, ey + sy, z1 + .003), 12, ST))
# 門（自己的座標：左下角的轉軸是 0，往 x 開）
MD = []; dw, dh = .30, .41; dr = panel('mdoor', dw / 2, dh / 2, dw, dh, -.0045, .009, GREY, .008, .0026, holes=[hole(.150, .240, .214, .252, .012)], seg=2); MD.append(dr); MD.append(poly('fold', rrect(dw - .022, dh - .022, .008, 5, (dw / 2, dh / 2)), .010, -.0125, .001, 1, GREY, holes=[hole(dw / 2, dh / 2, dw - .030, dh - .030, .006)]))
MD += [poly('gsk', rrect(.232, .270, .016, 6, (.150, .240)), .0052, .0040, .0018, 2, BLK, holes=[hole(.150, .240, .206, .244, .010)]), panel('mbed', .150, .240, .222, .260, -.0030, .0012, BLK, .006, 0)]
for sx in (-1, 1):
    for sy in (-1, 1): MD.append(screw(.150 + sx * .1095, .240 + sy * .1285, .0092, s=.62))
MD += [lathe('lk', [(0, .0120), (.0105, .0120), (.0125, .0100), (.0130, .0010), (.0150, .0010), (.0152, 0)][::-1], (.276, .055, .0045), 20, ST, 'z'), box('lkh', (.2748, .0485, .0162), (.2772, .0615, .0168), 0, 1, BLK), box('grip', (.266, .150, .0040), (.286, .215, .0110), .0035, 2, ST)]
for i in range(6): MD.append(box('slit', (.060 + i * .030, .030, .0035), (.080 + i * .030, .046, .0085), .0028, 1, GREY))
tr_ = np.array([(.150 + .034 * math.cos(a), .070 + .034 * math.sin(a)) for a in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189)]); bl = [(.158, .092), (.140, .068), (.149, .067), (.143, .050), (.161, .074), (.152, .075)][::-1]
tr2 = resample(tr_, 24, True); MD += [poly('tri', [tuple(q) for q in tr2], .0008, .0044, 0, 1, YEL), poly('bolt_', bl, .0007, .0050, 0, 1, BLK)]
# 往下接到地裡的管子
xp = ex + .06; add(tube('cond', [(xp, ey - .010, ZB + .032), (xp, -.4, ZB + .032), (xp, GY + .01, ZB + .032)], .0135, 14, GAL), lathe('cg', [(.0140, .012), (.0205, .010), (.0205, -.012), (.0165, -.020), (.0138, -.022)], (xp, ey - .012, ZB + .032), 16, GAL))
for yy in (-.02, -.50, -.90): add(tube('strap', np.array([(xp - .030, yy, ZB + .002), (xp - .017, yy, ZB + .006)] + [(xp + math.cos(a) * .0155, yy, ZB + .032 + math.sin(a) * .0155) for a in np.linspace(math.pi, 0, 9)] + [(xp + .017, yy, ZB + .006), (xp + .030, yy, ZB + .002)]), .0022, 6, GAL, shape=None), screw(xp - .026, yy, ZB + .004), screw(xp + .026, yy, ZB + .004))
# ---- 21 號：兩扇鐵門，壓出來的框，銅門環、鎖、上下的鉸鍊
for s, a, b_ in ((-1, -.498, -.003), (1, .003, .498)):
    y0, y1 = GY + .028, 1.148; w = b_ - a; cx = (a + b_) / 2; lf = panel('leaf', cx, (y0 + y1) / 2, w, y1 - y0, ZB - .050, .034, RED, .004, .0034, seg=2); add(lf)
    for q0, q1 in ((-.915, -.330), (-.250, .360), (.440, 1.080)):
        cy, h = (q0 + q1) / 2, q1 - q0; add(poly('mould', rrect(w - .080, h, .012, 5, (cx, cy)), .0100, ZB - .0170, .0040, 1, RED, holes=[hole(cx, cy, w - .118, h - .038, .006)]), poly('field', rrect(w - .170, h - .090, .010, 5, (cx, cy)), .0060, ZB - .0170, .0045, 1, RED))
        n_ = 4
        for i in range(n_): add(lathe('stud', [(.0095, 0), (.0078, .0045), (0, .0070)], (cx + (i - (n_ - 1) / 2) * .090, cy, ZB - .0112), 12, BRS, 'z'))
    kx = b_ - .052 if s < 0 else a + .052; add(lathe('kp', [(0, .0085), (.012, .0085), (.018, .0060), (.030, .0045), (.034, .0020), (.0345, 0)][::-1], (kx, .035, ZB - .0165), 28, BRS, 'z'), lathe('kn', [(0, .0240), (.0060, .0235), (.0090, .0190), (.0090, .0070)][::-1], (kx, .035, ZB - .0165), 16, BRS, 'z'), ring('kr', (kx, -.004, ZB + .0055), .0360, .0042, 'z', 36, 8, BRS))
    for yy in (-.80, .05, .92): add(lathe('hg', [(0, -.045), (.0085, -.045), (.0095, -.042), (.0095, .042), (.0085, .045), (0, .045)], (a + .004 if s < 0 else b_ - .004, yy, ZB - .012), 12, ST))
add(box('astr', (-.020, GY + .030, ZB - .0175), (.012, 1.146, ZB - .0115), .0025, 1, RED), panel('lockp', -.052, -.110, .042, .118, ZB - .0165, .0040, BRS, .010, .0012), lathe('cyl', [(0, .0110), (.0085, .0110), (.0105, .0085), (.0108, .0030)][::-1], (-.052, -.088, ZB - .0165), 18, BRS, 'z'), box('kh', (-.0530, -.0940, ZB - .0060), (-.0510, -.0820, ZB - .0053), 0, 1, BLK), box('sill', (-.497, GY + .001, ZB - .055), (.497, GY + .026, ZB + .004), .003, 1, ST))
# ---- 門牌
add(poly('plate', rrect(.214, .124, .012, 6, (.95, .805)), .0072, ZB + .0055, .0026, 2, ENA));
for sx in (-1, 1): add(*bolt(.95 + sx * .0985, .805, ZB + .0125, s=.52))
for sx in (-1, 1): add(lathe('sp', [(0, .006), (.006, .006), (.006, 0)][::-1], (.95 + sx * .0985, .805, ZB), 10, ST, 'z'))
# ---- 冷氣：外機，圓的風扇罩、葉片、側面的格柵、包著的銅管、三角架
ax0, ax1, ay0, ay1, az0, az1 = 5.14, 5.74, 1.30, 1.80, ZB + .035, ZB + .355
ac = box('ac', (ax0, ay0, az0), (ax1, ay1, az1), .014, 3, CASE); fc = (5.365, 1.555); FR = .185; cut(ac, lathe('h', [(0, -.10), (FR, -.10), (FR, .03), (0, .03)], (*fc, az1), 48, CASE, 'z')); add(ac, box('actop', (ax0 - .006, ay1 - .004, az0 - .004), (ax1 + .006, ay1 + .010, az1 + .008), .005, 2, CASE))
add(lathe('well', [(FR + .012, .0035), (FR + .004, .0050), (FR - .001, .0010), (FR - .003, -.095), (0, -.095)][::-1], (*fc, az1), 48, BLK, 'z'), lathe('motor', [(0, -.030), (.040, -.030), (.046, -.036), (.046, -.090)][::-1], (*fc, az1), 22, BLK, 'z'))
for k in range(4):
    a0 = k * math.pi / 2 + .35; nu, nv = 7, 7
    def blade(u, v, a0=a0): r = .040 + (FR - .058) * u; a = a0 + (v - .5) * (1.05 - .25 * u) + .35 * u; return fc[0] + np.cos(a) * r, fc[1] + np.sin(a) * r, az1 - .062 + (v - .5) * .046 * (1 - .35 * u)
    q = grid('fan', nu, nv, blade, BLK); mod(q, 'SOLIDIFY', thickness=.0018); apply(q); add(q)
for r in np.linspace(.030, FR + .002, 8): add(ring('gr', (*fc, az1 + .0085 - .0030 * (r / FR) ** 2), r, .0017, 'z', 40, 4, ST))
for k in range(8): a = k * math.pi / 4 + .2; add(tube('sp', [(fc[0] + math.cos(a) * r, fc[1] + math.sin(a) * r, az1 + .0065 - .0030 * (r / FR) ** 2) for r in (.026, .10, FR + .010)], .0020, 5, ST))
add(lathe('badge', [(0, .0135), (.020, .0130), (.026, .0105), (.0265, .0060)][::-1], (*fc, az1), 22, CASE, 'z'))
for i in range(15): yy = ay0 + .075 + i * .0245; add(box('lou', (5.590, yy, az1 - .002), (5.715, yy + .012, az1 + .0055), .003, 1, CASE))
for i in range(22): xx = ax0; yy = ay0 + .05 + i * .0185; add(box('lou2', (ax0 - .0045, yy, az0 + .05), (ax0 + .002, yy + .0085, az1 - .05), .002, 1, CASE))
for xx in (ax0 + .02, ax1 - .02):
    for yy in (ay0 + .025, ay1 - .03): add(screw(xx, yy, az1, s=1.2))
for xx in (5.22, 5.66):     # 三角架
    add(box('br1', (xx - .019, ay0 - .030, ZB), (xx + .019, ay0 - .002, ZB + .375), .003, 1, GAL), box('br2', (xx - .019, ay0 - .245, ZB), (xx + .019, ay0 - .010, ZB + .010), .003, 1, GAL)); st_ = tube('strut', [(xx, ay0 - .225, ZB + .012), (xx, ay0 - .022, ZB + .325)], .0085, 6, GAL); add(st_)
    for yy in (ay0 - .20, ay0 - .06): add(*bolt(xx, yy, ZB + .010, s=1.0))
    for zz in (ZB + .08, ZB + .31): add(lathe('rub', [(.016, -.006), (.018, 0), (.016, .004)], (xx, ay0 - .001, zz), 12, RUB))
hz = ZB + .045; add(tube('pipe', spline([(5.715, 1.42, az1 - .16), (5.765, 1.42, az1 - .17), (5.780, 1.38, az1 - .215), (5.775, 1.24, ZB + .092), (5.770, 1.05, ZB + .080), (5.765, .80, ZB + .076)], 34), .0165, 10, FOAM), tube('pipe2', spline([(5.715, 1.46, az1 - .16), (5.775, 1.46, az1 - .165), (5.795, 1.40, az1 - .215), (5.797, 1.22, ZB + .088), (5.795, 1.03, ZB + .074), (5.790, .78, ZB + .070)], 34), .0105, 8, FOAM))
for yy in (1.12, .92): add(tube('tie', np.array([(5.742, yy, ZB + .058), (5.750, yy, ZB + .098), (5.785, yy, ZB + .094), (5.812, yy, ZB + .058)]), .0022, 5, BLK))
add(lathe('gland', [(.030, .012), (.034, .008), (.036, 0)], (5.778, .786, ZB + .056), 18, FOAM, 'z')); add(tube('drain', spline([(5.200, ay0 + .006, az1 - .10), (5.198, ay0 - .035, az1 - .11), (5.205, 1.18, ZB + .10), (5.200, 1.06, ZB + .030), (5.212, .40, ZB + .026), (5.196, -.40, ZB + .026), (5.203, GY + .16, ZB + .026), (5.200, GY + .10, ZB + .045)], 60), .0088, 8, PVC))
for yy in (.85, .10, -.62): add(tube('clip', np.array([(5.182, yy, ZB + .003), (5.188, yy, ZB + .032), (5.203, yy, ZB + .040), (5.218, yy, ZB + .032), (5.224, yy, ZB + .003)]), .0024, 5, ST))
# ---- 圓鏡：外圈、罩子、背殼、從牆上伸出來的管子和夾具（鏡面另外畫）
mc = np.array([7.10, 1.62, ZB + .42]); mn = np.array([-.78, -.16, .60]); mn /= np.linalg.norm(mn); R = .29; mx = np.cross([0, 1, 0], mn); mx /= np.linalg.norm(mx); my = np.cross(mn, mx)
add(lathe('mshell', [(R - .002, .012), (R + .004, .020), (R + .020, .022), (R + .030, .014), (R + .032, .002), (R + .026, -.010), (R + .004, -.016), (R - .010, -.022), (.18, -.052), (.08, -.064), (0, -.066)], mc, 56, ORG, mn))
def hood(u, v): a = .30 + 2.54 * u; r = R + .030 + .004 * v; k = .125 * v * np.sin(np.clip((a - .30) / 2.54, 0, 1) * np.pi) ** .35; q = mc[None] + (np.ravel(np.cos(a) * r)[:, None] * mx + np.ravel(np.sin(a) * r)[:, None] * my + np.ravel(k)[:, None] * mn); return tuple(q[:, i].reshape(np.shape(u)) for i in range(3))
hd = grid('hood', 40, 5, hood, ORG); mod(hd, 'SOLIDIFY', thickness=.0026); apply(hd); add(hd)
bk = mc - mn * .064; wl = np.array([mc[0] + .10, mc[1] - .02, ZB]); arm = spline([wl, wl + [0, 0, .10], wl * .35 + bk * .65 + np.array([.01, 0, -.01]), bk - mn * .055], 26); add(tube('arm', arm, .0195, 14, GAL), lathe('fl', [(.020, .018), (.030, .012), (.062, .010), (.066, .006), (.066, 0)], wl + np.array([0, 0, .001]), 28, GAL, 'z'))
for k in range(4): a = k * math.pi / 2 + .785; add(*bolt(wl[0] + math.cos(a) * .047, wl[1] + math.sin(a) * .047, ZB + .011, s=.95))
add(lathe('boss', [(.034, 0), (.036, -.010), (.034, -.060), (.022, -.066)][::-1], bk, 22, GAL, mn)); u_ = bk - mn * .030
for s in (-1, 1): p0 = u_ + my * .018 * s; add(tube('ub', [p0 + mx * .046, p0 + mx * .046 - mn * .02, p0 - mx * .046 - mn * .02, p0 - mx * .046], .0040, 6, ST)); [add(lathe('nut', [(0, .008), (.0075, .008), (.0085, .006), (.0085, 0)][::-1], p0 + mx * .046 * q + mn * .004, 6, ST, mn)) for q in (-1, 1)]
# ---- 車庫：底桿、把手、鎖、兩邊的軌道
import trim; shutter_bar, shutter_rail = trim.make(GAL, ALU, ST, CASE, RUB, BLK, screw)
if __name__ == '__main__':
    shutter_bar(5.95, 7.00, ZB, 1, P); shutter_rail(5.95, 7.00, 1.26, ZB, 1, P)
    log('頂點', sum(len(o.data.vertices) for o in P), sum(len(o.data.vertices) for o in MD))
    import collections; c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in P + MD]; log(c_.most_common(40))
    if sys.argv[1] == 'count': sys.exit()
    if sys.argv[1] == 'look':
        [tl(o, (ex + .005, ey + .005, ZB + .137)) for o in MD]; w_ = sys.argv[3]
        if w_ == 'a': shot(D + sys.argv[2], (.60, .20, ZB), [(-.30, .10, 1)], 2.5, size=620, spp=12); shot(D + sys.argv[2] + 'b', (1.02, .43, ZB + .1), [(.35, .10, 1)], .80, size=620, spp=12)
        if w_ == 'b': shot(D + sys.argv[2], (5.45, 1.50, ZB + .2), [(-.55, -.25, 1)], 1.30, size=620, spp=12); shot(D + sys.argv[2] + 'b', (7.05, 1.62, ZB + .3), [(-.9, -.25, .9)], 1.35, size=620, spp=12)
    if sys.argv[1] == 'bake':
        [tl(o, (0, 5, 0)) for o in MD]
        for o in P:
            n_ = o.name.split('.')[0]
            if n_ in ('leaf', 'hood_', 'ac', 'actop', 'mbox', 'guide'): dense(.62, o)
            elif n_ in ('well', 'cond', 'drain', 'arm', 'sill', 'rubs', 'br1', 'br2'): dense(.5, o)
            elif n_ in ('plate', 'kp', 'kr', 'kn', 'lockp', 'cyl', 'brk', 'gr', 'lou'): dense(1.2, o)
        for o in MD: dense(1.4, o)
        fl = [grid('floor', 2, 2, lambda u, v: (-2 + u * 11, GY + 0 * u, ZB + 2 * v), None), grid('wall', 2, 2, lambda u, v: (-2 + u * 11, GY + 6 * v, ZB - .056 + 0 * u), None)]
        J, A, B = prop('facade', P, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('meter', MD)], floor=fl, q=74, nq=76, margin=.002); tl(J[1], (0, -5, 0)); export('facade', [dict(o=J[0], name='wall'), dict(o=J[1], name='meter')])
