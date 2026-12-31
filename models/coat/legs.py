"""走路時，褲子離大衣還有多遠：python legs.py coat.json man.json poses.json
把大衣和兩隻腳照網站的算法擺好（COAT 那一支 VS_MAN），量大衣的每一點離腿的表面多遠；負的就是腿戳到外面"""
import sys, json, os, numpy as np
sys.dont_write_bytecode = True; sys.path[:0] = [(lambda h: h + d)(os.path.dirname(os.path.abspath(__file__))) for d in ('/../walk', '/..', '')]
import coat as W, unpk; W.hf = unpk
from coat import ss, mix, bend, turn, ry, leg
from mathutils.bvhtree import BVHTree
def coatpose(M, q, back=False):
    """VS_MAN 的 COAT 版：L = (左手臂, 舉著的那隻手臂)"""
    P, L, R_ = M['P'], M['L'][:, 0], M['L'][:, 1]; r, c, h, o = q['root'], q['chest'], q['head'], q['o']; hem = -.6 * (r['yaw'] - o[2]); p = P.copy(); w = np.clip((.93 - p[:, 1]) / .56, 0, 1) ** 2; p[:, 2] -= hem * p[:, 0] * w; p[:, 0] += hem * p[:, 2] * w
    A = q['flare']; d = np.maximum(.90 - P[:, 1], 0); t = np.clip(d / .18, 0, 1); H = .18 * (t ** 3 - .5 * t ** 4) + np.maximum(d - .18, 0); s = ss(-.040, .045, P[:, 0]); b = ss(.09, -.09, P[:, 2]); e = mix(1, .5, ss(.14, .26, abs(P[:, 0]))); f = (mix(A[3], A[1], s) * (1 - b) - mix(A[2], A[0], s) * b) * e * (L <= .01)
    p[:, 2] += np.sin(f) * H; p[:, 1] += (1 - np.cos(f)) * H; p[:, 0] *= 1 - .9 * (1 - np.cos(f)) * np.clip(H / .3, 0, 1)
    p = bend(p, 1.075, -.012, q['arm'][1] * ss(1.125, 1.02, P[:, 1]) * L); p = bend(p, 1.330, -.030, q['arm'][0] * L); t = q['arm'][2] * L; X, Y = p[:, 0] - .165, p[:, 1] - 1.330; p[:, 0] = .165 + X * np.cos(t) - Y * np.sin(t); p[:, 1] = 1.330 + X * np.sin(t) + Y * np.cos(t)
    k = np.maximum.reduce([ss(.95, 1.28, P[:, 1]), ss(0, .5, L), R_])
    p = turn(p, [0, 1.45, .03], [h['pitch'] - c['pitch'], c['yaw'] - h['yaw'], h['roll'] - c['roll']], ss(1.42, 1.50, P[:, 1])); p = turn(p, [0, 1, 0], [c['pitch'] - r['pitch'], r['yaw'] - c['yaw'], c['roll'] - r['list']], k); p = turn(p, [0, .88, 0], [r['pitch'], 0, r['list']], ss(.50, .88, P[:, 1]))
    return (p + [0, r['y'] - .88, 0]) @ ry(-r['yaw']).T + [r['x'], 0, r['z']], f
def gap(M, LG, q, sel, near=.12):
    """每一點離最近的腿面多遠（外面是正的）、腿面往外的方向"""
    C, f = coatpose(M, q); D = np.full(len(C), near); G = np.zeros((len(C), 3)); I = LG['I']
    for i, sd in enumerate((1, -1)):
        V = leg(LG, q['feet'][i], sd); T = BVHTree.FromPolygons(V.tolist(), (I if sd > 0 else I[:, ::-1]).tolist(), all_triangles=True)
        for j in sel:
            h = T.find_nearest(C[j].tolist(), near)
            if h[0] is None: continue
            v = C[j] - np.array(h[0]); s = float(v @ np.array(h[1])); d = h[3] if s >= 0 else -h[3]
            if d < D[j]: D[j] = d; G[j] = h[1]
    return C, f, D, G
if __name__ == '__main__':
    M = W.load(sys.argv[1])['coat']; LG = W.load(sys.argv[2])['leg']; Q = json.load(open(sys.argv[3])); P = M['P']; sel = np.flatnonzero((P[:, 1] < .90) & (M['L'].max(1) < .02)); print('大衣下半', len(sel), '點，最低', P[:, 1].min().round(3), '腿', len(LG['P']))
    part = [(a, b) for a in ('右', '左') for b in ('後', '前')]; res = []; worst = np.full(len(P), 1.)
    for q in Q[::int(os.environ.get('STEP', 1))]:
        C, f, D, G = gap(M, LG, q, sel); worst = np.minimum(worst, D); k = sel[np.argsort(D[sel])[:1]][0]; res.append((D[sel].min(), q['name'], int((D[sel] < 0).sum()), P[k].round(2).tolist()))
    res.sort(); print('戳得最深的姿勢'); [print('  %.0f mm  %s  %d 點  在 %s' % (d * 1000, n, c, p)) for d, n, c, p in res[:12]]; print('有戳出來的姿勢', sum(r[0] < 0 for r in res), '/', len(res))
    for y0 in np.arange(.30, .90, .08):
        s = sel[(P[sel, 1] >= y0) & (P[sel, 1] < y0 + .08)]
        if len(s): print('  高 %.2f：' % y0, ' '.join('%s%s %.0f' % (a, b, 1000 * worst[s[((P[s, 0] > 0) == (a == '右')) & ((P[s, 2] > 0) == (b == '前'))]].min(initial=1)) for a, b in part))
    np.save('worst.npy', worst)
