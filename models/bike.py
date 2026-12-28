"""對面牆邊的淑女車：彎的車架、輻條、鏈條、煞車線、鈴鐺、車燈、後座架，座墊上套著紅白塑膠袋擋雨"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
GY, ZB = -1.02, -7.9; X, Z = -2.62, -7.56; D = HERE + '/'; rng = np.random.default_rng(31); reset(); U = rng.uniform
FR = painted('fr', '#2d5a50', '#6d6a62', rough=.24, r=.0016, wear=.9, peel=.5, dirt=1.2); CR = steel('cr', '#b7bbbc', .20, 'n', dirt=1.7); GAL = steel('gal', '#9aa0a0', .42, 'n', dirt=1.8); TY = rubber('ty', '#1a1918', .78, r=.0010); WALL = plastic('wall', '#a08a62', .7, r=.0010, dirt=1.6); BLK = plastic('blk', '#1a1b1c', .42, r=.0016, dirt=1.2); GRIP = rubber('grip', '#2b2320', .66, r=.0012); LEA = plastic('lea', '#241b16', .46, r=.003, dirt=1.0); REDR = plastic('redr', '#a8221a', .14, r=.0010, dirt=.6); ORG = plastic('org', '#c8781c', .16, r=.0010, dirt=.6); LENS = plastic('lens', '#d9dcd6', .10, r=.0012, dirt=.5); CHN = steel('chn', '#6a5a48', .46, 'n', dirt=2.4); CREAM = painted('cream', '#cbbf9e', '#6d6a62', rough=.26, r=.0014, wear=.7, dirt=1.2)
def stripes():
    m = Mat('bagm'); w = m.w(); n = m.noise(14, 4, .6); n2 = m.noise(70, 3); a = m.ao(.03); s = ((w[0] * 1.0 + n * .010) * 62).fract(); k = (s * -1 + .52).step(-.03, .03); c = m.mix(k, '#d8d2c8', '#c4414e'); c = m.mix(((1 - a) * 1.2).min(1) * .5, c, '#5a4a48'); m.done(col=c, rough=(n2 - .5) * .1 + .30, height=n * .0010 + m.beads(.0052, .34) * .9); return m.m
BAG = stripes()
P = []; add = lambda *o: P.extend(o)
p3 = lambda x, y, z=0.0: np.array([X + x, GY + y, Z + z])
def rod(name, a, b, r, m, k=8): return tube(name, [tuple(a), tuple(b)], r, k, m)
def curve(name, pts, r, m, k=8, n=18): return tube(name, spline([tuple(p) for p in pts], n), r, k, m)
R_, A, C, K = .3165, (-.52, .335), (.52, .335), (-.06, .285); P0, P1 = (-.205, .775), (.345, .80)      # 後軸、前軸、中軸；座管頂、頭管
ZA = (0, 0, 1)
# ---- 輪子
for i, (cx, cy) in enumerate((A, C)):
    c = tuple(p3(cx, cy)); add(lathe('tyre', [(R_ - .0150, -.0110), (R_ - .0080, -.0165), (R_ + .0040, -.0178), (R_ + .0110, -.0150), (R_ + .0155, -.0100), (R_ + .0168, -.0062), (R_ + .0152, -.0050), (R_ + .0184, -.0038), (R_ + .0186, -.0012), (R_ + .0168, 0), (R_ + .0186, .0012), (R_ + .0184, .0038), (R_ + .0152, .0050), (R_ + .0168, .0062), (R_ + .0155, .0100), (R_ + .0110, .0150), (R_ + .0040, .0178), (R_ - .0080, .0165), (R_ - .0150, .0110)][::-1], c, 56, TY, ZA))
    for s in (-1, 1): add(lathe('wall', [(R_ - .0065, .0171), (R_ - .0035, .0181), (R_ + .0010, .0184)][::-1] if s > 0 else [(R_ - .0065, -.0171), (R_ - .0035, -.0181), (R_ + .0010, -.0184)], c, 48, WALL, ZA))
    add(lathe('rim', [(R_ - .0310, 0), (R_ - .0300, -.0080), (R_ - .0240, -.0115), (R_ - .0140, -.0120), (R_ - .0130, -.0100), (R_ - .0130, .0100), (R_ - .0140, .0120), (R_ - .0240, .0115), (R_ - .0300, .0080), (R_ - .0310, 0)][::-1], c, 56, CR, ZA))
    add(lathe('hub', [(0, -.052), (.0055, -.052), (.0055, -.040), (.0085, -.0395), (.0085, -.034), (.0120, -.0330), (.0235, -.0320), (.0235, -.0290), (.0120, -.0275), (.0105, -.020), (.0105, .020), (.0120, .0275), (.0235, .0290), (.0235, .0320), (.0120, .0330), (.0085, .034), (.0085, .0395), (.0055, .040), (.0055, .052), (0, .052)][::-1], c, 18, CR, ZA))
    for j in range(28):
        a = j / 28 * 6.2832; s = 1 if j % 2 else -1; b = a + (1 if (j // 2) % 2 else -1) * 1.02; add(tube('spk', [tuple(p3(cx + math.cos(b) * .0212, cy + math.sin(b) * .0212, s * .0305)), tuple(p3(cx + math.cos(a) * (R_ - .029), cy + math.sin(a) * (R_ - .029), s * .002))], .00105, 3, CR)); add(rod('nip', p3(cx + math.cos(a) * (R_ - .030), cy + math.sin(a) * (R_ - .030), s * .002), p3(cx + math.cos(a) * (R_ - .043), cy + math.sin(a) * (R_ - .043), s * .0033), .0021, CR, 5))
    v = 1.9 + i; add(rod('valve', p3(cx + math.cos(v) * (R_ - .028), cy + math.sin(v) * (R_ - .028)), p3(cx + math.cos(v) * (R_ - .062), cy + math.sin(v) * (R_ - .062)), .0032, BLK, 7))
    # 擋泥板：弧形、兩邊往下捲；兩支支撐
    a0, a1 = ((.28, 3.30) if i == 0 else (.62, 2.75)); rr = R_ + .0360
    def fend(u, v, cx=cx, cy=cy, a0=a0, a1=a1): a = a0 + (a1 - a0) * u; b = (v - .5) * 2.5; r = rr + .0125 * (np.cos(b) - 1); return X + cx + np.cos(a) * r, GY + cy + np.sin(a) * r, Z + np.sin(b) * .0275
    f = grid('fend', 30, 7, fend, FR); mod(f, 'SOLIDIFY', thickness=.0018, offset=-1); apply(f); add(f)
    for a in ((a0 + .10, a0 + .55) if i == 0 else (a1 - .10, a1 - .62)):
        for s in (-1, 1): add(curve('stay', [p3(cx, cy, s * .046), p3(cx + math.cos(a) * .19, cy + math.sin(a) * .19, s * .040), p3(cx + math.cos(a) * (rr - .004), cy + math.sin(a) * (rr - .004), s * .0245)], .0019, CR, 5, 6))
# ---- 車架：兩支彎管、座管、後叉
def lug(a, r, l=.018): return blob('lug', tuple(a), (r, l, r), 12, FR)
add(rod('stube', p3(K[0], K[1]), p3(*P0), .0150, FR, 14)); hd = lambda t: p3(P1[0] + .062 * (1 - t) * 1.0 - .014, .665 + .165 * t)
add(rod('htube', hd(0), hd(1), .0185, FR, 16)); [add(lathe('cup', [(.0205, -.010), (.0225, -.007), (.0225, .006), (.0190, .010)], tuple(hd(t)), 18, CR, tuple(hd(1) - hd(0)))) for t in (-.03, 1.03)]
add(curve('dtube', [hd(.18), p3(.300, .600), p3(.200, .440), p3(.085, .335), p3(K[0] + .012, K[1] + .012)], .0165, FR, 14, 26)); add(curve('dtube', [hd(.78), p3(.265, .700), p3(.130, .545), p3(.000, .470), p3(-.118, .4900)], .0125, FR, 12, 24))
for s in (-1, 1): add(curve('cst', [p3(K[0] - .015, K[1], s * .020), p3(-.20, .300, s * .042), p3(-.40, .322, s * .050), p3(A[0] + .010, A[1], s * .050)], .0082, FR, 9, 14)); add(curve('sst', [p3(P0[0] + .006, P0[1] - .055, s * .014), p3(-.300, .600, s * .040), p3(-.42, .455, s * .049), p3(A[0] + .008, A[1] + .010, s * .050)], .0070, FR, 9, 14)); add(box('drop', tuple(p3(A[0] - .022, A[1] - .016, s * .050 - .0025)), tuple(p3(A[0] + .026, A[1] + .018, s * .050 + .0025)), .002, 2, FR)); add(lathe('nut', [(0, .010), (.0085, .010), (.0095, .008), (.0095, 0)][::-1], tuple(p3(A[0], A[1], s * .0525)), 6, CR, (0, 0, s)))
    # 前叉
for s in (-1, 1): add(curve('fork', [p3(.402, .640, s * .012), p3(.412, .600, s * .034), p3(.440, .500, s * .046), p3(.478, .395, s * .048), p3(C[0] - .002, C[1] + .004, s * .048)], .0100, FR, 10, 16)); add(lathe('nut', [(0, .010), (.0085, .010), (.0095, .008), (.0095, 0)][::-1], tuple(p3(C[0], C[1], s * .0520)), 6, CR, (0, 0, s)))
add(blob('crown', tuple(p3(.4035, .640)), (.024, .016, .026), 14, CR)); add(lathe('bb', [(0, -.038), (.0200, -.038), (.0225, -.034), (.0225, .034), (.0200, .038), (0, .038)][::-1], tuple(p3(*K)), 20, FR, ZA))
# 白色的飾線和一塊小標牌（沒有字）
add(lathe('band', [(.0153, -.020), (.0157, -.019), (.0157, .019), (.0153, .020)], tuple((p3(K[0], K[1]) * .42 + p3(*P0) * .58)), 16, CREAM, tuple(p3(*P0) - p3(*K)))); add(blob('badge', tuple(hd(.52) + np.array([.0165, .004, 0])), (.0040, .0170, .0105), 14, CR))
# ---- 大盤、曲柄、踏板、鏈條、鏈蓋
KC = p3(K[0], K[1], .046); T = 40; pr = []
for j in range(T * 2): a = j / (T * 2) * 6.2832; r = .0820 + (.0045 if j % 2 else -.0015); pr.append((math.cos(a) * r, math.sin(a) * r))
cw = slab_z = None
def disc(name, prof2, zc, t, m):
    n = len(prof2); V = [(KC[0] + a, KC[1] + b, zc + s * t) for s in (-1, 1) for a, b in prof2]; F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; return mesh(name, np.array(V), F, m, False, True)
rg = disc('cring', pr, KC[2], .0016, CR); cut(rg, lathe('h', [(0, -.01), (.066, -.01), (.066, .01), (0, .01)][::-1], tuple(KC), 40, CR, ZA)); add(rg)
for j in range(5): a = j / 5 * 6.2832 + .3; add(rod('spid', KC + np.array([math.cos(a) * .012, math.sin(a) * .012, 0]), KC + np.array([math.cos(a) * .069, math.sin(a) * .069, 0]), .0052, CR, 7))
ca = -.95
for s, a in ((1, ca), (-1, ca + math.pi)):
    e = np.array([math.cos(a) * .165, math.sin(a) * .165, 0]); o = p3(K[0], K[1], s * .058); add(tube('crank', [tuple(o), tuple(o + e * .5 + [0, 0, s * .004]), tuple(o + e + [0, 0, s * .010])], .0078, 8, CR)); add(lathe('cap', [(0, .009), (.0100, .009), (.0135, .006), (.0135, -.008), (0, -.008)][::-1], tuple(o), 16, CR, (0, 0, s))); q = o + e + [0, 0, s * .014]
    add(rod('axle', q, q + [0, 0, s * .092], .0050, CR, 8))
    for d in (-1, 1): add(box('ped', tuple(np.minimum(q + [d * .022 - .012, -.011, s * .012], q + [d * .022 + .012, .011, s * .090])), tuple(np.maximum(q + [d * .022 - .012, -.011, s * .012], q + [d * .022 + .012, .011, s * .090])), .0035, 2, BLK)); add(box('refl', tuple(np.minimum(q + [d * .034, -.0065, s * .028], q + [d * .0362, .0065, s * .074])), tuple(np.maximum(q + [d * .034, -.0065, s * .028], q + [d * .0362, .0065, s * .074])), .0010, 1, ORG))
    for zz in (.012, .090): add(box('pedc', tuple(np.minimum(q + [-.034, -.008, s * zz - .003], q + [.034, .008, s * zz + .003])), tuple(np.maximum(q + [-.034, -.008, s * zz - .003], q + [.034, .008, s * zz + .003])), .002, 1, BLK))
rs = .034; ln = []; a_, c_ = np.array([A[0], A[1]]), np.array(K); d_ = c_ - a_; L = np.hypot(*d_); th = math.atan2(d_[1], d_[0]); al = math.asin((.0835 - rs) / L); nU = th + math.pi / 2 + al; nD = th - math.pi / 2 - al
for t in np.linspace(nU, nD, 34): ln.append(c_ + .0835 * np.array([math.cos(t), math.sin(t)]))
lo = [c_ + .0835 * np.array([math.cos(nD), math.sin(nD)]), a_ + rs * np.array([math.cos(nD), math.sin(nD)])]
for t in np.linspace(0, 1, 26)[1:-1]: q = lo[0] * (1 - t) + lo[1] * t; ln.append(q - [0, .010 * math.sin(t * math.pi)])
for t in np.linspace(nD, nU - 2 * math.pi, 16): ln.append(a_ + rs * np.array([math.cos(t), math.sin(t)]))
hi_ = [a_ + rs * np.array([math.cos(nU), math.sin(nU)]), c_ + .0835 * np.array([math.cos(nU), math.sin(nU)])]
for t in np.linspace(0, 1, 24)[1:-1]: ln.append(hi_[0] * (1 - t) + hi_[1] * t)
q = resample(np.array([[*p, 0] for p in ln]), 84, True)
for i in range(len(q)):
    a, b = q[i], q[(i + 1) % len(q)]; m = (a + b) / 2; v = b - a; l = np.hypot(v[0], v[1]); u = v / l; n = np.array([-u[1], u[0], 0]); w = .0024 if i % 2 else .0036
    V = [p3(m[0] + u[0] * s * l * .62 + n[0] * t * .0036, m[1] + u[1] * s * l * .62 + n[1] * t * .0036, .046 + zz * w) for zz in (-1, 1) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; add(mesh('chain', np.array(V), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], CHN, False, True))
add(lathe('cog', [(0, -.0030), (.0340, -.0030), (.0355, 0), (.0340, .0030), (0, .0030)][::-1], tuple(p3(A[0], A[1], .046)), 30, CHN, ZA))
def guard(u, v):      # 鏈蓋：蓋住鏈條上半的一片，前端包著大盤
    t = u; e0, e1 = np.array([A[0] + .055, A[1] + .048]), np.array([K[0] - .010, K[1] + .098]); x = np.where(t < .68, e0[0] + (e1[0] - e0[0]) * t / .68, K[0] + .1000 * np.cos(np.pi / 2 + .1 - (t - .68) / .32 * 2.05)); y = np.where(t < .68, e0[1] + (e1[1] - e0[1]) * t / .68, K[1] + .1000 * np.sin(np.pi / 2 + .1 - (t - .68) / .32 * 2.05)); s = v * .040; dn = np.where(t < .68, 0, np.cos(np.pi / 2 + .1 - (t - .68) / .32 * 2.05)); up = np.where(t < .68, -1, -np.sin(np.pi / 2 + .1 - (t - .68) / .32 * 2.05)); f = np.clip((v - .16) / .84, 0, 1); lip = np.clip(1 - v / .16, 0, 1); return X + x - dn * f * .040, GY + y + up * f * .040, Z + .0600 - lip * .012
g = grid('guard', 34, 7, guard, FR); mod(g, 'SOLIDIFY', thickness=.0016, offset=0); apply(g); add(g)
# ---- 座墊：後面寬、前面窄，兩個大彈簧；外面套一個紅白塑膠袋
S = np.array([P0[0] - .012, P0[1] + .100]); add(rod('post', p3(*P0), p3(S[0], S[1] - .028), .0120, CR, 12)); add(lathe('clampb', [(.0165, -.013), (.0190, -.011), (.0190, .011), (.0165, .013)], tuple(p3(P0[0] + .001, P0[1] - .010)), 16, CR)); add(rod('qr', p3(P0[0] - .026, P0[1] - .010, .012), p3(P0[0] - .026, P0[1] - .010, .058), .0042, CR, 7))
def seat(u, v, g=0.0, sag=0.0):
    a = u * 2 * np.pi; ph = (v - .5) * np.pi; x = -np.cos(a); hw = np.interp(x, [-1, -.55, 0, .5, 1], [.72, 1.0, .62, .34, .26]); lx = .135 + g; r = np.cos(ph) ** .62; y = np.sin(ph); yy = np.where(y > 0, y * (.034 + g), y * (.030 + g + sag)); return X + S[0] + .018 + x * lx * r, GY + S[1] + yy + .012 * x ** 2 * (x < 0) - .008 * (x > .5) * (x - .5), Z + np.sin(a) * (.100 * hw + g) * r
add(grid('seat', 36, 14, seat, LEA, wrap_u=True)); 
for s in (-1, 1): h = np.linspace(0, 1, 46); add(tube('spr', [tuple(p3(S[0] - .070 + math.cos(t * 6.2832 * 4.5) * .0150, S[1] - .074 + t * .052, s * .048 + math.sin(t * 6.2832 * 4.5) * .0150)) for t in h], .0024, 5, CR))
add(box('srail', tuple(p3(S[0] - .092, S[1] - .080, -.062)), tuple(p3(S[0] + .020, S[1] - .074, .062)), .002, 1, CR))
def bag(u, v):
    x, y, z = seat(u, v, .0085, .022); a = u * 2 * np.pi; w = np.sin(a * 11 + np.sin(v * 9) * 1.2) * .0030 + np.sin(a * 23 + v * 17) * .0014 + np.sin(a * 5 + v * 23) * .0022; lo_ = np.clip((.42 - v) / .42, 0, 1); k = 1 + w * 12 - lo_ ** 2 * .30; cx, cz = X + S[0] + .010, Z; return cx + (x - cx) * k, y + w * .8 - lo_ * .010, cz + (z - cz) * k
add(grid('bag', 120, 30, bag, BAG, wrap_u=True))
for s, l in ((-1, .058), (1, .074)):
    b0 = p3(S[0] - .030, S[1] - .050, .012 * s); f = lambda u, v, s=s, l=l, b0=b0: (b0[0] - .010 - u * l * .8 + .006 * np.sin(v * 9 + s), b0[1] - u * l + .004 * np.cos(v * 11), b0[2] + s * u * .020 + (v - .5) * (.010 + .044 * np.sin(np.clip(u * 1.15, 0, 1) * np.pi * .72)) + .003 * np.sin(u * 19 + v * 7)); g = grid('ear', 14, 9, f, BAG); mod(g, 'SOLIDIFY', thickness=.0012); apply(g); add(g)
# ---- 後座架、尾燈、反光片、環形鎖
yr = .335 + rr + .030
for s in (-1, 1): add(curve('rack', [p3(-.245, yr, s * .030), p3(-.262, yr, s * .052), p3(-.40, yr, s * .056), p3(-.655, yr, s * .056), p3(-.690, yr, s * .044), p3(-.694, yr, 0)], .0050, CR, 8, 22)); add(rod('rst', p3(-.560, yr, s * .056), p3(A[0] - .004, A[1] + .020, s * .058), .0042, CR, 7))
for x in (-.32, -.42, -.52, -.62): add(rod('rackb', p3(x, yr, -.056), p3(x, yr, .056), .0036, CR, 7))
add(curve('clip', [p3(-.36, yr + .010, -.030), p3(-.50, yr + .016, -.030), p3(-.600, yr + .012, -.026), p3(-.612, yr + .012, 0), p3(-.600, yr + .012, .026), p3(-.50, yr + .016, .030), p3(-.36, yr + .010, .030)], .0028, CR, 6, 24)); add(rod('rackf', p3(-.250, yr - .004, 0), p3(P0[0] - .030, P0[1] - .070, 0), .0050, CR, 7))
aa = 2.66; tl = p3(A[0] + math.cos(aa) * (rr + .010), A[1] + math.sin(aa) * (rr + .010)); add(blob('tail', tuple(tl), (.0170, .0215, .0215), 16, REDR)); add(lathe('trim', [(.0205, -.004), (.0232, -.002), (.0232, .003), (.0205, .005)], tuple(tl - np.array([math.cos(aa), math.sin(aa), 0]) * .006), 20, CR, (math.cos(aa), math.sin(aa), 0)))
a = np.linspace(-.25, 3.40, 26); add(tube('lock', [tuple(p3(A[0] + .245 + 0 * t + math.cos(t) * 0, A[1] + .175 + math.sin(t) * .040 + .0, math.cos(t) * .036)) for t in a], .0060, 8, CR)); add(box('lockb', tuple(p3(A[0] + .232, A[1] + .150, -.056)), tuple(p3(A[0] + .258, A[1] + .182, -.024)), .004, 2, BLK))
# ---- 龍頭、握把、煞車把、鈴鐺、線
st_ = hd(1.08); top = p3(P1[0] - .022, .985); add(rod('stem', st_, top, .0110, CR, 12)); add(blob('stemh', tuple(top), (.0170, .0150, .0190), 14, CR)); BAR = []
for s in (-1, 1):
    b = [top + [0, .004, 0], top + [.022, .012, s * .055], top + [.030, .044, s * .120], top + [-.010, .058, s * .200], top + [-.080, .052, s * .250], top + [-.165, .046, s * .268]]; add(curve('bar', b, .0110, CR, 11, 22)); gp = spline([tuple(p) for p in b], 40); g0 = gp[27:]; add(tube('gript', [tuple(p) for p in g0], .0158, 12, GRIP)); d = g0[-1] - g0[-2]; d /= np.linalg.norm(d); add(blob('gend', tuple(g0[-1]), (.0165, .0165, .0165), 10, GRIP))
    for i in range(1, 11): j = int(i / 11 * (len(g0) - 2)); v = g0[j + 1] - g0[j]; add(lathe('ridge', [(.0156, -.0016), (.0170, 0), (.0156, .0016)], tuple(g0[j]), 12, GRIP, tuple(v)))
    q = gp[23]; add(blob('lvb', tuple(q + [.004, -.002, 0]), (.0150, .0150, .0150), 12, CR)); add(curve('lever', [q + [.010, -.012, 0], q + [-.012, -.036, s * .012], q + [-.070, -.052, s * .026], q + [-.120, -.050, s * .034]], .0048, CR, 7, 14))
    BAR.append(q)
bl = top + [.026, .038, -.080]; add(lathe('bell', [(0, .030), (.010, .0292), (.0200, .0240), (.0262, .0140), (.0276, .0040), (.0268, .0010), (.0240, .0008)][::-1], tuple(bl), 26, CR)); add(blob('bellk', tuple(bl + [0, .0300, 0]), (.0042, .0030, .0042), 8, CR)); add(box('bellb', tuple(bl + [-.010, -.024, -.010]), tuple(bl + [.010, .002, .010]), .003, 2, BLK)); add(curve('bellt', [bl + [-.020, .002, .010], bl + [-.034, .000, .018], bl + [-.044, -.006, .020]], .0030, CR, 6, 6))
add(curve('cab', [BAR[0] + [.014, -.004, 0], BAR[0] + [.080, .020, .06], top + [.090, -.060, -.020], hd(.6) + [.050, .010, -.012], p3(.418, .672, -.010)], .0026, BLK, 6, 24)); add(curve('cab', [BAR[1] + [.014, -.004, 0], BAR[1] + [.085, .010, -.07], top + [.075, -.090, .020], hd(.7) + [-.010, .010, .026], p3(.240, .665, .018), p3(.090, .500, .017), p3(-.02, .400, .022), p3(-.150, .322, .040), p3(-.38, .345, .062), p3(A[0] + .030, A[1] + .020, .062)], .0026, BLK, 6, 40))
for s in (-1, 1): add(curve('cal', [p3(.417, .672, s * .006), p3(.432, .700, s * .036), p3(.446, .660, s * .030)], .0045, CR, 7, 10)); add(box('pad', tuple(p3(.436, .640, s * .0185 - .006)), tuple(p3(.462, .656, s * .0185 + .006)), .002, 1, BLK))
# ---- 車燈、發電機
lh = p3(.470, .730); add(lathe('lamp', [(0, -.058), (.012, -.056), (.022, -.046), (.031, -.026), (.034, -.004), (.0365, 0), (.0365, .006), (.0330, .008)], tuple(lh), 26, CR, (1, -.10, 0))); add(blob('lens', tuple(lh + [.0045, -.0005, 0]), (.0080, .0325, .0325), 18, LENS)); add(curve('lampb', [hd(.10) + [.014, 0, 0], p3(.425, .700, 0), lh + [-.030, -.032, 0]], .0052, CR, 7, 8))
dy = p3(.545, .650, .040); add(lathe('dyn', [(0, -.034), (.0110, -.034), (.0130, -.030), (.0130, .012), (.0100, .016), (.0060, .018), (.0060, .024), (.0085, .025), (.0085, .036), (0, .037)], tuple(dy), 16, CR, (.25, 1, -.1))); add(curve('dynb', [dy + [0, -.020, -.004], p3(.500, .590, .046), p3(.462, .480, .048)], .0040, CR, 6, 8)); add(curve('dynw', [dy + [0, -.034, 0], p3(.520, .610, .020), p3(.480, .660, .012), lh + [-.050, -.010, 0]], .0014, BLK, 5, 14))
# ---- 車籃：上寬下窄；鐵絲一條一條，前面兩支撐到前軸
bx, by = p3(.385, .800, -.155), p3(.700, 1.030, .155); W_, w_ = .0050, .0018
def lev(t, e0=.034): e = e0 * (1 - t); y = bx[1] + (by[1] - bx[1]) * t; return [np.array([bx[0] + e * .5, y, bx[2] + e]), np.array([by[0] - e * 1.4, y, bx[2] + e]), np.array([by[0] - e * 1.4, y, by[2] - e]), np.array([bx[0] + e * .5, y, by[2] - e])]
def loop(q, r, m, k, cr=.018):
    pts = []
    for i in range(4): a, b, c = q[i - 1], q[i], q[(i + 1) % 4]; u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); pts += [b + u * cr, b + u * cr * .3 + v * cr * .3, b + v * cr]
    return tube('bwire', [tuple(p) for p in pts], r, k, m, closed=True)
for t in (0, .22, .45, .70): add(loop(lev(t), w_ if t else .0030, CR, 4 if t else 6))
add(loop(lev(1), W_ * .8, CR, 8))
for i in range(4):
    n = 11 if i % 2 == 0 else 11; a0, b0, a1, b1 = lev(0)[i], lev(0)[(i + 1) % 4], lev(1)[i], lev(1)[(i + 1) % 4]
    for j in range(1, n): t = j / n; add(rod('bv', a0 * (1 - t) + b0 * t, a1 * (1 - t) + b1 * t, w_ * .9, CR, 4))
for j in range(1, 11): t = j / 11; q = lev(0); add(rod('bv', q[0] * (1 - t) + q[1] * t, q[3] * (1 - t) + q[2] * t, w_ * .9, CR, 4))
for j in range(1, 5): t = j / 5; q = lev(0); add(rod('bv', q[0] * (1 - t) + q[3] * t, q[1] * (1 - t) + q[2] * t, .0026, CR, 5))
for s in (-1, 1): add(curve('bst', [p3(.640, .796, s * .110), p3(.632, .700, s * .080), p3(.560, .430, s * .056), p3(C[0] + .002, C[1] + .008, s * .056)], .0034, CR, 6, 16))
add(box('bhang', tuple(p3(.366, .930, -.050)), tuple(p3(.392, .945, .050)), .002, 1, GAL))
# ---- 雙腳的立架
for s in (-1, 1): add(curve('stand', [p3(A[0] + .004, A[1] - .004, s * .060), p3(A[0] - .010, A[1] - .120, s * .072), p3(A[0] - .044, .075, s * .108), p3(A[0] - .056, .010, s * .124), p3(A[0] - .072, .0070, s * .127)], .0062, GAL, 8, 18))
add(rod('standb', p3(A[0] - .030, .120, -.090), p3(A[0] - .030, .120, .090), .0050, GAL, 7))
if __name__ == '__main__':
    import collections
    c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in P]; log(sum(c_.values()), c_.most_common(24))
    if sys.argv[1] == 'look':
        V_ = {'a': (tuple(p3(.03, .52)), [(.12, .16, 1)], 2.6), 'b': (tuple(p3(.42, .88)), [(.45, .30, 1)], 1.15), 'c': (tuple(p3(-.20, .62)), [(-.35, .25, 1)], 1.2), 'd': (tuple(p3(-.10, .30)), [(.10, .05, 1)], .95)}; w_ = sys.argv[3]
        for i, k in enumerate(w_): at, dr, d = V_[k]; shot(D + sys.argv[2] + str(i), at, dr, d, size=640, spp=14)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; W2 = Image.new('RGB', (640 * 2, 640 * ((len(im) + 1) // 2))); [W2.paste(q, (640 * (i % 2), 640 * (i // 2))) for i, q in enumerate(im)]; W2.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'bake':
        for o in P:
            n_ = o.name.split('.')[0]
            if n_ in ('spk', 'nip', 'bv', 'bwire', 'stay', 'cab', 'dynw', 'chain'): dense(.45, o)
            elif n_ in ('bag', 'ear', 'guard', 'bell', 'badge', 'lamp', 'lens', 'tail'): dense(1.2, o)
            elif n_ in ('tyre', 'rim', 'wall'): dense(.7, o)
        fl = [grid('floor', 2, 2, lambda u, v: (X - 2 + u * 4, GY - .001 + 0 * u, Z - .3 + 2.0 * v), None)]
        J, A_, B_ = prop('bike', P, int(sys.argv[2]), nsize=int(sys.argv[3]), floor=fl, q=74, nq=74, margin=.0018); export('bike', [dict(o=J[0], name='bike')])
