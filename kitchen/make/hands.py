"""煮湯的人的左手（放在檯面上）：python3 hands.py（輸出 cookhand.json 和它的貼圖）。袖子的做法，grip.py 也用這一份；皺褶、指甲、膚色在 flesh.py。"""
from flesh import *
KNIT=(.150,.170,.135); TILE=.085

# ---------- 袖子和前臂（跟背對那一版同一種做法） ----------
def tube(pts,rad,folds=None):
    pts=np.array(pts,float); seg=np.linalg.norm(np.diff(pts,axis=0),axis=1); acc=np.concatenate([[0],np.cumsum(seg)])
    def param(p):
        best=None
        for i in range(len(seg)):
            ab=pts[i+1]-pts[i]; t=np.clip(((p-pts[i])@ab)/(ab@ab),0,1); q=p-(pts[i]+t[...,None]*ab); d=np.linalg.norm(q,axis=-1); s=acc[i]+t*seg[i]
            if best is None: best=[d,s,q]
            else: m=d<best[0]; best=[np.where(m,d,best[0]),np.where(m,s,best[1]),np.where(m[...,None],q,best[2])]
        return best
    def along(p,s): a=(pts[1]-pts[0])/seg[0]; k=(p-pts[0])@a; return np.where(s<1e-6,k,s)
    param.along=along
    def f(p):
        d,s,q=param(p); r=interp(s,np.array(rad)[:,0],np.array(rad)[:,1]); e=d-r
        return e-folds(p,s,q) if folds else e
    return f,param,acc
def bez(P,n): P=[np.array(q,float) for q in P]; t=np.linspace(0,1,n)[:,None]; return (1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]
def sleeve(sh,el,wr,cut=.80):
    up=np.array(el)-np.array(sh); fo=np.array(wr)-np.array(el); a=np.array(el)-nz(up)*.055; b=np.array(el)+nz(fo)*.055
    bone=np.concatenate([np.linspace(sh,a,5)[:-1],bez([a,np.array(el),b],7)[:-1],np.linspace(b,wr,6)]); L=np.linalg.norm(np.diff(bone,axis=0),axis=1).sum(); cuff=L*cut; eL=np.linalg.norm(np.diff(bone[:8],axis=0),axis=1).sum()
    def folds(p,s,q):
        n=noise(p,14); w=.0030*n; k=np.exp(-((s-eL)/.040)**2); w=w+.0045*k*np.sin(s*170+n*1.4); c=np.exp(-((s-(cuff-.036))/.030)**2)*(1-sm(cuff-.032,cuff-.015,s)); return w+.0052*c*np.sin(s*265+n*1.8)
    f,param,_=tube(bone,[(0,.060),(.06,.056),(eL,.047),(cuff-.056,.0460),(cuff-.036,.0465),(cuff-.026,.0440),(cuff-.018,.0375),(cuff-.012,.0290),(L,.0290)],folds); param.end=L-cuff-.010; param.L=L       # end：袖口離手腕多遠
    return bone,(lambda p:(lambda d,s:smax(d,s-(cuff-.012),.004))(f(p),param(p)[1])),param

RIB=24
def band(M,W,Ew,side,skin,param,both,seed=0.):
    """羅紋袖口：一圈貼著手臂的針織，邊緣有厚度、往裡面翻，看得到袖口是空的"""
    t0=param.end; e1=nz(side-Ew*(side@Ew)); e2=np.cross(Ew,e1); th=np.linspace(0,2*np.pi,RIB*8+1); D=np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2; w=.0018
    pr=[(.0230,0,0),(.0150,0,0),(.0090,0,0),(.0050,0,0)]+[(w-w*np.sin(k),w-w*np.cos(k),(1-np.cos(k))/2) for k in np.linspace(0,np.pi,8)]+[(a,2*w+.0007*np.sin(np.pi*a/.034),1) for a in(.0040,.0070,.0110,.0155,.0205,.0260,.0320)]; a,b,o=np.array(pr).T      # a 往手肘多遠、b 高出手臂多少、o 0 裡面 1 外面
    q=np.linspace(-.003,.034,9); C=W+Ew*(t0+q[:,None]); R=np.full((9,len(th)),.060)                                                                         # 手臂在每個方向有多粗
    for _ in range(40): R=R-.9*skin(C[:,None]+D*R[...,None])
    k=np.exp(-(np.arange(-14,15)/6.)**2); k/=k.sum(); S=sum(np.roll(R[:,:-1],i-14,1)*k[i] for i in range(29)); S=np.maximum(S,R[:,:-1]-.0004); R=np.concatenate([S,S[:,:1]],1)
    tilt=.0018*np.cos(th-1.1+seed)+.0007*np.cos(3*th+seed); A_=a[:,None]+tilt*np.clip(1-a[:,None]/.020,0,1); r=np.stack([np.interp(A_[:,j],q,R[:,j]) for j in range(len(th))],1); rib=np.tanh(2.2*np.cos(RIB*th))/np.tanh(2.2); fade=(1-.75*sm(.008,.022,a))[:,None]                      # 羅紋往袖子裡慢慢變平
    r=r+.0013+.0017*(1-D[:,1])/2+b[:,None]+rib*(.0003+.0007*o[:,None])*fade; V=W+Ew*(t0+A_[...,None])+D*r[...,None]
    dt=np.empty_like(V); dt[:,1:-1]=V[:,2:]-V[:,:-2]; dt[:,0]=dt[:,-1]=V[:,1]-V[:,-2]; dp=np.gradient(V,axis=0); N=np.cross(dt,dp); N/=np.linalg.norm(N,axis=-1,keepdims=True); N=-N if (N[-3]*D).sum()<0 else N
    m,n=V.shape[:2]; i=(np.arange(m-1)[:,None]*n+np.arange(n-1)).ravel(); T=np.concatenate([np.stack([i,i+1,i+n+1],-1),np.stack([i,i+n+1,i+n],-1)]); V,N=V.reshape(-1,3),N.reshape(-1,3); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]
    uv=np.stack([np.broadcast_to(th/(2*np.pi)*3,(m,n)),np.broadcast_to(-(param.L-t0-a[:,None])/TILE,(m,n))],-1).reshape(-1,2); deep=np.repeat(np.where(o<.5,.30+.70*np.exp(-np.maximum(a-w,0)/.0035)*(.55+.45*o*2),1.),n); groove=1-.20*np.tile((1-rib)/2,m)*np.repeat(o*fade[:,0],n)      # 裡面暗、溝裡暗
    M.add(V,N,T,uv,KNIT,ao(V,N,both,(.004,.010,.022,.045))*deep*groove,'knit',.10)
def under(look,W,Ew,param):
    """手腕靠近袖口的地方暗下去（偏紅的影子），直接烘在皮膚的貼圖裡"""
    def f(p,n,tag): h,c,ro=look(p,n,tag); u=(p-W)@Ew-param.end; k=(.40*sm(-.0120,-.0020,u)+.60*sm(-.0046,.0008,u))[:,None]; return h,c*(1-k*(1-np.array((.38,.25,.19)))),ro
    return f

def knit(M,bone,g,param,both):
    lo=bone.min(0)-.08; hi=bone.max(0)+.08; V,N,T=surface(g,lo,hi,.0064); d,s,q=param(V); ax=np.gradient(bone,axis=0); ax/=np.linalg.norm(ax,axis=1,keepdims=True); m=ax.mean(0); e0=nz(np.cross(m,[0,0,1.])); e1=nz(np.cross(m,e0))
    pr=round(2*np.pi*.046/TILE); s=param.along(V,s); uv=np.stack([(np.arctan2(q@e1,q@e0)/(2*np.pi)+.5)*pr,-s/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,pr); A=ao(V,N,both); return V,N,T,uv,A

body=lambda p:np.minimum(np.minimum(ell(p,(0,.17,0),(.150,.30,.108)),cap(p,(-.128,.366,.018),(.128,.366,.018),.055,.055)),ell(p,(0,-.3,0),(.165,.42,.120)))                # 身體大概的樣子，只用來算陰影

# ==================== 左手：放在檯面上，手指自然張開 ====================
LS,LE=np.array((.150,.360,.018)),np.array((.238,.140,.060)); f=nz((-.20,0,.98)); r=nz(np.cross(f,(0,1,0)))      # f 指尖方向、r 大拇指那一側
if r[0]>0: r=-r
UPY=np.array((0,1.,0)); O=np.array((.186,0,.268)); lt=lambda R_,F,Y:O+r*R_+f*F+UPY*Y; FR=np.stack([r,f,UPY]); frame=lambda p:(p-O)@FR.T
LW=lt(-.004,-.086,.050)
FL=[]
for x,sp,ln,R,h in((.0285,7,(.0400,.0240,.0185),(.0102,.0087,.0077,.0068),(.0285,.0268,.0168,.0076)),(.0090,1,(.0440,.0275,.0195),(.0105,.0090,.0080,.0070),(.0305,.0288,.0178,.0078)),(-.0105,-4,(.0410,.0260,.0195),(.0100,.0085,.0076,.0066),(.0290,.0268,.0166,.0074)),(-.0285,-12,(.0320,.0190,.0170),(.0088,.0073,.0066,.0057),(.0250,.0224,.0142,.0065))):
    g_=np.radians(sp); w=f*np.cos(g_)+r*np.sin(g_); J=[lt(x,(-.004 if abs(x)>.02 else .002) if x>0 else (-.001 if x>-.02 else -.010),h[0])]
    for k in range(3): dy=h[k+1]-h[k]; J.append(J[-1]*np.array([1,0,1])+w*np.sqrt(ln[k]**2-dy**2)+np.array([0,h[k+1],0]))
    FL.append((J,R))
TL=[lt(.018,-.066,.034),lt(.0470,-.044,.0250),lt(.0640,-.0190,.0175),lt(.0710,.0030,.0100)]; TLR=(.0150,.0118,.0102,.0088)
DL=[Digit(J,R,UPY,nail=n,seed=3+i) for i,((J,R),n) in enumerate(zip(FL,((.0114,.0060),(.0120,.0063),(.0114,.0058),(.0096,.0049))))]+[Digit(TL,TLR,UPY+r*.55,thumb=True,nail=(.0138,.0077),seed=11)]
def handL(p):
    m=9*np.ones(p.shape[:-1]); q=frame(p)
    for (J,R),w in zip(FL,(.012,.004,-.005,-.013)): m=smin(m,cap(p,lt(w-.002,-.076,.044),J[0]-UPY*.0008,.0148,R[0]*.99),.010)                                # 掌骨
    m=smin(m,ell(q,(0,-.034,.0235),(.037,.038,.0135)),.014)
    m=smin(m,cap(p,TL[0]*.25+TL[1]*.75,FL[0][0][0]*.62+lt(.010,-.076,.040)*.38,.0085,.0105),.016)                                                              # 虎口
    for (J,R) in FL: m=smin(m,sph(p,J[0]+UPY*.0016-f*.001,R[0]*.96),.0050)                                                                                    # 指節
    for i in range(3): a,b=(np.array([np.interp(t,DL[j].st,DL[j].P[:,k]) for k in range(3)])-UPY*.0036 for j,t in((i,.36),(i+1,.36+(.05 if i==2 else 0)))); m=smin(m,cap(p,a,b,.0048,.0048),.0085)      # 指蹼
    for (J,R),w in zip(FL,(.007,.003,-.003,-.008)): a=lt(w-.002,-.080,.060); d=cap(p,a,J[0]+UPY*R[0]*1.05,0,0); m=m-.0011*np.exp(-(d/.0034)**2)*sm(-.092,-.060,q[...,1])*(1-sm(-.018,-.004,q[...,1]))        # 手背上的筋
    m=smin(m,DL[4].sdf(p),.0100); k=9*np.ones(p.shape[:-1])
    for D in DL[:4]: k=smin(k,D.sdf(p),.0018)
    return smax(smin(m,k,.0055),.0006-p[...,1],.0025)                                                                                                        # 貼著檯面的地方壓平
boneL,gL,parL=sleeve(LS,LE,LW); Ew=nz(boneL[-4]-LW); Es=nz(np.cross(np.cross(Ew,r),Ew)); Eb=nz(np.cross(Es,Ew)); Eb=Eb if Eb[1]>0 else -Eb
def foreL(p):
    s=(p-LW)@Ew; e=LW+Ew*.20; a=cap(p,e+Es*.002,LW+Es*.0082-Ew*.012,.0310,.0178); b=cap(p,e-Es*.002,LW-Es*.0082-Ew*.012,.0310,.0178); d=smin(a,b,.012)
    d=smin(d,sph(p,LW+Ew*.016-Es*.0200+Eb*.0098,.0070),.010)                                                                                                # 手腕外側的小骨頭
    for o in (-.004,.004): d=d-.0006*np.exp(-(cap(p,LW+Ew*.09+Es*o*1.5+Eb*.026,LW+Es*o+Eb*.0195,0,0)/.0030)**2)
    return smin(d,cap(p,LW,lt(-.003,-.074,.045),.0190,.0175),.012)
skinL=lambda p:smin(foreL(p),handL(p),.013)
VEINS=[([(.0185,-.006),(.0170,-.022),(.0105,-.040),(.0095,-.058),(.0135,-.078),(.0150,-.105),(.0100,-.150)],1.,.00135),([(-.0008,-.006),(-.0030,-.020),(.0020,-.032),(.0105,-.040)],.85,.00120),([(-.0195,-.010),(-.0165,-.028),(-.0150,-.046),(-.0175,-.066),(-.0140,-.090),(-.0060,-.120)],.95,.00130),([(-.0030,-.020),(-.0100,-.026),(-.0165,-.028)],.7,.00110),([(.0450,-.030),(.0340,-.046),(.0230,-.066),(.0150,-.085)],.6,.00120)]

if __name__=='__main__':
    hs=float(os.environ.get('H',.0026))                                                                                          # 網格的間距；更細的皺褶在貼圖裡
    A3=Model(); b=lambda p:np.minimum(gL(p),body(p)); V,N,T,uv,A=knit(A3,boneL,gL,parL,b); A3.add(V,N,T,uv,KNIT,A,'knit',.10); band(A3,LW,Ew,Es,skinL,parL,lambda p:np.minimum(b(p),skinL(p))); al=np.concatenate([np.array([q for J,_ in FL for q in J]+TL),boneL[-4:]]); both=lambda p:np.minimum(np.minimum(skinL(p),gL(p)),p[...,1])
    V,N,T=surface(skinL,al.min(0)-.036,al.max(0)+.036,hs,4); V,N,T=trim(V,N,T,lambda v:(gL(v)>-.010)&((v-LW)@Ew<.150))
    bake(A3,V,N,T,ao(V,N,both,(.003,.007,.015,.032)),under(skin_look(DL,frame,VEINS,[frame(J[0]) for J,_ in FL],wrist=-.086),LW,Ew,parL),'cookhand',int(os.environ.get('SIZE',1024))); A3.save('cookhand')
