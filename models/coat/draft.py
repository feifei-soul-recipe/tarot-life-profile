"""大衣的紙樣（公尺）。u 橫、v 直；v = 0 是下襬，往上。每一片記著邊界分成哪幾段，車在一起的兩段取一樣多的點"""
import numpy as np, math
L = 1.015                                                             # 後領中心到下襬
SC, WA = .784, .625                                                   # 袖襱底、腰線
def bez(*P, n=60):
    P = np.array(P, float); t = np.linspace(0, 1, n)[:, None]; m = len(P) - 1; return sum(math.comb(m, k) * (1 - t) ** (m - k) * t ** k * P[k] for k in range(m + 1))
def path(P, n=200):
    """通過每一點的平滑曲線（弦長參數的 Catmull-Rom / 自然樣條）"""
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(d, P, bc_type='natural')(np.linspace(0, d[-1], n))
def length(c): return np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
def arc(c, s):
    """曲線上，走了 s（0 到 1）那麼多的點"""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; d /= d[-1]; return np.stack([np.interp(s, d, c[:, k]) for k in range(c.shape[1])], 1)
def cut(c, a, b, n=120): return arc(c, np.linspace(a, b, n))

EXT, VENT = .046, .345                                                # 後開衩：往旁邊多出來多少、開到多高
LAP = .078                                                            # 前襟超過前中心多少（雙排扣）
# ---- 後片（從後中心往旁邊）
NB, SB, UB = (.088, L + .024), (.205, L - .015), (.281, SC)
back = dict(
    neck=bez((0, L), (.045, L), (.072, L + .004), NB),
    shoulder=bez(NB, (.155, L + .002), SB),
    armhole=path([SB, (.199, L - .078), (.194, L - .130), (.204, SC + .050), (.233, SC + .013), UB]),
    side=path([UB, (.281, WA + .02), (.289, .50), (.309, .25), (.331, .004)]),
    hem=path([(.331, .004), (.19, .0005), (.0, .0)]),
    cb=path([(0, 0), (0, .16), (0, VENT)], 60), cbtop=path([(0, VENT), (.010, WA), (.004, .80), (0, L)]))
# ---- 前片（從前中心往旁邊；前中心再過去 LAP 是門襟的邊）
NF, SF, UF = (.090, L + .034), (.203, L - .002), (.264, SC)
front = dict(
    shoulder=bez(SF, (.156, L + .017), NF),
    neck=bez(NF, (.086, L - .040), (.050, L - .072), (0, L - .074), (-LAP, L - .080)),
    edge=path([(-LAP, L - .080), (-LAP, .50), (-LAP, -.002)]),
    hem=path([(-LAP, -.002), (.10, -.001), (.320, .004)]),
    side=path([(.320, .004), (.296, .25), (.273, .50), (.259, WA + .02), UF]),
    armhole=path([UF, (.219, SC + .012), (.189, SC + .046), (.178, SC + .098), (.186, L - .072), SF]))
# ---- 袖子：大袖（外面）、小袖（裡面）。v = 0 是袖襱底那條線，往下是負的
bl, fl_ = length(back['armhole']), length(front['armhole']); BN, FN = .100 / bl * 1.10, .058 / fl_ * 1.18     # 袖子的兩條縫接到袖襱的哪裡（從袖襱底往上量，佔全長幾成）
A_b = back['armhole'][::-1]; A_f = front['armhole']                     # 都從袖襱底往上
low_b, low_f = cut(A_b, 0, BN), cut(A_f, 0, FN); up_b, up_f = cut(A_b, BN, 1), cut(A_f, FN, 1)
CAP, ELB = .168, -.125
CUFFS = dict(L=-.356, R=-.367)                                         # 袖長：左手垂著提袋子，右手彎著撐傘，袖口都停在手腕外面一點
def axis(v):
    """袖子的中線：手肘以下往前彎"""
    v = np.asarray(v, float); t = np.clip((ELB + .06 - v) / .12, 0, 1); s = np.maximum(ELB - v, 0); return -np.where(v > ELB, 0.0, 0) - math.tan(math.radians(15)) * (np.where(t < 1, .06 * t * t, s))
def sleeve(CUFF):
    us = np.r_[np.c_[-(UF[0] - low_f[::-1, 0]), low_f[::-1, 1] - SC], np.c_[(UB[0] - low_b[1:, 0]), low_b[1:, 1] - SC]]      # 小袖的上緣：照著袖襱的下半描下來
    f0, b0 = us[0], us[-1]; W = b0[0] - f0[0]
    # 大袖的上緣：中間高，兩邊落到同樣的高度；長度比袖襱多一點（吃勢），袖山才會鼓起來
    want = length(up_f) + length(up_b); ease = .030; lo, hi = .16, .34
    for _ in range(40):
        w = (lo + hi) / 2; p, q = np.array([-w * .47, f0[1]]), np.array([w * .53, b0[1]]); top = np.array([-.004, CAP]); c = np.r_[bez(p, (p[0] + .014, f0[1] + .055), (p[0] + .052, CAP - .004), (top[0] - .030, CAP), top), bez(top, (top[0] + .040, CAP), (q[0] - .050, CAP - .010), (q[0] - .016, b0[1] + .040), q)[1:]]
        if length(c) < want + ease: lo = w
        else: hi = w
    ts = c; m = 59; wt = q[0] - p[0]
    def edges(top_f, top_b, cuff_w, cen):
        """從上緣兩端往下到袖口的兩條縫"""
        n = 160; vf = np.linspace(top_f[1], CUFF - .004, n); vb = np.linspace(top_b[1], CUFF + .010, n); a = lambda v: axis(v)
        k = lambda v, t0: np.clip((t0 - v) / (t0 - CUFF), 0, 1); hw = cuff_w / 2; sm = lambda t: t * t * (3 - 2 * t) * .35 + t * .65
        lf = top_f[0] + (cen - hw - top_f[0]) * sm(k(vf, top_f[1])) + a(vf) + .006 * np.sin(np.pi * k(vf, top_f[1])); lb = top_b[0] + (cen + hw - top_b[0]) * sm(k(vb, top_b[1])) + a(vb) + .010 * np.sin(np.pi * k(vb, top_b[1])) ** 2; return np.c_[lf, vf], np.c_[lb, vb]
    tf, tb = edges(ts[0], ts[-1], .166, .004); uf, ub = edges(us[0], us[-1], .122, .010)
    return dict(cap_f=ts[:m + 1], cap_b=ts[m:], back=tb, cuff=np.array([arc(np.array([tb[-1], tf[-1]]), np.array([s]))[0] for s in np.linspace(0, 1, 30)]), front=tf[::-1]), dict(low_f=us[:120], low_b=us[119:], back=ub, cuff=np.array([ub[-1] + (uf[-1] - ub[-1]) * s for s in np.linspace(0, 1, 30)]), front=uf[::-1])
SL = {s: sleeve(v) for s, v in CUFFS.items()}; top, under = SL['R']
def pieces():
    """每一片：依照順序圍一圈的邊 {名字: 曲線}"""
    P = {}
    lo_a = cut(back['armhole'], 0, 1 - BN), cut(back['armhole'], 1 - BN, 1); fa = cut(front['armhole'], 0, FN), cut(front['armhole'], FN, 1)
    ve = path([(0, VENT + .028), (-EXT * .5, VENT + .010), (-EXT, VENT - .006)], 20); vl = path([(-EXT, VENT - .006), (-EXT, .16), (-EXT, 0)], 60); vh = path([(-EXT, 0), (-EXT / 2, 0), (0, 0)], 12); cbt = path([(0, L), (.004, .80), (.010, WA), (.002, VENT + .10), (0, VENT + .028)])
    P['B'] = dict(neck=back['neck'], shoulder=back['shoulder'], arm_u=lo_a[0], arm_l=lo_a[1], side=back['side'], hem=np.r_[back['hem'], vh[::-1][1:]], vent=vl[::-1], ventt=ve[::-1], cb=cbt[::-1])
    P['F'] = dict(shoulder=front['shoulder'], neck=front['neck'], edge=front['edge'], hem=front['hem'], side=front['side'], arm_l=fa[0], arm_u=fa[1])
    for s, (t, u) in SL.items(): P['T' + s] = dict(cap_f=t['cap_f'], cap_b=t['cap_b'], back=t['back'], cuff=t['cuff'], front=t['front']); P['U' + s] = dict(low_f=u['low_f'], low_b=u['low_b'], back=u['back'], cuff=u['cuff'], front=u['front'])
    return {**{k + s: P[k] for k in 'BF' for s in 'LR'}, **{k: v for k, v in P.items() if len(k) == 2}}
if __name__ == '__main__':
    import cv2
    print('袖襱 後 %.3f 前 %.3f；袖山 %.3f 對 %.3f；小袖上緣 %.3f 對 %.3f' % (bl, fl_, length(top['cap_f']) + length(top['cap_b']), length(up_f) + length(up_b), length(under['low_f']) + length(under['low_b']), length(low_f) + length(low_b)))
    print('大袖寬 %.3f 小袖寬 %.3f；縫 前 %.3f / %.3f 後 %.3f / %.3f；側縫 %.3f / %.3f；肩 %.3f / %.3f' % (top['cap_b'][-1, 0] - top['cap_f'][0, 0], under['low_b'][-1, 0] - under['low_f'][0, 0], length(top['front']), length(under['front']), length(top['back']), length(under['back']), length(back['side']), length(front['side']), length(back['shoulder']), length(front['shoulder'])))
    S = 900; I = np.full((1180, 1500, 3), 250, np.uint8); X = dict(BL=(80, 1080), FL=(560, 1080), TL=(1010, 480), UL=(1300, 480), TR=(1010, 980), UR=(1300, 980)); col = [(200, 60, 40), (40, 140, 40), (30, 60, 220), (180, 40, 180), (20, 150, 200), (120, 120, 20), (60, 60, 60), (0, 120, 255), (200, 0, 100)]
    for k, p in ((k, p) for k, p in pieces().items() if k in X):
        for j, (n, c) in enumerate(p.items()): q = np.c_[X[k][0] + c[:, 0] * S, X[k][1] - c[:, 1] * S]; cv2.polylines(I, [q.round().astype(np.int32)], False, col[j % 9], 2, cv2.LINE_AA); m = q[len(q) // 2]; cv2.putText(I, n, (int(m[0]) + 4, int(m[1])), 0, .5, col[j % 9], 1, cv2.LINE_AA)
    cv2.imwrite('pattern.png', I)
