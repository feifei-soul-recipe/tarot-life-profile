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
        n=noise(p,14); w=.0030*n; k=np.exp(-((s-eL)/.040)**2); w=w+.0045*k*np.sin(s*170+n*1.4); c=np.exp(-((s-(cuff-.030))/.032)**2); return w+.0052*c*np.sin(s*265+n*1.8)
    f,param,_=tube(bone,[(0,.060),(.06,.056),(eL,.047),(cuff-.05,.046),(cuff-.012,.044),(cuff,.037),(L,.037)],folds)
    return bone,(lambda p:(lambda d,s:smax(d,s-cuff,.006))(f(p),param(p)[1])),param

def knit(M,bone,g,param,both):
    lo=bone.min(0)-.08; hi=bone.max(0)+.08; V,N,T=surface(g,lo,hi,.0094); d,s,q=param(V); ax=np.gradient(bone,axis=0); ax/=np.linalg.norm(ax,axis=1,keepdims=True); m=ax.mean(0); e0=nz(np.cross(m,[0,0,1.])); e1=nz(np.cross(m,e0))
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
    A3=Model(); b=lambda p:np.minimum(gL(p),body(p)); V,N,T,uv,A=knit(A3,boneL,gL,parL,b); A3.add(V,N,T,uv,KNIT,A,'knit',.10); al=np.concatenate([np.array([q for J,_ in FL for q in J]+TL),boneL[-4:]]); both=lambda p:np.minimum(np.minimum(skinL(p),gL(p)),p[...,1])
    V,N,T=surface(skinL,al.min(0)-.036,al.max(0)+.036,hs,4); V,N,T=trim(V,N,T,lambda v:(gL(v)>-.010)&((v-LW)@Ew<.150))
    bake(A3,V,N,T,ao(V,N,both,(.003,.007,.015,.032)),skin_look(DL,frame,VEINS,[frame(J[0]) for J,_ in FL],wrist=-.086),'cookhand',int(os.environ.get('SIZE',1024))); A3.save('cookhand')
