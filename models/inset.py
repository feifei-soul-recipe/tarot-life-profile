"""貼圖座標往內縮：每一塊布在貼圖上的邊往裡面收一點，取樣才不會吃到旁邊那一塊的顏色（webp 的顏色只有一半的解析度，邊緣一定會互相滲）。
python inset.py 模型.json 新的.json 貼圖大小 [收幾點]。形狀、三角形、法線都不動，可以重複跑在沒縮過的檔案上"""
import sys,json,base64,zlib,os,numpy as np; import handfix as hf
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def inset(U,I,px=1.):
    """U 是貼圖上的點（單位：點），回傳縮過的 U。只動邊上的點；太細的地方按寬度收，不讓三角形翻面"""
    key=np.round(U*64).astype(np.int64); _,q=np.unique(key,axis=0,return_inverse=True); q=q.reshape(-1); n=q.max()+1; V=np.zeros((n,2)); V[q]=U; T=q[I]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    s=(V[T[:,1],0]-V[T[:,0],0])*(V[T[:,2],1]-V[T[:,0],1])-(V[T[:,1],1]-V[T[:,0],1])*(V[T[:,2],0]-V[T[:,0],0]); T=T[np.abs(s)>1e-6]; s=s[np.abs(s)>1e-6]; T=np.where((s<0)[:,None],T[:,::-1],T)
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); k=e[:,0].astype(np.int64)*n+e[:,1]; r=e[:,1].astype(np.int64)*n+e[:,0]; b=e[~np.isin(k,r)]     # 只有一邊有三角形的邊，就是島的邊
    d=V[b[:,1]]-V[b[:,0]]; l=np.linalg.norm(d,axis=1); m=np.c_[-d[:,1],d[:,0]]/np.maximum(l,1e-9)[:,None]                                             # 往裡面的方向
    A=np.zeros((n,2,2)); B=np.zeros((n,2)); o=m[:,:,None]*m[:,None,:]
    for c in (0,1): np.add.at(A,b[:,c],o); np.add.at(B,b[:,c],m)
    on=np.zeros(n,bool); on[b.reshape(-1)]=True; w=np.flatnonzero(on); mv=np.zeros((n,2)); mv[w]=np.linalg.solve(A[w]+np.eye(2)*.12,B[w][...,None])[...,0]; ln=np.linalg.norm(mv,axis=1); mv*=np.minimum(1,1.6/np.maximum(ln,1e-9))[:,None]*px
    ar=lambda X:(X[T[:,1],0]-X[T[:,0],0])*(X[T[:,2],1]-X[T[:,0],1])-(X[T[:,1],1]-X[T[:,0],1])*(X[T[:,2],0]-X[T[:,0],0]); a0=ar(V); g=np.ones(n)
    for it in range(60):                                                       # 會翻面、或縮掉一大半的地方少收一點
        bad=ar(V+mv*g[:,None])<a0*.3
        if not bad.any(): break
        z=np.unique(T[bad]); g[z]*=.8
    X=V+mv*g[:,None]; return X[q],on[q],g[q]
def run(j,size,px=1.,only=None):
    D=hf.unpack(j); out=[]
    for i,(g,d) in enumerate(zip(j['g'],D)):
        if only is None or i in only:
            us,lo=np.array(g['us'],float),np.array(g['ulo'],float); u=(d['U']/8191*us+lo)*size; x,on,gg=inset(u,d['I'],px); k=(us>0); v=np.zeros_like(x); v[:,k]=(x[:,k]/size-lo[k])/us[k]*8191; d['U']=np.clip(np.round(v),0,8191).astype(d['U'].dtype); print(g.get('name') or g['tex'],'點',len(u),'在邊上',on.sum(),'收滿的 %.0f%%'%(100*(gg[on]>.99).mean()),'平均收 %.2f 點'%np.linalg.norm(x-u,axis=1)[on].mean())
        out.append((g,d))
    return out
if __name__=='__main__':
    j=json.load(open(sys.argv[1])); px=float(sys.argv[4]) if len(sys.argv)>4 else 1.; t=[hf.repack(g,d) for g,d in run(j,int(sys.argv[3]),px)]
    z=b''.join(hf.raw_(x) for x in t); c=zlib.compressobj(9,zlib.DEFLATED,-15,9); j['g']=[x['g'][0] for x in t]; j['n']=len(z); j['b']=base64.b64encode(c.compress(z)+c.flush()).decode(); open(sys.argv[2],'w').write(json.dumps(j,separators=(',',':'))); print('檔案',os.path.getsize(sys.argv[1]),'→',os.path.getsize(sys.argv[2]))
