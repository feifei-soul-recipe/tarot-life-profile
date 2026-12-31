"""把垂好的大衣做成網站用的模型和貼圖。python dress.py 模擬結果名字 mesh|bake
mesh：接上領子、腰帶、口袋蓋、袖口、扣子、布邊，排好貼圖的位置，存成 full.npz（cut.mjs 再把它變輕）
bake：讀變輕之後的 low.npz，烘凹凸（細的摺、接縫、車線）、顏色、每一點被擋掉多少光"""
import numpy as np, sys, os, ctypes, math, time, pickle, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
import wearit as W, trim_ as T, draft, see
from trim_ import sm, nz
S = 1204.0; TW = 2048; SIDE = TW / S; PAD = .0085                         # 貼圖：一公尺 S 點
T0 = time.time(); log = lambda *a: print('[%5.1f]' % (time.time() - T0), *a, flush=True)
# ---------------------------------------------------------------- 貼圖怎麼排
def atlas(c):
    """每一塊的左上角放在哪裡（公尺）。回傳 {名字: (ox, oy)}：貼圖 x = ox + u，y = oy - v。左右兩邊各有自己的位置，摺才會不一樣"""
    A, x = {}, PAD
    for nm in ('BL', 'BR', 'FL', 'FR'):
        p = c.P2[c.names.index(nm)]; A[nm] = (x - p[:, 0].min(), PAD + p[:, 1].max()); x += np.ptp(p[:, 0]) + PAD
    y = PAD; hi = max(np.ptp(c.P2[c.names.index(n)][:, 1]) for n in ('BL', 'FL'))
    x, y0 = PAD, hi + 2 * PAD
    for nm in ('TL', 'TR', 'UL', 'UR'): p = c.P2[c.names.index(nm)]; A[nm] = (x - p[:, 0].min(), y0 + p[:, 1].max()); x += np.ptp(p[:, 0]) + PAD
    X0 = x; y = y0 + .050; A['collar'] = (X0 + .290, y); y += .140; A['belt'] = (X0 + .155, y); A['button'] = (X0 + .40, y + .036); y += .118; A['flapL'] = (X0 + .024, y); A['flapR'] = (X0 + .024 + .210, y); y += .112; A['cuffL'] = (X0 + .012, y); A['cuffR'] = (X0 + .012 + .318, y); y += .098; A['rim'] = (X0 + .024, y); y += .066
    print('貼圖：領子那一區從 %.3f 到 %.3f；高 %.3f，全部 %.3f' % (X0, SIDE, max(y, y0 + np.ptp(c.P2[c.names.index('TL')][:, 1])), SIDE)); return A
COL_W = .62
BR = .055                                                               # 扣子在貼圖上的半徑（公尺，放大畫）
# ---------------------------------------------------------------- 袖子跟著手臂動多少
def armw(c, sd='L'):
    w = np.zeros(c.n0)
    for i, nm in enumerate(c.names):
        if nm[1] != sd: continue
        P = c.P2[i]; E = [c.E[i][k] for k in (('cap_f', 'cap_b') if nm[0] == 'T' else ('low_f', 'low_b') if nm[0] == 'U' else ('arm_u', 'arm_l'))]; q = P[np.unique(np.concatenate(E))]; d = cKDTree(q).query(P)[0]; w[c.off[i]:c.off[i] + len(P)] = sm(-.022, .115, d if nm[0] in 'TU' else -d)
    g = np.zeros(c.n); n = np.zeros(c.n); np.add.at(g, c.gid, w); np.add.at(n, c.gid, 1); return g / n
def tuck(co, sc):
    """領子被圍巾壓著的地方：不會從圍巾裡冒出來"""
    from scipy.spatial import Delaunay
    P, I = sc; G = .002; n = 260; x0, z0 = -.26, -.22; f4 = lambda a: np.ascontiguousarray(a, dtype=np.float32); p = f4(np.stack([(P[:, 0] - x0) / G, (P[:, 2] - z0) / G, -P[:, 1]], 1)); Z, N, ID = np.zeros(n * n, np.float32), np.zeros(n * n * 3, np.float32), np.zeros(n * n, np.int32); see._l.ras(p, p, np.ascontiguousarray(I, np.int32), np.zeros(len(I), np.int32), len(I), n, n, Z, N, ID); Y = -Z.reshape(n, n); Y[ID.reshape(n, n) < 0] = 9
    from scipy.ndimage import minimum_filter
    Y = minimum_filter(Y, 5); Y = np.where(Y > 5, 9, Y); q = co['P']; ix, iz = [np.clip(((a - b) / G).astype(int), 0, n - 1) for a, b in ((q[:, 0], x0), (q[:, 2], z0))]; top = Y[iz, ix]; over = q[:, 1] - (top - .0045); m = (top < 5) & (over > 0) & (over < .045); print('領子壓下去', m.sum(), '點，最多 %.1f mm' % (over[m].max() * 1000 if m.any() else 0)); q = q.copy(); q[m, 1] -= over[m]; return {**co, 'P': q}
def flute(c, X):
    """腰以下的垂波：毛呢從腰到下襬不會是一個光滑的筒，會垂出幾道柔柔的波，越往下越深。往外鼓一道，兩旁就往裡收一點，布的長度差不多不變。
    照位置推，不分哪一片：前襟、開衩疊在一起的兩層會一起動，不會互相穿過去"""
    b = np.unique(np.concatenate([c.gid[c.off[i]:c.off[i] + len(c.P2[i])] for i in range(4)])); P = X[b]; y = P[:, 1]; cz = np.interp(y, [.38, .47, .65, .85, 1.05], [-.024, -.019, -.008, .006, .029]); dx, dz = P[:, 0] + .002, P[:, 2] - cz; t = np.degrees(np.arctan2(dx, dz)); f = np.zeros(len(P))
    for t0, dr, a, s, y0 in FLUTE:                                      # 從正面算幾度、往下偏多少、下襬多深（公釐）、多寬（度）、從多高開始
        d = (t - t0 - dr * (y0 - y) + 180) % 360 - 180; k = np.clip((y0 - y) / (y0 - .38), 0, None); k = k ** 1.25 * sm(0, .30, k); f += a * k * (np.exp(-(d / s) ** 2 / 2) - .52 * np.exp(-(d / (2.0 * s)) ** 2 / 2))
    r = np.radians(t); f += sm(.98, .62, y) * (1.5 * np.sin(9 * r + 1.3 + 5 * y) + 1.1 * np.sin(14 * r - 2.1 - 4 * y)); f = np.where(f < 0, f * (1 - .62 * sm(75, 40, np.abs(t))), f) + (5 + 4 * sm(75, 40, np.abs(t))) * sm(.95, .45, y); X = X.copy(); q = np.stack([dx, 0 * dx, dz], 1); X[b] += q / np.linalg.norm(q, axis=1, keepdims=True) * f[:, None] * .001; print('垂波：往外最多 %.1f、往裡最多 %.1f mm' % (f.max(), -f.min())); return X
FLUTE = [(19, 8, 32, 7.5, .90), (-25, -7, 38, 8.5, .95), (54, 6, 42, 9, 1.00), (-60, -8, 43, 9.5, .98), (94, 3, 40, 9.5, .95), (-98, 4, 38, 9, .93), (128, -6, 46, 9.5, 1.01), (-135, 7, 44, 10, .99), (161, -3, 26, 7.5, .86), (-165, 3, 23, 7, .84)]
def build(name):
    z = np.load(name + '.npz'); c = W.Coat(float(z['H'])); X = z['X'].astype(float); X = T.heal(c, X, [(np.array([.190, 1.262, -.050]), .062)], it=28); X = flute(c, X); K = T.Skin(c, X); belt, bp = T.halfbelt(K); X = T.press(X, belt); K = T.Skin(c, X); wg = armw(c); wr = armw(c, 'R'); parts = []; A = atlas(c)
    def add(q, nm, U=None): U = q['U'] if U is None else U; o = A[nm]; q = dict(q); q.setdefault('wr', np.full(len(q['P']), 1. if nm == 'cuffR' else 0.)); q['U'] = np.stack([o[0] + U[:, 0], o[1] - U[:, 1]], 1); q['g'] = np.full(len(q['P']), NAMES.index(nm)); parts.append(q)
    for i, nm in enumerate(c.names): g = c.gid[c.off[i]:c.off[i] + len(c.P2[i])]; t = c.Tc[c.tp == i] - c.off[i]; add(dict(P=K.X[g], N=K.N[g], F=t, U=c.P2[i], w=wg[g], wr=wr[g], k=np.full(len(g), 'wool')), nm)
    co = T.collar(K); co = tuck(co, (np.load('scarf_new.npy'), Old_scarf()[1])) if os.path.exists('scarf_new.npy') else co; U = co['U'].copy(); print('領子貼圖', U.min(0).round(3), U.max(0).round(3)); add(co, 'collar', U); add(belt, 'belt')
    for s in 'LR': add(T.flap(K, s), 'flap' + s); add(T.cuff(K, s, 1. if s == 'L' else 0.), 'cuff' + s)
    r = T.rim(K, wg); r['wr'] = T.rim(K, wr)['w']; add(r, 'rim'); bt = [T.button(p, n, .0100) for p, n in bp]
    for y in (1.135, 1.010, .885):
        for u in (-.060, .060): p, n = K.at('FR', [[u, y - W.Y0 + .004]]); bt.append(T.button(p[0], n[0]))
    b = T.join(*bt); add(b, 'button', b['U'] * [BR, BR])
    q = T.join(*[{k: v for k, v in p.items() if k != 'g'} for p in parts]); q['g'] = np.concatenate([p['g'] for p in parts]); q['wr'] = np.concatenate([p['wr'] for p in parts]); return c, K, q, A
def tuckrim(q):
    """布邊往內摺的那一截，再往裡面收 4 公釐：布彎的地方它會從外面戳出來，走路時也會冒出一小角"""
    P, N, g = q['P'].copy(), q['N'], q['g']; rm, mn = np.flatnonzero(g == 14), np.flatnonzero(g < 8); i = cKDTree(P[mn]).query(P[rm])[1]; n = N[mn][i]; d = ((P[rm] - P[mn][i]) * n).sum(1); k = (d < -.0032) & ((N[rm] * n).sum(1) < -.9) & (P[rm][:, 1] < .95); P[rm[k]] -= n[k] * .004; print('布邊往裡收', int(k.sum()), '/', len(rm)); return P
def form(P, N, g, s=.040, gain=.85):
    """皺褶的起伏。巷子裡的光很軟，一公分多的起伏照出來幾乎看不見，所以把大的摺再加強一點：方向多偏一些，凹下去的地方暗一些（畫布的人也是這樣畫的）"""
    m = np.flatnonzero(g < 8); r = np.random.default_rng(5); c = m[r.permutation(len(m))[:14000]]; T = cKDTree(P[c]); nb = T.query_ball_point(P[m], s * 2.4, workers=4); Ps, Ns, H = np.zeros((len(m), 3)), np.zeros((len(m), 3)), np.zeros(len(m))
    for j, (v, b) in enumerate(zip(m, nb)): b = c[b]; w = np.exp(-((P[b] - P[v]) ** 2).sum(1) / (2 * s * s)) * np.clip((N[b] @ N[v] - .1) / .5, 0, 1); w /= w.sum() + 1e-9; Ps[j] = w @ P[b]; Ns[j] = w @ N[b]
    Ns = nz(Ns); h = ((P[m] - Ps) * Ns).sum(1); T2 = cKDTree(P[m[::3]]); h2 = np.array([np.mean(h[::3][b]) if b else 0. for b in T2.query_ball_point(P[m], .11, workers=4)]); f = np.zeros(len(P)); f[m] = h - h2; N2 = N.copy(); n = nz(N[m] + gain * (N[m] - Ns)); k = (n * N[m]).sum(1) > .5; N2[m[k]] = n[k]; print('起伏 P5 %.1f P95 %.1f mm' % tuple(np.percentile(f[m], [5, 95]) * 1000)); return N2, f
def Old_scarf(): O = pickle.load(open('old.pkl', 'rb'))['scarf']; return O['P'], O['I']
NAMES = ['BL', 'BR', 'FL', 'FR', 'TL', 'TR', 'UL', 'UR', 'collar', 'belt', 'flapL', 'flapR', 'cuffL', 'cuffR', 'rim', 'button']
if __name__ == '__main__' and sys.argv[2] == 'mesh':
    c, K, q, A = build(sys.argv[1]); print({n: int((q['g'][q['F'][:, 0]] == i).sum()) for i, n in enumerate(NAMES)}); u = q['U'] / SIDE; assert u.min() > 0 and u.max() < 1, (u.min(0), u.max(0))
    I = np.full((1024, 1024, 3), 30, np.uint8); r = np.random.default_rng(1).integers(90, 255, (16, 3)); [cv2.fillPoly(I, [(u[f] * 1024).round().astype(np.int32)], r[q['g'][f[0]]].tolist()) for f in q['F']]; cv2.imwrite('atlas.png', I); q['P'] = tuckrim(q); q['N'], fm = form(q['P'], q['N'], q['g']); np.savez('full.npz', fm=fm, P=q['P'], N=q['N'], U=q['U'], w=q['w'], wr=q['wr'], g=q['g'], F=q['F'], K=q['k'].astype('U8')); os.makedirs('cut', exist_ok=True)
    # 給 cut.mjs 的：位置、方向、貼圖、手臂的份量
    np.concatenate([q['P'], q['N'], q['U'], q['w'][:, None], (q['g'][:, None] / 16.)], 1).astype('<f4').tofile('cut/v.bin'); q['F'].astype('<u4').tofile('cut/i.bin'); log(len(q['P']), '點', len(q['F']), '面')
