"""只重做撐傘的人的頭髮：python hairfix.py 原本的man.json 新的man.json（衣服、圍巾、靴子一個位元組都不動）"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from man import *
import pack, zlib, base64, json
hv = BP[sorted({i for f in bf for i in f})]; hv = hv[(hv[:, 1] > 1.40) & (np.abs(hv[:, 0]) < .12)]
Sc = scarf(tree, quick('knit', '#7d4a46'), n=92, K=26); H = hair(hv, bvh([(BP, bf)]), quick('hair', '#5a4a42', .8), seg=10, kk=3, hole=bvh([(to_w(verts(Sc)), [tuple(q.vertices) for q in Sc.data.polygons])]))
n = len(H.data.vertices); set_attr(H, 'tint', np.tile(np.array([int('#5a4a42'[i:i + 2], 16) / 255 for i in (1, 3, 5)]) * .5 * .92, (n, 1)) * (1 - .5 * attr(H, 'deep'))[:, None]); set_attr(H, 'ext', np.zeros((n, 2)))
vertex_ao([H], n=24, dist=.05, also=[Sc]); export('manhair', [dict(o=H, tex='hair', name='hair')])
raw = lambda j: zlib.decompress(base64.b64decode(j['b']), -15); size = lambda g: g['n'] * (19 + (4 if g.get('L') else 0)) + g['ni'] * (2 if g['w'] == 2 else 3) + g.get('nj', 0) * (2 if g['w'] == 2 else 3)
src, dst = sys.argv[1], sys.argv[2]; old = json.load(open(src)); new = pack.pack(json.load(open(D + 'out/m/manhair.json'))); a, b = raw(old), raw(new); k = [size(g) for g in old['g']]; assert sum(k) == len(a) == old['n'], (k, len(a), old['n']); assert size(new['g'][0]) == len(b); assert old['g'][-1]['name'] == 'hair' == new['g'][0]['name']
z = a[:-k[-1]] + b; c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); old['g'][-1] = new['g'][0]; old['n'] = len(z); old['b'] = base64.b64encode(c.compress(z) + c.flush()).decode(); open(dst, 'w').write(json.dumps(old, separators=(',', ':'))); print('頭髮的點', new['g'][0]['n'], '檔案', os.path.getsize(dst) // 1024, 'KB')
