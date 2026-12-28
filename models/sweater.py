"""鏡子裡那個人的毛衣：從緊身衣的版型往外放，領口、下襬、袖口是緊的羅紋，中間鬆鬆的；手抬起來捧碗的時候，布自己堆出皺褶。
   python sweater.py 細分 格數 存檔名"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mepose import *
SUB, NF, OUTN = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; POSE = 44
s = reset(); V, F, G, r = pose_me()
tf = [a for a, g in zip(F, G) if g == 'helper-tights']; used = sorted({i for f in tf for i in f}); ix = {v: i for i, v in enumerate(used)}
T0 = V[used]; Wt = r.W[used]; an = [k for k, n in enumerate(r.names) if n.startswith(('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger'))]; arm = Wt[:, an].sum(1)
keep = [f for f in ([ix[i] for i in f] for f in tf) if all((T0[i][1] > .78) and T0[i][1] < 1.50 for i in f)]
u2 = sorted({i for f in keep for i in f}); jx = {v: i for i, v in enumerate(u2)}; P = T0[u2]; Fk = [[jx[i] for i in f] for f in keep]
# 下襬和領口用平的一刀切齊（原本的網格是鋸齒狀的）
from scipy.spatial import cKDTree
o = mesh('cut', P, Fk, None, world=True)
with bm(o) as b:
    for y_, up in ((.856, -1), (1.428, 1)): bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], dist=.0004, plane_co=(0, 0, y_), plane_no=(0, 0, up), clear_outer=True)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.004)
P = to_w(verts(o)); Fk = [list(p.vertices) for p in o.data.polygons]; drop(o); dd, ii = cKDTree(T0).query(P, 4); kw = 1 / np.maximum(dd, 1e-5) ** 2; kw /= kw.sum(1, keepdims=True); A = (arm[ii] * kw).sum(1)
# 袖子：沿著手臂走了多遠、繞到哪個角度（之後織紋照著它排）
def along_arm(P, sd):
    a, b, c = r.B['upperarm01.' + sd]['head'], r.B['lowerarm01.' + sd]['head'], r.B['wrist.' + sd]['head']; la, lb = np.linalg.norm(b - a), np.linalg.norm(c - b); t0 = np.clip(((P - a) @ (b - a)) / la ** 2, 0, 1); t1 = np.clip(((P - b) @ (c - b)) / lb ** 2, 0, 1.25); q0, q1 = a + (b - a) * t0[:, None], b + (c - b) * t1[:, None]; d0, d1 = np.linalg.norm(P - q0, axis=1), np.linalg.norm(P - q1, axis=1); k = d1 < d0; L = np.where(k, la + t1 * lb, t0 * la); q = np.where(k[:, None], q1, q0); ax = unit(c - a); up = unit(np.array([0, 1., 0]) - ax * ax[1]); fw = np.cross(ax, up); v = P - q; return L, np.arctan2(v @ fw, v @ up), np.linalg.norm(v, axis=1), la + lb
SL = np.zeros((len(P), 3))
for sd, sg in (('L', 1), ('R', -1)): L, an_, rr, LEN = along_arm(P, sd); m = (np.sign(P[:, 0]) == sg); SL[m] = np.stack([L, an_, rr], 1)[m]
o = mesh('sw', P, Fk, None, world=True); n = to_w(normals(o)); hem = np.exp(-(np.maximum(0, P[:, 1] - .872) / .022) ** 2) * (A < .5); cuff = np.clip((SL[:, 0] - (LEN - .062)) / .02, 0, 1) * (A > .5); ease = np.where(A > .5, .021, .032) + .010 * np.exp(-((P[:, 1] - 1.00) / .09) ** 2) * (A < .5); ease = ease * (1 - hem * .60) * (1 - cuff * .62)
OF = n * ease[:, None]; nb = [set() for _ in P]
for q in Fk:
    for a, b_ in zip(q, q[1:] + q[:1]): nb[a].add(b_); nb[b_].add(a)
for _ in range(6): OF = np.array([OF[i] * .4 + np.mean([OF[k] for k in nb[i]], 0) * .6 if nb[i] else OF[i] for i in range(len(P))])
OF = OF / np.maximum(np.linalg.norm(OF, axis=1), 1e-9)[:, None] * ease[:, None]; P2 = P + OF; set_verts(o, to_b(P2)); set_attr(o, 'arm', A * np.where(P[:, 0] > 0, 1, -1)); set_attr(o, 'rest', P); set_attr(o, 'sl', SL)
mod(o, 'SUBSURF', levels=SUB, render_levels=SUB, boundary_smooth='PRESERVE_CORNERS'); apply(o); log('毛衣', len(o.data.vertices), '點')
col = tf + [a for a, g in zip(F, G) if g == 'body' and all(V[i][1] > 1.40 or abs(V[i][0]) > .42 for i in a)]; cu = sorted({i for f in col for i in f}); cx = {v: i for i, v in enumerate(cu)}; K = 12; B = mesh('body', V[cu], [[cx[i] for i in f] for f in col], None, world=True); B.shape_key_add(name='0', from_mix=False)
for k in range(1, K + 1):
    q = B.shape_key_add(name=str(k), from_mix=False); q.data.foreach_set('co', to_b(r.pose(k / K)[cu]).ravel())
    for f, v in ((1 + (k - 1) * POSE / K, 0), (1 + k * POSE / K, 1), (1 + (k + 1) * POSE / K, 0 if k < K else 1)): q.value = v; q.keyframe_insert('value', frame=f)
for fc in B.data.shape_keys.animation_data.action.fcurves:
    for p in fc.keyframe_points: p.interpolation = 'LINEAR'
mod(B, 'COLLISION'); B.collision.thickness_outer = .006; B.collision.thickness_inner = .10; B.collision.cloth_friction = 16; B.collision.damping = .5
# 毛衣自己也跟著骨架擺姿勢：袖口、領口、下襬照著走（不然手一抬，袖子就滑到手肘），中間才交給布去算
R0, A0, S0 = attr(o, 'rest', 3), np.abs(attr(o, 'arm')), attr(o, 'sl', 3); X0 = to_w(verts(o)); dd, ii = cKDTree(T0).query(R0, 4); kw = 1 / np.maximum(dd, 1e-5) ** 2; kw /= kw.sum(1, keepdims=True); W0 = (Wt[ii] * kw[..., None]).sum(1); W0 /= W0.sum(1, keepdims=True); o.shape_key_add(name='0', from_mix=False)
for k in range(1, K + 1):
    Mk = r.mats(k / K); T_ = np.tensordot(W0, np.stack([Mk[n_] for n_ in r.names]), 1); q = o.shape_key_add(name=str(k), from_mix=False); q.data.foreach_set('co', to_b(np.einsum('nij,nj->ni', T_[:, :3, :3], X0) + T_[:, :3, 3]).ravel())
    for f, v in ((1 + (k - 1) * POSE / K, 0), (1 + k * POSE / K, 1), (1 + (k + 1) * POSE / K, 0 if k < K else 1)): q.value = v; q.keyframe_insert('value', frame=f)
for fc in o.data.shape_keys.animation_data.action.fcurves:
    for p in fc.keyframe_points: p.interpolation = 'LINEAR'

hm = (R0[:, 1] < .905) & (A0 < .5); cf = (S0[:, 0] > LEN - .058) & (A0 > .5); nk = (R0[:, 1] > 1.37) & (A0 < .5); sw = np.where(A0 > .5, .10, .16); sw = np.where(hm, .92, sw); sw = np.where(cf, .95, sw); vg = o.vertex_groups.new(name='shrink')
for i, w in enumerate(sw): vg.add([i], float(w), 'REPLACE')
pn = o.vertex_groups.new(name='pin')
pw = np.where((A0 < .5), np.maximum(np.clip((R0[:, 1] - 1.365) / .04, 0, 1), .60 * np.clip((.892 - R0[:, 1]) / .03, 0, 1)), np.clip((S0[:, 0] - (LEN - .050)) / .030, 0, 1))
for i in np.nonzero(pw > 0)[0]: pn.add([int(i)], float(pw[i]), 'REPLACE')
c = mod(o, 'CLOTH'); t = c.settings; t.quality = 6; t.mass = .42; t.air_damping = 2.2; t.tension_stiffness = t.compression_stiffness = 17; t.shear_stiffness = 6; t.bending_stiffness = 3.6; t.tension_damping = t.compression_damping = 10; t.shear_damping = 5; t.bending_damping = 1.2; t.use_dynamic_mesh = False; t.vertex_group_shrink = 'shrink'; t.vertex_group_mass = 'pin'; t.pin_stiffness = 1; t.shrink_min = -.085; t.shrink_max = .13
q = c.collision_settings; q.collision_quality = 3; q.distance_min = .006; q.use_self_collision = True; q.self_distance_min = .005; q.self_friction = 6; c.point_cache.frame_start = 1; c.point_cache.frame_end = NF; s.frame_start, s.frame_end = 1, NF; t0 = time.time(); prev = None
def save(n_, a): np.savez(D + n_ + '.npz', P=to_w(a), F=np.array([list(p.vertices) for p in o.data.polygons], dtype=object), rest=attr(o, 'rest', 3), arm=attr(o, 'arm'), sl=attr(o, 'sl', 3), LEN=LEN, allow_pickle=True)
for f in range(1, NF + 1):
    s.frame_set(f)
    if f % 10 == 0 or f == NF: e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); log('第', f, '格 %.0fs' % (time.time() - t0), '' if prev is None else '動了 %.1f mm' % (float(np.abs(a - prev).max()) * 1000)); prev = a; save(OUTN, a)
o.shape_key_clear(); set_verts(o, prev); o.modifiers.clear(); mod(o, 'SUBSURF', levels=1, render_levels=1); drop(B); PB = r.pose(); bf = [a for a, g in zip(F, G) if g == 'body' and all(PB[i][1] > 1.38 for i in a) or g == 'body' and all(r.W[i][[k for k, nn in enumerate(r.names) if nn.startswith(('wrist', 'metacarpal', 'finger'))]].sum() > .3 for i in a)]; m1, m2, m3 = Mat('w'), Mat('k'), Mat('b'); m1.done(col='#6d6a5c', rough=.9); m2.done(col='#c9a58c', rough=.5); m3.done(col='#8a8f86', rough=.35); o.data.materials.append(m1.m); mesh('b2', PB, bf, m2.m, True, True); bowl(m3.m)
shot(D + OUTN, (0, 1.10, 0), [(0, .1, 1), (1, .1, .15), (-.6, .25, 1), (0, .1, -1)], 1.35, size=430, spp=10)
