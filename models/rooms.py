"""亮著的窗戶裡面：五個小房間。燈光、影子、透過窗簾的光都先算好，烘進同一張貼圖（rooms_a.webp，透明度放的是有多亮）。
   k 廚房、l 客廳、b 書房、t 關了燈開著電視的房間、d 番茄後面的飯桌。
   原點跟 high.py 的窗框一樣：窗洞左右的正中間、下緣、牆面上，朝 +z 是巷子；房間往 -z。窗洞 1.0 × 0.8（d 是 1.1 × 1.0），牆厚 0.10。
   窗台板在窗框下緣上面一點（SY），東西又靠著玻璃放，從巷子裡往上看才看得到。
   人在下面往上看，看到的多半是天花板、燈、窗簾的上半截、窗台上的東西，所以這幾樣做得最細；怎麼看都看不到的面不輸出。
   THREADS=4 python rooms.py look 輸出 klbtd ／ python rooms.py bake 2048"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mats import *
import kit2
reset(); import leafkit; from leafkit import Leaves, pipe, heartleaf, blade, path
rng = np.random.default_rng(217); U = rng.uniform; GAP = 8.0; ORDER = 'klbtd'; T = .10; SY = .050; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
ROOM = {k: [] for k in ORDER}; HIDE = {k: [] for k in ORDER}; LIGHT = {k: [] for k in ORDER}; cur = 'k'
def add(*o): ROOM[cur].extend(o); return o[0]
def bx(name, a, b, r, s, m): return add(box(name, tuple(min(p, q) for p, q in zip(a, b)), tuple(max(p, q) for p, q in zip(a, b)), r, s, m))
def rod(name, a, b, r, m, k=8): return add(tube(name, [tuple(a), tuple(b)], r, k, m))
def lat(name, prof, c, seg, m, axis='y'): return add(lathe(name, prof, c, seg, m, axis))
# ---------- 材質 ----------
def paint(name, col, dirt=1.0, var=.05, rough=.9):
    """牆上的漆：不太平，角落舊舊的"""
    m = Mat(name); n1, n2, n3 = m.noise(2.2, 4, .55), m.noise(14, 5, .6), m.noise(160, 3); a = m.ao(.30); c0 = lin(col); c = m.mix(n1, tuple(x * (1 - var) for x in c0), tuple(min(1, x * (1 + var)) for x in c0)); c = m.mix(((1 - a) * .55 + (n2 - .56).max(0) * .9).min(1) * dirt * .55, c, '#6b5a47'); m.done(col=c, rough=rough, height=n1 * .0020 + n2 * .0007 + n3 * .00012); return m.m
def boards(name, col, ax, w=.10, gap=.0030, dark='#7d7466'):
    """一條一條的天花板：ax 是跨過木條的方向（0 是 x、2 是 z）"""
    m = Mat(name); p = m.w(); u = (p[ax] / w + 100).fract(); i = (p[ax] / w + 100).floor(); e = (u - .5).abs() * -2 + 1; g = e.step(gap / w * 2.2, gap / w * .8); n = m.noise(5, 4, .6, p=m.vec(p[0], i * 7.3, p[2])); s = m.noise(3, 3, .6); a = m.ao(.25); c0 = lin(col); c = m.mix(n, tuple(x * .93 for x in c0), tuple(min(1, x * 1.05) for x in c0)); c = m.mix((s - .55).max(0) * 1.6, c, '#9a835e'); c = m.mix((1 - a) * .5, c, '#5d5040'); m.done(col=m.mix(g, c, dark), rough=.62, height=g * -.0022 + n * .0002); return m.m
def tiles(name, col, ax, s=.108, grout='#8d8676'):
    """白瓷磚：ax 是橫的那個方向。縫裡黃黃的"""
    m = Mat(name); p = m.w(); q = p[ax] / s + 100, p[1] / s + 100; g = None
    for t in q: e = (t.fract() - .5).abs() * -2 + 1; k = e.step(.050, .026); g = k if g is None else g.max(k)
    n = m.noise(1, 0, p=m.vec(q[0].floor() * 3.7, q[1].floor() * 5.1, 0)); d = m.noise(5, 5, .6); a = m.ao(.12); c0 = lin(col); c = m.mix(n, tuple(x * .93 for x in c0), tuple(min(1, x * 1.05) for x in c0)); c = m.mix((d - .5).max(0) * .9 + (1 - a) * .4, c, '#8a7348'); m.done(col=m.mix(g, c, grout), rough=m.mix(g, .16, .85), height=g * -.0012 + n * .0003); return m.m
def cloth(name, col, thin=.55, weave=900, stripe=None):
    """窗簾：光從後面透過來（thin 是透多少）"""
    m = Mat(name); w = m.w(); f = m.noise(1, 2, .6, p=w * (weave, weave * .4, weave)); g = m.noise(1, 2, .6, p=w * (weave * .4, weave, weave * .4)); n = m.noise(9, 4); c0 = lin(col); c = m.mix(f * .5 + g * .5, tuple(x * .86 for x in c0), tuple(min(1, x * 1.10) for x in c0)); c = m.mix((n - .5).max(0) * .5, c, tuple(x * .80 for x in c0))
    if stripe: c = m.mix(((w[1] * stripe[1]).fract() * -1 + stripe[2]).step(-.015, .015), c, stripe[0])
    m.done(col=c, rough=.95, height=f * .0002 + g * .0002); t = m.t; tr = m._n('ShaderNodeBsdfTranslucent'); put(t, tr.inputs['Color'], c); mx = m._n('ShaderNodeMixShader'); mx.inputs[0].default_value = thin; t.links.new(m.bsdf.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], m.out.inputs[0]); return m.m
def lamp(name, col, e):
    m = Mat(name); m.done(col=(0, 0, 0)); em = m._n('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = e; m.t.links.new(em.outputs[0], m.out.inputs[0]); return m.m
def glassy(name, col, rough=.05, trans=1.0):
    m = Mat(name); m.done(col=col, rough=rough); m.bsdf.inputs['Transmission Weight'].default_value = trans; m.bsdf.inputs['IOR'].default_value = 1.45; return m.m
def glaze(name, col, band=None, y0=0.0):
    """碗盤的釉。band：(顏色, 從多高, 到多高)，一圈一圈的"""
    m = Mat(name); n = m.noise(30, 4); c = m.mix(n, tuple(x * .94 for x in lin(col)), col)
    if band: y = m.w()[1]; [c := m.mix((y - (y0 + a)).step(-.0006, .0006) * (y - (y0 + b)).step(.0006, -.0006), c, k) for k, a, b in band]
    m.done(col=c, rough=.14, height=n * .0002); return m.m
def leafy(name, a, b):
    m = Mat(name); n = m.noise(26, 4); c = m.mix(n, a, b); m.done(col=c, rough=.42); t = m.t; tr = m._n('ShaderNodeBsdfTranslucent'); put(t, tr.inputs['Color'], m.mix(n, tuple(x * 1.6 for x in lin(a)), tuple(min(1, x * 1.8) for x in lin(b)))); mx = m._n('ShaderNodeMixShader'); mx.inputs[0].default_value = .38; t.links.new(m.bsdf.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], m.out.inputs[0]); return m.m
WARM, COOL = (1, .735, .435), (.86, .945, 1.0); SS = steel('ss', '#c3c6c4', .26, 'n', dirt=.5); BRASS = steel('brass', '#b9914c', .28, 'n', dirt=1.0); WHT = plastic('wht', '#e4e0d4', .34, r=.0016); BLK = plastic('blk', '#1b1a1a', .45); WD = wood('wd', '#8a6238', '#4a3018', 'x', .50); WDY = wood('wdy', '#7c5630', '#40291a', 'y', .50); WDZ = wood('wdz', '#8a6238', '#4a3018', 'z', .50); BAM = wood('bam', '#c9a45e', '#8a6a34', 'y', .52, r=.001); CLAY = concrete('clay', '#a2583a', .82, .002); SOIL = plastic('soil', '#2e2118', .95); STONE = concrete('stone', '#b9b2a4', .55, .004); CORD = plastic('cord', '#d8d2c2', .6)
GRN = leafy('grn', '#2f5a2a', '#6f9a44'); GRN2 = leafy('grn2', '#456b32', '#93b05a'); BOWL = '#ece8dc'
# ---------- 共用的 ----------
def shell(xl, xr, h, d, ceil, wl, wr, wb, floor=-.55, jamb=None, sill=None, fl=None, sy=SY, hw=.5, hh=.8):
    """窗洞的內緣、窗台板、天花板、三面牆；朝巷子那面牆的裡側和地板只拿來彈光"""
    J = jamb or paint('jamb' + cur, '#d9d2c2'); g = lambda n, nu, nv, f, m, flip=True: add(grid(n, nu, nv, f, m, flip=flip))     # 每一面都要朝屋裡：朝外的面，cull 會當成看不到
    for s in (-1, 1): g('jmb', 2, 8, lambda u, v, s=s: (s * hw + 0 * u, hh * v, -T * u), J, flip=s > 0)
    g('jmbt', 8, 2, lambda u, v: (hw * (2 * u - 1), hh + 0 * u, -T * v), J); bx('sill', (-hw - .06, sy - .032, -T - .115), (hw + .06, sy, -.024), .006, 3, sill or STONE)
    nx, nz, ny = [max(2, round(k / .16)) for k in (xl + xr, d - T, h - floor)]; X = lambda u: -xl + (xl + xr) * u; Z = lambda v: -T - (d - T) * v; Y = lambda v: floor + (h - floor) * v
    g('ceil', nx, nz, lambda u, v: (X(u), h + 0 * u, Z(v)), ceil); g('wl', nz, ny, lambda u, v: (-xl + 0 * u, Y(v), Z(1 - u)), wl); g('wr', nz, ny, lambda u, v: (xr + 0 * u, Y(v), Z(u)), wr); g('wb', nx, ny, lambda u, v: (X(u), Y(v), -d + 0 * u), wb, flip=False); g('floor', nx, nz, lambda u, v: (X(u), floor + 0 * u, Z(1 - v)), fl or paint('fl' + cur, '#7a6450'))
    F = paint('front' + cur, '#cfc7b6'); H = HIDE[cur]
    for a, b, c, e in ((-xl, -hw - .003, floor, h), (hw + .003, xr, floor, h), (-hw - .003, hw + .003, floor, sy - .035), (-hw - .003, hw + .003, hh + .003, h)): H.append(box('frn', (a, c, -T), (b, e, -.004), 0, 1, F))
def drape(x0, x1, y0, y1, z, n, amp, mat, seed=0, nv=18, gather=.75, hem=True):
    """一片窗簾：上面抓褶、往下慢慢鬆開。褶子有寬有窄，不會一模一樣"""
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4); k = max(24, int(n * 11)); f = lambda u: u * n + .16 * np.sin(u * n * 1.9 + ph[0]) + .10 * np.sin(u * n * 3.3 + ph[1])
    def P(u, v):
        t = 1 - v; a = f(u) * 2 * np.pi; w = amp * (gather + (1 - gather) * t) * (1 + .28 * np.sin(u * 7 + ph[2] + t * 1.4)); s = np.sin(a + .35 * np.sin(t * 2.6 + ph[3] + u * 4)); s = np.sign(s) * np.abs(s) ** .80
        return x0 + (x1 - x0) * u + .22 * amp * np.cos(a) * (.4 + .6 * t) + .010 * np.sin(t * 3 + u * 9 + ph[1]) * t, y0 + (y1 - y0) * v + (.004 * np.sin(a * .5) if hem else 0) * t, z + w * s + .012 * np.sin(t * 2.2 + u * 5 + ph[0]) * t
    return add(grid('drape', k, nv, P, mat))
def rail(x0, x1, y, z, m, knobs=True):
    rod('rail', (x0, y, z), (x1, y, z), .0085, m, 10)
    if knobs: [lat('knob', [(0, -.016), (.009, -.014), (.015, -.004), (.015, .005), (.009, .015), (0, .018)], (x, y, z), 14, m, (s, 0, 0)) for x, s in ((x0, -1), (x1, 1))]
def rose(x, y, z, l, m=WHT, r=.0032): lat('rose', [(.0, -.026), (.012, -.025), (.030, -.012), (.042, -.002), (.044, 0)], (x, y, z), 24, m); rod('cable', (x, y - .024, z), (x, y - l, z), r, CORD, 6)
def bulb(x, y, z, r, m): add(blob('bulb', (x, y, z), (r, r * 1.12, r), 20, m)).visible_shadow = False
def point(x, y, z, e, col=WARM, r=.028): LIGHT[cur].append(('POINT', (x, y, z), e, col, r))
EN = plastic('en', '#2f6654', .22, r=.0012); ENW = plastic('enw', '#f1ecdc', .28, r=.0010, dirt=.3); BU = lamp('bu', (1, .80, .52), 26)
def shade(x, y, z, R, l, outer, h=.55):     # 琺瑯燈罩：外面有顏色，裡面是白的
    rose(x, y + l, z, l - R * h - .034); p = [(.16, h + .16), (.20, h + .15), (.21, h + .02), (.28, h - .02), (.62, h * .55), (.93, .05), (1.0, 0)]; lat('shd', [(a * R, b * R) for a, b in p], (x, y, z), 44, outer); lat('shi', [(a * R * .985, b * R - .0016) for a, b in p[::-1]], (x, y, z), 44, ENW); lat('lip', [(R, 0), (R * 1.016, .002), (R * 1.012, -.0045), (R * .985, -.002)], (x, y, z), 44, outer); lat('sock', [(0, .075), (.017, .074), (.019, .020), (.0, .018)], (x, y + R * h - .055, z), 16, BLK)
    bulb(x, y + R * .20, z, .030, BU); point(x, y + R * .10, z, 9)
def bowl(x, y, z, r, m, up=True, seg=26):      # 飯碗：圈足、弧形的邊；倒扣也行
    s = 1 if up else -1; p = [(.0, .008), (.36, .006), (.40, 0), (.44, .002), (.42, .07), (.62, .16), (.85, .36), (.97, .58), (1.0, .70), (.965, .70), (.93, .58), (.80, .38), (.56, .20), (.30, .13), (0, .12)]; return lat('bowl', [(a * r, s * b * r) for a, b in (p if up else p[::-1])], (x, y, z), seg, m)
def plate(x, y, z, r, m): return lat('plate', [(0, .004), (.55 * r, .004), (.58 * r, 0), (.62 * r, .003), (.86 * r, .013), (r, .020), (r * .995, .0235), (.84 * r, .0165), (.60 * r, .0075), (0, .0070)], (x, y, z), 32, m)
def green(L, m, name='leaf'):
    o = L.obj(name); o.data.materials.clear(); o.data.materials.append(m)
    for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
    return add(o)
def book(x, y, z, w, h, t, col, ry=0.0, flat=True, page='#ddd2b8'):
    """一本書：封面、內頁。flat 是平放"""
    n = 'bk%d' % len(bpy.data.materials); C = plastic(n, col, .62, r=.0008, grain=1.0); Pm = quick(n + 'p', page, .9); a = (w, t, h) if flat else (t, h, w); o = []; k = .0022
    if flat: o += [box('bkc', (-w / 2, 0, -h / 2), (w / 2, k, h / 2), .0008, 1, C), box('bkc', (-w / 2, t - k, -h / 2), (w / 2, t, h / 2), .0008, 1, C), box('bks', (-w / 2 - .001, 0, -h / 2), (-w / 2 + k, t, h / 2), .001, 1, C), box('bkp', (-w / 2 + k, k, -h / 2 + .003), (w / 2 - .004, t - k, h / 2 - .003), 0, 1, Pm)]
    else: o += [box('bkc', (-t / 2, 0, -w / 2), (-t / 2 + k, h, w / 2), .0008, 1, C), box('bkc', (t / 2 - k, 0, -w / 2), (t / 2, h, w / 2), .0008, 1, C), box('bks', (-t / 2, 0, w / 2 - k), (t / 2, h, w / 2 + .001), .001, 1, C), box('bkp', (-t / 2 + k, .003, -w / 2 + .004), (t / 2 - k, h - .003, w / 2 - k), 0, 1, Pm)]
    j = join(o); v = to_w(verts(j)); c, s = math.cos(math.radians(ry)), math.sin(math.radians(ry)); set_verts(j, to_b(np.stack([v[:, 0] * c + v[:, 2] * s + x, v[:, 1] + y, -v[:, 0] * s + v[:, 2] * c + z], 1))); return add(j)
# ==================== k 廚房 ====================
cur = 'k'; TX, TZ = tiles('tx', '#d9d3c0', 0), tiles('tz', '#d9d3c0', 2); PVC = boards('pvc', '#d8cfb8', 0, .10)
shell(1.15, 1.05, 1.22, 1.9, PVC, TZ, TZ, TX, jamb=TZ, sill=TX)
for s in (0, 1): x = (-1.15, 1.05)[s]; bx('cove', (x, 1.192, -T), (x + (.022 if s == 0 else -.022), 1.22, -1.9), .004, 2, WHT)
bx('cove', (-1.15, 1.192, -1.9), (1.05, 1.22, -1.878), .004, 2, WHT)
def opal(x, y, z, R, l, h=.62):              # 奶白玻璃的燈罩：整個會亮，天花板也照得到
    m = Mat('opal'); g = m.w(); d = ((g[1] - (y + R * .30)) / (R * .75)); d = (d * d * -1.6).exp(); m.done(col='#efe3c8', rough=.18); em = m._n('ShaderNodeEmission'); put(m.t, em.inputs[0], m.mix(d, (1, .62, .30), (1, .79, .50))); put(m.t, em.inputs[1], d * 3.0 + .75); ad = m._n('ShaderNodeAddShader'); m.t.links.new(m.bsdf.outputs[0], ad.inputs[0]); m.t.links.new(em.outputs[0], ad.inputs[1]); m.t.links.new(ad.outputs[0], m.out.inputs[0])
    rose(x, y + l, z, l - R * h - .030); p = [(.17, h + .02), (.24, h), (.40, h * .93), (.62, h * .76), (.82, h * .50), (.95, h * .22), (1.0, 0)]; o = [lat('ops', [(a * R, b * R) for a, b in p], (x, y, z), 48, m.m), lat('opi', [(a * R * .975, b * R - .002) for a, b in p[::-1]], (x, y, z), 48, m.m), lat('opl', [(R, 0), (R * 1.012, .001), (R * 1.012, -.004), (R * .975, -.002)], (x, y, z), 48, m.m)]
    lat('opc', [(.050, -.004), (.050, .012), (.026, .034), (.012, .038), (.012, .075), (0, .076)][::-1], (x, y + R * h, z), 26, BRASS); bulb(x, y + R * .24, z, .027, BU); point(x, y + R * .30, z, 9, r=.05)
    for q in o: q.visible_shadow = False
opal(.235, .975, -.66, .155, .245)
# 窗前的瀝水架：鐵絲一條一條，碗倒扣著，下面掛著杓子和漏杓
RY0, RZ0, RZ1, RX0, RX1 = .455, -.165, -.385, -.475, .075
for z in (RZ0, RZ1): rod('rk', (RX0, RY0, z), (RX1, RY0, z), .0036, SS); rod('rk', (RX0, RY0 + .052, z), (RX1, RY0 + .052, z), .0030, SS)
for x in (RX0, RX1): rod('rk', (x, RY0, RZ0), (x, RY0, RZ1), .0036, SS); rod('rk', (x, RY0 + .052, RZ0), (x, RY0 + .052, RZ1), .0030, SS); [rod('rk', (x, RY0, z), (x, RY0 + .052, z), .0030, SS) for z in (RZ0, RZ1)]; add(tube('rh', [(x, RY0 + .052, RZ1), (x, 1.10, RZ1 - .01), (x, 1.22, RZ1 - .01)], .0034, 6, SS)); add(tube('rh', [(x, RY0 + .052, RZ0), (x, 1.22, RZ0 - .012)], .0034, 6, SS))
for i in range(1, 18): x = RX0 + (RX1 - RX0) * i / 18; rod('rw', (x, RY0 + .0035, RZ0), (x, RY0 + .0035, RZ1), .0017, SS, 5)
BW = [glaze('g%d' % i, BOWL, b, RY0) for i, b in enumerate(([('#3f5f86', .010, .014), ('#3f5f86', .018, .0195)], [('#a34a3c', .009, .013)], [('#56775f', .010, .0135)]))]
for x, z, r, m in ((-.405, -.265, .060, 0), (-.272, -.285, .062, 1), (-.135, -.262, .058, 0)): bowl(x, RY0 + .006 + r * .70, z, r, BW[m], False)
bowl(-.272, RY0 + .006 + .062 * .70 + .030, -.285, .061, BW[1], False); CUP = glaze('cup', '#d6dccb'); lat('cup', [(0, .080), (.030, .080), (.034, .076), (.036, .002), (.0345, 0), (.033, .003), (.031, .070), (0, .072)], (-.020, RY0 + .006, -.235), 24, CUP); add(tube('cuph', spline([(.016, RY0 + .066, -.235), (.036, RY0 + .060, -.235), (.040, RY0 + .036, -.235), (.018, RY0 + .024, -.235)], 12), .0042, 8, CUP)); lat('glass', [(.0, .098), (.028, .098), (.031, .094), (.034, .002), (.033, 0), (.0318, .003), (.029, .088), (0, .090)], (.040, RY0 + .006, -.330), 22, glassy('gl1', '#dfe9e4', .04))
def hook(x, y, z): add(tube('hk', spline([(x, y + .006, z - .004), (x, y + .008, z + .004), (x, y - .006, z + .007), (x, y - .024, z + .004), (x, y - .031, z - .004), (x, y - .024, z - .010)], 12), .0016, 5, SS))
def ladle(x, y, z, a, L, r, kind):          # 掛著的：湯杓、漏杓、鍋鏟
    hook(x, y, z); y0 = y - .028; q = spline([(x, y0, z), (x + .004, y0 - L * .5, z + .004), (x + .006, y0 - L, z + .002)], 12); add(tube('hd', q, np.linspace(.0050, .0034, 12), 8, SS)); add(tube('hl', [(x, y0 + .004, z), (x, y0 - .070, z + .001)], .0072, 10, WDY)); e = q[-1]
    if kind == 'ladle': o = lat('ldl', [(math.sin(t) * r, -math.cos(t) * r * .62) for t in np.linspace(0, 1.52, 9)] + [(math.sin(t) * r * .97, -math.cos(t) * r * .62 + .0014) for t in np.linspace(1.52, 0, 9)], (0, 0, 0), 26, SS, (.10, .55, -.83)); v = to_w(verts(o)); set_verts(o, to_b(v + e + np.array([0, -r * .55, .012])))
    if kind == 'skim': c = e + np.array([0, -r, 0]); [add(ring('sk', c + np.array([0, 0, -.010 * (1 - (k / 5) ** 2)]), r * k / 5, .0011 if k < 5 else .0024, 'z', 34, 5, BAM if k == 5 else SS)) for k in range(1, 6)]; [add(tube('skr', [c + np.array([0, 0, -.010]), c + np.array([math.cos(b) * r * .6, math.sin(b) * r * .6, -.0065]), c + np.array([math.cos(b) * r, math.sin(b) * r, 0])], .0010, 4, SS)) for b in np.arange(12) * math.pi / 6]
    if kind == 'turn': add(poly('trn', [(e[0] - .036, e[1] - .095), (e[0] + .036, e[1] - .095), (e[0] + .030, e[1] - .010), (e[0] + .008, e[1] + .002), (e[0] - .008, e[1] + .002), (e[0] - .030, e[1] - .010)], .0016, e[2] - .0008, .0005, 1, SS))
ladle(-.400, RY0, RZ0, 0, .135, .046, 'ladle'); ladle(-.250, RY0, RZ0, 0, .120, .052, 'skim'); ladle(-.115, RY0, RZ0, 0, .115, .0, 'turn')
# 窗台：醬油瓶、鹽罐、插在玻璃杯裡的蔥
SOY = glassy('soy', '#4a2410', .10, .75); lat('soy', [(0, .001), (.030, .001), (.033, .005), (.033, .120), (.030, .138), (.014, .168), (.0125, .196), (.014, .200), (0, .201)], (.120, SY + .0005, -.075), 28, SOY); lat('soyc', [(0, .222), (.0135, .221), (.0150, .217), (.0150, .197), (0, .196)], (.120, SY + .0005, -.075), 24, plastic('rc', '#a8342a', .4)); add(grid('soyl', 26, 1, lambda u, v: (.120 + .0334 * np.cos(math.pi * (.08 + .84 * u)), SY + .040 + .055 * v, -.075 + .0334 * np.sin(math.pi * (.08 + .84 * u))), plastic('lab', '#d9c8a0', .75), flip=True))
lat('salt', [(0, .001), (.032, .001), (.036, .006), (.037, .060), (.030, .072), (.028, .078), (0, .078)], (.215, SY + .0005, -.098), 26, glaze('salt', '#c9d3cf', [('#5b7a94', .030, .036)], 0)); lat('saltl', [(.031, .078), (.032, .084), (.020, .092), (.006, .094), (.007, .104), (0, .106)], (.215, SY + .0005, -.098), 26, glaze('salt2', '#c9d3cf'))
gx, gz = .365, -.078; lat('jar', [(0, .004), (.030, .004), (.034, .008), (.037, .098), (.0375, .100), (.0355, .098), (.032, .010), (0, .009)], (gx, SY + .0005, gz), 26, glassy('gl2', '#e6f0ea', .03)); lat('wtr', [(0, .0095), (.0318, .0105), (.0335, .050), (0, .050)], (gx, SY + .0005, gz), 24, glassy('gl3', '#dcebe0', .0)); L = Leaves()
for i in range(8):
    a = i * 2.4; r = .010 + .006 * (i % 3); b = np.array([gx + math.cos(a) * r, SY + .012, gz + math.sin(a) * r]); h = U(.17, .30); p = spline([b, b + (math.cos(a) * .008, h * .4, math.sin(a) * .006), b + (math.cos(a) * .024, h * .75, math.sin(a) * .012), b + (math.cos(a) * .055 + U(-.02, .02), h, math.sin(a) * .018)], 14); pipe(L, p, np.interp(np.linspace(0, 1, 14), [0, .3, .9, 1], [.0042, .0036, .0026, .0006]), 'stem', 7)
green(L, GRN); drape(.355, .535, -.25, .915, -.190, 3.0, .020, cloth('kc', '#e8e2d0', .55, stripe=('#8aa3b4', 13, .30)), 3); rail(-.60, .60, .925, -.190, BRASS)
# 左邊牆上的吊櫃，上面疊著蒸籠；裡面牆上一排罐子
CB = wood('cb', '#a07c52', '#6b4a2c', 'y', .42, paint='#cdbf9b'); bx('cab', (-1.148, .33, -1.72), (-.86, .885, -.46), .004, 2, CB)
for i in range(3): z0 = -.475 - .41 * i; bx('cabd', (-.862, .345, z0 - .395), (-.846, .870, z0), .003, 2, CB); lat('cabk', [(0, .016), (.008, .015), (.009, .010), (.005, .006), (.006, 0)], (-.846, .42, z0 - .355), 12, BRASS, (1, 0, 0))
def steamer(x, y, z, r, n):
    for i in range(n): lat('stm', [(r * .97, 0), (r, .002), (r, .050), (r * .97, .052), (r * .94, .050), (r * .94, .002)], (x, y + .052 * i, z), 34, BAM); add(ring('stmb', (x, y + .052 * i + .012, z), r + .001, .0036, 'y', 34, 6, BAM)); add(ring('stmb', (x, y + .052 * i + .040, z), r + .001, .0036, 'y', 34, 6, BAM))
    lat('stml', [(r * 1.01, 0), (r * 1.01, .014), (r * .90, .030), (r * .5, .040), (0, .043)], (x, y + .052 * n, z), 34, BAM); add(ring('stmh', (x, y + .052 * n + .050, z), .018, .0045, 'x', 18, 6, BAM))
steamer(-1.00, .887, -.72, .115, 3); steamer(-1.01, .887, -1.10, .095, 2)
bx('shb', (-.45, .905, -1.899), (.80, .925, -1.74), .003, 2, WD)
for i, (c, h) in enumerate((('#8a4a34', .12), ('#c7a25a', .10), ('#5f6d4a', .13), ('#d8d0bc', .09), ('#6a4636', .12), ('#b98a4a', .11))): x = -.36 + i * .205; lat('jr', [(0, .001), (.040, .001), (.043, .006), (.043, h * .8), (.034, h * .92), (.034, h * .95), (0, h * .95)], (x, .925, -1.815), 22, glassy('jg%d' % i, c, .12, .35)); lat('jrl', [(.037, h * .94), (.037, h * 1.10), (.034, h * 1.13), (0, h * 1.13)], (x, .925, -1.815), 22, SS if i % 2 else plastic('jl%d' % i, '#7d2f28', .4))
# ==================== l 客廳 ====================
cur = 'l'; PW = paint('pwl', '#d8c6a2'); shell(1.2, 1.2, 1.25, 1.95, paint('cel', '#ddd2ba'), PW, PW, PW, sill=WD)
for i in range(4): x = -.98 + i * .62; bx('beam', (x - .032, 1.180, -1.95), (x + .032, 1.2505, -T), .005, 2, WDZ)
bx('beamx', (-1.2, 1.165, -1.40), (1.2, 1.2505, -1.33), .006, 2, WD)
LX, LY, LZ, LR = .215, .985, -.66, .152; rose(LX, 1.25, LZ, 1.25 - LY - .150); BUL = lamp('bul', (1, .80, .50), 34); bulb(LX, LY, LZ, .026, BUL); point(LX, LY, LZ, 15, r=.012); EL = lambda th, ph, k=1.0: np.array([LX + math.sin(th) * math.cos(ph) * LR * k, LY + math.cos(th) * LR * .90 * k, LZ + math.sin(th) * math.sin(ph) * LR * k])
for fam in (1, -1):                         # 竹編的燈：兩個方向的竹片一上一下交錯
    for i in range(17): add(tube('wv', [EL(th, i / 17 * 2 * math.pi + fam * (th - .30) * .92, 1 + .010 * fam * math.cos((k + i) * math.pi)) for k, th in enumerate(np.linspace(.30, 2.62, 15))], 1.0, 4, BAM, shape=[(.0011, .0052), (-.0011, .0052), (-.0011, -.0052), (.0011, -.0052)]))
for th, r in ((.30, .0050), (2.62, .0060), (1.45, .0032)): y = LY + math.cos(th) * LR * .9; add(ring('wr', (LX, y, LZ), math.sin(th) * LR * 1.02, r, 'y', 40, 7, BAM))
CL = cloth('cl', '#ecdcba', .72); drape(-.560, -.225, -.25, .925, -.190, 5.2, .026, CL, 11); drape(.395, .560, -.25, .925, -.190, 2.7, .025, CL, 12); rail(-.64, .64, .940, -.190, WD)
# 窗台：老收音機、插在玻璃瓶裡的黃金葛
RD = wood('rdw', '#7a4a28', '#3f2314', 'x', .30, r=.006); RX_, RY_, RZ_ = -.080, SY, -.082; bx('rd', (RX_ - .112, RY_ + .006, RZ_ - .048), (RX_ + .112, RY_ + .146, RZ_ + .048), .016, 4, RD); bx('rdb', (RX_ - .094, RY_ + .020, RZ_ + .0465), (RX_ + .094, RY_ + .132, RZ_ + .0495), .003, 2, plastic('rdb', '#3a2c22', .8)); [bx('rdv', (RX_ - .080, RY_ + .034 + i * .0125, RZ_ + .049), (RX_ + .080, RY_ + .0385 + i * .0125, RZ_ + .0515), .001, 1, BLK) for i in range(7)]; [bx('rdf', (RX_ + s * .085 - .012, RY_, RZ_ - .035), (RX_ + s * .085 + .012, RY_ + .008, RZ_ + .035), .003, 1, BLK) for s in (-1, 1)]; add(tube('ant', [(RX_ + .095, RY_ + .140, RZ_ + .030), (RX_ + .098, RY_ + .165, RZ_ + .030), (RX_ + .205, RY_ + .395, RZ_ + .010)], [.0034, .0030, .0016], 7, SS)); add(blob('antk', (RX_ + .205, RY_ + .397, RZ_ + .010), .0040, 10, SS))
vx, vz = .275, -.082; lat('vase', [(0, .003), (.026, .003), (.040, .012), (.047, .036), (.040, .066), (.020, .094), (.0165, .118), (.0205, .128), (.0185, .128), (.0145, .118), (.018, .094), (.037, .066), (.0435, .036), (.037, .014), (0, .008)], (vx, SY + .0005, vz), 30, glassy('vs', '#a9c9b4', .04)); lat('vw', [(0, .009), (.036, .0145), (.0425, .036), (.0375, .060), (0, .060)], (vx, SY + .0005, vz), 26, glassy('vsw', '#d5e6d8', 0)); L = Leaves(); L2 = Leaves()
for i, (az, h, r) in enumerate(((.5, .30, .11), (2.2, .34, .13), (3.6, .25, .12), (5.0, .22, .09), (1.3, .19, .15), (2.9, .16, .17), (5.8, .27, .13))):
    b = np.array([vx, SY + .030, vz]); hd = np.array([math.cos(az), 0, math.sin(az) * .45]); p = spline([b, (vx + hd[0] * .006, SY + .120, vz + hd[2] * .006), b + hd * r * .55 + (0, h * .85, 0), b + hd * r + (0, h - .02 * (i % 3), 0)], 14); pipe(L, p, np.linspace(.0026, .0016, 14), 'stem', 5)
    for k, t in enumerate((.55, .78, 1.0)): q = p[min(13, int(t * 13))]; heartleaf(L if (i + k) % 2 else L2, q, az + (.9 if k % 2 else -.7) * (t < 1), U(.052, .078), U(-.75, -.05), U(-.4, .4), (1, 1, 1))
green(L, GRN); green(L2, GRN2)
# 左牆的書櫃頂、右牆一幅畫
bx('bc', (-1.198, -.50, -1.60), (-.93, .84, -.55), .005, 2, WDY); [book(-1.06 + U(-.01, .01), .842, -.66 - .040 * i - U(0, .006), .16, U(.19, .26), .034, c, 90, False) for i, c in enumerate(('#7a3b34', '#39536a', '#c2a269', '#4f6247', '#8c5d3c', '#ded3bd', '#54465c', '#a5703f', '#31474a'))]
bx('pf', (1.176, .52, -1.12), (1.199, 1.02, -.52), .005, 2, WDZ); bx('pfi', (1.172, .56, -1.08), (1.178, .98, -.56), 0, 1, plastic('pfi', '#b9a57e', .8))
# ==================== b 書房（白色的燈） ====================
cur = 'b'; PB = paint('pwb', '#c9ccc4'); shell(1.1, 1.15, 1.20, 1.85, paint('ceb', '#d9dad2'), PB, PB, PB, sill=STONE)
RL = lamp('rl', (.72, .90, 1.0), 15); CXB, CZB = .185, -.70; lat('pl', [(0, -.004), (.150, -.004), (.176, -.012), (.180, -.020), (.176, -.024), (.150, -.018), (.060, -.020), (.054, -.052), (.046, -.058), (0, -.060)], (CXB, 1.20, CZB), 52, WHT); add(ring('tb', (CXB, 1.20 - .044, CZB), .128, .0135, 'y', 72, 14, RL)); [add(tube('clp', [(CXB + math.cos(a) * .128, 1.181, CZB + math.sin(a) * .128), (CXB + math.cos(a) * .143, 1.168, CZB + math.sin(a) * .143), (CXB + math.cos(a) * .145, 1.150, CZB + math.sin(a) * .145), (CXB + math.cos(a) * .128, 1.1405, CZB + math.sin(a) * .128)], .0018, 5, SS)) for a in (.6, 2.7, 4.8)]; bx('stt', (CXB - .128 - .018, 1.1375, CZB - .016), (CXB - .128 + .018, 1.1745, CZB + .016), .004, 2, WHT); LIGHT['b'].append(('DISK', (CXB, 1.128, CZB), 5.5, COOL, .25))
rod('pc', (CXB + .035, 1.143, CZB + .02), (CXB + .035, .800, CZB + .02), .0013, CORD, 5); add(blob('pcb', (CXB + .035, .788, CZB + .02), (.008, .013, .008), 14, plastic('pcb', '#c9a24a', .4))); bx('cond', (-1.09, 1.183, CZB - .009), (CXB - .17, 1.2005, CZB + .009), .004, 2, WHT)
CC = cloth('cc', '#8fa3ad', .42); drape(-.560, -.300, -.25, .915, -.190, 4.0, .025, CC, 21); drape(.440, .565, -.25, .915, -.190, 2.0, .022, CC, 22); rail(-.62, .62, .930, -.190, SS)
def crane(c, s, ry, col):                   # 紙鶴
    P = np.array([(0, .10, .0), (0, -.30, .10), (.13, -.02, .0), (-.13, -.02, .0), (0, -.02, .36), (0, -.02, -.36), (.92, .30, .08), (-.92, .30, .08), (.10, -.06, .30), (-.10, -.06, .30), (.10, -.06, -.30), (-.10, -.06, -.30), (0, .52, .74), (0, .60, -.78), (0, .36, 1.02), (.018, .50, .72), (-.018, .50, .72)]); F = [(0, 2, 6), (2, 1, 6), (0, 6, 4), (0, 7, 3), (3, 7, 1), (0, 4, 7), (0, 5, 2), (0, 3, 5), (1, 2, 5), (1, 5, 3), (1, 4, 2), (1, 3, 4), (4, 8, 12), (4, 12, 9), (8, 1, 12), (9, 12, 1), (5, 13, 10), (5, 11, 13), (10, 13, 1), (11, 1, 13), (12, 15, 14), (12, 14, 16), (15, 16, 14)]
    a = math.radians(ry); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); return add(mesh('crane', P @ R.T * s + np.asarray(c, float), F, col, False, True))
PP = [cloth('pp%d' % i, c, .30, 2000) for i, c in enumerate(('#d98f84', '#e7c877', '#8fb3a6', '#7f9cc0', '#e9dfcb', '#c78fa8'))]
for j, (x, z, y1, n) in enumerate(((-.215, -.215, .905, 5), (-.095, -.222, .905, 4))):
    rod('str', (x, y1, z), (x, y1 - .130 * n - .060, z), .0008, CORD, 4)
    for i in range(n): y = y1 - .110 - .130 * i; crane((x, y, z), .050, 30 + 67 * i + 40 * j, PP[(i * 2 + j * 3) % 6]); add(blob('bd', (x, y + .034, z), .0052, 10, PP[(i + j) % 6]))
    add(blob('bd', (x, y1 - .130 * n - .066, z), .0070, 10, BRASS))
y = SY + .0005
for t, c, r, w in ((.032, '#3f5a6b', 4, .200), (.026, '#b0563f', -7, .190), (.038, '#d3c39a', 9, .180), (.020, '#4d6650', -3, .165)): book(.085, y, -.094, w, .135, t, c, r); y += t
lat('mug', [(0, .001), (.033, .001), (.036, .005), (.036, .078), (.0345, .080), (.0325, .078), (.032, .012), (0, .010)], (.250, SY + .0005, -.075), 28, glaze('mug', '#e8e4d8', [('#50708a', .052, .066)])); add(tube('mugh', spline([(.285, SY + .064, -.075), (.307, SY + .058, -.075), (.309, SY + .030, -.075), (.285, SY + .018, -.075)], 12), .0046, 8, glaze('mugh', '#e8e4d8'))); [rod('pen', (.243 + .010 * i, SY + .012, -.083), (.232 + .020 * i, SY + .150 + .012 * (i % 2), -.095 + .010 * i), .0034, plastic('pn%d' % i, c, .4), 7) for i, c in enumerate(('#c79a3a', '#2f4a63', '#8f3a32'))]
cx, cz = .362, -.080; lat('pot', [(0, .001), (.028, .001), (.031, .004), (.040, .056), (.045, .058), (.046, .072), (.042, .073), (.038, .060), (0, .058)], (cx, SY + .0005, cz), 26, CLAY); add(grid('cac', 48, 16, lambda u, v: ((.030 * np.sin(np.pi * np.clip(v, .001, .999)) ** .62 * (1 + .10 * np.cos(u * 2 * np.pi * 10))) * np.cos(u * 2 * np.pi) + cx, SY + .054 + .105 * v, (.030 * np.sin(np.pi * np.clip(v, .001, .999)) ** .62 * (1 + .10 * np.cos(u * 2 * np.pi * 10))) * np.sin(u * 2 * np.pi) + cz), GRN, flip=True)); add(grid('cac2', 36, 10, lambda u, v: ((.014 * np.sin(np.pi * np.clip(v, .001, .999)) ** .62 * (1 + .09 * np.cos(u * 2 * np.pi * 8))) * np.cos(u * 2 * np.pi) + cx + .026, SY + .116 + .046 * v, (.014 * np.sin(np.pi * np.clip(v, .001, .999)) ** .62) * np.sin(u * 2 * np.pi) + cz + .006), GRN2, flip=True))
bx('bsh', (.90, .585, -1.50), (1.149, .607, -.42), .003, 2, WDZ); [bx('bsb', (.94, .50, z - .008), (1.148, .586, z + .008), .003, 1, IR_ := BLK) for z in (-.60, -1.30)]; z = -.47
for i in range(22):
    t = U(.018, .044); h = U(.17, .27); book(1.045, .608, z - t / 2, .175, h, t, ('#6b4a3a', '#38566b', '#c9b685', '#7d3a35', '#55704f', '#e0d7c2', '#a77b3f', '#3b3f52')[i % 8], 90, False); z -= t + .0015
    if z < -1.43: break
# ==================== t 關了燈，電視還開著 ====================
cur = 't'; PT = paint('pwt', '#bdb6a6'); shell(1.2, 1.2, 1.25, 1.95, paint('cet', '#cfc9ba'), PT, PT, PT, sill=STONE)
FX, FY, FZ = .150, .960, -.80; lat('can', [(.0, 0), (.050, -.002), (.056, -.012), (.050, -.050), (.016, -.066), (0, -.066)][::-1], (FX, 1.25, FZ), 28, BRASS); rod('dr', (FX, 1.19, FZ), (FX, FY + .06, FZ), .0085, BRASS, 12); lat('mot', [(0, -.062), (.030, -.060), (.042, -.050), (.046, -.030), (.082, -.022), (.090, -.006), (.090, .022), (.078, .036), (.030, .044), (.020, .066), (0, .066)], (FX, FY, FZ), 40, BRASS); lat('mcap', [(0, -.092), (.010, -.090), (.014, -.078), (.010, -.062)], (FX, FY, FZ), 16, BRASS); rod('fpc', (FX + .038, FY - .050, FZ + .01), (FX + .038, FY - .250, FZ + .01), .0012, CORD, 4); add(blob('fpb', (FX + .038, FY - .258, FZ + .01), (.006, .010, .006), 12, BRASS)); DWD = wood('dwd', '#6a452a', '#331d10', 'x', .36, r=.003)
for i in range(4):                           # 四片木頭的扇葉，微微斜著
    a = math.radians(24 + 90 * i); pts = [(.150, -.046), (.200, -.058), (.440, -.068), (.476, -.060), (.490, -.030), (.490, .030), (.476, .060), (.440, .068), (.200, .058), (.150, .046)]; o = poly('bl', pts, .0065, -.00325, .002, 2, DWD); v = to_w(verts(o)); x, y, z = v[:, 0], v[:, 2], v[:, 1]; k = math.radians(12); y, z = y * math.cos(k) + z * math.sin(k), z * math.cos(k) - y * math.sin(k); set_verts(o, to_b(np.stack([FX + x * math.cos(a) - z * math.sin(a), FY - .012 + y, FZ + x * math.sin(a) + z * math.cos(a)], 1))); add(o)
    q = [(FX + math.cos(a) * r, FY - .014 + d, FZ + math.sin(a) * r) for r, d in ((.070, 0), (.110, -.012), (.150, -.008), (.215, -.004))]; add(tube('irn', q, 1.0, 4, BRASS, shape=[(.0026, .016), (-.0026, .016), (-.0026, -.016), (.0026, -.016)]))
LIGHT['t'].append(('RECT', (1.10, -.02, -1.05), 16, (.33, .60, 1.0), (.62, .36))); CT = cloth('ct', '#9a5f58', .35); drape(-.560, -.200, -.25, .925, -.190, 5.0, .027, CT, 31); drape(.420, .565, -.25, .925, -.190, 2.2, .024, CT, 32); rail(-.64, .64, .940, -.190, WD)
for x, z, r in ((.300, -.080, .046),): lat('pot', [(0, .001), (r * .70, .001), (r * .76, .004), (r * .96, r * 1.6), (r * 1.08, r * 1.62), (r * 1.10, r * 1.95), (r, r * 1.97), (r * .92, r * 1.65), (0, r * 1.6)], (x, SY + .0005, z), 28, glaze('tp', '#7f9a93')); L = Leaves(); L2 = Leaves(); [blade(L if i % 2 else L2, (x + math.cos(i * 2.4) * .014, SY + r * 1.55, z + math.sin(i * 2.4) * .012), i * 2.4, U(.20, .33), .030, lambda t: .05 + .10 * (i % 4) * .5 + .10 * t, 'stem', lambda t: np.clip(.62 + 1.1 * t, 0, 1) * np.clip((1.004 - t) / .34, .02, 1) ** .62, 10, 4, .35) for i in range(9)]; green(L, GRN); green(L2, GRN2)
bx('rem', (.045, SY, -.145), (.090, SY + .020, -.045), .005, 2, BLK)
# ==================== d 番茄後面的飯桌 ====================
cur = 'd'; FL = -.80; WU = None
def twotone(name, y):                        # 老房子的牆：下半截刷綠色的漆
    m = Mat(name); p = m.w(); n1, n2 = m.noise(2.4, 4, .55), m.noise(15, 5, .6); a = m.ao(.3); up = m.mix(n1, '#cfc19d', '#ddd1b0'); lo = m.mix(n1, '#7f9a80', '#93ad92'); k = (p[1] + (n2 - .5) * .003 - y).step(-.0012, .0012); c = m.mix(k, lo, up); c = m.mix(((1 - a) * .6 + (n2 - .56).max(0)).min(1) * .5, c, '#5d5040'); m.done(col=c, rough=m.mix(k, .42, .9), height=n1 * .0020 + n2 * .0007); return m.m
WT = twotone('wt', .14); shell(1.25, 1.45, 1.52, 2.55, paint('ced', '#d9cfb8'), WT, WT, WT, FL, sill=STONE, sy=.012, hw=.55, hh=1.0, fl=tiles('fld', '#9a6a4a', 0, .2, '#5a4436'))
TXD, TZD, TY = .215, -1.28, -.055; shade(TXD, .600, TZD, .165, .92, EN)
RED = plastic('red', '#7a2f26', .30, r=.002); lat('tab', [(0, -.022), (.440, -.022), (.462, -.018), (.466, -.008), (.462, 0), (0, 0)], (TXD, TY, TZD), 72, RED); lat('tabe', [(.4655, -.021), (.4695, -.019), (.4700, -.003), (.4660, -.001)], (TXD, TY, TZD), 72, SS)
for i in range(4): a = math.pi / 4 + i * math.pi / 2; rod('tl', (TXD + math.cos(a) * .30, TY - .02, TZD + math.sin(a) * .30), (TXD + math.cos(a + .25) * .36, FL, TZD + math.sin(a + .25) * .36), .011, SS, 10)
P1, P2 = glaze('p1', BOWL, [('#3f5f86', .016, .0195)], TY), glaze('p2', BOWL, [('#a34a3c', .016, .0195)], TY); B1, B2 = glaze('b1', BOWL, [('#3f5f86', .036, .040)], TY), glaze('b2', '#d6dccb')
CX, CZ = TXD - .060, TZD - .110; plate(CX - .085, TY, CZ + .01, .090, P1); plate(CX + .095, TY, CZ - .035, .085, P2); FSH = plastic('fsh', '#a8622c', .30); VEG = leafy('veg', '#3f6a2c', '#7fa548')
add(blob('fish', (CX - .085, TY + .024, CZ + .01), (.066, .014, .026), 26, FSH)); add(mesh('tail', np.array([(CX - .150, TY + .024, CZ + .01), (CX - .185, TY + .030, CZ + .034), (CX - .176, TY + .024, CZ + .008), (CX - .186, TY + .026, CZ - .018)]), [(0, 1, 2), (0, 2, 3)], FSH, False, True)); [add(blob('gv', (CX + .095 + math.cos(i * 2.4) * .012 * math.sqrt(i), TY + .022 + .010 * U(0, 1), CZ - .035 + math.sin(i * 2.4) * .012 * math.sqrt(i)), (U(.014, .024), .006, U(.008, .014)), 10, VEG)) for i in range(18)]
CV = plastic('cv', '#3f7a58', .5, r=.0006); R_, H_ = .205, .165; dm = lambda t, a: (CX + math.cos(a) * R_ * math.sin(t), TY + .004 + H_ * math.cos(t), CZ + math.sin(a) * R_ * math.sin(t))
for i in range(24): add(tube('cvr', [dm(t, i * math.pi / 12) for t in np.linspace(.10, math.pi / 2, 9)], .0013, 4, CV))
for t in np.linspace(.22, 1.45, 8): add(ring('cvh', (CX, TY + .004 + H_ * math.cos(t), CZ), R_ * math.sin(t), .0011, 'y', 40, 4, CV))
add(ring('cvb', (CX, TY + .006, CZ), R_, .0045, 'y', 48, 7, CV)); add(ring('cvk', (CX, TY + .004 + H_ + .018, CZ), .016, .0034, 'z', 18, 6, CV))
bowl(TXD + .190, TY, TZD + .205, .078, B1); plate(TXD + .190, TY + .055, TZD + .205, .082, B2); [rod('chp', (TXD + .075 + .010 * i, TY + .083, TZD + .215 + .012 * i), (TXD + .315 + .004 * i, TY + .080, TZD + .165 + .012 * i), .0032, BAM, 6) for i in (0, 1)]; bowl(TXD - .205, TY, TZD + .225, .060, B2); lat('cupd', [(0, .001), (.026, .001), (.030, .004), (.034, .070), (.0325, .071), (.029, .008), (0, .007)], (TXD + .010, TY, TZD + .285), 24, glassy('cd', '#e2ece6', .04))
def chair(x, z, ry, m1, m2):                 # 木頭椅：椅背兩根柱子、三片橫木
    o = []; W2, D2, SY = .185, .185, FL + .435
    for s in (-1, 1): o += [box('ch', (s * W2 - .016, 0 + FL, -D2 - .016), (s * W2 + .016, FL + .88, -D2 + .016), .005, 2, m2), box('ch', (s * W2 - .016, FL, D2 - .016), (s * W2 + .016, SY, D2 + .016), .005, 2, m2)]
    o += [box('ch', (-W2 - .02, SY, -D2 - .01), (W2 + .02, SY + .024, D2 + .03), .008, 2, m1)] + [box('ch', (-W2 + .014, FL + a, -D2 - .010), (W2 - .014, FL + b, -D2 + .010), .005, 2, m1) for a, b in ((.80, .872), (.69, .735), (.58, .625))]; j = join(o); v = to_w(verts(j)); a = math.radians(ry); set_verts(j, to_b(np.stack([v[:, 0] * math.cos(a) + v[:, 2] * math.sin(a) + x, v[:, 1], -v[:, 0] * math.sin(a) + v[:, 2] * math.cos(a) + z], 1))); return add(j)
chair(-.170, -.760, 152, WD, WDY); chair(.90, -1.42, -78, WD, WDY)
lat('ck', [(0, 0), (.128, 0), (.136, .006), (.138, .030), (.128, .040), (.120, .036), (.118, .022)], (-.40, .82, -2.549), 56, WD, (0, 0, 1)); lat('ckf', [(.1185, .0205), (0, .0205)], (-.40, .82, -2.549), 48, plastic('ckf', '#ece5d2', .5), (0, 0, 1)); CKB = quick('ckb', '#1f1a17', .5)
def hand(deg, l, w, zz): a = math.radians(90 - deg); d = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-d[1], d[0], 0]); c = np.array([-.40, .82, zz]); add(mesh('hnd', np.array([c - d * .016 - n * w, c - d * .016 + n * w, c + d * l + n * w * .5, c + d * l - n * w * .5]), [(0, 3, 2, 1)], CKB, False, True))
hand(68.5, .062, .0050, -2.5245); hand(102, .094, .0036, -2.5235); add(lathe('ckp', [(.006, 0), (.005, .004), (0, .005)], (-.40, .82, -2.525), 12, BRASS, (0, 0, 1)))   # 兩點十七分
for i in range(12): a = i * math.pi / 6; c = np.array([-.40 + math.cos(a) * .102, .82 + math.sin(a) * .102, -2.526]); d = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-d[1], d[0], 0]); l, w = (.010, .0026) if i % 3 else (.013, .0042); add(mesh('tick', np.array([c - d * l - n * w, c + d * l - n * w, c + d * l + n * w, c - d * l + n * w]), [(0, 1, 2, 3)], CKB, False, True))
bx('sb', (-1.21, FL, -2.545), (-.13, .055, -2.16), .006, 2, WDY); bx('sbt', (-1.24, .055, -2.549), (-.10, .082, -2.130), .007, 3, WD); [bx('sbd', (-1.19 + i * .355, FL + .10, -2.165), (-1.19 + i * .355 + .340, .030, -2.148), .004, 2, WD) for i in range(3)]
lat('thm', [(0, .001), (.058, .001), (.062, .008), (.062, .215), (.050, .250), (.034, .262), (.034, .300), (.030, .312), (0, .313)], (-.72, .082, -2.32), 34, glaze('thm', '#b9483a', [('#ece2c8', .055, .062), ('#ece2c8', .185, .192)], .082)); add(tube('thmh', spline([(-.660, .30, -2.32), (-.620, .27, -2.32), (-.618, .19, -2.32), (-.655, .15, -2.32)], 14), .0070, 8, BLK)); lat('tin', [(0, .001), (.050, .001), (.052, .004), (.052, .110), (.054, .112), (.054, .135), (.048, .140), (0, .141)], (-.54, .082, -2.30), 30, glaze('tin', '#c39a4a', [('#6a3a2a', .030, .078)], .082)); lat('vas', [(0, .001), (.030, .001), (.046, .040), (.040, .090), (.018, .130), (.022, .150), (.018, .150), (0, .120)], (-.25, .082, -2.32), 28, glaze('vas', '#7fa3a0')); bx('fr2', (-1.10, .082, -2.36), (-.92, .30, -2.345), .004, 2, WDY); bx('fr2i', (-1.08, .102, -2.3452), (-.94, .28, -2.343), 0, 1, plastic('fri', '#c9bd9f', .7))
bx('cal', (.225, .52, -2.549), (.405, .80, -2.538), .001, 1, plastic('cal', '#efe8d6', .8)); bx('calt', (.225, .765, -2.5385), (.405, .80, -2.534), .001, 1, RED)      # 日曆，只有紙，沒有字
DX0, DX1, DY1 = .66, 1.28, 1.02; bx('dhole', (DX0, FL, -2.549), (DX1, DY1, -2.541), 0, 1, quick('dk', '#0d0a08', 1)); [bx('dfr', a, b, .005, 2, WDY) for a, b in (((DX0 - .055, FL, -2.55), (DX0, DY1 + .055, -2.515)), ((DX1, FL, -2.55), (DX1 + .055, DY1 + .055, -2.515)), ((DX0, DY1, -2.55), (DX1, DY1 + .055, -2.515)))]; NR = cloth('nr', '#4f6b86', .20); drape(DX0 + .004, (DX0 + DX1) / 2 - .006, .02, DY1 - .02, -2.525, 2.3, .011, NR, 41, 14); drape((DX0 + DX1) / 2 + .006, DX1 - .004, .02, DY1 - .02, -2.525, 2.3, .011, NR, 42, 14); rod('nrr', (DX0 - .01, DY1 - .015, -2.525), (DX1 + .01, DY1 - .015, -2.525), .008, BAM, 10)
CD = cloth('cd_', '#c8a870', .50); drape(-.630, -.405, -.30, 1.085, -.185, 3.6, .022, CD, 51); drape(.455, .630, -.30, 1.085, -.185, 2.8, .022, CD, 52); rail(-.72, .72, 1.100, -.185, WD)
# ==================== 燈、眼睛 ====================
log({k: (len(v), sum(len(o.data.polygons) for o in v)) for k, v in ROOM.items()})
def lights(k, ox=0.0):
    out = []
    for q in LIGHT[k]:
        kind, p, e, col = q[:4]; l = bpy.data.lights.new('rm', 'POINT' if kind == 'POINT' else 'AREA'); l.energy = e; l.color = col
        if kind == 'POINT': l.shadow_soft_size = q[4]
        elif kind == 'DISK': l.shape = 'DISK'; l.size = q[4]
        else: l.shape = 'RECTANGLE'; l.size, l.size_y = q[4]
        o = link(bpy.data.objects.new('rm', l)); o.location = to_b(np.array(p, float) + (ox, 0, 0)); d = (0, -1, 0) if kind == 'DISK' else (-1, .34, .10); o.rotation_euler = Vector(to_b(np.array(d, float))).to_track_quat('-Z', 'Y').to_euler(); out.append(o)
    return out
def world(s=.06, col=(.30, .45, .75)):
    w = bpy.data.worlds.get('rmw') or bpy.data.worlds.new('rmw'); w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = s; bpy.context.scene.world = w
def camera(eye, at, fov): c = bpy.data.cameras.new('rm'); c.angle = math.radians(fov); c.clip_start = .01; o = link(bpy.data.objects.new('rm', c)); e, a = Vector(to_b(np.array(eye, float))), Vector(to_b(np.array(at, float))); o.location = e; o.rotation_euler = (a - e).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o; return o
EYE = {k: (0, -2.40, 2.9) for k in 'klbt'}; EYE['d'] = (0, .53, 2.6)
GAIN = dict(k=1.08, l=2.05, b=1.6, t=1.35, d=4.2)
if __name__ == '__main__' and sys.argv[1] == 'look':
    from PIL import Image
    out, ks = sys.argv[2], sys.argv[3]; sz = int(os.environ.get('SZ', '420')); spp = int(os.environ.get('SPP', '40')); s = bpy.context.scene; s.render.resolution_x = s.render.resolution_y = sz; s.cycles.samples = spp; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; s.cycles.max_bounces = 8; s.cycles.sample_clamp_indirect = 3; world(); AL = plastic('al', '#59605f', .45); EY = os.environ.get('EYES'); ims = []
    FR = [box('fr', a, b, .002, 1, AL) for a, b in (((-.54, -.03, -.03), (-.498, .84, .046)), ((.498, -.03, -.03), (.54, .84, .046)), ((-.54, .796, -.03), (.54, .84, .046)), ((-.54, -.07, -.03), (.54, .026, .046)), ((-.498, .02, .022), (-.46, .8, .04)), ((-.012, .02, .022), (.028, .8, .04)), ((-.028, .02, .0), (.012, .8, .018)), ((.46, .02, .0), (.498, .8, .018)), ((-.498, .02, .022), (.028, .074, .038)), ((-.028, .02, .002), (.498, .074, .018)), ((-.498, .754, .022), (.028, .8, .038)), ((-.028, .754, .002), (.498, .8, .018)))]
    for k in ks:
        for q in ORDER:
            for o in ROOM[q] + HIDE[q]: o.hide_render = q != k
        L = lights(k); s.view_settings.exposure = math.log2(GAIN[k]); HH = 1.0 if k == 'd' else .8; [setattr(o, 'scale', (1.1 if k == 'd' else 1.0, 1, HH / .8)) for o in FR]
        for j, e in enumerate(eval(EY) if EY else ([(-.9, -2.4, 3.0), (.6, -2.4, 4.8), (.1, -2.4, 1.7)] if k != 'd' else [(-.3, .53, 2.9), (.9, .53, 1.6), (0, .50, 1.0)])):
            h = math.dist(e, (0, HH / 2, 0)); c = camera(e, (0, HH / 2, 0), min(80, 2 * math.degrees(math.atan(.62 * HH / .8 / h)) * (1.0 if h > 1.4 else .9))); f = '%s_%s%d.png' % (out, k, j); s.render.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); ims.append(f); log(k, j, '%.0fs' % (time.time() - t)); drop(c)
        drop(*L)
    im = [Image.open(f).convert('RGB') for f in ims]; n = 3 if not EY else len(eval(EY)); W2 = Image.new('RGB', (sz * n, sz * ((len(im) + n - 1) // n))); [W2.paste(a, (sz * (i % n), sz * (i // n))) for i, a in enumerate(im)]; W2.save(out + '.jpg', quality=90); [os.remove(f) for f in ims]
# ==================== 烘焙、輸出 ====================
HDR = 9.0                                    # 亮過 1 的部分放在透明度：顏色 ×（1 + 透明度 ×（HDR - 1））
THIN = ('drape', 'leaf', 'crane', 'tail'); CLEAR = ('jar', 'wtr', 'soy', 'vase', 'vw', 'glass', 'cupd', 'jr')
FINE = {**dict.fromkeys(('jmb', 'jmbt', 'sill', 'drape', 'opl', 'lip'), .75), **dict.fromkeys(('ceil', 'beam', 'beamx', 'cove', 'cond'), .55), **dict.fromkeys(('wl', 'wr', 'wb'), .34), **dict.fromkeys(('floor', 'pf', 'bc', 'cab', 'cabd', 'sb', 'dhole', 'dfr'), .30), **dict.fromkeys(('ops', 'opi', 'shi', 'shd', 'pl', 'tb'), .6), **dict.fromkeys(('wv', 'crane', 'leaf', 'soyl', 'ck', 'ckf', 'hnd', 'tick'), 1.35)}
def cull(k):
    """站在巷子裡，不管從哪裡看都看不到的面拿掉"""
    from mathutils.bvhtree import BVHTree
    base = lambda o: o.name.split('.')[0]; V, F, at = [], [], 0
    for o in ROOM[k] + HIDE[k]:
        if base(o) in CLEAR: continue
        v = verts(o); t = tris(o); V.append(v); F.append(t + at); at += len(v)
    tr = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); X = (-6, -4, -2.4, -1.2, -.4, .4, 1.2, 2.4, 4, 6); E = [(x, y, z) for x in X for y, z in (((-2.55, 1.0), (-2.4, 1.6), (-2.4, 2.9), (-2.4, 4.9), (-1.6, 3.6)) if k != 'd' else ((.30, .5), (.53, 1.0), (.53, 1.9), (.53, 3.2), (.53, 4.9), (1.0, 2.6)))]; E = [Vector(e) for e in to_b(np.array(E, float))]; n0 = n1 = 0
    for o in list(ROOM[k]):
        m = o.data; keep = []; thin = base(o) in THIN; vs = verts(o)
        for p in m.polygons:
            c, nn = p.center, p.normal; pts = [c] + ([c.lerp(Vector(vs[i]), .8) for i in p.vertices] if p.area > 2e-4 else []); ok = False
            for q in pts:
                for e in E:
                    d = e - q; f = d.dot(nn)
                    if f <= 0 and not thin: continue
                    if tr.ray_cast(q + nn * (.0006 if f > 0 else -.0006), d.normalized(), d.length)[0] is None: ok = True; break
                if ok: break
            keep.append(ok)
        n0 += len(keep); n1 += sum(keep)
        if not any(keep): ROOM[k].remove(o); HIDE[k].append(o); continue
        if not all(keep):                    # 看不到的面還是要擋光、彈光，所以留一份只算光用的
            g = copy(o); g.visible_camera = o.visible_camera; g.visible_shadow = o.visible_shadow
            with bm(g) as b: bmesh.ops.delete(b, geom=[f for f, z in zip(b.faces, keep) if z], context='FACES')
            HIDE[k].append(g)
            with bm(o) as b: bmesh.ops.delete(b, geom=[f for f, z in zip(b.faces, keep) if not z], context='FACES')
    log('  看得到的面', k, n0, '→', n1)
if __name__ == '__main__' and sys.argv[1] == 'bake':
    import cv2; from scipy import ndimage; from PIL import Image
    size, spp = int(sys.argv[2]), int(sys.argv[3]); ks = [k for k in ORDER if ROOM[k]]; s = bpy.context.scene; s.cycles.max_bounces = 7; s.cycles.sample_clamp_indirect = 2.5; s.cycles.sample_clamp_direct = 0; world(); J = {}; LS = {}
    for k in ks:
        cull(k); no = [o for o in ROOM[k] if not o.visible_shadow]; ROOM[k] = [o for o in ROOM[k] if o.visible_shadow]; J[k] = []       # 不擋光的（燈泡、奶白玻璃）另外一塊
        for g in (ROOM[k], no):
            if not g: continue
            for o in g:
                xform(o); set_attr(o, 'k', np.full(len(o.data.vertices), FINE.get(o.name.split('.')[0], 1.0)))
                for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
            j = join(g, 'rm_%s%d' % (k, len(J[k]))); j.visible_shadow = g is not no; J[k].append(j)
    allj = [j for k in ks for j in J[k]]; A = join([copy(j) for j in allj], 'all'); unwrap(A, 'smart', 62, .002, pack=False); vi = np.empty(len(A.data.loops), 'i4'); A.data.loops.foreach_get('vertex_index', vi); set_uv(A, uv(A) * np.asarray(attr(A, 'k')).reshape(-1)[vi][:, None]); pack(A, .0009); Q = uv(A).copy(); at = 0
    for j in allj: n = len(j.data.loops); set_uv(j, Q[at:at + n]); at += n
    t = tris(A); lp = np.empty(len(t) * 3, 'i4'); A.data.loop_triangles.foreach_get('loops', lp); w = Q[lp].reshape(-1, 3, 2); e1, e2 = w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]; V_ = verts(A)[tris(A)]; ua = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; wa = np.linalg.norm(np.cross(V_[:, 1] - V_[:, 0], V_[:, 2] - V_[:, 0]), axis=1) / 2; q_ = np.sort(np.sqrt(ua / np.maximum(wa, 1e-9)))[[len(t) // 10, len(t) // 2, len(t) * 9 // 10]] * size; log('展開好了', len(t), '個三角形，貼圖用掉 %.0f%%，一公尺' % (100 * ua.sum()), q_.astype(int), '點'); drop(A)
    L_ = np.zeros((size, size, 3), 'f4'); M_ = np.zeros((size, size), bool)
    for k in ks:
        t0 = time.time(); [setattr(o, 'hide_render', o not in J[k] + HIDE[k]) for o in s.objects if o.type == 'MESH']; ls = lights(k); camera(EYE[k], (0, .4, 0), 30); im = bpy.data.images.new('rm', size, size, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'
        for j in J[k]:
            for m in j.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
        s.cycles.samples = spp; s.cycles.use_adaptive_sampling = False; s.render.bake.view_from = 'ACTIVE_CAMERA'; only(*J[k]); bpy.ops.object.bake(type='COMBINED', pass_filter={'DIRECT', 'INDIRECT', 'DIFFUSE', 'GLOSSY', 'TRANSMISSION', 'EMIT'}, margin=0, use_clear=True); a = np.empty(size * size * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(size, size, 4)[::-1]; q = a[..., 3] > .5; L_[q] = a[..., :3][q] * GAIN[k]; M_ |= q; drop(*ls); log('  烘', k, '%.0fs' % (time.time() - t0), '亮度', [round(float(x), 3) for x in np.percentile(L_[q].max(1), (5, 50, 95, 99.8))])
        for m in {m for j in J[k] for m in j.data.materials}: [m.node_tree.nodes.remove(n) for n in list(m.node_tree.nodes) if n.type == 'TEX_IMAGE' and n.image == im]
    np.savez_compressed(os.path.dirname(os.path.abspath(sys.argv[0])) + '/rooms_raw.npz', L=L_.astype('f2'), M=M_)
    ix = ndimage.distance_transform_edt(~M_, return_distances=False, return_indices=True); C = L_[ix[0], ix[1]]; g = cv2.bilateralFilter(np.log(np.maximum(C, 0) + .03).astype('f4'), 5, .16, 1.4); C = np.exp(g) - .03; hi = np.maximum(C.max(2), 1.0).clip(1, HDR); rgb = np.clip(C / hi[..., None], 0, 1); a = (hi - 1) / (HDR - 1)
    os.makedirs(kit2.OUT + '/t', exist_ok=True); im = Image.fromarray((srgb(rgb) * 255 + .5).astype('u1')); im.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1'))); f = kit2.OUT + '/t/rooms_a.webp'; im.save(f, quality=82, method=6, alpha_quality=80, exact=True); log('  貼圖', os.path.getsize(f) // 1024, 'KB')
    for k in ks: J[k] = [join(J[k], 'rm_' + k)]
    export('rooms', [dict(o=J[k][0], name='rm_' + k) for k in ks]); f = kit2.OUT + '/m/rooms.json'; j_ = json.load(open(f)); [g.update(flat=1) for g in j_['g']]; json.dump(j_, open(f, 'w'), separators=(',', ':'))
