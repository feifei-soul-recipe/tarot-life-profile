"""透明的傘：八根鐵骨、撐開的支架、滑套、傘尖、彎彎的傘柄。座標：傘的正中間、傘布邊緣的高度是 0，y 朝上"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit2 import *
reset(); R, H = .56, .215; h = lambda r: H * np.maximum(0, 1 - (np.asarray(r) / R) ** 2) ** .9; C = {}
m = Mat('x'); m.done()
def col(o, c, rough, metal=0.0): n = len(o.data.vertices); set_attr(o, 'tint', np.tile(np.array(c, 'f4'), (n, 1))); set_attr(o, 'ext', np.tile(np.array([rough, metal], 'f4'), (n, 1))); return o
STEEL, WHITE, CLEAR = ((.62, .64, .66), .28, 1.0), ((.86, .86, .82), .34, 0.0), ((.74, .78, .80), .22, 0.0); P = []
curve = lambda a, s, dy=0.0, dr=0.0: np.stack([np.cos(a) * (s * R + dr), h(np.minimum(s * R, R * .99999)) + dy, np.sin(a) * (s * R + dr)], -1)
for i in range(8):
    a = i / 8 * 2 * math.pi; ca, sa = math.cos(a), math.sin(a); s = np.sin(np.linspace(0, math.pi / 2, 15)) ** 1.05
    P.append(col(tube('rib', curve(a, .02 + s * .975, -.0035), .0021, 5, m.m, shape=[(1.2, .55), (-1.2, .55), (-1.2, -.55), (1.2, -.55)]), *STEEL))
    e, t = curve(a, np.array([.985]))[0], np.array([ca, -1.1, sa]); t = t / np.linalg.norm(t); P.append(col(tube('tip', np.stack([e - t * .012, e - t * .002, e + t * .004, e + t * .0075]), [.0030, .0034, .0030, .0008], 7, m.m), *WHITE))
    r0 = np.array([ca * .0125, -.018, sa * .0125]); j = curve(a, np.array([.50]), -.0065)[0]; mid = (r0 + j) / 2 + np.array([0, -.004, 0]); P.append(col(tube('stay', spline([r0, mid, j], 7), .00165, 5, m.m), *STEEL)); P.append(col(tube('joint', np.stack([j + np.array([-sa, 0, ca]) * k for k in (-.004, .004)]), .0036, 7, m.m), *WHITE))
    for k in (.27, .74): q = curve(a, np.array([k]), -.0042)[0]; P.append(col(blob('tie', q, .0034, 8, m.m), *WHITE))
P += [col(lathe('runner', [(.0060, -.052), (.0098, -.052), (.0108, -.048), (.0108, -.030), (.0128, -.026), (.0150, -.021), (.0150, -.013), (.0118, -.010), (.0060, -.010)], seg=16, mat=m.m), *WHITE),
      col(lathe('crown', [(.0055, H - .030), (.0135, H - .029), (.0145, H - .022), (.0145, H - .012), (.0100, H - .007), (.0055, H - .006)], seg=16, mat=m.m), *WHITE),
      col(lathe('ferrule', [(.0190, H - .0015), (.0185, H + .0035), (.0098, H + .0065), (.0078, H + .012), (.0056, H + .040), (.0046, H + .046), (.0020, H + .049), (0, H + .0495)], seg=16, mat=m.m), *WHITE),
      col(tube('shaft', np.array([[0, H - .01, 0], [0, -.40, 0], [0, -.538, 0]]), .0052, 10, m.m), *STEEL), col(box('button', (-.0022, -.105, .0040), (.0022, -.082, .0082), .0014, 1, m.m), *STEEL)]
hk = [(0, -.530, 0), (0, -.56, 0), (0, -.60, 0), (0, -.64, 0), (0, -.668, 0)] + [(0, -.668 - .034 * math.sin(t), .034 - .034 * math.cos(t)) for t in np.linspace(.25, math.pi * .97, 12)] + [(0, -.655, .0685)]
r = np.r_[[.0090, .0100, .0104, .0106, .0106], np.full(12, .0104), .0100]; P.append(col(tube('handle', np.array(hk), r, 12, m.m), (.90, .89, .84), .30, 0)); P.append(col(lathe('collar', [(.0052, -.522), (.0098, -.523), (.0108, -.527), (.0108, -.536), (.0092, -.540)], seg=14, mat=m.m), *WHITE)); P.append(col(blob('end', (0, -.6545, .0686), (.0101, .0062, .0101), 10, m.m), (.90, .89, .84), .30, 0))
o = join(P, 'frame'); log('傘骨', len(o.data.vertices))
# 傘布：兩根骨頭之間拉得平平的，中間往裡收；邊緣是一道一道的弧
na, nr = 12, 15; V, F, U, E = [], [], [], []
for i in range(8):
    a0, a1 = i / 8 * 2 * math.pi, (i + 1) / 8 * 2 * math.pi; at = len(V)
    for j in range(nr + 1):
        v = math.sin(j / nr * math.pi / 2) ** 1.08
        for k in range(na + 1):
            t = k / na; w = math.sin(math.pi * t); s = v * (1 - .072 * w * v ** 3); p, q = curve(a0, np.array([s]))[0], curve(a1, np.array([s]))[0]; c = p * (1 - t) + q * t; n = np.array([math.cos((a0 + a1) / 2), .9, math.sin((a0 + a1) / 2)]); arc = curve(a0 + (a1 - a0) * t, np.array([s]))[0]; c = c * .80 + arc * .20; c = c - n / np.linalg.norm(n) * .010 * w * v * (1 - .5 * v); V.append(c); U.append((i + t, v))
    for j in range(nr):
        for k in range(na): b = at + j * (na + 1) + k; F.append((b, b + na + 1, b + na + 2, b + 1))
c = mesh('cloth', V, F, m.m, True, True); 
import bmesh as _b
with bm(c) as b: l = b.loops.layers.uv.new('uv'); [setattr(x[l], 'uv', (U[x.vert.index][0] / 8, 1 - U[x.vert.index][1])) for f in b.faces for x in f.loops]; _b.ops.recalc_face_normals(b, faces=b.faces)
export('umbrella', [dict(o=o, tex='none', name='frame', sss=16 / 255), dict(o=c, tex='none', name='cloth')]); mm = Mat('g'); mm.done(col='#9fb0b8', rough=.2, alpha=.3); c.data.materials.clear(); c.data.materials.append(mm.m); mm.bsdf.inputs['Alpha'].default_value = .35; m.m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.6, .6, .6, 1)
shot(HERE + '/' + sys.argv[1], (0, -.10, 0), [(0, .1, 1), (.6, -.7, 1), (0, 1, .5)], 1.75, size=480); shot(HERE + '/' + sys.argv[1] + 'b', (0, 0, 0), [(.4, -.5, 1), (.4, -.2, 1)], .55, size=480)
