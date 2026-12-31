"""把穿好的衣服（wear.py 算完的 worn.npz）做成網頁讀得懂的模型：python3 dress.py（輸出 cookf、cookarm、cookfore、cookhand）
毛衣和裙片直接用模擬出來的布；圍裙的胸片、腰頭、吊帶、口袋照著模擬的形狀，做成有厚度、有車線的布。
手的皮膚沿用原本的，一個點都不動；袖口的羅紋沿用原本的形狀，換成新的毛線。
影子（布和布貼著的地方、摺痕裡面、頭和手擋住燈的地方）在這裡先算好，畫成一張圖 ../t/dress_b.jpg：
紅＝燈照得到幾成、綠＝四周的光剩幾成（這兩個開根號存，暗的地方才細緻）、藍＝縫線、車線、小皺褶的明暗（1/RISE 是原本的顏色，再上去比較亮）。大的摺痕是真的立體，小的畫在圖裡，檔案才不會太大。"""
import sys, os, json, base64; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sdf import *
from scipy.ndimage import map_coordinates, spline_filter, gaussian_filter1d
import drape as D, wear as W
WEAR=os.environ.get('WEAR') or '/tmp/wear/'; HANDS=os.environ.get('MODELS') or OUT                          # HANDS：原本的兩隻手、頭從哪裡讀
WOOL=np.array((.085,.097,.075))*1.10; CANVAS=np.array((.367,.308,.214)); TW,TC=.1000,.1120                      # 布的顏色（乘上貼圖）、貼圖一張多寬（公尺），貼圖在 weave.py
LAMP=np.array((.473,.745,.645)); RISE=1.4                                                                # 吊燈的位置（換成模型裡的方向）；圖裡的明暗最多可以比原本亮幾倍（room.js 也寫了一次）
DIM=lambda y:1-.62*np.clip((y-.345)/.13,0,1)**1.2                                                       # 燈罩壓得低：光到胸口就慢慢暗下去
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)

# ==================== 模擬出來的布 ====================
class Sheet:
    """一片布：格子編號、紙樣位置、要不要翻面"""
    def __init__(s,I,X,Y,flip): s.I,s.X,s.Y,s.flip=I,X,Y,flip
    def quads(s): I=s.I; q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); return q[:,::-1] if s.flip else q
def read(name='worn'):
    z=np.load(WEAR+name+'.npz'); P={}
    for k in z.files:
        if k.startswith('p_'): a=z[k]; I=a[0].astype(int); f=I.min()<0; P[k[2:]]=Sheet(-I-1 if f else I,a[1],a[2],f)
    return z['x'].astype(float),P
def tris(q,V):
    d1=np.linalg.norm(V[q[:,0]]-V[q[:,2]],axis=-1); d2=np.linalg.norm(V[q[:,1]]-V[q[:,3]],axis=-1); s=d1<d2; T=np.concatenate([q[s][:,[0,1,2]],q[s][:,[0,2,3]],q[~s][:,[0,1,3]],q[~s][:,[1,2,3]]]); return T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
def links(q): e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); e=np.sort(e,1); return np.unique(e[e[:,0]!=e[:,1]],axis=0)
def add(n,i,v): return np.stack([np.bincount(i,v[:,k],minlength=n) for k in range(v.shape[1])],-1)
def soften(V,q,n=4,lam=.50,mu=-.53):
    """去掉模擬留下來的小疙瘩，大的皺褶不會變"""
    e=links(q); c=np.bincount(e.ravel(),minlength=len(V)).astype(float); on=(c>0)[:,None]; c[c==0]=1; V=V.copy()
    for k in range(n*2): a=add(len(V),e[:,0],V[e[:,1]])+add(len(V),e[:,1],V[e[:,0]]); V+=(a/c[:,None]-V)*on*(lam if k%2==0 else mu)
    return V
def normals(V,T):
    f=nz(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])); N=np.zeros_like(V)
    for k in range(3): a=nz(V[T[:,(k+1)%3]]-V[T[:,k]]); b=nz(V[T[:,(k+2)%3]]-V[T[:,k]]); w=np.arccos(np.clip((a*b).sum(1),-1,1)); N+=add(len(V),T[:,k],f*w[:,None])
    return nz(N)
def refine(V,S):
    """每一格切成四格，邊緣跟著變圓（Catmull–Clark）；縫在一起的點還是同一點"""
    n=len(V); Q=np.concatenate([s.quads() for s in S.values()]); nf=len(Q); E=np.sort(np.concatenate([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]),1); uk,inv=np.unique(E[:,0]*n+E[:,1],return_inverse=True); inv=inv.ravel(); ne=len(uk); e=np.stack([uk//n,uk%n],-1); cnt=np.bincount(inv,minlength=ne)
    fp=V[Q].mean(1); mid=V[e].mean(1); sf=add(ne,inv,np.tile(fp,(4,1))); in_=cnt==2; ep=np.where(in_[:,None],(mid*2+sf)/4,mid); val=np.bincount(e.ravel(),minlength=n).astype(float); nfv=np.bincount(Q.ravel(),minlength=n).astype(float)
    F=add(n,Q.ravel(),np.repeat(fp,4,0))/np.maximum(nfv,1)[:,None]; R=add(n,e.ravel(),np.repeat(mid,2,0))/np.maximum(val,1)[:,None]; vp=(F+2*R+(val-3)[:,None]*V)/np.maximum(val,1)[:,None]; b=e[~in_]; nb=np.bincount(b.ravel(),minlength=n); side=add(n,b[:,0],V[b[:,1]])+add(n,b[:,1],V[b[:,0]]); vp=np.where((nb==2)[:,None],V*.75+side*.125,np.where((nb>0)[:,None],V,vp)); vp=np.where((val==0)[:,None],V,vp)
    out={}; at=0; key=lambda a,b_:np.searchsorted(uk,np.minimum(a,b_)*n+np.maximum(a,b_))+n
    for k,s in S.items():
        I=s.I; r,c=I.shape; J=np.zeros((2*r-1,2*c-1),int); J[::2,::2]=I; J[::2,1::2]=key(I[:,:-1],I[:,1:]); J[1::2,::2]=key(I[:-1],I[1:]); m=(r-1)*(c-1); J[1::2,1::2]=(np.arange(at,at+m)+n+ne).reshape(r-1,c-1); at+=m
        def up(A): B=np.zeros(J.shape); B[::2,::2]=A; B[::2,1::2]=(A[:,:-1]+A[:,1:])/2; B[1::2,::2]=(A[:-1]+A[1:])/2; B[1::2,1::2]=(A[:-1,:-1]+A[1:,1:]+A[:-1,1:]+A[1:,:-1])/4; return B
        out[k]=Sheet(J,up(s.X),up(s.Y),s.flip)
    return np.concatenate([vp,ep,fp]),out
def grid_tri(nr,nc,G,n):
    """格子接成三角形，正面朝 n（整片一起決定，側面那幾排才不會有的朝裡、有的朝外）"""
    i=(np.arange(nr-1)[:,None]*nc+np.arange(nc-1)).ravel(); V=G.reshape(-1,3); T=tris(np.stack([i,i+nc,i+nc+1,i+1],-1),V); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); return T if (f*n.reshape(-1,3)[T].sum(1)).sum()>=0 else T[:,::-1]
class Skin:
    """一片布的表面：給紙樣上的位置，回傳它在身上的位置，和朝外的方向"""
    def __init__(s,P,rc,sign=1.,center=None): s.c=[spline_filter(P[...,k],3,mode='nearest') for k in range(3)]; s.rc=rc; s.sign=sign
    def p(s,X,Y): r=np.stack([np.ravel(a) for a in s.rc(X,Y)]); return np.stack([map_coordinates(c,r,order=3,mode='nearest',prefilter=False) for c in s.c],-1).reshape(np.shape(X)+(3,))
    def at(s,X,Y,h=.0012): X,Y=np.broadcast_arrays(np.asarray(X,float),np.asarray(Y,float)); return s.p(X,Y),nz(np.cross(s.p(X+h,Y)-s.p(X-h,Y),s.p(X,Y+h)-s.p(X,Y-h)))*s.sign
wave=lambda s,k,seed=0.:noise(np.stack([np.asarray(s)*k+seed*7.3,0*np.asarray(s)+seed*3.1,0*np.asarray(s)+.5],-1),1.)       # 一條線上慢慢變的亂數

# ==================== 一塊一塊收起來，最後一起算影子 ====================
ALL_=[]
def piece(part,tex,V,N,T,uv,rgb,dark=1.,sss=0.,w=1.,at=None,g=0):
    """g=1：小東西，另外收一堆，瘦身的時候留細一點。at：攤平以後在哪裡（公尺），影子的圖照這個位置畫；沒有給的（鉛筆、扣子、脖子）影子存在點上。w：跟著哪一節手臂走"""
    n=len(V); b=lambda a:np.broadcast_to(np.asarray(a,float),(n,)).copy(); p=dict(part=part,tex=tex,V=V,N=N,T=T,uv=uv,rgb=np.broadcast_to(np.asarray(rgb,float),(n,3)).copy(),dark=b(dark),sss=b(sss),w=b(w),g=g); ALL_.append(p)
    if at is not None: p['at']=np.asarray(at,float)
def relief(V,N,Nf):
    """小起伏的明暗：有起伏的那一面，和平的那一面比，燈照到的多了幾成"""
    l=nz(LAMP-V); a=np.clip((N*l).sum(-1)*.85+.15,.10,1); b=np.clip((Nf*l).sum(-1)*.85+.15,.02,1); u=np.clip(Nf[...,1]-N[...,1],-1,1); return np.clip(b/a*(1+.25*u),.40,RISE)
def lay(part,skin,X,Y,off,rgb,dark=1.,tile=TC,uv0=(0,0),tex='canvas',sss=.12,flat=None,fine=None,g=0):
    """照著紙樣上的格子鋪一塊有起伏的布；off：離原本的布面多高；fine：車線、小皺褶（畫進圖裡，不做成立體的）；flat：攤平以後的位置（往回折的邊也攤開）"""
    p,n=skin.at(X,Y); G=p+n*off[...,None]; T=grid_tri(*X.shape,G,n); V=G.reshape(-1,3); up=lambda v:(lambda N:np.where((np.linalg.norm(N,axis=1)<.5)[:,None],n.reshape(-1,3),N))(normals(v,T)); N=up(V); dark=np.ravel(np.broadcast_to(dark,X.shape)).copy()
    if fine is not None: dark*=relief(V,N,up((G+n*fine[...,None]).reshape(-1,3)))
    piece(part,tex,V,N,T,np.stack([X.ravel()/tile+uv0[0],Y.ravel()/tile+uv0[1]],-1),rgb,dark,sss,at=None if flat is None else np.stack([np.ravel(a) for a in np.broadcast_arrays(*flat)],-1),g=g)
def edge(d,w,st=.0018,h=.0011,s=None,seed=0.,pk=.00042):
    """布邊往內摺、車一道線：離布邊 d 的地方有多圓、多少小起伏、多暗。s：沿著布邊走多遠（車線會讓布一縮一縮的）"""
    g=np.exp(-((d-(w-st))/.00055)**2); rnd=np.where(d<.0011,-.0011*(1-np.sqrt(np.clip(1-(1-d/.0011)**2,0,1))),0); z=h*(1-ss((d-w)/.0010))-.00055*g; k=1-.34*g-.14*np.exp(-((d-w-.0006)/.0010)**2)
    if s is not None: z=z+pk*(wave(s,105,seed)+.5*wave(s,47,seed+5))*np.exp(-((d-(w-st))/.0048)**2)
    return rnd,z,k
def rail(w,back=-.0030):
    """布邊附近的格子（由外往裡排好）：最外面一排往回折，看得到厚度；車線的地方密一點"""
    d=[.0004,.0011,.0022]+(list(np.linspace(.0036,w-.0040,max(2,int(round((w-.0076)/.0022))+1))) if w>.0080 else [])+[w-.0030,w-.0024,w-.0018,w-.0012,w-.0005,w,w+.0004,w+.0009,w+.0020,w+.0042]; o=[0,0]
    for v in sorted(d):
        if v-o[-1]>.00029: o.append(v)
    return np.array(o),np.array([back]+[0]*(len(o)-1))

x,P=read(sys.argv[1] if len(sys.argv)>1 else 'worn'); KN=['front','back','-1_front','-1_back','1_front','1_back','collar']; AP=['bib','band','skirt']; ST=['strap-1','strap1']

# ==================== 毛衣 ====================
S={k:P[k] for k in KN}; V=soften(x,np.concatenate([s.quads() for s in S.values()]),4); V,S=refine(V,S); q=np.concatenate([s.quads() for s in S.values()]); T=tris(q,V); N=normals(V,T)
far=np.full(len(V),.05)                                                                                 # 離最近的縫線多遠
def near(s,d): np.minimum.at(far,s.I.ravel(),np.maximum(d,0).ravel())
for k in('front','back'): s=S[k]; near(s,np.minimum(np.abs(s.X[:,:1])-np.abs(s.X),s.Y[:1]-s.Y))
for k in('-1_front','-1_back','1_front','1_back'): s=S[k]; near(s,np.minimum(s.X,np.abs(s.Y[-1:])-np.abs(s.Y)))
near(S['collar'],-S['collar'].Y)
V=V+N*.0011; N=normals(V,T); seam=(1-.30*np.exp(-(far/.0024)**2))*relief(V,N,normals(V+N*(-.0012*np.exp(-(far/.0026)**2)+.0006*np.exp(-((far-.0072)/.0030)**2))[:,None],T))               # 往外一點：毛衣有厚度，才會貼著圍裙；縫線那裡凹下去
def along(sd,a,b):
    """袖子每一圈在手臂上多遠的地方（從肩膀量；手肘在 U）"""
    A=W.ARM[sd]; m=(V[a.I].mean(0)+V[b.I].mean(0))/2; u,f=nz(A['E']-A['S']),nz(A['W']-A['E']); U=np.linalg.norm(A['E']-A['S']); k=(m-A['E'])@(u+f)>0; return np.maximum.accumulate(np.where(k,U+(m-A['E'])@f,(m-A['S'])@u)),U
def panel(part,k,cols=slice(None),w=1.,ribs=False):
    s=S[k]; I,X,Y=s.I[:,cols],s.X[:,cols],s.Y[:,cols]; sl='_' in k; v,n=V[I.ravel()],N[I.ravel()]; T_=tris(Sheet(np.arange(I.size).reshape(I.shape),X,Y,s.flip).quads(),v); uv=np.stack([Y.ravel()/TW,-X.ravel()/TW],-1) if sl else np.stack([X.ravel()/TW,Y.ravel()/TW],-1); piece(part,'wool',v,n,T_,uv,WOOL,seam[I.ravel()],.10,np.broadcast_to(w,I.shape).ravel(),np.stack([X.ravel(),Y.ravel()],-1))
panel('cookf','front'); panel('cookf','back')
s_,U=along(-1,S['-1_front'],S['-1_back']); cut=int(np.searchsorted(s_,U-.045)); X=S['-1_front'].X[0]; print('右手的袖子：手肘在第',int(np.searchsorted(s_,U)),'圈，從第',cut,'圈分開；一圈多遠',s_[::20].round(3))
for k in('-1_front','-1_back'): panel('cookarm',k,slice(0,cut+3),ss(X[:cut+3]/.10)); panel('cookfore',k,slice(cut-1,None),ss((s_[cut-1:]-s_[cut])/.090))
for k in('1_front','1_back'): panel('cookhand',k,slice(None),ss(S[k].X[0]/.12))
# 高領：往外反摺一次，下巴壓著的地方鬆鬆地堆起來；羅紋是真的一條一條凸起來的
sc=S['collar']; G=V[sc.I][:,:-1]; nc=G.shape[1]; NR=66; m=NR*4; low=lambda L,k:np.fft.irfft(np.where(np.arange(L.shape[0]//2+1)[:,None]<=k,np.fft.rfft(L,axis=0),0),L.shape[0],axis=0); res=lambda L:np.stack([np.interp(np.arange(m+1)/m*nc,np.arange(nc+1),np.r_[L[:,k],L[:1,k]]) for k in range(3)],-1)
seam_=low(G[0],6); top=G[np.argmax(G[...,1],0),np.arange(nc)]; top=low(top,3); top[:,1]=np.minimum(top[:,1]+.002,.4250+.95*np.maximum(.080-top[:,2],0)+.10*np.maximum(np.abs(top[:,0])-.022,0)); A,B=res(seam_),res(top); a=np.arange(m+1)/m; cen=lambda L:np.array((0,0,1.))*L[:,2].mean()
o=nz((A-cen(A))*np.array((1,0,1.))); o=nz(np.cross(np.gradient(A,axis=0),np.array((0,1.,0)))); o*=np.sign((o*(A-cen(A))).sum(-1)).mean().round(); o=nz(o*np.array((1,0,1.))); front=ss((o[:,2]+.1)/.9)
R_=.0036; hem=A+o*.0052-np.array((0,.0050,0)); roll=B-np.array((0,R_,0)); th=np.linspace(np.pi,0,7)[:,None,None]; arc=roll[None]+o[None]*R_*np.cos(th)*1.05+np.array((0,1.,0))*R_*np.sin(th); inn=np.linspace(1,0,4)[:-1,None,None]; inner=arc[:1]-inn*np.array((0,.018,0))-o[None]*inn*.0015
t=np.linspace(0,1,17)[1:,None,None]; down=arc[-1:]*(1-t)+hem[None]*t; Lh=np.linalg.norm(hem-arc[-1],axis=-1); belly=np.sin(np.pi*t[...,0])*(.0026+.0012*front)[None]; fold=(np.sin(2*np.pi*(t[...,0]*(1.35+.35*front)[None]+.10+.13*np.sin(2*np.pi*a*2+.6)[None]+.07*np.sin(2*np.pi*a*5+2.)[None]))*(.0006+.0016*front)[None])*np.sin(np.pi*np.clip(t[...,0],0,1)); down=down+o[None]*(belly+fold)[...,None]
tuck=np.stack([hem-o*.0008-np.array((0,.0012,0)),hem-o*.0024-np.array((0,.0010,0)),hem-o*.0034+np.array((0,.0020,0))]); Gf=np.concatenate([inner,arc,down,tuck]); Gf[:,-1]=Gf[:,0]; gn=nz(np.cross(np.gradient(Gf,axis=1),np.gradient(Gf,axis=0))); ref=np.concatenate([-np.ones(3),np.zeros(7),np.ones(len(down)),np.zeros(3)])[:,None]; gn*=np.sign((gn*o[None]*ref[...,None]).sum()); rib=np.cos(2*np.pi*NR*a+.35*np.sin(2*np.pi*a*3)); fade=np.concatenate([np.ones(10+len(down)),np.zeros(3)])[:,None]; Gf=Gf+gn*(.00095*np.tanh(1.6*rib)[None]*fade)[...,None]
T_=grid_tri(*Gf.shape[:2],Gf,gn); v=Gf.reshape(-1,3); n=normals(v,T_); nn=n.reshape(Gf.shape); e=nz(nn[:,0]+nn[:,-1]); nn[:,0]=nn[:,-1]=e; run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Gf,axis=0),axis=-1).mean(1))]; piece('cookf','wool',v,nn.reshape(-1,3),T_,np.stack([np.tile(a*3,len(run)),np.repeat(run/TW,m+1)],-1),WOOL,np.tile(1-.30*ss(-rib),(len(run),1)).ravel(),.10,at=np.stack([np.tile(a*sc.X.max(),len(run)),np.repeat(run,m+1)],-1),g=1)

# ==================== 圍裙 ====================
S={k:P[k] for k in AP}; Va=soften(x,np.concatenate([s.quads() for s in S.values()]),3); Va,S=refine(Va,S)
b=S['bib']; nv,J=(b.I.shape[0]-1),(b.I.shape[1]-1)//2; HB,BT,BB,EA=W.BIBH,W.BT,W.BB,W.EASE
def half(Y): t=np.clip(Y/HB,0,1); return (BT+(BB-BT)*(1-t)**1.7)*(1+EA*(1-t)**2)
bib=Skin(Va[b.I],lambda X,Y:((1-Y/HB)*nv,J*(1+X/half(Y))))
if (bib.at(0.,.1)[1])[2]<0: bib.sign=-1
CR=[(-.056,.172,-.018,.074,.0095,.0030),(.058,.176,.082,.098,.0085,.0022),(-.066,.150,-.094,.060,.0090,.0022),(.020,.066,.052,.006,.0085,.0024),(-.040,.058,-.050,.004,.0080,.0026),(-.006,.044,.000,.002,.0070,.0020),(.082,.060,.098,.004,.0080,.0022),(-.092,.046,-.104,.004,.0075,.0020),(-.086,.034,.010,.022,.0085,.0016),(.020,.030,.104,.040,.0080,.0014)]          # 穿久了、彎著身體留下來的摺痕：從哪裡到哪裡、多寬、多高
def crease(X,Y):
    z=0*X
    for x0,y0,x1,y1,s,h in CR: d=np.array((x1-x0,y1-y0)); L=np.hypot(*d); d=d/L; t=(X-x0)*d[0]+(Y-y0)*d[1]; e=(Y-y0)*d[0]-(X-x0)*d[1]+.0040*np.sin(t*42+x0*90); s_=s*(.75+.5*np.clip(t/L,0,1)); z=z+h*(np.exp(-(e/s_)**2)-.55*np.exp(-((e-1.7*s_)/(s_*1.1))**2))*ss(t/(L*.35))*ss((L-t)/(L*.40))
    return z
def fibre(X,Y): return .00030*noise(np.stack([X,Y,0*X],-1),62)+.00055*noise(np.stack([X,Y,0*X+.3],-1),27)                                # 洗過的布不會是平的
def rows(top_w,tot,step): d,z=rail(top_w); m=max(2,int((tot-d[-1])/step)); return np.concatenate([d,d[-1]+(tot-d[-1])*np.arange(1,m+1)/m]),np.concatenate([z,np.zeros(m)])
def board(skin,hw,Ys,zt,dt,wt,w,n,rgb,base,off=None,small=None,seed=0.,part='cookf',uv0=(0,0),st=.0018):
    """兩側和上緣都摺邊車線的一片布"""
    d,z=rail(w); H=hw(Ys)[:,None]; inner=np.linspace(-1,1,n+2)[1:-1][None]*(H-d[-1]); X=np.concatenate([-(H-d[None]),inner,(H-d[None])[:,::-1]],1); zs=np.concatenate([z,np.zeros(n),z[::-1]])[None]; Y=np.broadcast_to(Ys[:,None],X.shape); ds=H-np.abs(X); side=np.sign(X)
    ra,a,ka=edge(ds,w,st,s=Y,seed=seed); _,a2,_=edge(ds,w,st,s=Y,seed=seed+11); a=np.where(side>0,a2,a); rb,b_,kb=edge(np.broadcast_to(dt[:,None],X.shape),wt,.0020,s=X,seed=seed+3); fine=np.maximum(a,b_)+np.minimum(np.minimum(a,b_)+.0003,0); z_=base+.0009+np.minimum(ra,rb)+np.minimum(zs,zt[:,None]); k=ka*kb
    if off is not None: z_=z_+off(X,Y,ds,dt[:,None])
    if small is not None: fine=fine+small(X,Y,ds,dt[:,None])
    lay(part,skin,X,Y,z_,rgb,k,uv0=uv0,flat=(X-side*zs,Y-zt[:,None]),fine=fine)
dT,zT=rows(.0150,HB+.004,.0026); Ys=HB-dT; big=lambda X,Y,ds,dt:crease(X,Y)*ss((ds-.002)/.018)*ss((dt-.006)/.02)*(.15+.85*ss((Y-.001)/.014))+.0034*np.exp(-(dt/.020)**2)*np.clip(1-(X/.050)**2,0,1); small=lambda X,Y,ds,dt:fibre(X,Y)*ss((ds-.004)/.02)*ss((dt-.010)/.02)                                        # 上緣中間鬆鬆的，離身體一點
board(bib,half,Ys,zT,dT,.0150,.0085,84,CANVAS,.0002,big,small)
# 口袋：縫上去的一片，口子鬆鬆地張開；插一枝寫單的鉛筆、一張摺起來的單子
PX,PY=(.011,.069),(.0940,.1605)
def edges(a,b,mid): e=np.array((0,0,.0005,.0014,.0021,.0026,.0030,.0034,.0040,.0060)); return np.concatenate([a+e,np.linspace(a+.0060,b-.0060,mid+2)[1:-1],b-e[::-1]])
xs=edges(*PX,17); ys=np.concatenate([PY[0]+np.array((0,0,.0005,.0014,.0021,.0026,.0030,.0034,.0040,.0060)),np.linspace(PY[0]+.0060,PY[1]-.0150,17)[1:],PY[1]-np.array((.0136,.0124,.0116,.0110,.0104,.0098,.0092,.0084,.0060,.0036,.0018,.0008,.0003,0))])[::-1]; X,Y=np.meshgrid(xs,ys); dx=np.minimum(X-PX[0],PX[1]-X); db=Y-PY[0]; dt=PY[1]-Y; e=(X-sum(PX)/2)/((PX[1]-PX[0])/2); d=np.minimum(dx,db); gr=lambda a,c:np.exp(-((a-c)/.00055)**2); al=np.where(dx<db,Y,X)
low=np.zeros(X.shape); low[:,[0,-1]]=-1; low[-1]=-1
z=.0014+.0014*np.sqrt(np.clip(d/.0016,0,1))+.0066*(1-e**2)*np.exp(-dt/.019)*np.clip(d/.004,0,1)+.0030*np.exp(-((X-.0402)/.0075)**2)*np.exp(-dt/.030)+.0014*np.exp(-((db-.012-.004*e**2)/.0070)**2)*(1-e**2); fz=-.0006*np.where(dt>.003,gr(d,.0030),0)+.0010*np.clip((.0116-dt)/.0010,0,1)-.0006*gr(dt,.0101)+.00042*wave(al,110,2.)*np.exp(-((d-.003)/.0036)**2)+fibre(X+.3,Y)*np.clip(d/.01,0,1); z=np.where(low<0,.0002,z); fz=np.where(low<0,0,fz); k=1-.36*np.where(dt>.003,gr(d,.0030),0)-.30*gr(dt,.0101)
rowsX=np.concatenate([X[:1],X[:1],X]); rowsY=np.concatenate([Y[:1]-.011,Y[:1]-.0004,Y]); rowsZ=np.concatenate([z[:1]-.0068,z[:1]-.0020,z]); rowsK=np.concatenate([k[:1]*.35,k[:1]*.75,k]); fx=X.copy(); fx[:,0]-=.0012; fx[:,-1]+=.0012; fy=Y.copy(); fy[-1]-=.0012; lay('cookf',bib,rowsX,rowsY,rowsZ,CANVAS*1.03,rowsK,uv0=(.31,.13),flat=(np.concatenate([fx[:1],fx[:1],fx]),np.concatenate([fy[:1]+.0130,fy[:1]+.0022,fy])),fine=np.concatenate([fz[:1],fz[:1],fz]),g=1)
def at(X,Y,o): p,n=bib.at(np.array(X),np.array(Y)); return p+n*o,n
pa,pn=at(.0385,.1320,.0040); pb,_=at(.0450,.2020,.0088); ax_=nz(pb-pa); LP=.0790; pb=pa+ax_*LP; e1=nz(np.cross(ax_,pn)); e2=np.cross(e1,ax_); ytop=at(.040,PY[1]-.0055,0)[0][1]
def pen(p):                                                                                              # 六角的筆桿、銅圈、橡皮擦；口袋裡面看不到的那一截就不做
    q=p-pa; t=q@ax_; u,v=q@e1,q@e2; r=np.hypot(u,v); hx=np.maximum(np.abs(v),np.abs(u)*.866+np.abs(v)*.5); body=smax(hx-.0033,r-.00365,.0004); fer=r-.0037+.00028*np.exp(-((t-LP+.0128)/.0006)**2)+.00028*np.exp(-((t-LP+.0100)/.0006)**2); rub=smax(r-.0032,t-LP+.0004,.0012); d=np.where(t<LP-.0150,body,np.where(t<LP-.0078,fer,rub)); return np.maximum(d,ytop-p[...,1])
v,n,t_=surface(pen,np.minimum(pa,pb)-.008,np.maximum(pa,pb)+.008,.00135,3); t=(v-pa)@ax_; c=np.where((t>LP-.0078)[:,None],np.array([.62,.36,.28]),np.where((t>LP-.0150)[:,None],np.array([.50,.36,.16]),np.array([.33,.055,.040]))); piece('cookf','skin',v,n,t_,v[:,:2]*4,c*1.05)
sx,sy=np.meshgrid(np.linspace(-.0095,.0095,7),np.linspace(.2690,.2500,8)); ca,sa=np.cos(.10),np.sin(.10); qx=.0245+sx*ca-(sy-.255)*sa; qy=.255-.098+sx*sa+(sy-.255)*ca
for k,(ox,oy,oz) in enumerate(((0,0,.0030),(.0011,-.0016,.0038))): lay('cookf',bib,qx+ox,qy+oy,oz+.0007*np.sin(sx*160),np.array((.74,.68,.54))*(.93+.07*k),1.,.25,(0,0),'skin',.10)
# 裙片：檯面以上看得到的那一截
s=S['skirt']; Ta=tris(np.concatenate([S[k].quads() for k in AP]),Va); Na=normals(Va,Ta); I=s.I[:50]; G=Va[I]+Na[I]*.0008; v=G.reshape(-1,3); t_=tris(Sheet(np.arange(I.size).reshape(I.shape),0,0,s.flip).quads(),v); piece('cookf','canvas',v,normals(v,t_),t_,np.stack([s.X[:50].ravel()/TC+.4,s.Y[:50].ravel()/TC],-1),CANVAS,1-.30*np.exp(-np.clip(-W.BH-s.Y[:50].ravel()-.001,0,1)/.005),.12,at=np.stack([s.X[:50].ravel(),s.Y[:50].ravel()],-1))
# 腰頭：一條平平的布，貼著身體繞過去，上下各一道車線；車線讓布一縮一縮的
s=S['band']; G=Va[s.I]; G=np.concatenate([gaussian_filter1d(G[:,:-1],5,axis=1,mode='wrap'),0*G[:,:1]],1); G[:,-1]=G[:,0]; nb,nc=G.shape[0]-1,G.shape[1]-1; band=Skin(G,lambda X,Y:(-Y/W.BH*nb,(X/W.CW+.5)*nc))
if band.at(0.,-.015)[1][2]<0: band.sign=-1
xs=np.linspace(-.290,.290,290); d,z=rail(.0042,-.0034); d=d[(d<.0062)]; z=z[:len(d)]; Yb=np.concatenate([d,np.linspace(.0070,W.BH-.0070,8),W.BH-d[::-1]]); zb=np.concatenate([z,np.zeros(8),z[::-1]]); X,Y=np.meshgrid(xs,Yb); de=np.minimum(Y,W.BH-Y); g=np.exp(-((de-.0030)/.00050)**2); rnd=np.where(de<.0014,-.0014*(1-np.sqrt(np.clip(1-(1-de/.0014)**2,0,1))),0)
z=.0036+rnd+.0006*np.sqrt(np.clip(1-((Y-W.BH/2)/(W.BH/2))**2,0,1))+.0011*wave(X+Y*.6,30,8.)+zb[:,None]; fz=-.0006*g+.00055*np.where(Y<W.BH/2,wave(X,95,20.),wave(X,95,31.))*np.exp(-((de-.003)/.0052)**2); lay('cookf',band,X,-Y,z,CANVAS*1.02,1-.34*g,uv0=(.2,.4),flat=(X,-(Y+np.where(Y<W.BH/2,1,-1)*zb[:,None])),fine=fz,g=1)
# ---------- 吊帶：車在胸片上，釘一顆扣子，往上過肩膀 ----------
for i,k in enumerate(ST):
    s1={k:P[k]}; Vs=soften(x,s1[k].quads(),4); Vs,s1=refine(Vs,s1); s=s1[k]; nr,nc=s.I.shape; G=Vs[s.I]; G=gaussian_filter1d(G,2.5,axis=0,mode='nearest'); st=Skin(G,lambda X,Y,nr=nr,nc=nc:(Y/W.SL*(nr-1),(X/W.SW+.5)*(nc-1)))
    if st.at(0.,.02)[1][2]<0: st.sign=-1
    d,z=rail(.0046,-.0030); d,z=d[d<.0072],z[:(d<.0072).sum()]; hw=W.SW/2; xs=np.concatenate([-hw+d,np.linspace(-hw+.0085,hw-.0085,5),hw-d[::-1]]); zs=np.concatenate([z,np.zeros(5),z[::-1]]); de_,ze=rail(.0046,-.0030); de_,ze=de_[de_<.0072],ze[:(de_<.0072).sum()]; ys=np.concatenate([de_,np.linspace(.0085,.330,132)]); zy=np.concatenate([ze,np.zeros(132)]); X,Y=np.meshgrid(xs,ys); de=np.minimum(hw-np.abs(X),Y); g=np.exp(-((de-.0030)/.00050)**2)+.9*np.exp(-((Y-.0200)/.00055)**2)*(np.abs(X)<hw-.003); rnd=np.where(de<.0012,-.0012*(1-np.sqrt(np.clip(1-(1-de/.0012)**2,0,1))),0)
    lay('cookf',st,X,Y,.0012+rnd+.0008*wave(Y+X,34,60.+i)+np.minimum(zs[None],zy[:,None]),CANVAS*1.01,1-.34*np.minimum(g,1),uv0=(.6+i*.17,.2),flat=(X-np.sign(X)*zs[None],Y+zy[:,None]),fine=-.0006*np.minimum(g,1)+.00042*np.where(X>0,wave(Y,100,40.+i),wave(Y,100,50.+i))*np.exp(-((de-.003)/.0045)**2),g=1)
    c,nb=st.at(np.array(0.),np.array(.0115)); e1=nz(np.cross((0,1.,0),nb)); e2=np.cross(nb,e1); rr=np.array((0,.0004,.0008,.0012,.0016,.0020,.0024,.0028,.0034,.0042,.0050,.0056,.0061,.0067,.0073,.0077,.0079,.0080)); hh=np.interp(rr,[0,.0050,.0058,.0066,.0073,.0078,.0080],[.0016,.0016,.0019,.0026,.0026,.0018,.0002]); th=np.linspace(0,2*np.pi,33); u,v=rr[:,None]*np.cos(th),rr[:,None]*np.sin(th); hd=np.minimum.reduce([np.hypot(u-a_,v-b_) for a_ in(-.0014,.0014) for b_ in(-.0014,.0014)])
    hole=hd<.00065; thr=(np.abs(u)<.0004)&(np.abs(v)<.0016)|(np.abs(v)<.0004)&(np.abs(u)<.0016); hh=hh[:,None]-.0008*hole*(~thr)+.0004*thr; G=c+nb*.0022+u[...,None]*e1+v[...,None]*e2+hh[...,None]*nb; dr=np.gradient(hh,rr,axis=0); n=nz(nb-(dr[...,None]*(np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2))).reshape(-1,3); col=np.where(thr[...,None],np.array((.55,.48,.36)),np.array((.105,.058,.034))*(1+.35*np.sin(u*900+v*500))[...,None]*(1-.8*hole)[...,None]).reshape(-1,3); v=G.reshape(-1,3); piece('cookf','skin',v,n,grid_tri(18,33,G,n),v[:,:2]*4,col)
# ---------- 領子裡面的脖子：暗暗的，才不會看到洞 ----------
v,n,t_=surface(W.bodyf,(-.070,.392,-.045),(.070,.486,.080),.0060,3); piece('cookf','skin',v,n,t_,v[:,:2]*4,(.200,.122,.086),.60,.45)

# ==================== 沿用的：袖口的羅紋（換成新的毛線）、手的皮膚 ====================
old={k:D.unpack(HANDS+k+'.json') for k in('cookfore','cookhand')}; assert json.load(open(HANDS+'cookfore.json'))['g'][1]['tex']=='knit','手已經換過新袖子了：先跑 grip.py、hands.py 做出原本的手，再跑這支'; F_=lambda c:(c*2)**2.2
def unfold(V,F):
    """羅紋是捲起來的一圈，攤成平的"""
    import xatlas; a=xatlas.Atlas(); a.add_mesh(V.astype('f4')*100,F.astype('u4')); c=xatlas.ChartOptions(); c.max_cost=4.; o=xatlas.PackOptions(); o.texels_per_unit=12.; o.padding=3; o.bilinear=True; a.generate(c,o); m,i,u=a.get_mesh(0); return m.astype(int),i.astype(int),u*np.array((a.width,a.height))/12/100
for k in old: g=old[k][1]; m_,t_,at_=unfold(g['V'],g['T']); piece(k,'wool',g['V'][m_],g['N'][m_],t_,g['U'][m_]*.085/TW,F_(g['C'][m_][:,:3])*WOOL/np.array((.150,.170,.135)),1.,.10,1.,at_); ALL_[-1].update(keep=1,g=1)
def bare(src,dst):
    """頭的模型：以前領子兩側露出來的那兩小片脖子拿掉（裡面有上面做的脖子了），臉、頭髮、帽子不動。已經拿掉過的，再跑一次也一樣"""
    g=D.unpack(src)[3]; c=g['V'][g['T']]; stay=~((c[...,1].max(1)<.53)&(np.abs(c[...,0]).max(1)<.06)); j=json.load(open(src)); a=bytearray(base64.b64decode(j['b'])); q=j['g'][3]; o=q['I'][0]; t=g['T'][stay].astype('<u2' if q['w']==2 else '<u4').tobytes(); a[o:o+len(t)]=t; q['I'][1]=q['base']=int(stay.sum())*3; j['b']=base64.b64encode(bytes(a)).decode(); open(dst,'w').write(json.dumps(j,separators=(',',':'))); print('頭：拿掉',int((~stay).sum()),'面')
bare(HANDS+'cookfhead.json',OUT+'cookfhead.json'); head=D.bowed(OUT+'cookfhead.json')

# ==================== 看不到的不存，再把影子算好 ====================
def stack(ps):
    v,t,n=[],[],0
    for p in ps: v.append(p['V']); t.append(p['T']+n); n+=len(p['V'])
    return np.concatenate(v),np.concatenate(t)
def ring(T,k,n):                                                                                         # 看得到的點，往外多留幾圈
    for _ in range(n): a=k[T].any(1); k=k.copy(); k[T[a].ravel()]=True
    return k
EYES=[(-.95,-.02,-7.55),(-1.05,-.30,-7.1),(-.50,.50,-3.55),(-.12,.40,-3.0),(-.02,.56,-3.62),(.04,.62,-1.95),(.02,.58,-1.95),(.12,.56,-1.22),(.02,.56,-1.26),(.20,.52,-1.02),(.06,.53,-1.04),(0,.57,-1.34),(.02,.53,-.93),(-.02,.46,-.98),(0,.46,-.50),(0,.76,-.68),(0,.66,-.60),(.02,.44,-.46),(.02,.71,-.12),(.02,.58,.02),(-.385,.68,-.60),(-.375,.62,-.58),(-.41,.66,-.36),(-.39,.54,-.42)]; EYES=[np.array((-(a-.493),b,-(c-.585))) for a,b,c in EYES]
for part in('cookf','cookarm','cookfore','cookhand'):
    ps=[p for p in ALL_ if p['part']==part and 'keep' not in p]; MV,MT=stack(ps if part=='cookf' else [p for p in ALL_ if p['part']!='cookf' and (part=='cookhand')==(p['part']=='cookhand')])
    for p in ps:
        see=np.zeros(len(p['V']),bool)
        for sg in(1,-1):
            for e in EYES+[LAMP]: see|=D.light(p['V'],p['N']*sg,MV,MT,far=.01,lift=.0009,lamp=e,rad=.05 if e is LAMP else .012,nd=1,nl=5)[1]>0
        see=ring(p['T'],see,14 if p['g'] else 6); t=p['T'][see[p['T']].any(1)]; u,i=np.unique(t,return_inverse=True); p['T']=i.reshape(-1,3); [p.__setitem__(k,p[k][u]) for k in('V','N','uv','rgb','dark','sss','w','at') if k in p]
OV,OT=stack(ALL_+head+[old[k][2] for k in old]); print('擋光的面',len(OT))
lit=lambda V,N,nd=160,nl=80:D.light(V,N,OV,OT,far=.12,lift=.0010,lamp=LAMP,axis=(0,-1,0),rad=.088,nd=nd,nl=nl); soft=lambda o1,y:np.clip(o1**1.35,.05,1)*DIM(y)
# ---------- 影子的圖：每一片布攤平，排進一張正方形 ----------
SIDE,PAD=1024,4; cloth=[p for p in ALL_ if 'at' in p]
def pack(px):
    """一片一片排進去，高的先放。px：一格多大（公尺）"""
    size=[np.ceil((p['at'].max(0)-p['at'].min(0))/px).astype(int)+2*PAD for p in cloth]; out=[None]*len(cloth); sky=np.zeros(SIDE,int)
    for i in sorted(range(len(cloth)),key=lambda i:-min(size[i])*1.0-size[i].max()*.35):
        best=None
        for turn in(0,1):
            w,h=size[i][::-1] if turn else size[i]
            if w>SIDE: continue
            top=np.lib.stride_tricks.sliding_window_view(sky,w).max(1); x_=int(np.argmin(top)); y_=int(top[x_])
            if y_+h<=SIDE and (best is None or y_+h<best[0]): best=(y_+h,x_,y_,turn,w,h)
        if best is None: return None
        _,x_,y_,turn,w,h=best; sky[x_:x_+w]=y_+h; out[i]=(x_,y_,turn)
    return out
px=.0008
while (spot:=pack(px)) is None: px*=1.01
print('影子的圖：一格',round(px*1000,2),'毫米')
IP,IN,IB=np.zeros((SIDE,SIDE,3)),np.zeros((SIDE,SIDE,3)),np.zeros((SIDE,SIDE)); own=-np.ones((SIDE,SIDE),int)
for i,(p,(x_,y_,turn)) in enumerate(zip(cloth,spot)):
    q=(p['at']-p['at'].min(0))/px+PAD; q=q[:,::-1] if turn else q; q=q+np.array((x_,y_)); p['L']=np.stack([q[:,0]/SIDE,1-q[:,1]/SIDE],-1); T=p['T']; a,b_,c=(q[T[:,k]] for k in range(3)); lo=np.floor(np.minimum(np.minimum(a,b_),c)-.5).astype(int); hi=np.ceil(np.maximum(np.maximum(a,b_),c)-.5).astype(int); area=(b_[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b_[:,1]-a[:,1])*(c[:,0]-a[:,0]); ok=np.abs(area)>1e-9; sp=(hi-lo)[ok].max(0)+1
    for dx in range(sp[0]):
        for dy in range(sp[1]):
            g=lo+np.array((dx,dy)); m=ok&(g<=hi).all(1)&(g>=0).all(1)&(g<SIDE).all(1); r=g[m]+.5; A,B_,C_=a[m],b_[m],c[m]; ar=area[m]; w1=((r[:,0]-A[:,0])*(C_[:,1]-A[:,1])-(r[:,1]-A[:,1])*(C_[:,0]-A[:,0]))/ar; w2=((B_[:,0]-A[:,0])*(r[:,1]-A[:,1])-(B_[:,1]-A[:,1])*(r[:,0]-A[:,0]))/ar; w0=1-w1-w2; k=(w0>-1e-4)&(w1>-1e-4)&(w2>-1e-4); wt=np.stack([w0,w1,w2],-1)[k]; t=T[m][k]; gx,gy=g[m][k].T; IP[gy,gx]=np.einsum('ij,ijk->ik',wt,p['V'][t]); IN[gy,gx]=np.einsum('ij,ijk->ik',wt,p['N'][t]); IB[gy,gx]=(wt*p['dark'][t]).sum(1); own[gy,gx]=i
on=own>=0; o1,o2=lit(IP[on],nz(IN[on])); print('影子的圖用掉',round(on.mean()*100),'%'); R_,G_=np.zeros((SIDE,SIDE)),np.zeros((SIDE,SIDE)); R_[on]=np.sqrt(np.clip(o2,0,1)); G_[on]=np.sqrt(soft(o1,IP[on][:,1]))
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image
def calm(A,sig):                                                                                          # 磨掉算光的雜點；只跟同一片布的鄰居平均
    B=np.zeros_like(A)
    for i,(p,(x_,y_,turn)) in enumerate(zip(cloth,spot)):
        w,h=(np.ceil((p['at'].max(0)-p['at'].min(0))/px).astype(int)+2*PAD)[::-1 if turn else 1]; sl=np.s_[y_:y_+h,x_:x_+w]; m=(own[sl]==i).astype(float); g=gaussian_filter(A[sl]*m,sig)/np.maximum(gaussian_filter(m,sig),1e-6); B[sl]=np.where(m>0,g,B[sl])
    return B
R_,G_=calm(R_,.9),calm(G_,.9); near_=distance_transform_edt(~on,return_distances=False,return_indices=True); im=np.stack([a[near_[0],near_[1]] for a in(R_,G_,IB/RISE)],-1); im=np.where((distance_transform_edt(~on)<24)[...,None],im,.6)                    # 空的地方填旁邊的顏色，縮小看的時候才不會透出黑邊
TOUT=os.path.join(OUT,'../t/'); Image.fromarray((np.clip(im,0,1)*255+.5).astype('u1')).save(TOUT+'dress_b.jpg',quality=int(os.environ.get('JQ',84)),subsampling=0,optimize=True); print('dress_b.jpg',os.path.getsize(TOUT+'dress_b.jpg')//1024,'KB')
for p in ALL_:
    if 'at' in p: p['a']=np.ones(len(p['V'])); p['sss']=p['w']
    else: o1,o2=lit(p['V'],p['N']); p['a']=soft(o1,p['V'][:,1])*p['dark']; p['rgb']*=(.25+.75*o2)[:,None] if p['tex']=='skin' and len(p['V'])<6000 else 1
def graft(M,path,i):
    """原封不動搬一塊過來"""
    j=json.load(open(path)); a=base64.b64decode(j['b']); g=dict(j['g'][i])
    for k,w in dict(P=2,N=2,U=2,C=1,S=1,I=2 if g['w']==2 else 4).items():
        while len(M.b)%4: M.b.append(0)
        o,n=g[k]; g[k]=[len(M.b),n]; M.b+=a[o:o+n*w]
    M.g.append(g)
for part in('cookf','cookarm','cookfore','cookhand'):
    M=Model()
    for tex in('wool','canvas','skin'):
        for few in(0,1):
            ps=[p for p in ALL_ if p['part']==part and p['tex']==tex and p['g']==few]
            if ps: v,t=stack(ps); c=lambda k:np.concatenate([p[k] for p in ps]); M.add(v,c('N'),t,c('uv'),c('rgb'),c('a'),tex,c('sss'),c('L') if 'L' in ps[0] else None)
    if part in old: graft(M,HANDS+part+'.json',2)
    M.save(part)
