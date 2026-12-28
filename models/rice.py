"""米行的門面：六片可以拆下來的木門板（舊綠漆、釘頭、橫檔、鐵門閂、掛鎖）、門框上撕剩的紅紙、招牌的木板。座標就是巷子的座標"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
GY, ZB = -1.02, -7.9; D = HERE + '/'; rng = np.random.default_rng(66); reset(); U = rng.uniform
def planks(name, axis, a='#475e50', b='#6c8571', top=.55):
    """刷過好幾層的綠漆：起皮、剝落、露出木頭；靠地面的地方被雨水泡白、長黴"""
    m = Mat(name); w = m.w(); k = {'x': (3, 46, 46), 'y': (46, 3, 46)}[axis]; warp = m.noise(3.0, 2, col=True) * .8; g = m.noise(1, 6, .62, p=(w * k) + warp, warp=.5); f = m.noise(1, 3, .7, p=w * tuple(x * 8 for x in k)); n1, n2, n3 = m.noise(5, 5, .6), m.noise(34, 6, .62), m.noise(3, 2); ao = m.ao(.05); e = m.edge(.0045); st_ = m.noise(1, 5, .62, p=w * tuple(x * .55 for x in k) + warp)
    wd = m.mix(g, '#5a432e', '#b3926a'); wd = m.mix(n3.step(.4, .7) * .5, wd, '#a59b88'); pt = m.mix(n1, a, b); pt = m.mix(n2.step(.56, .74) * .35, pt, '#94a389')
    low = (w[1] * -1 + (GY + .30) + (n1 - .5) * .5).step(-.10, .30); wear = (st_ * .75 + n2 * .40 + e * .55 + low * .22).step(.600, .680); c = m.mix(wear, pt, wd); c = m.mix(low * .45, c, '#4a4a3c'); c = m.mix((w[1] * -1 + (GY + .10) + (n2 - .5) * .12).step(-.02, .05) * .6, c, '#23261b'); c = m.mix(((1 - ao) * 1.5 + m.streak() * .4 * n1.step(.45, .7)).min(1) * .72, c, '#15130f')
    m.done(col=c, rough=m.mix(wear, .46, .82) + (n2 - .5) * .14, height=wear * -.0009 + g * .0009 * wear + f * .00022 + (n2 - .5) * .0004, normal=m.round(.0036, 6)); return m.m
PY, PX = planks('py', 'y'), planks('px', 'x'); FY = wood('fy', '#5d4531', '#2a1c12', 'y', .70, r=.004); FX = wood('fx', '#5d4531', '#2a1c12', 'x', .70, r=.004); SX = wood('sx', '#6b4c31', '#2e1e12', 'x', .58, r=.005); IR = painted('ir', '#3a3734', '#7a4a30', rough=.60, r=.0014, wear=1.4, peel=1.2, dirt=1.2); BRS = steel('brs', '#a8823e', .34, 'n', dirt=1.8); NAIL = steel('nl', '#6a5a4c', .60, 'n', dirt=2.0)
def paper():
    m = Mat('red'); n1, n2 = m.noise(26, 5), m.noise(160, 4, .6); a = m.ao(.02); c = m.mix(n1, '#642826', '#92483f'); c = m.mix(n1.step(.44, .74) * .8, c, '#b89a8c'); c = m.mix((1 - a) * .5, c, '#2a1210'); m.done(col=c, rough=.92, height=n1 * .0010 + n2 * .0003); return m.m
RED = paper(); P = []; add = lambda *o: P.extend(o)
def bx(name, a, b, r, s, m): return box(name, tuple(min(p, q) for p, q in zip(a, b)), tuple(max(p, q) for p, q in zip(a, b)), r, s, m)
def nail(x, y, z, r=.0036): return lathe('nail', [(0, .0016), (r * .7, .0013), (r, 0)][::-1], (x, y, z), 7, NAIL, (0, 0, 1))
ZF = ZB - .030                     # 門板的正面
for i in range(6):
    a = -6.28 + i * .4033; x0, x1 = a + .006, a + .398; dz = U(-.0035, .0035); m3 = [x0, x0 + .128 + U(-.012, .012), x0 + .262 + U(-.012, .012), x1]
    for j in range(3): add(bx('plk', (m3[j] + .0012, GY + .022 + U(0, .004), ZB - .066), (m3[j + 1] - .0012, 1.352, ZF + dz + U(-.0022, .0022)), .0032, 2, PY))
    for y in (-.80, .16, 1.12): add(bx('bat', (x0 + .012, y - .042, ZF + dz - .004), (x1 - .012, y + .042, ZF + dz + .0165), .0050, 3, PX)); [add(nail(x0 + .045 + k * .100 + U(-.006, .006), y + s * .020, ZF + dz + .0165)) for k in range(4) for s in (-1, 1)]
    if i in (1, 4): add(bx('grip', (x0 + .165, .30, ZF + dz - .002), (x0 + .235, .318, ZF + dz + .030), .005, 3, FX))      # 拆門板用的木把手
add(bx('bkp', (-6.279, GY, ZB - .0860), (-3.861, 1.356, ZB - .0800), 0, 1, FY))      # 門板後面：黑黑的，縫裡不會透出天空
# 門檻、門框、門楣：下面的溝磨得發亮
add(bx('trk', (-6.275, GY - .004, ZB - .080), (-3.862, GY + .020, ZB + .036), .006, 3, FX))
for x0, x1 in ((-6.366, -6.276), (-3.868, -3.778)): add(bx('post', (x0, GY - .004, ZB - .082), (x1, 1.440, ZB + .052), .007, 3, FY))
add(bx('lint', (-6.386, 1.350, ZB - .082), (-3.758, 1.468, ZB + .060), .008, 3, FX)); add(bx('linc', (-6.400, 1.462, ZB - .002), (-3.744, 1.488, ZB + .088), .006, 3, FX))
# 橫的鐵門閂：扣在兩個鐵環裡，中間一把舊銅鎖
yb, zb = -.330, ZF + .024; add(bx('barr', (-6.02, yb - .017, zb - .004), (-4.12, yb + .017, zb + .004), .0022, 2, IR))
for x in (-5.88, -5.07, -4.26): add(tube('stp', spline([(x, yb - .034, ZF - .002), (x, yb - .030, zb + .012), (x, yb, zb + .016), (x, yb + .030, zb + .012), (x, yb + .034, ZF - .002)], 14), .0052, 7, IR)); add(bx('stpl', (x - .020, yb - .056, ZF - .001), (x + .020, yb + .056, ZF + .0032), .0012, 1, IR)); [add(nail(x, yb + s * .047, ZF + .0032)) for s in (-1, 1)]
kx = -5.07 + .052; add(ring('hasp', (kx, yb - .010, zb + .010), .0165, .0040, 'z', 20, 7, IR)); add(tube('shk', spline([(kx - .015, yb - .052, zb + .014), (kx - .015, yb - .028, zb + .014), (kx, yb - .012, zb + .014), (kx + .015, yb - .028, zb + .014), (kx + .015, yb - .052, zb + .014)], 16), .0038, 8, BRS)); add(bx('lock', (kx - .025, yb - .098, zb + .003), (kx + .025, yb - .050, zb + .025), .0055, 3, BRS)); add(lathe('keyh', [(0, .0012), (.0050, .0012), (.0064, 0)][::-1], (kx, yb - .076, zb + .025), 14, IR, (0, 0, 1)))
# 門框上貼過的紅紙，撕掉以後剩下的邊邊
def scrap(cx, y0, y1, w, z, sd):
    r = np.random.default_rng(sd); e = [r.uniform(0, 6.28, 4) for _ in range(4)]; fr = lambda t, p: .30 * np.sin(t * 5 + p[0]) + .22 * np.sin(t * 13 + p[1]) + .13 * np.sin(t * 29 + p[2])
    def f(u, v): L = -w / 2 + w * .20 * np.maximum(0, fr(v, e[0])); R_ = w / 2 - w * .36 * np.maximum(0, fr(v, e[1])); B_ = y0 + (y1 - y0) * .10 * fr(u, e[2]); T_ = y1 - (y1 - y0) * .14 * np.maximum(0, fr(u * 1.4, e[3])); c = np.clip((np.abs(u - .5) * 2 - .86) / .14, 0, 1); return cx + L + (R_ - L) * u, B_ + (T_ - B_) * v, z + .0012 + .0052 * c ** 2 * (np.sin(v * 9 + sd) > 0) + .0006 * np.sin(u * 40 + v * 90)
    g = grid('red', 14, 26, f, RED); mod(g, 'SOLIDIFY', thickness=.0006); apply(g); return g
add(scrap(-6.321, .34, .92, .066, ZB + .052, 3), scrap(-6.322, -.06, .14, .060, ZB + .052, 8), scrap(-3.823, .52, .96, .066, ZB + .052, 5), scrap(-3.824, -.12, .30, .058, ZB + .052, 12)); s_ = scrap(-5.07, 1.380, 1.436, .42, ZB + .060, 21); add(s_)
# 招牌：一塊厚木板、四邊的框、兩個鐵鉤（字是另外印的，在 ZB+.054）
add(bx('sgn', (-5.950, 1.580, ZB + .006), (-4.200, 2.100, ZB + .0500), .004, 2, SX))
for a, b in (((-5.978, 1.552), (-4.172, 1.606)), ((-5.978, 2.074), (-4.172, 2.128))): add(bx('sfr', (a[0], a[1], ZB + .002), (b[0], b[1], ZB + .068), .006, 3, SX))
SY = wood('sy', '#6b4c31', '#2e1e12', 'y', .58, r=.005)
for x0, x1 in ((-5.978, -5.921), (-4.229, -4.172)): add(bx('sfr', (x0, 1.6062, ZB + .002), (x1, 2.0738, ZB + .068), .006, 3, SY))
for x in (-5.62, -4.53): add(bx('shk_', (x - .013, 2.060, ZB + .066), (x + .013, 2.220, ZB + .0705), .0012, 1, IR)); add(bx('shk_', (x - .013, 2.196, ZB - .001), (x + .013, 2.220, ZB + .0690), .0012, 1, IR)); [add(nail(x, y, ZB + .0705, .0052)) for y in (2.085, 2.115)]
if __name__ == '__main__':
    import collections
    c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in P]; log(sum(c_.values()), c_.most_common(24))
    if sys.argv[1] == 'look':
        V_ = {'a': ((-5.07, .35, ZB), [(.12, .02, 1)], 4.2), 'b': ((-5.0, -.30, ZB), [(.25, .15, 1)], 1.0), 'c': ((-6.2, .45, ZB), [(.35, .05, 1)], 1.3), 'd': ((-5.07, 1.75, ZB), [(.2, -.3, 1)], 2.2)}; w_ = sys.argv[3]
        for i, k in enumerate(w_): at, dr, d = V_[k]; shot(D + sys.argv[2] + str(i), at, dr, d, size=640, spp=12)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; W2 = Image.new('RGB', (640 * len(im), 640)); [W2.paste(q, (640 * i, 0)) for i, q in enumerate(im)]; W2.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'bake':
        for o in P:
            n_ = o.name.split('.')[0]
            if n_ in ('nail',): dense(.4, o)
            elif n_ in ('post', 'lint', 'linc', 'trk'): dense(.62, o)
            elif n_ == 'bkp': dense(.12, o)
            elif n_ in ('lock', 'red', 'stp', 'hasp', 'barr'): dense(1.3, o)
        fl = [grid('floor', 2, 2, lambda u, v: (-7.5 + u * 5, GY - .006 + 0 * u, ZB - .1 + 2.0 * v), None), grid('wall', 2, 2, lambda u, v: (-6.4 + u * 2.66, 1.47 + 1.5 * v, ZB - .002 + 0 * u), None)]
        J, A, B = prop('rice', P, int(sys.argv[2]), nsize=int(sys.argv[3]), floor=fl, q=74, nq=76, margin=.0018); export('rice', [dict(o=J[0], name='rice')])
