"""圍巾底下的大衣往裡面收：大衣有幾個點穿到圍巾外面，近看會看到一小片布。
python scarffix.py 模型.json 新的.json [留幾毫米] [x,y,z,半徑：只修這附近]。領子在前面本來就露在圍巾外面，不要修。只動圍巾蓋住的點，貼圖和三角形都不動"""
import sys,json,base64,zlib,os,numpy as np; import handfix as hf
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def world(g,d): return d['P']/np.array([(1<<b)-1 for b in g['pb']])*np.array(g['sz'])+np.array(g['lo'])
def comps(P,I):
    _,q=np.unique(np.round(P*20000).astype(int),axis=0,return_inverse=True); q=q.reshape(-1); n=q.max()+1; e=np.concatenate([q[I[:,[0,1]]],q[I[:,[1,2]]]]); nc,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),False); return q,l[q],nc
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def hits(t,o,v,far):
    """沿著 v 走，圍巾的每一層各在多遠"""
    out=[]; at=0.; o=np.asarray(o,float); v=np.asarray(v,float)
    while at<far:
        h=t.ray_cast(Vector((o+v*at).tolist()),Vector(v.tolist()),far-at)
        if h[0] is None: break
        at+=h[3]+2e-5; out.append((at,float(np.dot(np.array(h[1]),v))))
    return out
_i=np.arange(20)+.5; _h=np.arccos(1-2*_i/20); _t=np.pi*(1+5**.5)*_i; DIRS=np.c_[np.cos(_t)*np.sin(_h),np.sin(_t)*np.sin(_h),np.cos(_h)]
def free(all_,q,m): return any(v@m>.25 and all_.ray_cast(Vector((q+m*3e-4).tolist()),Vector(v.tolist()),.4)[0] is None for v in (m,*DIRS))
def poke(P,N,I,t,near,all_,step=.0016,far=.014):
    """從外面看得到的大衣，底下緊貼著圍巾的外面：穿出來了。回傳位置、要收多深（收到圍巾的表面底下就看不到了）"""
    T=P[I]; c=T.mean(1); k=np.flatnonzero(near.query(c,distance_upper_bound=.05)[0]<.05); rng=np.random.default_rng(1); a=np.linalg.norm(np.cross(T[k,1]-T[k,0],T[k,2]-T[k,0]),axis=1)/2; n=np.maximum(2,rng.poisson(a/step**2)); f=np.repeat(k,n); b=rng.dirichlet((1,1,1),len(f)); Q=(P[I[f]]*b[...,None]).sum(1); M=(N[I[f]]*b[...,None]).sum(1); M/=np.maximum(np.linalg.norm(M,axis=1),1e-9)[:,None]; S,W,cov=[],[],0
    for q,m in zip(Q,M):
        if t.ray_cast(Vector((q+m*2e-4).tolist()),Vector(m.tolist()),.05)[0] is not None: cov+=1; continue
        h=t.ray_cast(Vector((q-m*1e-5).tolist()),Vector((-m).tolist()),far)
        if h[0] is not None and np.dot(np.array(h[1]),m)>.3 and free(all_,q,m): S.append(q); W.append(h[3])
    return np.array(S).reshape(-1,3),np.array(W),len(Q),cov
if __name__=='__main__':
    j=json.load(open(sys.argv[1])); D=hf.unpack(j); mm=float(sys.argv[3]) if len(sys.argv)>3 else 2.5; gi={g.get('name'):k for k,g in enumerate(j['g'])}; g,d=j['g'][gi['man']],D[gi['man']]; sg,sd=j['g'][gi['scarf']],D[gi['scarf']]; P=world(g,d); I=d['I']; SP=world(sg,sd); t=BVHTree.FromPolygons([tuple(x) for x in SP.tolist()],[tuple(int(a) for a in x) for x in sd['I']],all_triangles=True); near=cKDTree(SP)
    q,l,nc=comps(P,I); big=np.isin(l,np.argsort(-np.bincount(l))[[0,3]]); keep=big[I].all(1); n=q.max()+1; J=I[keep]
    def nrm(P): fn=np.cross(P[J[:,1]]-P[J[:,0]],P[J[:,2]]-P[J[:,0]]); a=np.zeros((n,3)); [np.add.at(a,q[J[:,c]],fn) for c in range(3)]; return (a/np.maximum(np.linalg.norm(a,axis=1),1e-12)[:,None])[q]
    X=P.copy(); N0=nrm(P)
    vs,fs,at=[],[],0
    for gg,dd in zip(j['g'],D): p=world(gg,dd); vs+=[tuple(x) for x in p.tolist()]; fs+=[tuple(int(a)+at for a in x) for x in dd['I']]; at+=len(p)
    ALL=BVHTree.FromPolygons(vs,fs,all_triangles=True)
    for it in range(6):
        S,W,m,cov=poke(X,nrm(X),J,t,near,ALL)
        if len(sys.argv)>4: c=np.array([float(x) for x in sys.argv[4].split(',')]); k=np.linalg.norm(S-c[:3],axis=1)<c[3]; S,W=S[k],np.minimum(W[k],.004); print('第',it,'次 取樣',m,'被圍巾蓋住',cov,'穿出來',len(S),'最深 %.1f mm'%(W.max()*1000 if len(W) else 0))
        if not len(S): break
        if it==0: print('  在哪裡',S.min(0).round(3),S.max(0).round(3))
        w=np.zeros(n); u=np.zeros((n,3)); u[q]=X; no=np.zeros((n,3)); no[q]=N0; tr=cKDTree(S); cand=np.flatnonzero(tr.query(u,distance_upper_bound=.026)[0]<.026); used=np.zeros(n,bool); used[q[J.reshape(-1)]]=True
        for c in cand:
            if not used[c]: continue
            i=tr.query_ball_point(u[c],.026); r=np.linalg.norm(S[i]-u[c],axis=1); f=np.clip(1.25-r/.021,0,1); f=f*f*(3-2*f); w[c]=((W[i]+mm*1e-3)*f).max()
        X=X-(no*w[:,None])[q]
    mv=np.linalg.norm(X-P,axis=1); print('動了',(mv>1e-6).sum(),'點，最多 %.1f mm'%(mv.max()*1000))
    # 看得到的地方有沒有跟著動：往外沒有圍巾擋著、本來也沒穿出來的點
    seen=[k for k in np.flatnonzero(mv>1e-6) if t.ray_cast(Vector((P[k]+N0[k]*2e-4).tolist()),Vector(N0[k].tolist()),.05)[0] is None]; print('其中露在外面的',len(seen),'最多動 %.1f mm'%(mv[seen].max()*1000 if seen else 0))
    c=np.round((X-np.array(g['lo']))/np.array(g['sz'])*np.array([(1<<b)-1 for b in g['pb']])); d['P']=np.clip(c,0,[(1<<b)-1 for b in g['pb']]).astype(d['P'].dtype)
    tt=[hf.repack(a,b) for a,b in zip(j['g'],D)]; z=b''.join(hf.raw_(x) for x in tt); cc=zlib.compressobj(9,zlib.DEFLATED,-15,9); j['g']=[x['g'][0] for x in tt]; j['n']=len(z); j['b']=base64.b64encode(cc.compress(z)+cc.flush()).decode(); open(sys.argv[2],'w').write(json.dumps(j,separators=(',',':'))); print('檔案',os.path.getsize(sys.argv[1]),'→',os.path.getsize(sys.argv[2]))
