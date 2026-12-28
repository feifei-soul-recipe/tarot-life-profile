"""把網站的模型檔讀回來（numpy），給重複利用食材的時候用"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import json, base64, numpy as np
def load(p):
    j = json.load(open(p)); b = base64.b64decode(j['b']); out = []
    for g in j['g']:
        def arr(k, t, c): 
            if k not in g: return None
            o, n = g[k]; return np.frombuffer(b, t, n, o).reshape(-1, c) if c > 1 else np.frombuffer(b, t, n, o)
        n = g['n']; P = arr('P', '<u2', 3).astype('f8') / 65535 * np.array(g['sz']) + np.array(g['lo']); U = arr('U', '<u2', 2).astype('f8') / 65535 * np.array(g['us']) + np.array(g['ulo']); I = arr('I', '<u4' if n > 65535 else '<u2', 3).astype('i8'); out.append(dict(P=P, U=U, I=I, C=arr('C', 'u1', 4), S=arr('S', 'u1', 1), g=g))
    return out
if __name__ == '__main__':
    import sys; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    for f in sys.argv[1:]:
        for q in load(HERE + '/../kitchen/assets/m/%s.json' % f):
            P, I = q['P'], q['I']; k = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].ravel(); n = k.max() + 1; e = np.concatenate([k[I[:, [0, 1]]], k[I[:, [1, 2]]]]); l = cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)))[1][k]
            print(f, q['g'].get('name'), len(P), len(I), 'extent', P.min(0).round(3), P.max(0).round(3))
            for c in range(min(l.max() + 1, 14)): m = l == c; print('   塊', c, m.sum(), 'tri', (l[I[:, 0]] == c).sum(), P[m].min(0).round(3), P[m].max(0).round(3))
