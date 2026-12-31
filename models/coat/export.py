"""寫成網站的模型檔：python export.py 目的資料夾
coat.json：新的大衣。man.json：拿掉舊大衣（只留兩隻手），圍巾換成貼著新大衣的位置"""
import os, sys, json, base64, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
import pack, unpk as hf, wearit as W, dressed as D, see
from trim_ import nz
SIDE = 2048 / 1204.; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def lean_n(n, a): c, s = np.cos(a), np.sin(a); return np.stack([n[:, 0] * c - n[:, 1] * s, n[:, 0] * s + n[:, 1] * c, n[:, 2]], 1)
def octe(v): v = v / np.abs(v).sum(1, keepdims=True); a = v[:, :2].copy(); s = np.where(a >= 0, 1., -1.); return np.where(v[:, 2:] < 0, (1 - np.abs(a[:, ::-1])) * s, a)
def calm(P, N, g, k=.27):
    """dress.py 的 form() 為了讓皺褶看得見，把布的起伏加強了將近一倍。那是路燈還算成一個方向的時候；現在每一盞燈分開照，加強的收回一大半，不然摺子黑得像髒掉。k：往平均的方向拉回多少"""
    import dress
    return dress.form(P, N, g, gain=-k)[0]
def backed(P, N, I, gap=.010):
    """背後一公分內還有另一層布的點（前襟、開衩、下襬、袋蓋、袖口都是兩層）。那裡的背面反正看不到，網站上就不畫：走路時布會扭，兩層會互相穿過去"""
    from scipy.spatial import cKDTree
    k = 9; b = np.array([[i, j, k - i - j] for i in range(k + 1) for j in range(k + 1 - i)]) / k; n = nz(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])); S = np.einsum('mk,nkd->nmd', b, P[I]).reshape(-1, 3); M = np.repeat(n, len(b), 0); T = cKDTree(S); out = np.zeros(len(P)); v, f = I.ravel(), np.repeat(np.arange(len(I)), 3)
    for i, m, h in zip(v, n[f], T.query_ball_point(P[v] - n[f] * gap * .4, gap * .75)):      # 看每一片布的方向，不看點的方向：摺邊上的點，方向是歪的
        if h and not out[i]: out[i] = float(np.any(M[h] @ m < -.5))
    return out
def wrist(X, I, d, new):
    """手只做到手腕，袖口稍微開一點就看到斷掉的地方。沿著手臂往袖子裡再接七公分；貼圖用開口那一圈的顏色拉長"""
    q = np.unique(X.round(5), axis=0, return_inverse=True)[1].ravel(); E = {}
    for t in I:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.setdefault(tuple(sorted((q[a], q[b]))), []).append((a, b))
    B = [v[0] for v in E.values() if len(v) == 1]; T = []
    for left in (0, 1):
        e = [(a, b) for a, b in B if (X[a, 0] > 0) == left]; r = np.unique([v for ab in e for v in ab])
        if not len(r): continue
        c = X[r].mean(0); n = np.linalg.svd(X[r] - c)[2][2]; n = n * np.sign(n[1] if left else -n[1]); ax = nz(np.array([[-.11, .96, -.26]]))[0] if left else n; prev = {v: v for v in r}
        for h, w in ((.018, 1.03), (.042, 1.08), (.072, 1.16)):
            m = {}
            for v in r:
                o = X[v] - c; o = o - ax * (o @ ax); m[v] = len(X) + len(new['src']); new['src'].append(v); new['X'].append(c + ax * h + o * w); new['N'].append(o / max(np.linalg.norm(o), 1e-9))
            for a, b in e: T += [(prev[b], prev[a], m[a]), (prev[b], m[a], m[b])]
            prev = m
    return np.concatenate([I, np.array(T, I.dtype).reshape(-1, 3)])
def part(name, P, N, U, C, S, L, I, J, **k):
    """一組：先寫成還沒壓的樣子，再交給 pack.py"""
    b, at, g = [], 0, dict(name=name, n=len(P), w=2 if len(P) < 65536 else 4, **k); lo, sz = P.min(0), np.ptp(P, axis=0); ul, us = U.min(0), np.ptp(U, axis=0); g.update(lo=lo.round(6).tolist(), sz=sz.round(6).tolist(), ulo=ul.round(6).tolist(), us=us.round(6).tolist()); wi = '<u2' if g['w'] == 2 else '<u4'
    def put(k, a, t): nonlocal at; s = np.ascontiguousarray(a).astype(t).tobytes(); g[k] = [at, int(np.size(a))]; s += b'\0' * (-len(s) % 4); b.append(s); at += len(s)
    f = lambda a, l, s: np.round((a - l) / np.maximum(s, 1e-9) * 65535); put('P', f(P, np.array(g['lo']), np.array(g['sz'])).clip(0, 65535), '<u2'); put('N', np.round(octe(N) * 32767), '<i2'); put('U', f(U, np.array(g['ulo']), np.array(g['us'])).clip(0, 65535), '<u2'); put('C', np.round(np.clip(C, 0, 1) * 255), 'u1'); put('S', S, 'u1'); put('L', np.round(L * 65535), '<u2'); put('I', I, wi)
    if J is not None: put('J', J, wi)
    g['base'] = int(I.size); return dict(g=[g], b=base64.b64encode(b''.join(b)).decode())
if __name__ == '__main__':
    Q = np.load('full.npz'); P, N, U, w, wr = Q['P'], Q['N'], Q['U'], Q['w'], Q['wr']; C = np.load('cone.npy'); I, J = [np.fromfile('cut/%s.bin' % k, '<u4').reshape(-1, 3).astype('i8') for k in ('keep', 'far')]
    cf = ((P[:, 0] < -.08) & (P[:, 1] > 1.) & (P[:, 2] > .10)) | ((P[:, 0] > .18) & (P[:, 1] > .78) & (P[:, 1] < 1.) & (w > .5)); deep = lambda t: t[~((Q['g'][t] == 14).all(1) & cf[t].all(1) & (C[t, 3] < .30).any(1))]; I, J = deep(I), deep(J)      # 袖口往裡折的那一圈，太裡面的簡化以後會皺成一塊，不要：後面就是深色的裡布
    N = calm(P, N, Q['g']); P = P + np.load('press.npy'); SB = backed(P, N, I); SB[Q['g'] == 14] = 1; print('背後還有一層的點', int(SB.sum()), '/', len(P)); P0 = W.lean(P, w, -W.LEAN); N0 = lean_n(N, -W.LEAN * w); C2 = np.c_[C[:, :3] * (127 / 255.) + 128 / 255., C[:, 3]]
    M = json.load(open('old_man.json')); g0 = M['g'][0]; print('原本的', {k: v for k, v in g0.items() if k not in ('lo', 'sz')})
    j = part('coat', P0, N0, U / SIDE, C2, SB * 255, np.c_[w, wr], I, J, tex='coat', **{k: g0[k] for k in g0 if k in ('kind', 'metal', 'glow', 'two')}); r = pack.pack(j); json.dump(r, open(out + '/coat.json', 'w'), separators=(',', ':')); print('大衣', r['g'][0]['n'], '點', len(I), '面；遠', len(J), '；', os.path.getsize(out + '/coat.json') // 1024, 'KB')
    # ---- 人：舊的大衣拿掉
    R = hf.unpack(M); G = []; lab = D.LAB
    for g, d in zip(M['g'], R):
        d = dict(d)
        if g['name'] == 'man':
            keep = np.isin(lab, [3, 14]); d['I'] = d['I'][keep[d['I'][:, 0]]]; jj = d.get('J'); d['J'] = jj[keep[jj].all(1)] if jj is not None else None; g = dict(g, base=int(d['I'].size)); print('手', len(d['I']), '面，遠', 0 if jj is None else len(d['J']))
            if d['J'] is not None and len(d['J']) == 0: d['J'] = d['I']
            sz, lo, mx = np.array(g['sz']), np.array(g['lo']), np.array([(1 << b) - 1 for b in g['pb']]); X = d['P'] / mx * sz + lo; new = dict(src=[], X=[], N=[]); d['I'] = wrist(X, d['I'], d, new); d['J'] = wrist(X, d['J'], d, new) if d['J'] is not None else None; at = np.array(new['src']); X = np.concatenate([X, new['X']])
            for k in ('U', 'C', 'S', 'L'):
                if d.get(k) is not None: d[k] = np.concatenate([d[k], d[k][at]])
            d['N'] = np.concatenate([d['N'], hf.octe(np.array(new['N']))]); g = dict(g, base=int(d['I'].size)); print('手腕接長', len(at), '點，手', len(d['I']), '面')
            # 範圍縮小，位置記得更細
            v = np.unique(np.concatenate([d['I'].ravel(), d['J'].ravel()])); lo2, sz2 = X[v].min(0), np.ptp(X[v], axis=0); pb = [14, 14, 14]; d['P'] = np.round((X - lo2) / sz2 * ((1 << 14) - 1)).clip(0, (1 << 14) - 1).astype('i8'); g.update(lo=lo2.round(6).tolist(), sz=sz2.round(6).tolist(), pb=pb)
        if g['name'] == 'scarf' and os.path.exists('scarf_new.npy'):
            X = np.load('scarf_new.npy'); sz, lo, mx = np.array(g['sz']), np.array(g['lo']), np.array([(1 << b) - 1 for b in g['pb']]); X0 = d['P'] / mx * sz + lo; q = np.unique(d['P'], axis=0, return_inverse=True)[1].ravel(); t = q[d['I']]; m = q.max() + 1; A0, A1 = np.zeros((m, 3)), np.zeros((m, 3)); A0[q], A1[q] = X0, X; n0, n1 = see.vnorm(A0, t)[q], see.vnorm(A1, t)[q]; n = hf.octd(d['N'])
            ax = np.cross(n0, n1); s_ = np.linalg.norm(ax, axis=1, keepdims=True); c_ = (n0 * n1).sum(1, keepdims=True); k_ = ax / np.maximum(s_, 1e-9); n = n * c_ + np.cross(k_, n) * s_ + k_ * (k_ * n).sum(1, keepdims=True) * (1 - c_); d['N'] = hf.octe(nz(n)); tl = (X[:, 2] < 0) & (X[:, 1] < 1.33); f_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); d['C'] = d['C'].copy(); d['C'][:, 3] = np.round(d['C'][:, 3] * np.where(tl, (1 - .78 * f_(.30, .75, -n[:, 1])) * (1 - .65 * f_(.05, .55, n[:, 2])), 1))      # 垂在背後的尾巴，底邊和朝身體的那一面被人擋著，門口的燈照不到
            lo2, sz2 = X.min(0), np.ptp(X, axis=0); pb = [int(np.ceil(np.log2(s / .00014))) for s in sz2]; g = dict(g, lo=lo2.round(6).tolist(), sz=sz2.round(6).tolist(), pb=pb); d['P'] = np.round((X - lo2) / sz2 * (np.array([(1 << b) - 1 for b in pb]))).astype('i8')
        G.append((g, d))
    rs = [hf.repack(g, {k: v for k, v in d.items() if v is not None}) for g, d in G]; import zlib; raw = b''.join(hf.raw_(x) for x in rs); c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); z = c.compress(raw) + c.flush(); o = {k: x for k, x in M.items() if k not in ('v', 'n', 'g', 'b')}; o.update(v=2, n=len(raw), g=[x['g'][0] for x in rs], b=base64.b64encode(z).decode()); json.dump(o, open(out + '/man.json', 'w'), separators=(',', ':')); print('人', os.path.getsize(out + '/man.json') // 1024, 'KB', [(g['name'], g['n']) for g in o['g']])
