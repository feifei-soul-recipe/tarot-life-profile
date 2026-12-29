"""撐傘的人：大衣（模擬過的布）加上領子、後腰帶、扣子、口袋、袖帶；圍巾、頭髮、手、長褲、靴子"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from head import *; from mats import _streak
import legs
D = HERE + '/'; A = HERE + '/../kitchen/assets/t/'
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
reset(); V, F, G, r = pose_all(); BP = r.pose(); bf = [f for f, g in zip(F, G) if g == 'body']; d = np.load(D + 'c7.npz', allow_pickle=True); CP, CF = d['P'].astype(float), [tuple(int(i) for i in q) for q in d['F']]; REST, ARM = d['rest'], d['arm']
# 布抹平一點點：網格的稜不要看見
nb = [set() for _ in CP]
for q in CF:
    for a, b in zip(q, q[1:] + q[:1]): nb[a].add(b); nb[b].add(a)
cnt = {}; 
for q in CF:
    for a, b in zip(q, q[1:] + q[:1]): k = (min(a, b), max(a, b)); cnt[k] = cnt.get(k, 0) + 1
edge = {i for k, c in cnt.items() if c == 1 for i in k}; ni = [np.array(sorted(s)) for s in nb]
for _ in range(2): CP = np.array([CP[i] if i in edge else CP[i] * .55 + CP[ni[i]].mean(0) * .45 for i in range(len(CP))])
tree = bvh([(BP, bf), (CP, CF)]); ctree = bvh([(CP, CF)])
def ray(p, d_, off=0.0, t=None): h = (t or ctree).ray_cast(Vector(p), Vector(d_), 3); return None if h[0] is None else np.array(h[0]) + (lambda n: n * (-1 if n @ np.array(d_) > 0 else 1))(np.array(h[1])) * off
def quick(n, c, rough=.8, metal=0.0): m = Mat(n); m.done(col=c, rough=rough, metal=metal); return m.m
def smoothgrid(G, k=2, wrap=False):
    for _ in range(k): H = G.copy(); H[1:-1] = H[1:-1] * .5 + (G[:-2] + G[2:]) * .25; H[:, 1:-1] = H[:, 1:-1] * .5 + (H[:, :-2] + H[:, 2:]) * .25; G = H
    return G
def slabgrid(name, G, th, mat, kind):
    """一片有厚度的布：G 是 [v][u][3] 的外面，往裡 th"""
    nv, nu, _ = G.shape; du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); c = np.array([0, G[..., 1].mean(), 0]); 
    if ((G - c) * n).sum() < 0: n = -n
    e = np.minimum(np.minimum(np.arange(nu), np.arange(nu)[::-1])[None], np.minimum(np.arange(nv), np.arange(nv)[::-1])[:, None]); O = G - n * (th * .45 * (e == 0))[..., None]; I = G - n * th; V_ = np.r_[O.reshape(-1, 3), I.reshape(-1, 3)]; N0 = nu * nv; f = []
    for j in range(nv - 1):
        for i in range(nu - 1): a, b, c_, d_ = j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i; f += [(a, b, c_, d_)]
    ring_ = [(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)] + [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)]; ix = [j * nu + i for j, i in ring_]
    for a, b in zip(ix, ix[1:] + ix[:1]): f.append((a, N0 + a, N0 + b, b))
    o = mesh(name, V_, f, mat, True, True)
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    v, u = np.mgrid[0:nv, 0:nu]; uvk = np.stack([u.ravel() / (nu - 1), v.ravel() / (nv - 1), np.full(N0, kind)], 1); set_attr(o, 'rest', np.r_[uvk, uvk]); return sharp(o, 60)
def build(wool, dark, horn, skin, lin_, knit, hairm, lean=0):
    P = {}; hx = lambda G_: G_
    # ---- 大衣：下襬和袖口往裡折一段，看起來才有厚度
    c = mesh('coat', CP, CF, wool, True, True); set_attr(c, 'rest', REST); set_attr(c, 'arm', ARM)
    if lean: lowres(c, faces=lean)
    with bm(c) as b:
        le = [e for e in b.edges if e.is_boundary]; b.verts.ensure_lookup_table(); comp = []; seen = set()
        for e in le:
            if e in seen: continue
            q, L = [e], []
            while q:
                x = q.pop()
                if x in seen: continue
                seen.add(x); L.append(x); q += [y for v in x.verts for y in v.link_edges if y.is_boundary and y not in seen]
            comp.append(L)
        for L in comp:
            vs = {v for e in L for v in e.verts}; cen = sum((v.co for v in vs), Vector()) / len(vs); hem = cen.z < .6; 
            if cen.z > 1.38 and abs(cen.x) < .05: continue
            nrm = {v: v.normal.copy() for v in vs}; g = bmesh.ops.extrude_edge_only(b, edges=L); nv = [x for x in g['geom'] if isinstance(x, bmesh.types.BMVert)]; ne = [x for x in g['geom'] if isinstance(x, bmesh.types.BMEdge)]
            for v in nv: v.co += (cen - v.co).normalized() * .010
            g = bmesh.ops.extrude_edge_only(b, edges=ne); nv = [x for x in g['geom'] if isinstance(x, bmesh.types.BMVert)]
            for v in nv: v.co += (Vector((0, 0, .034)) + (cen - v.co).normalized() * .016) if hem else (v.co - cen) * -.02 + (Vector((.0, .0, .03)) if cen.x > 0 else Vector((-.028, .012, -.010)))
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    P['coat'] = [c]; ex = []
    # ---- 領子：貼著肩膀翻下來，前面往下變成翻領
    cen = np.array([0, 1.285, -.012]); nu, nv = 56, 9; Gc = np.zeros((nv, nu, 3))
    for i in range(nu):
        a = math.radians(np.interp(i, [0, nu - 1], [22, 338])); f_ = abs(180 - math.degrees(a)); eo = np.interp(f_, [0, 60, 100, 132, 150, 158], [44, 47, 44, 20, -8, -30]); ei = np.interp(f_, [0, 90, 140, 158], [70, 72, 66, 34])
        for j in range(nv):
            e = math.radians(ei + (eo - ei) * j / (nv - 1)); dd = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); h = ray(cen + dd * .6, -dd, .006 + .006 * math.sin(j / (nv - 1) * math.pi) ** .6 + .004 * (1 - j / (nv - 1))); Gc[j, i] = h if h is not None else (Gc[j - 1, i] if j else cen + dd * .12)
    ex.append(slabgrid('collar', smoothgrid(Gc, 3), .005, wool, 2.0))
    # ---- 後腰帶、口袋蓋、袖帶、扣子
    def strip(name, pts, dirs, w, mat, kind, off=.0045, th=.0045, nv=5):
        G_ = np.zeros((nv, len(pts), 3))
        for i, (p, q) in enumerate(zip(pts, dirs)):
            for j in range(nv): y = p[1] + w * (.5 - j / (nv - 1)); h = ray((p[0] - q[0] * .5, y, p[2] - q[2] * .5), q, off); G_[j, i] = h if h is not None else np.array([p[0], y, p[2]])
        return slabgrid(name, smoothgrid(G_, 3), th, mat, kind)
    def button(at_, d_, rr=.0115): h = ray(np.array(at_) - np.array(d_) * .5, d_); n = None if h is None else np.array(ctree.ray_cast(Vector(np.array(at_) - np.array(d_) * .5), Vector(d_), 3)[1]); n = n if n @ np.array(d_) < 0 else -n; q = lathe('button', [(0, .0016), (rr * .55, .0014), (rr * .66, .0030), (rr * .9, .0036), (rr, .0022), (rr, 0), (rr * .8, -.0008)][::-1], tuple(h + n * (.0030 if d_[2] > 0 else .0022)), 14, horn, n); return q
    xs = np.linspace(-.098, .098, 17); ex.append(strip('belt', [(x, 1.012, 0) for x in xs], [(0, 0, 1)] * 17, .042, wool, 3.0, .0065)); 
    for x in (-.083, .083): q = button((x, 1.012, 0), (0, 0, 1.)); set_verts(q, to_b(to_w(verts(q)) + np.array([0, 0, -.0062]))); ex.append(q)
    for s in (-1, 1): 
        xs = np.linspace(s * .080, s * .160, 11); dr = [(-s * .35 * k / 10, 0, -1.) for k in range(11)]; dr = [tuple(np.array(q) / np.linalg.norm(q)) for q in dr]; ex.append(strip('flap', [(x, .872 - .012 * k / 10, 0) for k, x in enumerate(xs)], dr, .056, wool, 4.0))
    for y in (1.135, 1.010, .885):
        for x in (-.060, .052): ex.append(button((x, y, 0), (0, 0, -1.)))
    P['trim'] = ex
    # ---- 手、臉（只留看得到的地方）
    hw = r.W[:, [k for k, n in enumerate(r.names) if n.startswith(('wrist', 'metacarpal', 'finger'))]].sum(1); hand = [f for f in bf if all(hw[i] > .30 for i in f)]; P['hand'] = [mesh('hand', BP, hand, skin, True, True)]; clean(P['hand'][0]); hv = BP[sorted({i for f in bf for i in f})]; hv = hv[(hv[:, 1] > 1.40) & (np.abs(hv[:, 0]) < .12)]
    face = [f for f in bf if all(BP[i][1] > 1.36 and abs(BP[i][0]) < .13 for i in f)]; P['face'] = [mesh('face', BP, face, skin, True, True)]; clean(P['face'][0]); lowres(P['face'][0], faces=900)
    P['scarf'] = [scarf(tree, knit, n=92, K=26)]; P['hair'] = [hair(hv, bvh([(BP, bf)]), hairm, seg=10, kk=3, hole=bvh([(to_w(verts(P['scarf'][0])), [tuple(q.vertices) for q in P['scarf'][0].data.polygons])]))]; return P
def clean(o):
    with bm(o) as b: bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
def tex(name, col, sc=1.0):
    m = Mat(name); uvp = m.uv(); a, _ = m.img(A + name + '_a.webp', uvp, ext='REPEAT'); n, _ = m.img(A + name + '_n.jpg', uvp, 'Non-Color', 'REPEAT'); k = m._n('ShaderNodeNormalMap'); m.t.links.new(n.k, k.inputs['Color']); m.done(col=a * lin(col) * sc, rough=n[2], normal=S(m.t, k.outputs[0], 3)); return m.m
if __name__ == '__main__' and sys.argv[1] == 'look':
    P = build(quick('wool', '#4a515c'), quick('dk', '#2a2c30'), quick('horn', '#2a211b', .35), quick('skin', '#c9a58c', .5), quick('linen', '#34343a'), tex('knit', '#7d4a46'), tex('hair', '#5a4a42', .8)); log('點', {k: sum(len(o.data.vertices) for o in v) for k, v in P.items()}); set_ = sys.argv[3] if len(sys.argv) > 3 else 'a'
    if set_ == 'a': shot(D + sys.argv[2], (0, 1.02, 0), [(0, .1, 1), (-1, .12, .2), (.3, .15, -1)], 1.75, size=520, spp=14)
    if set_ == 'b': shot(D + sys.argv[2], (0, 1.22, 0), [(.25, .25, -1), (-.75, .25, -.8), (.5, .1, 1)], 1.10, size=520, spp=14)

def wool(name, col, seams=True, wet=(.50, .36)):
    """毛料：粗粗的，有一點毛。縫線、開衩、前襟的邊、下襬的車線照著攤平時的位置畫"""
    m = Mat(name); w = m.w(); n1, n2, n3 = m.noise(9, 3), m.noise(130, 5, .7), m.noise(620, 3, .8); h = n2 * .0011 + n3 * .0002; c0 = lin(col); c = m.mix(n2 * .50 + n1 * .50, tuple(x * .62 for x in c0), tuple(min(1, x * 1.40) for x in c0))
    if seams:
        R = m.attr('rest', True); a = m.attr('arm').abs(); G_ = lambda x, s_: ((x / s_) ** 2 * -1).exp(); rx, ry, rz = R[0], R[1], R[2]; body = a.step(.35, .25); kind = m.attr('kind'); on = kind.step(.5, .4)
        back = rz.step(.0, -.02) * body * on; front = rz.step(.02, .05) * body * on; line = G_(rx, .0022) * back * ry.step(.715, .725) * ry.step(1.42, 1.38); arm_ = G_(a - .5, .045) * on; side = G_(rz + .012, .0026) * body * on * ry.step(1.30, 1.26); hem = G_(ry - .418, .0016) * body * on; fe = G_(rx - .066, .0014) * front * ry.step(1.32, 1.28); vt = G_(ry - .722, .0016) * back * (rx.abs()).step(.040, .036)
        g = (line + arm_ * .9 + side * .8).min(1); st_ = (hem * .6 + fe * .6 + vt).min(1); step_ = rx.step(.0785, .0775) * front * ry.step(1.33, 1.29) * .0030 + rx.step(.0006, -.0006) * rx.step(-.042, -.036) * back * ry.step(.722, .716) * .0030; h = h - g * .0022 - st_ * .0011 + step_; c = m.mix(g * .55 + st_ * .35, c, tuple(x * .22 for x in c0))
    wt = (w[1] + (m.noise(26, 5) - .5) * .16).step(*wet); c = m.mix(wt * .55, c, tuple(x * .30 for x in c0)); m.done(col=c, rough=m.mix(wt, .93, .62), height=h); return m.m
def leather(name, col, rough=.40):
    m = Mat(name); n1, n2, n3 = m.noise(14, 4), m.noise(80, 5, .62), m.voro(420); a = m.ao(.012); e = m.edge(.0025); s = (e * 1.2 + (n2 - .5) * 1.6).step(.55, .95); c0 = lin(col); c = m.mix(n1, tuple(x * .7 for x in c0), tuple(x * 1.3 for x in c0)); c = m.mix(s * .45, c, tuple(min(1, x * 2.6 + .02) for x in c0)); c = m.mix((1 - a) * .8, c, '#12100e'); m.done(col=c, rough=(n2 - .5) * .24 + rough, height=n2 * .0004 - n3 * .0002, normal=m.round(.0014)); return m.m
def skin_(name):
    m = Mat(name); n = m.noise(60, 4); a = m.ao(.012); c = m.mix(n, '#b98d76', '#d3ab94'); c = m.mix((1 - a) * .7, c, '#7d3f33'); m.done(col=c, rough=(n - .5) * .1 + .48, height=m.noise(700, 3) * .00012); return m.m
def plain(name, col, rough): m = Mat(name); a = m.ao(.02); m.done(col=m.mix((1 - a) * .7, m.mix(m.noise(90, 4), tuple(x * .85 for x in lin(col)), tuple(x * 1.15 for x in lin(col))), '#100e0c'), rough=rough, normal=m.round(.0012)); return m.m
def leg(M):
    """左腿：靴子加長褲，原點在髖骨正下方的地面"""
    L = legs.boot(M); lug = [q for q in L if q.name.startswith('lug')]; L = [lowres(q, ratio=.26 if len(q.data.vertices) > 200 else .5) for q in L if q not in lug]; drop(*lug); t = legs.trousers(M['cloth'], nu=30, nv=30, top=.545); return L + [t]
if __name__ == '__main__' and sys.argv[1] == 'bake':
    from mats import *
    W = wool('wool', '#696560'); P = build(W, None, plastic('horn', '#2c221b', .35), skin_('skin'), None, tex('knit', '#7d4a46'), tex('hair', '#5a4a42', .8), lean=7000); M = dict(leather=leather('leather', '#46382f', .36), rubber=rubber('rubber', '#1d1b1a', .62), welt=leather('welt', '#6a5340', .55), brass=plain('brass', '#a08a5a', .35), lace=plain('lace', '#5a4c42', .8), cloth=wool('cloth', '#45413e', False, (.34, .12)))
    for q in P['hand']: lowres(q, faces=1500)
    lowres(P['face'][0], faces=420)
    for q in P['trim']: set_attr(q, 'kind', np.ones(len(q.data.vertices)))
    c = P['coat'][0]; a = attr(c, 'arm'); set_attr(c, 'ext', np.stack([st(.30, .72, a), np.zeros(len(a))], 1)); hq = P['hand'][0]; hx = to_w(verts(hq))[:, 0]; set_attr(hq, 'ext', np.stack([(hx > .12) * 1.0, np.zeros(len(hx))], 1)); LG = leg(M)
    for q in P['trim'] + P['face'] + LG: set_attr(q, 'ext', np.zeros((len(q.data.vertices), 2)))
    for q in LG: set_verts(q, to_b(to_w(verts(q)) + np.array([1.688, 0, .0])))   # 烘的時候站遠一點，腿的影子才不會印在大衣上
    fl = grid('floor', 2, 2, lambda u, v: ((u - .5) * 4, 0 * u, (v - .5) * 4), None); N = [*P['coat'], *P['trim'], *P['hand'], *P['face']]; 
    for o, t_, k in ((P['scarf'][0], '#7d4a46', 1.0), (P['hair'][0], '#5a4a42', .92)): n = len(o.data.vertices); set_attr(o, 'tint', np.tile(np.array([int(t_[i:i + 2], 16) / 255 for i in (1, 3, 5)]) * .5 * k, (n, 1))); set_attr(o, 'ext', np.zeros((n, 2)))
    set_attr(P['hair'][0], 'tint', attr(P['hair'][0], 'tint', 3)[:, :3] * (1 - .5 * attr(P['hair'][0], 'deep'))[:, None]); vertex_ao([P['scarf'][0]], n=24, dist=.12, also=[c]); vertex_ao([P['hair'][0]], n=24, dist=.05, also=[P['scarf'][0]]); hr = P['hair'][0]; log('遮蔽好了', len(hr.data.vertices), len(P['scarf'][0].data.vertices))
    J, A_, B = prop('man', N, int(sys.argv[2]), keep=[('leg', LG)], floor=[fl], smart=80, margin=.002, ao_dist=.30, aospp=40, wn=False, q=70, nq=74); drop(A_); set_verts(J[1], to_b(to_w(verts(J[1])) - np.array([1.688, 0, .0]))); ly = to_w(verts(J[1]))[:, 1]; set_attr(J[1], 'ao', 1 - .72 * st(.30, .50, ly))
    export('man', [dict(o=J[0], name='man'), dict(o=J[1], name='leg'), dict(o=P['scarf'][0], tex='knit', name='scarf'), dict(o=hr, tex='hair', name='hair')])
