"""高處的東西：樓上的窗（鋁框、鐵窗、雨遮、晾著的衣服、花盆）、水塔、路燈的燈罩、天線。
   原點：窗在窗框左右的正中間、下緣、牆面上，朝 +z；水塔在腳底中心；燈罩在燈口"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mats import *
reset(); import leafkit; from leafkit import Leaves, pipe, heartleaf, blade, path
D = HERE + '/'; rng = np.random.default_rng(44); U = rng.uniform
ALX = steel('alx', '#aeb2b1', .40, 'x', dirt=1.5); ALY = steel('aly', '#aeb2b1', .40, 'y', dirt=1.5); SS = painted('ss', '#a4acad', '#6f7675', rough=.30, r=.004, wear=.5, peel=.3, dirt=1.7); GAL = painted('gal', '#8d9595', '#6a5648', rough=.44, r=.002, wear=.7, peel=.5, dirt=1.7); RUB = rubber('rub'); CONC = concrete('conc'); CAGE = painted('cage', '#7d8f86', '#6a5a4a', rough=.46, r=.0012, wear=1.2, peel=1.2, dirt=1.4); AWN = painted('awn', '#4d6b5f', '#7a4a30', rough=.46, r=.0014, wear=1.0, peel=1.1, dirt=1.5); GRN = painted('grn', '#27463f', '#5b5a55', rough=.28, r=.002, wear=.8); WHI = painted('whi', '#dcd9cc', '#3b3a38', rough=.24, r=.002, wear=.5); IRON = painted('iron', '#33312f', '#6a4a35', rough=.55, r=.0014, wear=1.0); BLK = plastic('blk', '#17191b', .40, r=.0014); BAM = wood('bam', '#a48a55', '#6a5230', 'x', .5, r=.002)
def clay():
    m = Mat('clay'); n1, n2 = m.noise(16, 5), m.noise(120, 4, .6); a = m.ao(.03); c = m.mix(n1 * .6 + n2 * .4, '#7e3f26', '#a9603c'); c = m.mix((n1 * .7 + n2 * .5).step(.62, .86) * .4, c, '#c9b7a2'); c = m.mix((1 - a) * .7, c, '#2e1a12'); m.done(col=c, rough=.78, height=n2 * .0006); return m.m
CLAY = clay(); SOIL = plastic('soil', '#2c2017', .95, r=.001)
def cloth(name, col, stripe=None):
    m = Mat(name); w = m.w(); n = m.noise(40, 4); f = m.noise(1, 2, .6, p=w * (700, 700, 700)); a = m.ao(.04); c = m.mix(f * .5 + n * .3, tuple(x * .78 for x in lin(col)), tuple(min(1, x * 1.12) for x in lin(col)))
    if stripe: c = m.mix(((w[1] * 15).fract() * -1 + .28).step(-.02, .02), c, stripe)
    m.done(col=m.mix((1 - a) * .6, c, '#2a2622'), rough=.92, height=f * .0004 + n * .0006); return m.m
SHIRT, TOWEL = cloth('shirt', '#b8b3a6'), cloth('towel', '#7e9aa0', '#c9c4b4')
def bx(name, a, b, r, s, m): return box(name, tuple(min(p, q) for p, q in zip(a, b)), tuple(max(p, q) for p, q in zip(a, b)), r, s, m)
def rod(name, a, b, r, m, k=6): return tube(name, [tuple(a), tuple(b)], r, k, m)
W, H = .46, .80; WA, WB, AW, TK, LS, AN = [], [], [], [], [], []
# ---------- 鋁窗：外框、兩扇、膠條、窗台
for s in (-1, 1): WA.append(bx('fr', (s * (W - .002), -.004, -.030), (s * (W + .036), H + .036, .046), .003, 2, ALY)); WA.append(bx('trk', (s * (W - .010), .012, .006), (s * (W - .002), H - .010, .012), .001, 1, ALY))
WA.append(bx('fr', (-W + .002, H - .004, -.030), (W - .002, H + .0358, .046), .003, 2, ALX)); WA.append(bx('fr', (-W + .002, -.0038, -.030), (W - .002, .026, .046), .003, 2, ALX))
for x0, x1, z in ((-W + .004, .026, .030), (-.026, W - .004, .010)):
    for a, b in ((x0, x0 + .036), (x1 - .036, x1)): WA.append(bx('sash', (a, .026, z - .009), (b, H - .006, z + .009), .0022, 2, ALY))
    for a, b in ((.026, .074), (H - .046, H - .006)): WA.append(bx('sash', (x0 + .036, a, z - .008), (x1 - .036, b, z + .008), .0022, 2, ALX))
    for a, b, c, d in ((x0 + .036, x0 + .0395, .074, H - .046), (x1 - .0395, x1 - .036, .074, H - .046), (x0 + .0395, x1 - .0395, .074, .0775), (x0 + .0395, x1 - .0395, H - .0495, H - .046)): WA.append(bx('gsk', (a, c, z - .004), (b, d, z + .005), .0006, 1, RUB))
sl = bx('sill', (-W - .085, -.066, -.02), (W + .085, -.002, .100), .006, 3, CONC); cut(sl, bx('h', (-1, -.07, .076), (1, -.058, .086), .002, 1, CONC)); WA.append(sl)
# ---------- 雨遮：一片波浪板、兩支撐
n = 26; f = lambda u, v, d=0.0: (-W - .14 + (2 * W + .28) * u, H + .185 - .125 * v + .0085 * np.cos(u * n * 2 * np.pi) + d, .002 + .390 * v)
AW += [grid('awt', n * 6, 3, lambda u, v: f(u, v, .0014), AWN, flip=True), grid('awb', n * 6, 3, f, AWN), grid('awe', n * 6, 1, lambda u, v: (f(u, 1.0)[0], f(u, 1.0)[1] + .0014 * v, .3925 + 0 * u), AWN)]
for s in (-1, 1): x = s * (W + .02); AW += [rod('arm', (x, H + .160, .004), (x, H + .052, .372), .0065, IRON, 4), rod('arm', (x, H - .11, .006), (x, H + .075, .285), .0060, IRON, 4), bx('apl', (x - .016, H - .14, -.001), (x + .016, H + .180, .005), .001, 1, IRON)]
AW.append(bx('abar', (-W - .13, H + .036, .345), (W + .13, H + .050, .359), .001, 1, IRON))
# ---------- 鐵窗：一條一條的鐵、上面一排圈圈；裡面有盆栽和晾著的衣服
X1, Y0, Y1, Z1 = W + .105, -.085, H + .105, .400
for y in (Y0, .26, .56, Y1 - .15, Y1): WB.append(tube('cg', [(-X1, y, .0), (-X1, y, Z1), (X1, y, Z1), (X1, y, .0)], .0062 if y in (Y0, Y1) else .0046, 4, CAGE))
for i in range(15): x = -X1 + 2 * X1 * i / 14; WB.append(rod('cb', (x, Y0, Z1), (x, Y1 - (.15 if 0 < i < 14 else 0), Z1), .0040, CAGE, 4))
for s in (-1, 1):
    for i in range(1, 5): z = Z1 * i / 5; WB.append(rod('cb', (s * X1, Y0, z), (s * X1, Y1, z), .0040, CAGE, 4))
for i in range(9): x = -X1 + 2 * X1 * (i + .5) / 9; WB.append(ring('ci', (x, Y1 - .075, Z1), .054, .0036, 'z', 16, 4, CAGE))
for i in range(12): x = -X1 + 2 * X1 * (i + .5) / 12; WB.append(rod('cf', (x, Y0, .004), (x, Y0, Z1), .0036, CAGE, 4))
WB.append(grid('ct', 40, 4, lambda u, v: (-X1 - .03 + 2 * (X1 + .03) * u, Y1 + .034 - .030 * v + .004 * np.cos(u * 100), .002 + (Z1 + .045) * v), AWN, flip=False)); WB.append(grid('ct', 40, 4, lambda u, v: (-X1 - .03 + 2 * (X1 + .03) * u, Y1 + .032 - .030 * v + .004 * np.cos(u * 100), .002 + (Z1 + .045) * v), AWN, flip=True))
LV = Leaves()
def pot(x, z, k): WB.append(lathe('pot', [(0, .002), (.060 * k, .002), (.066 * k, .004), (.082 * k, .118 * k), (.092 * k, .120 * k), (.095 * k, .146 * k), (.088 * k, .148 * k), (.080 * k, .125 * k), (0, .122 * k)], (x, Y0 + .008, z), 22, CLAY)); return np.array([x, Y0 + .008 + .125 * k, z])
a = pot(-.40, .285, 1.0); b = pot(-.20, .300, .82); c = pot(.40, .270, 1.05)
for i in range(16): az = i * 2.4; r = .008 + .035 * math.sqrt(i / 16); t, p, d, h = path((a[0] + math.cos(az) * r, a[1], a[2] + math.sin(az) * r), az, U(.08, .16), lambda t: .2 + .5 * t + r * 8, 5); pipe(LV, p, .0018, 'stem', 3); heartleaf(LV, p[-1], az, U(.055, .080), U(-.7, 0), U(-.3, .3), (.95, .95, .95))
for az, L in ((1.2, .34), (1.9, .46), (.7, .26)):
    q = np.array([a + [math.cos(az) * .06 * k + (.02 * k), -.0 + .03 * math.sin(k * 3.1) - L * max(0, k - .2) ** 1.2, .05 + .05 * min(k * 2, 1) * math.sin(az)] for k in np.linspace(0, 1, 9)]); q[:, 2] = np.maximum(q[:, 2], a[2] + .07 * np.linspace(0, 1, 9)); pipe(LV, q, .0018, 'stem', 3)
    for j in range(2, 9): heartleaf(LV, q[j], az + (1 if j % 2 else -1) * .9, U(.045, .065), U(-1.1, -.5), U(-.3, .3), (1, 1, 1))
for i in range(12): az = i * 2.4; r = .006 + .030 * math.sqrt(i / 12); blade(LV, (b[0] + math.cos(az) * r, b[1] - .01, b[2] + math.sin(az) * r), az, U(.16, .30), .030, lambda t: .15 + r * 6 + .8 * t ** 2, 'aspi%d' % (i % 2), lambda t: np.sin(np.clip(t * .85 + .15, 0, 1) * np.pi) ** .6, 6, 2, .3)
for i in range(9): az = i * 2.4; r = .010 + .045 * math.sqrt(i / 9); blade(LV, (c[0] + math.cos(az) * r, c[1] - .01, c[2] + math.sin(az) * r), az, U(.26, .44), .040, lambda t: .06 + r * 2 + .06 * t, 'snake%d' % (i % 2), lambda t: np.clip(.62 + 1.1 * t, 0, 1) * np.clip((1.004 - t) / .34, .02, 1) ** .62, 6, 2, .4)
yb = H - .02; WB.append(rod('pole', (-X1 - .02, yb, .20), (X1 + .02, yb + .006, .20), .0085, BAM, 8))
def shirt(u, v):      # 掛在竹竿上的短袖：兩邊袖子垂下來
    x = (u - .5) * 2; w = .150 + .010 * v; sl_ = np.clip((np.abs(x) - .72) / .28, 0, 1); L = .40 - sl_ * .27; xx = x * w * (1 + .30 * np.clip(np.abs(x) - .72, 0, 1)); y = yb - .005 - .030 * np.abs(x) ** 2 - v * L + .006 * np.sin(u * 14); z = .20 + .010 * np.sin(u * 17 + v * 2) * v + .012 * np.sin(u * 6.3 + 1) * v; return .115 + xx, y, z
g = grid('shirt', 34, 16, shirt, SHIRT); mod(g, 'SOLIDIFY', thickness=.004); apply(g); WB.append(g)
def towel(u, v): s = v * .74 - .35; sg = np.sign(s); r = .011; y = np.where(np.abs(s) < .017, yb + r, yb + r - np.abs(s) + .017); z = .20 + np.where(np.abs(s) < .017, s * .65, sg * r) + .006 * np.sin(u * 11 + s * 6) * np.clip(np.abs(s) * 6, 0, 1); return -.060 - .150 * u + .004 * np.sin(s * 9), y, z
g = grid('towel', 18, 30, towel, TOWEL); mod(g, 'SOLIDIFY', thickness=.003); apply(g); WB.append(g)
for x in (-.105, -.175, .045, .185): WB.append(bx('peg', (x - .004, yb - .024, .205), (x + .004, yb + .022, .219), .0015, 1, BLK if x > 0 else AWN))
# ---------- 水塔：一圈一圈的不鏽鋼、尖的蓋子、梯子、管子、鐵架
R, h0 = .50, .54; pr = [(0, 0), (R - .02, 0), (R, .020)]
for i in range(9): y = .05 + i * .115; pr += [(R, y), (R + .010, y + .012), (R + .010, y + .026), (R, y + .038)]
pr += [(R, 1.10), (R + .016, 1.108), (R + .016, 1.122), (R - .01, 1.130), (.30, 1.215), (.205, 1.235), (.205, 1.262), (.215, 1.264), (.215, 1.278), (.20, 1.284), (.05, 1.312), (0, 1.314)]
TK.append(lathe('tk', pr, (0, h0, 0), 44, SS)); TK.append(tube('hnd', spline([(-.05, h0 + 1.308, 0), (-.045, h0 + 1.345, 0), (.045, h0 + 1.345, 0), (.05, h0 + 1.308, 0)], 10), .008, 6, SS))
for i in range(4):
    a = .785 + i * 1.571; x, z = math.cos(a) * .47, math.sin(a) * .47; TK.append(bx('leg', (x - .024, 0, z - .024), (x + .024, h0 - .03, z + .024), .003, 1, GAL)); b_ = a + 1.571; x2, z2 = math.cos(b_) * .47, math.sin(b_) * .47; TK.append(rod('brc', (x, .06, z), (x2, h0 - .06, z2), .010, GAL, 5)); TK.append(bx('rl', (min(x, x2) - .024, h0 - .040, min(z, z2) - .024), (max(x, x2) + .024, h0 - .002, max(z, z2) + .024), .002, 1, GAL))
for s in (-1, 1): TK.append(rod('ld', (.13 * s, .05, R + .062), (.13 * s, h0 + 1.16, R + .062), .010, GAL, 6)); TK.append(rod('ld', (.13 * s, h0 + 1.10, R + .062), (.13 * s, h0 + 1.10, R - .02), .008, GAL, 5))
for i in range(6): y = .20 + i * .27; TK.append(rod('lr', (-.13, y, R + .062), (.13, y, R + .062), .008, GAL, 6))
TK.append(tube('tp', spline([(.42, h0 + 1.02, .22), (.56, h0 + 1.02, .30), (.60, h0 + .96, .32), (.60, .30, .32), (.60, .05, .32)], 20), .016, 8, GAL)); TK.append(tube('tp', spline([(-.30, h0 + .06, .38), (-.40, h0 + .06, .52), (-.42, h0 - .02, .54), (-.42, .05, .54)], 14), .020, 8, GAL)); TK.append(blob('vl', (-.42, h0 - .20, .54), (.030, .034, .030), 10, GAL))
# ---------- 路燈：搪瓷的燈罩，外面綠、裡面白；瓷的燈座、吊環，夾在鋼索上
LS.append(lathe('sho', [(.236, -.002), (.238, .002), (.232, .008), (.200, .034), (.140, .072), (.085, .108), (.060, .126), (.050, .140), (.047, .190), (.043, .196), (.030, .200), (0, .201)], (0, 0, 0), 44, GRN)); LS.append(lathe('shi', [(.235, -.0018), (.228, .004), (.196, .030), (.136, .068), (.081, .104), (.046, .118), (0, .119)][::-1], (0, 0, 0), 44, WHI)); LS.append(lathe('skt', [(0, .118), (.034, .118), (.036, .112), (.036, .076), (.030, .070), (.022, .068), (0, .067)][::-1], (0, 0, 0), 20, BLK)); LS.append(lathe('ins', [(0, .200), (.020, .200), (.026, .206), (.026, .216), (.018, .221), (.018, .228), (.024, .233), (.024, .242), (.014, .249), (0, .250)], (0, 0, 0), 18, WHI)); LS.append(ring('lp', (0, .268, 0), .018, .0042, 'x', 16, 6, GAL))
LS.append(bx('clp', (-.010, .280, -.030), (.010, .302, .030), .003, 1, GAL)); LS.append(tube('lw', spline([(.012, .235, .010), (.045, .262, .040), (.030, .300, .090), (.006, .288, .180)], 14), .0045, 5, BLK))
for a in np.arange(8) / 8 * 6.2832: LS.append(rod('grd', (math.cos(a) * .222, -.002, math.sin(a) * .222), (math.cos(a) * .070, -.080, math.sin(a) * .070), .0016, GAL, 4))
LS.append(ring('grr', (0, -.080, 0), .070, .0020, 'y', 20, 4, GAL)); LS.append(ring('grr', (0, -.044, 0), .142, .0018, 'y', 26, 4, GAL))
# ---------- 屋頂的天線：魚骨頭一樣的橫桿，被風吹得有點斜
AN += [rod('ap', (0, 0, 0), (.035, 1.55, .010), .011, GAL, 6), rod('ab', (-.42, 1.40, -.03), (.52, 1.44, .05), .0075, GAL, 5)]
for i in range(9): x = -.38 + i * .105; l = .30 - i * .017; AN.append(rod('ae', (x, 1.402 + i * .0045, -l - .02 + i * .006), (x, 1.402 + i * .0045, l - .02 + i * .006), .0036, GAL, 4))
AN += [bx('abx', (-.02, 1.355, -.015), (.07, 1.392, .035), .004, 1, BLK), tube('aw', spline([(.02, 1.36, .01), (.05, 1.10, .035), (.022, .80, .022), (.035, .30, .03), (.05, 0, .06)], 22), .0034, 4, BLK), rod('as', (.022, .98, .006), (-.42, 0, .20), .0022, GAL, 3), rod('as', (.022, .98, .006), (.44, 0, .16), .0022, GAL, 3)]
DIM = {'shi': .055, 'skt': .10, 'grd': .06, 'grr': .06, 'lp': .5}
for o in LS:
    k = DIM.get(o.name.split('.')[0], 1.0); set_attr(o, 'tint', np.full((len(o.data.vertices), 3), .5 * k, 'f4'))
if __name__ == '__main__':
    lv = LV.obj('hlv'); SE = dict(winA=WA, winB=WB, awn=AW, tank=TK, lampsh=LS, ant=AN); log({k: sum(len(o.data.vertices) for o in v) for k, v in SE.items()}, 'leaf', len(lv.data.vertices)); mv = lambda L, t: [set_verts(o, to_b(to_w(verts(o)) + np.array(t))) for o in L]; PL_ = dict(winA=(0, 0, 0), winB=(3, 0, 0), awn=(6, 0, 0), tank=(0, 0, 6), lampsh=(3, 0, 6), ant=(6, 0, 6))
    if sys.argv[1] == 'look':
        import bpy
        im = bpy.data.images.load(D + 'out/t/leafs_a.webp'); m = bpy.data.materials.new('lf'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color']); lv.data.materials.append(m)
        for k, v in SE.items(): mv(v, PL_[k])
        mv([lv], PL_['winB']); mv(AW, (-6, 0, 0)); V_ = {'a': ((0, .45, .1), [(.35, -.35, 1)], 2.2), 'b': ((3, .42, .2), [(.30, -.30, 1)], 2.3), 't': ((0, 1.0, 6), [(.4, -.10, 1)], 3.9), 'l': ((3, .10, 6), [(.5, -.35, 1)], .85), 'n': ((6, .9, 6), [(.5, -.15, 1)], 2.8)}; w_ = sys.argv[3]
        for i, k in enumerate(w_): at, dr, d = V_[k]; shot(D + sys.argv[2] + str(i), at, dr, d, size=520, spp=12)
        from PIL import Image; im = [Image.open(D + sys.argv[2] + str(i) + '.jpg') for i in range(len(w_))]; W2 = Image.new('RGB', (520 * len(im), 520)); [W2.paste(q, (520 * i, 0)) for i, q in enumerate(im)]; W2.save(D + sys.argv[2] + '.jpg', quality=88)
    if sys.argv[1] == 'bake':
        vertex_ao([lv], n=28, dist=.16, key='ao2'); set_attr(lv, 'ao', np.clip(np.asarray(attr(lv, 'ao')).reshape(-1) * (.25 + .75 * np.asarray(attr(lv, 'ao2')).reshape(-1)), 0, 1)); lv.data.attributes.remove(lv.data.attributes['ao2']); lv.hide_render = True
        for k, v in SE.items():
            mv(v, PL_[k])
            for o in v:
                n_ = o.name.split('.')[0]; dense({'tank': .34, 'ant': .3, 'awn': .55, 'lampsh': 1.2, 'winB': .6, 'winA': .9}[k] * (1.5 if n_ in ('shirt', 'towel', 'pot') else 1), o)
        fl = [grid('wall', 2, 2, lambda u, v: (-2 + u * 10, -2 + 5 * v, 0 * u - .001), None)]
        J, A, B = prop('high', WA, int(sys.argv[2]), nsize=int(sys.argv[3]), keep=[(k, SE[k]) for k in ('winB', 'awn', 'tank', 'lampsh', 'ant')], floor=fl, q=74, nq=74, margin=.0020)
        for o, k in zip(J, SE): mv([o], tuple(-x for x in PL_[k]))
        export('high', [*[dict(o=o, name=k) for o, k in zip(J, SE)], dict(o=lv, tex='leafs', name='winB', mul=.78)])
