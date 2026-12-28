"""第一夜最後，鏡子裡捧著碗的人。毛衣是模擬過的布，下襬、袖口有羅紋，胸前三條麻花；圍巾、頭髮；兩隻手；長褲。臉永遠看不到
   python me.py look 圖名 毛衣檔 [a|h|t|c]      python me.py bake 512 毛衣檔"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mepose import *
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
A = HERE + '/../kitchen/assets/t/'; TILE = .058
WOOL, SCARF, HAIR, PANTS = '#6e6a55', '#7d4a46', '#5a4a42', '#4a4742'
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def tex(name, col, sc=1.0):
    m = Mat(name); uvp = m.uv(); a, _ = m.img(A + name + '_a.webp', uvp, ext='REPEAT'); n, _ = m.img(A + name + '_n.jpg', uvp, 'Non-Color', 'REPEAT'); k = m._n('ShaderNodeNormalMap'); m.t.links.new(n.k, k.inputs['Color']); m.done(col=a * lin(col) * sc, rough=n[2], normal=S(m.t, k.outputs[0], 3)); return m.m
def clean(o):
    with bm(o) as b: bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
def unroll(a, ref): return ref + (a - ref + np.pi) % (2 * np.pi) - np.pi
class Sheet:
    """把模擬過的布當成可以查的曲面：給（繞一圈的角度, 沿著的長度）→ 位置"""
    def __init__(s, ang, along, P, scale):
        q = np.r_[[np.stack([(ang + k * 2 * np.pi) * scale, along], 1) for k in (-1, 0, 1)]].reshape(-1, 2); p = np.tile(P, (3, 1)); ok = np.abs(q[:, 0]) < np.pi * 1.7 * scale; s.k = scale; s.f = LinearNDInterpolator(q[ok], p[ok]); s.g = NearestNDInterpolator(q[ok], p[ok])
    def __call__(s, a, l): a, l = np.broadcast_arrays(np.asarray(a, float), np.asarray(l, float)); a = (a + np.pi) % (2 * np.pi) - np.pi; q = np.stack([a.ravel() * s.k, l.ravel()], 1); p = s.f(q); b = np.isnan(p[:, 0]); p[b] = s.g(q[b]); return p.reshape(a.shape + (3,))
def smooth(G, k, wrap=True):
    for _ in range(k):
        G = (np.roll(G, 1, 1) + np.roll(G, -1, 1)) * .25 + G * .5 if wrap else G; H = G.copy(); H[1:-1] = H[1:-1] * .5 + (G[:-2] + G[2:]) * .25; G = H
    return G
def nrm(G, wrap=True):
    du = (np.roll(G, -1, 1) - np.roll(G, 1, 1)) if wrap else np.gradient(G, axis=1); dv = np.gradient(G, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); c = G.mean(1, keepdims=True); return n * np.sign(((G - c) * n).sum() + 1e-9)
def loft(name, G, U, mat, wrap=True):
    """G [v][u][3]、U [v][u(+1)][2] → 一片曲面；繞一圈的話最後一欄接回第一欄"""
    nv, nu = G.shape[:2]; F = []; L = []
    for j in range(nv - 1):
        for i in range(nu if wrap else nu - 1): k = (i + 1) % nu; F.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i)); L += [U[j, i], U[j, i + 1], U[j + 1, i + 1], U[j + 1, i]]
    o = mesh(name, G.reshape(-1, 3), F, mat, True, True); n0 = np.array(o.data.polygons[len(F) // 2].normal); set_uv(o, np.array(L)); c = G.mean((0, 1)); out = to_w(np.array([p.normal for p in o.data.polygons])); cen = to_w(np.array([p.center for p in o.data.polygons]))
    if wrap and (out * (cen - c)).sum() < 0: o.data.flip_normals()
    return o
def build(M, file):
    P = {}; V, F, G, r = pose_me(); BP = r.pose(); bf = [f for f, g in zip(F, G) if g == 'body']; d = np.load(D + file + '.npz', allow_pickle=True); CP, CF = d['P'].astype(float), [tuple(int(i) for i in q) for q in d['F']]; R0, ARM, SL, LEN = d['rest'], d['arm'], d['sl'], float(d['LEN'])
    o = mesh('cutr', R0, CF, None, True, True); set_attr(o, 'pos', CP); set_attr(o, 'arm', ARM); set_attr(o, 'sl', SL); PL = {}
    for sg in (1, -1): q = R0[(ARM * sg > .28) & (ARM * sg < .72)]; c_ = q.mean(0); w_, v_ = np.linalg.eigh(np.cov((q - c_).T)); n_ = v_[:, 0] * np.sign(v_[0, 0] * sg); PL[sg] = (c_, n_)
    with bm(o) as b:
        for sg in (1, -1): c_, n_ = PL[sg]; bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], dist=.0025, plane_co=tuple(to_b(c_[None])[0]), plane_no=tuple(to_b(n_[None])[0]))
    R0, CP, ARM, SL = to_w(verts(o)), attr(o, 'pos', 3)[:, :3].astype(float), attr(o, 'arm'), attr(o, 'sl', 3)[:, :3]; CF = [tuple(p.vertices) for p in o.data.polygons]; drop(o); SIDE = np.stack([(R0 - PL[sg][0]) @ PL[sg][1] for sg in (1, -1)], 1); isarm = lambda q: 1 if R0[q].mean(0)[0] > 0 and SIDE[q, 0].mean() > 0 else -1 if R0[q].mean(0)[0] < 0 and SIDE[q, 1].mean() > 0 else 0
    # 碗靠在胸口：毛衣讓開一點
    def off(P, gap): e = sd(P); g = np.stack([(sd(P + v) - sd(P - v)) / .002 for v in np.eye(3) * .001], 1); k = (P[:, 1] > BOWL[1] - .02) & (P[:, 1] < BOWL[1] + .074) & (P[:, 2] < BOWL[2]) & (np.abs(P[:, 0]) < .05); return P + np.array([0, 0, -1.]) * (np.maximum(0, gap - e) * k)[:, None]
    nb = [set() for _ in CP]
    for q in CF:
        for a, b in zip(q, q[1:] + q[:1]): nb[a].add(b); nb[b].add(a)
    ni = [np.array(sorted(s)) for s in nb]; edge = np.array([len(s) < 4 for s in nb])
    for _ in range(2): CP = np.array([CP[i] if edge[i] else CP[i] * .55 + CP[ni[i]].mean(0) * .45 for i in range(len(CP))])
    CP = off(CP, .010); A0 = np.abs(ARM); body = A0 < .5; TH = np.arctan2(R0[:, 0], R0[:, 2])
    # 身體繞一圈有多長：用胸口和腰附近的點量，織紋才不會前面窄、旁邊寬
    m = body & (R0[:, 1] > .95) & (R0[:, 1] < 1.22); bins = np.linspace(-np.pi, np.pi, 73); rad = np.array([np.hypot(R0[m, 0], R0[m, 2])[(TH[m] >= a) & (TH[m] < b)].max() if ((TH[m] >= a) & (TH[m] < b)).any() else np.nan for a, b in zip(bins[:-1], bins[1:])]); mid = (bins[1:] + bins[:-1]) / 2; ok = ~np.isnan(rad); rad = np.interp(mid, mid[ok], rad[ok], period=2 * np.pi); xy = np.stack([np.sin(mid) * rad, np.cos(mid) * rad], 1); seg = np.linalg.norm(np.diff(np.vstack([xy, xy[:1]]), axis=0), axis=1); s_ = np.r_[0, np.cumsum(seg)]; TOT = s_[-1] * 1.13; NB = int(round(TOT / TILE)); a_ = np.r_[mid, mid[0] + 2 * np.pi]; arc = lambda t: np.interp((np.asarray(t) - mid[0]) % (2 * np.pi) + mid[0], a_, s_ / s_[-1]) * NB; NS = 5; log('一圈', round(TOT, 3), '公尺，織紋', NB, '格')
    # ---- 身體和袖子：照著攤平時的位置排織紋；羅紋的地方另外做
    keep = [q for q in CF if not ((A0[list(q)] > .5).all() and (SL[list(q), 0] > LEN - .048).all()) and not ((A0[list(q)] < .5).all() and (R0[list(q), 1] < .893).all())]; o = mesh('knit', CP, keep, M['wool'], True, True); uvs = []
    for q in keep:
        q = list(q); arm_ = isarm(q) != 0
        if arm_: t = unroll(SL[q, 1], SL[q[0], 1]); uvs.append(np.stack([t / (2 * np.pi) * NS, SL[q, 0] / TILE], 1))
        else: u = arc(TH[q]); u = u[0] + (u - u[0] + NB / 2) % NB - NB / 2; uvs.append(np.stack([u, R0[q, 1] / TILE], 1))
    set_uv(o, np.concatenate(uvs)); clean(o); P['knit'] = [o]
    bs = Sheet(TH[body], R0[body, 1], CP[body], .16); ss = {}
    for sd_, sg in (('L', 1), ('R', -1)): m = (ARM * sg > .15); ss[sd_] = Sheet(SL[m, 1], SL[m, 0], CP[m], .045)
    ribs = []
    def band(name, f, rows, n, amp, tuck, tile):
        """羅紋：n 條直的凸紋。rows 是沿著的位置，最後往裡面折進去一截"""
        a = np.arange(n * 2) / (n * 2) * 2 * np.pi - np.pi; G_ = smooth(np.stack([f(a, l) for l in rows]), 3); N_ = nrm(G_); c = G_.mean(1, keepdims=True); k = len(rows); e = np.minimum(1, np.arange(k) / 2.0)[:, None]; bump = np.where(np.arange(n * 2) % 2 == 0, amp, -amp * .8)[None] * (.35 + .65 * e); swell = (.0022 * np.sin(np.linspace(0, np.pi, k)) + .0012 - .0040 * (1 - e[:, 0]))[:, None]; H = G_ + N_ * (bump + swell)[..., None]; ax = unit((c[-1] - c[-2])[0]); rows_ = [H]
        for q, (dn, inn) in enumerate(tuck): rows_.append((G_[-1] + ax * dn + (N_[-1] * (bump[-1] * (1 - q / len(tuck)))[:, None]) - N_[-1] * inn)[None])
        H = np.concatenate(rows_); nv = len(H); dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=2).mean(1))]; U_ = np.stack([np.broadcast_to((np.arange(n * 2 + 1) + 1)[None] / 16, (nv, n * 2 + 1)), np.broadcast_to(dist[:, None] / tile, (nv, n * 2 + 1))], 2); return loft(name, H, U_, M['wool'])
    for sd_ in 'LR': ribs.append(band('cuff', ss[sd_], np.linspace(LEN - .058, LEN + .012, 7), 34, .0016, [(.0030, .0012), (.0022, .0048), (-.010, .0062), (-.030, .0050)], .050))
    ribs.append(band('hem', bs, np.linspace(.904, .852, 6), 96, .0018, [(.0030, .0015), (.0020, .0058), (-.012, .0085), (-.034, .0085)], .055)); P['rib'] = ribs
    # ---- 胸前的麻花：兩股繞在一起，半沉在毛衣裡
    cab = []; inv = lambda u: np.interp(u, arc(np.linspace(-1.2, 1.2, 200)), np.linspace(-1.2, 1.2, 200)); u0 = float(arc(0.0))
    def cable(f, pt, l0, l1, pitch, wid, ph=0.0, rr=.0062, seam=1):
        n = int(abs(l1 - l0) / pitch * 9); L_ = np.linspace(l0, l1, n); base = smooth(np.stack([[f(pt + dx, l)[()] for dx in (-.012, 0, .012)] for l in L_]).reshape(n, 3, 3), 2, False); base = off(base.reshape(-1, 3), .016).reshape(n, 3, 3)
        side = base[:, 2] - base[:, 0]; side /= np.linalg.norm(side, axis=1)[:, None]; T = np.gradient(base[:, 1], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.cross(side, T); N_ *= np.sign((N_ * (base[:, 1] - seam)).sum() + 1e-9); out = []
        for k in (0, 1):
            t = (np.arange(n) / 9 + ph) * 2 * np.pi + k * np.pi; e = st(0, 3, np.arange(n)) * st(0, 3, np.arange(n)[::-1]); C = base[:, 1] + side * (np.sin(t) * wid)[:, None] + N_ * ((.0022 + .0034 * np.cos(t)) * e - .004 * (1 - e))[:, None]; T2 = np.gradient(C, axis=0); T2 /= np.linalg.norm(T2, axis=1)[:, None]; B2 = np.cross(T2, N_); B2 /= np.linalg.norm(B2, axis=1)[:, None]; B2 *= np.sign((B2 * side).sum(1))[:, None]; N2 = np.cross(B2, T2); N2 *= np.sign((N2 * N_).sum(1))[:, None]; an = np.radians([-28, 18, 60, 90, 120, 162, 208]); G_ = np.stack([C + B2 * (np.cos(a) * rr * 1.18) + N2 * (np.sin(a) * rr) for a in an], 1); dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; U_ = np.stack([np.broadcast_to(np.linspace(.02, .355, 7)[None], (n, 7)), np.broadcast_to(dist[:, None] / .050, (n, 7))], 2); q = loft('cable', G_, U_, M['wool'], False); nn = to_w(np.array([p.normal for p in q.data.polygons])); 
            if (nn * np.repeat(N_[:-1], 6, 0)).sum() < 0: q.data.flip_normals()
            out.append(q)
        return out
    cb = CP[body].mean(0)
    for j, du in enumerate((-1.18, 0, 1.18)): cab += cable(bs, float(inv(u0 + du)), .900, 1.345 if j != 1 else 1.33, .062, .0074, j * .25, seam=cb)
    for sd_, sg in (('L', 1), ('R', -1)): cs = CP[ARM * sg > .5].mean(0); cab += cable(ss[sd_], .25, .085, LEN - .062, .058, .0062, .1, .0052, seam=cs)
    P['cable'] = cab
    # 袖子接身體的那條縫：一圈細細的突起，蓋住織紋換方向的地方
    e_ = {}
    for q in keep:
        for a, b in zip(q, q[1:] + q[:1]): e_.setdefault((min(a, b), max(a, b)), []).append(isarm(list(q)) != 0)
    sm = [k for k, v in e_.items() if len(v) == 2 and v[0] != v[1]]; P['seam'] = []; adj = {}
    for a, b in sm: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    seen = set(); vn = normals(mesh('tmpn', CP, keep, None, True, True)); vn = to_w(vn); drop(bpy.data.objects['tmpn'])
    for a in list(adj):
        if a in seen: continue
        path = [a]; seen.add(a)
        while True:
            nx = [b for b in adj[path[-1]] if b not in seen]
            if not nx: break
            path.append(nx[0]); seen.add(nx[0])
        if len(path) > 12: L_ = np.array(path); C = CP[L_] + vn[L_] * .0008; C = (np.roll(C, 1, 0) + np.roll(C, -1, 0)) * .25 + C * .5 if path[0] in adj[path[-1]] else C; C = spline(np.vstack([C, C[:1]]) if path[0] in adj[path[-1]] else C, max(44, len(path) // 2)); q = tube('seam', C, .0026, 5, M['wool']); vv = np.empty(len(q.data.loops), 'i4'); q.data.loops.foreach_get('vertex_index', vv); set_uv(q, np.stack([(vv % 5) / 5 * .125, (vv // 5) * .16], 1)); P['seam'].append(q)
    # ---- 手：貼著碗；不小心壓進碗裡的地方推出來
    names = r.names; hw = r.W[:, [k for k, n in enumerate(names) if n.startswith(('wrist', 'metacarpal', 'finger'))]].sum(1); hand = [f for f in bf if all(hw[i] > .30 for i in f)]; HP = BP.copy(); hi = np.array(sorted({i for f in hand for i in f})); e = sd(HP[hi]); g = np.stack([(sd(HP[hi] + v) - sd(HP[hi] - v)) / .002 for v in np.eye(3) * .001], 1); ok = (e > -.0065) & (HP[hi][:, 1] < BOWL[1] + .061); HP[hi] += g * (np.maximum(0, .0006 - e) * ok)[:, None]; log('手指壓進碗裡最深', round(float(-e[ok].min()) * 1000, 2), 'mm'); h_ = mesh('hand', HP, hand, M['skin'], True, True); P['hand'] = [h_]; marks(h_, r, HP); clean(h_)
    hv = BP[sorted({i for f in bf for i in f})]; hv = hv[(hv[:, 1] > 1.40) & (np.abs(hv[:, 0]) < .14)]
    face = [f for f in bf if all(BP[i][1] > 1.34 and abs(BP[i][0]) < .13 and hw[i] < .1 for i in f)]; FP = BP.copy(); hc = hv.mean(0); lowf = st(1.545, 1.485, BP[:, 1]) * st(.04, .09, BP[:, 2]); FP = FP + (hc - FP) * (.05 + .26 * lowf)[:, None]; P['face'] = [mesh('face', FP, face, M['skin'], True, True)]; clean(P['face'][0]); lowres(P['face'][0], faces=900); set_attr(P['face'][0], 'dark', np.ones(len(P['face'][0].data.vertices)))
    for k in ('fj', 'nail', 'tipk'): set_attr(P['face'][0], k, np.full(len(P['face'][0].data.vertices), 9.0 if k == 'fj' else 0.0))
    from scipy.spatial import ConvexHull
    hd = BP[sorted({i for f in bf for i in f})]; hd = hd[(hd[:, 1] > 1.405) & (np.abs(hd[:, 0]) < .10)].copy(); hd[:, 2] = np.minimum(hd[:, 2], hd[np.abs(hd[:, 0]) > .024][:, 2].max()); hu = ConvexHull(hd); hf = [tuple(f) if np.dot(np.cross(hd[f[1]] - hd[f[0]], hd[f[2]] - hd[f[0]]), e_q[:3]) > 0 else tuple(f[::-1]) for f, e_q in zip(hu.simplices, hu.equations)]; nk = [f for f in bf if all(BP[i][1] < 1.44 for i in f)]
    tree = bvh([(BP, nk), (CP, CF), (hd, hf)]); P['scarf'] = [wrap(tree, M['scarf'], bvh([(hd, hf), (BP, [f for f in bf if all(BP[i][1] < 1.44 and abs(BP[i][0]) < .085 for i in f)])]))]; P['hair'] = [hair(hv, bvh([(BP, bf)]), M['hair'], seg=8, kk=3, lows=(1.474, 1.471, 1.463, 1.446, 1.432, 1.420))]
    # ---- 長褲：毛衣底下露出來的一截，到膝蓋。寬寬的，兩條腿各自垂著，前面有一條折線
    tv = np.array(sorted({i for f, g_ in zip(F, G) if g_ == 'helper-tights' for i in f})); B_ = BP[tv]; B_ = B_[np.abs(B_[:, 0]) < .24]; pz = []
    def ringat(y, sel, n, ez):
        q = B_[(np.abs(B_[:, 1] - y) < .022) & sel(B_[:, 0])]; c = (q.max(0) + q.min(0)) / 2; hx, hz = (q[:, 0].max() - q[:, 0].min()) / 2 + ez, (q[:, 2].max() - q[:, 2].min()) / 2 + ez; a = np.arange(n) / n * 2 * np.pi; k = 2.25; ca, sa = np.cos(a), np.sin(a); return np.stack([c[0] + hx * np.sign(sa) * np.abs(sa) ** (2 / k), np.full(n, y), c[2] + hz * np.sign(ca) * np.abs(ca) ** (2 / k)], 1)
    def leg_(name, ys, sel, n, ez, fold): Gp = np.stack([ringat(y, sel, n, e_) for y, e_ in zip(ys, ez)]); a = np.arange(n) / n * 2 * np.pi; w_ = np.sin(a * 3 + np.array(ys)[:, None] * 21) * .0035 + np.exp(-((a - np.pi * (0 if fold else 9)) / .16) ** 2)[None] * .006 + np.exp(-((a - 2 * np.pi) / .16) ** 2)[None] * .006 * fold; Gp += nrm(Gp) * w_[..., None]; u_ = np.arange(n + 1) / n * 3; U_ = np.stack([np.broadcast_to(u_[None], (len(ys), n + 1)), np.broadcast_to(np.array(ys)[:, None] / .22, (len(ys), n + 1))], 2); return loft(name, Gp, U_, M['pants'])
    pz.append(leg_('hip', [.900, .875, .845, .815, .78, .745], lambda x: x < 9, 40, [-.006, -.002, .008, .016, .020, .016], 0))
    for sg in (-1, 1): pz.append(leg_('leg', [.80, .74, .68, .61, .54, .47, .40], lambda x, sg=sg: x * sg > .012, 26, [.012, .020, .024, .028, .032, .036, .040], 1))
    P['pants'] = pz; return P, r
def marks(o, r, HP):
    """手上的細節要畫在哪裡：離指節多遠、指甲在哪裡"""
    P_ = to_w(verts(o)); n = len(P_); fj, nail, tip = np.full(n, 9.0), np.zeros(n), np.zeros(n)
    for s in 'LR':
        for f in range(1, 6):
            B = ['finger%d-%d.%s' % (f, i, s) for i in (1, 2, 3)]; pts = [r.at(b) for b in B] + [r.at(B[2], 'tail')]; k0 = 1 if f > 1 else 1
            a, b = pts[2], pts[3]; ax = unit(b - a); L = np.linalg.norm(b - a); q = P_ - a; t = q @ ax / L; w = q - np.outer(q @ ax, ax); dd = np.linalg.norm(w, axis=1); near = (t > -.4) & (t < 1.5) & (dd < .013); bend = unit(np.cross(unit(pts[2] - pts[1]), ax)) if np.linalg.norm(np.cross(unit(pts[2] - pts[1]), ax)) > .05 else unit(np.cross(unit(pts[1] - pts[0]), ax)); dors = unit(np.cross(ax, bend)); 
            if dors @ (unit(pts[1] - pts[0]) + unit(pts[1] - pts[2])) < 0: dors = -dors
            lat = np.cross(ax, dors); x, y = w @ lat, w @ dors; rr = .0076 if f > 1 else .0094; m = near & (y > 0); e = np.maximum(np.abs(x) / (rr * .80), np.maximum((.44 - t) / .5 + .92, (t - 1.02) / .4 + .92)); nail[m] = np.maximum(nail[m], st(1.12, .92, e[m])); tip[near] = np.maximum(tip[near], st(.2, 1.0, t[near]))
            for j in (1, 2): d_ = unit(pts[j + 1] - pts[j - 1]); q = P_ - pts[j]; al = q @ d_; w2 = np.linalg.norm(q - np.outer(al, d_), axis=1); m2 = (w2 < .0135) & (np.abs(al) < .010); fj[m2] = np.where(np.abs(al[m2]) < np.abs(fj[m2]), al[m2], fj[m2])
    set_attr(o, 'fj', fj); set_attr(o, 'nail', nail); set_attr(o, 'tipk', tip)
def wrap(tree, mat, ht, n=140, K=28, seed=5):
    """跟雨傘底下那個人同一條圍巾：繞兩圈，前面高高堆到鼻子，剩下的一頭甩到背後"""
    d2 = math.radians; pts = [(150, .080, .084, 1.390), (180, .084, .088, 1.396), (240, .088, .092, 1.388), (300, .096, .104, 1.368), (340, .100, .118, 1.366), (380, .102, .122, 1.372), (430, .102, .112, 1.384), (480, .100, .098, 1.392), (540, .100, .100, 1.404), (600, .104, .104, 1.414), (655, .110, .120, 1.436), (690, .112, .130, 1.450), (720, .112, .136, 1.446), (750, .114, .130, 1.434), (785, .120, .122, 1.420), (818, .130, .112, 1.414), (848, .120, .118, 1.404)]
    c = np.array([0, .014]); P = []
    for a, rx, rz, y in pts:      # 頭低著，臉在前面：圍巾要繞在臉的外面，厚度才不會被擠扁
        v = np.array([math.sin(d2(a)) * rx, 0, math.cos(d2(a)) * rz]); R_ = np.linalg.norm(v); v = v / R_; o_ = np.array([0, y, c[1]]); far = 0
        for dy in (-.03, 0, .03):
            h = ht.ray_cast(Vector(o_ + v * .5 + np.array([0, dy, 0])), Vector(-v), .5)[0]; far = max(far, 0 if h is None else np.linalg.norm((np.array(h) - o_)[[0, 2]]))
        P.append(o_ + v * (max(R_, min(far, R_ + .06) + (.004 if a < 500 else .019)) if math.cos(d2(a)) > .3 else R_))
    fr = lambda x, y, off: (lambda q: np.array([x, y, (q[0][2] if q[0] is not None else -.15) - off]))(tree.ray_cast(Vector((x, y, -.7)), Vector((0, 0, 1)), 1.2)); P += [fr(x, y, o_) for x, y, o_ in [(.094, 1.372, .022), (.088, 1.312, .015), (.084, 1.250, .013), (.082, 1.186, .013), (.080, 1.126, .013)]]
    C = spline(P, n); T, _, _ = frames(C); s = np.linspace(0, 1, n); dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L = dist[-1]; tail = np.clip((C[:, 1] * -1 + 1.372) / .07, 0, 1) * (np.arange(n) > n * .7); tail = tail * tail * (3 - 2 * tail); ctr = np.stack([np.zeros(n), C[:, 1], np.full(n, c[1])], 1); out = C - ctr; out /= np.linalg.norm(out, axis=1)[:, None]; out = out * (1 - tail[:, None]) + np.array([.10, .16, -1.]) * tail[:, None]; out -= T * (out * T).sum(1)[:, None]; out /= np.linalg.norm(out, axis=1)[:, None]; up = np.cross(out, T); up *= np.sign((up * np.array([0, 1, 0]) + up * np.array([-1, 0, 0]) * tail[:, None]).sum(1) + 1e-9)[:, None]
    lean = np.radians(np.interp(s, [0, .3, .55, .75, 1], [10, 8, 16, 20, 0])) * (1 - tail); o2, u2 = out * np.cos(lean)[:, None] + up * np.sin(lean)[:, None], up * np.cos(lean)[:, None] - out * np.sin(lean)[:, None]; out, up = o2, u2
    w = np.interp(s, [0, .05, .25, .45, .62, .78, 1], [.030, .042, .046, .050, .062, .056, .080]); th = np.interp(s, [0, .06, .5, .78, .88, 1], [.012, .018, .021, .018, .0110, .0090]); rng = np.random.default_rng(seed); V = []
    for i in range(n):
        for k in range(K):
            a = k / K * 2 * np.pi; ca, sa = math.cos(a), math.sin(a); x = np.sign(ca) * abs(ca) ** .78; y = np.sign(sa) * abs(sa) ** .85; q = dist[i] / L * 11; front = sa > 0; f = .0125 * math.sin(x * 5.0 + 1.9 * math.sin(q * 1.1 + .7) + (0 if front else 2)) + .0055 * math.sin(x * 10.5 + 2.2 * math.sin(q * 1.7) + 1) + .0030 * math.sin(q * 6.3 + x * 2.1); f *= (1 - tail[i] * .62) * abs(sa) ** .8; cv = .006 * tail[i] * math.sin(q * 2.1) + .004 * math.sin(q * 3.7 + 1) * (1 - tail[i]); V.append(C[i] + up[i] * (x * w[i] + cv) + out[i] * (y * th[i] + (f if front else f * .4) + .010 * tail[i] * (1 - x * x) * math.sin(q * 1.4)))
    V = push(np.array(V), tree, .0030); G = V.reshape(n, K, 3)
    for _ in range(2): G[1:-1] = G[1:-1] * .5 + (G[:-2] + G[2:]) * .25; G = G * .6 + (np.roll(G, 1, 1) + np.roll(G, -1, 1)) * .2
    V = push(G.reshape(-1, 3), tree, .0060); G = V.reshape(n, K, 3); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([G.mean(0), G.mean(0)[:1]]), axis=0), axis=1))]; t = .092; U_ = np.stack([np.broadcast_to(per[None] / t, (n, K + 1)), np.broadcast_to(dist[:, None] / t, (n, K + 1))], 2); o = loft('scarf', G, U_, mat)
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    e = G[-1]; fr_ = []; dn = T[-1]
    for i in range(15):
        x = -1 + 2 * (i + .5) / 15; p = C[-1] + up[-1] * x * w[-1] * .93 + out[-1] * .001; a = rng.uniform(-.008, .008); l = rng.uniform(.040, .052); q = spline([p - dn * .004, p + dn * l * .4 + up[-1] * a * .4 + out[-1] * rng.uniform(.000, .003), p + dn * l + up[-1] * a + out[-1] * rng.uniform(-.002, .004)], 6); q = push(q, tree, .004); f = tube('fringe', q, [.0030, .0036, .0034, .0033, .0030, .0016], 6, mat); fr_.append(f); vv = np.empty(len(f.data.loops), 'i4'); f.data.loops.foreach_get('vertex_index', vv); set_uv(f, np.stack([(vv % 6) / 6 * .18, (vv // 6) * .10], 1))
    return join([o] + fr_, 'scarf')
def quick(n, c, rough=.8): m = Mat(n); m.done(col=c, rough=rough); return m.m
def skin():
    """手：指節的橫紋、指甲、指尖和關節比較紅"""
    m = Mat('skin'); fj, nl, tp = m.attr('fj'), m.attr('nail'), m.attr('tipk'); n, n2 = m.noise(55, 4), m.noise(420, 4, .7); a = m.ao(.010); G_ = lambda x, s_: ((x / s_) ** 2 * -1).exp(); wv = (m.noise(260, 3) - .5) * .0016; f = fj + wv; ln = (G_(f, .00035) + G_(f - .0021, .00030) * .8 + G_(f + .0021, .00030) * .8 + G_(f - .0043, .0003) * .5 + G_(f + .0043, .0003) * .5).min(1); kn = G_(fj, .0055)
    c = m.mix(n * .7 + n2 * .3, '#b98a72', '#d6ae97'); c = m.mix(kn * .30 + tp * .22, c, '#c0705c'); c = m.mix(ln * .20, c, '#9a6250'); c = m.mix((1 - a) * .75, c, '#7a3a2f'); dk = m.attr('dark'); ed = nl.step(.05, .5) * nl.step(.95, .55); c = m.mix(nl * .75, c, '#dba898'); c = m.mix(ed * .5, c, '#94584a'); c = m.mix(dk, c, '#120b09'); h = n2 * .00010 - ln * .00030 + nl.step(.35, .75) * .00045 - ed * .0003; m.done(col=c, rough=m.mix(nl, (n2 - .5) * .12 + .50, .26), height=h); return m.m
if __name__ == '__main__' and sys.argv[1] == 'look':
    reset(); k = sys.argv[4] if len(sys.argv) > 4 else 'a'; M = dict(wool=tex('knit', WOOL, 1.1), scarf=tex('knit', SCARF), hair=tex('hair', HAIR, .8), skin=skin(), pants=quick('pants', PANTS)); P, r = build(M, sys.argv[3]); log('點', {a: sum(len(o.data.vertices) for o in v) for a, v in P.items()}); mb = Mat('bowl'); mb.done(col='#a08a62', rough=.35); bowl(mb.m)
    for q in P['hand']: mod(q, 'SUBSURF', levels=2, render_levels=2)
    if 'g' in k: shot(D + sys.argv[2] + 'g', (0, 1.30, .05), [(.0, -.06, 1), (.35, .05, 1)], 1.05, size=560, spp=12)
    if 'h' in k: shot(D + sys.argv[2] + 'h', tuple(BOWL + [0, .02, .02]), [(.1, .35, 1), (.8, .5, .5), (-.4, -.6, 1)], .46, size=560, spp=14)
    if 't' in k: shot(D + sys.argv[2] + 't', (0, 1.45, .02), [(0, .0, 1), (.7, .1, .7), (0, .5, 1)], .62, size=560, spp=12)
    if k == 'a': shot(D + sys.argv[2], (0, 1.20, 0), [(0, .15, 1), (.75, .2, .7), (0, .3, -1)], 1.50, size=560, spp=12)
    if k == 'c': shot(D + sys.argv[2], (0, 1.16, .1), [(0, .15, 1), (.7, .2, .6)], .62, size=700, spp=14)

if __name__ == '__main__' and sys.argv[1] == 'bake':
    from mats import prop, dense
    reset(); M = dict(wool=quick('knit', WOOL), scarf=quick('scarf', SCARF), hair=quick('hair', HAIR), skin=skin(), pants=quick('pants', PANTS)); P, r = build(M, sys.argv[3]); mb = quick('bowl', '#a08a62', .35); bw = bowl(mb); clothes = P['knit'] + P['rib'] + P['cable'] + P['seam']
    for o, t_, k in [(q, WOOL, 1.18) for q in clothes] + [(P['scarf'][0], '#a35a50', 1.0), (P['hair'][0], '#6b4f42', .92)] + [(q, PANTS, 1.0) for q in P['pants']]: n = len(o.data.vertices); set_attr(o, 'tint', np.tile(np.clip(np.array([int(t_[i:i + 2], 16) / 255 for i in (1, 3, 5)]) * .5 * k, 0, 1), (n, 1)))
    hd = P['hand'][0]; lowres(hd, faces=5200); allc = clothes + P['scarf'] + P['pants']
    vertex_ao(clothes, n=36, dist=.16, also=P['scarf'] + [hd, bw]); vertex_ao(P['scarf'], n=30, dist=.12, also=clothes + P['hair']); vertex_ao(P['hair'], n=24, dist=.05, also=P['scarf']); vertex_ao(P['pants'], n=30, dist=.20, also=clothes); log('遮蔽好了')
    for q in [hd] + P['face']: set_attr(q, 'sss', np.full(len(q.data.vertices), .30 if q is hd else 0.0))
    if 'dark' not in hd.data.attributes: set_attr(hd, 'dark', np.zeros(len(hd.data.vertices)))
    dense(1.0, hd); dense(.18, *P['face']); J, A_, B = prop('figure', [hd] + P['face'], int(sys.argv[2]), floor=allc + [bw], smart=80, margin=.002, ao_dist=.05, aospp=48, wn=False, q=80, nq=80)
    W_ = join(clothes, 'wool'); PT = join(P['pants'], 'pants')
    for o in (J[0], W_, PT, P['scarf'][0], P['hair'][0]): set_verts(o, to_b(to_w(verts(o)) - np.array([0, FOOT, 0])))
    export('figure', [dict(o=W_, tex='knit', name='wool'), dict(o=P['scarf'][0], tex='knit', name='scarf'), dict(o=P['hair'][0], tex='hair', name='hair'), dict(o=J[0], name='hand'), dict(o=PT, tex='linen', name='pants')])
