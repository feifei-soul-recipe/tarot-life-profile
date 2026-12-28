"""大衣：從緊身衣的版型往外放、接一片裙襬，套在身體上讓它自己垂下來。結果存成 coat.npz"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from head import *
SUB = int(sys.argv[1]) if len(sys.argv) > 1 else 1; NF = int(sys.argv[2]) if len(sys.argv) > 2 else 90; POSE = 46
s = reset(); V, F, G, r = pose_all()
tf = [a for a, g in zip(F, G) if g == 'helper-tights']; used = sorted({i for f in tf for i in f}); ix = {v: i for i, v in enumerate(used)}
# ---- 版型：上半身和袖子
T0 = V[used]; Wt = r.W[used]; arm = np.zeros(len(used)); an = [k for k, n in enumerate(r.names) if n.startswith(('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger'))]; arm = Wt[:, an].sum(1)
keep = [f for f in ([ix[i] for i in f] for f in tf) if all((T0[i][1] > .905) and T0[i][1] < 1.44 for i in f)]
u2 = sorted({i for f in keep for i in f}); jx = {v: i for i, v in enumerate(u2)}; P = T0[u2]; Fk = [[jx[i] for i in f] for f in keep]; A = arm[u2]
o = mesh('coat', P, Fk, None, world=True); n = to_w(normals(o)); ease = np.where(A > .5, .017, .024); ease = ease + .010 * np.exp(-((P[:, 1] - 1.02) / .07) ** 2) * (A < .5)                       # 腰不要太貼
P = P + n * ease[:, None]; mid = (A < .5) & (n[:, 2] < 0); set_verts(o, to_b(P)); set_attr(o, 'arm', A * np.where(P[:, 0] > 0, 1, -1))
# ---- 裙襬：從腰下往下接，越往下越寬
with bm(o) as b:
    la = b.verts.layers.float['arm']; loop = [e for e in b.edges if e.is_boundary and all(v.co.z < .97 and abs(v.co.x) < .26 for v in e.verts)]; log('下緣', len(loop)); HEM, y0 = .372, None; steps = 9; prev = loop
    vs = {v for e in loop for v in e.verts}; c = sum((v.co for v in vs), Vector()) / len(vs); y0 = c.z; base = {}
    for k in range(1, steps + 1):
        g = bmesh.ops.extrude_edge_only(b, edges=prev); nv = [q for q in g['geom'] if isinstance(q, bmesh.types.BMVert)]; ne = [q for q in g['geom'] if isinstance(q, bmesh.types.BMEdge)]; t = k / steps; y = y0 + (HEM - y0) * t
        for v in nv:
            a = math.atan2(v.co.y - c.y, v.co.x - c.x)
            if k == 1: base[id(v)] = None
            R = Vector((v.co.x - c.x, v.co.y - c.y)); w = max(0, min(1, k / 3)); rx, ry = .180 + .080 * t, .132 + .086 * t; q = Vector((math.cos(math.atan2(R.y / ry, R.x / rx)) * rx, math.sin(math.atan2(R.y / ry, R.x / rx)) * ry)); p = R.lerp(q, w); v.co = Vector((c.x + p.x, c.y + p.y + .004 * t, v.co.z + (y - v.co.z) * (1 if k > 1 else .8))); v[la] = 0
        prev = ne
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
rest = verts(o); set_attr(o, 'rest', to_w(rest)); mod(o, 'SUBSURF', levels=SUB, render_levels=SUB, boundary_smooth='PRESERVE_CORNERS'); apply(o); log('大衣', len(o.data.vertices), '點')
# ---- 會動的身體
bf = [a for a, g in zip(F, G) if g == 'body' or g == 'helper-tights']; col = [a for a, g in zip(F, G) if g == 'helper-tights'] + [a for a, g in zip(F, G) if g == 'body' and all(V[i][1] > 1.40 or V[i][0] < -.42 for i in a)]; cu = sorted({i for f in col for i in f}); cx = {v: i for i, v in enumerate(cu)}; K = 12; B = mesh('body', V[cu], [[cx[i] for i in f] for f in col], None, world=True); B.shape_key_add(name='0', from_mix=False)
for k in range(1, K + 1):
    q = B.shape_key_add(name=str(k), from_mix=False); q.data.foreach_set('co', to_b(r.pose(k / K)[cu]).ravel()); 
    for f, v in ((1 + (k - 1) * POSE / K, 0), (1 + k * POSE / K, 1), (1 + (k + 1) * POSE / K, 0 if k < K else 1)): q.value = v; q.keyframe_insert('value', frame=f)
for fc in B.data.shape_keys.animation_data.action.fcurves:
    for p in fc.keyframe_points: p.interpolation = 'LINEAR'
c = mod(B, 'COLLISION'); B.collision.thickness_outer = .005; B.collision.thickness_inner = .10; B.collision.cloth_friction = 14; B.collision.damping = .5
R0, A0 = attr(o, 'rest', 3), np.abs(attr(o, 'arm')); sw = np.where(A0 > .5, .03, .29); bk = (R0[:, 2] < -.02) & (np.abs(R0[:, 1] - 1.015) < .022) & (np.abs(R0[:, 0]) < .115) & (A0 < .3); sw = np.where(bk, .95, sw); vg = o.vertex_groups.new(name='shrink')
for i, w in enumerate(sw): vg.add([i], float(w), 'REPLACE')
pn = o.vertex_groups.new(name='pin')
for i in np.nonzero(R0[:, 1] > 1.385)[0]: pn.add([int(i)], float(np.clip((R0[i, 1] - 1.385) / .035, 0, 1)), 'REPLACE')
c = mod(o, 'CLOTH'); t = c.settings; t.quality = 7; t.mass = .5; t.air_damping = 2.0; t.tension_stiffness = t.compression_stiffness = 26; t.shear_stiffness = 9; t.bending_stiffness = 1.7; t.tension_damping = t.compression_damping = 12; t.shear_damping = 6; t.bending_damping = .8; t.use_dynamic_mesh = False; t.vertex_group_shrink = 'shrink'; t.vertex_group_mass = 'pin'; t.pin_stiffness = 1; t.shrink_min = -.07; t.shrink_max = .10
q = c.collision_settings; q.collision_quality = 3; q.distance_min = .005; q.use_self_collision = True; q.self_distance_min = .004; q.self_friction = 5; c.point_cache.frame_start = 1; c.point_cache.frame_end = NF
s.frame_start, s.frame_end = 1, NF; t0 = time.time(); prev = None
for f in range(1, NF + 1):
    s.frame_set(f)
    if f % 10 == 0 or f == NF:
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); log('第', f, '格 %.0fs' % (time.time() - t0), '動了', '' if prev is None else round(float(np.abs(a - prev).max() * 1000), 1), 'mm'); prev = a; np.savez(HERE + '/%s_%d.npz' % (sys.argv[3], f), P=to_w(a), F=np.array([list(p.vertices) for p in o.data.polygons], dtype=object), rest=attr(o, 'rest', 3), arm=attr(o, 'arm'), allow_pickle=True)
np.savez(HERE + '/%s.npz' % (sys.argv[3] if len(sys.argv) > 3 else 'coat'), P=to_w(prev), F=np.array([list(p.vertices) for p in o.data.polygons], dtype=object), rest=attr(o, 'rest', 3), arm=attr(o, 'arm'), allow_pickle=True); set_verts(o, prev); o.modifiers.clear(); mod(o, 'SUBSURF', levels=1, render_levels=1)
B2 = mesh('b2', r.pose(), [a for a, g in zip(F, G) if g == 'helper-tights'], None, world=True); drop(B); m1, m2 = Mat('w'), Mat('k'); m1.done(col='#5a626c', rough=.8); m2.done(col='#c9a58c', rough=.5); o.data.materials.append(m1.m); B2.data.materials.append(m2.m)
shot(HERE + '/' + (sys.argv[3] if len(sys.argv) > 3 else 'coat'), (0, .9, 0), [(0, .1, 1), (-1, .1, .3), (.35, .1, -1), (0, .15, -1)], 2.7, size=430)
