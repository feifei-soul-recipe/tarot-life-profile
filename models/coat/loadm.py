"""讀網站的模型檔（v2 壓縮過的），回傳每一個零件的點、法線、貼圖座標、顏色、面；遠看的那份在 J"""
import json, base64, zlib, numpy as np
def oct_(e): z = 1 - np.abs(e).sum(1); x = np.where(z < 0, (1 - np.abs(e[:, 1])) * np.where(e[:, 0] < 0, -1, 1), e[:, 0]); y = np.where(z < 0, (1 - np.abs(e[:, 0])) * np.where(e[:, 1] < 0, -1, 1), e[:, 1]); v = np.stack([x, y, z], 1); return v / np.linalg.norm(v, axis=1, keepdims=True)
def load(p):
    j = json.load(open(p)); a = np.frombuffer(zlib.decompress(base64.b64decode(j['b']), -15), 'u1').astype('i8'); at = 0; R = {}
    def col(n):
        nonlocal at; x = a[at:at + n] | a[at + n:at + 2 * n] << 8; at += 2 * n; return np.cumsum((x >> 1) ^ -(x & 1)) & 65535
    def byte(n):
        nonlocal at; x = a[at:at + n]; at += n; return np.cumsum(x) & 255
    for g in j['g']:
        n = g['n']; q = dict(g=g); q['P'] = np.stack([col(n) * (g['sz'][k] / ((1 << g['pb'][k]) - 1)) + g['lo'][k] for k in range(3)], 1); q['N'] = oct_(np.stack([(col(n) - 511) / 511 for _ in range(2)], 1)); q['U'] = np.stack([col(n) * g['us'][k] / 8191 + g['ulo'][k] for k in range(2)], 1); q['C'] = np.stack([byte(n) for _ in range(4)], 1); q['S'] = byte(n); q['L'] = np.stack([col(n) for _ in range(2)], 1) / 4095. if g.get('L') else np.zeros((n, 2))
        m, w = g['ni'], g['w'] if g['w'] == 2 else 3; x = sum(a[at + k * m:at + (k + 1) * m] << (8 * k) for k in range(w)); at += m * w; hi = 0; I = np.zeros(m, 'i8')
        for i in range(m):
            v = hi - x[i]; I[i] = v; hi += v == hi
        q['I'] = I.reshape(-1, 3)[:g['base'] // 3 if not isinstance(g['base'], list) else g['base'][0] // 3]
        if g.get('nj'):
            m = g['nj'] // 3; rd = lambda: sum(a[at + k * m:at + (k + 1) * m] << (8 * k) for k in range(w)); J = np.zeros((m, 3), 'i8'); J[:, 0] = np.cumsum(rd()); at += m * w
            for k in (1, 2): x = rd(); J[:, k] = J[:, k - 1] + ((x >> 1) ^ -(x & 1)); at += m * w
            q['J'] = J & (0xffff if g['w'] == 2 else 0xffffff)
        R[g['name']] = q
    return R
