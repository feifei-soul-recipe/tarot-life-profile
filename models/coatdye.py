"""大衣換顏色：python coatdye.py man.json man_a.webp 新的man_a.webp '#大衣的顏色' ['#領子的顏色']
只動大衣那幾塊（照模型的貼圖位置圈出來），手、長褲、靴子不變；布紋、陰影、透明度裡的縫都照舊"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import handfix as hf, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
old = json.load(open(sys.argv[1])); D_ = hf.unpack(old); g, d = old['g'][0], D_[0]; assert g['name'] == 'man'; mx = np.array([(1 << b) - 1 for b in g['pb']]); P = d['P'] / mx * np.array(g['sz']) + np.array(g['lo']); I = d['I']; cb = hf.blocks(P, I); T = P[I]; hand = np.zeros(len(I), bool)
for c in np.unique(cb):
    m = cb == c; t = T[m]
    if m.sum() > 900 and ((t[:, :, 0].min() > .10 and t[:, :, 1].max() < .92) or (t[:, :, 1].min() > 1.10 and t[:, :, 0].max() < -.05 and t[:, :, 2].min() > .15)): hand |= m
print('手', hand.sum(), '大衣', (~hand).sum()); im = Image.open(sys.argv[2]).convert('RGBA'); W, H = im.size; UV = d['U'] / 8191 * np.array(g['us']) + np.array(g['ulo'])
def raster(tr): q = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(q); [dr.polygon([(float(u) * W, float(v) * H) for u, v in UV[t]], fill=255) for t in tr]; return np.asarray(q) > 0
coat, skin = raster(I[~hand]), raster(I[hand]); others = np.zeros((H, W), bool)
for g2, d2 in zip(old['g'][1:], D_[1:]):
    if g2['tex'] == 'own': U2 = d2['U'] / 8191 * np.array(g2['us']) + np.array(g2['ulo']); q = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(q); [dr.polygon([(float(u) * W, float(v) * H) for u, v in U2[t]], fill=255) for t in d2['I']]; others |= np.asarray(q) > 0
near = nd.distance_transform_edt(~coat); far = np.minimum(nd.distance_transform_edt(~skin), nd.distance_transform_edt(~others)); m = (near <= 6) & (near < far); print('大衣佔貼圖 %.0f%%' % (m.mean() * 100))
a = np.asarray(im).astype(float) / 255; lin = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4); L = lin @ [.2126, .7152, .0722]; md = np.median(L[coat]); hexlin = lambda h: (lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])); c = np.broadcast_to(hexlin(sys.argv[4]), lin.shape).copy()
if len(sys.argv) > 5:      # 領子另外一個顏色
    big = [k for k in np.unique(cb) if 700 < (cb == k).sum() < 1400 and 1.38 < T[cb == k][:, :, 1].max() < 1.43]; assert len(big) == 1, big; cl = raster(I[(cb == big[0]) & (T[:, :, 1].min(1) > 1.10)]); oth = raster(I[~((cb == big[0]) & (T[:, :, 1].min(1) > 1.10))]); k_ = nd.distance_transform_edt(~cl); cm = (k_ <= 4) & (k_ < nd.distance_transform_edt(~oth)); c[cm] = hexlin(sys.argv[5]); print('領子佔 %.1f%%' % (cm.mean() * 100))
r_ = L / md; r_ = np.where(r_ < .62, .62 - (.62 - r_) * .34, r_); r_ = np.clip(r_, 0, 1.8)[..., None]; new = c * r_ ** .92 * (1 + .10 * (r_ - 1) * np.array([.4, 0, -.6])); ratio = nd.median_filter((a[..., 0] + .02) / (a[..., 1] + .02), 3); bt = raster(I[np.isin(cb, [k for k in np.unique(cb) if 100 < (cb == k).sum() < 200 and np.ptp(T[cb == k].reshape(-1, 3), axis=0).max() < .04])]); bt = nd.binary_dilation(bt, iterations=2) & ~nd.binary_erosion(m & ~bt, iterations=5); print('扣子 %.2f%%' % (bt.mean() * 100)); w = (np.clip((1.16 - ratio) / .07, 0, 1) * m * ~bt)[..., None]; out = lin * (1 - w) + new * w; out = np.where(out <= .0031308, out * 12.92, 1.055 * np.clip(out, 0, 1) ** (1 / 2.4) - .055)
sm = coat & ~nd.binary_dilation(skin, iterations=3) & (w[..., 0] < .9) & ~bt; lb, k_ = nd.label(sm, np.ones((3, 3))); sz = np.bincount(lb.ravel()); sm = nd.binary_dilation(sm & (sz[lb] < 60), iterations=1) & ~nd.binary_dilation(skin, iterations=2); oo = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); out = np.where(sm[..., None], oo * .97, out); print('烤進去的雜點', sm.sum()); a[..., 3] = np.where(sm, .8, a[..., 3])
al = a[..., 3]; print('縫的暗', np.percentile(al[coat], [1, 5, 25, 50]).round(2)); lo_ = np.where(al < .60, .60 - (.60 - al) * .40, al); al = al * (1 - w[..., 0]) + lo_ * w[..., 0]
print('原本的中間值', np.round(np.median(a[..., :3][coat], 0) * 255), '→', np.round(np.median(out[coat], 0) * 255)); Image.fromarray((np.dstack([np.clip(out, 0, 1), al]) * 255 + .5).astype('u1'), 'RGBA').save(sys.argv[3], quality=86, method=6, exact=True)
