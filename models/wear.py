"""換撐傘的人頭上的東西：python wear.py 戴帽子之前的man.json 新的man.json 樣式 [crook.json]
樣式：wool 毛線帽、bucket 漁夫帽、bun 頭髮紮起來、scooter 安全帽。大衣、靴子照舊，只把原本藏在頭髮底下的頭拿掉。
有寫 crook.json 的話，垂著的左手順便改成勾著提把（carry.py），提把經過的四個位置寫進去給 bag.py 用"""
from hats import *
import handfix as hf, pack, zlib, base64, json
def frame_of(front, rear): A = np.array([.080, front]); B = np.array([-.115, rear]); k = (A - B) / np.linalg.norm(A - B); u = UP * k[0] - FW * k[1]; f = FW * k[0] + UP * k[1]; return u, f, A[1] * k[0] - A[0] * k[1]
FRONT = 124; WISPS = [(s * a, *q) for s in (1, -1) for a, *q in ((80, .0019, 1.448, .42), (83, .0012, 1.462, .16), (88, .0010, 1.478, -.20))]      # 頭髮塞到耳朵後面，耳前留幾小撮（離正前方幾度、多寬、垂到哪裡、往前飄多少）
def wool_hat(): 
    kn = quick('knit', '#888888'); u, f, h0 = frame_of(.002, -.046); b, top, _ = beanie(kn); dye(b, '#d8963a', 1.36); p, tip = pompom(top, u, kn); dye(p, '#fff0d2'); set_attr(p, 'tint', np.clip(attr(p, 'tint', 3)[:, :3] * tip[:, None] * 1.68, 0, 1)); return dict(hat=[(b, .05), (p, .007)], hair=locks(quick('hair', '#5a4a42'), u, f, h0, None, front=FRONT, wisps=WISPS), tex='knit', ears=True)
def bucket_hat():
    u, f, h0 = frame_of(.009, -.036); c_ = bucket(quick('cord', '#888888'), u, f, h0); [dye(o, '#d8c8a4', k) for o, k in zip(c_, (1, 1, 1, .86))]; return dict(hat=[(o, .05) for o in c_], hair=locks(quick('hair', '#5a4a42'), u, f, h0, None, front=FRONT, wisps=WISPS), tex='cord', ears=True)
def scooter():
    u, f, _ = frame_of(.012, -.010); c_ = helmet(quick('paint', '#dddddd'), quick('rubber', '#222222'), u, f); return dict(hat=[(o, .06) for o in c_], hair=locks(quick('hair', '#5a4a42'), UP, FW, -.050, None, front=62, bangs=False), tex='enamel')
def low_bun():
    kn = quick('knit', '#888888'); hr, sc, br = tied(quick('hair', '#5a4a42'), kn); dye(sc, '#d8963a', 1.36); return dict(hat=[(sc, .03)], hair=hr, tex='knit', brow=br)
def cosy(g, d):
    """圍巾前面拉高一點，蓋到鼻子"""
    mx = np.array([(1 << b) - 1 for b in g['pb']]); P = d['P'] / mx * np.array(g['sz']) + np.array(g['lo']); az = np.degrees(np.arctan2(P[:, 0], P[:, 2] - .04)); s_ = np.clip((P[:, 1] - 1.375) / .060, 0, 1); w = s_ * s_ * (3 - 2 * s_) * np.clip(np.cos(np.radians(np.clip(np.abs(az) * .95, 0, 90))), 0, 1) ** 1.2; P = P + np.stack([0 * w, w * .012, w * .005], 1); lo, hi = P.min(0), P.max(0); g = {**g, 'lo': np.round(lo, 6).tolist(), 'sz': np.round(hi - lo, 6).tolist()}; d['P'] = np.clip(np.round((P - np.array(g['lo'])) / np.array(g['sz']) * mx), 0, mx).astype(int); return g, d
def over(g, d, fc, gap=.0035):
    """圍巾蓋在鼻子和臉頰外面：被臉擋在後面的地方往前推，旁邊慢慢接回去。回傳推好的圍巾，和算遮蔽用的一份"""
    from mathutils.bvhtree import BVHTree
    mx = np.array([(1 << b) - 1 for b in g['pb']]); P = d['P'] / mx * np.array(g['sz']) + np.array(g['lo']); I = d['I']; v = to_w(verts(fc)); m = fc.data; m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('vertices', t); T = BVHTree.FromPolygons(v.tolist(), t.reshape(-1, 3).tolist()); need = np.zeros(len(P)); w0 = np.zeros(len(P), bool)
    for k, p in enumerate(P):
        if p[1] > 1.415 and p[2] > .055 and abs(p[0]) < .085:
            h = T.ray_cast(Vector((p[0], p[1], .40)), Vector((0, 0, -1)), .40)[0]
            if h is not None: need[k] = max(0, h[2] + gap - p[2]) if p[2] > h[2] - .026 else 0; w0[k] = True
    key = np.unique(np.round(P / .0004).astype(int), axis=0, return_inverse=True)[1].ravel(); n = key.max() + 1; N = np.zeros(n); np.maximum.at(N, key, need); e = key[np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]])]; e = np.concatenate([e, e[:, ::-1]]); Y = np.zeros(n); Y[key] = P[:, 1]; low = np.clip((Y - 1.395) / .035, 0, 1); S = N.copy()
    for _ in range(14): a_ = np.zeros(n); c_ = np.zeros(n); np.add.at(a_, e[:, 0], S[e[:, 1]]); np.add.at(c_, e[:, 0], 1); S = np.maximum(N, .35 * S + .65 * a_ / np.maximum(c_, 1)) * low
    P = P + np.stack([0 * need, .10 * S[key], S[key]], 1); Q = np.zeros((n, 3)); Q[key] = P; rim = np.clip((Q[:, 1] - 1.440) / .012, 0, 1) * np.clip((Q[:, 2] - .10) / .03, 0, 1)
    for _ in range(6): a_ = np.zeros((n, 3)); np.add.at(a_, e[:, 0], Q[e[:, 1]]); M = a_ / np.maximum(c_, 1)[:, None]; Q = Q + (M - Q) * (.5 * rim)[:, None]      # 上緣順一順
    for k in range(n):
        if rim[k] > 0 and abs(Q[k, 0]) < .085:
            h = T.ray_cast(Vector((Q[k, 0], Q[k, 1], .40)), Vector((0, 0, -1)), .40)[0]
            if h is not None and h[2] - .026 < Q[k, 2] < h[2] + gap * .7: Q[k, 2] = h[2] + gap * .7
    P = Q[key]; print('圍巾往前推最多 %.1f mm，推到的點 %d' % (S.max() * 1000, (S > .0005).sum())); lo, hi = P.min(0), P.max(0); g = {**g, 'lo': np.round(lo, 6).tolist(), 'sz': np.round(hi - lo, 6).tolist()}; d['P'] = np.clip(np.round((P - np.array(g['lo'])) / np.array(g['sz']) * mx), 0, mx).astype(int); return g, d, mesh('sc2', P, I.tolist(), quick('knit2', '#7d4a46'), True, True)
def tuck(fc, sc, gap=.004):
    """圍巾蓋住的那一段臉，收到布的後面（鼻尖才不會穿出來）"""
    from mathutils.bvhtree import BVHTree
    m = sc.data; m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('vertices', t); v = to_w(verts(sc)); T = BVHTree.FromPolygons(v.tolist(), t.reshape(-1, 3).tolist()); q = to_w(verts(fc)); k = 0
    for i, p in enumerate(q):
        if p[2] < .05: continue
        zs = [T.ray_cast(Vector((p[0] + dx, p[1] + dy, .40)), Vector((0, 0, -1)), .40)[0] for dx, dy in ((0, 0), (0, -.004), (.003, 0), (-.003, 0))]; zs = [z[2] for z in zs if z is not None and z[2] > .10]
        if len(zs) >= 2 and T.ray_cast(Vector((p[0], p[1] + .0015, .40)), Vector((0, 0, -1)), .40)[0] is not None and p[2] > min(zs) - gap: q[i, 2] = min(zs) - gap; k += 1
    set_verts(fc, to_b(q)); print('收到圍巾後面的點', k)
def lift(o, k):
    """臉上的暗處淡一點：k 是留下幾成"""
    a_ = attr(o, 'ao'); set_attr(o, 'ao', 1 - (1 - a_) * k)
def light(name, near):
    """近看少一點點、遠看再少很多。回傳做好的檔（需要 MESHOPT，見 README）"""
    import subprocess; subprocess.run(['node', D + 'thin.mjs', D + 'out/m', 'none', D + 'out/thin', name], check=True, env={**os.environ, 'NEAR': str(near)}); return D + 'out/thin/%s.json' % name
NEAR = .0003
STYLE = dict(wool=wool_hat, bucket=bucket_hat, scooter=scooter, bun=low_bun)
if __name__ == '__main__':
    src, dst, st_ = sys.argv[1:4]; old = json.load(open(src)); D_ = hf.unpack(old); names = [g['name'] for g in old['g']]; g, d = old['g'][0], D_[0]; mx = np.array([(1 << b) - 1 for b in g['pb']]); P = d['P'] / mx * np.array(g['sz']) + np.array(g['lo'])
    for k in 'IJ':
        if k in d: T = P[d[k]]; head = (T[:, :, 1].min(1) > 1.372) & (np.abs(T[:, :, 0]).max(1) < .115) & (T[:, :, 1].max(1) > 1.40); cb = hf.blocks(P, d[k]); tall = [c for c in np.unique(cb[head]) if T[cb == c][:, :, 1].max() > 1.55]; m = np.isin(cb, tall); print(k, '拿掉的三角形', m.sum(), '塊', len(tall), T[m].reshape(-1, 3).min(0).round(3), T[m].reshape(-1, 3).max(0).round(3)); d[k] = d[k][~m]
    g['base'] = int(d['I'].size)
    if len(sys.argv) > 4: import carry; c4 = carry.grip(g, d); print('提把經過', np.round(c4, 4).tolist()); json.dump(np.round(c4, 5).tolist(), open(sys.argv[4], 'w'))
    k_ = names.index('scarf'); D_[k_]['C'] = np.clip(np.round(D_[k_]['C'] * [1.55, 1.30, 1.25, 1]), 0, 255).astype(int); old['g'][k_], D_[k_] = cosy(old['g'][k_], D_[k_])
    W_ = STYLE[st_](); HR = W_['hair']; FC, P2 = face(quick('skin', '#c9a58c', .5), ears=W_.get('ears', 'brow' in W_)); LS = lashes(P2, quick('lash', '#1a1210')); old['g'][k_], D_[k_], S_ = over(old['g'][k_], D_[k_], FC); tuck(FC, S_); dye(HR, '#86543a', 1.42); set_attr(HR, 'tint', attr(HR, 'tint', 3)[:, :3] * (1 - .45 * attr(HR, 'deep'))[:, None]); hats_ = [o for o, _ in W_['hat']]
    for o, r_ in W_['hat']:
        vertex_ao([o], n=24, dist=r_, also=[HR])
        if r_ < .01: lift(o, .34)                                             # 毛球縫裡的暗處淡一點
    vertex_ao([HR], n=24, dist=.05, also=[S_] + hats_); vertex_ao([FC], n=32, dist=.05, also=[S_, HR] + hats_); lift(FC, .50); hat = join(hats_, 'hat'); fc = join([FC, LS] + ([dye(W_['brow'], '#6b5446') or W_['brow']] if 'brow' in W_ else []), 'face')
    for o in (hat, HR, fc): set_attr(o, 'ext', np.zeros((len(o.data.vertices), 2)))
    nm_ = 'wear_' + st_; export(nm_, [dict(o=HR, tex='hair', name='hair'), dict(o=hat, tex=W_['tex'], name='hat'), dict(o=fc, tex='own', name='face')]); new = pack.pack(json.load(open(light(nm_, NEAR))))
    keep = [i for i, n in enumerate(names) if n in ('man', 'leg', 'scarf')]; tt = [hf.repack(old['g'][i], D_[i]) for i in keep]; z = b''.join(hf.raw_(x) for x in tt) + hf.raw_(new); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); out = dict(old); out['g'] = [x['g'][0] for x in tt] + new['g']; out['n'] = len(z); out['b'] = base64.b64encode(c.compress(z) + c.flush()).decode(); open(dst, 'w').write(json.dumps(out, separators=(',', ':'))); print('檔案', os.path.getsize(src) // 1024, '→', os.path.getsize(dst) // 1024, 'KB', {x['name']: x['n'] for x in out['g']})
