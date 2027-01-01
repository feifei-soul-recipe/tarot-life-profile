"""掌廚人的衣服：把毛衣、圍裙的紙樣（平的布）穿到身上，手臂從平舉放下來、彎起來，袖子往上推，腰帶束緊，布自己垂、自己皺。
python3 wear.py（先用 sdf.py 的身體，算完存成 wear.npz，dress.py 再做成模型）"""
import sys, os, time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sdf import *
import drape as D
OUT_=os.environ.get('WEAR') or '/tmp/wear/'; os.makedirs(OUT_,exist_ok=True)
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
src=open(os.path.join(HERE,'cook.py'),encoding='utf8').read(); i=src.index('KNIT=('); exec(src[i:src.index('M=Model(); R0=None',i)])                          # torso0：身體的形狀

# ==================== 身體和手臂（布碰得到的東西） ====================
SLIM=.012                                                                                              # torso0 是穿著毛衣的外形，裡面的人瘦一點
def bodyf(p): return torso0(p)[0]+SLIM
MOD=os.environ.get('MODELS') or os.path.join(HERE,'../assets/m/')
def chin():
    """低著頭的時候（和點頭的時候）下巴、口罩、脖子在哪裡：領子要讓開"""
    from scipy.spatial import cKDTree
    Q,K=[],[]
    for nod in(0,1):
        for g in [g for g in D.bowed(MOD+'cookfhead.json',nod) if g['tex'] in('skin','mask')]:
            t=g['T']; w=np.array([(a,b,1-a-b) for a in np.linspace(0,1,6) for b in np.linspace(0,1-a,6)]); Q.append(np.einsum('kj,ijl->ikl',w,g['V'][t]).reshape(-1,3)); K.append(np.einsum('kj,ijl->ikl',w,g['N'][t]).reshape(-1,3))
    Ts=[(cKDTree(q),q,k) for q,k in zip(Q,K)]
    def f(p):
        out=np.full(len(p),.05); m=(p[:,1]>.415)&(np.abs(p[:,0])<.10)&(p[:,2]>.035)
        for t,q,k in Ts: d,i=t.query(p[m]); s=((p[m]-q[i])*k[i]).sum(1); out[m]=np.minimum(out[m],np.where(s<0,-d,d))
        return out
    return f
def body():
    f=OUT_+'body.npy'; lo,hi,h=(-.24,-.20,-.17),(.24,.50,.19),.004
    if os.path.exists(f):
        d=np.load(f); n=np.ceil((np.array(hi)-np.array(lo))/h).astype(int)+1; g=D.Grid((D.f_*3)(*lo),h,(D.i_*3)(*[int(k) for k in n]),d.ctypes.data); g.keep=d; return g
    c=chin(); g=D.grid(lambda p:np.minimum(bodyf(p),c(p)),lo,hi,h); np.save(f,g.keep); return g
UPV=np.array((0,1.,0)); f_=nz((-.20,0,.98)); r_=nz(np.cross(f_,(0,1,0))); r_=-r_ if r_[0]>0 else r_
ARM={-1:dict(S=np.array((-.150,.360,.018)),E=np.array((-.2733,.1949,.1956)),W=np.array((-.2711,.2591,.4331)),ring=(.1505,.0375),R=(.049,.045,.0385,.0360,.0300),start=.120),
      1:dict(S=np.array((.150,.360,.018)),E=np.array((.238,.140,.060)),W=np.array((.186,0,.268))+r_*-.004+f_*-.086+UPV*.050,ring=(.0965,.0352),R=(.049,.045,.0385,.0345,.0285),start=.010)}      # ring：袖口離手腕多遠、多粗；R：肩、上臂、手肘、前臂、手腕的粗細
def rot(a,b):
    """把方向 a 轉到 b 的最小旋轉"""
    a,b=nz(a),nz(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return np.diag([-1.,1,-1])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def slerp(a,b,t): a,b=nz(a),nz(b); w=np.arccos(np.clip(a@b,-1,1)); return nz(a*np.sin((1-t)*w)+b*np.sin(t*w)) if w>1e-6 else b
TURNED=(1,-1)                                         # 哪一邊的袖口跟著上臂、前臂一節一節轉（不會多扭一圈）
class Arm:
    def __init__(s,side): s.__dict__.update(ARM[side]); s.side=side; s.U=np.linalg.norm(s.E-s.S); s.F=np.linalg.norm(s.W-s.E); s.T=nz((side*1.,-.10,.04))
    def pose(s,ku,kf):
        u=slerp(s.T,s.E-s.S,ku); f=slerp(s.T,s.W-s.E,kf); e=s.S+u*s.U; w=e+f*s.F; a=e-u*.055; b=e+f*.055; m=(a+2*e+b)/4; P=[s.S-u*.0,a,m,b,w]; R=s.R
        s.now=(u,f,e,w); return np.array([np.concatenate([P[k],P[k+1],[R[k],R[k+1]]]) for k in range(4)])
    def ring_at(s,t,r,phi):
        u,f,e,w=s.now; Q=rot(u,f)@rot(s.T,u) if s.side in TURNED else rot(s.T,f); up=Q@nz(UPV-s.T*(UPV@s.T)); fr=Q@nz(np.cross(s.T,UPV)*-s.side*-1 if False else np.array((0,0,1.))-s.T*s.T[2]); fr=nz(fr-up*(fr@up)); t,r=np.broadcast_to(t,phi.shape)[:,None],np.broadcast_to(r,phi.shape)[:,None]; return w-f*t+r*(np.sin(phi)[:,None]*up+np.cos(phi)[:,None]*fr)

# ==================== 毛衣的紙樣：前片、後片、兩隻袖子，都是平的 ====================
H=float(os.environ.get('H',.0050))                                                                       # 點和點的距離
WB,HA,LEN,XN=.236,.186,.510,.082                                                                          # 半身寬、袖襱深、衣長、領口的半寬
LS={-1:.330,1:.296}; HC=.122                                                                            # 袖長、袖口的半寬
Y0=.442                                                                                                # 肩線在多高的地方開始
THK=.0050; RHO=.42                                                                                      # 布厚、每平方公尺幾公斤
TAPER=.17                                                                                                # 腰身收多少
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
class Panel:
    """一片格子：X、Y 是紙樣上的位置（公尺）"""
    def __init__(s,X,Y): s.X,s.Y=X,Y; s.nr,s.nc=X.shape; s.id=None
def sweater():
    na=int(round(HA/H)); nr=int(round(LEN/H)); nc=int(round(2*WB/H)); nc+=nc%2; x=np.linspace(-WB,WB,nc+1)
    def shoulder(x): return -.022*np.clip((np.abs(x)-XN)/(WB-XN),0,1)
    global XN; XN=x[np.argmin(np.abs(x-XN))]; P={}                                                                  # 領口的邊剛好落在格子上，才不會有洞
    for name,drop in(('front',.058),('back',.016)):
        top=np.where(np.abs(x)<XN,-drop*np.sqrt(np.clip(1-(x/XN)**2,0,1))**.9,shoulder(x)); v=np.concatenate([np.linspace(0,1,na+1)*(HA/(LEN)),np.linspace(HA/LEN,1,nr-na+1)[1:]]); Y=top[None]*(1-v[:,None])**1.5*1.+(-LEN*v[:,None]); P[name]=Panel(np.broadcast_to(x,Y.shape)*(1-TAPER*ss((-Y-.21)/.12)),Y)
    for sd in(-1,1):
        ns=int(round(LS[sd]/H)); S=np.linspace(0,LS[sd],ns+1); half=HA+(HC-HA)*(S/LS[sd])**.80; t=np.linspace(0,1,na+1)
        for name,q in(('front',1),('back',-1)): P[(sd,name)]=Panel(np.broadcast_to(S,(na+1,ns+1)).copy(),t[:,None]*half[None]*q)                                     # X：離袖襱多遠；Y：離袖子上緣多遠（前正後負）
    # 縫起來：同一條縫線上的點是同一顆
    n=0; par=[]
    for p in P.values(): p.id=np.arange(n,n+p.X.size).reshape(p.X.shape); n+=p.X.size
    par=np.arange(n)
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    def sew(a,b):
        for i,j in zip(np.ravel(a),np.ravel(b)): i,j=find(i),find(j); par[max(i,j)]=min(i,j)
    A,B=P['front'],P['back']; sh=np.abs(x)>=XN-1e-6; sew(A.id[0][sh],B.id[0][sh]); sew(A.id[na:,0],B.id[na:,0]); sew(A.id[na:,-1],B.id[na:,-1])
    for sd,c in((-1,0),(1,-1)):
        a,b=P[(sd,'front')],P[(sd,'back')]; sew(a.id[0],b.id[0]); sew(a.id[-1],b.id[-1]); sew(a.id[:,0],A.id[:na+1,c]); sew(b.id[:,0],B.id[:na+1,c])
    root=np.array([find(i) for i in range(n)]); u,inv=np.unique(root,return_inverse=True)
    for p in P.values(): p.id=inv[p.id]
    # 一開始的樣子：像枕頭一樣鼓著，手臂平舉
    pos=np.zeros((len(u),3)); cnt=np.zeros(len(u)); area=np.zeros(len(u)); z0=.018
    for name,p in P.items():
        if isinstance(name,str):
            q=1 if name=='front' else -1; dx=WB-np.abs(p.X)+.02; top=shoulder(p.X); dy=np.where(np.abs(p.X)<XN,.02+(-p.Y),top-p.Y); near=np.where(-p.Y<HA+.0,np.minimum(dy,9),np.minimum(dx-.02,9)); e=np.clip(near/.055,0,1); Z=np.sqrt(np.clip(1-(1-e)**2,0,1)); arm=np.clip((np.abs(p.X)-.14)/.08,0,1)*np.clip((.13+p.Y)/.05,0,1); dep=(.128 if q>0 else .112)*(1-arm)+.066*arm; xyz=np.stack([p.X,Y0+p.Y,z0+q*Z*dep],-1)
        else:
            sd=name[0]; q=1 if name[1]=='front' else -1; half=np.abs(p.Y[-1])[None]; th=np.pi*np.abs(p.Y)/half; r=half/np.pi; T_=nz((sd*1.,-.10,.04)); S_=ARM[sd]['S']; l_=(WB-.150+p.X)/abs(T_[0]); w=ss(p.X/.09)                                       # 一開始就把手臂整圈包在裡面，布才不會卡進手臂
            cy=(Y0-.022-HA/2-.008)*(1-w)+(S_[1]+T_[1]*l_)*w; cz=z0*(1-w)+(S_[2]+T_[2]*l_)*w; xyz=np.stack([sd*(WB+p.X),cy+np.cos(th)*(HA/2*(1-w)+r*1.04*w),cz+q*np.sin(th)*(.046*(1-w)+r*1.04*w)],-1)
        np.add.at(pos,p.id.ravel(),xyz.reshape(-1,3)); np.add.at(cnt,p.id.ravel(),1); np.add.at(area,p.id.ravel(),H*H)
    pos/=cnt[:,None]; return P,pos,np.maximum(area,1e-9),dict(na=na,nr=nr,nc=nc)

KS,KSH,KB=70.,12.,2.2e-5                                                                                 # 織物拉開、斜拉的硬度（牛頓/公尺），彎起來的硬度
def knit_springs(cl,o,P,kb=KB):
    """布的彈性：直的、橫的、斜的，還有彎。長度照紙樣"""
    for name,p in P.items():
        X,Y,I=p.X,p.Y,p.id+o; d=lambda a,b:np.hypot(X[a]-X[b],Y[a]-Y[b]).ravel(); s=np.s_
        for a,b,k in((s[:,1:],s[:,:-1],KS),(s[1:],s[:-1],KS),(s[1:,1:],s[:-1,:-1],KSH),(s[1:,:-1],s[:-1,1:],KSH)):
            i,j=I[a].ravel(),I[b].ravel(); l=d(a,b); m=i!=j; cl.spring(i[m],j[m],l[m],1/k,1/(k*.55))
        for a,b,c in((s[:,:-2],s[:,1:-1],s[:,2:]),(s[:-2],s[1:-1],s[2:])):
            i,j,k=I[a].ravel(),I[b].ravel(),I[c].ravel(); m=(i!=j)&(j!=k)&(i!=k); cl.bend(i[m],j[m],k[m],H*H/kb)
    def over(a,b,c): a,b,c=np.ravel(a)+o,np.ravel(b)+o,np.ravel(c)+o; m=(a!=b)&(b!=c)&(a!=c); cl.bend(a[m],b[m],c[m],H*H/(kb*.8))                                    # 跨過縫線的彎
    A,B=P['front'],P['back']
    for sd,c,c1 in((-1,0,1),(1,-1,-2)):
        a,b=P[(sd,'front')],P[(sd,'back')]; na=a.nr-1; over(A.id[:na+1,c1],a.id[:,0],a.id[:,1]); over(B.id[:na+1,c1],b.id[:,0],b.id[:,1]); over(a.id[1],a.id[0],b.id[1])

ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
FLIP=lambda k:(k=='back') or k in((1,'back'),(-1,'front'))                                                # 哪幾片的正面朝裡，出模型的時候要翻過來
ALL=1|2|4|8|16|32|64|128|256                                                                             # 碰得到的東西：身體、兩隻手臂各四節

def arms_at(arms,ku,kf): return np.concatenate([arms[sd].pose(ku,kf) for sd in(-1,1)])
CUFF={-1:2,1:6}                                                                                                   # 袖口最後幾排跟著前臂走
def cuffs(P,na):
    pins={}
    for sd in(-1,1):
        a,b=P[(sd,'front')],P[(sd,'back')]; k=np.arange(na+1)/na; ph=np.concatenate([np.pi/2-np.pi*k,np.pi/2+np.pi*k[1:-1]]); m=CUFF[sd]; q=np.arange(m)
        pins[sd]=(np.concatenate([np.concatenate([a.id[:,-1-i],b.id[1:-1,-1-i]]) for i in q]),np.tile(ph,m),np.repeat(q*H*.80,len(ph)),np.repeat(.0009*q**1.4,len(ph)))
    return pins
def ringed(arm,pin,t): a=ARM[arm.side]; return arm.ring_at(t+pin[2],a['ring'][1]+pin[3],pin[1])
def report(cl,f,t0): l=np.linalg.norm(cl.x[cl.ci]-cl.x[cl.cj],axis=1); print(f,'格',round(time.time()-t0,1),'秒  拉長',np.percentile(l/cl.cl,[1,50,99]).round(3),'速度',np.percentile(np.linalg.norm(cl.v,axis=1),[50,99]).round(4),flush=True)
def pack(P): return {('p_'+(k if isinstance(k,str) else f'{k[0]}_{k[1]}')):np.stack([v.id if not FLIP(k) else -v.id-1,v.X,v.Y]) for k,v in P.items()}      # 編號是負的：這一片要翻面

# ==================== 高領：一條羅紋的筒子，往外摺一次 ====================
CR,CH1,CH2=.0590,.052,.044                                                                               # 領子鬆鬆地離脖子多遠、裡面那層多高、摺下來多長
def collar_panel(ring,x):
    """接在領圍上的筒子。ring：領圍的點（從前面中間開始繞一圈）"""
    n=len(ring); h=H; r1,r2=int(round(CH1/h)),int(round(CH2/h)); s=np.arange(r1+r2+1)*h; X=np.broadcast_to(np.arange(n+1)/n*(2*np.pi*CR*1.02),(len(s),n+1)).copy(); Y=np.broadcast_to(-s[:,None],X.shape).copy(); return Panel(X,Y),r1

def dress_sweater(frames=300,save='sweater',log=True):
    G=body(); P,pos,area,inf=sweater(); cl=D.Cloth(); off=THK/2+.0008; o=cl.points(pos,RHO*area,THK,off,ALL,0); knit_springs(cl,o,P)
    na=inf['na']; A,B=P['front'],P['back']; xs=np.abs(A.X[0])<=XN+1e-6; f,b=A.id[0][xs],B.id[0][xs]; fx,bx=(np.stack([p.X[0][xs],p.Y[0][xs]],-1) for p in(A,B)); mid=len(f)//2
    ring=np.concatenate([f[mid:],b[::-1][1:-1],f[:mid]]); q=np.concatenate([fx[mid:],bx[::-1][1:-1],fx[:mid]]); l=np.linalg.norm(q-np.roll(q,-1,0),axis=1); cl.spring(ring,np.roll(ring,-1),l*.86,1/900.)          # 領圍：從前面中間往左手邊繞
    C,r1=collar_panel(ring,None); nr,nc=C.X.shape; C.id=np.zeros((nr,nc),int); C.id[0,:-1]=ring; C.id[1:,:-1]=np.arange((nr-1)*(nc-1)).reshape(nr-1,nc-1)+cl.n; C.id[:,-1]=C.id[:,0]
    th=np.arange(nc-1)/(nc-1)*2*np.pi; s=np.arange(1,nr)*H; up=np.where(s<=r1*H,s,2*r1*H-s)*.80; rad=np.where(s<=r1*H,CR+.004,CR+.004+.010); xyz=np.stack([np.sin(th)[None]*rad[:,None],Y0+.004+up[:,None]-.030*np.cos(th)[None]*np.clip(1-up[:,None]/.05,0,1),.014+np.cos(th)[None]*rad[:,None]],-1); cl.points(xyz,RHO*1.1*H*H,THK*.9,off,1,1)
    P['collar']=C; I=C.id; d=2*np.pi*CR*1.02/(nc-1)
    for a,b_,k,L_ in((I[1:,1:],I[1:,:-1],KS*1.6,d),(I[1:],I[:-1],KS*2,H),(I[1:,1:],I[:-1,:-1],KSH,np.hypot(d,H)),(I[1:,:-1],I[:-1,1:],KSH,np.hypot(d,H))): cl.spring(a,b_,L_,1/k,1/(k*.6))
    cl.bend(I[:-2,:-1],I[1:-1,:-1],I[2:,:-1],H*H/(KB*2.4)); cl.bend(I[1:,:-1],I[1:,1:],np.concatenate([I[1:,2:],I[1:,1:2]],1),H*H/(KB*.7)); cl.bend(B.id[2][xs],B.id[1][xs],b,H*H/KB)
    arms={sd:Arm(sd) for sd in(-1,1)}; pins=cuffs(P,na); cl.ready()
    for sd in(-1,1): cl.w[pins[sd][0]]=0
    t0=time.time()
    def state(f):
        c=arms_at(arms,ss((f-20)/75.),ss((f-55)/75.))
        for sd in(-1,1): a=ARM[sd]; t=a['start']+(a['ring'][0]-a['start'])*ss((f-70)/85.)+.0035*np.sin(f*.21)*ss((f-150)/20)*(1-ss((f-205)/30)); cl.x[pins[sd][0]]=ringed(arms[sd],pins[sd],t)
        return c
    c0=state(0)
    for f in range(1,frames+1):
        c1=state(f); late=f>frames-50
        if 110<f<250: cl.v+=D.F(gust(cl.x,f,.03)*(cl.w>0)[:,None])
        cl.step(G,c0,c1,damp=6. if late else 1.6,mu=.35,mus=.40,sub=28); c0=c1
        if log and f%60==0: report(cl,f,t0)
    np.savez(OUT_+save+'.npz',x=cl.x,v=cl.v,ring=ring,**pack(P)); return cl,P,inf,G,arms,pins,c0

# ==================== 圍裙的紙樣 ====================
CW,BH=.745,.0300                                                                                         # 腰頭一圈多長、多高
BIBH,BT,BB=.204,.0800,.1480                                                                              # 胸片多高、上緣和下緣的半寬
SK,GATHER=.185,1.42                                                                                     # 裙片做多長（檯面以下看不到）、抓了幾倍的細褶
EASE=.09; HL=.0045; THL,RHOL=.0040,.30; KSL,KSHL,KBL=900.,70.,2.6e-5                                                # 棉麻布：拉不太開、比較挺
def apron():
    nc=int(round(CW/HL)); nc+=nc%2; J=int(round(BB/HL)); d=CW/nc; nb=int(round(BH/HL)); ns=int(round(SK/(HL*1.1))); nv=int(round(BIBH/HL)); P={}
    j=np.arange(nc+1); P['band']=Panel(np.broadcast_to((j-nc//2)*d,(nb+1,nc+1)).copy(),np.broadcast_to(-np.linspace(0,BH,nb+1)[:,None],(nb+1,nc+1)).copy()); P['band'].id=np.arange((nb+1)*nc).reshape(nb+1,nc)[:,j%nc]; n=(nb+1)*nc
    P['skirt']=Panel(np.broadcast_to((j-nc//2)*d*GATHER,(ns+1,nc+1)).copy(),np.broadcast_to(-BH-np.linspace(0,SK,ns+1)[:,None],(ns+1,nc+1)).copy()); I=np.arange(ns*nc).reshape(ns,nc)[:,j%nc]+n; P['skirt'].id=np.concatenate([P['band'].id[-1:],I]); n+=ns*nc
    k=np.arange(-J,J+1); t=np.linspace(1,0,nv+1); half=BT+(BB-BT)*(1-t)**1.7; P['bib']=Panel(k[None]/J*(half*(1+EASE*(1-t)**2))[:,None],np.broadcast_to((t*BIBH)[:,None],(nv+1,2*J+1)).copy()); I=np.arange(nv*(2*J+1)).reshape(nv,-1)+n; P['bib'].id=np.concatenate([I,P['band'].id[:1,nc//2+k]]); n+=nv*(2*J+1)
    return P,n,dict(nc=nc,J=J,nb=nb,ns=ns,nv=nv,d=d)
SW,SL,SN=.0300,.386,7                                                                                    # 吊帶：寬、長、橫的幾顆點
def outline(x,lo,hi,n=360,pad=.010):
    """毛衣在某一段高度，每個方向最遠到哪裡（從身體中間量）"""
    m=(x[:,1]>lo)&(x[:,1]<hi)&(np.hypot(x[:,0],x[:,2]-.006)<.24); q=x[m]; q=q[np.abs(q[:,0])<.215]; a=np.arctan2(q[:,0],q[:,2]-.006); r=np.hypot(q[:,0],q[:,2]-.006); R=np.full(n,.12); k=((a/(2*np.pi)+.5)*n).astype(int)%n; np.maximum.at(R,k,r)
    for _ in range(6): R=np.maximum(R,np.maximum(np.roll(R,3),np.roll(R,-3))*.985)
    w=np.exp(-(np.arange(-12,13)/5.)**2); w/=w.sum(); R=sum(np.roll(R,i-12)*w[i] for i in range(25))+pad; return lambda t:np.interp((np.asarray(t)/(2*np.pi)+.5)%1*n,np.arange(n+1),np.concatenate([R,R[:1]]))
def front_z(x,pad=.007,h=.008):
    """毛衣正面有多凸：一張高度圖"""
    m=x[:,2]>-.02; q=x[m]; g=np.full((60,72),-.05); i=((q[:,0]+.24)/h).astype(int); j=((q[:,1]+.06)/h).astype(int); k=(i>=0)&(i<60)&(j>=0)&(j<72); np.maximum.at(g,(i[k],j[k]),q[k,2])
    for _ in range(3): g=np.maximum(g,np.maximum(np.maximum(np.roll(g,1,0),np.roll(g,-1,0)),np.maximum(np.roll(g,1,1),np.roll(g,-1,1)))-.002)
    for _ in range(4): g=(g*4+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))/8
    def f(X,Y): u=np.clip((np.asarray(X)+.24)/h-.5,0,58.9); v=np.clip((np.asarray(Y)+.06)/h-.5,0,70.9); a,b=u.astype(int),v.astype(int); s,t=u-a,v-b; return g[a,b]*(1-s)*(1-t)+g[a+1,b]*s*(1-t)+g[a,b+1]*(1-s)*t+g[a+1,b+1]*s*t+pad
    return f

def gust(x,f,k=.020):
    """布被人動來動去的樣子：每個地方推的方向都不一樣，慢慢變"""
    t=f*.045; return k*np.stack([noise(x+np.array((3.1,t*.05,0)),24),.5*noise(x+np.array((7.7,0,t*.05)),24),noise(x+np.array((t*.05,5.3,0)),24)],-1)
def over_shoulder(x,sd,zf,pad=.011):
    """吊帶一開始的路線：從胸片的角往上，貼著毛衣的外面繞過肩膀，到背後"""
    yc,zc=.27,.004; ph=np.linspace(-.02,np.pi*1.02,220); xp=sd*interp(ph,[-.02,.35,.9,1.35,1.8,2.5,3.2],[.0600,.0660,.0800,.0890,.0880,.0780,.0660]); q=x[(x[:,1]>.20)&(np.abs(x[:,0])<.14)]; an=np.arctan2(q[:,1]-yc,q[:,2]-zc); an=np.where(an<-1.6,an+2*np.pi,an); r=np.hypot(q[:,1]-yc,q[:,2]-zc); R=np.array([r[(np.abs(an-p)<.045)&(np.abs(q[:,0]-xx)<.024)].max(initial=.06) for p,xx in zip(ph,xp)])
    P=np.stack([np.cos(ph)*R,np.sin(ph)*R],-1)                                                               # 拉緊的帶子不會陷進凹的地方：取凸的外形
    for _ in range(400): m=(P[:-2]+P[2:])/2; k=np.linalg.norm(m,axis=1)>np.linalg.norm(P[1:-1],axis=1); P[1:-1][k]=m[k]
    P*=(1+pad/np.linalg.norm(P,axis=1))[:,None]; c=np.stack([xp,yc+P[:,1],zc+P[:,0]],-1); f=c[:,2]>.05; c[f,2]=np.maximum(c[f,2],zf(c[f,0],c[f,1])+.006+.005*np.clip((.31-c[f,1])/.02,0,1)); return c
def dress_apron(z,frames=340,save='worn'):
    """毛衣已經穿好了；套上圍裙、拉緊吊帶、束腰帶"""
    G=body(); P,pos,area,inf=sweater(); na=inf['na']; xs=np.abs(P['front'].X[0])<=XN+1e-6; C,r1=collar_panel(z['ring'],None); q=z['p_collar']; C.id=q[0].astype(int); P['collar']=C; x0=z['x'].astype(float); cl=D.Cloth(); off=THK/2+.0008; ns_=len(pos); yp=np.full(ns_,-9.); [np.maximum.at(yp,P[k].id.ravel(),P[k].Y.ravel()) for k in('front','back')]; tk=THK-.0018*ss((-yp-.27)/.03)*(yp>-8); cl.points(x0[:ns_],RHO*area,tk,off,ALL,0); knit_springs(cl,0,{k:v for k,v in P.items() if k!='collar'}); cl.points(x0[ns_:],RHO*1.1*H*H,THK*.9,off,1,1); I=C.id; nr,nc=I.shape; d=2*np.pi*CR*1.02/(nc-1)
    ring=z['ring']; A,B=P['front'],P['back']; f,b=A.id[0][xs],B.id[0][xs]; fx,bx=(np.stack([p.X[0][xs],p.Y[0][xs]],-1) for p in(A,B)); mid=len(f)//2; q=np.concatenate([fx[mid:],bx[::-1][1:-1],fx[:mid]]); l=np.linalg.norm(q-np.roll(q,-1,0),axis=1); cl.spring(ring,np.roll(ring,-1),l*.86,1/900.)
    for a,b_,k,L_ in((I[1:,1:],I[1:,:-1],KS*1.6,d),(I[1:],I[:-1],KS*2,H),(I[1:,1:],I[:-1,:-1],KSH,np.hypot(d,H)),(I[1:,:-1],I[:-1,1:],KSH,np.hypot(d,H))): cl.spring(a,b_,L_,1/k,1/(k*.6))
    cl.bend(I[:-2,:-1],I[1:-1,:-1],I[2:,:-1],H*H/(KB*2.4)); cl.bend(I[1:,:-1],I[1:,1:],np.concatenate([I[1:,2:],I[1:,1:2]],1),H*H/(KB*.7))
    # ---- 圍裙一開始的位置：整圈在毛衣外面，胸片立在前面 ----
    trunk=np.unique(np.concatenate([P[k_].id[P[k_].Y<-.07] for k_ in('front','back')])); trunk=x0[trunk]                                                   # 只有身體那兩片，袖子不算
    Q,nq,k=apron(); d,J,nc,nb,nv,ns=(k[a] for a in('d','J','nc','nb','nv','ns')); o=cl.n; pos=np.zeros((nq,3)); Yb=.1175; far=outline(trunk,-.12,.14); zf=front_z(trunk)
    j=np.arange(nc+1); s=(j-nc//2)*d; tt=np.linspace(-np.pi,np.pi,2001); cur=np.stack([np.sin(tt)*far(tt),np.cos(tt)*far(tt)+.006],-1); arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(cur,axis=0),axis=1))]); arc-=np.interp(0,tt,arc); half=J*d; aa=np.abs(s); hi=(arc[-1]-arc[0])/2; w=np.where(aa<=half,aa,half+(aa-half)*(hi-half)/(CW/2-half))*np.sign(s); th=np.interp(w,arc,tt); ring2=np.stack([np.interp(th,tt,cur[:,0]),np.interp(th,tt,cur[:,1])],-1)
    E=np.stack([np.sin(th),np.cos(th)],-1)
    for i in range(nb+1): pos[Q['band'].id[i]]=np.stack([ring2[:,0],np.full(nc+1,Yb-i*BH/nb),ring2[:,1]],-1)
    ph=2*np.pi*s/.0195+1.9*np.sin(s*31+.7)+1.3*np.sin(s*67+2.1); amp=.0040*(1+.35*np.sin(s*43+1.1))
    for i in range(1,ns+1): e_=.030*i/ns+amp*np.sin(ph+.25*np.sin(i*.12+s*9))*min(1,i/3.); pos[Q['skirt'].id[i]]=np.stack([ring2[:,0]+E[:,0]*e_,np.full(nc+1,Yb-BH-i*SK/ns),ring2[:,1]+E[:,1]*e_],-1)
    kj=nc//2+np.arange(-J,J+1); X,Y=Q['bib'].X,Q['bib'].Y; low=ring2[kj]
    for i in range(nv): t=Y[i,0]/BIBH; b_=t**.7; x=low[:,0]*(1-b_)+X[i]*b_*.98; y=Yb+Y[i]; zz=np.maximum(zf(x,y),low[:,1]*(1-b_)+zf(x*0,y)*b_); pos[Q['bib'].id[i]]=np.stack([x,y,zz],-1)
    cl.points(pos,RHOL*HL*HL*1.1,THL,THL/2+.0008,ALL,2)
    back=np.abs(s)>half+1e-6; tag=[]                                                                           # 後面那一段帶子：慢慢收緊
    def add(i,j_,l,ks,c=.6,mark=None): tag.append((sum(len(q[0]) for q in cl.S),np.size(i),mark)); cl.spring(np.ravel(i)+o,np.ravel(j_)+o,l,1/ks,1/(ks*c))
    def cloth(p,rows=0,kb=KBL,ks=KSL,wrap=False):
        X,Y,I=p.X,p.Y,p.id; s_=np.s_; dd=lambda a,b:np.hypot(X[a]-X[b],Y[a]-Y[b]).ravel()
        for a,b,g in((s_[rows:,1:],s_[rows:,:-1],ks),(s_[1:],s_[:-1],ks),(s_[1:,1:],s_[:-1,:-1],KSHL),(s_[1:,:-1],s_[:-1,1:],KSHL)): add(I[a],I[b],dd(a,b),g)
        cl.bend(I[:-2]+o,I[1:-1]+o,I[2:]+o,HL*HL/kb); R=I[:, :] ; cl.bend(R[rows:,:-2]+o,R[rows:,1:-1]+o,R[rows:,2:]+o,HL*HL/kb)
    cloth(Q['bib']); n0=sum(len(q[0]) for q in cl.S); cloth(Q['skirt'],1,KBL*.22); n1=sum(len(q[0]) for q in cl.S); cloth(Q['band'],0,KBL*5,KSL*2.5); n2=sum(len(q[0]) for q in cl.S)
    for p_,g_ in((Q['band'],5),(Q['skirt'],.22)): cl.bend(p_.id[:,-2]+o,p_.id[:,0]+o,p_.id[:,1]+o,HL*HL/(KBL*g_))
    cl.bend(Q['bib'].id[-2]+o,Q['band'].id[0][kj]+o,Q['band'].id[1][kj]+o,HL*HL/(KBL*2)); cl.bend(Q['band'].id[-2,:-1]+o,Q['band'].id[-1,:-1]+o,Q['skirt'].id[1,:-1]+o,HL*HL/(KBL*.2))
    # 胸片的邊是反摺縫過的，比較挺、拉不長
    I=Q['bib'].id
    for e in(I[:,0],I[:,1],I[:,-1],I[:,-2],I[0],I[1],I[2]): cl.bend(e[:-2]+o,e[1:-1]+o,e[2:]+o,HL*HL/(KBL*3.0))
    B_,S_=Q['bib'],Q['skirt']
    for r0,rs in((0,range(6,nv+1,4)),(1,range(8,nv+1,8))):
        for r in rs: cl.spring(B_.id[r0]+o,B_.id[r]+o,np.hypot(B_.X[r0]-B_.X[r],B_.Y[r0]-B_.Y[r])*1.004,1/6000.,-1)
    for r in range(6,ns+1,5): cl.spring(S_.id[0,:-1]+o,S_.id[r,:-1]+o,np.abs(S_.Y[0,:-1]-S_.Y[r,:-1])*1.004,1/6000.,-1)
    # ---- 吊帶 ----
    straps={}; ln=int(round(SL/HL)); sv=np.arange(ln+1)*(SL/ln); su=np.linspace(-SW/2,SW/2,SN)
    for sd in(-1,1):
        c=over_shoulder(x0[:ns_],sd,zf); ar=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); c=np.stack([np.interp(sv/SL*ar[-1],ar,c[:,a]) for a in range(3)],-1); tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); side=np.array((1.,0,0))-tg*tg[:,:1]; side/=np.linalg.norm(side,axis=1,keepdims=True)
        ov_=np.clip((.312-c[:,1])/.012,0,1)*(c[:,2]>.05); c[:,2]+=ov_*.010
        xyz=c[:,None]+side[:,None]*su[None,:,None]; so=cl.points(xyz,RHOL*1.7*HL*HL,THL,THL/2+.0008,1,3); I=np.arange((ln+1)*SN).reshape(ln+1,SN)+so; p_=Panel(np.broadcast_to(su,(ln+1,SN)).copy(),np.broadcast_to(sv[:,None],(ln+1,SN)).copy()); p_.id=I; straps[sd]=p_; dw=SW/(SN-1); dl=SL/ln
        a0=sum(len(q[0]) for q in cl.S)
        for a,b,g,l in((I[:,1:],I[:,:-1],KSL,dw),(I[1:],I[:-1],KSL*2,dl),(I[1:,1:],I[:-1,:-1],KSHL*2,np.hypot(dw,dl)),(I[1:,:-1],I[:-1,1:],KSHL*2,np.hypot(dw,dl))): cl.spring(a,b,l,1/g,1/(g*.6))
        cl.bend(I[:-2],I[1:-1],I[2:],HL*HL/(KBL*3)); cl.bend(I[:,:-2],I[:,1:-1],I[:,2:],HL*HL/(KBL*4)); p_.len=ar[-1]
        # 扣子：吊帶下端釘在胸片的角上
        B_=Q['bib']; bx,by=sd*(BT-.0195),BIBH-.0225; near=np.argsort(np.hypot(B_.X-bx,B_.Y-by).ravel())[:14]; row=int(round(.0115/dl))
        for a in near:
            i=B_.id.ravel()[a]; dx,dy=B_.X.ravel()[a]-bx,B_.Y.ravel()[a]-by; r=int(np.clip(round(row+dy/dl),0,ln)); c_=int(np.clip(round(dx/dw+(SN-1)/2),0,SN-1)); cl.spring([I[r,c_]],[i+o],THL*1.05,1/600.); 
        for r in range(4,int(.150/dl),6): cl.spring(I[r],I[int(.150/dl)],sv[int(.150/dl)]-sv[r]+.0005,1/6000.,-1); cl.spring(I[0],I[r],sv[r]+.0005,1/6000.,-1)
        ov=(by+(sv-row*dl)<BIBH-.001)                                                                            # 疊在胸片上的那一截：貼著，不會翹起來
        for r in np.nonzero(ov)[0]:
            for c_ in range(SN): a=np.argmin(np.hypot(B_.X-(bx+su[c_]),B_.Y-(by+sv[r]-row*dl))); cl.spring([I[r,c_]],[B_.id.ravel()[a]+o],THL*1.35,1/900.,-1)
    cl.ready(); inv=np.empty(len(cl.order),int); inv[cl.order]=np.arange(len(cl.order)); base=cl.cl.copy(); arms={sd:Arm(sd) for sd in(-1,1)}; pins=cuffs(P,na); c0=arms_at(arms,1,1)
    for sd in(-1,1): cl.w[pins[sd][0]]=0; cl.x[pins[sd][0]]=ringed(arms[sd],pins[sd],ARM[sd]['ring'][0]); cl.w[straps[sd].id[-1]]=0
    hem=np.unique(np.concatenate([P['front'].id[-1],P['back'].id[-1]])); cl.w[hem]=0; hx=cl.x[hem].copy(); sx={sd:cl.x[straps[sd].id[-1]].copy() for sd in(-1,1)}
    # 後面要收緊的彈簧：腰頭、裙片裡橫的、斜的，兩頭都在後面那一段
    lab=np.zeros(cl.n,int); 
    for nme in('band','skirt'): I=Q[nme].id; lab[(I[:,back]+o).ravel()]=1
    for sd in(-1,1): lab[straps[sd].id.ravel()]=2+(sd>0)
    bk=(lab[cl.ci]>0)&(lab[cl.ci]==lab[cl.cj]); d0=np.linalg.norm(cl.x[cl.ci]-cl.x[cl.cj],axis=1); grow=np.where(bk,np.maximum(d0/base,1.),1.); t0=time.time()
    for f in range(1,frames+1):
        q=ss((f-25)/110.); cl.cl[:]=D.F(base*(1+(grow-1)*(1-q))); u=ss(f/45.); cl.x[hem]=D.F(hx+np.array((0,HEMUP,0))*u); cl.x[hem,0]=D.F(hx[:,0]*(1-.16*u)); cl.x[hem,2]=D.F(.006+(hx[:,2]-.006)*(1-.16*u))
        for sd in(-1,1): cl.x[straps[sd].id[-1]]=D.F(sx[sd]+np.array((0,-1.,.12))*ARMPULL*ss((f-10)/110.))
        cl.gf[o:]=GF*ss((f-150)/40.)
        if f<240: c_=Q['bib'].id[:,J]+o; dx_=cl.x[c_,0].mean(); all_=np.concatenate([Q['bib'].id.ravel()+o,(Q['band'].id[:,kj]+o).ravel()]); cl.x[all_,0]-=.3*dx_                  # 胸片放正
        w=ss((f-185)/15)*(1-ss((f-250)/25)); c1=arms_at(arms,1-.035*w*(1+np.sin(f*.17))/2,1-.02*w*(1+np.sin(f*.23+1))/2)
        for sd in(-1,1): cl.x[pins[sd][0]]=ringed(arms[sd],pins[sd],ARM[sd]['ring'][0])
        if f==142: cl.w[(Q['band'].id[:,:-1][:,(np.abs(s)>.235)[:-1]]+o).ravel()]=0
        if 60<f<270: cl.v+=D.F(gust(cl.x,f)*(cl.w>0)[:,None])
        late=f>frames-60; cl.step(G,c0,c1,damp=7. if late else 2.,mu=.45,mus=.50,sub=26); c0=c1
        if f%20==0: b_=cl.x[Q['band'].id[3,:-1]+o]; print('   ',f,'腰頭 高',b_[:,1].min().round(3),b_[:,1].max().round(3),'一圈',np.linalg.norm(b_-np.roll(b_,1,0),axis=1).sum().round(3),'x',b_[:,0].min().round(3),b_[:,0].max().round(3),'z',b_[:,2].min().round(3),b_[:,2].max().round(3),'胸片上緣',cl.x[Q['bib'].id[0]+o][:,1].mean().round(3),'下襬',cl.x[hem][:,1].mean().round(3),flush=True)
        if f%55==0: report(cl,f,t0)
        if os.environ.get('SHOTS') and f in [int(v) for v in os.environ['SHOTS'].split(',')]: PP=dict(P); PP.update({k:Panel(v.X,v.Y) for k,v in Q.items()}); [setattr(PP[k],'id',v.id+o) for k,v in Q.items()]; PP.update({f'strap{sd}':straps[sd] for sd in(-1,1)}); np.savez(OUT_+f'{save}_{f:03d}.npz',x=cl.x,**pack(PP))
    for m_ in('bib','band','skirt'): Q[m_].id=Q[m_].id+o
    for sd in(-1,1): Q[f'strap{sd}']=straps[sd]
    P.update(Q); np.savez(OUT_+save+'.npz',x=cl.x,**pack(P)); return cl,P
ARMPULL=.020; HEMUP=.055; GF=.7
if __name__=='__main__':
    what=sys.argv[1:] or ['sweater','apron']
    if 'sweater' in what: dress_sweater(int(os.environ.get('FRAMES',300)))
    if 'apron' in what: dress_apron(np.load(OUT_+'sweater.npz'))
