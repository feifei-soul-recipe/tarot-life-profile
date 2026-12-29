"""提東西的手：把撐傘的人垂著的那隻手，從放鬆的樣子改成四根手指勾住提把。grip(拆開的man.json) 直接改裡面的點，回傳提把要經過的四個位置"""
from handpose import *
import handfix as hf, json
HOOK = {2: (16, 84, 118, 1.0), 3: (19, 90, 124, 0), 4: (22, 94, 128, -1.0), 5: (24, 96, 130, -2.5)}      # 第一節幾乎伸直，第二節彎成平的，東西就掛在第二節上面
def turn(p, deg, n=None):
    """整隻手臂繞著肩膀往外開（handfix.py 開過 2 度，要先關回來才對得上底稿）"""
    t = math.radians(deg); c, s_ = math.cos(t), math.sin(t); x, y = p[..., 0] - .150, p[..., 1] - 1.330; return np.stack([.150 + x * c - y * s_, 1.330 + x * s_ + y * c, p[..., 2]], -1) if n is None else np.stack([p[..., 0] * c - p[..., 1] * s_, p[..., 0] * s_ + p[..., 1] * c, p[..., 2]], -1)
def grip(g, d):
    mx = np.array([(1 << b) - 1 for b in g['pb']]); sz, lo = np.array(g['sz']), np.array(g['lo']); P = d['P'] / mx * sz + lo; I = d['I']; cb = hf.blocks(P, I); T = P[I]
    hid = [c for c in np.unique(cb) if T[cb == c][:, :, 0].min() > .12 and T[cb == c][:, :, 1].max() < .90 and (cb == c).sum() > 900]; assert len(hid) == 1, hid; hv = np.unique(np.concatenate([I[cb == hid[0]].ravel()] + ([d['J'][np.isin(d['J'], I[cb == hid[0]]).all(1)].ravel()] if 'J' in d else [])))
    V, F, G, r = pose_all(); names = r.names; relax(r); A1 = np.stack([r.mats()[n] for n in names]); B1 = r.pose(); hw = r.W[:, [k for k, n in enumerate(names) if n.startswith(('wrist', 'metacarpal', 'finger', 'lowerarm')) and n.endswith('.L')]].sum(1); fs = [tuple(f) for f, k in zip(F, G) if k == 'body' and all(hw[i] > .3 for i in f)]; tf = np.array([t for f in fs for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2]]); tree = BVHTree.FromPolygons([tuple(v) for v in B1.tolist()], [tuple(int(i) for i in t) for t in tf], all_triangles=True)
    relax(r, ang=HOOK, th=dict(rad=.013, palm=.020, along=-.022)); A2 = np.stack([r.mats()[n] for n in names]); Q = turn(P[hv], -hf.OPEN); W = np.zeros((len(hv), len(names))); far = []
    for k, p in enumerate(Q): q, _, t_, dist = tree.find_nearest(Vector(p.tolist())); a, b, c = B1[tf[t_]]; w = np.linalg.lstsq(np.stack([b - a, c - a], 1), np.array(q) - a, rcond=None)[0]; W[k] = r.W[tf[t_][0]] * (1 - w.sum()) + r.W[tf[t_][1]] * w[0] + r.W[tf[t_][2]] * w[1]; far.append(dist)
    W /= W.sum(1, keepdims=True); X = np.einsum('vb,bij->vij', W, A2) @ np.linalg.inv(np.einsum('vb,bij->vij', W, A1)); Q2 = np.einsum('vij,vj->vi', X, np.c_[Q, np.ones(len(Q))])[:, :3]; N = turn(hf.octd(d['N'][hv]), -hf.OPEN, 1); N = np.einsum('vji,vj->vi', np.linalg.inv(X[:, :3, :3]), N); N /= np.linalg.norm(N, axis=1, keepdims=True)
    print('手離底稿最遠 %.2f mm，手指搬動最多 %.0f mm' % (max(far) * 1000, np.linalg.norm(Q2 - Q, axis=1).max() * 1000)); d['N'] = d['N'].copy(); d['N'][hv] = hf.octe(turn(N, hf.OPEN, 1)); P2 = P.copy(); P2[hv] = turn(Q2, hf.OPEN)
    lo2, hi2 = np.minimum(P2.min(0), lo), np.maximum(P2.max(0), lo + sz); g['lo'] = np.round(lo2, 6).tolist(); g['sz'] = np.round(hi2 - lo2, 6).tolist(); d['P'] = np.clip(np.round((P2 - np.array(g['lo'])) / np.array(g['sz']) * mx), 0, mx).astype(int)
    wr = r.at('wrist.L'); C = []
    for f in (2, 3, 4, 5): n = 'finger%d-2.L' % f; a, b = r.at(n), r.at(n, 'tail'); m = a * .45 + b * .55; dd = unit(b - a); pc = (r.at('finger%d-1.L' % f) + wr) / 2; u = unit((pc - m) - dd * ((pc - m) @ dd)); C.append(m + u * .0095)
    return turn(np.array(C), hf.OPEN)
if __name__ == '__main__':
    old = json.load(open(sys.argv[1])); D_ = hf.unpack(old); print(np.round(grip(old['g'][0], D_[0]), 4).tolist())
