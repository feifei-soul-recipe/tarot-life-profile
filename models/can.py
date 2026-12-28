"""心情販賣機掉出來的那一罐：瓶身、鋁蓋、拉環、底。瓶身的圖是網頁畫的（signs.js 的 tex.can），鋁的地方是一張小小的髮絲紋
python can.py look 名字 → 先看看；python can.py bake → out/m/can.json。站在 y=0，正面朝 +z"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, HERE)
from mats import *
reset(); D = HERE + '/'; H, R, SG = .262, .0465, 56
ALU = steel('alu', '#c9cccb', .26, 'n'); INK = quick('ink', '#7d6a8c', .34)
# ---- 瓶身：從底下的斜邊一路包到瓶口，跟櫥窗裡的那幾罐一樣大
Y0, Y1 = .0022, .2534
wrap = lathe('wrap', [(.0388, Y0), (.0402, .0034), (.0432, .0066), (.0454, .0100), (.0463, .0135), (.0465, .0175), (.0465, .070), (.0465, .124), (.0465, .178), (.0465, .2262), (.0464, .2320), (.0459, .2368), (.0449, .2412), (.0436, .2452), (.0424, .2486), (.0415, .2514), (.0410, Y1)], seg=SG, mat=INK)
# ---- 蓋子：捲邊、凹下去的一圈、中間的平面
L = [lathe('lid', [(.0410, .2532), (.0414, .2546), (.0422, .2556), (.0428, .2572), (.0430, .2594), (.0426, .2611), (.0417, .2620), (.0407, .2616), (.0400, .2602), (.0396, .2570), (.0392, .2536), (.0386, .2512), (.0376, .2502), (.0366, .2509), (.0360, .2528), (.0352, .2539), (.0335, .2542), (.0334, .2549), (.0326, .2549), (.0325, .2542), (.0170, .2542), (0, .2542)], seg=SG, mat=ALU)]
flat = lambda o, y, tilt=0.0, at=(0, 0): (lambda v: set_verts(o, to_b(np.stack([v[:, 0] + at[0], y + v[:, 2] * math.cos(tilt) - v[:, 1] * math.sin(tilt), at[1] - v[:, 1] * math.cos(tilt) - v[:, 2] * math.sin(tilt)], 1))))(to_w(verts(o))) or o       # 平放：畫的時候是 x、y，放下來變成 x、z
an = np.arange(40) / 40 * 2 * np.pi; T0 = .2542
L.append(tube('score', np.stack([np.cos(an) * .0128, 0 * an + T0, .0178 + np.sin(an) * .0132], 1), .00062, 6, ALU, closed=True))       # 拉開的那一圈線
L.append(lathe('dish', [(.0088, 0), (.0080, .0007), (.0066, .0007), (.0056, .0001), (0, .0001)][::-1], (0, T0, .0205), 28, ALU, 'y'))
# 拉環：前面壓著開口，後面一個洞可以勾手指
tab = poly('tab', [(x * (1.0 if y > 0 else 1 - .10 * min(1, -y / .018)), y) for x, y in rrect(.0236, .0370, .0112, 8)], .0019, 0, .0008, 2, ALU, holes=[rrect(.0136, .0118, .0056, 7, (0, .0092))[::-1]]); L.append(flat(tab, T0 + .0018, math.radians(-2.2), (0, -.0042)))
bead = tube('bead', [(x, y, 0) for x, y in rrect(.0208, .0342, .0100, 8)], .00075, 6, ALU, closed=True); L.append(flat(bead, T0 + .0037, math.radians(-2.2), (0, -.0042)))
L.append(lathe('rivet', [(.0052, 0), (.0050, .0030), (.0044, .0038), (.0032, .0040), (.0028, .0034), (0, .0033)][::-1], (0, T0 + .0008, .0030), 24, ALU, 'y'))
L.append(tube('slit', [(math.cos(t) * .0072, T0 + .0040, .0030 + math.sin(t) * .0066) for t in np.linspace(math.radians(200), math.radians(-20), 16)], .00045, 5, ALU))
# ---- 底：站著的那一圈、往裡凹的底
L.append(lathe('base', [(.0390, .0024), (.0382, .0009), (.0366, 0), (.0352, .0008), (.0342, .0030), (.0330, .0062), (.0290, .0106), (.0200, .0142), (.0100, .0157), (0, .0161)], seg=SG, mat=ALU))
for o in L:
    with bm(o) as b: bmesh.ops.recalc_face_normals(b, faces=b.faces)
def out(o, want):
    """法線朝外：want 是這一片中心大概該朝的方向"""
    v, n = to_w(verts(o)), to_w(normals(o)); k = want(v, n)
    if k < 0:
        with bm(o) as b: bmesh.ops.reverse_faces(b, faces=b.faces)
side = lambda v, n: (np.stack([v[:, 0], v[:, 2]], 1) * np.stack([n[:, 0], n[:, 2]], 1)).sum(); up = lambda v, n: n[np.hypot(v[:, 0], v[:, 2]) < .02][:, 1].sum(); down = lambda v, n: -up(v, n)
out(wrap, side); out(L[0], up); out(L[2], up); out(L[-1], down)
if __name__ == '__main__':
    if sys.argv[1] == 'look': shot(D + sys.argv[2], (0, .15, 0), [(-.25, .35, 1), (.3, 1.2, .8), (.4, -.9, .8)], .55, size=520, spp=24)
    if sys.argv[1] == 'bake':
        m = join(L, 'metal'); unwrap(m); metres(m, .10); vertex_ao([wrap, m], n=72, dist=.022); a = attr(m, 'ao'); set_attr(m, 'ao', np.clip(a, .12, 1)); set_attr(m, 'tint', np.full((len(m.data.vertices), 3), .56)); set_attr(m, 'sss', np.zeros(len(m.data.vertices)))
        set_attr(wrap, 'tint', np.full((len(wrap.data.vertices), 3), .60)); set_attr(wrap, 'sss', np.zeros(len(wrap.data.vertices)))
        # 瓶身的貼圖座標：繞一圈是 0 到 1，正面在 .25、背面在 .75，接縫在左邊沒有字的地方
        me = wrap.data; vv = to_w(verts(wrap)); u = np.empty((len(me.loops), 2)); 
        for p in me.polygons:
            c = np.mean([vv[i] for i in p.vertices], 0); q = (math.atan2(c[0], c[2]) / (2 * math.pi) + .25) % 1
            for li in p.loop_indices: x = vv[me.loops[li].vertex_index]; t = math.atan2(x[0], x[2]) / (2 * math.pi) + .25; t += round(q - t); u[li] = (t, (x[1] - Y0) / (Y1 - Y0))
        if not me.uv_layers: me.uv_layers.new(name='uv')
        set_uv(wrap, u); log('瓶身座標', u.min(0), u.max(0)); export('can', [dict(o=wrap, tex='none', name='wrap'), dict(o=m, tex='none', metal=1.0, name='metal')])
