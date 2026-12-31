"""把新的大衣和原本的圍巾、帽子、手、袋子放在一起看"""
import numpy as np, pickle, sys, see, wearit as W
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
def parts(q):
    k = np.unique(np.round(q['P'], 4), axis=0, return_inverse=True)[1].ravel(); I = q['I']; n = k.max() + 1; e = np.concatenate([k[I[:, [0, 1]]], k[I[:, [1, 2]]]]); return cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)))[1][k]
OLD = pickle.load(open('old.pkl', 'rb')); M = OLD['man']; LAB = parts(M); RED, SKIN, HAIR, HAT, FACE = (60, 50, 150), (150, 170, 210), (40, 50, 80), (60, 150, 200), (150, 170, 210)
def pick(labels, lean=False): m = np.isin(LAB[M['I'][:, 0]], labels); P = M['P'].copy(); P = W.lean(P, M['L'][:, 0], W.LEAN) if lean else P; return P, M['I'][m]
def others(lean=True):
    o = [(*pick([3, 14], lean), SKIN)] + [(OLD[n]['P'], OLD[n]['I'], c) for n, c in (('scarf', RED), ('hair', HAIR), ('hat', HAT), ('face', FACE))]; b = OLD['bag']; g = OLD['greens']; at = W.lean(np.array([[.2321, .7427, .0558]]), np.ones(1), W.LEAN)[0]; o += [(b['P'] + at, b['I'], (150, 160, 200)), (g['P'] + at, g['I'], (80, 140, 80))]
    l = OLD['leg']; o += [(l['P'], l['I'], (70, 60, 55)), (l['P'] * [-1, 1, 1], l['I'][:, ::-1], (70, 60, 55))]; return o
if __name__ == '__main__':
    z = np.load(sys.argv[1] + '.npz'); c = W.Coat(float(z['H'])); see.see(sys.argv[1] + '_d.jpg', [(z['X'], c.T, W.COL)] + others(), size=1.75, at=(0, .86, .03))
