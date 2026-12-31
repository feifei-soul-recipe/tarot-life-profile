"""雕模型的共用工具：距離場 → 三角網 → 網頁讀得懂的模型檔。單位公尺，檯面 y=0，地板 y=-0.9，臉朝 +z，右手在 -x。"""
import numpy as np, json, base64, os
OUT=os.environ.get('OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/m/')
rng=np.random.default_rng(7)

# ---------- 距離場的零件 ----------
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sph(p,c,r): return np.linalg.norm(p-np.array(c),axis=-1)-r
def ell(p,c,r):
    q=(p-np.array(c)); r=np.array(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)+1e-9; return k0*(k0-1)/k1
def cap(p,a,b,ra,rb):
    a=np.array(a,float); b=np.array(b,float); ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-(a+t[...,None]*ab),axis=-1)-(ra+(rb-ra)*t)
def interp(y,ys,vs):
    # 平滑內插（單調三次）
    ys=np.array(ys,float); vs=np.array(vs,float); o=np.argsort(ys); ys=ys[o]; vs=vs[o]; h=np.diff(ys); d=np.diff(vs)/h; m=np.zeros_like(vs); m[1:-1]=np.where(d[1:]*d[:-1]>0,2*d[1:]*d[:-1]/(d[1:]+d[:-1]+1e-12),0); m[0]=d[0]; m[-1]=d[-1]
    i=np.clip(np.searchsorted(ys,y)-1,0,len(h)-1); t=np.clip((y-ys[i])/h[i],0,1); H=h[i]
    return vs[i]*(2*t**3-3*t**2+1)+m[i]*H*(t**3-2*t**2+t)+vs[i+1]*(-2*t**3+3*t**2)+m[i+1]*H*(t**3-t**2)
# 平滑的亂數（布的皺摺、頭髮一束一束）
_G=rng.standard_normal((32,32,32)); 
def noise(p,s):
    q=p*s; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); o=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1): o=o+_G[(i[...,0]+dx)%32,(i[...,1]+dy)%32,(i[...,2]+dz)%32]*np.where(dx,f[...,0],1-f[...,0])*np.where(dy,f[...,1],1-f[...,1])*np.where(dz,f[...,2],1-f[...,2])
    return o

# ---------- 距離場 → 三角網 ----------
def surface(f,lo,hi,h,iters=5):
    lo=np.array(lo,float); n=np.ceil((np.array(hi)-lo)/h).astype(int)+1; ax=[lo[i]+np.arange(n[i])*h for i in range(3)]
    P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=f(P.reshape(-1,3)).reshape(n)
    inside=D<0; c=[(a,b,d) for a in(0,1) for b in(0,1) for d in(0,1)]; S=lambda A,o:A[o[0]:A.shape[0]-1+o[0],o[1]:A.shape[1]-1+o[1],o[2]:A.shape[2]-1+o[2]]
    cnt=sum(S(inside,o).astype(int) for o in c); act=(cnt>0)&(cnt<8); idx=-np.ones(act.shape,int); idx[act]=np.arange(act.sum())
    base=np.stack(np.nonzero(act),-1); acc=np.zeros((len(base),3)); w=np.zeros(len(base))
    for a in range(8):
        for b in range(a+1,8):
            A,B=np.array(c[a]),np.array(c[b])
            if abs(A-B).sum()!=1: continue
            da=D[tuple((base+A).T)]; db=D[tuple((base+B).T)]; m=(da<0)!=(db<0); t=da/(da-db+1e-20); q=A+(B-A)*t[:,None]; acc[m]+=q[m]; w[m]+=1
    V=lo+(base+acc/w[:,None])*h
    e=h*.25
    def grad(p):
        g=np.stack([f(p+np.eye(3)[k]*e)-f(p-np.eye(3)[k]*e) for k in range(3)],-1)/(2*e); return g
    F=[]
    for ax_ in range(3):
        u,v=(ax_+1)%3,(ax_+2)%3; s0=[slice(None)]*3; s1=[slice(None)]*3; s0[ax_]=slice(0,-1); s1[ax_]=slice(1,None); A=inside[tuple(s0)]; B=inside[tuple(s1)]; E=np.stack(np.nonzero(A!=B),-1)
        ok=(E[:,u]>0)&(E[:,v]>0)&(E[:,u]<n[u]-1)&(E[:,v]<n[v]-1); E=E[ok]; fl=A[tuple(E.T)]
        def at(du,dv): q=E.copy(); q[:,u]-=du; q[:,v]-=dv; return idx[tuple(q.T)]
        a,b,c_,d=at(1,1),at(0,1),at(0,0),at(1,0); q=np.where(fl[:,None],np.stack([a,b,c_,d],-1),np.stack([d,c_,b,a],-1)); F.append(q)
    Q=np.concatenate(F); Q=Q[(Q>=0).all(1)]
    for _ in range(iters):
        g=grad(V); V=V-g*(f(V)/np.maximum((g*g).sum(-1),.25))[:,None]*.9
        # 讓點分布均勻一點
        nb=np.zeros_like(V); k=np.zeros(len(V))
        for i in range(4): np.add.at(nb,Q[:,i],V[Q[:,(i+1)%4]]+V[Q[:,(i+3)%4]]); np.add.at(k,Q[:,i],2)
        N=g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9); L=nb/np.maximum(k,1)[:,None]-V; V=V+(L-N*(L*N).sum(-1,keepdims=True))*.5
    g=grad(V); V=V-g*(f(V)/np.maximum((g*g).sum(-1),.25))[:,None]; g=grad(V); N=g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9)
    # 沿短的對角線切成三角形
    d1=np.linalg.norm(V[Q[:,0]]-V[Q[:,2]],axis=-1); d2=np.linalg.norm(V[Q[:,1]]-V[Q[:,3]],axis=-1); s=d1<d2
    T=np.concatenate([Q[s][:,[0,1,2]],Q[s][:,[0,2,3]],Q[~s][:,[0,1,3]],Q[~s][:,[1,2,3]]])
    # 轉向檢查
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); flip=(fn*N[T].sum(1)).sum(-1)<0; T[flip]=T[flip][:,::-1]
    return V,N,T
def trim(V,N,T,keep):
    k=keep(V); t=T[k[T].any(1)]; u,inv=np.unique(t,return_inverse=True); return V[u],N[u],inv.reshape(-1,3)

def wrapU(V,N,T,uv,per):
    """繞一圈的貼圖：跨過接縫的三角形，複製一份點"""
    u=uv[T][:,:,0]; mx=u.max(1,keepdims=True); need=(mx-u)>per/2; V,N,uv,T=V.copy(),N.copy(),uv.copy(),T.copy(); src=T[need]; uq,inv=np.unique(src,return_inverse=True); n=len(V)
    V=np.concatenate([V,V[uq]]); N=np.concatenate([N,N[uq]]); a=uv[uq].copy(); a[:,0]+=per; uv=np.concatenate([uv,a]); T[need]=n+inv.ravel(); return V,N,uv,T

# ---------- 寫成模型檔 ----------
def ao(V,N,f,R=(.012,.03,.07,.14),lo=.35):
    o=np.ones(len(V)); 
    for r in R: o*=1-.33*np.clip(1-f(V+N*r)/r,0,1)
    return np.clip(o,lo,1)
class Model:
    def __init__(s,hide=None): s.g=[]; s.b=bytearray(); s.hide=hide                # hide(V,N)：哪些點客人永遠看不到（背面），整塊看不到的就不存
    def add(s,V,N,T,uv,rgb,a,tex,sss=0.,L=None):
        """rgb：顏色（線性光，乘上貼圖），可以是一個顏色或每點一個。L：每點兩個 0–1 的數（布用的：燈照得到幾成、跟著哪一節手臂走）"""
        if s.hide is not None:
            k=s.hide(V,N); T=T[~k[T].all(1)]; m=len(V); u,i=np.unique(T,return_inverse=True); T=i.reshape(-1,3); V,N,uv,rgb,a,sss,L=[x[u] if np.ndim(x) and len(x)==m else x for x in(V,N,uv,rgb,a,sss,L)]
        n=len(V); lo=V.min(0); sz=np.maximum(V.max(0)-lo,1e-5); ulo=uv.min(0); us=np.maximum(uv.max(0)-ulo,1e-5)
        def put(x):
            while len(s.b)%4: s.b.append(0)
            o=len(s.b); s.b+=x.tobytes(); return [o,int(x.size)]
        P=np.round((V-lo)/sz*65535).astype('<u2'); l=np.abs(N).sum(-1,keepdims=True); q=N/np.maximum(l,1e-9); x,y,z=q.T; fx=np.where(z<0,(1-np.abs(y))*np.where(x>=0,1,-1),x); fy=np.where(z<0,(1-np.abs(x))*np.where(y>=0,1,-1),y); O=np.round(np.stack([fx,fy],-1)*32767).astype('<i2')
        U=np.round((uv-ulo)/us*65535).astype('<u2'); c=np.broadcast_to(np.array(rgb,float),(n,3)); C=np.zeros((n,4),'u1'); C[:,:3]=np.clip(np.power(np.maximum(c,1e-6),1/2.2)/2*255,0,255).round(); C[:,3]=np.clip(np.asarray(a)*255,0,255).round(); S=np.full(n,int(sss*255),'u1') if np.isscalar(sss) else np.clip(sss*255,0,255).astype('u1')
        w=2 if n<65536 else 4; I=T.astype('<u2' if w==2 else '<u4').ravel(); r=lambda v:[round(float(k),6) for k in v]
        s.g.append(dict(tex=tex,kind='std',metal=0,glow=0,col=None,two=0,n=n,base=int(I.size),pcs=[],lo=r(lo),sz=r(sz),ulo=r(ulo),us=r(us),P=put(P),N=put(O),U=put(U),C=put(C),S=put(S),w=w,I=put(I),**({} if L is None else dict(L=put(np.round(np.clip(L,0,1)*65535).astype('<u2')))))); print('  ',tex,n,'點',len(T),'面')
    def save(s,name): j=json.dumps(dict(g=s.g,b=base64.b64encode(bytes(s.b)).decode()),separators=(',',':')); open(OUT+name+'.json','w').write(j); print(name,len(j)//1024,'KB')

