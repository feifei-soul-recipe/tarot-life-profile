"""接觸陰影：地面、我們這面牆、對面那面牆，各看看附近有多少東西擋著。python touch.py geo 輸出.webp
R = 地面、G = 我們這面牆、B = 對面牆；上半是主段（16 公尺），下半是空巷（12 公尺）。只留「東西」造成的暗，牆角本來就有的另外算"""
import sys, json, base64, numpy as np, trimesh, cv2, time
from trimesh.ray.ray_pyembree import RayMeshIntersector
GY, ZW, ZB, TOP, M0, M1 = -1.02, -1.905, -7.9, 4.3, -8.5, 7.5; W, H = 1536, 576; t0 = time.time()
def load(f):
    j = json.load(open(f)); vb = [np.frombuffer(base64.b64decode(x), 'u1') for x in j['v']]; ib = [np.frombuffer(base64.b64decode(x), 'u1') for x in j['i']]; T = []
    for d in j['d']:
        V = np.frombuffer(vb[d['v']].tobytes(), '<f4').reshape(-1, 3); I = np.frombuffer(ib[d['i']].tobytes(), {5123: '<u2', 5125: '<u4', 5121: 'u1'}[d['ty']]); k = {5123: 2, 5125: 4, 5121: 1}[d['ty']]; I = I[d['off'] // k:d['off'] // k + d['n']].astype('i8'); M = np.array(d['M'], 'f8').reshape(4, 4).T; P = V[I] @ M[:3, :3].T + M[:3, 3]; T.append(P.reshape(-1, 3, 3))
    T = np.concatenate(T); T[..., 0] -= j['x']; return T
def planar(T, ax, v, eps): return (np.abs(T[..., ax] - v) < eps).all(1)
def occ(T, x0, x1, n=72, R=.50):
    m = RayMeshIntersector(trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)); g = (1 + 5 ** .5) / 2; i = np.arange(n) + .5; ph = 2 * np.pi * i / g; ct = np.sqrt(1 - i / n); st = np.sqrt(i / n); D = np.stack([np.cos(ph) * st, np.sin(ph) * st, ct], 1); out = np.ones((H, W, 3)); rng = np.random.default_rng(1)
    for c, (o, u, v, nn) in enumerate((((x0, GY, ZB), (x1 - x0, 0, 0), (0, 0, ZW - ZB), (0, 1, 0)), ((x0, GY, ZW), (x1 - x0, 0, 0), (0, TOP - GY, 0), (0, 0, -1)), ((x0, GY, ZB), (x1 - x0, 0, 0), (0, TOP - GY, 0), (0, 0, 1)))):
        o, u, v, nn = (np.array(k, 'f8') for k in (o, u, v, nn)); X = u / np.linalg.norm(u); Y = np.cross(nn, X); a, b = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); P = o + a[..., None] * u + b[..., None] * v + nn * .004; acc = np.zeros(H * W); P = P.reshape(-1, 3)
        for k in range(0, n, 12):
            rot = rng.random(len(P)) * 2 * np.pi; d = D[k:k + 12]; dx = d[None, :, 0] * np.cos(rot)[:, None] - d[None, :, 1] * np.sin(rot)[:, None]; dy = d[None, :, 0] * np.sin(rot)[:, None] + d[None, :, 1] * np.cos(rot)[:, None]; dirs = dx[..., None] * X + dy[..., None] * Y + d[None, :, 2:3] * nn; O = np.repeat(P[:, None], len(d), 1).reshape(-1, 3); dd = dirs.reshape(-1, 3).astype('f4'); h = m.intersects_first(O, dd); hit = h >= 0; dist = np.full(len(O), 9.0); q = np.nonzero(hit)[0]
            if len(q): tr = T[h[q]]; nv = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); den = (nv * dd[q]).sum(1); dist[q] = ((tr[:, 0] - O[q]) * nv).sum(1) / np.where(np.abs(den) < 1e-12, 1e-12, den)
            acc += (np.where(dist < R, 1 - (np.clip(dist, 0, R) / R) ** 1.5, 0)).reshape(len(P), -1).sum(1)
        out[..., c] = (1 - acc / n).reshape(H, W); print('第', c, '面 %.0fs' % (time.time() - t0), flush=True)
    return out
def section(f, x0, x1):
    T = load(f); wall = np.zeros(len(T), bool)
    for ax, v in ((1, GY), (2, ZW), (2, ZB)): wall |= planar(T, ax, v, .012)
    T = T[~wall]; big = np.linalg.norm(T.max(1) - T.min(1), axis=1); print(f, len(T), '個三角形，去掉牆和地', int(wall.sum())); return occ(T, x0, x1)
if __name__ == '__main__':
    g, o = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3: A = section(g + '/%s.json' % sys.argv[3], *((M0, M1) if sys.argv[3] == 'main' else (-6, 6))); np.save(o + '_' + sys.argv[3] + '.npy', A.astype('f4')); sys.exit()
    I = np.vstack([np.load(o + '_main.npy'), np.load(o + '_gap.npy')]); I = np.clip(I, 0, 1); I = cv2.GaussianBlur(I.astype('f4'), (3, 3), .7); im = np.round(I * 255).astype('u1'); cv2.imwrite(o, im[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 82]); import os; print('存好', os.path.getsize(o) // 1024, 'KB'); k = [np.vstack([im[H * q:H * (q + 1), :, c] for c in range(3)]) for q in (0, 1)]; cv2.imwrite(o + '.jpg', cv2.resize(np.hstack(k), (1800, 1010)))
