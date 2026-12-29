"""頭髮和圍巾。座標同 body.py：x 是這個人的左邊、y 朝上、z 朝前"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit2 import *; from body import *

def pose_all(cache=HERE + '/pose.pkl'):
    """撐傘的姿勢，跟大衣模擬用的一樣。算好一次就存起來"""
    import pickle
    V, F, G = human(SOMEONE, 1.63); r = Rig(V)
    if os.path.exists(cache): r.rot, r.grip = pickle.load(open(cache, 'rb')); return V, F, G, r
    for a, d in (('L', 1), ('R', -1)): r.set('upperleg01.' + a, 'z', -d * 4.6); r.set('foot.' + a, 'z', d * 3.5)
    r.set('spine02', 'x', 2.5); r.set('neck01', 'x', 7); r.set('head', 'x', 6); carry(r)
    for i in (2, 3, 4, 5): curl(r, 'L', i, (18 + 4 * i, 24, 14))
    curl(r, 'L', 1, (12, 14, 10)); top, dn = r.grip; hold(r, 'R', top + dn * .592, -dn, (.30, .10, .95), (.93, .05, -.35)); pickle.dump((r.rot, r.grip), open(cache, 'wb')); return V, F, G, r

def bvh(objs):
    """給一串 (頂點, 面)，合成一個可以查最近點的樹（網站座標）"""
    V, F, n = [], [], 0
    for v, f in objs: V.append(np.asarray(v, float)); F += [tuple(int(i) + n for i in q) for q in f]; n += len(v)
    V = np.concatenate(V); return BVHTree.FromPolygons([tuple(p) for p in V], F)
def push(P, tree, gap, reach=.06):
    """太靠近或跑到裡面的點推出來"""
    Q = np.array(P, float)
    for i, p in enumerate(Q):
        q, n, k, d = tree.find_nearest(Vector(p), reach)
        if q is None: continue
        s = (Vector(p) - q).dot(n)
        if s < gap: Q[i] = np.array(q) + np.array(n) * gap
    return Q

def scarf(tree, mat, seed=3, n=150, K=44):
    """粗針的圍巾：繞一圈半，一頭往後甩過左肩，垂在背上"""
    d2 = math.radians; pts = [(-60, .095, .085, 1.345), (-20, .098, .102, 1.338), (30, .098, .108, 1.352), (75, .092, .100, 1.385), (120, .088, .092, 1.412), (180, .088, .092, 1.420), (240, .088, .092, 1.412), (290, .094, .100, 1.394), (335, .102, .124, 1.402), (380, .112, .138, 1.404), (425, .122, .130, 1.400), (462, .130, .112, 1.402), (490, .118, .118, 1.402)]
    c = np.array([0, .022]); P = [np.array([math.sin(d2(a)) * rx, y, c[1] + math.cos(d2(a)) * rz]) for a, rx, rz, y in pts]; back = lambda x, y, off: (lambda q: np.array([x, y, (q[0][2] if q[0] is not None else -.15) - off]))(tree.ray_cast(Vector((x, y, -.7)), Vector((0, 0, 1)), 1.2)); P += [back(x, y, o_) for x, y, o_ in [(.092, 1.376, .022), (.087, 1.322, .015), (.083, 1.262, .013), (.081, 1.200, .013), (.079, 1.138, .013), (.077, 1.078, .013)]]
    C = spline(P, n); T, _, _ = frames(C); s = np.linspace(0, 1, n); k0 = (len(pts) - 1) / (len(P) - 1); dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L = dist[-1]; tail = np.clip((C[:, 1] * -1 + 1.395) / .09, 0, 1) * (np.arange(n) > n * .6); tail = tail * tail * (3 - 2 * tail)
    # 寬邊原本直直立著，到了背後攤平
    ctr = np.stack([np.zeros(n), C[:, 1], np.full(n, c[1])], 1); out = C - ctr; out /= np.linalg.norm(out, axis=1)[:, None]; out = out * (1 - tail[:, None]) + np.array([.10, .16, -1.]) * tail[:, None]; out -= T * (out * T).sum(1)[:, None]; out /= np.linalg.norm(out, axis=1)[:, None]; up = np.cross(out, T); up *= np.sign((up * np.array([0, 1, 0]) + up * np.array([-1, 0, 0]) * tail[:, None]).sum(1) + 1e-9)[:, None]
    lean = np.radians(np.interp(s, [0, .3, .5, .72, 1], [18, 6, 14, 26, 0])) * (1 - tail); o2, u2 = out * np.cos(lean)[:, None] + up * np.sin(lean)[:, None], up * np.cos(lean)[:, None] - out * np.sin(lean)[:, None]; out, up = o2, u2
    w = np.interp(s, [0, .06, .30, .60, .75, 1], [.030, .043, .046, .050, .058, .083]); th = np.interp(s, [0, .06, .5, .75, .85, 1], [.012, .018, .021, .018, .0105, .0085]); rng = np.random.default_rng(seed); V = []; UV = []
    for i in range(n):
        for k in range(K):
            a = k / K * 2 * np.pi; ca, sa = math.cos(a), math.sin(a); x = np.sign(ca) * abs(ca) ** .78; y = np.sign(sa) * abs(sa) ** .85; q = dist[i] / L * 9; front = sa > 0
            f = .0085 * math.sin(x * 5.2 + 1.3 * math.sin(q * .9 + .7) + (0 if front else 2)) + .0045 * math.sin(x * 10.5 + 1.8 * math.sin(q * 1.3) + 1); f *= (1 - tail[i] * .62) * abs(sa) ** .8; curlv = .006 * tail[i] * math.sin(q * 2.1) + .004 * math.sin(q * 3.7 + 1) * (1 - tail[i]); V.append(C[i] + up[i] * (x * w[i] + curlv) + out[i] * (y * th[i] + (f if front else f * .4) + .010 * tail[i] * (1 - x * x) * math.sin(q * 1.4)))
    V = np.array(V); V = push(V, tree, .0030); 
    # 推過以後抹平一點
    G = V.reshape(n, K, 3)
    for _ in range(2): G[1:-1] = G[1:-1] * .5 + (G[:-2] + G[2:]) * .25; G = G * .6 + (np.roll(G, 1, 1) + np.roll(G, -1, 1)) * .2
    V = push(G.reshape(-1, 3), tree, .0060); F = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n - 1) for j in range(K)] + [tuple(range(K))[::-1], tuple((n - 1) * K + j for j in range(K))]
    o = mesh('scarf', V, F, mat, True, True); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([G.mean(0), G.mean(0)[:1]]), axis=0), axis=1))]; TILE = .105; vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); u = np.zeros((len(vi), 2))
    for p in o.data.polygons:
        ii = [vi[l] for l in p.loop_indices]; js = [i % K for i in ii]; wrap = max(js) - min(js) > K / 2 and len(ii) == 4
        for l, i, j in zip(p.loop_indices, ii, js): u[l] = ((per[j + K if wrap and j == 0 else j]) / TILE, dist[i // K] / TILE)
    set_uv(o, u)
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    # 流蘇
    e = G.reshape(n, K, 3)[-1]; ce = e.mean(0); fr = []; dn = T[-1]
    for i in range(15):
        x = -1 + 2 * (i + .5) / 15; p = C[-1] + up[-1] * x * w[-1] * .93 + out[-1] * .001; a = rng.uniform(-.008, .008); l = rng.uniform(.040, .052); q = spline([p - dn * .004, p + dn * l * .4 + up[-1] * a * .4 + out[-1] * rng.uniform(.000, .003), p + dn * l + up[-1] * a + out[-1] * rng.uniform(-.002, .004)], 6); q = push(q, tree, .004); f = tube('fringe', q, [.0030, .0036, .0034, .0033, .0030, .0016], 6, mat); fr.append(f); vv = np.empty(len(f.data.loops), 'i4'); f.data.loops.foreach_get('vertex_index', vv); set_uv(f, np.stack([(vv % 6) / 6 * .18, (vv // 6) * .10], 1))
    return join([o] + fr, 'scarf')

def hair(headV, tree, mat, seed=11, seg=11, kk=5, lows=(1.428, 1.428, 1.424, 1.416, 1.405, 1.395), hole=None):
    """中長髮：從頭頂的髮旋往下，尾端塞進圍巾裡；瀏海蓋過眼睛。最後一層是繞著髮旋的短髮，頭頂才是圓的。hole：圍巾，有給就把脖子和圍巾之間補起來"""
    rng = np.random.default_rng(seed); top = headV[:, 1].max(); c = np.array([0, top - .092, np.median(headV[headV[:, 1] > top - .09][:, 2])]); log('頭', c, top)
    skull = lambda d: (lambda h: np.array(h[0]) if h[0] is not None else c + d * .09)(tree.ray_cast(Vector(c + d * .30), Vector(-d), .30)); crown = np.array([-.012, math.cos(math.radians(24)), -math.sin(math.radians(24))]); crown /= np.linalg.norm(crown); X = np.cross([1, 0, 0], crown); X = np.array([1., 0, 0]) - crown * crown[0]; X /= np.linalg.norm(X); Z = np.cross(X, crown); O = []; U = []; F = []; W = []; top_ = skull(crown)
    def strand(az, start, lift, w, end, seedv, thick=.30, n=seg, flare=0.0, sway=0.0, root=.55, stop=128, sink=0.0, near=1.55, wr=(.60, .90, 1, .72, .10), drape=False, rise=18):
        """az：從髮旋往哪個方向（度，0 是臉）；start：離髮旋幾度開始；end：最低到哪個高度；root：髮根有幾成的高度；stop：到幾度就收尾（短髮）；sink：收尾的時候沉下去幾成；near：點往髮根靠多少；drape：碰到脖子和背就貼著往下長；rise：幾度之內升到全高"""
        path = []; short = stop < 128
        for t in np.linspace(math.radians(start), math.radians(stop), 44):
            g = math.degrees(t); a = math.radians(az + 52 * math.exp(-g / 13)); d = crown * math.cos(t) + (X * math.sin(a) + Z * math.cos(a)) * math.sin(t); f = (g - start) / rise; f = 1 if f > 1 else f * f * (3 - 2 * f); p = skull(d / np.linalg.norm(d))
            q = p + d * (lift * (root + (1 - root) * f) * (1 - sink * ((g - start) / (stop - start)) ** 2) + flare * math.sin(min(1, t / 1.9) * math.pi) ** 2)
            if path and not short and (d[1] < .10 or q[1] > path[-1][1] and g > 60): break
            path.append(q)
            if not short and q[1] < end: break
        if short: end = 9
        p = path[-1]; v = path[-1] - path[-2]; v = v / np.linalg.norm(v)
        while p[1] > end:
            v = v * .72 + np.array([sway, -1, 0]) * .28 + np.array([-p[0], 0, c[2] - p[2]]) * (1.3 if p[1] < 1.47 else .15) ; v /= np.linalg.norm(v); p = p + v * .011
            if drape:
                h, m, _, _ = tree.find_nearest(Vector(p), .09); m = np.array(m); h = np.array(h)
                if (p - h) @ m < .0055: p = h + m * .0055; v = v - m * min(0, v @ m); v /= np.linalg.norm(v)
            path.append(p)
            if len(path) > 90: break
        path = np.array(path); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; at_ = l[-1] * np.linspace(0, 1, n) ** (near + .45 * ((seedv * .618) % 1 - .5)); P = np.stack([np.interp(at_, l, path[:, i]) for i in range(3)], 1)      # 靠近髮旋的地方彎得最多，點排密一點；每一束的轉角錯開，輪廓才不會有稜角
        P = np.vstack([P[:1], push(P[1:], tree, max(.004, lift * .55))]); T, _, _ = frames(P); N = P - c; N[:, 1] *= .35 + .65 * np.exp(-(np.linalg.norm(P - top_, axis=1) / .045) ** 2); N /= np.linalg.norm(N, axis=1)[:, None]; N -= T * (N * T).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N); s = at_ / at_[-1]; ww = w * np.interp(s, [0, .10, .55, .85, 1], wr); at = sum(len(q) for q in O); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u0 = rng.random(); k = kk
        for i in range(n):
            x = np.linspace(-1, 1, k); O.append(P[i] + B[i] * (x[:, None] * ww[i]) + N[i] * ((1 - x[:, None] ** 2) * ww[i] * thick - .15 * ww[i])); U.append(np.stack([u0 + x * ww[i] / .100, np.full(k, l[i] / .14 + u0 * 3)], 1))
        for i in range(n - 1):
            for j in range(k - 1): b = at + i * k + j; F.append((b, b + 1, b + k + 1, b + k))
        W.extend(s.repeat(k))
    low = lambda az: np.interp(abs((az + 180) % 360 - 180), [0, 28, 42, 60, 90, 180], lows)
    for i in range(30): az = 42 + i / 29 * 276; strand(az, 20, .0050, .0160, low(az) - .012 - .036 * math.exp(-((az - 180) / 92) ** 4), i, .12, wr=(1, 1, 1, 1.25, 1.7), root=1.0, drape=True)      # 貼著後頸的一層：髮尾不收，從上面看圍巾裡面也是頭髮
    for i in range(46): az = i / 46 * 360 + rng.uniform(-2, 2); strand(az, 4, .008, .0165, low(az) + rng.uniform(-.006, .004), i)
    for i in range(52): az = i / 52 * 360 + rng.uniform(-4, 4); strand(az, rng.uniform(1, 14), .0135 + rng.uniform(0, .004), rng.uniform(.009, .014), low(az) + rng.uniform(-.004, .012), i, .36, flare=.004)
    for i in range(40): az = rng.uniform(0, 360); strand(az, rng.uniform(4, 40), .0185 + rng.uniform(0, .006), rng.uniform(.004, .0075), low(az) + rng.uniform(-.004, .020), i, .45, flare=.006, sway=rng.uniform(-.2, .2))
    for i in range(36): az = i / 36 * 360 + rng.uniform(-6, 6); strand(az, rng.uniform(.3, 3.2), .0165 + rng.uniform(0, .0030), rng.uniform(.0070, .0105), 0, i, .30, n=8, root=.50, rise=8, stop=rng.uniform(42, 66), sink=.50, near=1.2, wr=(.55, .95, 1, .60, .08))      # 繞著髮旋的短髮
    n1 = sum(len(q) for q in O)
    # 頭皮上的一層，免得髮絲之間看得到空隙
    at = sum(len(q) for q in O); nu, nv = 40, 12; V0 = []; U0 = []
    for i in range(nu + 1):
        a = i / nu * 2 * np.pi; dv = X * math.sin(a) + Z * math.cos(a); lim = 100 if math.cos(a) > .5 else 112; prev = None; ln = 0
        for j in range(nv + 1):
            t = math.radians(lim * j / nv); d = crown * math.cos(t) + dv * math.sin(t); p = skull(d / np.linalg.norm(d)); p = p + d * .0065; ln += 0 if prev is None else np.linalg.norm(p - prev); prev = p; V0.append(p); U0.append((i / nu * 5.0, ln / .14))
    O.append(np.array(V0)); U.append(np.array(U0)); W.extend([.25] * len(V0)); F += [(at + i * (nv + 1) + j, at + i * (nv + 1) + j + 1, at + (i + 1) * (nv + 1) + j + 1, at + (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    n2 = sum(len(q) for q in O)
    if hole:                                                                # 圍巾裡面：從脖子接到圍巾內側的一圈深色領口，從上面看不到皮膚
        nk = headV[(headV[:, 1] > 1.40) & (headV[:, 1] < 1.46) & (np.abs(headV[:, 0]) < .07)]; ax = np.array([0, 0, (nk[:, 2].min() + nk[:, 2].max()) / 2]); m_ = 48; V1 = []; U1 = []; ro = []; ri = []
        for i in range(m_):
            dv = np.array([math.sin(i / m_ * 2 * np.pi), 0, math.cos(i / m_ * 2 * np.pi)]); h = [hole.ray_cast(Vector(ax + [0, y, 0]), Vector(dv), .25)[3] for y in (1.405, 1.415, 1.425)]; ro.append(max([x for x in h if x] or [.10])); h = tree.ray_cast(Vector(ax + [0, 1.448, 0] + dv * .16), Vector(-dv), .16)[3]; ri.append(.16 - (h or .10))
        for i in range(m_ + 1):
            a = i / m_ * 2 * np.pi; dv = np.array([math.sin(a), 0, math.cos(a)]); r1, r0 = ri[i % m_] - .003, ro[i % m_] + .005
            for j, (k_, y) in enumerate(((0, 1.448), (.35, 1.430), (.75, 1.419), (1, 1.417))): V1.append(ax + [0, y, 0] + dv * (r1 + (r0 - r1) * k_)); U1.append((i / m_ * 5.0, j * .12))
        at = n2; O.append(np.array(V1)); U.append(np.array(U1)); W.extend([.25] * len(V1)); F += [(at + i * 4 + j, at + i * 4 + j + 1, at + (i + 1) * 4 + j + 1, at + (i + 1) * 4 + j) for i in range(m_) for j in range(3)]; log('領口', np.round([min(ri), max(ri), min(ro), max(ro)], 3))
    V = np.concatenate(O); UU = np.concatenate(U); o = mesh('hair', V, F, mat, True, True); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); set_uv(o, UU[vi]); set_attr(o, 'len', np.array(W)); set_attr(o, 'deep', (np.arange(len(V)) >= n1) * 1.0 + (np.arange(len(V)) >= n2) * .5); log('頭髮', len(V)); return o
