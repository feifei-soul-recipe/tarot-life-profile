"""撐傘的人垂著的那隻手：手腕、手掌不動，手指和拇指重擺成放鬆的樣子"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from head import *
D = HERE + '/'
from scipy.optimize import minimize
from mats import *
ANG = {2: (12, 33, 44, 1.5), 3: (17, 41, 52, 0), 4: (21, 47, 58, -1.5), 5: (23, 49, 60, -5)}      # 三節各往手心彎幾度（從手掌的方向算起）、往旁邊張開幾度
THUMB = dict(rad=.016, palm=.017, along=-.016)
def relax(r, s='L', ang=ANG, th=THUMB):
    J = r.B; W = 'wrist.' + s; k = 1 if s == 'R' else -1; h0 = lambda n: J[n + s]['head']
    for f in (1, 2, 3, 4, 5):
        for i in (1, 2, 3): r.rot.pop('finger%d-%d.%s' % (f, i, s), None)
    axes = lambda w, i, m, l: (lambda al, p: (al, p, np.cross(p, al) * k))(unit(m - w), unit(np.cross(i - w, l - w) * k)); A0 = axes(J[W]['head'], h0('finger2-1.'), h0('finger3-1.'), h0('finger5-1.')); A1 = axes(r.at(W), *(r.at(n + s) for n in ('finger2-1.', 'finger3-1.', 'finger5-1.')))
    side = lambda A: A[2] * (1 if A[2] @ ((h0('finger2-1.') - h0('finger5-1.')) if A is A0 else (r.at('finger2-1.' + s) - r.at('finger5-1.' + s))) > 0 else -1)
    s0, s1 = side(A0), side(A1); orth = lambda al, p: unit(al - p * (al @ p)); l0, l1 = orth(A0[0], A0[1]), orth(A1[0], A1[1])
    for f, (a, b_, c, lat) in ang.items():
        for i, q in enumerate((a, b_, c)):
            n = 'finger%d-%d.%s' % (f, i + 1, s); d0 = unit(J[n]['tail'] - J[n]['head']); t, u = math.radians(q), math.radians(lat); d1 = l1 * math.cos(t) * math.cos(u) + A1[1] * math.sin(t) + s1 * math.cos(t) * math.sin(u); set_glob(r, n, frame(d1, s1) @ frame(d0, s0).T)
            if '-v' in sys.argv: print(n, '原本 彎 %.0f 側 %.0f' % (math.degrees(math.atan2(d0 @ A0[1], d0 @ l0)), math.degrees(math.atan2(d0 @ s0, d0 @ l0))))
    W = 'wrist.' + s; k = 1 if s == 'R' else -1; I1, I2, M1, L1 = (r.at(n + s) for n in ('finger2-1.', 'finger2-2.', 'finger3-1.', 'finger5-1.')); al = unit(I2 - I1); palm = unit(np.cross(I1 - r.at(W), L1 - r.at(W)) * k); rad = unit((I1 - L1) - al * ((I1 - L1) @ al)); T = I2 + rad * th['rad'] + palm * th['palm'] + al * th['along']
    b = ['finger1-%d.%s' % (i, s) for i in (1, 2, 3)]; e = np.eye(3); d1 = unit(r.B[b[0]]['tail'] - r.B[b[0]]['head']); ax = unit(np.cross(d1, unit(r.B['finger2-1.' + s]['head'] - r.B[b[0]]['head'])))
    def put(x): r.rot[b[0]] = rotm(e[0], x[0]) @ rotm(e[1], x[1]) @ rotm(e[2], x[2]); r.rot[b[1]] = rotm(ax, x[3]); r.rot[b[2]] = rotm(ax, x[4])
    def cost(x):
        put(x); p = r.at(b[2], 'tail'); return ((p - T) ** 2).sum() * 2e4 + 6e-4 * (np.array(x[:3]) ** 2).sum() * .5 + 2e-3 * ((x[3] - 6) ** 2 + (x[4] - 8) ** 2)
    best = min((minimize(cost, x0, method='Powell', options=dict(maxiter=500, xtol=.05, ftol=1e-6)) for x0 in ([0, 0, 0, 6, 8], [15, 0, 0, 6, 8], [-15, 0, 10, 6, 8], [0, 15, -10, 6, 8])), key=lambda q: q.fun); put(best.x); return best, T
if __name__ == '__main__':
    import json, base64
    reset(); V, F, G, r = pose_all(); hw = r.W[:, [k for k, n in enumerate(r.names) if n.startswith(('wrist', 'metacarpal', 'finger')) and n.endswith('.L')]].sum(1); hand = [f for f, g in zip(F, G) if g == 'body' and all(hw[i] > .30 for i in f)]; sk = quick('skin', '#c9a58c', .5); wo = quick('wool', '#5a616c')
    j = json.load(open('out/m/man.json')); raw = base64.b64decode(j['b']); g = j['g'][0]; P = np.frombuffer(raw, '<u2', g['P'][1], g['P'][0]).reshape(-1, 3) / 65535 * np.array(g['sz']) + np.array(g['lo']); I = np.frombuffer(raw, '<u2', g['I'][1], g['I'][0]).reshape(-1, 3).astype(int); z = np.load('cuff.npz'); keep = z['body'] != 15; mesh('coat', P, [tuple(int(i) for i in t) for t in I[keep]], wo, True)
    if sys.argv[1] == 'old': pass
    else: best, T = relax(r); print('拇指', round(best.fun, 3), np.round(best.x))
    H = r.pose(); mesh('hand', H, hand, sk, True, True); q = H[sorted({i for f in hand for i in f})]; print('手的範圍', np.round(q.min(0), 3), np.round(q.max(0), 3)); shot(D + sys.argv[2], (.235, .775, .055), [(1, .05, .05), (.15, .05, -1), (-.35, .05, 1), (.8, .1, .8)], .26, size=430, spp=12)
