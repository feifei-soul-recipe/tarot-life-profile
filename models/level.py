"""大衣的貼圖切成很多小塊，每一塊烤到的陰影深淺不一樣，接起來像補丁。這裡把接縫兩邊的深淺對齊，差多少就往塊的裡面慢慢化開，布紋不變。
python level.py man.json man_a.webp 新的man_a.webp    （大衣換過顏色以後再跑，手、長褲、靴子不動）"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import handfix as hf, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr
o = json.load(open(sys.argv[1])); D_ = hf.unpack(o); g, d = o['g'][0], D_[0]; assert g['name'] == 'man'
mx = np.array([(1 << b) - 1 for b in g['pb']]); P = d['P'] / mx * np.array(g['sz']) + np.array(g['lo']); I = d['I']; T = P[I]; cb = hf.blocks(P, I)
im = Image.open(sys.argv[2]).convert('RGBA'); W, H = im.size; a = np.asarray(im).astype(float) / 255; UV = (d['U'] / 8191 * np.array(g['us']) + np.array(g['ulo'])) * [W, H]
hand = np.zeros(len(I), bool)
for c in np.unique(cb):
    m = cb == c; t = T[m]
    if m.sum() > 900 and ((t[:, :, 0].min() > .10 and t[:, :, 1].max() < .92) or (t[:, :, 1].min() > 1.10 and t[:, :, 0].max() < -.05 and t[:, :, 2].min() > .15)): hand |= m
F = I[~hand]; Tf = P[F]; n = np.cross(Tf[:, 1] - Tf[:, 0], Tf[:, 2] - Tf[:, 0]); ar = np.linalg.norm(n, axis=1) + 1e-12; n = n / ar[:, None]
_, nid = np.unique(np.c_[d['P'], d['U']], axis=0, return_inverse=True); nid = nid.reshape(-1); _, pid = np.unique(np.round(P * 7000).astype(int), axis=0, return_inverse=True); pid = pid.reshape(-1); K = nid.max() + 1
rows = nid[F].reshape(-1); wt = np.repeat(ar, 3); at = np.bincount(rows, wt, K); used = at > 0; N = np.stack([np.bincount(rows, np.repeat(n[:, k] * ar, 3), K) for k in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
posn = np.zeros(K, int); posn[nid] = pid
def at_corner(ch):
    """每個角往三角形裡面縮一點取樣，才不會取到隔壁塊"""
    q = UV[F] * .72 + UV[F].mean(1, keepdims=True) * .28; v = nd.map_coordinates(ch, [q[..., 1].reshape(-1) - .5, q[..., 0].reshape(-1) - .5], order=1, mode='nearest'); return np.bincount(rows, v * wt, K) / np.maximum(at, 1e-12)
# 接縫：同一個位置、不同塊的兩個點，朝的方向差不多才算（衣襬裡外兩面本來就該不一樣）
ids = np.where(used)[0]; od = ids[np.argsort(posn[ids], kind='stable')]; gs = np.split(od, np.where(np.diff(posn[od]))[0] + 1); lum = a[..., :3] @ [.3, .59, .11]; cr = at_corner(a[..., 0]) / (at_corner(a[..., 2]) + .02)
pr = [(x, y) for q in gs if 1 < len(q) < 12 for i, x in enumerate(q) for y in q[i + 1:] if N[x] @ N[y] > .55 and abs(np.log(cr[x] / cr[y])) < .35]; pr = np.array(pr); print('點', used.sum(), '接縫', len(pr))
ed = np.unique(np.sort(np.concatenate([nid[F][:, [0, 1]], nid[F][:, [1, 2]], nid[F][:, [2, 0]]]), axis=1), axis=0); ed = ed[ed[:, 0] != ed[:, 1]]
def solve(f, lam=.16, pin=.012):
    A, B, M = len(pr), len(ed), len(ids); inv = np.full(K, -1); inv[ids] = np.arange(M); r = np.r_[np.repeat(np.arange(A), 2), A + np.repeat(np.arange(B), 2), A + B + np.arange(M)]; c = np.r_[inv[pr].reshape(-1), inv[ed].reshape(-1), np.arange(M)]; v = np.r_[np.tile([1., -1.], A), np.tile([lam, -lam], B), np.full(M, pin)]
    b = np.r_[f[pr[:, 1]] - f[pr[:, 0]], np.zeros(B + M)]; x = lsqr(coo_matrix((v, (r, c)), shape=(A + B + M, M)).tocsr(), b, atol=1e-7, btol=1e-7, iter_lim=2500)[0]; o_ = np.zeros(K); o_[ids] = x; return o_
def spread(G):
    """把每個點要調多少，照三角形攤到貼圖上；塊的外圍再往外延伸幾格"""
    R = np.zeros((H, W)); S = np.zeros((H, W), bool)
    for t in F:
        q = UV[t]; x0, y0 = np.floor(q.min(0) - 1).astype(int); x1, y1 = np.ceil(q.max(0) + 1).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: continue
        e1, e2 = q[1] - q[0], q[2] - q[0]; D = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(D) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; X, Y = xx + .5 - q[0, 0], yy + .5 - q[0, 1]; u, v = (X * e2[1] - Y * e2[0]) / D, (Y * e1[0] - X * e1[1]) / D; k = (u >= -.02) & (v >= -.02) & (u + v <= 1.02); w = G[nid[t]]; z = w[0] + np.clip(u, 0, 1) * (w[1] - w[0]) + np.clip(v, 0, 1) * (w[2] - w[0]); R[y0:y1, x0:x1][k] = z[k]; S[y0:y1, x0:x1][k] = True
    dist, (iy, ix) = nd.distance_transform_edt(~S, return_indices=True); return np.where(dist <= 6, R[iy, ix], 0), S, dist
Fo = I[hand]; Q = np.zeros((H, W), bool)
from PIL import ImageDraw
def raster(tris, uv): q = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(q); [dr.polygon([tuple(p) for p in uv[t].tolist()], fill=255) for t in tris]; return np.asarray(q) > 0
Q = raster(Fo, UV)
for g2, d2 in zip(o['g'][1:], D_[1:]):
    if g2['tex'] == 'own': Q |= raster(d2['I'], (d2['U'] / 8191 * np.array(g2['us']) + np.array(g2['ulo'])) * [W, H])
gap = lambda f, G: np.abs((f + G)[pr[:, 0]] - (f + G)[pr[:, 1]]); out = a.copy(); fa = at_corner(a[..., 3]); ga = solve(fa); print('陰影在接縫兩邊差多少　前 %s　後 %s（中間、九成、最大）' % tuple(np.percentile(gap(fa, x), [50, 90, 100]).round(3) for x in (0, ga))); R, S, dist = spread(ga); own = dist < nd.distance_transform_edt(~Q)
R = np.where(own, R, 0); out[..., 3] = np.clip(a[..., 3] + R, 0, 1)
ll = np.log(np.maximum(lum, .02)); fl = at_corner(ll); gl = solve(fl); print('亮度在接縫兩邊差多少　前 %s　後 %s' % tuple(np.percentile(gap(fl, x), [50, 90, 100]).round(3) for x in (0, gl))); R2 = np.where(own, np.clip(spread(gl)[0], -.35, .35), 0); out[..., :3] = np.clip(a[..., :3] * np.exp(R2)[..., None], 0, 1)
# 腋下、領子底下這種很深的凹處照不到光：從每個點往外看，八公分以內大半被擋住的，壓暗
from mathutils.bvhtree import BVHTree; from mathutils import Vector
sc = next(i for i, q in enumerate(o['g']) if q['name'] == 'scarf'); g3, d3 = o['g'][sc], D_[sc]; P3 = d3['P'] / np.array([(1 << b) - 1 for b in g3['pb']]) * np.array(g3['sz']) + np.array(g3['lo'])
V_ = np.concatenate([P, P3]); BT = BVHTree.FromPolygons([tuple(v) for v in V_.tolist()], [tuple(t) for t in np.concatenate([F, d3['I'] + len(P)]).tolist()], all_triangles=True); PN = np.zeros((K, 3)); PN[nid] = P; i_ = np.arange(40) + .5; th = np.arccos(np.sqrt(1 - i_ / 40)); ph = np.pi * (1 + 5 ** .5) * i_; RAY = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], 1); occ = np.zeros(K)
for i in ids[PN[ids][:, 1] > 1.05]:
    n_ = N[i]; t_ = np.cross(n_, [0, 1, 0] if abs(n_[1]) < .9 else [1, 0, 0]); t_ /= np.linalg.norm(t_); r_ = RAY @ np.stack([t_, np.cross(n_, t_), n_]); q = Vector((PN[i] + n_ * .0025).tolist()); occ[i] = np.mean([BT.ray_cast(q, Vector(v), .08)[0] is not None for v in r_.tolist()])
M_ = posn.max() + 1; cnt = np.bincount(posn[ids], at[ids], M_); op = np.bincount(posn[ids], occ[ids] * at[ids], M_) / np.maximum(cnt, 1e-12); pe = np.unique(np.sort(posn[ed], axis=1), axis=0); pe = pe[pe[:, 0] != pe[:, 1]]; E1, E2 = np.r_[pe[:, 0], pe[:, 1]], np.r_[pe[:, 1], pe[:, 0]]; dg = np.maximum(np.bincount(E1, minlength=M_), 1)
for _ in range(4): op = .4 * op + .6 * np.bincount(E1, op[E2], M_) / dg                        # 同一個位置的點用同一個值，再跟鄰居抹順，不會有硬邊
dk = np.clip((op[posn] - .52) / .40, 0, 1); dk = dk * dk * (3 - 2 * dk); DK = np.where(own, spread(dk)[0], 0); out[..., :3] *= (1 - .52 * DK)[..., None]; out[..., 3] *= 1 - .45 * DK; print('照不到光的點', (dk > .3).sum(), '佔貼圖 %.1f%%' % (100 * (DK > .3).mean()))
print('陰影調最多 %.2f　亮度調最多 %.0f%%' % (np.abs(R).max(), 100 * np.abs(np.exp(R2) - 1).max())); Image.fromarray((out * 255 + .5).astype('u1'), 'RGBA').save(sys.argv[3], quality=86, alpha_quality=80, method=6, exact=True)
