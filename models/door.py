"""22 號門口的本體（第二夜也用）：洗石子台階、木頭門框和窗框、窗台、鐵皮雨遮。座標就是巷子的座標；巷子在 -z 那邊"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
GY, ZW = -1.02, -1.905; D = HERE + '/'; rng = np.random.default_rng(22); reset(); U = rng.uniform
WX = wood('wx', '#7a5038', '#2a170d', 'x', .50, r=.0036, scale=.72); WY = wood('wy', '#7a5038', '#2a170d', 'y', .50, r=.0036, scale=.72); WT = wood('wt', '#6a4e38', '#2e1f15', 'x', .50, r=.004)
ST = steel('st', '#a9adad', .34, 'n', dirt=1.6); IR = painted('ir', '#3f4644', '#6a4a35', rough=.52, r=.0016, wear=1.2, peel=1.3, dirt=1.3); RUB = rubber('rub'); LEAD = plastic('lead', '#84837c', .85, r=.002, dirt=1.5)
# ---------- 洗石子：灰漿裡一顆一顆的小石頭；邊上一條抹平的水泥
def pebble(name, border=None):
    m = Mat(name); w = m.w(); g = m.voro(96); g2 = m.voro(168); n1, n2, n3 = m.noise(7, 5, .6), m.noise(48, 5, .6), m.noise(260, 3); a = m.ao(.09); e = m.edge(.006); st1 = (g * -1 + .40).step(0, .13); st2 = (g2 * -1 + .36).step(0, .12) * (1 - st1); hue = m.noise(96, 1, .5, p=w * 1.0); c0 = m.mix(n2, '#6f6b62', '#8b867a'); s1 = m.mix(m.noise(70, 2).step(.40, .60), '#a29a8a', '#56524c'); s1 = m.mix(m.noise(83, 2).step(.56, .62), s1, '#8a5f48'); c = m.mix(st1, c0, s1); c = m.mix(st2 * .85, c, '#bdb6a6')
    c = m.mix(((1 - a) * 1.5 + (n1 - .56) * 1.3).max(0).min(1) * .78, c, '#23231c'); low = (w[1] * -1 + (GY + .045) + (n1 - .5) * .06).step(-.01, .02); c = m.mix(low * .6, c, '#2c3420'); c = m.mix((e * 1.4 + (n2 - .5) * .9).step(.55, .95) * .45, c, '#a8a294'); crk = ((m.noise(3.1, 6, .55) - .5).abs() * -1 + .0035).step(0, .0030) * m.noise(1.6, 1).step(.62, .67); c = m.mix(crk * .85, c, '#15130f')
    h = (st1 * .0011 + st2 * .0007) * (1 - low * .5) + n1 * .0014 + n3 * .0002 - crk * .0016; m.done(col=c, rough=m.mix((st1 + st2).min(1), .86, .46) + (n2 - .5) * .14, height=h, normal=m.round(.007, 6)); return m.m
PEB = pebble('peb')
def cement(name, col='#8b887f'):
    m = Mat(name); w = m.w(); n1, n2, n3 = m.noise(11, 6, .62), m.noise(150, 4, .7), m.noise(5, 3); a = m.ao(.07); e = m.edge(.005); tr = m.noise(1, 3, .6, p=w * (16, 340, 340)); pit = m.voro(110).step(.17, .05) * m.noise(26, 2).step(.48, .62); c = m.mix(n1 * .7 + n2 * .3, tuple(x * .66 for x in lin(col)), tuple(min(1, x * 1.10) for x in lin(col))); c = m.mix(((1 - a) * 1.5 + (n3 - .58) * 1.2 + m.streak() * .5 * n1.step(.4, .7)).max(0).min(1) * .72, c, '#24241e'); c = m.mix((e + (n2 - .5)).step(.5, .95) * .5, c, '#a9a59a'); m.done(col=c, rough=(n2 - .5) * .2 + .78, height=n1 * .0012 + n2 * .0004 + (tr - .5) * .0004 - pit * .0014, normal=m.round(.005, 6)); return m.m
CEM = cement('cem')
# ---------- 鐵皮：綠色的漆，釘子周圍和接縫生鏽，鏽水往下流
SC = []            # 螺絲的位置，等一下用
E0, E1, Y0, Y1, Z1, PT = -1.62, 1.24, 1.66, 1.47, -2.66, .076
def tin(name):
    m = Mat(name); w = m.w(); n1, n2, n3 = m.noise(6, 5, .6), m.noise(40, 6, .65), m.noise(300, 3); a = m.ao(.03); st_ = m.noise(1, 4, .6, p=w * (70, 6, 6)); base = m.mix(n1, '#33504a', '#5a7a70'); fade = m.noise(3, 3).step(.45, .68); base = m.mix(fade * .5, base, '#8a9a92'); fr = (w[2] * -1 - 2.52 + (n2 - .5) * .22 + (st_ - .5) * .20).step(-.02, .10); pt = (n2 * .62 + st_ * .45).step(.62, .72) * m.noise(4, 2).step(.44, .60); ru = fr.max(pt); rc = m.mix(m.noise(90, 4, .7), '#2f160c', '#7a3f1e'); c = m.mix(ru, base, rc); c = m.mix(((1 - a) * 1.4).min(1) * .55, c, '#191613'); m.done(col=c, rough=m.mix(ru, .38, .88) + (n3 - .5) * .1, height=n3 * .00002 + ru * n2 * .0006 + n1 * .0005); return m.m
TIN = tin('tin')
P, EV = [], []
def bx(name, a, b, r, s, m): return box(name, tuple(min(p, q) for p, q in zip(a, b)), tuple(max(p, q) for p, q in zip(a, b)), r, s, m)
def rod(name, a, b, r, m, k=8): return tube(name, [a, b], r, k, m)
def screw(x, y, z, ax=(0, 0, -1), s=1.0, m=None): return lathe('screw', [(0, .0020 * s), (.0042 * s, .0017 * s), (.0053 * s, 0)][::-1], (x, y, z), 10, m or ST, ax)
# ---- 台階：洗石子，前緣磨圓、左前角碰掉一塊；最上面靠門一條抹平的水泥
st1 = bx('step', (-.56, GY - .01, -2.300), (.68, -.908, ZW + .004), .012, 4, PEB); cut(st1, blob('chip', (-.552, -.902, -2.296), (.040, .022, .030), 12, PEB)); cut(st1, blob('chip', (.36, -.898, -2.306), (.030, .017, .020), 10, PEB)); P.append(st1)
P.append(bx('strip', (-.530, -.9120, ZW - .052), (.650, -.9050, ZW + .002), .003, 2, CEM))
# ---- 門檻
P.append(bx('sillw', (-.424, -.9080, ZW - .034), (.544, -.8840, -1.846), .006, 3, WT))
for x in (-.36, .06, .48): P.append(screw(x, -.8842, ZW - .010, (0, 1, 0), 1.2))
# ---- 門框：外面一圈寬的，裡面一圈窄的擋條，接縫看得到
Y_ = -.8835
for s, x0 in ((-1, -.338), (1, .458)):
    o = x0 + s * .087; P.append(bx('jamb', (x0, Y_, ZW - .030), (o, 1.1028, -1.8685), .0035, 3, WY)); P.append(bx('bead', (o - s * .016, Y_, ZW - .037), (o + s * .002, 1.1028, ZW - .028), .0040, 3, WY)); P.append(bx('stop', (x0 - s * .010, Y_, -1.8695), (x0 + s * .030, 1.1030, -1.8425), .0025, 2, WY))
    for y in (-.62, .10, .78): P.append(lathe('nail', [(0, .0006), (.0030, .0002), (.0034, -.0004)][::-1], (x0 + s * .052, y, ZW - .030), 8, ST, (0, 0, -1)))
P.append(bx('head', (-.447, 1.1030, ZW - .036), (.567, 1.2000, -1.8685), .0040, 3, WX)); P.append(bx('headt', (-.462, 1.1990, ZW - .056), (.582, 1.2170, ZW + .004), .0050, 3, WX)); P.append(bx('stop', (-.338, 1.0930, -1.8697), (.458, 1.1300, -1.8427), .0025, 2, WX))
# ---- 窗框：四邊、滴水條、窗台
for s, x0 in ((-1, -1.232), (1, -.638)):
    o = x0 + s * .068; P.append(bx('jamb', (x0, .2435, ZW - .020), (o, 1.0775, -1.8622), .0032, 3, WY)); P.append(bx('bead', (o - s * .013, .1870, ZW - .026), (o + s * .002, 1.0775, ZW - .018), .0034, 2, WY)); P.append(bx('gst', (x0 - s * .008, .2440, -1.8800), (x0 + s * .010, 1.0770, -1.8630), .0020, 2, WY))
P.append(bx('head', (-1.318, 1.0778, ZW - .026), (-.552, 1.1520, -1.8622), .0036, 3, WX)); P.append(bx('headt', (-1.332, 1.1510, ZW - .044), (-.538, 1.1660, ZW + .004), .0045, 3, WX)); P.append(bx('rail', (-1.302, .1872, ZW - .017), (-.568, .2432, -1.8622), .0036, 3, WX)); P.append(bx('gst', (-1.224, .2400, -1.8802), (-.646, .2560, -1.8632), .0020, 2, WX)); P.append(bx('gst', (-1.224, 1.0640, -1.8802), (-.646, 1.0800, -1.8632), .0020, 2, WX))
sl = bx('sill', (-1.345, .1330, ZW - .100), (-.525, .1870, ZW + .030), .006, 3, CEM); cut(sl, bx('h', (-1.5, .128, ZW - .086), (-.4, .1395, ZW - .074), .002, 1, CEM)); cut(sl, blob('chip', (-.527, .186, ZW - .098), (.020, .014, .016), 9, CEM)); P.append(sl)
# ---- 雨遮：兩張波浪板疊在一起，前緣有一點彎；螺絲穿過橡膠墊鎖在兩支橫桿上
dip = lambda x: .006 * np.sin(x * 3.1 + .7) - .020 * np.exp(-((x + 1.18) / .16) ** 2)
def sheet(name, xa, xb, lift, up, k):
    n = int(round((xb - xa) / PT * (6 if up else 8))); f = lambda u, v: ((lambda x: (x, Y0 + (Y1 - Y0) * v + .0105 * np.cos((x - E0) / PT * 2 * np.pi) + lift + dip(x) * v ** 3, ZW - .004 + (Z1 - ZW) * v + .006 * np.sin(x * 9) * v))(xa + (xb - xa) * u)); g = grid(name, n, 3 if up else 7, f, TIN, flip=not up); g['k'] = k; return g
for xa, xb, l in ((E0, -.125, 0.0), (-.205, E1, .0034)): EV.append(sheet('tinb', xa, xb, l, False, .62)); EV.append(sheet('tint', xa, xb, l + .0016, True, .25)); lip = lambda u, v, xa=xa, xb=xb, l=l: ((lambda x: (x, Y1 + .0105 * np.cos((x - E0) / PT * 2 * np.pi) + l + dip(x) + .0016 * v, Z1 - .004 + .006 * np.sin(x * 9) - .0001))(xa + (xb - xa) * u)); EV.append(grid('tine', int((xb - xa) / PT * 8), 1, lip, TIN, flip=True))
ey = lambda z: Y0 + (Y1 - Y0) * (z - ZW) / (Z1 - ZW)
def angle(name, x0, x1, y, z, w=.030, t=.0032):       # 角鐵：一片平的、一片直的
    return [bx(name, (x0, y - t, z - w), (x1, y, z), .0008, 1, IR), bx(name, (x0, y - w, z - t), (x1, y - t, z), .0008, 1, IR)]
for z in (-2.10, Z1 + .045): EV += angle('pur', E0 + .02, E1 - .02, ey(z) - .0118, z + .010)
for z in (-2.10, Z1 + .045):
    for i in range(10):
        x = E0 + PT * (1 + 4 * i); y = ey(z) + .0105 + .0034 * (x > -.13); 
        if x < E1 - .02: EV.append(lathe('wsh', [(.0085, 0), (.0088, .0016), (.0050, .0030), (0, .0030)], (x, y + .001, z), 12, RUB)); EV.append(lathe('hex', [(.0052, .003), (.0052, .0072), (.0045, .0078), (0, .0078)], (x, y + .001, z), 6, ST)); EV.append(rod('shk', (x, y, z), (x, y - .030, z), .0021, ST, 6))
for x in (E0 + .165, E1 - .30):                        # 三角架：牆上一塊鐵板、上面一支、斜的一支，焊在一起
    s = 1; EV.append(bx('wpl', (x - .026, Y0 - .62, ZW - .0062), (x + .026, Y0 - .020, ZW + .001), .0012, 1, IR)); za = Z1 + .055; top = lambda z: ey(z) - .0118 - .030; q = [(x, top(ZW), ZW - .004), (x, top(za), za)]
    EV.append(tube('arm', q, .0125, 4, IR)); EV.append(tube('strut', [(x, Y0 - .57, ZW - .008), (x, top(za + .10) - .012, za + .10)], .0115, 4, IR)); EV.append(tube('strut', [(x, Y0 - .30, ZW - .008), (x, top(-2.20) - .010, -2.20)], .0075, 4, IR))
    for y in (Y0 - .57, Y0 - .30, Y0 - .06): EV.append(blob('weld', (x, y - .004, ZW - .008), (.014, .009, .006), 9, IR))
    for y in (Y0 - .50, Y0 - .40, Y0 - .14): EV.append(lathe('hexw', [(0, .0085), (.0060, .0085), (.0070, .0070), (.0070, 0)][::-1], (x + .0002, y, ZW - .0062), 6, ST, (0, 0, -1)))
q = grid('flash', 60, 3, lambda u, v: (E0 + (E1 - E0) * u, Y0 + .020 + .030 * (1 - v) + .0025 * np.sin(u * 61) * v, ZW - .001 - .017 * v ** 1.6 - .0015 * np.sin(u * 43)), LEAD, flip=False); EV.append(q)
if __name__ == '__main__':
    import collections
    c_ = collections.Counter(); [c_.update({o.name.split('.')[0]: len(o.data.vertices)}) for o in P + EV]; log(sum(c_.values()), c_.most_common(20))
    if sys.argv[1] == 'look':
        V_ = {'a': ((.06, -.93, -2.10), [(.25, .45, -1)], 1.45), 'b': ((.44, 1.00, -1.92), [(-.25, .0, -1)], .8), 'c': ((-.15, 1.50, -2.2), [(.22, -.42, -1)], 2.3), 'd': ((-.93, .22, -1.93), [(.25, .25, -1)], .95), 'e': ((-1.25, 1.35, -2.2), [(.6, -.25, -1)], 1.1), 'f': ((-.1, .3, -2.0), [(.15, .05, -1)], 4.6)}; w_ = sys.argv[3]
        for i, k in enumerate(w_): at, dr, d = V_[k]; shot(D + sys.argv[2] + str(i), at, dr, d, size=620, spp=14)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; n = (len(im) + 1) // 2 if len(im) > 3 else len(im); W_ = Image.new('RGB', (620 * n, 620 * (2 if len(im) > 3 else 1))); [W_.paste(q, (620 * (i % n), 620 * (i // n))) for i, q in enumerate(im)]; W_.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'bake':
        for o in P + EV:
            n_ = o.name.split('.')[0]
            if n_ in ('tinb',): dense(.62, o)
            elif n_ in ('tint',): dense(.22, o)
            elif n_ in ('pur', 'arm', 'strut', 'flash', 'shk'): dense(.55, o)
            elif n_ in ('step', 'sill', 'head', 'jamb', 'bead', 'headt', 'rail', 'sillw'): dense(.92, o)
        fl = [grid('floor', 2, 2, lambda u, v: (-4 + u * 8, GY + 0 * u, -5 + 3.6 * v), None), grid('wall', 2, 2, lambda u, v: (-4 + u * 8, GY + 7 * v, ZW + .012 + 0 * u), None, flip=True)]
        J, A, B = prop('door22', P, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[('eave', EV)], floor=fl, q=76, nq=78, margin=.0018)
        export('door22', [dict(o=J[0], name='door22'), dict(o=J[1], name='eave')])
