"""把模型檔變小：座標、法線、貼圖座標少留幾個看不出來的位數，跟前一個點相減，高低位元組分開排，再壓縮。
   python pack.py 來源資料夾 目的資料夾 [名字…]"""
import sys, json, base64, zlib, gzip, os, math, numpy as np
def zz(a): a = a.astype('i4'); return ((a << 1) ^ (a >> 31)).astype('u4')
def dl(a): d = np.diff(a.astype('i4'), axis=0, prepend=0); return zz((d + 32768) % 65536 - 32768)      # 超過 16 位元就繞回去
def planes(a, w=2):
    a = np.asarray(a, 'u4'); return b''.join(((a >> (8 * k)) & 255).astype('u1').tobytes() for k in range(w))
def pack(j, step=.00014):
    """位置最細到 0.14 毫米；小東西（食材）最細到自己大小的四千分之一"""
    raw = base64.b64decode(j['b']); out = []; G = []
    for g in j['g']:
        g = dict(g); n = g['n']; T = lambda k, t, c: np.frombuffer(raw, t, g[k][1], g[k][0]).reshape(-1, c) if c > 1 else np.frombuffer(raw, t, g[k][1], g[k][0]); P, N, U, C, S = T('P', '<u2', 3), T('N', '<i2', 2), T('U', '<u2', 2), T('C', 'u1', 4), T('S', 'u1', 1); I = T('I', '<u2' if g['w'] == 2 else '<u4', 1).astype('i8'); L = T('L', '<u2', 2) if 'L' in g else None
        seen, first = np.unique(I, return_index=True); by = seen[np.argsort(first)]; rank = np.zeros(n, 'i8'); rank[by] = np.arange(len(by)); J = rank[np.frombuffer(raw, '<u2' if g['w'] == 2 else '<u4', g['J'][1], g['J'][0])].reshape(-1, 3) if 'J' in g else None; I = rank[I]; P, N, U, C, S = P[by], N[by], U[by], C[by], S[by]; L = None if L is None else L[by]; n = g['n'] = int(len(by))      # 點照第一次用到的順序排，沒用到的丟掉
        st = min(step, max(g['sz']) / 4096); pb = [max(1, min(16, math.ceil(math.log2(max(2, s / st))))) for s in g['sz']]; ub = [13, 13]; q = lambda a, b: np.round(a.astype('f8') / 65535 * ((1 << b) - 1)).astype('i4')
        for i in range(3): out.append(planes(dl(q(P[:, i], pb[i]))))
        for i in range(2): out.append(planes(dl(np.round(N[:, i] / 32767 * 511).astype('i4') + 511)))
        for i in range(2): out.append(planes(dl(q(U[:, i], ub[i]))))
        for i in range(4): out.append(planes(np.diff(C[:, i].astype('i4'), prepend=0) & 255, 1))
        out.append(planes(np.diff(S.astype('i4'), prepend=0) & 255, 1))
        if L is not None:
            for i in range(2): out.append(planes(dl(L[:, i] >> 4)))
        hi = np.maximum.accumulate(np.r_[-1, I])[:-1] + 1; assert (I <= hi).all(); out.append(planes(hi - I, 2 if g['w'] == 2 else 3))
        if J is not None:                                                     # 遠看用的那一份：每個三角形從最小的點開始，照順序排，記跟前一個差多少
            k = J.argmin(1); J = np.stack([J[np.arange(len(J)), (k + i) % 3] for i in range(3)], 1); J = J[np.lexsort((J[:, 1], J[:, 0]))]; w = 2 if g['w'] == 2 else 3; f = lambda d: zz((d + 32768) % 65536 - 32768 if w == 2 else d)
            out += [planes(np.diff(J[:, 0], prepend=0), w), planes(f(J[:, 1] - J[:, 0]), w), planes(f(J[:, 2] - J[:, 1]), w)]; g['nj'] = int(J.size)
        for k in 'PNUCSILJ': g.pop(k, None)
        g.update(pb=pb, L=int(L is not None)) if L is not None else g.update(pb=pb); g['ni'] = int(len(I)); 
        if not g.get('pcs'): g.pop('pcs', None)
        G.append(g)
    c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); z = c.compress(b''.join(out)) + c.flush(); return {**{k: x for k, x in j.items() if k not in ('v', 'n', 'g', 'b')}, **dict(v=2, n=sum(map(len, out)), g=G, b=base64.b64encode(z).decode())}      # 其他欄位（像 fhead 的 hair，一絲一絲的頭髮）原樣帶著走
if __name__ == '__main__':
    a, b, names = sys.argv[1], sys.argv[2], sys.argv[3:]; os.makedirs(b, exist_ok=True); t0 = t1 = 0
    for f in names or sorted(x[:-5] for x in os.listdir(a) if x.endswith('.json')):
        s = open('%s/%s.json' % (a, f), 'rb').read(); j = json.loads(s)
        if j.get('v') == 2: print(f, '已經壓過'); continue
        k = json.dumps(pack(j), separators=(',', ':')).encode(); open('%s/%s.json' % (b, f), 'wb').write(k); x, y = len(gzip.compress(s, 9)), len(gzip.compress(k, 9)); t0 += x; t1 += y; print('%-9s 點 %6d  %5d → %4d KB（傳輸）  檔案 %d KB' % (f, sum(g['n'] for g in j['g']), x // 1024, y // 1024, len(k) // 1024))
    print('全部', t0 // 1024, '→', t1 // 1024, 'KB')
