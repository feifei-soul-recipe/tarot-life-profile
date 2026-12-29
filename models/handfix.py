"""只補撐傘的人的模型：python handfix.py 原本的man.json 原本的man_a.webp 新的man.json 手的貼圖.npz
一、垂著的那隻手重擺成放鬆的樣子（handpose.py），整隻手臂往外開兩度，走路時手才不會插進大衣
二、袖口的內裡從外面那一層戳出來：往手腕的方向收一點
三、順便把這隻手每一個貼圖點的位置、方向算好存起來，給 coatfix.py 重畫皮膚用"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from handpose import *
import pack, zlib, base64, json
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
OPEN = 2.0
raw_ = lambda j: zlib.decompress(base64.b64decode(j['b']), -15); size = lambda g: g['n'] * (19 + (4 if g.get('L') else 0)) + (g['ni'] + g.get('nj', 0)) * (2 if g['w'] == 2 else 3)
def unpack(j):
    """pack.py 的反過來：回傳每一組的整數"""
    b = np.frombuffer(raw_(j), 'u1'); at = 0; out = []
    def take(n, w=2):
        nonlocal at
        v = sum(b[at + n * k:at + n * (k + 1)].astype('i8') << (8 * k) for k in range(w)); at += n * w; return v
    uz = lambda v: (v >> 1) ^ -(v & 1); cum = lambda n: np.cumsum(uz(take(n))) & 65535
    for g in j['g']:
        n, w = g['n'], 2 if g['w'] == 2 else 3; d = dict(P=np.stack([cum(n) for _ in range(3)], 1), N=np.stack([cum(n) for _ in range(2)], 1), U=np.stack([cum(n) for _ in range(2)], 1), C=np.stack([np.cumsum(take(n, 1)) & 255 for _ in range(4)], 1), S=np.cumsum(take(n, 1)) & 255)
        if g.get('L'): d['L'] = np.stack([cum(n) for _ in range(2)], 1)
        v = take(g['ni'], w).tolist(); I = []; h = 0
        for x in v: i = h - x; I.append(i); h = max(h, i + 1)
        d['I'] = np.array(I).reshape(-1, 3)
        if g.get('nj'): m = g['nj'] // 3; a = np.cumsum(take(m, w)); c = a + uz(take(m, w)); d['J'] = np.stack([a, c, c + uz(take(m, w))], 1)
        out.append(d)
    assert at == len(b); return out
def repack(g, d):
    """整數換回還沒壓的格式，再交給 pack.py"""
    b, at, h = [], 0, {k: v for k, v in g.items() if k not in ('pb', 'ni', 'nj', 'L')}
    def put(k, a, t): nonlocal at; s = a.astype(t).tobytes(); h[k] = [at, a.size]; s += b'\0' * (-len(s) % 4); b.append(s); at += len(s)
    f = lambda a, m: np.round(a / m * 65535); wi = '<u2' if g['w'] == 2 else '<u4'; put('P', np.stack([f(d['P'][:, i], (1 << g['pb'][i]) - 1) for i in range(3)], 1), '<u2'); put('N', np.round((d['N'] - 511) / 511 * 32767), '<i2'); put('U', f(d['U'], 8191), '<u2'); put('C', d['C'], 'u1'); put('S', d['S'], 'u1')
    if 'L' in d: put('L', d['L'] << 4, '<u2')
    put('I', d['I'], wi)
    if 'J' in d: put('J', d['J'], wi)
    h['n'] = len(d['P']); return pack.pack(dict(g=[h], b=base64.b64encode(b''.join(b)).decode()))
def octd(n): v = (n - 511) / 511.; z = 1 - np.abs(v).sum(1); t = np.clip(-z, 0, 1)[:, None]; v = v - np.where(v >= 0, 1, -1) * t; r = np.c_[v, z]; return r / np.linalg.norm(r, axis=1, keepdims=True)
def octe(v): v = v / np.abs(v).sum(1, keepdims=True); a = v[:, :2].copy(); s = np.where(a >= 0, 1., -1.); a = np.where(v[:, 2:] < 0, (1 - np.abs(a[:, ::-1])) * s, a); return np.round(a * 511).astype(int) + 511
def blocks(P, I): _, q = np.unique(np.round(P * 7000).astype(int), axis=0, return_inverse=True); q = q.reshape(-1)[I]; m = q.max() + 1; return connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(m, m)), False)[1][q[:, 0]]
if __name__ == '__main__':
    old = json.load(open(sys.argv[1])); D_ = unpack(old); g, d = old['g'][0], D_[0]; assert g['name'] == 'man'
    t = [repack(a, b) for a, b in zip(old['g'], D_)]; assert b''.join(raw_(x) for x in t) == raw_(old), '拆開再裝回去要一模一樣'; print('拆裝一致')
    sz, lo, mx = np.array(g['sz']), np.array(g['lo']), np.array([(1 << b) - 1 for b in g['pb']]); P = d['P'] / mx * sz + lo; I = d['I']; cb = blocks(P, I); T = P[I]
    hid = [c for c in np.unique(cb) if T[cb == c][:, :, 0].min() > .12 and T[cb == c][:, :, 1].max() < .88 and (cb == c).sum() > 900]; assert len(hid) == 1, hid; HT = cb == hid[0]; hv = np.unique(I[HT]); print('手的三角形', HT.sum(), '點', len(hv))
    # ---- 一、重擺
    V, F, G, r = pose_all(); names = r.names; A0 = np.stack([r.mats()[n] for n in names]); B0 = r.pose(); hw = r.W[:, [k for k, n in enumerate(names) if n.startswith(('wrist', 'metacarpal', 'finger', 'lowerarm')) and n.endswith('.L')]].sum(1); hf = [tuple(f) for f, k in zip(F, G) if k == 'body' and all(hw[i] > .3 for i in f)]; tf = np.array([t for f in hf for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2]]); tree = BVHTree.FromPolygons([tuple(v) for v in B0.tolist()], [tuple(int(i) for i in t) for t in tf], all_triangles=True)
    best, _ = relax(r); A1 = np.stack([r.mats()[n] for n in names]); W = np.zeros((len(hv), len(names))); far = []
    for k, p in enumerate(P[hv]):
        q, _, t_, dist = tree.find_nearest(Vector(p.tolist())); a, b, c = B0[tf[t_]]; w = np.linalg.lstsq(np.stack([b - a, c - a], 1), np.array(q) - a, rcond=None)[0]; W[k] = r.W[tf[t_][0]] * (1 - w.sum()) + r.W[tf[t_][1]] * w[0] + r.W[tf[t_][2]] * w[1]; far.append(dist)
    W /= W.sum(1, keepdims=True); M0, M1 = np.einsum('vb,bij->vij', W, A0), np.einsum('vb,bij->vij', W, A1); X = M1 @ np.linalg.inv(M0); Pn = np.einsum('vij,vj->vi', X, np.c_[P[hv], np.ones(len(hv))])[:, :3]; Nn = np.einsum('vji,vj->vi', np.linalg.inv(X[:, :3, :3]), octd(d['N'][hv])); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); print('離底稿最遠 %.2f mm' % (max(far) * 1000), '搬動最多 %.1f mm' % (np.linalg.norm(Pn - P[hv], axis=1).max() * 1000)); wr = P[hv][:, 1] > .845; print('手腕那一圈動了 %.3f mm' % (np.linalg.norm(Pn - P[hv], axis=1)[wr].max() * 1000))
    d['N'] = d['N'].copy(); d['N'][hv] = octe(Nn); P2 = P.copy(); P2[hv] = Pn; lx = d['L'][:, 0] / 4095.
    def open_(p, w, n=None): t = np.radians(OPEN) * w; c, s_ = np.cos(t), np.sin(t); x, y = p[..., 0] - .150, p[..., 1] - 1.330; q = np.stack([.150 + x * c - y * s_, 1.330 + x * s_ + y * c, p[..., 2]], -1); return q if n is None else (q, np.stack([n[..., 0] * c - n[..., 1] * s_, n[..., 0] * s_ + n[..., 1] * c, n[..., 2]], -1))
    P2, n2 = open_(P2, lx, octd(d['N'])); k = lx > 0; d['N'][k] = octe(n2[k]); print('手臂往外 %.1f 度，手移了 %.1f mm' % (OPEN, np.linalg.norm(P2[hv] - Pn, axis=1).mean() * 1000))
    def plate(f, s_, dor):
        """指甲朝哪邊：指尖那一節最平的一面（底稿的指甲是刻出來的），離彎曲的反方向太遠就不採用"""
        k = names.index('finger%d-3.%s' % (f, s_)); b = r.B[names[k]]; d3 = unit(b['tail'] - b['head']); L_ = np.linalg.norm(b['tail'] - b['head']); fs = [q for q, g_ in zip(F, G) if g_ == 'body' and all(r.W[i, k] > .5 for i in q)]; C = np.array([V[list(q)].mean(0) for q in fs]); N = np.array([np.cross(V[q[2]] - V[q[0]], V[q[3]] - V[q[1]]) / 2 for q in fs]); A = np.linalg.norm(N, axis=1); N /= A[:, None]; t_ = (C - b['head']) @ d3 / L_; m = (t_ > .35) & (t_ < 1.05) & (N @ dor > .7)
        w = max(((N @ n > math.cos(math.radians(14))) & m for n in N[m]), key=lambda w: A[w].sum()); n = (N[w] * A[w, None]).sum(0); n = unit(n - d3 * (n @ d3)); print(s_, f, '指甲 %.0f mm2，跟彎曲的反方向差 %.0f 度' % (A[w].sum() * 1e6, math.degrees(math.acos(min(1, n @ dor))))); return n
    def info(s_, B, blk, Min):
        """這隻手每個貼圖點要畫皮膚需要的東西：擺好的位置和方向、伸直時的位置、每一根手指的關節"""
        v = np.unique(I[blk]); q = np.einsum('vij,vj->vi', np.linalg.inv(Min), np.c_[B, np.ones(len(v))])[:, :3]; J_ = r.B; fg = []
        W_ = J_['wrist.' + s_]['head']; k = 1 if s_ == 'R' else -1; pn = unit(np.cross(J_['finger2-1.' + s_]['head'] - W_, J_['finger5-1.' + s_]['head'] - W_) * k)
        for f in (1, 2, 3, 4, 5):
            H_ = [J_['finger%d-%d.%s' % (f, i, s_)] for i in (1, 2, 3)]; d1, d3 = unit(H_[0]['tail'] - H_[0]['head']), unit(H_[2]['tail'] - H_[2]['head']); inner = d3 - d1 * (d3 @ d1); dor = -unit(inner - d3 * (inner @ d3)); dor = plate(f, s_, dor); fg.append(np.stack([H_[0]['head'], H_[1]['head'], H_[2]['head'], H_[2]['tail'], dor]))
        ix = np.searchsorted(v, I[blk]); return dict(tri=P2[I[blk]], nor=octd(d['N'])[I[blk]], uv=d['U'][I[blk]] / 8191 * np.array(g['us']) + np.array(g['ulo']), rest=q[ix], fing=np.array(fg), pn=pn)
    def skinned(v, B, side):
        hw = r.W[:, [k for k, n in enumerate(names) if n.startswith(('wrist', 'metacarpal', 'finger', 'lowerarm')) and n.endswith('.' + side)]].sum(1); hf = [tuple(f) for f, k in zip(F, G) if k == 'body' and all(hw[i] > .3 for i in f)]; tf = np.array([t for f in hf for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2]]); tr = BVHTree.FromPolygons([tuple(q) for q in B0.tolist()], [tuple(int(i) for i in t) for t in tf], all_triangles=True); W = np.zeros((len(v), len(names)))
        for k, p in enumerate(B): q, _, t_, _ = tr.find_nearest(Vector(p.tolist())); a, b, c = B0[tf[t_]]; w = np.linalg.lstsq(np.stack([b - a, c - a], 1), np.array(q) - a, rcond=None)[0]; W[k] = r.W[tf[t_][0]] * (1 - w.sum()) + r.W[tf[t_][1]] * w[0] + r.W[tf[t_][2]] * w[1]
        return np.einsum('vb,bij->vij', W / W.sum(1, keepdims=True), A0)
    RT = [c for c in np.unique(cb) if T[cb == c][:, :, 1].min() > 1.10 and T[cb == c][:, :, 0].max() < -.05 and T[cb == c][:, :, 2].min() > .15 and (cb == c).sum() > 900]; assert len(RT) == 1, RT; RB = cb == RT[0]; rv = np.unique(I[RB]); hl = info('L', P[hv], HT, M0); hr = info('R', P[rv], RB, skinned(rv, P[rv], 'R'))
    # ---- 二、袖口的內裡：面朝手腕的那一層，跟外層分開的點往裡收。邊上（兩層共用的點）不動
    al = np.asarray(Image.open(sys.argv[2]).convert('RGBA'))[:, :, 3] / 255.; UV = d['U'] / 8191 * np.array(g['us']) + np.array(g['ulo']); cd = np.load(D + 'c7.npz', allow_pickle=True); from scipy.spatial import cKDTree; dd, ii = cKDTree(cd['P'].astype(float)).query(P); av = np.where(dd < .012, cd['arm'][ii], 0.); print('袖子的值', round(float(cd['arm'].min()), 2), round(float(cd['arm'].max()), 2)); arm = np.abs(av)[I].min(1) > .3; N3 = np.cross(P2[I[:, 1]] - P2[I[:, 0]], P2[I[:, 2]] - P2[I[:, 0]]); N3 /= np.maximum(np.linalg.norm(N3, axis=1, keepdims=True), 1e-12); cen = P2[I].mean(1); _, pq = np.unique(np.round(P2 * 7000).astype(int), axis=0, return_inverse=True); pq = pq.reshape(-1); cuffs = []; lining = np.zeros(len(I), bool); loose = np.zeros(len(P2), bool); side_ = {}
    for s_ in 'LR':
        w0, w1 = r.at('lowerarm01.' + s_), r.at('wrist.' + s_); w0, w1 = (open_(w0, 1.), open_(w1, 1.)) if s_ == 'L' else (w0, w1); ax = unit(w1 - w0); near = arm & ~HT & ~RB & ((cen[:, 0] > 0) == (s_ == 'L')); h = (cen - w1) @ ax; o = cen - w1 - h[:, None] * ax; rd = np.linalg.norm(o, axis=1); near &= (h > -.10) & (rd < .075); o /= np.maximum(rd, 1e-9)[:, None]; f = (N3 * o).sum(1); inn, out = near & (f < -.05), near & (f > .15); vi, vo = set(pq[I[inn]].ravel().tolist()), set(pq[I[out]].ravel().tolist()); mv = np.isin(pq, list(vi - vo)); q = P2[mv] - w1; q -= (q @ ax)[:, None] * ax; ql = np.linalg.norm(q, axis=1, keepdims=True); P2[mv] -= q / ql * np.minimum(.0045, np.maximum(0, ql - .024)); lining |= inn; loose |= mv; cuffs.append((w1, ax)); print(s_, '內裡三角形', inn.sum(), '外層', out.sum(), '收進去的點', mv.sum(), '共用的邊', len(vi & vo))
    d['P'] = np.round((P2 - lo) / sz * mx).astype(int); P2 = d['P'] / mx * sz + lo
    for rnd in range(14):
        B = BVHTree.FromPolygons([tuple(v) for v in P2.tolist()], [tuple(int(i) for i in t_) for t_ in I], all_triangles=True); see = {}
        for k_, (w1, ax) in enumerate(cuffs):
            u0 = unit(np.cross(ax, [0, 0, 1] if abs(ax[2]) < .8 else [0, 1, 0]))
            for k in range(20):
                dv = u0 * math.cos(k * math.pi / 10) + np.cross(ax, u0) * math.sin(k * math.pi / 10); rr = np.cross(ax, dv)
                for x in np.arange(-.066, .066, .0016):
                    for y in np.arange(-.02, .045, .0016):
                        h = B.ray_cast(Vector((w1 + ax * y + rr * x + dv * .25).tolist()), Vector((-dv).tolist()), .5)
                        if h[0] is not None and lining[h[2]] and N3[h[2]] @ dv < -.1: see[h[2]] = see.get(h[2], 0) + 1; side_[h[2]] = k_
        print('第 %d 輪：從外面看得到的內裡' % (rnd + 1), len(see), '片', sum(see.values()), '點')
        if sum(see.values()) < 3: break
        for k_, (w1, ax) in enumerate(cuffs):
            ks = np.unique(pq[I[[t_ for t_ in see if side_[t_] == k_]].ravel()]) if any(side_[t_] == k_ for t_ in see) else []; mv = np.isin(pq, ks) & loose; q = P2[mv] - w1; q -= (q @ ax)[:, None] * ax; ql = np.linalg.norm(q, axis=1, keepdims=True); P2[mv] -= q / np.maximum(ql, 1e-9) * np.minimum(.0025, np.maximum(0, ql - .020))
    lo2, hi2 = P2.min(0), P2.max(0); g = {**g, 'lo': np.round(lo2, 6).tolist(), 'sz': np.round(hi2 - lo2, 6).tolist()}; sz, lo = np.array(g['sz']), np.array(g['lo']); d['P'] = np.clip(np.round((P2 - lo) / sz * mx), 0, mx).astype(int); P2 = d['P'] / mx * sz + lo
    np.savez(sys.argv[4], P=P2, I=d['I'], cuff=np.array(cuffs), sleeve=np.flatnonzero(arm & ~HT & ~RB), nor=octd(d['N']), uv=UV, **{k + '_' + s_: v for s_, h in (('L', hl), ('R', hr)) for k, v in h.items()})
    j = [repack(g, d)] + t[1:]; z = b''.join(raw_(x) for x in j); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); old['g'] = [x['g'][0] for x in j]; old['n'] = len(z); old['b'] = base64.b64encode(c.compress(z) + c.flush()).decode(); open(sys.argv[3], 'w').write(json.dumps(old, separators=(',', ':'))); print('檔案', os.path.getsize(sys.argv[1]), '→', os.path.getsize(sys.argv[3]))
