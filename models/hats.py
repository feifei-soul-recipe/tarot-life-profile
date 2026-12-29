"""撐傘的人頭上的東西：低頭看路的臉、毛線帽、漁夫帽、安全帽、拉高的圍巾、露在帽子外面的頭髮"""
from man import *
from scipy.spatial import ConvexHull
E_ = 'expression/units/asian/'
def headframe():
    h = np.array([i for i in {i for f in bf for i in f} if V[i][1] > 1.44 and abs(V[i][0]) < .11]); a, b = V[h], BP[h]; ca, cb = a.mean(0), b.mean(0); u, s, vt = np.linalg.svd((a - ca).T @ (b - cb)); R = vt.T @ np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))]) @ u.T; return R
RH = headframe(); UP, FW, LF = RH @ [0, 1., 0], RH @ [0, 0, 1.], RH @ [1., 0, 0]
hv = BP[sorted({i for f in bf for i in f})]; hv = hv[(hv[:, 1] > 1.40) & (np.abs(hv[:, 0]) < .12)]; HC = np.array([0, hv[:, 1].max() - .092, np.median(hv[hv[:, 1] > hv[:, 1].max() - .09][:, 2])]); rel = lambda p: np.stack([(p - HC) @ LF, (p - HC) @ UP, (p - HC) @ FW], -1); back = lambda q: HC + q[..., :1] * LF + q[..., 1:2] * UP + q[..., 2:3] * FW
def flat_ears(P):
    """耳朵壓平，頭髮才會順順地蓋過去（耳朵本來就藏在頭髮裡）"""
    Q = P.copy(); q = rel(P); m = (np.abs(q[:, 0]) > .060) & (np.abs(q[:, 1] + .028) < .050) & (q[:, 2] > -.075) & (q[:, 2] < .012); lim = .0735 - .010 * np.clip((-q[:, 1] - .045) / .03, 0, 1); Q[m, 0] = np.sign(Q[m, 0]) * np.minimum(np.abs(Q[m, 0]), lim[m]); return Q
HB = flat_ears(BP); SK = bvh([(HB, bf)])
def look_down(k=1.0, more=()):
    """同一張臉，眼皮垂下來。回傳擺好姿勢的點"""
    V2, _, _ = human({**SOMEONE, E_ + 'eye-left-closure': k, E_ + 'eye-right-closure': k, **dict(more)}, 1.63); return r.pose(V=V2)

def around(o_, u, f, x):
    """帽子的座標：u 是帽子的軸，f 是前面。a 是方位（0 在前面，90 是這個人的左邊），t 是離帽頂幾度"""
    return lambda a, t: u * np.cos(t)[..., None] + (x * np.sin(a)[..., None] + f * np.cos(a)[..., None]) * np.sin(t)[..., None]
def taut(pts, o_):
    """布繃在頭上的樣子：把點包起來的那層皮，從中心往外看有多遠"""
    h = ConvexHull(pts); eq = h.equations; q = eq[:, :3] @ o_ + eq[:, 3]
    def far(d): k = d @ eq[:, :3].T; with_ = np.where(k > 1e-9, -q / np.maximum(k, 1e-9), 9.0); return with_.min(-1)
    return far
def soft(R, n, wrap=True):
    """R[方位][離帽頂]：抹平，不要看到稜"""
    for _ in range(n): R = R * .5 + (np.roll(R, 1, 0) + np.roll(R, -1, 0)) * .25; Q = R.copy(); Q[:, 1:-1] = R[:, 1:-1] * .5 + (R[:, :-2] + R[:, 2:]) * .25; Q[:, 0] = R[:, 1].mean(); R = Q
    return R

def beanie(mat, front=.002, rear=-.046, na=164, ribs=41, cuff=.056, slouch=.026, TILE=.150):
    """毛線帽：帽口反摺，羅紋，帽頂鬆鬆的。front、rear：帽口在前額和後腦的高度（以頭心為準）"""
    A = np.array([.080, front]); B = np.array([-.115, rear]); k = (A - B) / np.linalg.norm(A - B); u = UP * k[0] - FW * k[1]; f = FW * k[0] + UP * k[1]; h0 = A[1] * k[0] - A[0] * k[1]; dirs = around(HC, u, f, LF)
    q = hv[(hv - HC) @ u > h0 - .012]; n_ = (q - HC) / np.linalg.norm(q - HC, axis=1)[:, None]; far = taut(q + n_ * .0095, HC); a = np.arange(na) / na * 2 * np.pi; T_ = np.linspace(0, math.radians(118), 60); aa, tt = np.meshgrid(a, T_, indexing='ij'); R = soft(far(dirs(aa, tt)), 6)
    def surf(ai, t): return np.array([np.interp(x, T_, R[i]) for i, x in zip(ai, t)])
    # 每個方位：從帽口往上量
    te = np.zeros(na)
    for i in range(na): g = R[i] * np.cos(T_); te[i] = np.interp(-h0, -g[5:], T_[5:])
    prof_c = [(.020, -.0030), (.010, -.0026), (.002, -.0022), (-.0022, .0004), (-.0026, .0042), (.0004, .0082), (.006, .0102), (.014, .0108), (.024, .0110), (.034, .0110), (.044, .0106), (.051, .0096), (.0555, .0074), (.0570, .0046), (.0555, .0022), (.0560, .0006)]
    nb_ = 26; V_ = []; U_ = []; circ = .60; rng = np.random.default_rng(4); ph = rng.uniform(0, 6.28, 8)
    for i in range(na):
        ts = np.linspace(te[i] + math.radians(14), 0, 160); P = HC + dirs(np.full(160, a[i]), ts) * np.interp(ts, T_, R[i])[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s -= np.interp(-te[i], -ts, s); rib = math.cos(a[i] * ribs); rib = math.copysign(abs(rib) ** .7, rib); bk = .5 - .5 * math.cos(a[i]); row = []
        def at(x): return np.array([np.interp(x, s, P[:, j]) for j in range(3)])
        for x, off in prof_c: p = at(x); d_ = (p - HC) / np.linalg.norm(p - HC); m = np.clip(off / .009, 0, 1); row.append((p + d_ * (off + rib * .0012 * m + .0012 * m * math.sin(a[i] * 3 + ph[0]) ), x))
        L = s[-1]; x0 = .056
        for j in range(1, nb_ + 1):
            w = (j / nb_) ** .92; x = x0 + (L - x0) * w; t = np.interp(-x, -s, ts) if False else np.interp(x, s, ts); p = at(x); d_ = (p - HC) / np.linalg.norm(p - HC); up_ = math.exp(-(t / math.radians(44)) ** 2); full = math.sin(min(1, w / .30) * math.pi / 2)
            fold = .0036 * math.sin((x - x0) / .021 * 2 * math.pi + 1.1 * math.sin(a[i] * 2 + ph[1]) + ph[2]) * full * (1 - up_) * (.35 + .65 * bk) + .0030 * math.sin(a[i] * 5 + x * 60 + ph[3]) * full * math.sin(min(1, t / 1.0) * math.pi / 2)
            row.append((p + d_ * (.0012 + .0052 * full + rib * .0011 * min(1, t / .45) + fold) + (u * .82 - f * .57) * slouch * up_, x))
        V_.append([q for q, _ in row]); U_.append([(a[i] / (2 * np.pi) * circ / TILE, x / TILE) for _, x in row])
    V_ = np.array(V_); nv = V_.shape[1]; V_[:, -1] = V_[:, -1].mean(0); 
    for _ in range(2): Z = V_.copy(); Z[:, 17:-1] = V_[:, 17:-1] * .6 + (V_[:, 16:-2] + V_[:, 18:]) * .2; V_ = Z
    return tubes('beanie', V_, np.array(U_), mat, circ / TILE), V_[0, -1], u
def tubes(name, G_, U_, mat, per):
    """G_[方位][沿著] 的一圈布，最後一個方位接回第一個"""
    na, nv, _ = G_.shape; Fs = [(i * nv + j, i * nv + j + 1, (i + 1) % na * nv + j + 1, (i + 1) % na * nv + j) for i in range(na) for j in range(nv - 1)]; o = mesh(name, G_.reshape(-1, 3), Fs, mat, True, True); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); uvs = U_.reshape(-1, 2)[vi].copy()
    for p in o.data.polygons:
        ii = [vi[l] // nv for l in p.loop_indices]
        if max(ii) - min(ii) > na / 2:
            for l, i in zip(p.loop_indices, ii):
                if i == 0: uvs[l, 0] += per
    set_uv(o, uvs)
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if sum((p.normal.dot(p.center - Vector(to_b(HC))) for p in o.data.polygons)) < 0:
        with bm(o) as b: bmesh.ops.reverse_faces(b, faces=b.faces)
    return o
def pompom(at_, u, mat, rr=.034, n=760, seed=5):
    """毛球：一撮一撮剪齊的毛線頭，密密的，外面鬆鬆的。尖端顏色亮一點，縫裡暗一點"""
    rng = np.random.default_rng(seed); g = (1 + 5 ** .5) / 2; i = np.arange(n) + .5; ph = 2 * np.pi * i / g; ct = 1 - 2 * i / n; st_ = np.sqrt(1 - ct * ct); Dn = np.stack([np.cos(ph) * st_, ct, np.sin(ph) * st_], 1); c = at_ + u * rr * .74; Vs = []; Fs = []; Us = []; Ts = []; Ns = []; at = 0
    for d0 in Dn:
        if d0 @ u < -.80: continue
        d_ = d0 + rng.normal(0, .10, 3); d_ /= np.linalg.norm(d_); x = np.cross(d_, [.3, .9, .2]); x /= np.linalg.norm(x); y = np.cross(d_, x); L = rr * rng.uniform(.95, 1.04) * (1 - .05 * abs(d0[1])); b1 = (x * rng.normal() + y * rng.normal()) * .0011 - np.array([0, 1, 0]) * .0012; w = rng.uniform(.0021, .0029); a0 = rng.uniform(0, 6.28); t0 = rng.uniform(.90, 1.06)      # 貼圖只借同一個點的顏色：借一片的話，貼圖的凹凸會讓每一小面各亮各的，像揉皺的紙
        for l, ww, bb, tt, out in ((.74, .80, 0, .78, .5), (.93, 1.12, .6, .96, 1.1), (1.0, .70, 1.0, 1.06, 2.6)):
            for s_ in range(5): an = a0 + s_ / 5 * 6.2832; Ns.append(d_ * out + x * math.cos(an) + y * math.sin(an)); Vs.append(c + d_ * L * l + b1 * bb + (x * math.cos(an) + y * math.sin(an)) * w * ww); Us.append((.718, .567)); Ts.append(tt * t0)
        for k_ in range(2):
            for s_ in range(5): b_ = at + k_ * 5 + s_; e_ = at + k_ * 5 + (s_ + 1) % 5; Fs.append((b_, e_, e_ + 5, b_ + 5))
        Fs.append(tuple(at + 10 + s_ for s_ in range(5))); at += 15
    o = mesh('pompom', np.array(Vs), Fs, mat, True, True); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); set_uv(o, np.array(Us)[vi]); core = blob('core', c, rr * .80, 14, mat); set_uv(core, np.tile([.718, .567], (len(core.data.loops), 1))); m = len(core.data.vertices); o = join([o, core], 'pompom'); N_ = np.r_[np.array(Ns), to_w(verts(o))[len(Vs):] - c]; N_ /= np.linalg.norm(N_, axis=1)[:, None]; o.data.normals_split_custom_set_from_vertices(to_b(N_).tolist())      # 受光的方向朝外，整顆才是軟的
    return o, np.r_[np.array(Ts), np.full(m, .74)]

def locks(mat, u, f, h0, hat, low=1.424, seed=7, front=58, bangs=True, wide=1.0, wisps=()):
    """露在帽子外面的頭髮：從帽口底下出來，兩側和後面往下，髮尾塞進圍巾。front：離正前方幾度以內不放頭髮（臉露出來）。hat：帽子裡面的那一層有多寬，頭髮不會穿出去"""
    rng = np.random.default_rng(seed); dirs = around(HC, u, f, LF); O, U_, Fs, W, Dp = [], [], [], [], []
    skull = lambda d_: (lambda h: np.array(h[0]) if h[0] is not None else HC + d_ * .09)(SK.ray_cast(Vector(HC + d_ * .30), Vector(-d_), .30))
    def one(az, hs, lift, w, end, thick=.28, n=9, kk=3, sway=0.0, bow=0.0, deep=0.0, tip=.12, fr=0.0):
        a = np.array(math.radians(az)); t0 = math.radians(74); ts = np.linspace(t0, math.radians(150), 60); D_ = dirs(np.full(60, a), ts); P = np.array([skull(d_) for d_ in D_]); hh = (P - HC) @ u; k = max(0, int(np.argmax(hh < hs)) - 1); path = [P[k] + D_[k] * lift * .55]; p = path[0]; v = np.array([0, -1., 0])
        for _ in range(60):
            q, nn, _, dd = SK.find_nearest(Vector(p), .2); q = np.array(q); nn = np.array(nn); s = (p - q) @ nn; g = min(1, len(path) / 5); want = lift * (.55 + .45 * g) + bow * math.sin(min(1, len(path) / 9) * math.pi) ; v = v * .60 + np.array([sway, -1, fr]) * .40; v += nn * np.clip((want - s) / .010, -1.2, 1.2) * .55; v /= np.linalg.norm(v); p = p + v * .0085; 
            if (p - q) @ nn < .004: p = p + nn * (.004 - (p - q) @ nn)
            path.append(p)
            if p[1] < end: break
        path = np.array(path); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; s = np.linspace(0, 1, n); P = np.stack([np.interp(s * l[-1], l, path[:, i]) for i in range(3)], 1); P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25; T, _, _ = frames(P); N = P - (HC + [0, -.03, 0]); N[:, 1] = 0; N /= np.linalg.norm(N, axis=1)[:, None]; N -= T * (N * T).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N); ww = w * np.interp(s, [0, .15, .6, .88, 1], [.8, 1, 1, .72, tip]); at = sum(map(len, O)); u0 = rng.random()
        for i in range(n): x = np.linspace(-1, 1, kk); O.append(P[i] + B[i] * (x[:, None] * ww[i]) + N[i] * ((1 - x[:, None] ** 2) * ww[i] * thick)); U_.append(np.stack([u0 + x * ww[i] / .100, np.full(kk, s[i] * l[-1] / .14 + u0 * 3)], 1)); Dp.extend([deep] * kk)
        for i in range(n - 1):
            for j in range(kk - 1): b_ = at + i * kk + j; Fs.append((b_, b_ + 1, b_ + kk + 1, b_ + kk))
    az_ = lambda i, n: front + (360 - 2 * front) * i / (n - 1); K_ = lambda n: max(8, round(n * min(1, (360 - 2 * front) / 244)))      # 範圍小，就少放幾束，一樣密
    for i in range(K_(34)): one(az_(i, K_(34)), h0 + .020, .0050, .0135 * wide, low - .020, .10, tip=1.3, deep=1.0)                         # 貼著頭的一層，髮尾不收
    for i in range(K_(44)): one(az_(i, K_(44)) + rng.uniform(-2, 2), h0 + .018, .0085, .0110, low + rng.uniform(-.012, .002), bow=.0015)
    for i in range(K_(46)): one(az_(i, K_(46)) + rng.uniform(-3, 3), h0 + .016, .0115 + rng.uniform(0, .002), rng.uniform(.0050, .0085), low + rng.uniform(-.010, .010), .34, bow=.003, sway=rng.uniform(-.12, .12))
    for az, w, end, fr in wisps: one(az, h0 + .014, .0046, w, end, .34, n=12, bow=.003, fr=fr, tip=.05)                      # 耳朵前面散下來的碎髮
    for i in range(K_(26)): one(rng.uniform(front + 4, 356 - front), h0 + .014, .0140 + rng.uniform(0, .003), rng.uniform(.0022, .0040), low + rng.uniform(-.004, .018), .45, bow=.004, sway=rng.uniform(-.2, .2))
    if bangs:                                                                 # 帽口底下露一點點瀏海，全部往同一邊撥，另一邊的眼睛整個看得見。（離正前方幾度、多寬、垂多長、往旁邊多少）
        for az, w, d, sw in ((-9, .0024, .003, .95), (-3, .0034, .007, .95), (3, .0042, .010, .95), (9, .0046, .014, .92), (15, .0046, .018, .88), (21, .0042, .021, .80), (27, .0036, .026, .66), (33, .0028, .032, .50), (-40, .0026, .016, -.55), (-46, .0022, .028, -.35)): one(az + rng.uniform(-1, 1), h0 + .014, .0050 + rng.uniform(0, .003), w, HC[1] + rel(np.array([HC - UP * d + FW * .08]))[0, 1] - .021, .35, n=8, sway=sw, tip=.06)
    V_ = np.concatenate(O); UU = np.concatenate(U_); o = mesh('hair', V_, Fs, mat, True, True); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); set_uv(o, UU[vi]); set_attr(o, 'deep', np.array(Dp, float)); return o

PATCH = None
def face(mat, k=.80, ears=False, uv0=(.845, .964), size=.026):
    """帽子和圍巾中間露出來的臉：低頭看路，眼皮垂著。顏色記在頂點上（鼻子和臉頰凍得有點紅），貼圖借用手的皮膚"""
    P2 = look_down(k); rl = rel(P2); fc = [f for f in bf if all(P2[i][1] > 1.385 and abs(P2[i][0]) < .13 and (rl[i][2] > -.004 and rl[i][1] < .040 or ears and rl[i][2] > -.095 and rl[i][1] < .075) for i in f)]; o = mesh('face', P2, fc, mat, True, True); clean(o); v = to_w(verts(o)); q = rel(v); x, y, z = q[:, 0], q[:, 1], q[:, 2]; g = lambda cx, cy, s, e=1.0: np.exp(-(((np.abs(x) - cx) / (s * e)) ** 2 + ((y - cy) / s) ** 2))
    base = np.array([.98, .92, .88]); C = np.tile(base, (len(v), 1)); red = np.clip(.55 * g(0, -.062, .012) + .50 * g(.047, -.050, .012, 1.15), 0, 1); C = C * (1 - red[:, None] * np.array([-.06, .15, .15])); lid = g(.031, -.020, .0085, 1.7); cold = np.clip((np.abs(x) - .066) / .012, 0, 1) * (z < .02); C = C * (1 - cold[:, None] * np.array([-.03, .13, .12])); C = C * (1 - lid[:, None] * np.array([.10, .20, .20])); set_attr(o, 'tint', np.clip(C * .70, 0, 1)); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); set_uv(o, np.stack([uv0[0] + x[vi] / .17 * size, 1 - (uv0[1] - y[vi] / .17 * size)], 1)); return o, P2
def lashes(P2, mat, uv0=(.845, .964), keep=.42):
    """眼皮邊緣的睫毛：一條細細的深色。原本的太長，像畫了一條粗線，只留靠眼皮的 keep 那一截"""
    q = [f for f, g in zip(F, G) if g.startswith('helper-') and 'eyelashes' in g]; o = mesh('lash', P2, q, mat, True, True); clean(o); v = to_w(verts(o)); T = bvh([(P2, bf)]); d = np.array([T.find_nearest(Vector(p))[3] for p in v]); R = v[d < .0012]; near = R[np.argmin(((v[:, None] - R[None]) ** 2).sum(-1), 1)]; print('睫毛 %d 點，貼著眼皮 %d，最長 %.1f mm' % (len(v), len(R), 1000 * np.linalg.norm(v - near, axis=1).max())); set_verts(o, to_b(near + (v - near) * keep)); n = len(v); set_attr(o, 'tint', np.tile(np.array([.22, .155, .13]), (n, 1))); vi = np.empty(len(o.data.loops), 'i4'); set_uv(o, np.tile([uv0[0], 1 - uv0[1]], (len(vi), 1))); return o
def dye(o, col, k=1.0): n = len(o.data.vertices); set_attr(o, 'tint', np.tile(np.array([int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)]) * .5 * k, (n, 1)))

def ringpart(name, prof, u, f, mat, base, na=96, TILE=.10, wave=None, closed=False):
    """繞著帽子的軸轉一圈的形狀，貼著頭的橫切面：prof 是 [離頭多遠, 高度, 往外的比例]。base(a) 是帽口那一圈離軸多遠"""
    a = np.arange(na) / na * 2 * np.pi; Rb = base(a); G_ = np.zeros((na, len(prof), 3)); U_ = np.zeros((na, len(prof), 2)); l = np.r_[0, np.cumsum([math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(prof, prof[1:])])]; per = 2 * np.pi * Rb.mean()
    for j, (o_, h, sc) in enumerate(prof): d_ = LF[None] * np.sin(a)[:, None] + f[None] * np.cos(a)[:, None]; w = 0 if wave is None else wave(a, o_, h); G_[:, j] = HC + d_ * (Rb * sc + o_)[:, None] + u[None] * (h + w)[:, None] if np.ndim(w) else HC + d_ * (Rb * sc + o_)[:, None] + u[None] * h; U_[:, j] = np.stack([a / (2 * np.pi) * per / TILE, np.full(na, l[j] / TILE)], 1)
    return tubes(name, G_, U_, mat, per / TILE)
def girth(u, f, h, gap=.006):
    """帽口那一圈：頭在這個高度有多寬"""
    q = hv[np.abs((hv - HC) @ u - h) < .012]; pts = np.stack([(q - HC) @ LF, (q - HC) @ f], 1); hu = ConvexHull(pts); eq = hu.equations
    def base(a): d_ = np.stack([np.sin(a), np.cos(a)], 1); k = d_ @ eq[:, :2].T; R = np.where(k > 1e-9, -eq[:, 2] / np.maximum(k, 1e-9), 9).min(1) + gap; [R := R * .5 + (np.roll(R, 1) + np.roll(R, -1)) * .25 for _ in range(10)]; return R
    return base
def bucket(mat, u, f, h0, brim=.056, drop=33, H=.098):
    """漁夫帽：帽身微微往內收，帽頂平的，帽簷往下斜，車了一圈一圈的線"""
    b = girth(u, f, h0 + .012, .0085); s = lambda x: math.sin(math.radians(x)); c = lambda x: math.cos(math.radians(x)); P1 = []
    # 帽身：裡面 → 外面 → 帽頂
    P1 = [(-.0030, h0 + .020, 1), (-.0026, h0 + .006, 1), (-.0010, h0 - .0005, 1), (.0012, h0 + .0010, 1), (.0016, h0 + .010, 1), (.0012, h0 + .030, .995), (.0004, h0 + .052, .985), (-.0010, h0 + .070, .970), (-.0030, h0 + .083, .945), (-.0052, h0 + .0885, .925), (-.0064, h0 + .0915, .915), (-.0090, h0 + .0925, .895), (-.0120, h0 + .0935, .82), (-.0140, h0 + .0962, .62), (-.0140, h0 + .0982, .38), (-.0140, h0 + .0988, .155)]
    crown = ringpart('crown', P1, u, f, mat, b, 96, wave=lambda a, o_, h: .0022 * np.sin(a * 2 + 1) * np.clip((h - h0 - .06) / .04, 0, 1) - .0045 * np.cos(a) * np.clip((h - h0 - .06) / .04, 0, 1)); V_ = to_w(verts(crown)).reshape(96, len(P1), 3); 
    k = len(P1) - 1; cen = V_[:, k].mean(0) + u * .0002; v2 = np.vstack([to_w(verts(crown)), cen]); 
    lid = mesh('lid', np.vstack([V_[:, k], cen]), [(i, (i + 1) % 96, 96) for i in range(96)], mat, True, True); lv = to_w(verts(lid)); set_uv(lid, np.stack([(lv - HC) @ LF, (lv - HC) @ f], 1)[[l.vertex_index for l in lid.data.loops]] / .10)
    with bm(lid) as q: bmesh.ops.recalc_face_normals(q, faces=q.faces)
    if lid.data.polygons[0].normal.dot(Vector(to_b(u))) < 0:
        with bm(lid) as q: bmesh.ops.reverse_faces(q, faces=q.faces)
    n = 15; B1 = [(.0008 + brim * x * c(drop), h0 + .0040 - brim * (x * s(drop) + .10 * x * x) + (.0011 if j % 2 else 0) * (0 < j < n - 1), 1) for j, x in enumerate(np.linspace(0, 1, n))]; end = B1[-1]; B2 = [(end[0] + .0012, end[1] - .0012, 1), (end[0] + .0004, end[1] - .0028, 1)] + [(o_ - .0012, h - .0032, 1) for o_, h, _ in B1[::-3]]; wv = lambda a, o_, h: (.0052 * np.sin(a * 2 + .6) + .0034 * np.sin(a * 3 + 2.0) + .0050 * np.cos(a)) * np.clip(o_ / brim, 0, 1) ** 1.5
    br = ringpart('brim', B1 + B2, u, f, mat, b, 128, wave=wv); band = ringpart('band', [(.0016, h0 + .0045, 1), (.0034, h0 + .0050, 1), (.0036, h0 + .0180, 1), (.0012, h0 + .0190, 1)], u, f, mat, b, 96); return [crown, lid, br, band]
def helmet(paint, rubber_, u, f, col='#e9dfc8'):
    """復古的四分之三安全帽：圓圓的殼，一圈膠條，前面一片短帽舌"""
    na, nv = 112, 34; dirs = around(HC, u, f, LF); q = hv; n_ = (q - HC) / np.linalg.norm(q - HC, axis=1)[:, None]; far = taut(q[(q - HC) @ UP > -.07] + n_[(q - HC) @ UP > -.07] * .024, HC); a = np.arange(na) / na * 2 * np.pi; T_ = np.linspace(0, math.radians(150), 60); aa, tt = np.meshgrid(a, T_, indexing='ij'); R = soft(far(dirs(aa, tt)), 14)
    deg = np.abs((np.degrees(a) + 180) % 360 - 180); sm = lambda x: x * x * (3 - 2 * x); hh = .016 - .092 * sm(np.clip((deg - 48) / 30, 0, 1)) - .004 * np.clip((deg - 90) / 90, 0, 1); te = np.zeros(na)
    for i in range(na): g = R[i] * np.cos(T_); te[i] = np.interp(-hh[i], -g[4:], T_[4:])
    for _ in range(2): te = te * .5 + (np.roll(te, 1) + np.roll(te, -1)) * .25
    G_ = np.zeros((na, nv, 3)); U_ = np.zeros((na, nv, 2)); E = []
    for i in range(na):
        ts = np.r_[te[i] * np.linspace(1, 0, nv - 2) ** 1.0]; d_ = dirs(np.full(nv - 2, a[i]), ts); r_ = np.interp(ts, T_, R[i]); P = HC + d_ * r_[:, None]; G_[i, 2:] = P; G_[i, 1] = P[0] - d_[0] * .006; G_[i, 0] = P[0] - d_[0] * .016 + (P[1] - P[0]) * .6; U_[i] = np.stack([np.full(nv, a[i] / 6.2832 * 3), np.linspace(0, 1.6, nv)], 1); E.append(P[0] - d_[0] * .002)
    sh = tubes('shell', G_, U_, paint, 3); v = to_w(verts(sh)); rl = (v - HC) @ LF; w = np.abs(rl); up_ = (v - HC) @ u; bandm = ((w > .012) & (w < .024)); n = len(v); c0, c1 = [np.array([int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)]) * .5 for x in (col, '#8a3b2e')]; set_attr(sh, 'tint', np.where((bandm & (up_ > .02))[:, None], c1, c0)); inner = np.zeros(n, bool); inner.reshape(na, nv)[:, :2] = True; ti = attr(sh, 'tint', 3)[:, :3]; ti[inner] = .06; set_attr(sh, 'tint', ti)
    trim = tube('trim', np.array(E), .0042, 8, rubber_, closed=True); set_uv(trim, np.zeros((len(trim.data.loops), 2))); dye(trim, '#3a2a22')
    # 帽舌
    nu, nw = 25, 6; Pk = np.zeros((nw, nu, 3)); 
    for j in range(nu):
        x = -1 + 2 * j / (nu - 1); az = math.radians(44 * x); t = np.interp(-.026, -(np.array([np.interp(tq, T_, R[int(round(az / (2 * np.pi) * na)) % na]) for tq in T_]) * np.cos(T_))[4:], T_[4:]); d_ = dirs(np.array([az]), np.array([t]))[0]; r_ = np.interp(t, T_, R[int(round(az / (2 * np.pi) * na)) % na]); p0 = HC + d_ * (r_ + .0010); out_ = f * .955 - u * .295 + LF * math.sin(az) * .42; out_ /= np.linalg.norm(out_)
        for k in range(nw): y = k / (nw - 1); Pk[k, j] = p0 + out_ * (.050 * y * (1 - .55 * abs(x) ** 3)) + u * (.0055 * math.sin(y * math.pi * .55))
    pk = slabgrid('peak', Pk, .0028, paint, 1.0); set_uv(pk, np.zeros((len(pk.data.loops), 2))); dye(pk, '#8a3b2e'); btn = [blob('btn', HC + dirs(np.array([math.radians(s_)]), np.array([math.radians(66)]))[0] * (np.interp(math.radians(66), T_, R[int(round(math.radians(s_) / (2 * np.pi) * na)) % na]) + .0008), .0050, 12, paint) for s_ in (-34, 0, 34)]
    for b_ in btn: set_uv(b_, np.zeros((len(b_.data.loops), 2))); dye(b_, '#b9b4a8')
    return [sh, trim, pk] + btn

def tied(mat, tie, seed=9):
    """頭髮往後梳，紮一個低低的包頭；臉旁邊留兩撮，脖子後面有幾根碎髮。回傳 頭髮、大腸圈、眉毛"""
    rng = np.random.default_rng(seed); SR = bvh([(BP, bf)]); O, U_, Fs, Dp = [], [], [], []; D3 = lambda a, up_: (lambda v: v / np.linalg.norm(v))(LF * math.sin(a) + FW * math.cos(a) + UP * up_)
    line = lambda az: np.interp(abs(az), [0, 25, 45, 62, 74, 84, 100, 120, 150, 180], [.70, .68, .56, .34, .02, -.16, -.50, -.62, -.78, -.82])      # 髮際線：從頭心看出去往上多少
    skull = lambda d_: (lambda h: np.array(h[0]) if h[0] is not None else HC + d_ * .09)(SR.ray_cast(Vector(HC + d_ * .30), Vector(-d_), .30)); T0 = D3(math.pi, -.50); knot = skull(T0) + T0 * .012
    def lay(path, w, thick, n, kk, deep, tip, root=.7):
        path = np.array(path); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; s = np.linspace(0, 1, n); P = np.stack([np.interp(s * l[-1], l, path[:, i]) for i in range(3)], 1); P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25; T, _, _ = frames(P); N = P - HC; N -= T * (N * T).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N); ww = w * np.interp(s, [0, .10, .55, .85, 1], [root, 1, 1, .72, tip]); at = sum(map(len, O)); u0 = rng.random()
        for i in range(n): x = np.linspace(-1, 1, kk); O.append(P[i] + B[i] * (x[:, None] * ww[i]) + N[i] * ((1 - x[:, None] ** 2) * ww[i] * thick)); U_.append(np.stack([u0 + x * ww[i] / .100, np.full(kk, s[i] * l[-1] / .14 + u0 * 3)], 1)); Dp.extend([deep] * kk)
        for i in range(n - 1):
            for j in range(kk - 1): b_ = at + i * kk + j; Fs.append((b_, b_ + 1, b_ + kk + 1, b_ + kk))
    def sweep(az, lift, w, thick, deep=0.0, n=14, kk=3, j=.0, tip=.45):
        d0 = D3(math.radians(az), line(az) + j); om = math.acos(np.clip(d0 @ T0, -1, 1)); path = []
        for s in np.linspace(0, 1, 40):
            d_ = (d0 * math.sin((1 - s) * om) + T0 * math.sin(s * om)) / math.sin(om); side = math.exp(-((abs(az) - 80) / 26) ** 2); d_ = d_ + UP * .22 * side * math.sin(s * math.pi); d_ /= np.linalg.norm(d_); path.append(skull(d_) + d_ * lift * (.25 + .75 * min(1, s / .22)))
        lay(path, w, thick, n, kk, deep, tip)
    for i in range(48): sweep(-180 + i * 7.5 + .1, .0045, .0170, .10, 1.0, tip=.6)
    for i in range(64): sweep(-180 + i * 5.625 + rng.uniform(-2, 2), .0080 + rng.uniform(0, .0015), rng.uniform(.0085, .0115), .26, j=rng.uniform(-.02, .02))
    for i in range(54): sweep(rng.uniform(-175, 175), .0105 + rng.uniform(0, .0025), rng.uniform(.0030, .0060), .40, j=rng.uniform(-.03, .05))
    # 包頭：一股一股繞起來
    ax = T0; ex = LF; ey = np.cross(ax, ex); ey /= np.linalg.norm(ey); c = knot + ax * .020
    for k_ in range(16):
        ph = k_ / 16 * 6.2832; r0 = .0205 + .0035 * math.sin(k_ * 2.3); path = [c + (ex * math.cos(ph + t * 4.4) + ey * math.sin(ph + t * 4.4)) * r0 * (1 - .55 * t) * (1 + .12 * math.sin(t * 9 + k_)) + ax * (-.010 + .030 * math.sin(t * 1.75)) for t in np.linspace(0, 1, 24)]; lay(path, .0098, .48, 12, 5, .15, .35, root=.6)
    core = blob('bun', c - ax * .002, (.0225, .0215, .0190), 16, mat)
    # 臉旁邊的兩撮（八字瀏海），不遮眼睛
    for sgn, k_ in ((1, 9), (-1, 9)):
        for i in range(k_):
            az = sgn * (30 + i * 3.4); d0 = D3(math.radians(az * .55), .74); path = [skull(d0) + d0 * .006]; p = path[0]; v = LF * sgn * .75 + FW * .20 - UP * .2
            for q_ in range(26):
                q, nn, _, _ = SR.find_nearest(Vector(p), .2); q = np.array(q); nn = np.array(nn); g = q_ / 25; v = v * .72 + (np.array([sgn * .55 * (1 - g) ** 1.5 - sgn * .10 * g, -1, .10 - .25 * g])) * .28; v += nn * np.clip((.0075 + .006 * math.sin(g * 3.1) - (p - q) @ nn) / .010, -1, 1) * .5; v /= np.linalg.norm(v); p = p + v * .0062; path.append(p)
                if rel(p)[1] < -.062 - .003 * i: break
            lay(path, .0042 + .0018 * math.sin(i), .4, 10, 3, 0, .10, root=.5)
    for i in range(12):                                                        # 後頸的碎髮
        az = 180 + rng.uniform(-42, 42); d0 = D3(math.radians(az), -.80); p = skull(d0) + d0 * .004; path = [p]; v = np.array([rng.uniform(-.3, .3), -1, -.25])
        for _ in range(7): q, nn, _, _ = SR.find_nearest(Vector(p), .2); p = p + v / np.linalg.norm(v) * .005; p = p + np.array(nn) * max(0, .003 - (p - np.array(q)) @ np.array(nn)); path.append(p)
        lay(path, .0013, .4, 6, 3, 0, .1)
    V_ = np.concatenate(O); UU = np.concatenate(U_); o = mesh('hair', V_, Fs, mat, True, True); vi = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', vi); set_uv(o, UU[vi]); set_attr(o, 'deep', np.array(Dp, float)); set_uv(core, np.zeros((len(core.data.loops), 2))); set_attr(core, 'deep', np.full(len(core.data.vertices), .8)); o = join([o, core], 'hair')
    # 大腸圈
    n = 72; a = np.arange(n) / n * 6.2832; c2 = knot + ax * .006; P = c2 + (ex[None] * np.cos(a)[:, None] + ey[None] * np.sin(a)[:, None]) * (.0225 + .0022 * np.sin(a * 13))[:, None] + ax[None] * (.0034 * np.sin(a * 13 + 1.3))[:, None]; sc = tube('scrunchie', P, .0085 + .0018 * np.sin(a * 13 + .6), 10, tie, closed=True); set_uv(sc, np.stack(np.meshgrid(np.linspace(0, 2, 10), np.linspace(0, 3, n)), -1).reshape(-1, 2)[np.array([l.vertex_index for l in sc.data.loops])]) 
    # 眉毛
    O2, F2 = [], []
    for sgn in (1, -1):
        for i in range(22):
            t = i / 21; x = .013 + .036 * t; y = .0104 + .0030 * math.sin(t * 2.8) - .0052 * t * t; p0 = HC + LF * sgn * x + UP * y + FW * .2; h = SR.ray_cast(Vector(p0), Vector(-FW), .4); p = np.array(h[0]) + np.array(h[1]) * .0010; d_ = LF * sgn * (.45 + .7 * t) + UP * (.75 - 1.25 * t); d_ /= np.linalg.norm(d_); s_ = np.cross(np.array(h[1]), d_); L = .0062 * (1 - .35 * t); w = .0009; b_ = len(O2); O2 += [p - d_ * L * .5 - s_ * w, p - d_ * L * .5 + s_ * w, p + d_ * L * .5 + s_ * w * .3, p + d_ * L * .5 - s_ * w * .3]; F2.append((b_, b_ + 1, b_ + 2, b_ + 3))
    br = mesh('brow', np.array(O2), F2, mat, True, True); set_uv(br, np.zeros((len(br.data.loops), 2))); return o, sc, br
