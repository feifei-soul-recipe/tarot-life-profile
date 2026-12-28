"""煮湯的人的右手，握著湯勺：python3 grip.py（輸出 cookarm.json、cookfore.json）。
先用骨架算姿勢（湯勺、手肘、手腕、每根手指怎麼貼著柄），再照著雕。上臂一塊、前臂連手一塊，攪湯的時候手肘才會彎。皺褶、指甲、膚色在 flesh.py。
要改姿勢，改 getpose 那一行；跑完把印出來的數字抄到 js/second/cook.js 最上面。"""
import hands as H; from hands import body
from flesh import *

# ==================== 姿勢 ====================
def axis(ax,deg):
    ax=nz(ax); a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
# ---------- 湯勺（模型裡：勺頭在原點，柄往 (-.075,.25,0) 斜） ----------
FROM=nz((-.075,.25,0))
class Ladle:
    def __init__(s,base,u,scale=1.16):
        s.base=np.array(base,float); s.u=nz(u); c=np.cross(FROM,s.u); s.R=axis(c,np.degrees(np.arctan2(np.linalg.norm(c),FROM@s.u))); s.k=scale
        s.a=s.pt((-.0627,.1415,0)); s.b=s.pt((-.0801,.2420,0)); s.s=nz(s.a-s.b)          # 木柄的下端、上端；s 是往勺頭的方向
        s.neck=s.pt((-.0411,.0202,0)); s.end=s.pt((-.0815,.2585,0))
        s.r=.0094*scale
    def pt(s,p): return s.base+s.k*(s.R@np.array(p,float))
    def on(s,t): return s.a+(s.b-s.a)*t                                                 # t：0 木柄下端、1 上端
# ---------- 手的骨架：h 手腕往指節、n 手心朝向、r 大拇指那一側（右手 r = h × n） ----------
MCP=np.array([[.0860,.0005,.0265],[.0885,-.0025,.0080],[.0835,-.0005,-.0105],[.0745,.0040,-.0275]])
LEN=np.array([[.0400,.0240,.0185],[.0440,.0275,.0195],[.0410,.0260,.0195],[.0320,.0190,.0170]])
RAD=np.array([[.0105,.0090,.0080,.0070],[.0108,.0092,.0081,.0071],[.0102,.0088,.0078,.0068],[.0090,.0076,.0068,.0059]])
def finger(i,fl,ab=0,tw=0):
    """fl：三個關節往手心彎幾度；ab：往大拇指那一側張開幾度；tw：彎的平面往小指側轉幾度"""
    p=MCP[i].copy(); J=[p.copy()]; a=0; 
    for k in range(3):
        a+=fl[k]; v=np.array([np.cos(np.radians(a)),np.sin(np.radians(a)),0]); v=axis((1,0,0),tw)@v; v=axis((0,1,0),-ab)@v if False else np.array([v[0]*np.cos(np.radians(ab))-v[2]*np.sin(np.radians(ab)),v[1],v[0]*np.sin(np.radians(ab))+v[2]*np.cos(np.radians(ab))])
        p=p+LEN[i][k]*v; J.append(p.copy())
    return np.array(J)
def seg(a,b,c,d):
    """兩段線最近的距離和位置"""
    a,b,c,d=map(lambda v:np.array(v,float),(a,b,c,d)); best=(9,0,0); u=b-a; v=d-c; w=a-c; A,B,C,D,E=u@u,u@v,v@v,u@w,v@w; q=A*C-B*B
    s=np.clip((B*E-C*D)/q,0,1) if q>1e-12 else 0.; t=np.clip((B*s+E)/C,0,1); s=np.clip((B*t-D)/A,0,1); P=a+u*s; Q=c+v*t; return np.linalg.norm(P-Q),s,t,P,Q

# ---------- 手指怎麼貼著勺柄 ----------
def descend(f,x,step,it=1400,seed=1):
    """簡單的隨機下降：不用另外裝套件"""
    r=np.random.default_rng(seed); x=np.array(x,float); step=np.array(step,float); b=f(x); k=1.
    for i in range(it):
        y=x+r.standard_normal(len(x))*step*k; v=f(y)
        if v<b: x,b=y,v; k=min(k*1.25,2.)
        else: k=max(k*.985,.004)
    return x,b
THB=dict(base=np.array([.0215,.0120,.0190]),L=np.array([.0440,.0315,.0245]),R=np.array([.0150,.0122,.0108,.0088]))
def thumb(x):
    """x：掌骨往前、往外、往手心的方向（兩個角度），彎曲面的轉角，兩個關節彎幾度"""
    az,el,ro,f1,f2=x; m=np.array([np.cos(np.radians(az))*np.cos(np.radians(el)),np.sin(np.radians(el)),np.sin(np.radians(az))*np.cos(np.radians(el))])
    e=nz(np.cross(m,(0,1,0))); ax=axis(m,ro)@e; p=THB['base'].copy(); J=[p.copy()]; p=p+m*THB['L'][0]; J.append(p.copy()); v=axis(ax,f1)@m; p=p+v*THB['L'][1]; J.append(p.copy()); v=axis(ax,f1+f2)@m; p=p+v*THB['L'][2]; J.append(p.copy()); return np.array(J),ax
class Shaft:
    def __init__(s,p,q,r=.0109): s.p=np.array(p,float); s.q=np.array(q,float); s.d=nz(s.q-s.p); s.r=r; s.A=s.p-s.d*.10; s.B=s.q+s.d*.16          # p 虎口、q 指尖那一端
def cost_f(i,S,want,rest,touch=(2,),squash=.0012,others=()):
    def f(x):
        J=finger(i,(x[0],x[1],x[2]),x[3]); c=0
        for k in range(3):
            d,s,t,P,Q=seg(J[k],J[k+1],S.A,S.B); need=S.r+(RAD[i][k]*(1-s)+RAD[i][k+1]*s)-squash; g=(d-need)*1000
            if k in touch: c+=g*g*3
            elif g<0: c+=g*g*4
            if k==2 and want is not None: c+=(1-nz(P-Q)@nz(want))*30
        c+=(((x[:3]-np.array(rest))/np.array((14,16,10)))**2).sum()+(x[3]/7)**2+((x[2]-.62*x[1])/9)**2+sum(max(0,-v)**2 for v in x[:3])+max(0,x[0]-88)**2
        for O,Ro in others:                                                                      # 不要穿過隔壁的手指
            for k in range(3):
                for m in range(3):
                    d,s,t,_,_=seg(J[k],J[k+1],O[m],O[m+1]); need=(RAD[i][k]*(1-s)+RAD[i][k+1]*s)+(Ro[m]*(1-t)+Ro[m+1]*t)-.0014; g=(d-need)*1000; c+=g*g*5 if g<0 else 0
        return c
    return f
def cost_t(S,want,others,along=38):
    def f(x):
        J,ax_=thumb(x); c=0; R=THB['R']; c+=((np.degrees(np.arccos(np.clip(nz(J[3]-J[2])@S.d,-1,1)))-along)/7)**2
        for k in range(3):
            d,s,t,P,Q=seg(J[k],J[k+1],S.A,S.B); need=S.r+(R[k]*(1-s)+R[k+1]*s)-(.0014 if k==2 else .0030); g=(d-need)*1000
            if k==2: c+=g*g*3+(1-nz(P-Q)@nz(want))*30+(np.degrees(np.arccos(np.clip(np.cross(ax_,nz(J[3]-J[2]))@nz(Q-P),-1,1)))/16)**2
            elif g<0: c+=g*g*4
        r=(x-np.array((50,30,20,18,14)))/np.array((14,14,70,14,14)); c+=(r**2).sum()+max(0,-x[3])**2+max(0,-5-x[4])**2
        for O,Ro in others:
            for k in (1,2):
                for m in range(3):
                    d,s,t,_,_=seg(J[k],J[k+1],O[m],O[m+1]); need=(R[k]*(1-s)+R[k+1]*s)+(Ro[m]*(1-t)+Ro[m+1]*t)-.0010; g=(d-need)*1000; c+=g*g*5 if g<0 else 0
        return c
    return f
def solve(S,verbose=True,twant=(-.75,.05,.62),along=38):
    ix,b=descend(cost_f(0,S,(.80,-.35,.10),(48,38,22)),(48,38,22,0),(6,6,4,3)); JI=finger(0,ix[:3],ix[3]); out=[JI]; o=[(JI,RAD[0])]; msg=[('食指',ix,b)]
    mx,b=descend(cost_f(1,S,(.45,.20,-.85),(52,46,26),squash=.0010,others=o),(52,46,26,0),(6,6,4,3)); JM=finger(1,mx[:3],mx[3]); out.append(JM); o.append((JM,RAD[1])); msg.append(('中指',mx,b))
    rx,b=descend(cost_f(2,S,None,(60,62,36),touch=(),others=o[-1:]),(60,62,36,0),(6,6,4,3)); JR=finger(2,rx[:3],rx[3]); out.append(JR); o.append((JR,RAD[2])); msg.append(('無名指',rx,b))
    px,b=descend(cost_f(3,S,None,(62,66,38),touch=(),others=o[-1:]),(62,66,38,0),(6,6,4,3)); JP=finger(3,px[:3],px[3]); out.append(JP); msg.append(('小指',px,b))
    best=None
    for seed in range(4):
        tx,b=descend(cost_t(S,twant,o[:2],along),(50,30,(-60,0,50,110)[seed],18,14),(8,8,24,8,8),2200,seed)
        if best is None or b<best[1]: best=(tx,b)
    JT,ax=thumb(best[0]); msg.append(('拇指',best[0],best[1]))
    if verbose:
        for n,x,b in msg: print(n,np.round(x,1),'剩',round(b,2))
        for n,J,R in (('食指',JI,RAD[0]),('中指',JM,RAD[1]),('拇指',JT,THB['R'])):
            print('  ',n,'離柄',end=' ') or print([round((seg(J[k],J[k+1],S.A,S.B)[0]-S.r-R[k:k+2].mean())*1000,1) for k in range(3)],'mm')
    return out,JT,ax

# ---------- 把手放到湯勺和手臂上 ----------
SH=np.array((-.150,.360,.018)); UP,FO=.272,.246
class Grip:
    def __init__(s,base,azim,elev,psi,swivel,tip=.12,scale=1.16,line=((.066,-.004,.044),(.100,.058,.022)),fingers=None,shoulder=SH):
        """azim：勺柄往哪邊倒（0 是往人這邊、90 是往右手邊）；elev：柄跟桌面的夾角；psi：手繞著柄轉幾度；swivel：手肘往外抬幾度（0 垂下、90 平舉）"""
        a,e=np.radians(azim),np.radians(elev); u=np.array((-np.sin(a)*np.cos(e),np.sin(e),-np.cos(a)*np.cos(e))); s.L=L=Ladle(base,u,scale); s.S=S=Shaft(*line,r=L.r)
        s.fing=fingers or solve(S,False)
        # 手的座標：先讓手裡的柄對上真的柄，再繞著柄轉
        dH=S.d; dW=L.s; ref=nz(np.array((.45,.30,.85))); wW=nz(ref-dW*(ref@dW)); hH=np.array((1.,0,0)); wH=nz(hH-dH*(hH@dH)); A=np.stack([dH,wH,np.cross(dH,wH)],1); B=np.stack([dW,wW,np.cross(dW,wW)],1); R=B@A.T; s.R=R=axis(dW,psi)@R
        if np.linalg.det(R)<0: raise SystemExit('反了')
        s.h,s.n,s.r=R[:,0],R[:,1],R[:,2]; s.W=L.on(tip)-R@S.q; s.pt=lambda p:s.W+np.array(p)@R.T
        # 手肘
        d=s.W-shoulder; D=np.linalg.norm(d); ax=d/D; x=(UP**2-FO**2+D*D)/(2*D); q=UP**2-x*x; s.stretch=D/(UP+FO); q=np.sqrt(max(q,1e-6)); down=nz(np.array((0,-1.,0))-ax*(-ax[1])); out=nz(np.cross(ax,down)); out=out if out[0]<0 else -out; w=np.radians(swivel); s.E=shoulder+ax*x+q*(down*np.cos(w)+out*np.sin(w)); s.SH=shoulder
        f=nz(s.W-s.E); s.f=f; s.flex=np.degrees(np.arctan2(f@s.n,f@s.h))*-1; s.dev=np.degrees(np.arctan2(f@s.r,f@s.h))*-1; up_=nz(s.E-shoulder); s.bend=np.degrees(np.arccos(up_@f)); hinge=nz(np.cross(up_,f)); s.pron=np.degrees(np.arctan2(np.cross(hinge,s.r)@f,hinge@s.r))
    def info(s): return f'手腕 前後彎 {s.flex:.0f}°（正：往手心） 左右偏 {s.dev:.0f}°（正：往大拇指）｜手肘彎 {s.bend:.0f}° 高 {s.E[1]:.3f} 往外 {s.E[0]:.3f}｜手腕 {np.round(s.W,3)}｜伸長 {s.stretch:.2f}｜翻轉 {s.pron:.0f}°'
class Pose:
    def __init__(s,x0=.60,z0=-.50,k=1.05,base=(.545,.105,.03),azim=45,elev=44,psi=0,swivel=15,tip=.02,scale=1.16,fingers=None,line=((.066,-.004,.044),(.100,.058,.022))):
        s.k=k; s.O=np.array((x0,.9*(k-1),z0)); s.g=Grip((np.array(base)-s.O)/k,azim,elev,psi,swivel,tip,scale/k,line,fingers); s.base=np.array(base)
    def info(s): W=s.O+s.k*s.g.W; E=s.O+s.k*s.g.E; return s.g.info()+f'｜世界：手腕 {np.round(W,3)} 手肘 {np.round(E,3)}'

# ==================== 照著姿勢雕 ====================
KNIT,TILE=H.KNIT,H.TILE
LINE=((.066,-.004,.044),(.100,.058,.022)); STAND=(.61,-.53)
def getpose(**kw):
    fg=solve(Shaft(*LINE),False); return Pose(fingers=fg,**(dict(x0=STAND[0],z0=STAND[1],k=1.,base=(.558,.105,.050),azim=62,elev=46,psi=22,swivel=31,tip=.10,scale=1.22)|kw))
P0=getpose(); G=P0.g; F,TH,tax=G.fing; R=G.R; W=G.W; loc=lambda p:(p-W)@R; glo=lambda q:W+np.array(q)@R.T
Lp,Lq=loc(G.L.b+(G.L.b-G.L.a)*.1),loc(G.L.a-(G.L.b-G.L.a)*1.2); rS=G.L.r                               # 勺柄（手的座標）
stick=lambda q:cap(q,Lp,Lq,rS,rS)
BASE=(.0125,.0045,-.0042,-.0118); TR=THB['R']; way=lambda v:R@np.array(v,float)
RW=np.array([(.0104,.0088,.0078,.0069),(.0107,.0091,.0080,.0071),(.0101,.0086,.0077,.0067),(.0089,.0075,.0067,.0058)])                    # 手指的粗細（姿勢是用 RAD 算的，這裡細一點點）
DG=[Digit([glo(x) for x in F[i]],RW[i],way((0,-1,0)),way(np.cross(F[i][1]-F[i][0],F[i][2]-F[i][1])),crease=.60,nail=((.0114,.0060),(.0120,.0063),(.0114,.0058),(.0096,.0049))[i],seed=23+i) for i in range(4)]
DT=Digit([glo(x) for x in TH],(.0150,.0120,.0105,.0089),way(-np.cross(tax,nz(TH[3]-TH[2]))),way(tax),thumb=True,crease=.8,nail=(.0138,.0077),seed=31)
def palm(q):
    """手掌（手的座標）：掌骨、肉、虎口、指節、筋、指蹼"""
    m=9*np.ones(q.shape[:-1])
    for i in range(4): m=smin(m,cap(q,(-.012,.0030,BASE[i]*.92),MCP[i]+np.array((-.006,.0030,0)),.0132,RAD[i][0]*1.10),.011)                       # 掌骨
    m=smin(m,ell(q,(.047,.0105,-.001),(.043,.0125,.033)),.012); m=smin(m,ell(q,(.036,.0135,-.0215),(.030,.0125,.0125)),.012)               # 手掌的厚度、小指那邊的肉
    m=smin(m,cap(q,(.010,.0130,.0120),TH[1]*.86+np.array((.010,.013,.012))*.14,.0165,.0132),.014)                                            # 大拇指根部的肉
    w=(TH[1]*.55+MCP[0]*.45); m=smin(m,ell(q,(w*.62+np.array((.030,.004,.018))*.38),(.026,.0085,.0165)),.014)                              # 虎口
    for i in range(4): m=smin(m,sph(q,MCP[i]+np.array((-.0010,-.0020,0)),RAD[i][0]*1.02),.0050)                                              # 指節
    for i in range(3): a,b=(loc(np.array([np.interp(t,DG[j].st,DG[j].P[:,k]) for k in range(3)])) for j,t in((i,.34),(i+1,.34))); m=smin(m,cap(q,a,b,.0050,.0050),.0070)         # 指蹼
    for i in range(4): a=np.array((.008,-.0098,BASE[i]*.8)); b=MCP[i]+np.array((-.002,-.0118,0)); m=m-.0012*np.exp(-(cap(q,a,b,0,0)/.0034)**2)*sm(.002,.022,q[...,0])*(1-sm(.070,.084,q[...,0]))   # 手背上的筋
    return m
flat=lambda d,p:smax(d,-(stick(loc(p))+.0004),.0024)                                                                                 # 肉貼著勺柄，不要穿過去
def hand(p):
    m=smin(palm(loc(p)),DT.sdf(p),.0085); f=9*np.ones(p.shape[:-1])
    q=loc(p); d=np.minimum.reduce([cap(q,MCP[i],MCP[i+1],0,0) for i in range(3)]); k=.0016+.0044*np.clip(1-d/.024,0,1)                      # 指根之間是圓圓的凹，往指尖才變成一道縫
    for D in DG: f=smin(f,D.sdf(p),k)
    return flat(smin(m,f,.0050),p)
one=lambda i:(lambda p:flat(DG[i].sdf(p),p))                                                                   # 單獨一根手指（不含指蹼）：靠在一起的手指各做各的，交界才會是乾淨的一道縫
# 前臂：靠袖口是圓的，到手腕變扁
Ew=nz(G.E-W); fw=lambda t:W+Ew*t
def fore(p):
    r=R[:,2]; o=.0085; a=cap(p,fw(.20)+r*.002,W+r*o,.0305,.0178); b=cap(p,fw(.20)-r*.002,W-r*o,.0305,.0178)
    d=smin(a,b,.012); u=W+Ew*.012-R[:,2]*.0205-R[:,1]*.0105; return smin(d,sph(p,u,.0070),.010)                                                # 手腕外側的小骨頭
skin=lambda p:smin(fore(p),hand(p),.022)
frame=lambda p:(lambda q:np.stack([q[...,2],q[...,0]-.086,-q[...,1]],-1))(loc(p))
VEINS=[([(.0165,-.008),(.0150,-.024),(.0090,-.040),(.0080,-.058),(.0110,-.078),(.0130,-.110),(.0100,-.150)],1.,.00135),([(-.0010,-.008),(-.0030,-.022),(.0020,-.032),(.0090,-.040)],.85,.00120),([(-.0190,-.012),(-.0160,-.028),(-.0145,-.046),(-.0165,-.066),(-.0130,-.095)],.95,.00130),([(-.0030,-.022),(-.0095,-.027),(-.0160,-.028)],.7,.00110)]
bone,g,param=H.sleeve(G.SH,G.E,W,.74); eL=np.linalg.norm(np.diff(bone[:8],axis=0),axis=1).sum()
def build(hs=float(os.environ.get('H',.0026))):
    tone=.80
    print('上臂'); A=Model(); b=lambda p:np.minimum(g(p),body(p)); g1=lambda p:smax(g(p),param(p)[1]-(eL+.024),.004); lo=bone.min(0)-.08; hi=bone.max(0)+.08
    def knit(gg,keep,h=.0094):
        V,N,T=surface(gg,lo,hi,h); V,N,T=trim(V,N,T,keep); d,s,q=param(V); ax=np.gradient(bone,axis=0); ax/=np.linalg.norm(ax,axis=1,keepdims=True); m=ax.mean(0); e0=nz(np.cross(m,[0,0,1.])); e1=nz(np.cross(m,e0)); pr=round(2*np.pi*.046/TILE); s=param.along(V,s); uv=np.stack([(np.arctan2(q@e1,q@e0)/(2*np.pi)+.5)*pr,-s/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,pr); return V,N,T,uv
    V,N,T,uv=knit(g1,lambda v:param(v)[1]<eL+.022); A.add(V,N,T,uv,KNIT,ao(V,N,b),'knit',.10); A.save('cookarm')
    print('前臂和手'); B=Model(); thin=lambda p:(lambda s:.0016*np.clip(1-(s-(eL+.012))/.020,0,1))(param(p)[1]); g2=lambda p:smax(g(p)+thin(p),(eL-.026)-param(p)[1],.004)
    V,N,T,uv=knit(g2,lambda v:param(v)[1]>eL-.030,.0064); B.add(V,N,T,uv,KNIT,ao(V,N,b),'knit',.10); H.band(B,W,Ew,R[:,2],skin,param,lambda p:np.minimum(b(p),skin(p)),2.)
    pts=np.concatenate([D.P for D in DG+[DT]]+[[W,fw(.10)]]); both=lambda p:np.minimum(np.minimum(np.minimum(skin(p),g(p)),stick(loc(p))),np.minimum.reduce([D.sdf(p) for D in DG])); CUT=.62; A_=[]
    def near(v): e=np.stack([D.sdf(v) for D in DG+[DT]]); i=e.argmin(0); return np.where((e.min(0)<.0045)&(i<4),i,-1),np.stack([D.local(v)[0] for D in DG]),e.min(0)                    # 離哪根手指最近、在第幾節、離它的表面多遠
    V,N,T=surface(skin,pts.min(0)-.032,pts.max(0)+.032,hs,4); i,st,e=near(V); far=(i>=0)&(st[np.maximum(i,0),np.arange(len(V))]>CUT)&(e<.0006); V,N,T=trim(V,N,T,lambda v:(g(v)>-.012)&((v-W)@Ew<.170)&~far); i,st,e=near(V); u=np.where(i>=0,st[np.maximum(i,0),np.arange(len(V))],0); V=V-N*(.0016*sm(CUT-.10,CUT-.01,u)*(1-sm(.0006,.0018,e)))[:,None]; A_.append((V,N,T)); tag=[-np.ones(len(V),int)]
    for k in range(4): D=DG[k]; V,N,T=surface(one(k),D.P.min(0)-.016,D.P.max(0)+.016,hs*.92,4); V,N,T=trim(V,N,T,lambda v:(D.local(v)[0]>CUT-.17)&(D.sdf(v)<.0030)); V=V-N*(.0012*(1-sm(CUT-.16,CUT-.11,D.local(V)[0])))[:,None]; A_.append((V,N,T)); tag.append(np.full(len(V),k))
    o=np.cumsum([0]+[len(a[0]) for a in A_]); V=np.concatenate([a[0] for a in A_]); N=np.concatenate([a[1] for a in A_]); T=np.concatenate([a[2]+k for a,k in zip(A_,o)])
    bake(B,V,N,T,ao(V,N,both,(.003,.007,.015,.032)),H.under(skin_look(DG+[DT],frame,VEINS,[frame(glo(m)) for m in MCP],tone=tone,wrist=-.090,soft=.6),W,Ew,param),'cookfore',int(os.environ.get('SIZE',1024)),tag=np.concatenate(tag)); B.save('cookfore')
if __name__=='__main__':
    build()
    print(P0.info()); print('抄到 js/second/cook.js：HOLD',np.round(G.L.base,4).tolist(),'LEAN',np.round(G.L.u,4).tolist(),'ELBOW',np.round(G.E,4).tolist(),'WRIST',np.round(G.W,4).tolist())
    a=nz(TH[3]-TH[2]); pad=np.cross(tax,a); d,s,t,Pp,Q=seg(TH[2],TH[3],Lp,Lq); print('大拇指指腹朝柄',np.degrees(np.arccos(pad@nz(Q-Pp))).round(0),'度；柄離虎口',np.round((seg(TH[0],TH[1],Lp,Lq)[0]-rS)*1000,1),'mm')
