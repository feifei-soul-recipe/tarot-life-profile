"""做模型用的工具：在 Blender（bpy 4.5）裡建高精度的形狀，烘焙成貼圖，輸出成網站讀得懂的模型檔。
   網站的座標：公尺、y 朝上、+z 朝玩家；Blender 的座標：z 朝上。to_b / to_w 互相換。
   檔案格式寫在 kitchen/js/gl.js 的 decodeModel。"""
import bpy, bmesh, math, json, base64, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as mnoise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('MODEL_OUT', os.path.join(HERE, 'out'))
T0 = time.time()
def log(*a): print('[%5.1f]' % (time.time() - T0), *a, flush=True)

# ---------- 座標 ----------
def to_b(p): p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)      # 網站 → Blender
def to_w(p): p = np.asarray(p, float); return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)      # Blender → 網站

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.unit_settings.system = 'METRIC'
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', '4'))
    return s

def link(o): bpy.context.scene.collection.objects.link(o); return o
def only(*obs):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0] if obs else None

def mesh(name, V, F, mat=None, smooth=True, world=False):
    """V 頂點、F 面。world=True 表示座標是網站的"""
    V = to_b(V) if world else np.asarray(V, float)
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); m.validate(); m.update()
    o = link(bpy.data.objects.new(name, m))
    if smooth: m.shade_smooth()
    if mat: m.materials.append(mat)
    return o

def verts(o): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def set_verts(o, v): o.data.vertices.foreach_set('co', np.asarray(v, float).ravel()); o.data.update()
def normals(o): v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('normal', v); return v.reshape(-1, 3)
def tris(o):
    m = o.data; m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('vertices', t); return t.reshape(-1, 3)

def mod(o, kind, name=None, **k):
    m = o.modifiers.new(name or kind, kind)
    for a, b in k.items(): setattr(m, a, b)
    return m
def apply(o):
    """把修改器全部算進去"""
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); old = o.data; o.data = m
    if old.users == 0: bpy.data.meshes.remove(old)
    return o
def xform(o):
    """把物件的位置和角度算進頂點裡"""
    bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.data.update(); return o
def join(obs, name=None):
    obs = [o for o in obs if o]; 
    for o in obs: xform(o)
    if len(obs) > 1:
        with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs): bpy.ops.object.join()
    if name: obs[0].name = name
    return obs[0]
def drop(*obs):
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)
def copy(o, name=None):
    q = o.copy(); q.data = o.data.copy(); link(q)
    if name: q.name = name
    return q
def sharp(o, deg=35):
    """平的面看起來平、圓的面看起來圓"""
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(deg)); return o

# ---------- 形狀 ----------
def box(name, lo, hi, r=0.0, seg=2, mat=None, world=True):
    """圓角的盒子（網站座標的兩個角）"""
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float); V = [[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(name, V, F, mat, True, world); 
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if r > 0:
        r = min(r, 0.499 * (hi - lo).min()); mod(o, 'BEVEL', width=r, segments=seg, limit_method='NONE', harden_normals=False); apply(o)
    return sharp(o, 40)

class bm:
    """with bm(物件) as b: 編輯網格"""
    def __init__(s, o): s.o = o
    def __enter__(s): s.b = bmesh.new(); s.b.from_mesh(s.o.data); s.b.verts.ensure_lookup_table(); s.b.edges.ensure_lookup_table(); s.b.faces.ensure_lookup_table(); return s.b
    def __exit__(s, *a): s.b.normal_update(); s.b.to_mesh(s.o.data); s.b.free(); s.o.data.update()

def grid(name, nu, nv, f, mat=None, wrap_u=False, wrap_v=False, world=True, flip=False):
    """f(u,v) → 點；u、v 是 0–1 的陣列"""
    U = np.linspace(0, 1, nu + 1)[:nu if wrap_u else None]; Vv = np.linspace(0, 1, nv + 1)[:nv if wrap_v else None]; u, v = np.meshgrid(U, Vv); P = np.stack(np.broadcast_arrays(*f(u.ravel(), v.ravel())), -1); a, b = len(U), len(Vv); F = []
    for j in range(nv):
        for i in range(nu):
            q = (j % b * a + i % a, j % b * a + (i + 1) % a, (j + 1) % b * a + (i + 1) % a, (j + 1) % b * a + i % a); F.append(q[::-1] if flip else q)
    return mesh(name, P, F, mat, True, world)

def lathe(name, prof, c=(0, 0, 0), seg=48, mat=None, axis='y', world=True, a0=0.0, a1=1.0):
    """轉盤：prof 是 [半徑, 高]。頭尾半徑是 0 就收成一點"""
    prof = np.asarray(prof, float); full = abs(a1 - a0) > .9999; n = seg if full else seg + 1; V, F, rings = [], [], []
    for r, y in prof:
        if r < 1e-7: rings.append([len(V)]); V.append((0, y, 0)); continue
        k = []; 
        for i in range(n): a = (a0 + (a1 - a0) * i / seg) * 2 * math.pi; k.append(len(V)); V.append((math.cos(a) * r, y, math.sin(a) * r))
        rings.append(k)
    for A, B in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % n if full else i + 1
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: F.append((A[0], B[i], B[j]))
            elif len(B) == 1: F.append((A[i], B[0], A[j]))
            else: F.append((A[i], B[i], B[j], A[j]))
    V = np.array(V); 
    if not isinstance(axis, str): V = V @ np.array(rot_to(axis)).T
    elif axis == 'z': V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
    elif axis == 'x': V = np.stack([V[:, 1], -V[:, 0], V[:, 2]], 1)
    o = mesh(name, V + np.asarray(c, float), F, mat, True, world); 
    return sharp(o, 40)

def rot_to(d):
    """把 +y 轉到 d 方向的矩陣（欄是 x、y、z）"""
    y = np.asarray(d, float); y = y / np.linalg.norm(y); a = np.array([1., 0, 0]) if abs(y[0]) < .8 else np.array([0, 0, 1.]); x = a - y * (a @ y); x /= np.linalg.norm(x); return np.stack([x, y, np.cross(x, y)], 1)

def resample(P, n, closed=False):
    P = np.asarray(P, float); Q = np.vstack([P, P[:1]]) if closed else P; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.linspace(0, d[-1], n + 1 if closed else n)[:n]; return np.stack([np.interp(t, d, Q[:, k]) for k in range(Q.shape[1])], 1)
def spline(P, n):
    """順著幾個點拉一條平滑的線"""
    from scipy.interpolate import make_interp_spline
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; d /= d[-1]; k = min(3, len(P) - 1); return make_interp_spline(d, P, k=k)(np.linspace(0, 1, n))

def frames(P, closed=False):
    """沿著線走的座標架，不會亂轉"""
    P = np.asarray(P, float); n = len(P); T = np.empty_like(P)
    if closed: T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else: T[1:-1] = P[2:] - P[:-2]; T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; a = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0]); x = a - T[0] * (a @ T[0]); x /= np.linalg.norm(x); X = [x]
    for i in range(1, n):
        v = np.cross(T[i - 1], T[i]); s = np.linalg.norm(v); x = X[-1]
        if s > 1e-9: k = v / s; c = np.clip(T[i - 1] @ T[i], -1, 1); x = x * c + np.cross(k, x) * s + k * (k @ x) * (1 - c)
        x = x - T[i] * (x @ T[i]); X.append(x / np.linalg.norm(x))
    X = np.array(X)
    if closed:                                                            # 頭尾接得起來：把差的角度平均分掉
        v = np.cross(T[-1], T[0]); s = np.linalg.norm(v); x = X[-1]
        if s > 1e-9: k = v / s; c = np.clip(T[-1] @ T[0], -1, 1); x = x * c + np.cross(k, x) * s + k * (k @ x) * (1 - c)
        an = math.atan2(np.cross(x, X[0]) @ T[0], x @ X[0]); w = np.arange(n) / n * an; X = X * np.cos(w)[:, None] + np.cross(T, X) * np.sin(w)[:, None]
    return T, X, np.cross(T, X)

def tube(name, P, r, seg=12, mat=None, closed=False, caps=True, shape=None, world=True):
    """沿著線的管子。r 可以是一個數，也可以每一點不同；shape 是斷面 [(x,y)…]（預設圓形）"""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); T, X, Y = frames(P, closed); S = np.array(shape, float) if shape is not None else np.stack([np.cos(np.arange(seg) / seg * 2 * np.pi), np.sin(np.arange(seg) / seg * 2 * np.pi)], 1); k = len(S)
    V = (P[:, None] + X[:, None] * (S[None, :, :1] * r[:, None, None]) + Y[:, None] * (S[None, :, 1:] * r[:, None, None])).reshape(-1, 3); F = []
    for j in range(n if closed else n - 1):
        for i in range(k): a, b = j * k, (j + 1) % n * k; F.append((a + i, a + (i + 1) % k, b + (i + 1) % k, b + i))
    if caps and not closed: F += [tuple(range(k))[::-1], tuple((n - 1) * k + i for i in range(k))]
    return sharp(mesh(name, V, F, mat, True, world), 50)

def ring(name, c, R, r, axis='z', seg=64, k=10, mat=None, world=True, shape=None):
    a = np.arange(seg) / seg * 2 * np.pi; M = rot_to(axis)[:, [0, 2, 1]] if not isinstance(axis, str) else np.eye(3) if axis == 'z' else {'y': np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]), 'x': np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]])}[axis]
    P = np.stack([np.cos(a) * R, np.sin(a) * R, a * 0], 1) @ np.asarray(M, float).T + np.asarray(c, float); return tube(name, P, r, k, mat, closed=True, world=world, shape=shape)

def blob(name, c, r, seg=24, mat=None, world=True, q=None):
    r = np.broadcast_to(np.asarray(r, float), (3,)); o = lathe(name, [(math.sin(t), -math.cos(t)) for t in np.linspace(0, math.pi, seg // 2 + 1)], seg=seg, world=world); v = verts(o); v = to_w(v) if world else v; v = v * r
    if q is not None: v = v @ np.asarray(q, float).T
    v = v + np.asarray(c, float); set_verts(o, to_b(v) if world else v); 
    if mat: o.data.materials.append(mat)
    return o

def poly(name, pts, depth, z0=0.0, r=0.0, seg=2, mat=None, holes=(), world=True):
    """把一個平面形狀（x,y）擠出厚度，邊緣可以倒圓角"""
    from mathutils.geometry import tessellate_polygon
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; r = min(r, depth * .49); c.extrude = depth / 2 - r; c.bevel_depth = r; c.bevel_resolution = seg; c.offset = -r if r else 0
    for ps in [pts, *holes]: s = c.splines.new('POLY'); s.points.add(len(ps) - 1); s.use_cyclic_u = True; s.points.foreach_set('co', np.c_[np.asarray(ps, float), np.zeros(len(ps)), np.ones(len(ps))].ravel())
    q = link(bpy.data.objects.new(name, c)); dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); bpy.data.objects.remove(q); o = link(bpy.data.objects.new(name, m)); v = verts(o); v = np.stack([v[:, 0], v[:, 1], v[:, 2] + z0 + depth / 2], 1); set_verts(o, to_b(v) if world else v); m.materials.clear()
    if mat: m.materials.append(mat)
    with bm(o) as b: bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return sharp(o, 40)

def rrect(w, h, r, n=6, c=(0, 0)):
    """圓角長方形的點"""
    r = min(r, w / 2, h / 2); P = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1): t = math.radians(a + 90 * i / n); P.append((c[0] + cx + math.cos(t) * r, c[1] + cy + math.sin(t) * r))
    return P

def cut(o, *tools, solver='EXACT', op='DIFFERENCE', keep=False):
    for t in tools: m = mod(o, 'BOOLEAN', object=t, operation=op, solver=solver); 
    apply(o)
    if not keep: drop(*tools)
    return sharp(o, 32)

def sdf(name, f, lo, hi, step, mat=None, world=True, smooth=0):
    """用距離函數捏形狀：f(P) < 0 是裡面"""
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / step).astype(int) + 1; ax = [lo[k] + np.arange(n[k]) * step for k in range(3)]; D = np.empty(n, 'f4')
    for i in range(0, n[0], 16): g = np.stack(np.meshgrid(ax[0][i:i + 16], ax[1], ax[2], indexing='ij'), -1); D[i:i + 16] = f(g.reshape(-1, 3)).reshape(g.shape[:3])
    v, t, _, _ = marching_cubes(D, 0.0, spacing=(step,) * 3); v = v + lo; o = mesh(name, v, t[:, ::-1] if world else t[:, ::-1], mat, True, world)
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if smooth: mod(o, 'SMOOTH', factor=.5, iterations=smooth); apply(o)
    return o

def weighted(o):
    """大的面說了算：平的地方就是平的"""
    mod(o, 'WEIGHTED_NORMAL', weight=50, keep_sharp=True, mode='FACE_AREA'); return apply(o)
def lowres(o, ratio=None, faces=None, angle=None):
    if angle is not None: mod(o, 'DECIMATE', decimate_type='DISSOLVE', angle_limit=math.radians(angle), delimit={'NORMAL', 'MATERIAL', 'SHARP'}); apply(o)
    n = len(o.data.polygons)
    if faces: ratio = min(1, faces / max(1, n))
    if ratio and ratio < 1: mod(o, 'DECIMATE', ratio=ratio, use_collapse_triangulate=True); apply(o)
    return o
