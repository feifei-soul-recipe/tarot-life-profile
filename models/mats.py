"""共用的材質：烤漆、不鏽鋼、塑膠、橡膠、木頭、紙板、水泥、玻璃罐……都會舊、會髒、邊緣會磨掉。單位是公尺"""
from kit2 import *

def _round(s, r=.002, n=6): b = s._n('ShaderNodeBevel', samples=n); b.inputs['Radius'].default_value = r; return S(s.t, b.outputs[0], 3)
Mat.round = _round
def _streak(s, k=1.0, seed=0.0):
    """雨水往下流的痕跡：直的長條"""
    w = s.w(); return s.noise(1, 5, .55, p=s.vec(w[0] * 55 * k + seed, w[1] * 2.2 * k, w[2] * 55 * k)).step(.40, .72)
Mat.streak = _streak
def _beads(s, size=.0045, amount=.35, up=True):
    """停在上面的雨珠：回傳高度（公尺）"""
    d = s.voro(1 / size, rnd=1.0); c = s.voro(1 / size, out='Color')[0]; r = c * .42 + .10; q = (1 - (d / r).min(1.0) ** 2).max(0) ** .5; on = c.gt(1 - amount); h = q * r * size * .55 * on; return h * S(s.t, s._n('ShaderNodeNewGeometry').outputs['Normal'], 3)[2].step(.15, .5) if up else h
Mat.beads = _beads

LOOK = bool(os.environ.get('LOOK'))
def quick(name, col, rough=.4, metal=0.0): m = Mat(name); m.done(col=col, rough=rough, metal=metal); return m.m
def fast(metal=0.0):
    """LOOK=1 的時候只上單純的顏色，看形狀用"""
    def d(f):
        def g(name, *a, **k):
            if not LOOK: return f(name, *a, **k)
            import inspect; b = inspect.signature(f).bind(name, *a, **k); b.apply_defaults(); q = b.arguments; return quick(name, q.get('paint') or q['col'], q['rough'], metal)
        return g
    return d
@fast()
def painted(name, col, under='#7a746c', rust='#5a2f1c', rough=.36, wear=1.0, dirt=1.0, peel=.6, r=.0022, var=.16, rain=True, ao=.05, sheen=0.0):
    """烤漆的鐵：邊緣磨到露出底色，接縫積灰，雨水流過的痕跡"""
    m = Mat(name); n1, n2, n3 = m.noise(9, 4), m.noise(60, 5, .6), m.noise(420, 3); e = m.edge(r * 1.25); a = m.ao(ao); w = (e * 1.5 + (n2 - .52) * 1.6).step(.62, .86) * wear; chip = (m.noise(26, 6, .62).step(.70, .735)) * m.noise(5, 2).step(.52, .62) * wear; w = w.max(chip)
    g = ((1 - a) * 1.5 + (m.streak() * .42) * (n1.step(.35, .7)) + (n2 - .5) * .35).max(0).min(1) * dirt; c = m.mix((n1 - .5) * var * 2 + .5, tuple(x * (1 - var) for x in lin(col)), tuple(min(1, x * (1 + var)) for x in lin(col))); c = m.mix(g * .62, c, '#2b2620'); rr = m.noise(34, 4).step(.42, .60); c = m.mix(w, c, m.mix(rr, under, rust)); h = n3 * .000028 * peel - w * .00016 + n1 * .0004 * peel
    if rain: h = h + m.beads(.0050, .30) * .8
    m.done(col=c, rough=m.mix(w, (n2 - .5) * .22 + rough + g * .30, .78), height=h, normal=m.round(r)); return m.m
@fast(1.0)
def steel(name, col='#a9adad', rough=.30, brushed='y', dirt=1.0, r=.0012, ao=.03, scratch=1.0):
    """不鏽鋼：拉絲、刮痕、指印"""
    m = Mat(name); w = m.w(); p = dict(y=(900, 14, 900), x=(14, 900, 900), z=(900, 900, 14), n=(300, 300, 300))[brushed]; b = m.noise(1, 3, .6, p=w * p); n1 = m.noise(16, 4); sc = m.noise(1, 2, .5, p=w * (260, 34, 60) + m.noise(6, 2) * 9).step(.70, .73) * scratch; a = m.ao(ao); g = ((1 - a) * 1.6 + (m.noise(48, 5) - .55) * .5).max(0).min(1) * dirt; c = m.mix(g * .7, m.mix(b, tuple(x * .82 for x in lin(col)), tuple(min(1, x * 1.12) for x in lin(col))), '#2a241d'); m.done(col=c, rough=(b - .5) * .16 + (n1 - .5) * .22 + rough + g * .35 + sc * .12, height=b * .00002 - sc * .00004, normal=m.round(r), metal=1); return m.m
@fast()
def plastic(name, col, rough=.40, r=.0016, dirt=.8, grain=.5, scuff=1.0, ao=.03, var=.06):
    m = Mat(name); n2, n3 = m.noise(70, 5, .6), m.noise(900, 2); a = m.ao(ao); e = m.edge(r * 1.3); g = ((1 - a) * 1.4 + (n2 - .56) * .5).max(0).min(1) * dirt; s = (e * 1.2 + (n2 - .5) * 1.2).step(.6, 1.0) * scuff; c0 = lin(col); c = m.mix(m.noise(12, 3), tuple(x * (1 - var) for x in c0), tuple(min(1, x * (1 + var)) for x in c0)); c = m.mix(g * .55, c, '#26211c'); c = m.mix(s * .5, c, tuple(min(1, x * 1.5 + .035) for x in c0)); m.done(col=c, rough=(n2 - .5) * .16 + rough + g * .22 + s * .12, height=n3 * .00003 * grain, normal=m.round(r)); return m.m
def rubber(name, col='#1b1a1a', rough=.72, r=.0014): return plastic(name, col, rough, r, 1.0, 1.4, .6)
@fast()
def wood(name, col='#6b5238', dark='#3a2a1c', axis='x', rough=.62, r=.0022, scale=1.0, dirt=1.0, paint=None, gap=None):
    """木頭：axis 是木紋的方向。paint：上過漆，邊緣磨掉露出木頭"""
    m = Mat(name); w = m.w(); k = {'x': (3, 42, 42), 'y': (42, 3, 42), 'z': (42, 42, 3)}[axis]; warp = m.noise(3.2, 2, col=True) * .9; g1 = m.noise(1, 6, .62, p=(w * k) * scale + warp, warp=.6); ringv = ((m.noise(1, 2, .5, p=(w * tuple(x * .30 for x in k)) * scale + warp) * 9).fract() - .5).abs() * 2; f = m.noise(1, 3, .7, p=w * tuple(x * 9 for x in k)); a = m.ao(.04); e = m.edge(r * 1.3); d = ((1 - a) * 1.5).min(1) * dirt; c = m.mix((g1 * .6 + ringv * .4), col, dark); c = m.mix(f.step(.52, .78) * .45, c, dark); h = ringv * -.00016 + g1 * .00035 - f * .00012
    if paint: wr = (e * 1.5 + (g1 - .5) * 1.4 + (m.noise(22, 5) - .5) * 1.0).step(.55, .72); pc = m.mix(m.noise(7, 3), tuple(x * .82 for x in lin(paint)), tuple(min(1, x * 1.14) for x in lin(paint))); c = m.mix(wr, pc, c); h = h * m.mix(wr, .45, 1.0) - wr * .0002; rough_ = m.mix(wr, .42, .78)
    else: rough_ = (g1 - .5) * .3 + rough
    c = m.mix(d * .65, c, '#1c1712'); m.done(col=c, rough=rough_, height=h, normal=m.round(r)); return m.m
@fast()
def concrete(name, col='#8d8a83', rough=.85, r=.004): m = Mat(name); n, n2 = m.noise(12, 6, .6), m.noise(190, 4, .7); pit = m.voro(120).step(.18, .06) * m.noise(30, 2).step(.45, .6); a = m.ao(.06); m.done(col=m.mix(((1 - a) * 1.4 + (n - .5) * .8).max(0).min(1) * .7, m.mix(n2, tuple(x * .8 for x in lin(col)), col), '#37342e'), rough=rough, height=n * .0010 + n2 * .00025 - pit * .0010, normal=m.round(r, 8)); return m.m
def glow(name, col): m = Mat(name); m.done(col=col, rough=.5); return m.m

def dense(k, *obs):
    for o in obs: o['k'] = k
    return obs[0] if len(obs) == 1 else obs
def prop(name, objs, size=1024, nsize=None, sharpd=40, smart=66, margin=.003, floor=(), ao_dist=.22, aospp=48, keep=(), q=82, nq=84, over=2, look=None, cavity=.35, group=None, dec=None, uvs=True, wn=True):
    """把一堆物件合成一個，展開、烘焙、輸出。keep：要分開輸出的 [(名字, 物件清單)]（共用同一張貼圖）。每個物件可以有 metal 屬性"""
    sets = [(None, objs), *keep]; J = []
    for k, os_ in sets:
        for o in os_:
            xform(o); set_attr(o, 'k', np.full(len(o.data.vertices), float(o.get('k', 1.0)))); mt = [bool(x and x.node_tree and not isinstance(x, str) and x.node_tree.nodes.get('bake_metal') and x.node_tree.nodes['bake_metal'].inputs[0].default_value[0] > .5) for x in o.data.materials] or [False]; o.data['m'] = 0; f = np.empty(len(o.data.polygons), 'i4'); o.data.polygons.foreach_get('material_index', f); v = np.zeros(len(o.data.vertices), 'f4'); 
            for p, i in zip(o.data.polygons, f):
                if mt[min(i, len(mt) - 1)]:
                    for q_ in p.vertices: v[q_] = 1.0
            s0 = attr(o, 'sss'); set_attr(o, 'sss', np.where(v > .5, 1.0, 0 if s0 is None else s0))
            for l in list(o.data.uv_layers)[1 if uvs is False else 0:]: o.data.uv_layers.remove(l)
        j = join([weighted(o) if wn else o for o in os_], k or name); J.append(j); log(k or name, "合好")
    # 全部放在同一張圖上：先合起來展開，再照順序拆回去
    A = J[0] if len(J) == 1 else join([copy(j) for j in J], name + '_all'); unwrap(A, 'smart', smart, margin, pack=False); vi = np.empty(len(A.data.loops), 'i4'); A.data.loops.foreach_get('vertex_index', vi); set_uv(A, uv(A) * np.asarray(attr(A, 'k')).reshape(-1)[vi][:, None]); pack(A, margin); U = uv(A).copy(); at = 0   # k：哪些東西要多給一點格子
    if len(J) > 1:
        for j in J: n = len(j.data.loops); set_uv(j, U[at:at + n]); at += n
    log(name, '展開好了', len(A.data.vertices)); hide = [o for o in bpy.context.scene.objects if o not in J and o is not A and o not in floor]; B = None
    if len(J) > 1:
        for j in J[1:]: j.hide_render = True
    B = bake(A, (), size, over, floor=floor, ao=aospp, ao_dist=ao_dist, margin=8); save_tex(name, B, nsize or size, q, nq, cavity=cavity); 
    return J, A, B
