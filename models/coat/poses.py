# 手臂從張開到撐傘的十七個姿勢
import sys, os, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/..')
from body import *
V, F, G = human(SOMEONE, 1.63); r = Rig(V); r.rot, r.grip = pickle.load(open(os.environ.get('POSE', HERE + '/../pose.pkl'), 'rb')); K = 17; P = np.stack([r.pose(k / (K - 1)) for k in range(K)]).astype(np.float32); bf = [f for f, g in zip(F, G) if g == 'body']; T = np.array([t for f in bf for t in ([f[0], f[1], f[2]], [f[0], f[2], f[-1]]) if len(set(t)) == 3], np.int32)
u = np.unique(T); m = np.full(P.shape[1], -1); m[u] = np.arange(len(u)); aw = r.W[:, [k for k, n in enumerate(r.names) if n.startswith(('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger'))]].sum(1); hw = r.W[:, [k for k, n in enumerate(r.names) if n.startswith(('wrist', 'metacarpal', 'finger'))]].sum(1); hd = r.W[:, [k for k, n in enumerate(r.names) if n.startswith(('head', 'neck', 'jaw', 'eye', 'tongue', 'oris', 'levator', 'special', 'risorius', 'temporalis', 'orbicularis'))]].sum(1)
J = {n: np.stack([r.at(n, k=k / (K - 1)) for k in range(K)]) for n in ('upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperarm01.R', 'lowerarm01.R', 'wrist.R', 'finger3-1.L', 'finger3-1.R')}
np.savez('poses.npz', P=P[:, u], T=m[T], arm=aw[u], hand=hw[u], head=hd[u], **{'J_' + k: v for k, v in J.items()}); print(P[:, u].shape, len(T)); print({k: (v[0].round(3), v[-1].round(3)) for k, v in J.items()})
