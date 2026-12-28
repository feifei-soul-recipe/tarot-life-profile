"""面對門的上半身：毛衣、圍裙胸片、吊帶、腰帶。背面看不到，就不做。python3 front.py（輸出 cookf.json）"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sdf import *
src=open(os.path.join(HERE,'cook.py'),encoding='utf8').read()
# 毛衣的形狀、裙片、布帶的做法，直接沿用背對那一版
def grab(a,b): i=src.index(a); return src[i:src.index(b,i)]
exec(grab('KNIT=(','M=Model(); R0=None')); TILE=.085
exec(grab('def ring(','V,N,T=surface(collar')); exec(grab('def skirtP(','nu,nv=88,26')); exec(grab('def ribbon(','for i,s in enumerate((-1,1)): strap'))
def ribbon2(path,wid,nrm,thick=.0011):
    """沿著一條線的布帶，兩邊各一道車線"""
    path,nrm=np.array(path,float),np.array(nrm,float); nrm=nrm/np.linalg.norm(nrm,axis=1,keepdims=True); t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); sd=np.cross(t,nrm); sd/=np.linalg.norm(sd,axis=1,keepdims=True); hw=np.broadcast_to(np.array(wid,float),(len(path),))[:,None,None]/2
    half=[(-1,0,-1,0),(-.985,.62,-.75,.66),(-.945,.96,-.2,1),(-.85,1.05,0,1),(-.80,.98,.45,1),(-.775,.62,0,1),(-.75,.98,-.45,1),(-.68,1.1,0,1),(-.35,1.18,0,1)]; pr=np.array(half+[(0,1.2,0,1)]+[(-a,b,-na,nb) for a,b,na,nb in half[::-1]]+[(.97,-.8,.6,-.8),(-.97,-.8,-.6,-.8),half[0]]); a,b,na,nb=(pr[:,k][None,:,None] for k in range(4))
    V=path[:,None]+sd[:,None]*a*hw+nrm[:,None]*b*thick; N=sd[:,None]*na+nrm[:,None]*nb; N/=np.linalg.norm(N,axis=-1,keepdims=True); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); U=np.stack([(a*hw)[...,0]*5.5+np.zeros(V.shape[:2]),np.repeat(L[:,None]*5.5,V.shape[1],1)],-1); k=V.shape[1]
    V,N,U=V.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2); i=(np.arange(len(path)-1)[:,None]*k+np.arange(k-1)).ravel(); T=np.concatenate([np.stack([i,i+1,i+k+1],-1),np.stack([i,i+k+1,i+k],-1)]); m=[1,2,3,7,8,9,10,11,15,16,17,18,19]; T=np.concatenate([T]+[[(o+19,o+a_,o+b_) for a_,b_ in zip(range(0,18),range(1,19))] for o in(0,(len(path)-1)*k)]); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(f*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]; return V,N,T,U
import hands as H; from grip import g as gR; gL=H.gL                                                       # 兩隻手的袖子：只用來算陰影
DIM=lambda y:1-.62*np.clip((y-.330)/.13,0,1)**1.2                                                      # 燈罩壓得低：光到胸口就慢慢暗下去
body=lambda p:np.minimum(np.minimum(torso(p),gR(p)),gL(p))
M=Model()

# ---------- 圍裙的胸片：上緣到胸口，兩側往腰收成弧線；布是繃在身上的，凹的地方會架空 ----------
TOP,BOT=.3020,WAIST-.004
def wide(y): t=np.clip((y-BOT)/(TOP-BOT),0,1); return .0770+(.1330-.0770)*(1-t)**1.55
def zfront(x,y,off):   # 從前面往身體推，碰到毛衣就停
    z=np.full_like(x,.17)
    for _ in range(40): z=z-np.clip(torso0(np.stack([x,y,z],-1))[0]-off,-.02,.02)*.9
    return z
nu,nv=61,46; Uu,Vv=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); yy=TOP+(BOT-TOP)*Vv; yy=yy-.0030*(1-Uu**2)*(1-Vv)**3; xx=Uu*wide(yy); zz=zfront(xx,yy,.0052)
for _ in range(60):                                                                                      # 繃緊：往外取平均，不會陷進去
    a=zz.copy(); a[:,1:-1]=(zz[:,:-2]+zz[:,2:])/2; b_=zz.copy(); b_[1:-1]=(zz[:-2]+zz[2:])/2; zz=np.maximum(zz,(a*.65+b_*.35))
q=np.stack([xx,yy,zz],-1); fold=.0016*np.sin(Uu*9.5+.8*np.sin(Uu*4)+1.3)*np.clip((Vv-.42)/.58,0,1)**1.6                    # 腰帶束住，往上散開的褶
for s in(-1,1): l=(Uu*s-.98)*.55+(Vv-.0)*1.0; fold=fold+.0013*np.exp(-((l-.10)/.085)**2)*np.clip(1-Vv*1.6,0,1)              # 吊帶拉住的兩個角，斜斜的一道
fold=fold+.0009*noise(q*np.array([1,.8,1]),22)-.0012*np.clip((np.abs(Uu)-.90)/.10,0,1)**2*np.clip(1-Vv,0,1)
G=q+np.stack([0*fold,0*fold,fold],-1)
def sheet(G,uvs,rgb,occ,tex='linen',sss=.18,out=(0,0,1)):
    nv,nu=G.shape[:2]; du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); Nn=np.cross(dv,du); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True); Nn=np.where((Nn@np.array(out,float))[...,None]<0,-Nn,Nn)
    V=G.reshape(-1,3); N=Nn.reshape(-1,3); i=np.arange((nv-1)*nu).reshape(nv-1,nu)[:,:-1].ravel(); T=np.concatenate([np.stack([i,i+1,i+nu+1],-1),np.stack([i,i+nu+1,i+nu],-1)]); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]
    M.add(V,N,T,uvs.reshape(-1,2),rgb,np.clip(ao(V,N,occ,(.008,.02,.05))*DIM(V[:,1]),0,1),tex,sss); return V,N,T
def gn_of(G): n=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); n/=np.linalg.norm(n,axis=-1,keepdims=True); return np.where(n[...,2:]<0,-n,n)
def dim_last(k):                                                                                         # 剛加進去的那一塊，陰影再乘上 k
    g=M.g[-1]; o,n=g['C']; c=np.frombuffer(M.b,'u1',n,o).copy().reshape(-1,4); c[:,3]=np.round(c[:,3]*k); M.b[o:o+n]=c.tobytes()
arms=lambda p:np.minimum(gR(p),gL(p)); under=lambda p:np.minimum(torso(p),arms(p))
def bibz(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float); iu=np.clip((X/wide(Y)+1)/2*(nu-1),0,nu-1.001); iv=np.clip((TOP-Y)/(TOP-BOT)*(nv-1),0,nv-1.001); a,b=iu.astype(int),iv.astype(int); fu,fv=iu-a,iv-b; return G[b,a,2]*(1-fu)*(1-fv)+G[b,a+1,2]*fu*(1-fv)+G[b+1,a,2]*(1-fu)*fv+G[b+1,a+1,2]*fu*fv
PX,PY=(.011,.069),(.192,.2585)                                                                                                       # 口袋的左右、上下
def pocketd(p): q=np.stack([np.abs(p[...,0]-sum(PX)/2)-(PX[1]-PX[0])/2,np.abs(p[...,1]-sum(PY)/2)-(PY[1]-PY[0])/2,p[...,2]-bibz(p[...,0],p[...,1])-.0036],-1); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)
sheet(G,np.stack([xx*5.5,yy*5.5],-1),LINEN,lambda p:np.minimum(arms(p),torso(p)+.006)); V_,N_=G.reshape(-1,3),gn_of(G).reshape(-1,3); o_=np.clip(ao(V_,N_,lambda p:pocketd(p),(.0025,.006,.012),.3),0,1); dim_last(o_)
def hem(path,nrm,wid,thick=.0011,lift=.0010): 
    path=np.array(path)+np.array(nrm)*lift; V,N,T,U=ribbon(path,wid,nrm,thick); M.add(V,N,T,U,np.array(LINEN)*.97,np.clip(ao(V,N,under,(.006,.014,.03))*DIM(V[:,1]),0,1),'linen',.18)
gn=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); gn/=np.linalg.norm(gn,axis=-1,keepdims=True); gn=np.where(gn[...,2:]<0,-gn,gn)
top=G[0]*.0+G[2]; hem(top,gn[2],.0150)                                                                # 上緣反摺的縫邊
for j in(1,nu-2): hem(G[1:-1,j],gn[1:-1,j],.0080)
# 口袋：縫上去的一片，口子鬆鬆地張開；插一枝寫單的鉛筆、一張摺起來的單子
def edges(a,b,mid): e=np.array((0,.0005,.0012,.0020,.0026,.0031,.0036,.0044,.0060)); return np.concatenate([a+e,np.linspace(a+.0060,b-.0060,mid+2)[1:-1],b-e[::-1]])
X,Y=np.meshgrid(edges(*PX,9),edges(*PY,11)[::-1]); dx=np.minimum(X-PX[0],PX[1]-X); db=Y-PY[0]; dt=PY[1]-Y; e=(X-sum(PX)/2)/((PX[1]-PX[0])/2); groove=lambda d,c:np.exp(-((d-c)/.00055)**2); d=np.minimum(dx,db)
off=.0004+.0024*np.sqrt(np.clip(d/.0016,0,1))-.0010*np.where(dt>.004,groove(d,.0031),0)+.0062*(1-e**2)*np.exp(-dt/.020)+.0011*np.clip((.0112-dt)/.0010,0,1)-.0008*groove(dt,.0098)+.0030*np.exp(-((X-.0402)/.0060)**2)*np.exp(-dt/.030)+.0005*noise(np.stack([X,Y,0*X],-1),60); Pk=np.stack([X,Y,bibz(X,Y)+off],-1); lip=Pk[:1].copy(); lip[...,2]-=.0022; lip[...,1]-=.0002; low=lip.copy(); low[...,1]-=.010; low[...,2]-=.0010; Pk=np.concatenate([low,lip,Pk]); X,Y=Pk[...,0],Pk[...,1]
sheet(Pk,np.stack([X*5.5+.31,Y*5.5+.13],-1),np.array(LINEN)*1.02,lambda p:np.minimum(arms(p),torso(p)+.010)); k=np.ones(Pk.shape[:2]); k[0]=.25; k[1]=.6; q=np.ones(Pk.shape[:2]); q[2:]=1-.35*np.where(dt>.004,groove(d,.0031),0)-.35*groove(dt,.0098); dim_last((k*q).ravel())
pa=np.array((.0385,.2300,0)); pb=np.array((.0452,.3080,0)); pa[2]=bibz(pa[0],.230)+.0036; pb[2]=bibz(pb[0],TOP)+.0062; ax_=(pb-pa)/np.linalg.norm(pb-pa); LP=np.linalg.norm(pb-pa); e1=np.cross(ax_,(0,0,1.)); e1/=np.linalg.norm(e1); e2=np.cross(e1,ax_)
def pen(p):                                                                                              # 六角的筆桿、銅圈、橡皮擦
    q=p-pa; t=q@ax_; u,v=q@e1,q@e2; r=np.hypot(u,v); hx=np.maximum(np.abs(v),np.abs(u)*.866+np.abs(v)*.5); body=smax(hx-.0033,r-.00365,.0004); fer=r-.0037+.00028*np.exp(-((t-LP+.0128)/.0006)**2)+.00028*np.exp(-((t-LP+.0100)/.0006)**2); rub=smax(r-.0032,t-LP+.0004,.0012); d=np.where(t<LP-.0150,body,np.where(t<LP-.0078,fer,rub)); return np.maximum(d,.2490-p[...,1])                                                            # 口袋裡面看不到的那一截就不做
V,N,T=surface(pen,np.minimum(pa,pb)-.008,np.maximum(pa,pb)+.008,.00135,3); t=(V-pa)@ax_; c=np.where((t>LP-.0078)[:,None],np.array([.62,.36,.28]),np.where((t>LP-.0150)[:,None],np.array([.50,.36,.16]),np.array([.33,.055,.040]))); M.add(V,N,T,V[:,:2]*4,c*1.05,np.clip(ao(V,N,lambda p:np.minimum(pen(p),np.minimum(pocketd(p),p[...,2]*0+9)),(.004,.010),.3)*DIM(V[:,1]),0,1),'skin',.0)
sx,sy=np.meshgrid(np.linspace(-.0095,.0095,5),np.linspace(.2690,.2500,6)); ca,sa=np.cos(.10),np.sin(.10); qx=.0245+sx*ca-(sy-.255)*sa; qy=.255+sx*sa+(sy-.255)*ca
for k,(ox,oy,oz) in enumerate(((0,0,.0026),(.0011,-.0016,.0033))): S_=np.stack([qx+ox,qy+oy,bibz(qx,qy)+oz+.0007*np.sin(sx*160)],-1); sheet(S_,np.stack([S_[...,0]*4,S_[...,1]*4],-1),np.array((.74,.68,.54))*(.93+.07*k),lambda p:np.minimum(torso(p),pocketd(p)),'skin',.10)

# ---------- 毛衣 ----------
V,N,T=surface(torso,(-.26,-.18,-.19),(.26,.50,.20),.0105); per=round(2*np.pi*.135/TILE); th=np.arctan2(V[:,0],V[:,2]-.004)
bibd=lambda p:np.where((p[...,1]<TOP)&(p[...,1]>BOT)&(np.abs(p[...,0])<wide(p[...,1]))&(p[...,2]>0),torso0(p)[0]-.0045,9)            # 胸片壓著的地方，毛衣要暗一點
uv=np.stack([(th/(2*np.pi)+.5)*per,V[:,1]/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,per); V,N,T,uv=(lambda k:(lambda t,u_inv:(V[u_inv[0]],N[u_inv[0]],u_inv[1].reshape(-1,3),uv[u_inv[0]]))(None,np.unique(T[k[T].any(1)],return_inverse=True)))((V[:,1]>-.02)&(V[:,2]>-.105))
M.add(V,N,T,uv,KNIT,np.clip(ao(V,N,lambda p:np.minimum(body(p),bibd(p)))*DIM(V[:,1]),0,1),'knit',.10)
V,N,T=surface(collar,(-.09,.40,-.07),(.09,.48,.10),.0060); th=np.arctan2(V[:,0],V[:,2]-.0165); uv=np.stack([(th/(2*np.pi)+.5)*4,V[:,1]/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,4); M.add(V,N,T,uv,KNIT,np.clip(ao(V,N,lambda p:np.minimum(collar(p),torso(p)),(.006,.015,.03))*DIM(V[:,1]),0,1),'knit',.10)

# ---------- 裙片（檯面以上看得到的那一截）：腰上收緊、抓細褶，往下慢慢散開 ----------
def skirtF(th,y):
    a=interp(y,[-.60,-.30,-.02,.03,.075,WAIST,WAIST+.03],[.212,.196,.179,.1675,.1555,.1470,.1470]); b=interp(y,[-.60,-.30,-.02,.03,.075,WAIST,WAIST+.03],[.156,.144,.127,.1185,.1100,.1035,.1035]); w=np.clip((WAIST-y)/.5,0,1); h=np.clip(WAIST-.014-y,0,1); g=.0085*np.exp(-h/.060)*np.clip(h/.014,0,1)
    r=1+w*.080*np.cos(th*9+1.5*np.sin(th*2+1)+y*1.5)+np.clip(w*6,0,1)*.018*np.cos(th*23+4*np.sin(th*3))+g*np.cos(th*37+3.2*np.sin(th*4+.5)+h*6); e=np.stack([np.sin(th),0*th,-np.cos(th)],-1); q=np.stack([np.sin(th)*a*r,y,-np.cos(th)*b*r],-1); return q+e*(.0034*noise(q,11)*np.clip(w*5,0,1))[...,None]
nu2,nv2=240,20; U_,W_=np.meshgrid(np.linspace(0,1,nu2),np.linspace(0,1,nv2)); y2=WAIST+.004-(W_**1.25)*.25; TH=.85+(2*np.pi-1.7)*U_; G2=skirtF(TH,y2); du=np.gradient(G2,axis=1); dv=np.gradient(G2,axis=0); Nn=np.cross(dv,du); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)
if (Nn[...,0]*np.sin(TH)-Nn[...,2]*np.cos(TH)).mean()<0: Nn=-Nn
V=G2.reshape(-1,3); N=Nn.reshape(-1,3); i=np.arange((nv2-1)*nu2).reshape(nv2-1,nu2)[:,:-1].ravel(); T=np.concatenate([np.stack([i,i+1,i+nu2+1],-1),np.stack([i,i+nu2+1,i+nu2],-1)]); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]
M.add(V,N,T,np.stack([TH.ravel()*.95,V[:,1]*5.5],-1),LINEN,ao(V,N,lambda p:np.minimum(torso(p)+.004,gL(p)),(.02,.05,.09))*(1-.40*np.exp(-np.clip(WAIST-.018-V[:,1],0,1)/.007)),'linen',.18)

# ---------- 腰頭：一條平平的布，貼著身體繞過去，上下各一道車線 ----------
tb=np.linspace(-np.pi*.80,np.pi*.80,181); vb=np.array((0,.0004,.0010,.0018,.0024,.0029,.0034,.0042,.0070,.0120,.0170,.0220,.0258,.0266,.0271,.0276,.0282,.0290,.0296,.0300)); TB,VB=np.meshgrid(tb,vb); YB=WAIST+.0125-VB+.0030*np.cos(TB); E=np.stack([np.sin(TB),0*TB,np.cos(TB)],-1)
def reach(f,lo=.05,hi=.22):                                                                              # 從身體中間往外走，走到布的表面有多遠
    lo,hi=np.full(TB.shape,lo),np.full(TB.shape,hi)
    for _ in range(22): m=(lo+hi)/2; k=f(E*m[...,None]+np.stack([0*YB,YB,0*YB],-1))<0; lo=np.where(k,m,lo); hi=np.where(k,hi,m)
    return (lo+hi)/2
R=np.maximum(reach(lambda p:torso0(p)[0])+.0034,np.linalg.norm(skirtF(np.pi-TB,np.minimum(YB,WAIST+.004))[...,[0,2]],axis=-1)+.0012)
for _ in range(5): x_=R*np.sin(TB); R=np.where((np.abs(x_)<wide(YB))&(np.cos(TB)>.2),np.maximum(R,(bibz(x_,np.maximum(YB,BOT+.0005))+.0016)/np.maximum(np.cos(TB),.2)),R)
for _ in range(160): R[:,1:-1]=np.maximum(R[:,1:-1],(R[:,:-2]+R[:,2:])/2)                                      # 拉緊的布不會凹進去
R=(R.max(0)*.6+np.linspace(1,0,len(vb))[:,None]*R[0]*.4+np.linspace(0,1,len(vb))[:,None]*R[-1]*.4)
for _ in range(6): R[:,1:-1]=(R[:,:-2]+2*R[:,1:-1]+R[:,2:])/4
dv_=np.minimum(vb,.0300-vb); pr=.0022*np.sqrt(np.clip(dv_/.0012,0,1))-.0010*np.exp(-((dv_-.0029)/.0005)**2); R=R+pr[:,None]+.0007*noise(np.stack([TB*.14,YB,0*TB],-1),30)*np.clip(dv_/.004,0,1)[:,None]; Gb=E*R[...,None]+np.stack([0*YB,YB,0*YB],-1)
du=np.gradient(Gb,axis=1); dv=np.gradient(Gb,axis=0); Nn=np.cross(dv,du); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True); Nn=np.where((Nn*E).sum(-1,keepdims=True)<0,-Nn,Nn); n0=len(M.g); V=Gb.reshape(-1,3); N=Nn.reshape(-1,3); k=181; i=(np.arange(len(vb)-1)[:,None]*k+np.arange(k-1)).ravel(); T=np.concatenate([np.stack([i,i+1,i+k+1],-1),np.stack([i,i+k+1,i+k],-1)]); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]
M.add(V,N,T,np.stack([(TB*.145).ravel()*5.5,VB.ravel()*5.5+.4],-1),np.array(LINEN)*1.02,ao(V,N,lambda p:np.minimum(torso(p)+.002,gL(p)),(.008,.02,.05))*np.repeat(1-.35*np.exp(-((dv_-.0029)/.0006)**2),k),'linen',.18)

# ---------- 吊帶：車在胸片上，釘一顆扣子，往上過肩膀 ----------
from back import face_out,grid_tri
for s in(-1,1):
    P=np.array([(s*.0612,.2640,.125),(s*.0632,.285,.122),(s*.0668,.310,.118),(s*.0745,.345,.108),(s*.085,.400,.078),(s*.092,.440,.015),(s*.080,.385,-.075)],float); t=np.linspace(0,1,len(P)); q=np.linspace(0,1,48)**1.0; C=np.stack([interp(q,t,P[:,k]) for k in range(3)],-1); C,n=onto(C,lambda p:torso0(p)[0]-.004,.0034); b=(C[:,1]<TOP+.012)&(C[:,2]>.05); z=bibz(C[:,0],np.minimum(C[:,1],TOP))+.0030; w=np.clip((TOP+.012-C[:,1])/.018,0,1)*b; C[:,2]=np.where(b,np.maximum(C[:,2],z*w+C[:,2]*(1-w)),C[:,2])
    for _ in range(5): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4; n[1:-1]=(n[:-2]+2*n[1:-1]+n[2:])/4
    V,N,T,U=ribbon2(C,.0300,n,.0012); M.add(V,N,T,U,np.array(LINEN)*1.01,np.clip(ao(V,N,lambda p:torso(p),(.008,.02,.05))*DIM(V[:,1]),0,1),'linen',.18)
    j=int(np.argmin(np.abs(C[:,1]-.2790))); c=C[j]; nb=n[j]; e1=np.cross((0,1.,0),nb); e1/=np.linalg.norm(e1); e2=np.cross(nb,e1); rr=np.array((0,.0004,.0008,.0012,.0016,.0020,.0024,.0028,.0034,.0042,.0050,.0056,.0061,.0067,.0073,.0077,.0079,.0080)); hh=np.interp(rr,[0,.0050,.0058,.0066,.0073,.0078,.0080],[.0016,.0016,.0019,.0026,.0026,.0018,.0002]); th=np.linspace(0,2*np.pi,33); u,v=rr[:,None]*np.cos(th),rr[:,None]*np.sin(th); hd=np.minimum.reduce([np.hypot(u-a,v-b_) for a in(-.0014,.0014) for b_ in(-.0014,.0014)]); hole=1-np.clip((hd-.00055)/.0004,0,1); thr=(np.abs(np.abs(u)-.0014)<.0005)&(np.abs(v)<.0014)
    hh=hh[:,None]-.0008*hole*(~thr)+.0004*thr; V=(c+nb*.0012+u[...,None]*e1+v[...,None]*e2+hh[...,None]*nb).reshape(-1,3); dr=np.gradient(hh,rr,axis=0); N=(nb-(dr[...,None]*(np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2))).reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True); col=np.where(thr[...,None],np.array((.55,.48,.36)),np.array((.105,.058,.034))*(1+.35*np.sin(u*900+v*500))[...,None]*(1-.8*hole)[...,None]).reshape(-1,3); M.add(V,N,face_out(V,N,grid_tri(33,18)),V[:,:2]*4,col,np.full(len(V),DIM(c[1])),'skin',0.)
M.save('cookf')

