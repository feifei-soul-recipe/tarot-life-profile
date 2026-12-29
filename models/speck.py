"""撐傘的人的貼圖有沒有跟旁邊差很多的小點、細線：在表面上每 1.2 毫米取一點，跟 12 毫米內的鄰居比。python speck.py man.json man_a.webp 結果.npz"""
import sys,json,numpy as np,cv2; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import handfix as hf
from PIL import Image
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree
from mathutils import Vector
j=json.load(open(sys.argv[1])); D=hf.unpack(j); A=np.asarray(Image.open(sys.argv[2]).convert('RGBA')).astype(np.float32); H,W=A.shape[:2]; rng=np.random.default_rng(3)
def dec(k):
    g,d=j['g'][k],D[k]; P=d['P']/np.array([(1<<b)-1 for b in g['pb']])*np.array(g['sz'])+np.array(g['lo']); m=8191. if True else 0
    U=d['U']/m*np.array(g['us'])+np.array(g['ulo']); return g,P,U,d['I'],d
def bil(uv,M):
    x=uv[:,0]*W-.5; y=uv[:,1]*H-.5; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx,fy=(x-x0)[:,None],(y-y0)[:,None]; c=lambda a,b:M[np.clip(b,0,H-1),np.clip(a,0,W-1)]
    return (c(x0,y0)*(1-fx)+c(x0+1,y0)*fx)*(1-fy)+(c(x0,y0+1)*(1-fx)+c(x0+1,y0+1)*fx)*fy
g,P,U,I,d=dec(0); print(g.get('name'),g['tex'],'三角形',len(I),'貼圖',W,H)
T=P[I]; cr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(cr,axis=1)/2; fn=cr/np.maximum(ar[:,None]*2,1e-12)
n=np.maximum(1,rng.poisson(ar/(.0012**2))); t=np.repeat(np.arange(len(I)),n); b=rng.dirichlet((1,1,1),len(t)); Q=(P[I[t]]*b[...,None]).sum(1); uv=(U[I[t]]*b[...,None]).sum(1); print('取樣',len(Q))
# 只看外面看得到的：往外 24 個方向，有一個走得出 40 公分
tree=BVHTree.FromPolygons([tuple(v) for v in P.tolist()],[tuple(int(i) for i in x) for x in I],all_triangles=True)
i=np.arange(24)+.5; ph=np.arccos(1-2*i/24); th=np.pi*(1+5**.5)*i; dirs=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
see=np.zeros(len(I),bool); cen=T.mean(1)
for q in range(len(I)):
    o=cen[q]+fn[q]*.0006
    for v in dirs:
        if v@fn[q]>.15 and tree.ray_cast(Vector(o.tolist()),Vector(v.tolist()),.4)[0] is None: see[q]=True; break
k=see[t]; Q,uv,t=Q[k],uv[k],t[k]; print('外面看得到的取樣',len(Q)); N=fn[t]
C=bil(uv,A[:,:,:3]); L=C@np.array([.3,.59,.11])
F=np.c_[Q,N*.012]; tr=cKDTree(F); 
def med(C):
    out=np.empty((len(F),3),np.float32)
    for s in range(0,len(F),60000): dd,ii=tr.query(F[s:s+60000],k=61,distance_upper_bound=.02,workers=3); ii=np.where(np.isfinite(dd),ii,np.arange(s,s+len(ii))[:,None]); out[s:s+60000]=np.median(C[ii],1)
    return out
M=med(C); ml=M@np.array([.3,.59,.11]); e=np.abs(C-M).max(1); up=(L-ml); hue=np.abs((C[:,0]-C[:,2])-(M[:,0]-M[:,2]))
bad=(up>16)|(hue>14); print('可疑的點',bad.sum()); np.savez(sys.argv[3],Q=Q,uv=uv,C=C,M=M,bad=bad,t=t,N=N)
from scipy.sparse.csgraph import connected_components
q=Q[bad]; pr=cKDTree(q).sparse_distance_matrix(cKDTree(q),.004); nc,lab=connected_components(pr,False); cnt=np.bincount(lab); od=np.argsort(-cnt)
for c in od[:45]:
    m=lab==c; 
    if cnt[c]<3: break
    p=q[m].mean(0); z=np.flatnonzero(bad)[m]; print('%4d 點 位置 %s 大小 %.0f mm 貼圖 %s 顏色 %s 旁邊 %s'%(cnt[c],np.round(p,3),np.ptp(q[m],0).max()*1000,np.round(uv[z].mean(0)*W).astype(int),C[z].mean(0).astype(int),M[z].mean(0).astype(int)))
print('群',nc)
