"""公用電話的話筒，單獨一個檔（要拿起來，又常常湊近看）。自己的座標：中間是 0，y 是長的方向，z 往外；聽筒在上、話筒在下，線從最下面出來
python handset.py look 圖名 | bake 512 384 | split 原本的phone.json 新的phone.json（把跟電話一起做的舊話筒拿掉，掛鉤套上橡膠套）"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, HERE)
def split(src, dst):
    import json, base64, zlib, numpy as np, handfix as hf
    j = json.load(open(src)); D = hf.unpack(j); i = [g['name'] for g in j['g']].index('booth'); g, d = j['g'][i], D[i]; P = d['P'] / np.array([(1 << b) - 1 for b in g['pb']]) * np.array(g['sz']) + np.array(g['lo'])
    m = (np.abs(P[:, 0] + .135) < .034) & (P[:, 1] > .318) & (P[:, 1] < .352) & (P[:, 2] > .113) & (P[:, 2] < .19); d['C'] = d['C'].copy(); d['S'] = d['S'].copy(); d['C'][m] = np.round(d['C'][m] * [.20, .20, .20, .60]).astype(d['C'].dtype); d['S'][m] = 0;      # 套著黑色的橡膠套，不是金屬
    print('掛鉤的點', m.sum()); t = hf.repack(g, d); z = hf.raw_(t); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); out = dict(j); out['g'] = t['g']; out['n'] = len(z); out['b'] = base64.b64encode(c.compress(z) + c.flush()).decode(); open(dst, 'w').write(json.dumps(out, separators=(',', ':'))); print('檔案', os.path.getsize(src) // 1024, '→', os.path.getsize(dst) // 1024, 'KB')
if __name__ == '__main__' and sys.argv[1] == 'split': split(*sys.argv[2:4]); sys.exit()
from mats import *
reset(); BODY = plastic('hs', '#3a4043', .33, r=.0022, dirt=.55, grain=.7, scuff=.55, ao=.02); CAP = plastic('hscap', '#30363a', .40, r=.0014, dirt=.6, scuff=.7, ao=.02); HOLE = plastic('hshole', '#0b0d0e', .7); RUB = rubber('rub')
def bar(n=70, K=40):
    """握把：扁扁的圓角長條，中間拱起來，靠近兩頭寬一點"""
    t = np.linspace(-1, 1, n); y = t * .106; zc = .0435 + .0120 * np.cos(t * 1.42); w = .0152 + .0052 * np.clip((np.abs(t) - .55) / .45, 0, 1) ** 1.8; h = .0118 + .0010 * np.abs(t); a = np.arange(K) / K * 2 * np.pi; sg = lambda c, p: np.sign(c) * np.abs(c) ** p
    V = np.stack([sg(np.cos(a), .74)[None] * w[:, None], np.repeat(y[:, None], K, 1), zc[:, None] + sg(np.sin(a), .78)[None] * h[:, None]], -1).reshape(-1, 3); F = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n - 1) for j in range(K)] + [tuple(range(K))[::-1], tuple((n - 1) * K + j for j in range(K))]; return mesh('bar', V, F, BODY, True, True)
def head(s):
    """圓頭：背面是圓的，像一個小饅頭"""
    ax = np.array([0, -s * .22, -1.]); c = np.array([0, s * .1010, .040]); return lathe('dome', [*spline([(0, -.0212), (.0070, -.0207), (.0150, -.0180), (.0222, -.0120), (.0265, -.0030), (.0280, .0060), (.0280, .0110)], 34), (0, .0110)], c, 72, BODY, ax), c, ax
hd = [head(s) for s in (-1, 1)]; body = join([bar(), *[h[0] for h in hd]], 'body')
with bm(body) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
body.data.remesh_voxel_size = .00062; body.data.remesh_voxel_adaptivity = 0; bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.voxel_remesh(); m = body.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 22; apply(body); body.data.materials.clear(); body.data.materials.append(BODY); log('融成一體', len(body.data.polygons))
d_ = body.modifiers.new('d', 'DECIMATE'); d_.ratio = float(os.environ.get('FACES', 5200)) / (2 * len(body.data.polygons)); apply(body); body.data.shade_smooth(); H = [body]
for _, c, ax in hd:
    H.append(lathe('cap', [*spline([(.0268, .0088), (.0284, .0094), (.0292, .0112), (.0297, .0170), (.0297, .0205), (.0288, .0238), (.0262, .0250)], 14), (.0250, .0246), (.0246, .0236), (.0120, .0240), (0, .0241)], c, 44, CAP, ax)); A_ = rot_to(ax)
    for r0, k in ((0, 1), (.0066, 6), (.0132, 12)):
        for q in np.arange(k) / k * 2 * np.pi: H.append(lathe('hole', [(0, .0003), (.0015, .0003), (.0018, -.0004)][::-1], c + A_ @ np.array([math.cos(q) * r0, .0241, math.sin(q) * r0]), 6, HOLE, ax))
H.append(lathe('strain', [(.0100, 0), (.0100, .008), (.0082, .012), (.0076, .026), (.0060, .029)], (0, -.1235, .040), 18, RUB, (0, -1, .15)))
if __name__ == '__main__':
    log('頂點', sum(len(o.data.vertices) for o in H))
    if sys.argv[1] == 'bake': J, A, B = prop('handset', H, int(sys.argv[2]), nsize=int(sys.argv[3]), floor=[], q=80, nq=82); export('handset', [dict(o=J[0], name='handset')])
    if sys.argv[1] == 'look': shot(OUT + '/' + sys.argv[2], (0, 0, .03), [(0, .10, 1), (-.8, .15, .7), (.55, -.35, -.9)], .42, size=560, spp=16)
