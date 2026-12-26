"""煮湯的人的身體和頭：python3 cook.py（輸出 cook.json、cookhead.json）。兩隻手在 hands.py 和 grip.py。"""
from sdf import *

# ==================== 身體 ====================
KNIT=(.150,.170,.135); LINEN=(.86,.82,.74); DARK=(.060,.066,.082); SKIN=(.62,.40,.29); HAIR=(.050,.036,.029)
WAIST=.105
def torso0(p):
    x,y,z=p[...,0],p[...,1],p[...,2]
    a=interp(y,[-.16,-.10,-.02,.05,WAIST,.17,.26,.34,.40],[.170,.172,.166,.150,.141,.152,.166,.170,.150]); b=interp(y,[-.16,-.10,-.02,.05,WAIST,.17,.26,.34,.40],[.118,.120,.115,.103,.097,.106,.114,.102,.080])
    lean=interp(y,[-.16,.1,.40],[-.006,0,.022]); zz=z-lean                                               # 上半身往鍋子傾一點
    th=np.arctan2(x,-zz); r=np.sqrt((x/a)**2+(zz/b)**2)+1e-9; d=(r-1)*np.minimum(a,b)*np.clip(r,.4,1)**.0
    d=smax(d,y-.392,.035); d=smax(d,-.135-y,.012)
    d=smin(d,cap(p,(-.128,.366,.018),(.128,.366,.018),.058,.058),.055)
    d=smin(d,cap(p,(0,.36,.012),(0,.445,.014),.074,.050),.045)                                          # 斜方肌到脖子
    return d,th,zz
def torso(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; d,th,zz=torso0(p); back=np.clip(-zz/.08,0,1)
    d=d+.0065*np.exp(-(x/.020)**2)*back*np.clip((y-.10)/.08,0,1)*np.clip((.40-y)/.08,0,1)                 # 背脊
    for s in(-1,1): d=d-.0075*np.exp(-((x-s*.078)/.042)**2-((y-.292)/.060)**2)*back                       # 肩胛骨
    g=np.exp(-((y-WAIST)/.052)**2); d=d-.0042*g*np.cos(th*17+2.2*np.sin(th*3)+noise(p,5)*.9)*np.exp(-((y-WAIST)/.014)**2*0)  # 腰帶束出來的細褶
    f=noise(p*np.array([1,.55,1]),16); d=d-.0030*f*np.clip(1-np.abs(y-.02)/.2,0.25,1)                    # 布的起伏
    # 從腋下往背心拉的斜褶
    for s in(-1,1): 
        u=(x*s-.02)*.80+(y-.20)*.62; d=d-.0034*np.sin(u*95+noise(p,7)*1.2)*np.exp(-((x*s-.105)/.040)**2-((y-.245)/.075)**2)*back
    hem=np.exp(-((y+.112)/.018)**2); d=d+.0030*hem                                                       # 下襬的羅紋收一點
    return d
M=Model(); R0=None
print('身體')
V,N,T=surface(torso,(-.26,-.18,-.19),(.26,.50,.20),.0110)
TILE=.085; per=round(2*np.pi*.135/TILE); th=np.arctan2(V[:,0],V[:,2]-.004); uv=np.stack([(th/(2*np.pi)+.5)*per,V[:,1]/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,per)

# ---------- 手臂 ----------
def tube(pts,rad,folds):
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
        d,s,q=param(p); L=acc[-1]; r=interp(s,np.array(rad)[:,0],np.array(rad)[:,1]); e=d-r
        if folds: e=e-folds(p,s,q)
        return e
    return f,param,acc
def bez(P,n):  # 平滑的骨架
    P=[np.array(q,float) for q in P]; t=np.linspace(0,1,n)[:,None]
    if len(P)==3: return (1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]
    return (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]
def arm(sh,el,wr,ha,side):
    up=np.array(el)-np.array(sh); fo=np.array(wr)-np.array(el); a=np.array(el)-up/np.linalg.norm(up)*.055; b=np.array(el)+fo/np.linalg.norm(fo)*.055
    bone=np.concatenate([np.linspace(sh,a,5)[:-1],bez([a,np.array(el),b],7)[:-1],np.linspace(b,wr,6)]); L=np.linalg.norm(np.diff(bone,axis=0),axis=1).sum(); cuff=L*.80
    eL=np.linalg.norm(np.diff(bone[:8],axis=0),axis=1).sum()
    def folds(p,s,q):
        n=noise(p,14); w=.0030*n; k=np.exp(-((s-eL)/.040)**2); w=w+.0045*k*np.sin(s*170+n*1.4)                 # 手肘的褶
        c=np.exp(-((s-(cuff-.030))/.032)**2); w=w+.0052*c*np.sin(s*265+n*1.8); return w                          # 袖子往上推，擠成一圈一圈
    f,param,acc=tube(bone,[(0,.060),(.06,.056),(eL,.047),(cuff-.05,.046),(cuff-.012,.044),(cuff,.037),(L,.037)],folds)
    g=lambda p:(lambda d,s:smax(d,s-cuff,.006))(f(p),param(p)[1])
    skin,_,_=tube(np.concatenate([bone[-5:],[ha]]),[(0,.031),(.05,.029),(.12,.0245),(.17,.0235),(.3,.026)],None)
    return bone,g,param,skin,L
def armMesh(M,sh,el,wr,ha,side,body,fist):
    bone,g,param,skin,L=arm(sh,el,wr,ha,side); lo=bone.min(0)-.08; hi=bone.max(0)+.08; V,N,T=surface(g,lo,hi,.0094); d,s,q=param(V)
    ax=np.gradient(bone,axis=0); ax/=np.linalg.norm(ax,axis=1,keepdims=True); e0=np.cross(ax.mean(0),[0,0,1.]); e0/=np.linalg.norm(e0); e1=np.cross(ax.mean(0),e0); e1/=np.linalg.norm(e1)
    pr=round(2*np.pi*.046/TILE); s=param.along(V,s); k=np.clip(-s/.05,0,1); uv=np.stack([(np.arctan2(q@e1,q@e0)/(2*np.pi)+.5)*pr,-s/TILE],-1); f_all=lambda p:np.minimum(g(p),body(p)) if body else g(p); A=ao(V,N,f_all); V,N,uv,T=wrapU(V,N,T,uv,pr); A=np.concatenate([A,ao(V[len(A):],N[len(A):],f_all)]) if len(V)>len(A) else A
    M.add(V,N,T,uv,KNIT,A,'knit',.10)
    h=lambda p:smin(skin(p),fist(p),.014); lo=np.minimum(np.array(wr),np.array(ha))-.10; hi=np.maximum(np.array(wr),np.array(ha))+.10; lo=np.minimum(lo,bone[-5]-.04); hi=np.maximum(hi,bone[-5]+.04); V,N,T=surface(h,lo,hi,.0062); both=lambda p:np.minimum(h(p),g(p)); V2,N2,T2=trim(V,N,T,lambda v:g(v)>-.010); M.add(V2,N2,T2,V2[:,[0,1]]*4,SKIN,ao(V2,N2,both,(.006,.014,.03)),'skin',.55)
    return g
# 右手（畫面的右邊）：拿湯勺。左手：扶在檯面上
RS,RE,RW,RH=(-.150,.360,.018),(-.232,.150,.128),(-.128,.262,.330),(-.100,.290,.378)
LS,LE,LW,LH=(.150,.360,.018),(.232,.138,.070),(.196,.062,.232),(.186,.030,.292)
def fistR(p):
    c=np.array(RH); d=ell(p,c,(.027,.034,.030)); u=np.array([-.41,.71,-.57]); u=u/np.linalg.norm(u)               # 手指繞著勺柄
    for i in range(4): q=c+np.array([.010,.0,.016])+u*(-.026+i*.0165); d=smin(d,cap(p,q+np.array([-.020,-.004,.012]),q+np.array([.018,.002,.002]),.0088,.0080),.007)
    return smin(d,cap(p,c+np.array([-.008,.018,-.012]),c+np.array([.016,.040,.010]),.0100,.0085),.010)
def fistL(p):
    c=np.array(LH); d=ell(p,c+np.array([0,-.004,.010]),(.036,.0155,.040))
    for i in range(4): q=c+np.array([-.027+i*.018,-.012,.040]); d=smin(d,cap(p,q,q+np.array([(i-1.5)*.004,-.010,.050-abs(i-1.4)*.007]),.0090,.0072),.008)
    return smin(d,cap(p,c+np.array([-.030,-.010,.010]),c+np.array([-.052,-.018,.046]),.0098,.0080),.010)
gR=arm(RS,RE,RW,RH,-1)[1]; gL=arm(LS,LE,LW,LH,1)[1]
body=lambda p:np.minimum(np.minimum(torso(p),gR(p)),gL(p)); A=ao(V,N,body); M.add(V,N,T,uv,KNIT,A,'knit',.10)

# ---------- 領口 ----------
def ring(p,c,r,t,h):
    q=p-np.array(c); rr=np.sqrt(q[...,0]**2+(q[...,2]*1.06)**2); return np.sqrt((rr-r)**2+(q[...,1]*t/h)**2)-t
collar=lambda p:ring(p,(0,.4400,.0165),.0545,.0135,.021)+.0008*np.cos(np.arctan2(p[...,0],p[...,2])*44)
V,N,T=surface(collar,(-.09,.40,-.07),(.09,.48,.10),.0065); th=np.arctan2(V[:,0],V[:,2]-.0165); uv=np.stack([(th/(2*np.pi)+.5)*4,V[:,1]/TILE],-1); V,N,uv,T=wrapU(V,N,T,uv,4); M.add(V,N,T,uv,KNIT,ao(V,N,lambda p:np.minimum(collar(p),torso(p)),(.006,.015,.03)),'knit',.10)

# ---------- 褲子與鞋 ----------
def legs(p):
    d=9*np.ones(p.shape[:-1])
    for s in(-1,1): d=np.minimum(d,cap(p,(s*.082,-.12,0),(s*.090,-.52,.004),.082,.062)); d=smin(d,cap(p,(s*.090,-.52,.004),(s*.094,-.835,-.004),.061,.058),.03)
    d=smin(d,ell(p,(0,-.10,0),(.160,.10,.108)),.06); d=smax(d,-.838-p[...,1],.01); return d-.0035*noise(p*np.array([1,.7,1]),13)
V,N,T=surface(legs,(-.22,-.88,-.17),(.22,.02,.17),.0135); V,N,T=trim(V,N,T,lambda v:v[:,1]<-.05); M.add(V,N,T,np.stack([np.arctan2(V[:,0],V[:,2])*.5,V[:,1]*3],-1),DARK,ao(V,N,legs),'linen',.0)
def shoes(p): return np.minimum(*[smax(ell(p,(s*.096,-.872,.040),(.046,.040,.122)),-.897-p[...,1],.006) for s in(-1,1)])
V,N,T=surface(shoes,(-.17,-.91,-.12),(.17,-.81,.19),.0105); M.add(V,N,T,V[:,[0,2]]*5,(.05,.04,.035),ao(V,N,lambda p:np.minimum(shoes(p),legs(p))),'linen')

# ---------- 圍裙：裙片從兩側包到後面，背後交叉的帶子，腰上一個結 ----------
def skirt0(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; a=interp(y,[-.60,-.30,-.02,.05,WAIST+.03],[.205,.192,.178,.160,.150]); b=interp(y,[-.60,-.30,-.02,.05,WAIST+.03],[.150,.140,.126,.113,.106]); th=np.arctan2(x,-z); w=np.clip((WAIST-y)/.5,0,1)
    r=np.sqrt((x/a)**2+(z/b)**2)+1e-9; return (r-1)*np.minimum(a,b)-w*.010*np.cos(th*9+1.5*np.sin(th*2+1))-.0025*noise(p,12)*np.clip(w*4,0,1),th
def skirtP(th,y):   # 單層的布：從背後的開口繞到前面，再繞回來
    a=interp(y,[-.60,-.30,-.02,.05,WAIST+.03],[.212,.196,.180,.161,.150]); b=interp(y,[-.60,-.30,-.02,.05,WAIST+.03],[.156,.144,.128,.114,.106]); w=np.clip((WAIST-y)/.5,0,1); p=np.stack([np.sin(th),0*th,-np.cos(th)],-1)
    r=1+w*.075*np.cos(th*9+1.5*np.sin(th*2+1)+y*1.5)+np.clip(w*6,0,1)*.022*np.cos(th*23+4*np.sin(th*3)); q=np.stack([np.sin(th)*a*r,y,-np.cos(th)*b*r],-1); return q+np.stack([np.sin(th),0*th,-np.cos(th)],-1)*(.0040*noise(q,11)*np.clip(w*5,0,1))[...,None]
nu,nv=88,26; U,W=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); yy=WAIST+.012-(W**1.05)*.655; gap=.21+.33*np.clip((WAIST-yy)/.6,0,1); TH=gap+(2*np.pi-2*gap)*U; yy=yy+.010*np.cos(TH*3)*W; G=skirtP(TH,yy)
du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); Nn=np.cross(dv,du); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True); 
if (Nn[...,0]*np.sin(TH)-Nn[...,2]*np.cos(TH)).mean()<0: Nn=-Nn
V=G.reshape(-1,3); N=Nn.reshape(-1,3); i=np.arange((nv-1)*nu).reshape(nv-1,nu)[:,:-1].ravel(); T=np.concatenate([np.stack([i,i+1,i+nu+1],-1),np.stack([i,i+nu+1,i+nu],-1)]); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]
M.add(V,N,T,np.stack([TH.ravel()*.95,V[:,1]*5.5],-1),LINEN,ao(V,N,lambda p:np.minimum(legs(p),torso(p)+.004),(.02,.05,.09)),'linen',.18)
print('圍裙帶')
def ribbon(path,wid,nrm,thick=.0022):
    """沿著一條線的布帶：path 中心點，nrm 布面朝哪裡"""
    path=np.array(path,float); nrm=np.array(nrm,float); nrm/=np.linalg.norm(nrm,axis=1,keepdims=True); t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); s=np.cross(t,nrm); s/=np.linalg.norm(s,axis=1,keepdims=True); w=np.broadcast_to(np.array(wid,float),(len(path),)); prof=[(-1,0,-1,0),(-.96,1,-.5,.8),(-.4,1.15,0,1),(.4,1.15,0,1),(.96,1,.5,.8),(1,0,1,0),(.96,-1,.5,-.8),(-.96,-1,-.5,-.8)]
    V=[];N=[];U=[]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))])
    for i in range(len(path)):
        for a,b,na,nb in prof: V.append(path[i]+s[i]*a*w[i]/2+nrm[i]*b*thick); n=s[i]*na+nrm[i]*nb; N.append(n/np.linalg.norm(n)); U.append((a*w[i]/2*5.5,L[i]*5.5))
    k=len(prof); T=[]
    for i in range(len(path)-1):
        for j in range(k): a,b=i*k+j,i*k+(j+1)%k; T+=[(a,b,b+k),(a,b+k,a+k)]
    for e,o in((0,1),((len(path)-1)*k,-1)):
        for j in range(1,k-1): T.append((e,e+j+1,e+j) if o>0 else (e,e+j,e+j+1))
    V=np.array(V);N=np.array(N);T=np.array(T); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]; return V,N,T,np.array(U)
def onto(p,f,off):   # 把點推到身體表面外面一點
    p=np.array(p,float)
    for _ in range(12):
        g=np.stack([f(p+np.eye(3)[k]*.002)-f(p-np.eye(3)[k]*.002) for k in range(3)],-1)/.004; p=p-g*((f(p)-off)/np.maximum((g*g).sum(-1),.2))[:,None]
    g=np.stack([f(p+np.eye(3)[k]*.006)-f(p-np.eye(3)[k]*.006) for k in range(3)],-1); return p,g/np.linalg.norm(g,axis=1,keepdims=True)
def strap(M,pts,wid,off,sm=2,uvw=5.5,seg=40):
    P=np.array(pts,float); t=np.linspace(0,1,len(P)); q=np.linspace(0,1,seg); C=np.stack([interp(q,t,P[:,k]) for k in range(3)],-1); C,n=onto(C,lambda p:torso0(p)[0]-.004,off)
    for _ in range(sm*3): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4; n[1:-1]=(n[:-2]+2*n[1:-1]+n[2:])/4
    V,N,T,U=ribbon(C,wid,n); M.add(V,N,T,U,LINEN,ao(V,N,lambda p:torso(p),(.008,.02,.05)),'linen',.18)
for i,s in enumerate((-1,1)): strap(M,[(s*.070,.250,.125),(s*.078,.330,.115),(s*.086,.400,.078),(s*.092,.440,.015),(s*.080,.385,-.075),(s*.030,.300,-.12),(-s*.040,.205,-.12),(-s*.100,WAIST+.004,-.075)],.034,.0045+i*.0034)
W0=np.linspace(-np.pi*.985,np.pi*.985,40); strap(M,[(np.sin(t)*.145,WAIST-.006+.004*abs(t)/np.pi,-np.cos(t)*.11+.004) for t in W0],.030,.0125,1,5.5,96)
B=np.array([0,WAIST-.008,-.1165]); K=[]
for s in(-1,1):
    a=np.linspace(0,2*np.pi,30); r=np.sin(a/2)**.75; lx=s*(.004+.066*np.sin(a/2)**1.15); ly=-.010*np.sin(a/2)-.017*np.sin(a)-.018*np.sin(a/2)**3; lz=-.006-.014*np.sin(a/2)-.013*np.sin(a)*s*0-.010*np.cos(a)*np.sin(a/2)
    C=B+np.stack([lx,ly,lz],-1); K.append((C,np.stack([.15*s*np.cos(a),np.cos(a)*.9+.0,-np.sin(a)*.5-.55],-1),.024))
    u=np.linspace(0,1,24); C=B+np.stack([s*(.006+.040*u+.010*np.sin(u*5+s)),-.004-.175*u-.004*np.sin(u*7),-.008-.010*np.sin(u*np.pi)-.004*np.sin(u*9+s)],-1); K.append((C,np.stack([.35*np.sin(u*6+s*1.3),0*u+.05,-np.ones_like(u)],-1),.023+.002*u))
for C,n,w in K: V,N,T,U=ribbon(C,w,n,.0014); M.add(V,N,T,U,LINEN,np.clip(.72+.28*((V[:,2]<-.125)),0,1),'linen',.22)
knot=lambda p:ell(p,B+np.array([0,-.004,-.008]),(.0135,.0150,.0105))-.0010*np.sin(p[...,0]*500)
V,N,T=surface(knot,B-.03,B+.03,.0045); M.add(V,N,T,V[:,[0,1]]*5.5,LINEN,ao(V,N,lambda p:np.minimum(knot(p),torso(p)),(.005,.012)),'linen',.18)
M.save('cook')

# ==================== 頭 ====================
print('頭')
HC=np.array([0,.583,.020])
def hair(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; q=p-HC; th=np.arctan2(q[...,0],-q[...,2])
    d=ell(p,HC+np.array([0,.012,-.004]),(.0905,.1060,.1020))
    a=interp(y,[.470,.500,.540,.590,.64],[.0850,.0925,.0935,.0900,.080]); b=interp(y,[.470,.500,.540,.590,.64],[.0800,.0870,.0930,.0980,.090]); r=np.sqrt((q[...,0]/a)**2+((q[...,2]+.004)/b)**2)+1e-9; c=(r-1)*np.minimum(a,b); c=smax(c,.4870+.006*np.cos(th)-.010*np.clip(np.abs(th)-1.2,0,1)-y,.018); c=smax(c,y-.60,.05); d=smin(d,c,.02)
    # 臉的位置挖空
    face=ell(p,(0,.555,.125),(.068,.110,.062)); d=smax(d,-face,.018)
    # 一束一束的頭髮：從頭頂的旋往下流
    w=th+.10*np.sin(y*22+1)+.05*noise(p,9); k=np.clip((.695-y)/.05,0,1); s=.0011*np.sin(w*11+1.6*noise(p,6))+.0009*np.sin(w*23+2.4*noise(p,8))+.0005*np.sin(w*47+3*noise(p,10)); d=d-s*k-.0016*noise(p*np.array([1,.45,1]),12)*k
    tip=np.exp(-((y-.492)/.016)**2); return d-tip*.0024*np.sin(w*19+3*noise(p,7))
V,N,T=surface(hair,(-.13,.45,-.13),(.13,.72,.15),.0070); q=V-HC; th=np.arctan2(q[:,0],q[:,2]); uv=np.stack([(th/(2*np.pi)+.5)*3,V[:,1]/.20],-1)
top=np.clip((V[:,1]-.655)/.03,0,1); H=Model(); V,N,uv,T=wrapU(V,N,T,uv,3)
skull=lambda p:np.minimum(smin(ell(p,(0,.560,.030),(.070,.092,.080)),cap(p,(0,.545,.010),(0,.440,.006),.044,.050),.02),1e9)
hv=lambda p:np.minimum(hair(p),skull(p)); H.add(V,N,T,uv,HAIR,ao(V,N,hv,(.006,.014,.03,.06)),'hair',.0)
V,N,T=surface(skull,(-.10,.42,-.09),(.10,.67,.13),.0085); V,N,T=trim(V,N,T,lambda v:(hair(v)>-.012)&(v[:,1]>.425)); H.add(V,N,T,V[:,[0,1]]*4,SKIN,ao(V,N,lambda p:np.minimum(hv(p),torso(p)),(.008,.02,.05)),'skin',.55)
H.save('cookhead')
