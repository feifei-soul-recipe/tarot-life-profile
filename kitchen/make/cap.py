"""面對門的頭：低著頭，戴一頂洗軟的棉布棒球帽和立體口罩。python3 capform.py 先算布怎麼塌，再 python3 cap.py（輸出 cookfhead.json、t/cap_*、t/mask_*）。
帽子是真的紙樣：六片縫起來，多出來的布自己往下垂；帽簷是一塊布板，照弧度彎下去。貼圖直接畫在紙樣上，所以縫線、車線、斜紋都在對的地方。
帽子正面繡「22」（門牌、桌號）。眼睛一直在帽簷後面，臉的下半戴口罩，看不出是誰。python3 cap.py bare 是不戴口罩的樣子。
脖子會照著身體的領口（cookf.json）收進去，所以衣服重做過，這支也要再跑一次。頭髮和臉在 caphead.py、口罩在 cover_mask.py，這支會自己接著跑。"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
if 'bare' not in sys.argv[1:]: [os.environ.setdefault(k,v) for k,v in dict(TUCK='80',SIDEX='.120',SIDEZ='1.383',CORX='.0700',CORZ='.0580',CHIN='.018',SSS='.22').items()]      # 戴口罩：鬢邊的頭髮收到耳朵後面，看得到耳帶和口罩的側邊
from capform import *
from flesh import raster, spread
from back import field, save
from PIL import Image
FACE=(sys.argv[1:] or ['mask'])[0]
src_=open(os.path.join(HERE,'cook.py'),encoding='utf8').read(); i_=src_.index('KNIT=('); exec(src_[i_:src_.index('M=Model(); R0=None',i_)])      # 身體的形狀：脖子附近的陰影要用
SKIN=np.array((.62,.40,.29)); CLOTH=np.array([float(v) for v in os.environ.get('CLOTH','.150,.200,.250').split(',')]); THREAD=np.array((.80,.72,.56)); LAMP=(.473,.745,.645); NECK=np.array((0,.46,0))
BOWR=D.euler(29,4,0); world=lambda v:(v-NECK)@BOWR.T+NECK
Z_=np.load(WEAR+os.environ.get('CAPSIM','cap')+'.npz'); CV,CT,CU,CS,CG,HIGH,SEAMV=(Z_[k] for k in('x','T','U','TS','TG','high','seam')); CV=CV.astype(float); STILL=float(Z_['still']) if 'still' in Z_.files else 0.; WR=ev('PUCKER',1-.78*STILL); WL=1-.55*STILL      # STILL：1 是圓圓的、沒有摺子，0 是洗軟了塌下來；縫線旁邊的小皺和布紋跟著收一點
H=Model(lambda V,N:(N[:,2]<-.30)&(V[:,2]<.005))

# ==================== 帽身：把模擬的布收整齊 ====================
def neighbours(T,n): e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); c=np.bincount(e[:,0],minlength=n); return lambda x:np.stack([np.bincount(e[:,0],x[e[:,1],k],n) for k in range(x.shape[1])],-1)/c[:,None]
def normals(V,T,out=None):
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); n=np.zeros_like(V); [np.add.at(n,T[:,k],f) for k in range(3)]; n=nzr(n); return n if out is None else np.where((n*out).sum(-1,keepdims=True)<0,-n,n)
nb=neighbours(CT,len(CV)); CEN=np.array((0,.600,Z0)); free=(HIGH>.03)[:,None]
for w in(.55,-.57)*(2 if STILL<.1 else 0): CV=CV+free*w*(nb(CV)-CV)                                                                # 去掉一格一格的小凹凸，不會縮小
topw=np.clip((HIGH-.90)/.10,0,1)[:,None]
for _ in range(40 if STILL<.1 else 0): CV=CV+topw*.5*(nb(CV)-CV)                                                                # 頂扣旁邊收圓
CN=normals(CV,CT,CV-CEN); lap=((CV-nb(CV))*CN).sum(-1); BUMP=lap.copy()
for _ in range(3): BUMP=nb(BUMP[:,None])[:,0]
BUMP=np.clip(BUMP/np.percentile(np.abs(BUMP[HIGH>.05]),92),-1,1)*(1-STILL)                                                 # 摺子的高處（正）和凹處（負）：高的地方洗得比較白
PX=lambda g:CU[CG==g].reshape(-1,2)

# ==================== 貼圖的排法（一張 1024）：每一片布照實際大小攤平 ====================
SZ=1024; REG={2:(5,5,3.1),3:(326,5,3.1),1:(648,5,1.75),4:(838,5,1.75),0:(648,306,1.15),5:(776,306,1.15)}; BRIM_AT=(5,522,3.25); PATCH=(660,700,350,310); SATIN=(660,540,354,50)
HALF={g:np.abs(PX(g)[:,0]).max() for g in range(6)}; HMAX=RL.max()*1.06
# 每一片自己有一份點（縫線上的點兩片各一份）
key=CT+CG[:,None]*len(CV); uq,first,inv=np.unique(key.ravel(),return_index=True,return_inverse=True); GT=inv.reshape(-1,3); vi=uq%len(CV); vg=uq//len(CV); gx,gy=CU.reshape(-1,2)[first].T; gs_=CS.ravel()[first]
o_=np.array([REG[g] for g in range(6)])[vg]; hf=np.array([HALF[g] for g in range(6)])[vg]; GUV=np.stack([(o_[:,0]+(gx+hf)*1000*o_[:,2])/SZ,(o_[:,1]+gy*1000*o_[:,2])/SZ],-1); GV,GN=CV[vi],CN[vi]
for g in range(6): print('  第',g,'片',round(HALF[g]*2000),'×',round(gy[vg==g].max()*1000),'毫米')

# ==================== 帽簷 ====================
S0=lambda u:ARC0*np.arcsin(A*np.sin(u*TM)/ARC0); ZI=lambda u:Z0+B*np.cos(u*TM); XE,ZE=S0(1.),ZI(1.); WIDE=ev('WIDE',.0965); TIP=Z0+B+BRIM_LEN
def flat(u,v):
    """還沒彎的帽簷：u 左右（-1 到 1）、v 從帽身到最外面；回傳平面上的位置和離帽身多遠"""
    ps=np.clip(u,-1,1)*np.pi/2; s0,z0=S0(u),ZI(u); s1=WIDE*np.sin(ps)-(WIDE-XE)*np.sign(u)*np.abs(u)**10; z1=ZE+(TIP-ZE)*np.maximum(np.cos(ps),0)**.62; return s0+(s1-s0)*v,z0+(z1-z0)*v,np.hypot(s1-s0,z1-z0)*v
def fold_(s,z,dep,off=0.):
    r=curl(dep); q=np.stack([s,0*s,z],-1); y=FRONT-.0012-r*(1-np.cos(s/r))-np.tan(TILT)*dep-SAG*dep*dep+.0009*noise(q,17)*sm(dep/.02); return np.stack([r*np.sin(s/r),y+off,z],-1)
def brim(u,v,off=0.): s,z,d=flat(u,v); return fold_(s,z,d,off)
nu,nv=81,34; uu=np.sin(np.linspace(-1,1,nu)*np.pi/2)*.55+np.linspace(-1,1,nu)*.45; uu,vv=np.meshgrid(uu,np.linspace(0,1,nv)); s_,z_,d_=flat(uu,vv); BG=fold_(s_,z_,d_); k=(np.arange(nv-1)[:,None]*nu+np.arange(nu-1)).ravel(); BT=np.concatenate([np.stack([k,k+1,k+nu+1],-1),np.stack([k,k+nu+1,k+nu],-1)]); BV=BG.reshape(-1,3); BV[:nu]+=nzr(BV[:nu]*(1,0,1)-(0,0,Z0))*(-.0030)+(0,.0010,0); BN=normals(BV,BT,np.array((0,1.,0)))
EDGE=np.stack(flat(np.linspace(-1,1,1200),np.ones(1200))[:2],-1); fp=np.stack([s_,z_],-1).reshape(-1,2); from scipy.spatial import cKDTree; bde=cKDTree(EDGE).query(fp)[0]; BUV=np.stack([(BRIM_AT[0]+(fp[:,0]+WIDE)*1000*BRIM_AT[2])/SZ,(BRIM_AT[1]+(fp[:,1]-ZE)*1000*BRIM_AT[2])/SZ],-1); print('  帽簷',round(WIDE*2000),'×',round((TIP-ZE)*1000),'毫米；貼圖用到',BUV.max(0)*SZ)

# ==================== 畫貼圖 ====================
print('貼圖'); ALB=np.zeros((SZ,SZ,3)); HGT=np.zeros((SZ,SZ)); ROU=np.full((SZ,SZ),.92); PPM=np.ones((SZ,SZ)); DONE=np.zeros((SZ,SZ),bool); g_=lambda x,w:np.exp(-(x/w)**2); rgT=np.random.default_rng(22)
LINE=rgT.normal(size=(2,4096))
def twill(x,y,fine=1.):
    """洗過的斜紋棉：一條一條斜的線，深色的線中間透出淺色的線。x、y 是布上的毫米"""
    p=1.55; a=(x+y+.10*np.sin(x*2.1+y*.7))/p; i=np.floor(a).astype(int); f=a-i; b=(x-y)/1.05+i*.5; j=np.floor(b).astype(int); e=b-j; up=np.sin(np.pi*f)**.8; seg=.72+.28*np.sin(np.pi*e)**.6; h=.055*up*seg; tone=WL*.050*LINE[0,i%4096]+.028*LINE[1,(i*7+j*131)%4096]; return h*fine,1+fine*(tone+.10*(up*seg-.62)),fine*np.clip(.55-up,0,1)
def dye(m,c,fade): return c*m[...,None]*(1+.42*fade)[...,None]+fade[...,None]*np.array((.040,.037,.033))              # 褪色：顏色淺一點、灰一點
def rows_(d,rs,w=.34,dep=.22): return sum(-dep*g_(d-r,w) for r in rs),sum(g_(d-r,.36) for r in rs)
def put(m,alb,h,ro,ppm): ALB[m]=alb; HGT[m]=h; ROU[m]=ro; PPM[m]=ppm; DONE[m]=True
two_=None
def digits():
    """「22」的筆順（毫米），原點在兩個字中間"""
    DH,DW,GAP=20.,12.6,5.2; a=np.radians(np.linspace(172,-32,26)); q=np.stack([.31+.29*np.cos(a),.69+.31*np.sin(a)],-1); t=np.linspace(0,1,14)[1:,None]; e=q[-1]; q=np.concatenate([q,(1-t)**2*e+2*t*(1-t)*np.array((.40,.30))+t*t*np.array((.015,.0)),np.stack([np.linspace(.015,.62,12)[1:],np.zeros(11)],-1)]); return [np.stack([x0+q[:,0]/.62*DW,(q[:,1]-.5)*DH],-1) for x0 in(-GAP/2-DW,GAP/2)]
DY=ev('DIGY',47.); TWO=digits(); dense=lambda q,n=300:(lambda l:np.stack([np.interp(np.linspace(0,l[-1],n),l,q[:,k]) for k in(0,1)],-1))(np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])); INK=cKDTree(np.concatenate([dense(q) for q in TWO])+(0,DY))
idx,bc=raster(GUV,GT,SZ,SZ); ok=idx>=0; t=GT[idx[ok]]; b=np.clip(bc[ok],-.3,1.3); at=lambda a:(a[t]*(b if a.ndim==1 else b[...,None])).sum(1); x,y,sd,P,bmp,G=at(gx)*1000,at(gy)*1000,at(gs_)*1000,at(GV),at(BUMP[vi]),CG[idx[ok]]
h,m,wf=twill(x,y); n1,n2,n3=noise(P,30),noise(P+3,85),noise(P+7,240); pk=noise(np.stack([y/1000,G*.37,0*y],-1),150); pk2=noise(np.stack([y/1000,G*.37+5,0*y],-1),60)
r1,s1=rows_(sd,(1.9,6.3)); st=(np.sin(y*2*np.pi/3.1)>-.45); near=np.exp(-sd/7.)
h=h*(1-.7*g_(sd,1.3))-1.05*g_(sd,.75)+.34*g_(sd-3.9,2.3)*(1+.55*WR*pk)+WR*(.42*near*pk*g_(sd-7.,5.5)+.20*near*pk2)+r1                                 # 縫線陷下去、縫份鼓起來、車線旁邊皺一點點
r2,s2=rows_(y,(2.6,)); h=h+r2+.30*g_(y,1.8)+.05*n3
fade=np.clip(.10+.16*n1+.10*n2+.05*n3+.38*bmp+.55*g_(sd-1.0,.8)*(1+.6*pk)+.22*g_(sd-4.2,2.)*(1+.8*pk)+.50*g_(y,1.6),-.25,1.1); col=dye(m,CLOTH,fade); col=col+(wf*.050)[:,None]*np.array((1.,.98,.93)); col=col*(1-.42*g_(sd,.55))[:,None]
th_=(s1*st+s2*(np.sin(x*2*np.pi/3.1)>-.45)); col=col*(1-.45*np.clip(th_,0,1))[:,None]+np.clip(th_,0,1)[:,None]*(CLOTH*.62+THREAD*.20); h=h+.10*th_
top=np.array([gy[vg==g].max()*1000 for g in range(6)])[G]; re=np.hypot(x,y-top*.60); ring=g_(re-2.75,.85); hole=1-sm((re-1.55)/.5); col=col*(1-.75*ring)[:,None]+ring[:,None]*(CLOTH*1.05+.012)*(1+.22*np.sin(np.arctan2(y-top*.60,x)*26))[:,None]*.75; col=col*(1-.94*hole)[:,None]; h=h+.55*ring*(1+.12*np.sin(np.arctan2(y-top*.60,x)*26))-1.1*hole          # 透氣孔
FX=np.where((G==3)&(x<0),sd,np.where((G==2)&(x>0),-sd,999.)); dg=INK.query(np.stack([FX,y],-1),distance_upper_bound=30)[0]; dg=np.where(np.isfinite(dg),dg,30.); col=col*(1-.40*g_(np.maximum(dg-1.5,0),1.1))[:,None]; h=h-.35*g_(np.maximum(dg-1.6,0),1.0)+.16*g_(dg-4.0,2.0)*n2                                                  # 繡字旁邊的布被拉緊
put(ok,col,h,np.clip(.93-.04*bmp-.25*np.clip(th_,0,1),.5,1),np.array([REG[g][2] for g in range(6)])[G])
idx,bc=raster(BUV,BT,SZ,SZ); ok=idx>=0; t=BT[idx[ok]]; b=np.clip(bc[ok],-.3,1.3); x,z,de,dn,P=at(fp[:,0])*1000,at(fp[:,1])*1000,at(bde)*1000,at(d_.ravel())*1000,at(BV); h,m,wf=twill(x,z); n1,n2,n3=noise(P,30),noise(P+3,85),noise(P+7,240); RW=[4.2+6.0*k for k in range(9)]; r1,s1=rows_(de,RW,.42,.30)
al=np.arctan2(z-(ZE*1000+30),x)*70; st=np.sin(al*2*np.pi/3.1+de)>-.45; keep=sm((dn-5.)/2.); s1=s1*keep; h=h+r1*keep+.12*np.cos((de-4.2)*2*np.pi/6.0+np.pi)*sm((de-4.2)/2.)*keep*(1+.4*n2)+.06*n3
fade=np.clip(.08+.15*n1+.10*n2+.05*n3+.95*g_(np.maximum(de,0),2.0)*(1+.5*n3)+.12*np.cos((de-4.2)*2*np.pi/6.+np.pi)*keep,-.25,1.2); col=dye(m,CLOTH*1.02,fade)+(wf*.050)[:,None]*np.array((1.,.98,.93)); q=np.clip(s1*st,0,1); col=col*(1-.45*q)[:,None]+q[:,None]*(CLOTH*.62+THREAD*.20); put(ok,col,h+.12*q,np.clip(.92-.25*q,.5,1),BRIM_AT[2])
# 沒有花樣的斜紋（滾邊、頂扣）、繡線
yy,xx=np.mgrid[0:PATCH[3],0:PATCH[2]]; h,m,wf=twill(xx/3.1,yy/3.1); c=dye(m,CLOTH,.15+.10*noise(np.stack([xx/600,yy/600,0*xx],-1),40))+(wf*.050)[...,None]; s=np.s_[PATCH[1]:PATCH[1]+PATCH[3],PATCH[0]:PATCH[0]+PATCH[2]]; ALB[s]=c; HGT[s]=h; PPM[s]=3.1; DONE[s]=True
yy,xx=np.mgrid[0:SATIN[3],0:SATIN[2]]; w=np.sin(xx/SATIN[2]*66/1.0*2*np.pi+1.2*np.sin(yy/SATIN[3]*np.pi)); s=np.s_[SATIN[1]:SATIN[1]+SATIN[3],SATIN[0]:SATIN[0]+SATIN[2]]; k=np.floor(xx/SATIN[2]*66).astype(int); ALB[s]=THREAD*(.93+.09*w+.05*rgT.normal(size=70)[k])[...,None]; HGT[s]=.10*w; ROU[s]=.62; PPM[s]=5.3; DONE[s]=True
def finish(name,q=(88,88),ppy=None):
    al=spread(ALB,DONE,8); hg=spread(np.repeat(HGT[...,None],3,2),DONE,3)[...,0]; ro=spread(np.repeat(ROU[...,None],3,2),DONE,8)[...,0]; pp=spread(np.repeat(PPM[...,None],3,2),DONE,3)[...,0]; py=pp if ppy is None else spread(np.repeat(ppy[...,None],3,2),DONE,3)[...,0]; ed=lambda ax,z:(np.roll(hg,-1,ax)-np.roll(hg,1,ax))/2*z; mx,my=-ed(1,pp),-ed(0,py); k=1/np.sqrt(1+mx**2+my**2)/.9; mx,my=mx*k,my*k; l=np.maximum(np.hypot(mx,my)/.95,1); mx,my=mx/l*DONE,my/l*DONE
    s=np.where(al<=.0031308,al*12.92,1.055*np.maximum(al,1e-9)**(1/2.4)-.055); o=os.path.join(OUT,'../t/'); os.makedirs(o,exist_ok=True); Image.fromarray((s*255).round().clip(0,255).astype('u1')).save(o+name+'_a.webp',quality=q[0],method=6); Image.fromarray((np.stack([mx*.5+.5,my*.5+.5,ro],-1)*255).round().clip(0,255).astype('u1')).save(o+name+'_n.jpg',quality=q[1],subsampling=0,optimize=True); print('  ',name,[os.path.getsize(o+name+x)//1024 for x in('_a.webp','_n.jpg')],'KB')
finish('cap')

# ==================== 帽子的零件 ====================
PARTS=[]                                                                                               # V、N、T、uv、顏色（乘上貼圖）、a
def part(V,N,T,uv,c=1.,a=1.):
    v,n=V.reshape(-1,3),N.reshape(-1,3); T=T.copy(); fl=(np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])*n[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]                                       # 三角形的正面要跟法線同一邊，不然網頁會當成背面
    PARTS.append([V.reshape(-1,3),N.reshape(-1,3),T,uv.reshape(-1,2),np.broadcast_to(np.asarray(c,float),V.shape).reshape(-1,3) if np.ndim(c)!=0 else np.full((V.size//3,3),float(c)),np.broadcast_to(a,V.shape[:-1]).ravel()])
def tris(nv,nu,V,N): k=(np.arange(nv-1)[:,None]*nu+np.arange(nu-1)).ravel(); T=np.concatenate([np.stack([k,k+1,k+nu+1],-1),np.stack([k,k+nu+1,k+nu],-1)]); v,n=V.reshape(-1,3),N.reshape(-1,3); f=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); fl=(f*n[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]; return T[np.linalg.norm(f,axis=1)>1e-11]
tri_=lambda t,p:np.abs((t/p)%2-1)
def tube(path,nrm,rad,uvat,c=1.,flat_=.6,m=8,bump=None):
    path=np.array(path); nrm=nzr(np.array(nrm)); t=nzr(np.gradient(path,axis=0)); sd=nzr(np.cross(t,nrm)); up=np.cross(sd,t); up=np.where((up*nrm).sum(-1,keepdims=True)<0,-up,up); r=np.broadcast_to(rad,(len(path),))*(1. if bump is None else bump); w=np.linspace(0,2*np.pi,m); G=path[:,None]+sd[:,None]*np.cos(w)[None,:,None]*r[:,None,None]+up[:,None]*(np.sin(w)*flat_)[None,:,None]*r[:,None,None]; n=nzr(sd[:,None]*np.cos(w)[None,:,None]*flat_+up[:,None]*np.sin(w)[None,:,None]); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); part(G,n,tris(len(path),m,G,n),uvat(l,w,r),c)
def plain(l,w,r): return np.stack(np.broadcast_arrays((PATCH[0]+6+tri_(w*r[:,None]*1000*3.1,40)*40)/SZ,(PATCH[1]+6+tri_(l[:,None]*1000*3.1,290)*290)/SZ),-1)
part(GV,GN,GT,GUV)
part(BV,BN,BT,BUV)
u9,v9=np.meshgrid(np.linspace(-1,1,45),np.linspace(0,1,9)); G=brim(u9,v9,-.0034); s9,z9,_=flat(u9,v9); part(G,np.broadcast_to(np.array((0,-1.,0)),G.shape).copy(),tris(9,45,G,np.broadcast_to(np.array((0,-1.,0)),G.shape)),np.stack([(BRIM_AT[0]+(s9+WIDE)*1000*BRIM_AT[2])/SZ,(BRIM_AT[1]+(z9-ZE)*1000*BRIM_AT[2])/SZ],-1),.72)
ue=np.sin(np.linspace(-1,1,89)*np.pi/2)*.55+np.linspace(-1,1,89)*.45; P=brim(ue,np.ones(89),-.0016); tube(P,nzr(P-np.array((0,P[:,1].mean(),.05))),.0019,plain,1.22,1.,9)                       # 帽簷的邊，磨得比較白
ra=np.linspace(-np.pi,np.pi,181)[:-1]; ra=np.concatenate([ra,ra[:1]+2*np.pi]); P=np.stack([A*np.sin(ra),rim(wrap(ra))+.0004,Z0+B*np.cos(ra)],-1); tube(P,nzr((P-np.array((0,.6,Z0)))*(1,0,1)),.0016,plain,.92,.9,7)                    # 帽緣摺一圈
tp=CV[np.argmax(HIGH)]; tn=CN[np.argmax(HIGH)]; btn=lambda p:(lambda q:ell(np.stack([q@nzr(np.cross(tn,(0,0,1.))),q@tn,q@nzr(np.cross(tn,np.cross(tn,(0,0,1.))))],-1),(0,.0004,0),(.0074,.0036,.0074)))(p-tp); V,N,T=surface(btn,tp-.013,tp+.013,.0020); part(V,N,T,np.stack([(PATCH[0]+120+V[:,0]*3100)/SZ,(PATCH[1]+150+V[:,2]*3100)/SZ],-1),1.05)      # 頂扣
# 繡「22」：一針一針的粗線，順著塌下去的布走
def lay(X,Y):
    """紙樣上（離前面中間的縫線 X、離帽緣 Y，毫米）→ 帽子上的位置和方向"""
    out=[]
    for x,y in zip(X,Y):
        g=3 if x>=0 else 2; f=np.nonzero(CG==g)[0]; w=1-2*0; e=CU[f]*1000; sdv=CS[f]*1000; q=np.stack([np.where(True,sdv,0),e[...,1]],-1); on=(np.sign(e[...,0])==(-1 if g==3 else 1)).any(1)|True; a,b_,c=q[:,0],q[:,1],q[:,2]; p=np.array((abs(x),y)); d=(b_[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b_[:,0])*(a[:,1]-c[:,1]); d=np.where(np.abs(d)<1e-9,1e-9,d); l0=((b_[:,1]-c[:,1])*(p[0]-c[:,0])+(c[:,0]-b_[:,0])*(p[1]-c[:,1]))/d; l1=((c[:,1]-a[:,1])*(p[0]-c[:,0])+(a[:,0]-c[:,0])*(p[1]-c[:,1]))/d; mn=np.minimum(np.minimum(l0,l1),1-l0-l1)-(np.where(g==3,e[...,0].mean(1)>0,e[...,0].mean(1)<0))*9
        k=mn.argmax(); w=np.array((l0[k],l1[k],1-l0[k]-l1[k])); out.append(np.concatenate([w@CV[CT[f[k]]],w@CN[CT[f[k]]]]))
    o=np.array(out); return o[:,:3],nzr(o[:,3:])
for q in TWO:
    q=dense(q,64); P,Q=lay(q[:,0],q[:,1]+DY); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); end=np.clip(np.minimum(l,l[-1]-l)/.0014,.35,1); tube(P+Q*.0004,Q,.00172,lambda l,w,r:np.stack(np.broadcast_arrays((SATIN[0]+3+l[:,None]/l[-1]*(SATIN[2]-6))/SZ,(SATIN[1]+3+np.abs((w/np.pi+.5)%2-1)*(SATIN[3]-6))/SZ),-1),1.,.62,9,end)
print('帽子',sum(len(p[0]) for p in PARTS),'點')
exec(open(os.path.join(HERE,'caphead.py'),encoding='utf8').read())
