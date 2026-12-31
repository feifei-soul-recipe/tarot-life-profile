"""走路時大衣掀開的樣子：blender的python open.py man.json poses.json → open.npz
開衩和前襟平常疊在一起，疊住的那一段站著烘是全黑的；走路掀開就會露出一條黑。bake.py 用這幾個姿勢把那一段補回來"""
import sys, json, numpy as np
import legs as G; from legs import W, coatpose, leg, ry
import wearit
Q = np.load('full.npz'); P0 = wearit.lean(Q['P'], Q['w'], -wearit.LEAN); M = dict(P=P0, L=np.c_[Q['w'], Q['wr']]); LG = W.load(sys.argv[1])['leg']; J = {q['name']: q for q in json.load(open(sys.argv[2]))}
C, V = [], []
for k in ('0.00', '0.17', '0.34', '0.50', '0.67', '0.84'):
    q = J['1.3m/s ' + k]; o = np.array([q['root']['x'], 0, q['root']['z']]); T = ry(q['o'][2]); p, _ = coatpose(M, q); C.append((p - o) @ T.T); V.append(np.concatenate([(leg(LG, q['feet'][i], s) - o) @ T.T for i, s in enumerate((1, -1))])); print(k, C[-1].min(0).round(2), C[-1].max(0).round(2), V[-1].min(0).round(2), V[-1].max(0).round(2))
n = len(LG['P']); np.savez('open.npz', C=np.float32(C), V=np.float32(V), F=np.concatenate([LG['I'], LG['I'][:, ::-1] + n]))
