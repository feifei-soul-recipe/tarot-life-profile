"""讀寫壓過的模型檔（pack.py 的反過來）。從 handfix.py 抄出來的，不需要 Blender"""
import zlib, base64, numpy as np, pack
raw_ = lambda j: zlib.decompress(base64.b64decode(j['b']), -15); size = lambda g: g['n'] * (19 + (4 if g.get('L') else 0)) + (g['ni'] + g.get('nj', 0)) * (2 if g['w'] == 2 else 3)
def unpack(j):
    """pack.py 的反過來：回傳每一組的整數"""
    b = np.frombuffer(raw_(j), 'u1'); at = 0; out = []
    def take(n, w=2):
        nonlocal at
        v = sum(b[at + n * k:at + n * (k + 1)].astype('i8') << (8 * k) for k in range(w)); at += n * w; return v
    uz = lambda v: (v >> 1) ^ -(v & 1); cum = lambda n: np.cumsum(uz(take(n))) & 65535
    for g in j['g']:
        n, w = g['n'], 2 if g['w'] == 2 else 3; d = dict(P=np.stack([cum(n) for _ in range(3)], 1), N=np.stack([cum(n) for _ in range(2)], 1), U=np.stack([cum(n) for _ in range(2)], 1), C=np.stack([np.cumsum(take(n, 1)) & 255 for _ in range(4)], 1), S=np.cumsum(take(n, 1)) & 255)
        if g.get('L'): d['L'] = np.stack([cum(n) for _ in range(2)], 1)
        v = take(g['ni'], w).tolist(); I = []; h = 0
        for x in v: i = h - x; I.append(i); h = max(h, i + 1)
        d['I'] = np.array(I).reshape(-1, 3)
        if g.get('nj'): m = g['nj'] // 3; a = np.cumsum(take(m, w)); c = a + uz(take(m, w)); d['J'] = np.stack([a, c, c + uz(take(m, w))], 1)
        out.append(d)
    assert at == len(b); return out
def repack(g, d):
    """整數換回還沒壓的格式，再交給 pack.py"""
    b, at, h = [], 0, {k: v for k, v in g.items() if k not in ('pb', 'ni', 'nj', 'L')}
    def put(k, a, t): nonlocal at; s = a.astype(t).tobytes(); h[k] = [at, a.size]; s += b'\0' * (-len(s) % 4); b.append(s); at += len(s)
    f = lambda a, m: np.round(a / m * 65535); wi = '<u2' if g['w'] == 2 else '<u4'; put('P', np.stack([f(d['P'][:, i], (1 << g['pb'][i]) - 1) for i in range(3)], 1), '<u2'); put('N', np.round((d['N'] - 511) / 511 * 32767), '<i2'); put('U', f(d['U'], 8191), '<u2'); put('C', d['C'], 'u1'); put('S', d['S'], 'u1')
    if 'L' in d: put('L', d['L'] << 4, '<u2')
    put('I', d['I'], wi)
    if 'J' in d: put('J', d['J'], wi)
    h['n'] = len(d['P']); return pack.pack(dict(g=[h], b=base64.b64encode(b''.join(b)).decode()))
def octd(n): v = (n - 511) / 511.; z = 1 - np.abs(v).sum(1); t = np.clip(-z, 0, 1)[:, None]; v = v - np.where(v >= 0, 1, -1) * t; r = np.c_[v, z]; return r / np.linalg.norm(r, axis=1, keepdims=True)
def octe(v): v = v / np.abs(v).sum(1, keepdims=True); a = v[:, :2].copy(); s = np.where(a >= 0, 1., -1.); a = np.where(v[:, 2:] < 0, (1 - np.abs(a[:, ::-1])) * s, a); return np.round(a * 511).astype(int) + 511
