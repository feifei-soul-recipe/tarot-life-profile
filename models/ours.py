"""我們這邊：後門的燈、三個塑膠籃、布告欄、信箱、貓的碟子、掃把、鐵桶。座標就是巷子的座標"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
GY, ZW = -1.02, -1.905; D = HERE + '/'; rng = np.random.default_rng(14); reset()
GRN = painted('grn', '#27463f', '#5b5a55', rough=.30, r=.0024, wear=.9); WHI = painted('whi', '#d9d6c8', '#3b3a38', rough=.26, r=.002, wear=.7); IRON = painted('iron', '#33312f', '#6a625a', rough=.52, r=.002, wear=.8); ST = steel('steel', '#a9adad', .32, 'n', dirt=1.3); GAL = steel('gal', '#9da3a3', .44, 'n', dirt=1.7); ALU = steel('alu', '#b9bdbc', .36, 'x', dirt=1.4); BRS = steel('brs', '#b08a4a', .28, 'n', dirt=1.4); POR = plastic('por', '#e6e2d6', .22, r=.001); RUB = rubber('rub'); BLK = plastic('blk', '#17191b', .36, r=.0014); CASE = painted('case', '#9da39f', '#77756e', rough=.44, r=.003, wear=.7, peel=.7, dirt=1.4)
RED = painted('mred', '#8c2417', '#6a5a50', rough=.28, r=.0026, wear=1.0, peel=.9, dirt=1.0); PVC = plastic('pvc', '#8f938c', .44, r=.003, dirt=1.8); NEU = plastic('neu', '#8a8a8a', .46, r=.0022, dirt=1.7, scuff=1.6); WD = wood('wd', '#6d5236', '#3a2817', 'x', .72, r=.003); WY = wood('wy', '#6d5236', '#3a2817', 'y', .72, r=.003); BAM = wood('bam', '#a48a55', '#6a5230', 'y', .5, r=.002); BRI = plastic('bri', '#2f6a55', .6, r=.0006, dirt=1.4); PAP = plastic('pap', '#cdc6b2', .9, r=.0006, dirt=.6, scuff=0); TIN = painted('tin', '#5a6b66', '#6d5140', rough=.42, r=.002, wear=.8, peel=1.0, dirt=1.3); KIB = plastic('kib', '#7a4a26', .85, r=.0008, dirt=.4); BLUE = painted('blue', '#23407a', '#2a2a2c', rough=.25, r=.0012, wear=.9, peel=.5); CLO = plastic('clo', '#8a8f8c', .95, r=.001, dirt=1.6, scuff=0); WAT = plastic('wat', '#0e1416', .10, r=.0001, dirt=0, scuff=0)
def cork():
    m = Mat('cork'); w = m.w(); n = m.noise(60, 5, .7); g = m.voro(240); c = m.mix(n * .6 + g * .8, '#5c3d22', '#a17a4c'); c = m.mix(m.noise(7, 3).step(.55, .75) * .35, c, '#6b4b30'); c = m.mix((1 - m.ao(.05)) * .7, c, '#20150c'); m.done(col=c, rough=.92, height=n * .0012 - g.step(.12, .0) * .0010); return m.m
CORK = cork()
P = []; add = lambda *o: P.extend(o)
def tl(o, t): set_verts(o, to_b(to_w(verts(o)) + np.array(t))); return o
def screw(x, y, z, ax='z', s=1.0, m=None): return lathe('screw', [(0, .0020 * s), (.0042 * s, .0017 * s), (.0053 * s, 0)][::-1], (x, y, z), 8, m or ST, ax)
NZ = (0, 0, -1)
def rod(name, a, b, r, m, k=7): return tube(name, [a, b], r, k, m)
# ---- 後門的燈
def barn(x, y, z, R, zw, L):
    k = R / .1135; L += [lathe('shade', [(.026, .118 * k), (.028, .100 * k), (.045, .090 * k), (.062 * k, .070 * k), (.096 * k, .030 * k), (.1105 * k, .010 * k), (.1135 * k, .004), (.1135 * k, .0005), (.1115 * k, -.0010), (.1095 * k, .0005)], (x, y, z), 48, GRN), lathe('inner', [(.1095 * k, .0005), (.1090 * k, .0060), (.094 * k, .0270 * k), (.060 * k, .0640 * k), (.040 * k, .0770 * k), (.026, .0815 * k), (0, .0820 * k)], (x, y, z), 48, WHI), lathe('neck', [(0, .034), (.0185, .034), (.0215, .029), (.0215, .008), (.0270, .004), (.0280, -.006)], (x, y + .118 * k, z), 22, IRON), lathe('socket', [(.0190, .088 * k), (.0205, .080 * k), (.0205, .052 * k), (.0180, .046 * k), (.0150, .046 * k)], (x, y, z), 20, POR)]
    s = 1 if zw > z else -1; top = y + .118 * k + .034; h = abs(zw - z); t = np.linspace(0, 1, 20) * math.pi / 2; rr = min(.10, h * .4); g = [(x, top - .004, z)] + [(x, top + .02 + math.sin(a) * rr, z + s * rr * (1 - math.cos(a))) for a in t] + [(x, top + .02 + rr, zw - s * .004)]; L += [tube('goose', spline(g, 40), .0110, 12, IRON), lathe('flange', [(.0140, .018), (.0170, .013), (.0460, .010), (.0500, .005), (.0500, 0)], (x, top + .02 + rr, zw - s * .003), 26, IRON, (0, 0, -s))]
    for a in range(3): q = a * 2.094 + .5; L.append(screw(x + math.cos(q) * .034, top + .02 + rr + math.sin(q) * .034, zw - s * .0135, (0, 0, -s), 1.2))
    L.append(tube('cord', spline([(x + .012, top + .02 + rr + .045, zw - s * .006), (x + .012, top + .02 + rr + .16, zw - s * .010), (x + .03, top + .02 + rr + .26, zw - s * .006)], 12), .0040, 6, RUB))
barn(4.90, 1.42, -2.28, .182, ZW, P)
# ---- 塑膠籃：只烘一個，三個共用；底是格子、四面是直條和橫條、短邊有提把
def crate():
    L = []; W, Dp, H = .270, .181, .190; b = lambda n, x0, y0, z0, x1, y1, z1, e=.0022: L.append(box(n, (min(x0, x1), y0, min(z0, z1)), (max(x0, x1), y1, max(z0, z1)), e, 1, NEU))
    for i in range(12): x = -W + .030 + i * (2 * W - .060) / 11; b('fl', x - .0055, .0050, -Dp + .006, x + .0055, .0120, Dp - .006, .0012)
    for i in range(8): z = -Dp + .026 + i * (2 * Dp - .052) / 7; b('fl', -W + .006, .0035, z - .0050, W - .006, .0105, z + .0050, .0012)
    for sx in (-1, 1):
        for sz in (-1, 1): b('post', sx * (W - .0009), .001, sz * (Dp - .0009), sx * (W - .030), H - .004, sz * (Dp - .013)); b('post', sx * (W - .0009), .001, sz * (Dp - .0125), sx * (W - .013), H - .004, sz * (Dp - .030))
    for y0, y1, t in ((0, .024, .0125), (.064, .080, .0095), (.116, .132, .0095), (.164, .190, .0155)):
        for s in (-1, 1): e = .0045 if t > .015 else 0; b('band', -W - e, y0, s * (Dp + e), W + e, y1, s * (Dp + e - t)); b('band', s * (W + e), y0, -Dp - e + t, s * (W + e - t), y1, Dp + e - t)
    for i in range(12): x = -W + .044 + i * (2 * W - .088) / 11; [b('rib', x - .0038, .020, s * (Dp - .0015), x + .0038, .168, s * (Dp - .0085), .0010) for s in (-1, 1)]
    for i in range(8):
        z = -Dp + .040 + i * (2 * Dp - .080) / 7; hi = .168 if abs(z) > .062 else .120; [b('rib', s * (W - .0015), .020, z - .0038, s * (W - .0085), hi, z + .0038, .0010) for s in (-1, 1)]
    for s in (-1, 1): [b('hand', s * W, .128, q * .056, s * (W - .0115), .168, q * .064) for q in (-1, 1)]; b('hand', s * (W + .002), .160, -.058, s * (W - .017), .172, .058, .004)
    return L
CR = crate()
# ---- 布告欄：木框（接角的地方看得到縫）、軟木板、斜的鐵皮小屋頂、一盞小燈
bx0, bx1, by0, by1 = -3.02, -2.22, .06, .98; F = .03; add(box('cork', (bx0 + .005, by0 + .005, ZW - .0299), (bx1 - .005, by1 - .005, ZW - .004), 0, 1, CORK))
for x0, x1 in ((bx0 - F, bx0 + .012), (bx1 - .012, bx1 + F)): add(box('jamb', (x0, by0 - F, ZW - .050), (x1, by1 + F, ZW), .0045, 2, WY))
for y0, y1 in ((by0 - F, by0 + .012), (by1 - .012, by1 + F)): add(box('rail', (bx0 + .0125, y0 + .0008, ZW - .0485), (bx1 - .0125, y1 - .0008, ZW), .0045, 2, WD))
for x in (bx0 - F + .021, bx1 + F - .021):
    for y in (by0 - F + .021, by1 + F - .021): add(screw(x, y, ZW - .050, NZ, 1.0, BRS))
xa, xb = bx0 - .11, bx1 + .11; nw = 27
def roof(u, v): x = xa + (xb - xa) * u; return x, by1 + .150 - .070 * v + .0062 * np.cos(u * nw * 2 * np.pi), ZW - .002 - .262 * v
rf = grid('roof', nw * 5, 2, roof, TIN); mod(rf, 'SOLIDIFY', thickness=.0018); apply(rf); add(rf)
for x in (bx0 + .03, bx1 - .03): add(poly('brk', [(ZW, by1 + .040), (ZW, by1 + .138), (ZW - .235, by1 + .076), (ZW - .235, by1 + .062)], .022, 0, .002, 1, WY)); q = P[-1]; v = to_w(verts(q)); set_verts(q, to_b(np.stack([x - .011 + v[:, 2], v[:, 1], v[:, 0]], 1))); bmq = q
for o in [o for o in P if o.name.startswith('brk')]:
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
add(box('purl', (xa + .03, by1 + .066, ZW - .246), (xb - .03, by1 + .082, ZW - .226), .002, 1, WD), lathe('bs', [(.0060, .072), (.0070, .060), (.0140, .052), (.0190, .042), (.0420, .010), (.0525, .003), (.0520, 0), (.0500, .002), (.0180, .034), (0, .036)], (-2.62, by1 + .012, ZW - .185), 26, IRON), rod('bst', (-2.62, by1 + .080, ZW - .185), (-2.62, by1 + .112, ZW - .185), .0050, IRON))
# ---- 信箱：鐵皮摺的箱子（上面是空的，蓋子掀起來看得到裡面）、投信口、壓出來的信封、鎖
mx, my = .755, .40; mb = box('mbox', (mx - .115, my - .140, ZW - .125), (mx + .115, my + .104, ZW - .001), .009, 3, RED); cut(mb, box('h', (mx - .1115, my - .134, ZW - .1215), (mx + .1115, my + .2, ZW - .006), .004, 1, RED)); cut(mb, box('h', (mx - .082, my + .046, ZW - .2), (mx + .082, my + .066, ZW - .11), .003, 2, RED)); add(mb)
hd = grid('mhood', 18, 6, lambda u, v: (mx - .090 + .180 * u, my + .083 - .013 * v - .006 * v ** 3, ZW - .1245 - .0190 * np.sin(v * 1.9)), RED); mod(hd, 'SOLIDIFY', thickness=.0018); apply(hd); add(hd)
add(poly('mpan', rrect(.196, .150, .008, 5, (mx, my - .052)), .0030, ZW - .1270, .0016, 1, RED, holes=[rrect(.184, .138, .006, 4, (mx, my - .052))[::-1]]))
ey = my - .040; ew, eh = .092, .058; add(poly('env', rrect(ew, eh, .003, 3, (mx, ey)), .0026, ZW - .1272, .0010, 1, RED)); add(tube('envl', [(mx - ew / 2 + .004, ey + eh / 2 - .004, ZW - .1274), (mx, ey - .004, ZW - .1280), (mx + ew / 2 - .004, ey + eh / 2 - .004, ZW - .1274)], .0011, 5, RED)); [add(tube('envl', [(mx + s * (ew / 2 - .004), ey - eh / 2 + .004, ZW - .1274), (mx + s * .013, ey + .002, ZW - .1278)], .0010, 5, RED)) for s in (-1, 1)]
add(lathe('mlk', [(0, .0070), (.0085, .0070), (.0100, .0055), (.0120, .0010), (.0122, 0)][::-1], (mx, my - .108, ZW - .1250), 20, BRS, NZ), box('mlh', (mx - .0010, my - .1130, ZW - .1326), (mx + .0010, my - .1030, ZW - .1318), 0, 1, BLK))
for s in (-1, 1): [add(lathe('riv', [(0, .0016), (.0026, .0012), (.0032, 0)][::-1], (mx + s * .115, my + y, ZW + z), 8, RED, (s, 0, 0))) for y in (-.120, -.040, .050) for z in (-.105, -.020)]
pp = lambda u, v: (mx + .040 - .088 * u + .003 * v, my + .058 - .004 * v - .034 * v ** 2.0 + .0016 * np.sin(u * 7), ZW - .098 - .066 * v + .012 * v ** 3)
pq = grid('note', 6, 9, pp, PAP); mod(pq, 'SOLIDIFY', thickness=.0006); apply(pq); add(pq)
LID = []; prof = [(ZW - .001, .1050), (ZW - .001, .1290), (ZW - .030, .1300), (ZW - .1400, .1190), (ZW - .1435, .1150), (ZW - .1435, .0985), (ZW - .1415, .0985), (ZW - .1410, .1130), (ZW - .1385, .1165), (ZW - .030, .1270), (ZW - .0035, .1262), (ZW - .0035, .1050)]; ld = poly('mlid', [(z, my + y) for z, y in prof], .252, 0, .0005, 1, RED); v = to_w(verts(ld)); set_verts(ld, to_b(np.stack([mx - .126 + v[:, 2], v[:, 1], v[:, 0]], 1)))
with bm(ld) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
LID.append(ld)
for s in (-1, 1): q = poly('mls', [(ZW - .001, my + .100), (ZW - .001, my + .1285), (ZW - .030, my + .1290), (ZW - .1395, my + .1180), (ZW - .1428, my + .1140), (ZW - .1428, my + .0985)], .0020, 0, 0, 1, RED); v = to_w(verts(q)); set_verts(q, to_b(np.stack([mx + s * .1250 - .001 + v[:, 2], v[:, 1], v[:, 0]], 1))); LID.append(q)
for q in LID[1:]:
    with bm(q) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
LID.append(lathe('mhg', [(0, -.105), (.0036, -.105), (.0036, .105), (0, .105)], (mx, my + .106, ZW - .004), 10, ST, 'x'))
# ---- 貓的碟子：白搪瓷、藍邊，剩幾顆乾糧
sc = (-.18, -.908, -2.19); add(lathe('sau', [(0, .0030), (.026, .0030), (.030, .0010), (.032, .0010), (.034, .0040), (.050, .0150), (.0548, .0172)], sc, 40, WHI), lathe('sauin', [(.0540, .0184), (.0500, .0166), (.0340, .0066), (.0280, .0052), (0, .0050)], sc, 40, WHI), ring('saur', (sc[0], sc[1] + .0178, sc[2]), .0545, .0014, 'y', 44, 6, BLUE))
for i in range(11): a = 2.2 + rng.uniform(-1.0, 1.0); r = rng.uniform(.026, .042); add(blob('kib', (sc[0] + math.cos(a) * r, sc[1] + .0088 + max(0, r - .034) * .6, sc[2] + math.sin(a) * r), (.0034 + .001 * rng.random(), .0026, .0032), 7, KIB))
# ---- 掃把：竹柄、綠色的毛，靠著牆
b0, b1 = np.array([6.56, GY + .150, -2.135]), np.array([6.68, .420, ZW - .020]); u_ = (b1 - b0) / np.linalg.norm(b1 - b0); L_ = np.linalg.norm(b1 - b0); t = np.linspace(0, 1, 40); r = .0112 + .0016 * np.exp(-((t * 7 % 1 - .5) / .035) ** 2); add(tube('stick', b0[None] + (b1 - b0)[None] * t[:, None], r, 10, BAM)); add(lathe('stcap', [(.0120, 0), (.0135, .004), (.0135, .020), (.0100, .028), (0, .030)], b1 - u_ * .012, 14, BLK, tuple(u_)))
side = np.cross(u_, [0, 0, 1.]); side /= np.linalg.norm(side); fw = np.cross(side, u_); hb = b0 - u_ * .004
def cap(u, v): a = u * 2 * np.pi; w = .020 + .095 * v ** .8; d = .016 + .012 * v; q = hb[:, None] - u_[:, None] * (v * .060 - .012) + side[:, None] * (np.cos(a) * w) + fw[:, None] * (np.sin(a) * d); return q[0], q[1], q[2]
cp = grid('bcap', 26, 5, cap, GRN, wrap_u=True); add(cp)
for i in range(74):
    s = (i % 25 / 24 - .5) * 2; lyr = (i // 25 - 1); q0 = hb - u_ * .046 + side * s * .100 + fw * lyr * .010; ln = .118 + .018 * rng.random(); q1 = q0 - u_ * ln + side * (s * .034 + rng.uniform(-.008, .008)) + fw * (lyr * .010 - .010 + rng.uniform(-.004, .004)); q1[1] = max(q1[1], GY + .003); mid = (q0 + q1) / 2 + fw * rng.uniform(-.003, .003); add(tube('bri', [q0, mid, q1], [.0046, .0042, .0026], 4, BRI, caps=False))
# ---- 鐵桶：捲邊、一圈一圈的筋、提把垂在一邊，桶口搭一條抹布，裡面積了雨
kx, kz = 6.98, -2.18; add(lathe('buck', [(0, .010), (.090, .010), (.092, 0), (.095, 0), (.0965, .012), (.1040, .070), (.1060, .072), (.1060, .078), (.1045, .080), (.1130, .150), (.1150, .152), (.1150, .158), (.1135, .160), (.1235, .236), (.1270, .238), (.1280, .243), (.1260, .247), (.1225, .245), (.1210, .238), (.1120, .160), (.1090, .140)], (kx, GY, kz), 44, GAL), lathe('bwat', [(.1125, .162), (.05, .1615), (0, .1615)][::-1], (kx, GY, kz), 36, WAT))
for s in (-1, 1): add(box('bear', (kx + s * .1255 - .004, GY + .195, kz - .016), (kx + s * .1255 + .004, GY + .240, kz + .016), .003, 1, GAL), lathe('brv', [(0, .004), (.004, .003), (.005, 0)][::-1], (kx + s * .1295, GY + .207, kz + .008), 8, GAL, (s, 0, 0)))
a = np.linspace(0, math.pi, 27); hq = np.stack([kx + np.cos(a) * .131, GY + .226 - np.sin(a) * .060, kz - .012 - np.sin(a) * .1255], 1); add(tube('bail', hq, .0032, 7, GAL)); m_ = hq[10:17]; add(tube('grip', m_, .0085, 9, WD))
def rag(u, v):
    a = .15 + 1.0 * u + .10 * np.sin(v * 5); s = (v - .42) * .26; r = np.where(s < 0, .1085 + .030 * (1 + s / .11) - .012 * (s < -.10), .1300 + .010 * np.sin(np.clip(s / .15, 0, 1) * 3.1)); y = np.where(s < 0, .2505 + s * .92, .2505 - np.maximum(0, s) * 1.0); k = np.clip(np.abs(s) / .03, 0, 1); r = np.where(s < 0, .1085 + (y - .140) * .128 - .007, r); r = r * k + .1285 * (1 - k); r = r + np.where(s < 0, .0022 * np.sin(u * 17) - .002, .0055 * np.sin(u * 17 + v * 2)) * np.clip(np.abs(s) / .06, 0, 1); y = y + .003 * (1 - k); return kx + np.cos(a) * r, GY + y, kz + np.sin(a) * r
rg = grid('rag', 26, 26, rag, CLO); mod(rg, 'SOLIDIFY', thickness=.0022); apply(rg); add(rg)
if __name__ == '__main__':
    import collections
    c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in P + LID + CR]; log(sum(c_.values()), c_.most_common(30))
    if sys.argv[1] == 'look':
        [tl(o, (5.98, GY, -2.18)) for o in CR]; V_ = {'a': ((.755, .41, ZW - .06), [(.40, .30, -1)], .78), 'b': ((6.35, -.72, -2.15), [(.25, .45, -1)], 1.75), 'c': ((-2.62, .60, ZW), [(.30, .10, -1)], 1.75), 'd': ((4.90, 1.56, -2.15), [(.7, -.15, -1)], .95), 'e': ((-1.92, -.45, ZW), [(.35, .15, -1)], 1.5), 'f': ((-.18, -.90, -2.19), [(.25, .8, -1)], .26), 'g': ((6.95, -.88, -2.18), [(-.3, .65, -1)], .70)}; w_ = sys.argv[3]
        for i, k in enumerate(w_): at, dr, d = V_[k]; shot(D + sys.argv[2] + str(i), at, dr, d, size=520, spp=10)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; W_ = Image.new('RGB', (520 * len(im), 520)); [W_.paste(q, (520 * i, 0)) for i, q in enumerate(im)]; W_.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'bake':
        for o in P + LID + CR:
            n_ = o.name.split('.')[0]
            if n_ in ('roof', 'cork'): dense(.5, o)
            elif n_ in ('jamb', 'rail', 'buck', 'purl', 'brk'): dense(.75, o)
            elif n_ in ('env', 'mpan', 'mbox', 'mlid', 'mhood', 'sau', 'sauin', 'kib', 'mlk'): dense(1.6, o)
            elif n_ in ('fl', 'bri'): dense(.55, o)
        [tl(o, (0, 6, 0)) for o in LID]; [tl(o, (0, GY, -9)) for o in CR]
        fl = [grid('floor', 2, 2, lambda u, v: (-9 + u * 18, GY + 0 * u, -13 + 11.2 * v), None), grid('wall', 2, 2, lambda u, v: (-9 + u * 18, GY + 7 * v, ZW + .09 + 0 * u), None, flip=True)]
        J, A, B = prop('ours', P, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('mailid', LID), ('crate', CR)], floor=fl, q=74, nq=76, margin=.0018); tl(J[1], (0, -6, 0)); tl(J[2], (0, -GY, 9))
        c0 = J[2]; T_ = lambda q, col: set_attr(q, 'tint', np.tile(np.array(col), (len(q.data.vertices), 1))); R_, B_ = (.70, .335, .26), (.27, .44, .57); C1, C2, C3 = copy(c0), copy(c0), copy(c0); T_(C1, R_); T_(C2, B_); T_(C3, R_); tl(C1, (5.98, GY, -2.18)); tl(C2, (5.992, GY + .20, -2.18)); tl(C3, (6.004, GY + .40, -2.18)); S2 = join([C1, C2], 'crates')
        export('ours', [dict(o=J[0], name='ours'), dict(o=J[1], name='mailid'), dict(o=S2, name='crates'), dict(o=C3, name='crate')])
