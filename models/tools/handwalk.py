"""撐傘的人走路時，垂著的手會不會插進大衣：python handwalk.py 網站用的man.json 手的貼圖.npz（handfix.py 存的那一份）
大衣照 walk.py 的公式擺動，一整個走路週期量手離大衣多近。負的就是插進去"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
from walk import *
import handfix as hf
j=json.load(open(sys.argv[1])); d=hf.unpack(j)[0]; g=j['g'][0]; P=d['P']/np.array([(1<<b)-1 for b in g['pb']])*np.array(g['sz'])+np.array(g['lo']); I=d['I']; M=dict(P=P,I=I,L=d['L']/4095.); cb=hf.blocks(P,I); c=P[I].mean(1); q=np.load(sys.argv[2])['tri_L'].reshape(-1,3).mean(0); hb=cb[np.argmin(np.linalg.norm(c-q,axis=1)+(c[:,1]>.84)*9)]; hv=np.unique(I[cb==hb]); N=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); out=(cb!=hb)&(M['L'][:,0][I].max(1)<.02)&(c[:,1]<1.02)&(c[:,1]>.45)&(c[:,0]>0)&((N*np.c_[c[:,0],0*c[:,0],c[:,2]-.02]).sum(1)>0); print('手的點',len(hv),'大衣外層三角形',out.sum())
for amp in (0,.5,1):
    W=[]
    for s in np.arange(0,2,2/24) if amp else (0,):
        A=legs(s,amp,1); C=swing(M,angles(s,amp),math.sin(-A[0])/math.sin(.4)); T=BVHTree.FromPolygons([tuple(v) for v in C.tolist()],[tuple(int(i) for i in t) for t in I[out]],all_triangles=True); D=[]
        for v in C[hv]: p,n,_,r=T.find_nearest(Vector(v.tolist())); D.append(r if (Vector(v.tolist())-p).dot(n)>=0 else -r)
        W.append((min(D),s,int(sum(x<0 for x in D))))
    w=min(W); print('幅度',amp,'最近 %.1f mm（step %.2f）'%(w[0]*1000,w[1]),'插進去的點',w[2],'每個姿勢最近的距離',' '.join('%.0f'%(x[0]*1000) for x in W))
