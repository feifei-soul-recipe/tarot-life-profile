"""找出巷子裡「不管走到哪都看不到」的三角形。python vis.py geo raw_m 輸出資料夾 main|gap 第幾份/共幾份
人能到的地方：把有東西的格子塗滿、往外脹 6 公分，再從巷子中間把水灌進去，灌得到的格子就是人的眼睛可能在的地方。
一個三角形往四面八方射線，沒有一條在撞到東西以前經過那些格子，就是看不到。會動的東西不當遮擋，也不挑。"""
import sys, json, base64, time, os, numpy as np, trimesh
from scipy import ndimage as nd
from trimesh.ray.ray_pyembree import RayMeshIntersector
GY, ZW, ZB, TOP, M0, M1 = -1.02, -1.905, -7.9, 4.3, -8.5, 7.5; t0 = time.time(); geo, raw, out, sec, part = sys.argv[1:6]; pi, pn = map(int, part.split('/'))
MOVING = set('shutter pot scallion crate mailid leaves net needle lost meter flapA flapB flap lid handset jarglass jarlid crates'.split())     # 菜籃一面都不挑：從哪個洞看進去都要是滿的
MODELS = {'main': 'ours plants vend shop facade win bike shopf shopr rice high gas', 'gap': 'phone gap high gas'}[sec].split()
HIGH = json.load(open(geo + '/high.json')); PUT = {'main': {'high': HIGH['main'], 'gas': dict(gasA=[[-8.12, GY, -7.66]], gasB=[[-7.76, GY, -7.68, 25]])}, 'gap': {'phone': dict(booth=[[HIGH['phone'][0], 0, ZB]]), 'high': HIGH['gap'], 'gas': dict(gasA=[[-4.72, GY, -7.67]], gasB=[[-4.36, GY, -7.66, -30]])}}[sec]
def world():
    j = json.load(open(f'{geo}/{sec}.json')); vb = [np.frombuffer(base64.b64decode(x), 'u1') for x in j['v']]; ib = [np.frombuffer(base64.b64decode(x), 'u1') for x in j['i']]; T = []
    for d in j['d']:
        if 'D0=normalize(vW-uEye),V=-D0' in d['nm'] or 'Ng=cross' in d['nm']: continue
        V = np.frombuffer(vb[d['v']].tobytes(), '<f4').reshape(-1, 3); k = {5123: 2, 5125: 4, 5121: 1}[d['ty']]; I = np.frombuffer(ib[d['i']].tobytes(), {2: '<u2', 4: '<u4', 1: 'u1'}[k]); I = I[d['off'] // k:d['off'] // k + d['n']]; M = np.array(d['M']).reshape(4, 4).T; T.append((V @ M[:3, :3].T + M[:3, 3])[I].reshape(-1, 3, 3))
    T = np.concatenate(T); T[..., 0] -= j['x']; x0, x1 = (M0 - 3, M1 + 3) if sec == 'main' else (-9, 9); return T[(T[..., 0].max(1) > x0) & (T[..., 0].min(1) < x1)], x0, x1
def space(T, x0, x1, c=.04):
    lo = np.array([x0, GY - .04, ZB - .04]); n = np.ceil((np.array([x1, 2.8, ZW + .04]) - lo) / c).astype(int); O = np.zeros(n, bool); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; L = np.linalg.norm(T - T[:, [1, 2, 0]], axis=2).max(1); rng = np.random.default_rng(1)
    k = np.clip(np.maximum(a / (.015 ** 2), L / .015), 3, 60000).astype(int); id_ = np.repeat(np.arange(len(T)), k)
    for q in np.array_split(id_, max(1, len(id_) // 4000000)):
        u, v = rng.random((2, len(q))); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; P = T[q, 0] + u[:, None] * (T[q, 1] - T[q, 0]) + v[:, None] * (T[q, 2] - T[q, 0]); i = np.floor((P - lo) / c).astype(int); ok = ((i >= 0) & (i < n)).all(1); i = i[ok]; O[i[:, 0], i[:, 1], i[:, 2]] = True
    y = lo[1] + (np.arange(n[1]) + .5) * c; z = lo[2] + (np.arange(n[2]) + .5) * c; x = lo[0] + (np.arange(n[0]) + .5) * c; O[:, y < GY, :] = True; O[:, :, z < ZB] = True; O[:, :, z > ZW] = True
    if sec == 'main': O[np.ix_((x > 1.38) & (x < 2.34), (y < .90), (z < -7.15))] = True                                   # 販賣機裡面：人進不去
    b = np.stack(np.meshgrid(*[np.arange(-2, 3)] * 3, indexing='ij'), -1); D = nd.binary_dilation(O, structure=(b ** 2).sum(-1) <= 2.4); lab, _ = nd.label(~D); at = np.floor((np.array([0, .5, -4.9]) - lo) / c).astype(int); return lab == lab[tuple(at)], lo, c, n
def rot(a): a = np.radians(a); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
T, x0, x1 = world(); V, lo, c, n = space(T, x0, x1); print(sec, part, len(T), '個三角形擋著；人到得了 %.1f 立方公尺' % (V.sum() * c ** 3), '%.0fs' % (time.time() - t0), flush=True)
R = RayMeshIntersector(trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)); rng = np.random.default_rng(7 + pi)
ND = 160; g = (1 + 5 ** .5) / 2; i = np.arange(ND) + .5; ph = 2 * np.pi * i / g; ct = 1 - 2 * i / ND; st = np.sqrt(1 - ct ** 2); DIR = np.stack([st * np.cos(ph), ct, st * np.sin(ph)], 1)[rng.permutation(ND)]; STEP = np.array([.07, .10, .14, .19, .25, .33, .43, .55, .70, .90, 1.2, 1.6, 2.1, 2.8, 3.6])
def seen(W):
    """W：三角形 (m,3,3) → 每一個看不看得到"""
    m = len(W); vis = np.zeros(m, bool); nv = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); ar = np.linalg.norm(nv, axis=1) / 2; nv = nv / np.maximum(ar * 2, 1e-14)[:, None]; k = np.clip(np.ceil(ar / .018 ** 2), 1, 48).astype(int) + 3; tid = np.repeat(np.arange(m), k); w = rng.dirichlet((1, 1, 1), len(tid)); f = np.r_[0, np.cumsum(k)[:-1]]
    for q in range(3): e = np.full((m, 3), .10); e[:, q] = .80; w[f + q] = e
    P = (W[tid] * w[..., None]).sum(1)
    for s in range(0, ND, 8):
        live = np.flatnonzero(~vis[tid])
        if not len(live): break
        for h in np.array_split(live, max(1, len(live) // 120000)):
            a = rng.random(len(h)) * 2 * np.pi; ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; d = DIR[s:s + 8]; dd = np.stack([d[None, :, 0] * ca - d[None, :, 2] * sa, np.broadcast_to(d[None, :, 1], (len(h), len(d))), d[None, :, 0] * sa + d[None, :, 2] * ca], -1).reshape(-1, 3); r = np.repeat(h, len(d)); N = nv[tid[r]]; cs = (dd * N).sum(1); ok = np.abs(cs) > .03; dd, r, N, cs = dd[ok], r[ok], N[ok], cs[ok]
            o = P[r] + N * (np.sign(cs) * .0005)[:, None]; hit = R.intersects_first(o, dd); t = np.full(len(o), 9.); q = np.flatnonzero(hit >= 0); tr = T[hit[q]]; nn = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); den = (nn * dd[q]).sum(1); t[q] = ((tr[:, 0] - o[q]) * nn).sum(1) / np.where(np.abs(den) < 1e-14, 1e-14, den)
            good = np.zeros(len(o), bool)
            for l in STEP:
                e = np.flatnonzero(~good & (t > l))
                if not len(e): continue
                p = np.floor((o[e] + dd[e] * l - lo) / c).astype(int); inn = ((p >= 0) & (p < n)).all(1); e, p = e[inn], p[inn]; good[e[V[p[:, 0], p[:, 1], p[:, 2]]]] = True
            vis[tid[r[good]]] = True
    return vis
os.makedirs(out, exist_ok=True); A = B = 0
for name in MODELS:
    j = json.load(open(f'{raw}/{name}.json')); b = base64.b64decode(j['b']); put = PUT.get(name, {})
    for gi, G in enumerate(j['g']):
        nt = G['I'][1] // 3
        if G['name'] in MOVING: continue
        at = put.get(G['name']) if name in PUT else [[0, 0, 0]]
        if not at: continue
        Pq = np.frombuffer(b, '<u2', G['P'][1], G['P'][0]).reshape(-1, 3) / 65535 * np.array(G['sz']) + np.array(G['lo']); I = np.frombuffer(b, '<u2' if G['w'] == 2 else '<u4', G['I'][1], G['I'][0]).reshape(-1, 3); me = np.array_split(np.arange(nt), pn)[pi]; vis = np.zeros(nt, bool)
        for p in at:
            x, y, z, a, sx = (list(p) + [0, 1][len(p) - 3:])[:5] if len(p) < 5 else p[:5]; M = rot(a) @ np.diag([sx, 1, 1]); left = me[~vis[me]]
            if not len(left): continue
            vis[left] = seen(Pq[I[left]] @ M.T + np.array([x, y, z]))
        np.save(f'{out}/{sec}_{name}_{gi}_{pi}.npy', vis[me]); A += len(me); B += int((~vis[me]).sum()); print('  %-7s %-8s %6d 個，看不到 %4.1f%%' % (name, G['name'], len(me), 100 * (~vis[me]).mean()), '%.0fs' % (time.time() - t0), flush=True)
print('合計', A, '看不到', B, '%.1f%%' % (100 * B / max(1, A)))
