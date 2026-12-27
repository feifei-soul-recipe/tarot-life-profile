"""面對門的上半身：毛衣、圍裙胸片、吊帶、腰帶。背面看不到，就不做。python3 front.py（輸出 cookf.json）"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sdf import *
src=open(os.path.join(HERE,'cook.py'),encoding='utf8').read()
# 毛衣的形狀、裙片、布帶的做法，直接沿用背對那一版
def grab(a,b): i=src.index(a); return src[i:src.index(b,i)]
exec(grab('KNIT=(','M=Model(); R0=None')); TILE=.085
exec(grab('def ring(','V,N,T=surface(collar')); exec(grab('def skirtP(','nu,nv=88,26')); exec(grab('def ribbon(','for i,s in enumerate((-1,1)): strap'))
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
arms=lambda p:np.minimum(gR(p),gL(p)); under=lambda p:np.minimum(torso(p),arms(p))
sheet(G,np.stack([xx*5.5,yy*5.5],-1),LINEN,lambda p:np.minimum(arms(p),torso(p)+.006))
def hem(path,nrm,wid,thick=.0011,lift=.0010): 
    path=np.array(path)+np.array(nrm)*lift; V,N,T,U=ribbon(path,wid,nrm,thick); M.add(V,N,T,U,np.array(LINEN)*.97,np.clip(ao(V,N,under,(.006,.014,.03))*DIM(V[:,1]),0,1),'linen',.18)
gn=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); gn/=np.linalg.norm(gn,axis=-1,keepdims=True); gn=np.where(gn[...,2:]<0,-gn,gn)
top=G[0]*.0+G[2]; hem(top,gn[2],.0150)                                                                # 上緣反摺的縫邊
for j in(1,nu-2): hem(G[1:-1,j],gn[1:-1,j],.0080)
# 口袋：胸片中間偏左的一個小口袋，插一枝寫單的鉛筆
def patch(x0,x1,y0,y1,off,n=15):
    X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y1,y0,n)); iu=np.clip((X/wide(Y)+1)/2*(nu-1),0,nu-1.001); iv=np.clip((TOP-Y)/(TOP-BOT)*(nv-1),0,nv-1.001); a,b=iu.astype(int),iv.astype(int); fu,fv=iu-a,iv-b; Z=G[b,a,2]*(1-fu)*(1-fv)+G[b,a+1,2]*fu*(1-fv)+G[b+1,a,2]*(1-fu)*fv+G[b+1,a+1,2]*fu*fv
    return np.stack([X,Y,Z+off],-1)
Pk=patch(.012,.066,.196,.262,.0022); e=np.linspace(-1,1,15); Pk[...,2]+=.0022*(1-e[None,:]**2)*(np.linspace(1,0,15)[:,None]**1.2); sheet(Pk,np.stack([Pk[...,0]*5.5+.31,Pk[...,1]*5.5+.13],-1),np.array(LINEN)*.985,lambda p:np.minimum(arms(p),torso(p)+.008))
hem(Pk[1],np.tile([0,0.,1],(15,1)),.0090,.0009,.0006)
for a,b in((Pk[:,0],0),(Pk[:,-1],0)): hem(a,np.tile([0,0.,1],(15,1)),.0020,.0008,-.0006)
hem(Pk[-1],np.tile([0,0.,1],(15,1)),.0020,.0008,-.0006)
pa,pb=np.array((.0535,.2560,0)),np.array((.0560,.2925,0)); zz_=lambda q:patch(q[0]-.001,q[0]+.001,q[1]-.001,q[1]+.001,0,3)[1,1,2]; pa[2]=zz_(pa)+.0012; pb[2]=zz_(pb)+.0036
pen=lambda p:cap(p,pa,pb,.0030,.0030); V,N,T=surface(pen,np.minimum(pa,pb)-.010,np.maximum(pa,pb)+.010,.0022); c=np.where((V[:,1]>.2865)[:,None],np.array([.60,.20,.16]),np.where((V[:,1]>.2815)[:,None],np.array([.62,.56,.40]),np.array([.10,.20,.16]))); M.add(V,N,T,V[:,:2]*4,c,np.clip(ao(V,N,lambda p:np.minimum(pen(p),torso(p)-.004),(.005,.012))*DIM(V[:,1]),0,1),'skin',.0)

# ---------- 毛衣 ----------
V,N,T=surface(torso,(-.26,-.18,-.19),(.26,.50,.20),.0105); per=round(2*np.pi*.135/TILE); th=np.arctan2(V[:,0],V[:,2]-.004)
bibd=lambda p:np.where((p[...,1]<TOP)&(p[...,1]>BOT)&(np.abs(p[...,0])<wide(p[...,1]))&(p[...,2]>0),torso0(p)[0]-.0045,9)            # 胸片壓著的地方，毛衣要暗一點
uv=np.stack([(th/(2*np.pi)+.5)*per,V[:,1]/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,per); V,N,T,uv=(lambda k:(lambda t,u_inv:(V[u_inv[0]],N[u_inv[0]],u_inv[1].reshape(-1,3),uv[u_inv[0]]))(None,np.unique(T[k[T].any(1)],return_inverse=True)))((V[:,1]>-.02)&(V[:,2]>-.105))
M.add(V,N,T,uv,KNIT,np.clip(ao(V,N,lambda p:np.minimum(body(p),bibd(p)))*DIM(V[:,1]),0,1),'knit',.10)
V,N,T=surface(collar,(-.09,.40,-.07),(.09,.48,.10),.0060); th=np.arctan2(V[:,0],V[:,2]-.0165); uv=np.stack([(th/(2*np.pi)+.5)*4,V[:,1]/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,4); M.add(V,N,T,uv,KNIT,np.clip(ao(V,N,lambda p:np.minimum(collar(p),torso(p)),(.006,.015,.03))*DIM(V[:,1]),0,1),'knit',.10)

# ---------- 裙片（檯面以上看得到的那一截）、腰帶、吊帶 ----------
nu2,nv2=88,14; U_,W_=np.meshgrid(np.linspace(0,1,nu2),np.linspace(0,1,nv2)); y2=WAIST+.012-(W_**1.05)*.26; TH=.55+(2*np.pi-1.1)*U_; G2=skirtP(TH,y2); du=np.gradient(G2,axis=1); dv=np.gradient(G2,axis=0); Nn=np.cross(dv,du); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)
if (Nn[...,0]*np.sin(TH)-Nn[...,2]*np.cos(TH)).mean()<0: Nn=-Nn
V=G2.reshape(-1,3); N=Nn.reshape(-1,3); i=np.arange((nv2-1)*nu2).reshape(nv2-1,nu2)[:,:-1].ravel(); T=np.concatenate([np.stack([i,i+1,i+nu2+1],-1),np.stack([i,i+nu2+1,i+nu2],-1)]); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]
M.add(V,N,T,np.stack([TH.ravel()*.95,V[:,1]*5.5],-1),LINEN,ao(V,N,lambda p:np.minimum(torso(p)+.004,gL(p)),(.02,.05,.09)),'linen',.18)
def strapF(pts,wid,off,seg,sm=2,start=None):
    P=np.array(pts,float); t=np.linspace(0,1,len(P)); q=np.linspace(0,1,seg); C=np.stack([interp(q,t,P[:,k]) for k in range(3)],-1); C,n=onto(C,lambda p:torso0(p)[0]-.004,off)
    for _ in range(sm*3): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4; n[1:-1]=(n[:-2]+2*n[1:-1]+n[2:])/4
    V,N,T,U=ribbon(C,wid,n); M.add(V,N,T,U,LINEN,np.clip(ao(V,N,lambda p:torso(p),(.008,.02,.05))*DIM(V[:,1]),0,1),'linen',.18)
for s in(-1,1): strapF([(s*.0635,.276,.125),(s*.0670,.305,.120),(s*.0745,.345,.108),(s*.085,.400,.078),(s*.092,.440,.015),(s*.080,.385,-.075)],.0300,.0032,34)                # 塞在胸片後面，往上過肩膀
W0=np.linspace(0,2*np.pi,96); strapF([(np.sin(t)*.145,WAIST-.004+.0035*np.cos(t),-np.cos(t)*.11+.004) for t in W0],.0300,.0098,110,1)                                 # 接縫在背後
M.save('cookf')

