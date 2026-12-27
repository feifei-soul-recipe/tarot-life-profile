"""煮湯的人的左手（放在檯面上）：python3 hands.py（輸出 cookhand.json）。袖子、指甲的做法，grip.py 也用這一份。"""
from sdf import *
KNIT=(.150,.170,.135); SKIN=np.array((.62,.40,.29)); NAIL=np.array((.74,.52,.43)); TILE=.085
nz=lambda v:np.array(v,float)/np.linalg.norm(v)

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

# ---------- 手指：四個關節，關節稍微鼓一點 ----------
def finger(p,J,R,k=.0025):
    d=9*np.ones(p.shape[:-1])
    for i in range(len(J)-1): d=np.minimum(d,cap(p,J[i],J[i+1],R[i],R[i+1])) if i==0 else smin(d,cap(p,J[i],J[i+1],R[i],R[i+1]),k)
    for i in range(1,len(J)-1): d=smin(d,sph(p,J[i],R[i]*1.03),.004)
    return d
def mesh(M,f,lo,hi,h,nails,joints,keep,both,tone=1.,iters=5):
    V,N,T=surface(f,lo,hi,h,iters); V,N,T=trim(V,N,T,keep); c=np.tile(SKIN,(len(V),1))
    red=np.zeros(len(V))
    for j,r in joints: red=np.maximum(red,np.exp(-(np.linalg.norm(V-np.array(j),axis=1)/r)**2))
    c=c*(1-red[:,None]*np.array([.01,.075,.085])); nail=np.zeros(len(V))
    for (o,ax,up,l,w) in nails:
        ax=nz(ax); up=nz(np.array(up)-ax*(np.array(up)@ax)); sd=np.cross(ax,up); q=V-np.array(o); a,b,g=q@ax,q@sd,q@up; e=np.sqrt((a/l)**4+(b/w)**4)**.5; nail=np.maximum(nail,np.where(g>0,np.clip((1.08-e)/.16,0,1),0)*(N@up>.25))
    A=ao(V,N,both,(.004,.009,.018,.035)); M.add(V,N,T,V[:,[0,1]]*4,c*tone,A,'skin',.55)
def knit(M,bone,g,param,both):
    lo=bone.min(0)-.08; hi=bone.max(0)+.08; V,N,T=surface(g,lo,hi,.0094); d,s,q=param(V); ax=np.gradient(bone,axis=0); ax/=np.linalg.norm(ax,axis=1,keepdims=True); m=ax.mean(0); e0=nz(np.cross(m,[0,0,1.])); e1=nz(np.cross(m,e0))
    pr=round(2*np.pi*.046/TILE); s=param.along(V,s); uv=np.stack([(np.arctan2(q@e1,q@e0)/(2*np.pi)+.5)*pr,-s/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,pr); A=ao(V,N,both); return V,N,T,uv,A

body=lambda p:np.minimum(np.minimum(ell(p,(0,.17,0),(.150,.30,.108)),cap(p,(-.128,.366,.018),(.128,.366,.018),.055,.055)),ell(p,(0,-.3,0),(.165,.42,.120)))                # 身體大概的樣子，只用來算陰影

# ==================== 左手：放在檯面上，手指自然張開 ====================
LS,LE=np.array((.150,.360,.018)),np.array((.238,.140,.060)); f=nz((-.20,0,.98)); r=nz(np.cross(f,(0,1,0)))      # f 指尖方向、r 大拇指那一側
if r[0]>0: r=-r
O=np.array((.186,0,.268)); lt=lambda R_,F,Y:O+r*R_+f*F+np.array([0,Y,0])
LW=lt(-.004,-.086,.050)
FL=[]
for x,sp,ln,R,h in((.0285,7,(.0400,.0240,.0185),(.0102,.0088,.0078,.0068),(.0285,.0265,.0165,.0078)),(.0090,1,(.0440,.0275,.0195),(.0105,.0090,.0080,.0070),(.0305,.0285,.0175,.0080)),(-.0105,-5,(.0410,.0260,.0195),(.0100,.0086,.0077,.0067),(.0290,.0265,.0165,.0077)),(-.0285,-13,(.0320,.0190,.0170),(.0088,.0074,.0067,.0058),(.0250,.0220,.0140,.0068))):
    g_=np.radians(sp); w=f*np.cos(g_)+r*np.sin(g_); J=[lt(x,(-.004 if abs(x)>.02 else .002) if x>0 else (-.001 if x>-.02 else -.010),h[0])]
    for k in range(3): dy=h[k+1]-h[k]; J.append(J[-1]*np.array([1,0,1])+w*np.sqrt(ln[k]**2-dy**2)+np.array([0,h[k+1],0]))
    FL.append((J,R))
TL=[lt(.018,-.066,.034),lt(.0470,-.044,.0250),lt(.0640,-.0190,.0175),lt(.0710,.0030,.0105)]; TLR=(.0150,.0120,.0104,.0086)
def handL(p):
    m=9*np.ones(p.shape[:-1])
    for (J,R),w in zip(FL,(.012,.004,-.005,-.013)): m=smin(m,cap(p,lt(w-.002,-.076,.044),J[0],.0150,R[0]*1.02),.011)
    Q=np.stack([r,f,np.array([0,1.,0])]); m=smin(m,ell((p-O)@Q.T,(0,-.034,.024),(.037,.038,.0135)),.014)
    for (J,R) in FL: a=lt(-.002,-.074,.054); m=m-.0009*np.exp(-(cap(p,a,J[0]+np.array([0,.010,0]),0,0)/.0045)**2)              # 手背上的筋
    q=9*np.ones(p.shape[:-1])
    for J,R in FL: q=smin(q,finger(p,J,R),.0016)
    m=smin(m,q,.0060); m=smin(m,finger(p,TL,TLR),.0100); return smax(m,.0006-p[...,1],.0025)                                    # 貼著檯面的地方壓平
boneL,gL,parL=sleeve(LS,LE,LW)
foreL,_,_=tube(np.concatenate([boneL[-5:],[lt(-.003,-.074,.045)]]),[(0,.033),(.05,.030),(.10,.0265),(.16,.0235),(.3,.0230)])
skinL=lambda p:smin(foreL(p),handL(p),.013)

def nailof(J,R,up,l=.0062,w=.0052): a=nz(np.array(J[-1])-np.array(J[-2])); return (np.array(J[-1])-a*.0012,a,up,l*R[-1]/.0068,w*R[-1]/.0068)
def nails(M,L,skin,both):
    for (o,a,up,l,w) in L:
        a=nz(a); up=nz(np.array(up)-a*(np.array(up)@a)); sd=np.cross(a,up); g=np.linspace(-1,1,9); A_,B_=np.meshgrid(g,g,indexing='ij'); k=np.sqrt(np.maximum(1-.5*B_**2,0)); k2=np.sqrt(np.maximum(1-.5*A_**2,0)); aa=A_*k; bb=B_*k2                       # 圓角的長方形
        P=np.array(o)+a*(aa*l-.0006)[...,None]+sd*(bb*w)[...,None]+up*.012
        for _ in range(30): P=P-up*np.clip(skin(P.reshape(-1,3)).reshape(9,9),-.004,.004)[...,None]
        rim=np.maximum(np.abs(A_),np.abs(B_)); P=P+up*(.00055*(1-rim**6)-.0006*rim**8)[...,None]; du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=np.cross(dv,du); N/=np.linalg.norm(N,axis=-1,keepdims=True); N=np.where((N@up)[...,None]<0,-N,N); i=np.arange(8*9).reshape(8,9)[:,:-1].ravel(); T=np.concatenate([np.stack([i,i+1,i+10],-1),np.stack([i,i+10,i+9],-1)])
        V=P.reshape(-1,3); N=N.reshape(-1,3); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]; tip=np.clip((A_.ravel()-.62)/.25,0,1)[:,None]; c=np.array((.70,.46,.37))*(1-tip)+np.array((.80,.66,.55))*tip; M.add(V,N,T,V[:,[0,1]]*4,c,np.clip(ao(V,N,both,(.006,.014))*1.05,0,1),'skin',.25)
if __name__=='__main__':
    hs=.0037                                                                                          # 網格的間距：面對門以後，這隻手看得很清楚
    A3=Model(); b=lambda p:np.minimum(gL(p),body(p)); V,N,T,uv,A=knit(A3,boneL,gL,parL,b); A3.add(V,N,T,uv,KNIT,A,'knit',.10); al=np.concatenate([np.array([q for J,_ in FL for q in J]+TL),boneL[-5:]]); both=lambda p:np.minimum(np.minimum(skinL(p),gL(p)),p[...,1]); nl=[nailof(J,R,(0,1,0)) for J,R in FL]+[nailof(TL,TLR,(0,1,0)+r*.55,.0074,.0062)]
    mesh(A3,skinL,al.min(0)-.045,al.max(0)+.045,hs,nl,[(J[1],.010) for J,_ in FL]+[(J[0],.012) for J,_ in FL]+[(J[3],.008) for J,_ in FL],lambda v:gL(v)>-.010,both); nails(A3,nl,skinL,both); A3.save('cookhand')
