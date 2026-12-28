"""人體底稿：MakeHuman 的基本網格（CC0），調成一般身高的年輕人，再擺姿勢。
   長度換成公尺；x 是這個人的左邊、y 朝上、z 朝前。"""
import os, json, math, numpy as np
D = os.environ.get('MAKEHUMAN', 'makehuman/data') + '/'

def _obj():
    V, F, G, g = [], [], [], None
    for l in open(D + '3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f '): F.append([int(x.split('/')[0]) - 1 for x in l.split()[1:]]); G.append(g)
    return np.array(V), F, G
def _target(name):
    i, d = [], []
    for l in open(D + 'targets/' + name + '.target'):
        if l[:1] in '#\n' or not l.strip(): continue
        a = l.split(); i.append(int(a[0])); d.append([float(x) for x in a[1:4]])
    return np.array(i, int), np.array(d, float).reshape(-1, 3)

def human(mix, height=None):
    """mix：{檔名: 比重}。回傳 (頂點, 面, 每一面是哪個部分)"""
    V, F, G = _obj()
    for k, w in mix.items(): i, d = _target(k); V[i] += d * w
    V *= .1; body = sorted({i for f, g in zip(F, G) if g == 'body' for i in f}); lo, hi = V[body, 1].min(), V[body, 1].max()
    if height: V *= height / (hi - lo); lo = V[body, 1].min()
    V[:, 1] -= lo; return V, F, G

class Rig:
    def __init__(s, V):
        j = json.load(open(D + 'rigs/default.mhskel')); s.V = V; s.J = {k: V[v].mean(0) for k, v in j['joints'].items()}; s.B = {}
        for n, b in j['bones'].items(): s.B[n] = dict(head=s.J[b['head']], tail=s.J[b['tail']], parent=b['parent'])
        w = json.load(open(D + 'rigs/default_weights.mhw'))['weights']; s.names = list(s.B); s.W = np.zeros((len(V), len(s.names)))
        for n, l in w.items():
            if n in s.names: a = np.array(l); s.W[a[:, 0].astype(int), s.names.index(n)] = a[:, 1]
        t = s.W.sum(1, keepdims=True); s.free = t[:, 0] == 0; s.W /= np.maximum(t, 1e-9); s.rot = {}; o = []; seen = set()
        def go(n):
            if n in seen: return
            if s.B[n]['parent']: go(s.B[n]['parent'])
            seen.add(n); o.append(n)
        for n in s.names: go(n)
        s.order = o
    def set(s, bone, axis, deg):
        """在世界的方向上，繞著骨頭的根部轉（接在原本的轉動後面）"""
        a = np.asarray({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis, float); a = a / np.linalg.norm(a); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; s.rot[bone] = R @ s.rot.get(bone, np.eye(3)); return s
    def mats(s, k=1.0):
        """k：0 是原本的姿勢，1 是擺好的姿勢，中間慢慢過去"""
        M = {}
        for n in s.order:
            b = s.B[n]; R = s.rot.get(n, np.eye(3)); R = _part(R, k) if k < 1 else R; h = b['head']; L = np.eye(4); L[:3, :3] = R; L[:3, 3] = h - R @ h; M[n] = (M[b['parent']] if b['parent'] else np.eye(4)) @ L
        return M
    def pose(s, k=1.0, V=None):
        M = s.mats(k); A = np.stack([M[n] for n in s.names]); V = s.V if V is None else V; P = np.c_[V, np.ones(len(V))]; Q = np.einsum('vb,bij,vj->vi', s.W, A[:, :3], P); Q[s.free] = V[s.free]; return Q
    def at(s, bone, end='head', k=1.0): M = s.mats(k)[bone]; return (M @ np.r_[s.B[bone][end], 1])[:3]
def _part(R, k):
    a = math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if a < 1e-6: return np.eye(3)
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * math.sin(a)); t = a * k; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K

F_, M_ = 'macrodetails/universal-female-young-averagemuscle-averageweight', 'macrodetails/universal-male-young-averagemuscle-averageweight'
SOMEONE = {F_: .72, M_: .28, 'macrodetails/asian-female-young': .72, 'macrodetails/asian-male-young': .28}      # 看不出來是誰的一個人

# ---------- 擺姿勢 ----------
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def frame(a, b):
    """x 沿著 a，y 盡量靠近 b"""
    x = unit(a); y = unit(b - x * (np.asarray(b) @ x)); return np.stack([x, y, np.cross(x, y)], 1)
def glob(r, bone): return r.mats()[bone][:3, :3]
def set_glob(r, bone, R):
    """讓這根骨頭在世界裡轉成 R（相對於原本的姿勢）"""
    p = r.B[bone]['parent']; r.rot[bone] = (glob(r, p) if p else np.eye(3)).T @ R
def ik(r, s, wrist, elbow):
    """手臂：手腕到 wrist，手肘朝 elbow 那個方向彎"""
    U, L, W = 'upperarm01.' + s, 'lowerarm01.' + s, 'wrist.' + s; r.rot.pop(U, None); r.rot.pop(L, None); S = r.at(U); a = np.linalg.norm(r.B[L]['head'] - r.B[U]['head']); b = np.linalg.norm(r.B[W]['head'] - r.B[L]['head']); T = np.asarray(wrist, float); d = T - S; D = min(np.linalg.norm(d), (a + b) * .999); x = unit(d); h = (a * a - b * b + D * D) / (2 * D); k = math.sqrt(max(0, a * a - h * h)); y = unit(np.asarray(elbow) - x * (np.asarray(elbow) @ x)); E = S + x * h + y * k; T = S + x * D
    # 上臂：骨頭的方向對準，手肘彎的平面也對準
    u0, l0 = r.B[L]['head'] - r.B[U]['head'], r.B[W]['head'] - r.B[L]['head']; F0, F1 = frame(u0, np.cross(np.cross(u0, l0), u0)), frame(E - S, np.cross(np.cross(E - S, T - E), E - S)); set_glob(r, U, F1 @ F0.T); G0, G1 = frame(l0, np.cross(np.cross(u0, l0), l0)), frame(T - E, np.cross(np.cross(E - S, T - E), T - E)); set_glob(r, L, G1 @ G0.T); return S, E, T
def twist(r, s, along, palm):
    """手掌：along 是手指根的方向，palm 是手心朝哪裡。轉動分給前臂一半，才不會像擰毛巾"""
    W = 'wrist.' + s; J = r.B; a0 = J['finger3-1.' + s]['head'] - J[W]['head']; n0 = np.cross(J['finger2-1.' + s]['head'] - J[W]['head'], J['finger5-1.' + s]['head'] - J[W]['head']) * (1 if s == 'R' else -1); F0, F1 = frame(a0, n0), frame(along, palm); R = F1 @ F0.T; r.rot.pop('lowerarm02.' + s, None); g = glob(r, 'lowerarm01.' + s); ax = unit(g @ (J[W]['head'] - J['lowerarm02.' + s]['head'])); rel = R @ g.T; q = 2 * math.atan2(unit_quat(rel)[1:] @ ax, unit_quat(rel)[0]); q = (q + math.pi) % (2 * math.pi) - math.pi; r.rot['lowerarm02.' + s] = g.T @ rotm(ax, math.degrees(q * .6)) @ g; set_glob(r, W, R)
def rotm(a, deg): a = unit(a); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def unit_quat(R):
    from scipy.spatial.transform import Rotation as Q
    q = Q.from_matrix(R).as_quat(); return np.array([q[3], q[0], q[1], q[2]])
def curl(r, s, f, angles, spread=0):
    """第 f 根手指（1 是拇指）往手心彎：三節各彎幾度"""
    J = r.B; W = 'wrist.' + s; k = 1 if s == 'R' else -1; n0 = unit(np.cross(J['finger2-1.' + s]['head'] - J[W]['head'], J['finger5-1.' + s]['head'] - J[W]['head']) * k); 
    for i, a in enumerate(angles):
        b = 'finger%d-%d.%s' % (f, i + 1, s); d = unit(J[b]['tail'] - J[b]['head']); ax = unit(np.cross(d, n0)); R = rotm(ax, a)
        if i == 0 and spread: R = rotm(n0, spread) @ R
        r.rot[b] = R

def carry(r, k=1.0):
    """撐著傘走路：右手在胸前握著傘柄，左手自然垂著"""
    top, down = np.array([-.070, 1.755, .155]), unit([-.0645, -.978, .199]); grip = top + down * .585; r.grip = (top, down)
    r.set('clavicle.R', 'z', 3); ik(r, 'R', grip + np.array([-.060, -.022, -.050]), (-.55, -.75, -.5)); twist(r, 'R', (.30, .05, .95), (.93, .05, -.35))
    ik(r, 'L', np.array([.235, .848, .050]), (.35, .1, -1)); twist(r, 'L', (-.02, -.98, .17), (-.95, 0, -.25)); return r

def grip_thumb(r, s, C, D, rad, up=.020):
    """拇指扣住一根棍子：C 棍子上的一點（食指旁邊）、D 棍子的方向（朝拇指那一頭）、rad 半徑"""
    from scipy.optimize import minimize
    b = ['finger1-%d.%s' % (i, s) for i in (1, 2, 3)]; D = unit(D); W = 'wrist.' + s; f = r.at('finger2-2.' + s) - C; f = f - D * (f @ D); f = unit(f); palm = unit(r.at('finger3-1.' + s) - r.at(W)); e = [np.eye(3)[i] for i in range(3)]
    def put(x):
        for q in b: r.rot.pop(q, None)
        r.rot[b[0]] = rotm(e[0], x[0]) @ rotm(e[1], x[1]) @ rotm(e[2], x[2])
        for q, a in ((b[1], x[3]), (b[2], x[4])):
            d0 = unit(r.B[q]['tail'] - r.B[q]['head']); d1 = unit(r.B[b[0]]['tail'] - r.B[b[0]]['head']); ax = unit(np.cross(d1, unit(r.B['finger2-1.' + s]['head'] - r.B[b[0]]['head']))); r.rot[q] = rotm(ax, a)
    side = np.cross(D, f); tip = C + D * up + f * (rad + .008) * .35 - side * 0
    def cost(x):
        put(x); T, M = r.at(b[2], 'tail'), r.at(b[2]); k = 0
        for p, g in ((T, .0085), (M, .0095)): q = p - C; h = q - D * (q @ D); k += (np.linalg.norm(h) - rad - g) ** 2 * 3e4
        q = T - C; h = q - D * (q @ D); k += ((q @ D) - up) ** 2 * 1.2e4 + (1 - unit(h) @ unit(f * .8 + palm * .25)) * 1.2; return k + 1.2e-4 * (np.abs(x) ** 1.6).sum() * .1
    best = min((minimize(cost, x0, method='Powell', options=dict(maxiter=600, xtol=.05, ftol=1e-5)) for x0 in ([0, 0, 0, 15, 20], [20, 20, 0, 20, 25], [-20, 20, 20, 20, 25], [0, -25, 20, 10, 20])), key=lambda q: q.fun); put(best.x); return best
def hold(r, s, C, D, along, palm, curls=((62, 78, 45),) * 4, elbow=(-.55, -.75, -.5), rad=.0106, up=.020):
    """整隻手握住棍子：先擺好手腕的方向，再把拳頭中間對準棍子"""
    w = np.asarray(C, float) - unit(along) * .075
    for i, c in zip((2, 3, 4, 5), curls): curl(r, s, i, c)
    for _ in range(5):
        ik(r, s, w, elbow); twist(r, s, along, palm); m = np.mean([(r.at('finger%d-1.%s' % (i, s)) + r.at('finger%d-3.%s' % (i, s)) + r.at('finger%d-2.%s' % (i, s)) + r.at('finger%d-3.%s' % (i, s), 'tail')) / 4 for i in (2, 3, 4, 5)], 0); w = w + (C - m)
    ci = r.at('finger2-2.' + s); c2 = np.asarray(C) + unit(D) * ((ci - C) @ unit(D)); return grip_thumb(r, s, c2, D, rad, up)
