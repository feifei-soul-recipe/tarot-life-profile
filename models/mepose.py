"""第一夜最後，鏡子裡捧著碗的人：姿勢。兩隻手從旁邊托著碗，手指照著碗的弧度一根一根貼上去；低著頭看湯"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from head import *
from scipy.optimize import minimize
D = HERE + '/'; FOOT = .918; BOWL = np.array([0, .258 + FOOT, .238])       # 碗底的中心（身體的座標：腳在 0）
PRO = np.array([(.0325, .000), (.0385, .006), (.0420, .012), (.0471, .018), (.0560, .024), (.0610, .030), (.0642, .036), (.0670, .042), (.0698, .048), (.0729, .054), (.0755, .060), (.0764, .068)])
def sd(P):
    """點到碗外面的距離（外面是正的）"""
    P = np.atleast_2d(P) - BOWL; q = np.stack([np.hypot(P[:, 0], P[:, 2]), P[:, 1]], 1); L = np.vstack([[0, .0], PRO]); a, b = L[:-1], L[1:]; ab = b - a; t = np.clip(((q[:, None] - a) * ab).sum(2) / (ab * ab).sum(1), 0, 1); d = np.linalg.norm(q[:, None] - (a + ab * t[..., None]), axis=2).min(1); ins = (q[:, 0] < np.interp(q[:, 1], PRO[:, 1], PRO[:, 0])) & (q[:, 1] > 0) & (q[:, 1] < .068); return np.where(ins, -d, d)
def pose_me(cache=D + 'pose_me.pkl'):
    import pickle
    V, F, G = human(SOMEONE, 1.63); r = Rig(V)
    if os.path.exists(cache): r.rot = pickle.load(open(cache, 'rb')); return V, F, G, r
    for a, d in (('L', 1), ('R', -1)): r.set('upperleg01.' + a, 'z', -d * 4.6); r.set('foot.' + a, 'z', d * 3.5); r.set('clavicle.' + a, 'z', d * 2); r.set('clavicle.' + a, 'y', -d * 5)
    r.set('spine02', 'x', 4); r.set('spine01', 'x', 3); r.set('neck01', 'x', 13); r.set('head', 'x', 13)
    for s, k in (('L', 1), ('R', -1)):
        ph = math.radians(-34); rad = np.array([math.cos(ph) * k, 0, math.sin(ph)]); tan = np.array([-math.sin(ph) * k * .0 - math.sin(ph) * -k * 0, 0, 0]); along = unit(np.array([k * .34 * -1 * .55, -.10, .95])); palm = unit(np.array([-k * .86, .46, .10])); h = .034 + (.002 if k > 0 else -.002); R = np.interp(h, PRO[:, 1], PRO[:, 0]); C = BOWL + rad * (R + .016) + np.array([0, h - .006, 0]); w = C - along * .078 - palm * .002
        for f in (2, 3, 4, 5): curl(r, s, f, (20, 25, 15))
        for _ in range(4):
            ik(r, s, w, (k * .80, -.95, -.55)); twist(r, s, along, palm); m = np.mean([r.at('finger%d-1.%s' % (i, s)) for i in (2, 3, 4, 5)] + [r.at('wrist.' + s)] * 2, 0) + palm * .012; w = w + (C - along * .006 - m) * .9
        for f, r0 in ((2, .0083), (3, .0086), (4, .0082), (5, .0074)):
            B = ['finger%d-%d.%s' % (f, i, s) for i in (1, 2, 3)]
            def cost(x):
                curl(r, s, f, (x[0], x[1], x[2]), x[3]); q = [r.at(B[1]), r.at(B[2]), r.at(B[2], 'tail')]; q = np.array(q + [(q[0] + q[1]) / 2, (q[1] + q[2]) / 2]); e = sd(q) - np.array([r0 * 1.12, r0 * 1.02, r0 * .86, r0 * 1.05, r0 * .92]); return (np.where(e < 0, e * 1.6, e) ** 2).sum() * 3e4 + ((x[2] - x[1] * .55) / 40) ** 2 * .5 + (x[3] / 12) ** 2 * .35 + sum(max(0, -v) ** 2 for v in x[:3]) * .02 + sum(max(0, v - 85) ** 2 for v in x[:3]) * .02
            b = min((minimize(cost, x0, method='Powell', options=dict(maxiter=500, xtol=.1, ftol=1e-5)) for x0 in ([15, 25, 14, 0], [35, 30, 16, 0], [5, 40, 20, 0])), key=lambda z: z.fun); cost(b.x); log(s, '手指', f, np.round(b.x, 1), round(float(b.fun), 3))
        # 拇指：搭在靠自己這一邊的碗口
        b = ['finger1-%d.%s' % (i, s) for i in (1, 2, 3)]; e3 = np.eye(3); a_ = math.radians(-62); tgt = BOWL + np.array([k * math.cos(a_) * .0775, .066, math.sin(a_) * .0775])
        def put(x):
            r.rot[b[0]] = rotm(e3[0], x[0]) @ rotm(e3[1], x[1]) @ rotm(e3[2], x[2])
            for q, a in ((b[1], x[3]), (b[2], x[4])): d0 = unit(r.B[b[0]]['tail'] - r.B[b[0]]['head']); ax = unit(np.cross(d0, unit(r.B['finger2-1.' + s]['head'] - r.B[b[0]]['head']))); r.rot[q] = rotm(ax, a)
        def cost(x):
            put(x); q = np.array([r.at(b[1]), r.at(b[2]), r.at(b[2], 'tail')]); q = np.vstack([q, (q[1] + q[2]) / 2]); e = sd(q) - np.array([.0105, .0096, .0086, .0092]); return (np.where(e < 0, e * 1.8, e * .8) ** 2).sum() * 3e4 + np.linalg.norm(q[2] - tgt) ** 2 * 1.4e4 + 1.1e-4 * (np.abs(x[:3]) ** 1.6).sum() + (max(0, -x[3]) ** 2 + max(0, -x[4]) ** 2) * .01 + (max(0, x[3] - 55) ** 2 + max(0, x[4] - 60) ** 2) * .02
        z = min((minimize(cost, x0, method='Powell', options=dict(maxiter=700, xtol=.1, ftol=1e-5)) for x0 in ([0, 0, 0, 15, 20], [20, 20, 0, 20, 25], [-20, 20, 20, 20, 25], [0, -25, 20, 10, 20], [25, -20, -20, 10, 20])), key=lambda z: z.fun); put(z.x); log(s, '拇指', np.round(z.x, 1), round(float(z.fun), 3))
    pickle.dump(r.rot, open(cache, 'wb')); return V, F, G, r
def bowl(mat): return lathe('bowl', [(0, .008), (.030, .008), (.0325, .000), *[tuple(p) for p in PRO], (.0755, .0705), (.0735, .069), (.066, .046), (.050, .024), (.020, .014), (0, .013)], tuple(BOWL), 48, mat)
if __name__ == '__main__':
    reset(); V, F, G, r = pose_me(); P = r.pose(); bf = [f for f, g in zip(F, G) if g == 'body']; m1, m2 = Mat('s'), Mat('b'); m1.done(col='#c9a58c', rough=.5); m2.done(col='#8a8f86', rough=.35); o = mesh('b', P, bf, m1.m, True, True); bowl(m2.m); mod(o, 'SUBSURF', levels=1, render_levels=1); n = sys.argv[1]
    shot(D + n, tuple(BOWL + [0, .02, 0]), [(.0, .25, 1), (.9, .25, .5), (.0, 1, .25), (-.2, -.7, 1)], .52, size=430, spp=12); shot(D + n + 'w', (0, 1.15, 0), [(0, .1, 1), (1, .1, .15)], 1.7, size=430, spp=12)
