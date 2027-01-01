"""身體那一截脖子：頭的脖子已經接到領子裡面，上面多出來的這段拿掉，才不會從領口露出兩層皮膚。跑完 dress.py 再跑：python3 neckcut.py 來源.json 輸出.json（可以是同一個 cookf.json）
只改那一塊的三角形清單，其他東西一個位元都不動。"""
import sys, json, base64, numpy as np
src, dst = sys.argv[1:3]; d = json.load(open(src, encoding='utf8')); b = bytearray(base64.b64decode(d['b'])); a = np.radians(29); NECK = .46; LOW = float(sys.argv[3]) if len(sys.argv) > 3 else .432
g = next(g for g in d['g'] if g['tex'] == 'skin'); assert not g['pcs'] and g['w'] == 2
P = np.frombuffer(bytes(b[g['P'][0]:g['P'][0] + g['P'][1] * 2]), '<u2').reshape(-1, 3) / 65535 * np.array(g['sz']) + np.array(g['lo'])
o, n = g['I']; T = np.frombuffer(bytes(b[o:o + n * 2]), '<u2').reshape(-1, 3); y = NECK + (P[:, 1] - NECK) * np.cos(a) + P[:, 2] * np.sin(a)          # 換成低頭以前的高度
keep = T[(y[T] < LOW).any(1)]; k = keep.size; b[o:o + k * 2] = keep.astype('<u2').tobytes(); g['I'] = [o, k]; g['base'] = k
d['b'] = base64.b64encode(bytes(b)).decode(); json.dump(d, open(dst, 'w', encoding='utf8'), separators=(',', ':')); print('脖子', len(T), '→', len(keep), '面')
