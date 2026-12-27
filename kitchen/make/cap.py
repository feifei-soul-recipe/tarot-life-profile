"""面對門的頭：低著頭，戴一頂洗舊的棒球帽。python3 cap.py（輸出 cookfhead.json）。
臉不用頭髮遮，用帽簷遮：眼睛一直在帽簷後面，只露出一點下巴，看不出是誰。
帽子是一片一片縫的：六片帽身、一顆頂扣、彎的帽簷，正面繡「22」（門牌、桌號）。"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sdf import *
src=open(os.path.join(HERE,'cook.py'),encoding='utf8').read(); i=src.index('KNIT=('); exec(src[i:src.index('M=Model(); R0=None',i)])      # 身體的形狀：脖子附近的陰影要用
SKIN=np.array((.62,.40,.29)); HAIR=np.array((.066,.045,.034)); HC=np.array([0,.583,.020]); LIN=np.array((.371,.325,.250))                    # LIN：布的貼圖平均顏色
CLOTH=np.array([float(v) for v in os.environ.get('CLOTH','.150,.200,.250').split(',')]); THREAD=np.array((.80,.72,.56)); X=lambda p:np.stack([np.abs(p[...,0]),p[...,1],p[...,2]],-1)
sm=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1)); nzr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)

# ==================== 帽子的尺寸 ====================
Z0,A,B,ZT=.006,.0885,.1030,-.002; FRONT,TOP=.6170,.7025; ARC=.150; TM=np.radians(67)             # 帽圍的中心、左右和前後半徑；帽子前緣、最高點；帽簷彎的弧度、佔多寬
def arch(x): x=np.clip(np.abs(x),0,.120); return ARC-np.sqrt(ARC**2-x**2)
def rim(th): s=np.abs(th); return FRONT-arch(A*np.sin(np.minimum(s,TM)))-.005*sm((s-TM)/(np.pi-TM))                                                # 帽緣：前面跟著帽簷彎，後面低一點
SEAM=np.radians(60); FULL=.60                                                     # FULL 越小，帽頂越圓、越不尖
def crown(th,ph):
    """th 從正前方量，ph 0 帽緣、90 度帽頂"""
    y0=rim(th); c=np.cos(ph)**FULL; h=np.sin(ph)**1.06; fr=np.clip(np.cos(th),0,1); x=A*c*np.sin(th); z=Z0+(ZT-Z0)*h+B*c*np.cos(th)-.006*fr*np.sin(ph*2)*0; y=y0+(TOP-y0)*h
    return np.stack([x,y,z],-1)
def capd(p):    # 大概的帽子，只用來算陰影和壓住頭髮
    x,y,z=p[...,0],p[...,1],p[...,2]; th=np.arctan2(x,z-Z0); d=ell(p,(0,.602,Z0-.002),(A,TOP-.602,B)); return smax(d,rim(th)-.002-y,.004)
def brimY(x,z,dep): return FRONT-.0010-arch(x)-np.tan(np.radians(9))*dep-.9*dep*dep
def brimd(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; r=np.sqrt((x/A)**2+((z-Z0)/B)**2); dep=np.clip(np.hypot(x,z-Z0)-np.hypot(x,z-Z0)/np.maximum(r,1e-6),0,.08); d=np.abs(y-brimY(x,z,dep))*.93-.0015
    out=np.maximum(np.abs(x)-.092,(np.hypot(x*.80,z-.062)-.112)); return np.maximum(np.maximum(d,out),(Z0+B*np.cos(TM))-z)

# ==================== 臉、頭髮 ====================
def skull(p):
    q=X(p); d=ell(p,(0,.602,.008),(.0730,.0860,.0920)); d=smin(d,ell(p,(0,.5480,.0400),(.0550,.0690,.0600)),.030)                  # 頭骨、下半臉
    d=smin(d,cap(q,(.0340,.5180,.0260),(.0080,.4985,.0760),.0165,.0140),.024); d=smin(d,ell(p,(0,.4950,.0815),(.0130,.0110,.0120)),.018)        # 下顎線、下巴
    d=smin(d,sph(q,(.0330,.5470,.0660),.0250),.026)                                                                                   # 臉頰
    d=smax(d,-ell(q,(.0285,.5830,.1080),(.0185,.0125,.0150)),.012); d=smin(d,ell(q,(.0290,.5800,.0845),(.0150,.0100,.0115)),.006)              # 眼窩、垂下來的眼皮
    n=smin(cap(p,(0,.5880,.0945),(0,.5570,.1120),.0062,.0088),sph(p,(0,.5520,.1150),.0092),.008); n=smin(n,sph(q,(.0095,.5490,.1040),.0066),.006); d=smin(d,n,.011)   # 鼻子
    d=smin(d,ell(p,(0,.5270,.0935),(.0245,.0170,.0120)),.012)                                                                          # 嘴巴那一塊
    bow=.5262+q[...,0]*.06; up=ell(q,(.0055,.5300,.1035),(.0150,.0042,.0060)); lo=ell(p,(0,.5205,.1030),(.0150,.0050,.0062)); d=smin(d,np.minimum(up,lo),.0035); d=d+.0009*np.exp(-((p[...,1]-bow)/.0016)**2)*np.clip((.0225-q[...,0])/.006,0,1)*(p[...,2]>.085)   # 嘴唇，嘴角平平的
    return smin(d,cap(p,(0,.545,.004),(0,.440,.006),.0440,.0500),.020)
def hair(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; q=p-HC; drop=np.clip(.600-y,0,.12); zz=z-.20*drop*np.clip((z+.02)/.06,0,1)                                    # 低頭的時候，兩側的頭髮往前垂一點
    th=np.arctan2(q[...,0],-(zz-HC[2])); a=interp(y,[.470,.500,.540,.590,.64],[.0830,.0925,.0950,.0890,.080]); b=interp(y,[.470,.500,.540,.590,.64],[.0790,.0880,.0930,.0960,.088]); r=np.sqrt((q[...,0]/a)**2+((zz-HC[2]+.004)/b)**2)+1e-9
    d=(r-1)*np.minimum(a,b); d=smax(d,.4870+.006*np.cos(th)-.012*np.clip(np.abs(th)-1.2,0,1)-y,.018); d=smax(d,y-.640,.02)
    # 帽子壓住的地方收進去，帽緣以下再蓬出來
    tf=np.arctan2(x,z-Z0); R=np.sqrt((x/A)**2+((z-Z0)/B)**2)+1e-9; lim=(R-1)*A+.0085-np.clip((rim(tf)+.001-y)*.60,0,.0165); d=smax(smax(d,lim,.005),y-(rim(tf)+.010),.004)
    face=smax(ell(p,(0,.550,.128),(.0665,.130,.066)),-1e3+0*x,.01); d=smax(d,-face,.012)                                                  # 臉露出來，兩側的頭髮順著臉頰
    w=th+.10*np.sin(y*22+1)+.05*noise(p,9); s=.0013*np.sin(w*11+1.6*noise(p,6))+.0011*np.sin(w*23+2.4*noise(p,8))+.0007*np.sin(w*47+3*noise(p,10)); d=d-s-.0016*noise(p*np.array([1,.45,1]),12)
    tip=np.exp(-((y-.494)/.018)**2); return d-tip*.0030*np.sin(w*19+3*noise(p,7))
hv=lambda p:np.minimum(np.minimum(hair(p),skull(p)),np.minimum(capd(p),brimd(p))); H=Model()

print('臉、頭髮')
V,N,T=surface(hair,(-.13,.45,-.13),(.13,.66,.16),.0056); q=V-HC; th=np.arctan2(q[:,0],q[:,2]); uv=np.stack([(th/(2*np.pi)+.5)*3,V[:,1]/.20],-1); V,N,uv,T=wrapU(V,N,T,uv,3); H.add(V,N,T,uv,HAIR,ao(V,N,hv,(.006,.014,.03,.06)),'hair',.0)
V,N,T=surface(skull,(-.10,.42,-.09),(.10,.71,.14),.0046); V,N,T=trim(V,N,T,lambda v:(hair(v)>-.010)&(v[:,1]>.425)&(v[:,1]<.606))
lip=np.clip(1.25-np.sqrt((V[:,0]/.0185)**2+((V[:,1]-.5255)/.0095)**2),0,1)*(V[:,2]>.090); c=np.tile(SKIN,(len(V),1))*(1-lip[:,None]*np.array([.02,.13,.12])); shade=1-.72*sm((V[:,1]-.512)/.050)*np.clip((V[:,2]-.02)/.04,0,1); H.add(V,N,T,V[:,[0,1]]*4,c*shade[:,None]*float(os.environ.get('TONE','.74')),ao(V,N,lambda p:np.minimum(hv(p),torso(p)),(.006,.014,.03,.06)),'skin',.45)

# ==================== 縫帽子 ====================
print('帽子')
PARTS=[]
def flush():
    n=0; A_=[]
    for V,N,T,uv,c_,a_ in PARTS: A_.append((V,N,T+n,uv,np.broadcast_to(c_,V.shape),np.broadcast_to(a_,(len(V),)))); n+=len(V)
    V,N,T,uv,c_,a_=(np.concatenate(q) for q in zip(*A_)); H.add(V,N,T,uv,c_,a_,'linen',.10)
def grid(G,Nn,uv,rgb,a,tex='linen',sss=.10):
    nv,nu=G.shape[:2]; V=G.reshape(-1,3); N=Nn.reshape(-1,3); k=np.arange((nv-1)*nu).reshape(nv-1,nu)[:,:-1].ravel(); T=np.concatenate([np.stack([k,k+1,k+nu+1],-1),np.stack([k,k+nu+1,k+nu],-1)])
    ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1); T=T[ar>1e-10]; fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]; PARTS.append((V,N,T,uv.reshape(-1,2),np.broadcast_to(rgb,G.shape).reshape(-1,3)/LIN,np.clip(a,0,1).ravel()))
def fd(f,u,v,e=(2e-3,2e-3),out=None):   # 直接從公式算法線，縫線才會俐落
    a=(f(u+e[0],v)-f(u-e[0],v)); b=(f(u,v+e[1])-f(u,v-e[1])); n=nzr(np.cross(a,b)); return np.where((n*out).sum(-1,keepdims=True)<0,-n,n)
UVS=11.
def shell(th,ph,mid):
    """帽身：每一片在縫線的地方往下陷，縫份疊起來的地方高一點；軟布，不會很挺"""
    p=crown(th,ph); c=nzr(np.stack([np.sin(th)*np.cos(ph)/A,np.sin(ph)*1.1/.100,np.cos(th)*np.cos(ph)/B],-1)); rl=np.maximum(np.cos(ph)**FULL*.095,.004); s=(SEAM/2-np.abs(th-mid))*rl
    e=-.0030*np.exp(-s/.0085)+.0008*sm((.0046-s)/.0010)-.0006*np.exp(-((s-.0034)/.0006)**2)
    soft=np.clip(s/.012,0,1); lowp=np.sin(np.clip(ph,0,np.pi/2)*2); e=e+(.0022*noise(p*np.array([1,.55,1]),26)+.0010*noise(p*np.array([1,.8,1]),52))*(.35+.65*soft)*(.25+.75*lowp)
    e=e-.0040*np.exp(-((np.abs(th)-1.30)/.32)**2-((ph-.50)/.22)**2)-.0022*np.exp(-((np.abs(th)-.62)/.16)**2-((ph-.92)/.20)**2)                                # 兩側、前面兩片上緣塌一點
    return p+c*e[...,None],s
nu,nv=25,38; tt=(1-np.cos(np.linspace(0,np.pi,nu)))/2*.75+np.linspace(0,1,nu)*.25; pp=(np.linspace(0,1,nv)**1.15)*(np.pi/2-.012)
for k in range(-3,3):
    th,ph=np.meshgrid(k*SEAM+tt*SEAM,pp); mid=(k+.5)*SEAM; eps=1e-3; th=np.clip(th,k*SEAM+eps*.2,(k+1)*SEAM-eps*.2); f=lambda t,p_:shell(np.clip(t,k*SEAM,(k+1)*SEAM),np.clip(p_,0,np.pi/2-.004),mid)[0]; G,s=shell(th,ph,mid); cen=np.array((0,.625,Z0)); n=fd(f,th,ph,(1.2e-3,4e-3),nzr(G-cen))
    rl=np.cos(ph)**FULL*.095; L=np.concatenate([np.zeros((1,nu)),np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=-1),axis=0)]); uv=np.stack([(th-mid)*rl*UVS+k*.37,L*UVS+k*.21],-1)
    worn=np.exp(-((s-.0012)/.0016)**2)*.55+np.exp(-((L)/.0030)**2)*.5; fade=.10*noise(G,30)+.05*noise(G,80); col=CLOTH*(1+fade)[...,None]*(1-.0*worn[...,None])+(worn*.10)[...,None]*np.array((1.,.95,.85)); stitch=np.exp(-((s-.0034)/.0005)**2)*(.5+.5*np.sign(np.sin(L*2*np.pi/.0032))); col=col+(stitch*.10)[...,None]*THREAD
    front=np.clip(np.cos(th),0,1)*(np.abs(th)<TM); a=1-.40*np.exp(-L/.010)*front-.25*np.exp(-s/.0028); grid(G,n,uv,col,a)
# 透氣孔：每一片一個，繡一圈線
def tube(path,nrm,rad,rgb,a=1.,flat=.6,bump=None,m=7,tex='linen',closed=False):
    path=np.array(path); nrm=nzr(np.array(nrm)); t=(np.roll(path,-1,0)-np.roll(path,1,0)) if closed else np.gradient(path,axis=0); t=nzr(t); sd=nzr(np.cross(t,nrm)); r=np.broadcast_to(rad,(len(path),)) if bump is None else rad*bump; w=np.linspace(0,2*np.pi,m)
    G=path[:,None]+sd[:,None]*(np.cos(w)*1.)[None,:,None]*r[:,None,None]+nrm[:,None]*(np.sin(w)*flat)[None,:,None]*r[:,None,None]; n=nzr(sd[:,None]*np.cos(w)[None,:,None]*flat+nrm[:,None]*np.sin(w)[None,:,None])
    if closed: G=np.concatenate([G,G[:1]]); n=np.concatenate([n,n[:1]])
    l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G[:,0],axis=0),axis=-1))]); uv=np.stack([np.broadcast_to(w/6*.004*UVS,G.shape[:2]),np.broadcast_to(l[:,None]*UVS*2,G.shape[:2])],-1); grid(G,n,uv,rgb,np.full(G.shape[:2],a),tex)
for k in range(-3,3):
    mid=(k+.5)*SEAM; ph0=1.02; a_=np.linspace(0,2*np.pi,15)[:-1]; rl=np.cos(ph0)**.70*.095; dl=.075; P=[shell(np.array(mid+np.cos(t)*.0034/rl),np.array(ph0+np.sin(t)*.0034/dl),mid)[0] for t in a_]; P=np.array(P); c0=P.mean(0); n0=nzr(np.cross(P[4]-c0,P[0]-c0)); n0=n0 if n0@(c0-np.array((0,.62,Z0)))>0 else -n0; tube(P+n0*.0003,np.tile(n0,(len(P),1)),.0012,CLOTH*1.25+.02,1.,.7,closed=True); w=np.linspace(0,2*np.pi,11); G=c0+n0*.0001+np.stack([np.zeros((11,3)),(P[np.linspace(0,13.99,11).astype(int)]-c0)*.72]); grid(G,np.broadcast_to(n0,G.shape),np.zeros(G.shape[:2]+(2,)),np.array((.012,.012,.014)),np.full(G.shape[:2],.5))
# 頂扣
tp=crown(np.array(0.),np.array(np.pi/2-.004)); btn=lambda p:ell(p,tp+np.array((0,-.0008,0)),(.0082,.0046,.0082)); V,N,T=surface(btn,tp-.013,tp+.013,.0022); PARTS.append((V,N,T,V[:,[0,2]]*UVS,CLOTH*1.12/LIN,np.clip((V[:,1]-tp[1]+.0045)/.0045,.55,1)))

# 帽簷：先畫平面的形狀，再照弧度彎下去；上面一圈一圈的車線
IN=lambda u:(A*np.sin(u*TM),Z0+B*np.cos(u*TM)); XE,ZE=A*np.sin(TM),Z0+B*np.cos(TM)
def brim(u,v,off=0.):
    x0,z0=IN(u); ps=np.clip(u,-1,1)*np.pi/2; x1=.0945*np.sin(ps)-(.0945-XE)*np.sign(u)*np.abs(u)**10; z1=ZE+(.1790-ZE)*np.maximum(np.cos(ps),0)**.60; x=x0*.985+(x1-x0*.985)*v; z=(z0-.0015)+(z1-z0+.0015)*v; dep=np.hypot(x1-x0,z1-z0)*np.clip(v,0,1); y=brimY(x,z,dep)+.0006*noise(np.stack([x,0*x,z],-1),24)
    p=np.stack([x,y+off,z],-1); return p,dep
ROWS=(.13,.25,.37,.49,.61,.73,.85)
def topf(u,v):
    p,dep=brim(u,v); e=0*v
    for r in ROWS: e=e-.0007*np.exp(-((v-r)/.011)**2)
    e=e-.0018*np.clip((v-.955)/.045,0,1)**2; p=p.copy(); p[...,1]+=e; return p
nu,nv=73,68; uu,vv=np.meshgrid(np.sin(np.linspace(-1,1,nu)*np.pi/2)*.55+np.linspace(-1,1,nu)*.45,np.linspace(0,1,nv)); G=topf(uu,vv); n=fd(lambda a,b:topf(np.clip(a,-1,1),np.clip(b,0,1)),uu,vv,(3e-3,4e-3),np.array((0,1.,0))); dep=brim(uu,vv)[1]
bad=~np.isfinite(n).all(-1)|(np.abs(np.linalg.norm(n,axis=-1)-1)>.01); n[bad]=(0,1,0); edge=np.exp(-((1-vv)/.05)**2); row=sum(np.exp(-((vv-r)/.007)**2) for r in ROWS)*(.5+.5*np.sign(np.sin(uu*88))); col=CLOTH*(1+.10*noise(G,30)+.05*noise(G,80))[...,None]*1.02+(edge*.045+row*.045)[...,None]*np.array((1.,.93,.80)); grid(G,n,np.stack([G[...,0]*UVS,G[...,2]*UVS],-1),col,1-.45*np.exp(-dep/.011))
uu,vv=np.meshgrid(np.linspace(-1,1,41),np.linspace(0,1,9)); G=brim(uu,vv,-.0032)[0]; grid(G,np.broadcast_to(np.array((0,-1.,0)),G.shape),np.stack([G[...,0]*UVS,G[...,2]*UVS],-1),CLOTH*.75,np.full(G.shape[:2],.62))
u=np.sin(np.linspace(-1,1,73)*np.pi/2)*.55+np.linspace(-1,1,73)*.45; P=brim(u,np.ones(73),-.0017)[0]; o=nzr(P-np.array((0,P[:,1].mean(),.04))); tube(P,o,.0019,CLOTH*1.10+np.array((.040,.037,.031)),1.,1.,m=9)                     # 帽簷的邊，磨得比較白
# 帽身和帽簷交界：一條細滾邊
P=np.array([shell(np.array(t),np.array(.012),(np.floor(np.clip(t,-3.1,3.1)/SEAM)+.5)*SEAM)[0] for t in np.linspace(-TM,TM,49)]); tube(P,nzr(P-np.array((0,.60,Z0))),.0013,CLOTH*.9,.62,1.,m=6)

# 正面繡「22」：跟門牌、桌號同一個號碼。一針一針的粗線，中間的縫線剛好在兩個字中間
DH,DW,GAP,PH=.0200,.0126,.0052,.50; a_=np.radians(np.linspace(172,-32,26)); two=np.stack([.31+.29*np.cos(a_),.69+.31*np.sin(a_)],-1); t=np.linspace(0,1,14)[1:,None]; e=two[-1]; two=np.concatenate([two,(1-t)**2*e+2*t*(1-t)*np.array((.40,.30))+t*t*np.array((.015,.0)),np.stack([np.linspace(.015,.62,12)[1:],np.zeros(11)],-1)])      # 「2」的筆順
vl=np.linalg.norm(crown(np.array(0.),np.array(PH+.01))-crown(np.array(0.),np.array(PH-.01)))/.02
for x0 in (-GAP/2-DW,GAP/2):
    P=[];Q=[]
    for sx,sy in two:
        dx,dy=x0+sx/.62*DW,(sy-.5)*DH; ph=PH+dy/vl; th=dx/(np.cos(ph)**FULL*B); k=np.floor(th/SEAM); P.append(shell(np.array(th),np.array(ph),(k+.5)*SEAM)[0]); Q.append(np.array((np.sin(th)*np.cos(ph)/A,np.sin(ph)*1.1/.100,np.cos(th)*np.cos(ph)/B)))
    P=np.array(P); Q=nzr(np.array(Q)); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); ln=np.linspace(0,l[-1],150); P=np.stack([np.interp(ln,l,P[:,k]) for k in range(3)],-1); Q=nzr(np.stack([np.interp(ln,l,Q[:,k]) for k in range(3)],-1)); end=np.clip(np.minimum(ln,l[-1]-ln)/.0014,.35,1)
    tube(P+Q*.0006,Q,.00170,THREAD*1.02,1.,.75,bump=(1+.10*np.cos(ln*2*np.pi/.0011))*end)
flush(); H.save('cookfhead')
