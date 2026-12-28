"""工具的第二部分：材質（用節點寫花紋）、展 UV、烘焙、輸出。"""
from kit import *

# ---------- 材質：把節點當成數字來算 ----------
class S:
    """一個插座。+ - * / 直接用，顏色和數字都可以"""
    def __init__(s, t, k, dim=1): s.t, s.k, s.dim = t, k, dim
    def _m(s, op, *b, flip=False):
        a = [s, *b]; 
        if flip: a = a[::-1]
        d = max([x.dim if isinstance(x, S) else (3 if isinstance(x, (tuple, list)) else 1) for x in a]); n = s.t.nodes.new('ShaderNodeVectorMath' if d == 3 else 'ShaderNodeMath'); n.operation = op
        for i, x in enumerate(a): put(s.t, n.inputs[i], x, d)
        return S(s.t, n.outputs[0], d)
    def __add__(s, b): return s._m('ADD', b)
    __radd__ = __add__
    def __mul__(s, b): return s._m('MULTIPLY', b)
    __rmul__ = __mul__
    def __sub__(s, b): return s._m('SUBTRACT', b)
    def __rsub__(s, b): return s._m('SUBTRACT', b, flip=True)
    def __truediv__(s, b): return s._m('DIVIDE', b)
    def __pow__(s, b): return s._m('POWER', b)
    def min(s, b): return s._m('MINIMUM', b)
    def max(s, b): return s._m('MAXIMUM', b)
    def abs(s): return s._m('ABSOLUTE')
    def sin(s): return s._m('SINE')
    def exp(s): return s._m('EXPONENT')
    def fract(s): return s._m('FRACTION') if s.dim == 3 else s._m('FRACT')
    def floor(s): return s._m('FLOOR')
    def gt(s, b): return s._m('GREATER_THAN', b)
    def step(s, a, b):
        """a 到 b 之間慢慢從 0 變 1（a 可以大於 b）"""
        n = s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; put(s.t, n.inputs[0], s, 1); put(s.t, n.inputs[1], a if not isinstance(a, S) and not isinstance(b, S) and a < b else a, 1); put(s.t, n.inputs[2], b, 1); n.inputs[3].default_value, n.inputs[4].default_value = 0, 1
        if not isinstance(a, S) and not isinstance(b, S) and a > b: n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = b, a, 1, 0
        return S(s.t, n.outputs[0])
    def __getitem__(s, i): n = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.k, n.inputs[0]); return S(s.t, n.outputs[i])

def lin(c):
    """網頁的顏色 → 線性"""
    if isinstance(c, str): c = [int(c.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def put(t, i, x, d=None):
    if isinstance(x, S): t.links.new(x.k, i); return
    n = len(i.default_value) if hasattr(i.default_value, '__len__') else 1
    if n == 1: i.default_value = float(x if not isinstance(x, (tuple, list)) else x[0])
    else: v = list(x) if isinstance(x, (tuple, list, np.ndarray)) else [x] * 3; i.default_value = (v + [1.0])[:n] if n == 4 else v[:n]

class Mat:
    """m = Mat('名字'); 用 m.noise() 之類的東西算出顏色、粗糙度、高度，再 m.done(col=…, rough=…, height=…, metal=…)"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.co = None
    def _n(s, k, **p):
        n = s.t.nodes.new(k)
        for a, b in p.items(): setattr(n, a, b)
        return n
    @property
    def pos(s):
        """物件自己的座標（Blender 的方向，公尺）"""
        if s.co is None: s.co = S(s.t, s._n('ShaderNodeNewGeometry').outputs['Position'], 3)
        return s.co
    def w(s):
        """網站的方向：x、y 朝上、z 朝玩家"""
        p = s.pos; return s.vec(p[0], p[2], p[1] * -1)
    def uv(s, name=None): n = s._n('ShaderNodeUVMap'); n.uv_map = name or ''; return S(s.t, n.outputs[0], 3)
    def nrm(s): return S(s.t, s._n('ShaderNodeNewGeometry').outputs['True Normal'], 3)
    def vec(s, x, y, z): n = s._n('ShaderNodeCombineXYZ'); [put(s.t, n.inputs[i], v) for i, v in enumerate((x, y, z))]; return S(s.t, n.outputs[0], 3)
    def _p(s, p, sc):
        p = p if p is not None else s.pos
        if sc is not None: p = p * (tuple(sc) if isinstance(sc, (tuple, list)) else float(sc))
        return p
    def noise(s, sc=10, det=4, rough=.5, p=None, warp=0, col=False, lac=2.0): n = s._n('ShaderNodeTexNoise', noise_dimensions='3D'); s.t.links.new(s._p(p, sc).k, n.inputs['Vector']); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Lacunarity'].default_value = lac; put(s.t, n.inputs['Distortion'], warp); return S(s.t, n.outputs['Color' if col else 0], 3 if col else 1)
    def voro(s, sc=10, p=None, kind='F1', out='Distance', rnd=1.0): n = s._n('ShaderNodeTexVoronoi', feature=kind); s.t.links.new(s._p(p, sc).k, n.inputs['Vector']); n.inputs['Scale'].default_value = 1; n.inputs['Randomness'].default_value = rnd; return S(s.t, n.outputs[out], 3 if out in ('Color', 'Position') else 1)
    def img(s, im, p, space='sRGB', ext='EXTEND'): n = s._n('ShaderNodeTexImage', interpolation='Cubic', extension=ext); n.image = im if not isinstance(im, str) else bpy.data.images.load(im, check_existing=True); n.image.colorspace_settings.name = space; s.t.links.new(p.k, n.inputs[0]); return S(s.t, n.outputs[0], 3), S(s.t, n.outputs[1])
    def attr(s, name, vec=False): n = s._n('ShaderNodeAttribute', attribute_name=name); return S(s.t, n.outputs['Vector' if vec else 'Fac'], 3 if vec else 1)
    def ao(s, d=.02, inside=False, only=False, n=12): k = s._n('ShaderNodeAmbientOcclusion', inside=inside, only_local=only, samples=n); k.inputs['Distance'].default_value = d; return S(s.t, k.outputs['AO'])
    def edge(s, r=.002, n=8):
        """稜邊：平面是 0，越靠近銳利的邊越接近 1"""
        b = s._n('ShaderNodeBevel', samples=n); b.inputs['Radius'].default_value = r; g = s._n('ShaderNodeNewGeometry'); v = s._n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); s.t.links.new(b.outputs[0], v.inputs[0]); s.t.links.new(g.outputs['Normal'], v.inputs[1]); return (1 - S(s.t, v.outputs['Value'])) * 4
    def rgb(s, c): n = s._n('ShaderNodeRGB'); n.outputs[0].default_value = (*lin(c), 1); return S(s.t, n.outputs[0], 3)
    def mix(s, f, a, b):
        c = any(isinstance(x, (str, tuple, list)) or (isinstance(x, S) and x.dim == 3) for x in (a, b)); a, b = [lin(x) if isinstance(x, str) else x for x in (a, b)]
        n = s._n('ShaderNodeMix', data_type='RGBA' if c else 'FLOAT'); n.clamp_factor = True; put(s.t, n.inputs[0], f); i, j, o = (6, 7, 2) if c else (2, 3, 0); put(s.t, n.inputs[i], a); put(s.t, n.inputs[j], b); return S(s.t, n.outputs[o], 3 if c else 1)
    def done(s, col='#808080', rough=.5, metal=0.0, height=None, bump=1.0, normal=None, sss=0.0, alpha=1.0):
        """height 的單位是公尺"""
        t = s.t; b = s._n('ShaderNodeBsdfPrincipled'); col = lin(col) if isinstance(col, str) else col; put(t, b.inputs['Base Color'], col); put(t, b.inputs['Roughness'], rough); put(t, b.inputs['Metallic'], metal)
        nn = None
        if height is not None: k = s._n('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = 1.0; put(t, k.inputs['Height'], height); nn = k
        if normal is not None: put(t, (nn.inputs['Normal'] if nn else b.inputs['Normal']), normal)
        if nn: t.links.new(nn.outputs[0], b.inputs['Normal'])
        o = s._n('ShaderNodeOutputMaterial'); t.links.new(b.outputs[0], o.inputs[0]); s.out, s.bsdf = o, b; e = {}; pl = s._n('ShaderNodeBsdfDiffuse'); pl.name = 'bake_plain'
        for k, v in dict(col=col, rough=rough, metal=metal, sss=sss, alpha=alpha).items():
            n = s._n('ShaderNodeEmission'); n.name = 'bake_' + k; v = v if isinstance(v, S) else v
            if isinstance(v, S) and v.dim == 1: v = s.vec(v, v, v)
            put(t, n.inputs[0], v if not isinstance(v, (int, float)) else (v, v, v)); n.inputs[1].default_value = 1
        return s.m

def route(m, k):
    """烘焙的時候換成只發某一種數字的光；k=None 換回來"""
    t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED') if k is None else t.nodes.get('bake_' + k); t.links.new(src.outputs[0], o.inputs[0])

# ---------- 展 UV ----------
def unwrap(o, how='smart', angle=60, margin=.003, scale=True, pack=True, method='ANGLE_BASED'):
    only(o); 
    if not o.data.uv_layers: o.data.uv_layers.new(name='uv')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if how == 'smart': bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=.6, correct_aspect=True, scale_to_bounds=False)
    elif how == 'seam': bpy.ops.uv.unwrap(method=method, margin=margin)
    if scale: bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    if pack: bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=margin, margin_method='SCALED', shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def pack(o, margin=.003, shape='CONCAVE', rotate=True):
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=rotate, margin=margin, margin_method='SCALED', shape_method=shape); bpy.ops.object.mode_set(mode='OBJECT'); return o
def uv(o, name=None): l = o.data.uv_layers[name] if name else o.data.uv_layers.active; v = np.empty(len(l.data) * 2, 'f4'); l.data.foreach_get('uv', v); return v.reshape(-1, 2)
def set_uv(o, u, name='uv'):
    l = o.data.uv_layers.get(name) or o.data.uv_layers.new(name=name); l.data.foreach_set('uv', np.asarray(u, 'f4').ravel()); o.data.uv_layers.active = l
def seams(o, f):
    """f(兩端的點 a, b) → 是不是接縫"""
    v = verts(o); e = np.empty(len(o.data.edges) * 2, 'i4'); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); s = np.asarray(f(v[e[:, 0]], v[e[:, 1]]), bool); old = np.empty(len(s), bool); o.data.edges.foreach_get('use_seam', old); o.data.edges.foreach_set('use_seam', s | old); return o

# ---------- 烘焙 ----------
def _bake(low, high, size, kind, samples, ext, margin, ray=0.0):
    im = bpy.data.images.new('bk', size[0], size[1], float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; tmp = []
    if not low.data.materials: low.data.materials.append(bpy.data.materials.new('low'))
    for m in low.data.materials: m.use_nodes = True; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; tmp.append((m, n))
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; b = s.render.bake; b.use_selected_to_active = bool(high); b.cage_extrusion = ext; b.max_ray_distance = ray; b.margin = margin; b.margin_type = 'EXTEND'; b.use_clear = True
    only(low, *high); bpy.ops.object.bake(type=kind, use_selected_to_active=bool(high), cage_extrusion=ext, max_ray_distance=ray, margin=margin, margin_type='EXTEND', use_clear=True, normal_space='TANGENT')
    a = np.empty(size[0] * size[1] * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(size[1], size[0], 4)[::-1].copy()
    for m, n in tmp: m.node_tree.nodes.remove(n)
    bpy.data.images.remove(im); return a
def half(a, k): return a if k == 1 else a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, a.shape[2]).mean((1, 3))

def bake(low, high=(), size=1024, over=2, ext=.004, ray=0.0, ao=64, ao_dist=.25, aon=1.0, floor=(), want=('col', 'rough', 'metal', 'normal', 'ao'), normal_spp=9, margin=10):
    """low 接收，high 是高精度的物件（沒有就烘自己）。floor：算遮蔽的時候一起擋光的東西。回傳 dict，每張都是 [高, 寬, 色]"""
    size = (size, size) if isinstance(size, int) else size; S2 = (size[0] * over, size[1] * over); R = {}; src = list(high) or [low]; mats = {m for o in src for m in o.data.materials if m and m.node_tree and m.node_tree.nodes.get('bake_col')}; w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.light_settings.distance = ao_dist
    hid = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o not in src and o is not low]
    for o in hid: o.hide_render = True
    for k in want:
        t = time.time()
        if k in ('normal', 'ao'):
            for m in mats: route(m, 'plain' if k == 'ao' else None)
            if k == 'ao':
                for o in floor: o.hide_render = False
                a = half(_bake(low, high, size, 'AO', ao, ext, margin, ray), 1)
                for o in floor: o.hide_render = True
            else: a = _bake(low, high, size, 'NORMAL', normal_spp, ext, margin, ray)
        else:
            for m in mats: route(m, k)
            a = half(_bake(low, high, S2, 'EMIT', 4, ext, margin * over, ray), over)
        R[k] = a[..., :3] if k in ('col', 'normal') else a[..., 0]; log('  烘', k, '%.1fs' % (time.time() - t))
    for m in mats: route(m, None)
    for o in hid: o.hide_render = False
    return R

def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
def save_tex(name, B, nsize=None, q=82, nq=86, aoq=70, cavity=.35):
    """顏色（透明度放遮蔽）→ _a.webp；法線的 xy 和粗糙度 → _n.jpg"""
    from PIL import Image
    os.makedirs(OUT + '/t', exist_ok=True); ao = np.clip(B['ao'], 0, 1) if 'ao' in B else None; c = B['col'] * (1 - cavity + cavity * ao[..., None]) if ao is not None else B['col']; c = (srgb(c) * 255 + .5).astype('u1'); a = Image.fromarray(c)
    if ao is not None and aoq: a.putalpha(Image.fromarray((ao * 255 + .5).astype('u1')))
    a.save(OUT + '/t/%s_a.webp' % name, quality=q, method=6, alpha_quality=aoq, exact=True)
    n = B['normal'] * 2 - 1; n = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6); g = np.stack([n[..., 0] * .5 + .5, -n[..., 1] * .5 + .5, np.clip(B['rough'], 0, 1)], 2); im = Image.fromarray((np.clip(g, 0, 1) * 255 + .5).astype('u1'))
    if nsize: im = im.resize((nsize, nsize) if isinstance(nsize, int) else nsize, Image.LANCZOS)
    im.save(OUT + '/t/%s_n.jpg' % name, quality=nq, subsampling=0, optimize=True); log('  貼圖', name, *[f"{f} {os.path.getsize(OUT + '/t/' + name + f) // 1024}KB" for f in ('_a.webp', '_n.jpg')])

# ---------- 輸出 ----------
def corners(o, uvname=None):
    """每個角的頂點、法線、UV；三角形"""
    m = o.data; m.calc_loop_triangles(); L = len(m.loops); vi = np.empty(L, 'i4'); m.loops.foreach_get('vertex_index', vi); n = np.empty(L * 3, 'f4'); m.corner_normals.foreach_get('vector', n); t = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('loops', t); return vi, n.reshape(-1, 3), (uv(o, uvname) if m.uv_layers else np.zeros((L, 2), 'f4')), t.reshape(-1, 3)
def attr(o, name, dim=1, default=None):
    a = o.data.attributes.get(name)
    if not a: return None if default is None else np.full((len(o.data.vertices), dim) if dim > 1 else len(o.data.vertices), default, 'f4')
    k = {'FLOAT': ('value', 1), 'FLOAT_COLOR': ('color', 4), 'FLOAT_VECTOR': ('vector', 3), 'FLOAT2': ('vector', 2)}[a.data_type]; v = np.empty(len(a.data) * k[1], 'f4'); a.data.foreach_get(k[0], v); return v if k[1] == 1 else v.reshape(-1, k[1])
def set_attr(o, name, v):
    v = np.asarray(v, 'f4'); k = 'FLOAT' if v.ndim == 1 else {2: 'FLOAT2', 3: 'FLOAT_VECTOR', 4: 'FLOAT_COLOR'}[v.shape[1]]; a = o.data.attributes.get(name)
    if a: o.data.attributes.remove(a)
    a = o.data.attributes.new(name, k, 'POINT'); a.data.foreach_set({'FLOAT': 'value', 'FLOAT_COLOR': 'color'}.get(k, 'vector'), v.ravel())

def order(I, n):
    """讓相鄰的三角形排在一起：畫得快、壓得小"""
    I = I.reshape(-1, 3); m = len(I); val = np.bincount(I.ravel(), minlength=n); off = np.r_[0, np.cumsum(val)]; adj = np.argsort(I.ravel(), kind='stable') // 3; live = val.copy(); used = np.zeros(m, bool); stamp = np.full(n, -99); out = []; tm = 0; stack = []; cur = 0; nxt = 0; K = 16
    while nxt >= 0:
        cand = []
        for t in adj[off[nxt]:off[nxt + 1]]:
            if used[t]: continue
            used[t] = True; out.append(t)
            for v in I[t]: stack.append(v); cand.append(v); live[v] -= 1
            for v in I[t]:
                if tm - stamp[v] > K: stamp[v] = tm; tm += 1
        best, nx = -1, -1
        for v in cand:
            if live[v] > 0: p = tm - stamp[v] if tm - stamp[v] + 2 * live[v] <= K else 0
            else: continue
            if p > best: best, nx = p, v
        if nx < 0:
            while stack:
                v = stack.pop()
                if live[v] > 0: nx = v; break
            else:
                while cur < n and live[cur] <= 0: cur += 1
                nx = cur if cur < n else -1
        nxt = nx
    return I[np.array(out)]

def export(name, parts, digits=None):
    """parts：[{o:物件, tex:'own'|共用的名字, kind, metal, glow, tint:(rgb,128是不變), ao:頂點遮蔽, sss, name}]。座標換回網站的"""
    buf = bytearray(); G = []
    def add(a): 
        while len(buf) % 4: buf.append(0)
        at = len(buf); buf.extend(a.tobytes()); return [at, int(a.size)]
    for p in parts:
        o = p['o']; vi, nn, u, T = corners(o, p.get('uv')); V = to_w(verts(o))[vi]; nn = to_w(nn); u = np.stack([u[:, 0], 1 - u[:, 1]], 1); lo, hi = V.min(0), V.max(0); sz = np.maximum(hi - lo, 1e-6); ulo, uhi = u.min(0), u.max(0); us = np.maximum(uhi - ulo, 1e-6)
        P = np.round((V - lo) / sz * 65535).astype('<u2'); l1 = np.abs(nn).sum(1, keepdims=True); q = nn / np.maximum(l1, 1e-9); x, y = q[:, 0].copy(), q[:, 1].copy(); neg = q[:, 2] < 0; fx, fy = (1 - np.abs(y)) * np.where(x >= 0, 1, -1), (1 - np.abs(x)) * np.where(y >= 0, 1, -1); x[neg], y[neg] = fx[neg], fy[neg]; N = np.round(np.stack([x, y], 1) * 2047) * 16; N = np.clip(N, -32767, 32767).astype('<i2')
        U = np.round((u - ulo) / us * 65535).astype('<u2'); nv = len(o.data.vertices); tint = attr(o, 'tint', 3); tint = np.full((nv, 3), .5, 'f4') if tint is None else tint[:, :3]; ao = attr(o, 'ao'); ao = np.ones(nv, 'f4') if ao is None else ao; ss = attr(o, 'sss'); ss = np.full(nv, p.get('sss', 0.0), 'f4') if ss is None else ss
        C = np.round(np.clip(np.c_[tint * p.get('mul', 1.0), ao], 0, 1) * 255).astype('u1')[vi]; Sg = np.round(np.clip(ss, 0, 1) * 255).astype('u1')[vi]; X = None if attr(o, 'ext', 2) is None else np.round(np.clip(attr(o, 'ext', 2), 0, 1) * 65535).astype('<u2')[vi]
        key = np.c_[P, N, U, C, Sg] if X is None else np.c_[P, N, U, C, Sg, X]; _, first, inv = np.unique(key.astype('i4'), axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1)[T]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; I = order(I, len(first)); seen, idx = np.unique(I.ravel(), return_index=True); rank = np.empty(len(first), 'i8'); by = seen[np.argsort(idx)]; rank[by] = np.arange(len(by)); I = rank[I]; sel = first[by]
        n = len(sel); w = 2 if n < 65536 else 4; g = dict(tex=p.get('tex', 'own'), kind=p.get('kind', 'std'), metal=p.get('metal', 0.0), glow=p.get('glow', 0.0), n=n, base=int(I.size), pcs=[], lo=[round(float(v), 6) for v in lo], sz=[round(float(v), 6) for v in sz], ulo=[round(float(v), 6) for v in ulo], us=[round(float(v), 6) for v in us], w=w)
        if p.get('name'): g['name'] = p['name']
        g['P'] = add(P[sel]); g['N'] = add(N[sel]); g['U'] = add(U[sel]); g['C'] = add(C[sel]); g['S'] = add(Sg[sel]); 
        if X is not None: g['L'] = add(X[sel])
        g['I'] = add(I.astype('<u2' if w == 2 else '<u4')); G.append(g); log('  輸出', name, p.get('name', o.name), '頂點', n, '三角形', len(I))
    os.makedirs(OUT + '/m', exist_ok=True); f = OUT + '/m/%s.json' % name; json.dump(dict(g=G, b=base64.b64encode(bytes(buf)).decode()), open(f, 'w'), separators=(',', ':')); import gzip; log('  模型', name, os.path.getsize(f) // 1024, 'KB，壓縮後', len(gzip.compress(open(f, 'rb').read(), 9)) // 1024, 'KB')

# ---------- 先看看 ----------
def shot(path, at, dirs, d, size=420, spp=24, fov=34, cool=True, hide=(), world=True, light=1.0):
    """打像巷子裡的光，拍幾張。at、dirs 用網站的座標"""
    s = bpy.context.scene; s.render.resolution_x = s.render.resolution_y = size; s.cycles.samples = spp; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.get('pv') or bpy.data.worlds.new('pv'); old = s.world; s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.35, .45, .6, 1) if cool else (.6, .6, .6, 1); b.inputs[1].default_value = .55 * light; L = []; at = Vector(to_b(at) if world else at); k = d
    for p, e, c, r in ((( .9, 1.3, .9), 26, (1, .93, .85), .5), ((-1.2, .5, .3), 10, (.55, .75, 1), .8), ((.2, .7, -1.2), 14, (1, .7, .45), .5)):
        l = bpy.data.lights.new('pv', 'AREA'); l.energy = e * k * k * light; l.size = r * k; l.color = c; q = link(bpy.data.objects.new('pv', l)); q.location = at + Vector(to_b(np.array(p) * k)); q.rotation_euler = (at - q.location).to_track_quat('-Z', 'Y').to_euler(); L.append(q)
    c = bpy.data.cameras.new('pv'); c.angle = math.radians(fov); c.clip_start = .01; co = link(bpy.data.objects.new('pv', c)); s.camera = co; L.append(co); fs = []
    for o in hide: o.hide_render = True
    for i, v in enumerate(dirs):
        v = Vector(to_b(v) if world else v).normalized(); co.location = at + v * d; co.rotation_euler = (at - co.location).to_track_quat('-Z', 'Y').to_euler(); f = '%s_%d.png' % (path, i); s.render.filepath = f; bpy.ops.render.render(write_still=True); fs.append(f)
    for o in hide: o.hide_render = False
    drop(*L); s.world = old
    from PIL import Image
    im = [Image.open(f).convert('RGB') for f in fs]; W = Image.new('RGB', (size * len(im), size)); [W.paste(a, (i * size, 0)) for i, a in enumerate(im)]; W.save(path + '.jpg', quality=90); [os.remove(f) for f in fs]; log('  照片', path + '.jpg')

def vertex_ao(objs, floor=None, n=40, dist=.25, also=(), key='ao', eps=.0008):
    """每個頂點往外射很多條線，看有幾條被擋住。floor：地面高度（網站的 y）"""
    from mathutils.bvhtree import BVHTree
    V, F, at = [], [], 0
    for o in list(objs) + list(also): v = verts(o); m = o.data; m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('vertices', t); V.append(v); F.append(t.reshape(-1, 3) + at); at += len(v)
    if floor is not None: V.append(np.array([(-9, -9, floor), (9, -9, floor), (9, 9, floor), (-9, 9, floor)], float)); F.append(np.array([(0, 1, 2), (0, 2, 3)]) + at)
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); g = (1 + 5 ** .5) / 2; i = np.arange(n) + .5; ph = 2 * np.pi * i / g; ct = np.sqrt(1 - i / n); st = np.sqrt(i / n); D = np.stack([np.cos(ph) * st, np.sin(ph) * st, ct], 1)
    for o in objs:
        v = verts(o); nn = normals(o); a = np.empty(len(v))
        for k in range(len(v)):
            N = nn[k]; X = np.cross([0, 0, 1.] if abs(N[2]) < .9 else [1., 0, 0], N); X /= np.linalg.norm(X) + 1e-12; Y = np.cross(N, X); W = D[:, :1] * X + D[:, 1:2] * Y + D[:, 2:] * N; p = Vector(v[k] + N * eps); s = 0.0
            for w in W:
                h = T.ray_cast(p, Vector(w), dist)[3]
                if h is not None: s += 1 - (h / dist) ** 2 * .9
            a[k] = 1 - s / n
        set_attr(o, key, a)
def metres(o, tile):
    """把 UV 放大成真實的尺寸：一格 = tile 公尺"""
    m = o.data; m.calc_loop_triangles(); L = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('loops', L); T = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('vertices', T); u = uv(o)[L].reshape(-1, 3, 2); p = verts(o)[T].reshape(-1, 3, 3); a = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum(); e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; b = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); set_uv(o, uv(o) * math.sqrt(a / b) / tile)
def octa(d):
    """方向存成兩個 0 到 1 的數字"""
    d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); q = d / np.abs(d).sum(1, keepdims=True); x, y = q[:, 0].copy(), q[:, 1].copy(); neg = q[:, 2] < 0; fx, fy = (1 - np.abs(y)) * np.where(x >= 0, 1, -1), (1 - np.abs(x)) * np.where(y >= 0, 1, -1); x[neg], y[neg] = fx[neg], fy[neg]; return np.stack([x, y], 1) * .5 + .5
