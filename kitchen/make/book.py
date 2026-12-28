"""食譜本，和它底下的木箱。python3 book.py（輸出 assets/m/ 的 book2、bookcover2、chest，和 assets/t/ 的 ledger_*；要先跑過 back.py，木頭用的是它的 teak）
第一夜的 book.json 是一個方盒子，第二夜會湊近看封面，所以重做一本：布面、皮的書背和書角、縫線的書頭、一疊一疊的紙、夾著的紙條和緞帶。
書的大小、封面的轉軸、名牌的位置跟 book.json 一樣；木箱的大小、位置跟 static.json 裡的一樣，桌上烘好的影子才對得起來。要多裝 pillow。"""
from back import *

# ==================== 書皮的貼圖：左邊是封面（攤平從上面看），中間是書背，右邊是紙的側面 ====================
N0,CU,CW=1024,14,736; SU,SW=774,150; EU,EW=938,80; BW,BL,ARC,PH=.1405,.196,.0288,.0133                                               # 封面從第幾格開始、佔幾格；公尺
def rad(n,f,seed,k=.5):
    """沒有方向的亂數：back.py 的 field 左右、上下分開算，放大看會有斜格子"""
    q=np.hypot(np.fft.fftfreq(n)*n,(np.fft.fftfreq(n)*n)[:,None]); v=np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).standard_normal((n,n)))*np.exp(-.5*(np.log(np.maximum(q,.35)/f)/k)**2)/np.maximum(q,1)**.5).real; return v/v.std()
def ledger(n=N0):
    iso=lambda f,s,k=.5:rad(n,f,s,k); y,x=np.mgrid[0:n,0:n].astype(float); X=-BW+(x+.5-CU)/CW*BW; Z=(y+.5)/n*BL-BL/2; px=BL/n; az=np.abs(Z)
    # 布：一上一下交織
    p=4.7; fx=x/p+.10*iso(9,101)+.05*iso(60,102); fy=y/p+.10*iso(9,103)+.05*iso(60,104); tx,ty=fx-np.round(fx),fy-np.round(fy); ck=np.cos(np.pi*fx)*np.cos(np.pi*fy); pr=lambda t:np.sqrt(np.clip(1-(1.75*t)**2,0,1)); wv=np.maximum(pr(tx)*(.62+.38*ck),pr(ty)*(.62-.38*ck)); wv=wv*(1+.10*iso(40,105))
    # 皮：細細的皺褶
    f1,f2=iso(120,111,.30),iso(190,112,.30); gr=-np.exp(-(f1/.30)**2)*.8-np.exp(-(f2/.36)**2)*.45+.25*iso(26,113); fold=iso(7,114)
    # 哪裡是皮
    dl=np.maximum(X+.0215,(.033-((X+BW)+(BL/2-az)))/np.sqrt(2)); spine=x>(CU+CW+12); dl=np.where(spine,.05,dl); le=sm(-.00012,.00012,dl+.00010*iso(30,115)); de=np.minimum(X+BW,BL/2-az); de=np.where(spine,BL/2-az,de); tip=np.hypot(np.minimum(X+BW,.05),np.minimum(BL/2-az,.05))
    H=np.where(le>.5,.000040*gr+.000020*fold,.000085*wv)+.00016*sm(-.0003,.0004,dl)+.00025*iso(1.7,116)+.00006*iso(6,117)
    # 磨到的地方
    n1,n2=iso(14,121),iso(55,122); wear=np.clip(np.exp(-np.clip(de,0,1)/.0011)*(.75+.40*n1+.25*n2)+np.exp(-tip/.0042)*(.9+.4*n2)*(~spine)+.30*sm(1.35,2.6,iso(5,123))*sm(.2,1.6,n2+.6*n1),0,1)
    cloth=np.array((.0335,.0350,.0300))*(.62+.55*wv)[...,None]*(1+.13*iso(2.4,124)+.07*n1)[...,None]; hide=np.array((.150,.0225,.0140))*(1+.30*np.clip(gr,-1.2,1)+.10*iso(3,125)+.07*n1)[...,None]
    c=cloth*(1-le)[...,None]+hide*le[...,None]; ro=np.where(le>.5,.50-.10*gr*.5,.84); w=wear[...,None]; c=c*(1-w)+w*(np.where(le[...,None]>.5,np.array((.300,.120,.066)),np.array((.150,.135,.105)))*(1+.12*n2)[...,None]); card=np.clip(np.exp(-tip/.0016)*1.5-.35+.2*n2*np.exp(-tip/.006),0,1)*(~spine); c=c*(1-card[...,None])+card[...,None]*np.array((.33,.26,.17)); ro=ro-.06*wear*(le>.5)
    # 一條燙金的細線，舊了，斷斷續續
    gl=np.exp(-((dl-.0021)/.00030)**4)*(~spine)*sm(-1.25,-.25,iso(9,131)+.45*n2); c=c*(1-gl[...,None])+gl[...,None]*np.array((.46,.29,.095)); ro=ro*(1-gl)+.34*gl; H=H-.00005*np.exp(-((dl-.0021)/.0004)**2)*(~spine)
    # 書背：四條突起的書帶，旁邊各一條金線
    s=(x+.5-SU)/SW; bands=(-.0585,-.0195,.0195,.0585); bd=np.min([np.abs(Z-b) for b in bands],0); top=np.exp(-(bd/.0013)**2)*spine*sm(.10,.3,s)*sm(.95,.75,s)*(.55+.35*n2+.2*n1); top=np.clip(top,0,1)[...,None]; c=c*(1-top*.75)+top*.75*np.array((.29,.105,.058)); g2=np.exp(-((bd-.0046)/.00030)**4)*spine*sm(.14,.17,s)*sm(.90,.87,s)*sm(-1.2,-.2,iso(9,132)+.45*n2); c=c*(1-g2[...,None])+g2[...,None]*np.array((.46,.29,.095)); ro=ro*(1-g2)+.34*g2
    # 一圈碗印、幾滴湯
    r0=np.hypot(X+.048,Z+.050); a0=np.arctan2(Z+.050,X+.048); ring=np.exp(-((r0-.0305-.0004*np.sin(3*a0+1))/.00085)**2)*sm(-.9,.5,np.sin(a0*1.0+.6)+.5*iso(5,133))*(~spine)*(1-le); drops=np.zeros_like(X); r=np.random.default_rng(5)
    for _ in range(11): cx,cz,q=r.uniform(-.128,-.03),r.uniform(-.088,.0),r.uniform(.0006,.0021); d0=np.hypot(X-cx,(Z-cz)*r.uniform(.8,1.2)); drops=np.maximum(drops,(.55*sm(q,q*.8,d0)+.45*np.exp(-((d0-q)/.0003)**2))*(~spine)*(1-le))
    st=np.clip(.55*ring+.40*drops,0,.7)[...,None]; c=c*(1-st)+st*np.array((.115,.085,.052)); ro=ro-.16*st[...,0]
    # 紙的側面：一張一張
    pg=x>(SU+SW+6); r=np.random.default_rng(8); col=r.normal(0,1,n); col=.6*col+.4*np.roll(col,1); sig=np.cos((x-EU)/EW*9*2*np.pi); var=field(n,n,190,3,141,.4,.6); t=.86+.055*col[None]+.05*var-.13*sm(.90,1,sig)+.05*iso(3,142); e=np.clip((x-EU)/EW,0,1); paper=np.array((.560,.470,.330))*np.clip(t,.25,1.2)[...,None]*(1-.20*np.abs(e*2-1)**4)[...,None]*(1-.25*sm(1.5,2.6,iso(9,143)))[...,None]*(1+np.array((0,-.02,-.05))*iso(4,144)[...,None]); c=np.where(pg[...,None],paper,c); ro=np.where(pg,.88,ro); H=np.where(pg,.00005*col[None]+.00002*var,H)
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*px); gy=(np.roll(H,-1,0)-np.roll(H,1,0))/(2*px); gx[:,[0,-1]]=0; gy[[0,-1]]=0; print('   書皮的坡度',np.percentile(np.hypot(gx,gy),(50,90,99)).round(3)); save('ledger',np.clip(c,0,1),np.clip(-gx*.9,-.65,.65),np.clip(-gy*.9,-.65,.65),np.clip(ro,.2,.95),(86,88))
def cu(X,Z): return np.stack([(CU+(X+BW)/BW*CW)/N0,(Z+BL/2)/BL],-1)                                                                  # 封面上的位置 → 貼圖

# ==================== 形狀 ====================
class Bag:
    """同一種貼圖的零件先併在一起再存，畫的時候只要畫一次"""
    def __init__(s,hide=None): s.d={}; s.hide=hide
    def add(s,V,N,T,uv,rgb,a,tex,sss=0.): s.d.setdefault(tex,[]).append((V,N,T,uv,np.broadcast_to(np.array(rgb,float),(len(V),3)),np.broadcast_to(a,len(V)),np.full(len(V),sss)))
    def save(s,name):
        M=Model(s.hide)
        for tex,L in s.d.items(): at=np.cumsum([0]+[len(l[0]) for l in L]); V,N,uv,c,a,ss=[np.concatenate([l[k] for l in L]) for k in(0,1,3,4,5,6)]; M.add(V,N,np.concatenate([l[2]+o for l,o in zip(L,at)]),uv,c,a,tex,ss)
        M.save(name)
def outline(x0,x1,z,rc,rh,k=7):
    """圓角的長方形，一圈點和往外的方向。rc：翻開那一側的圓角；rh：書背那一側"""
    P,D=[],[]
    for cx,cz,r,a in((x1-rh,z-rh,rh,0),(x0+rc,z-rc,rc,90),(x0+rc,-z+rc,rc,180),(x1-rh,-z+rh,rh,270)):
        for t in np.radians(a+np.linspace(0,90,k)): d=np.array((np.cos(t),np.sin(t))); P.append(np.array((cx,cz))+d*r); D.append(d)
    return np.array(P),np.array(D)
def plate(x0,x1,z,y0,y1,rc,rh,uvx,bottom=True,re=.0011):
    """書板：四邊磨圓。貼圖從上面看下去攤平，邊上順著往外延伸"""
    P,D=outline(x0,x1,z,rc,rh); m=len(P); ys=[]; a=np.radians(np.linspace(0,90,6)); prof=[(re*(1-np.cos(t)),y1-re*(1-np.sin(t)),np.cos(t),np.sin(t)) for t in a[::-1]]+[(re*(1-np.cos(t)),y0+re*(1-np.sin(t)),np.cos(t),-np.sin(t)) for t in a]; V,N,U=[],[],[]; L=0; last=None
    for i,(ins,y,h,v) in enumerate([(.0035,y1,0,1)]+prof+([(.0035,y0,0,-1)] if bottom else [])):
        q=P-D*ins; V.append(np.stack([q[:,0],np.full(m,y),q[:,1]],-1)); N.append(np.stack([D[:,0]*h,np.full(m,v),D[:,1]*h],-1)); L+=0 if last is None else np.hypot(ins-last[0],y-last[1]); last=(ins,y); w=P-D*.0035+D*L; U.append(np.stack([w[:,0]+uvx,w[:,1]],-1))
    k=len(V); V,N,U=np.array(V),np.array(N),np.array(U); idx=lambda r,c:r*m+c%m; T=[]
    for r in range(k-1):
        for c in range(m): T+=[(idx(r,c),idx(r,c+1),idx(r+1,c+1)),(idx(r,c),idx(r+1,c+1),idx(r+1,c))]
    for r in([0]+([k-1] if bottom else [])): T+=[(idx(r,0),idx(r,c),idx(r,c+1)) for c in range(1,m-1)]
    V,N,U=V.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2); N/=np.linalg.norm(N,axis=1,keepdims=True); return V,N,face_out(V,N,np.array(T)),cu(U[:,0],U[:,1])
def patch(G,flip=False):
    """格子 → 面，法線自己算"""
    h,w=G.shape[:2]; n=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-12; n=-n if flip else n; V,N=G.reshape(-1,3),n.reshape(-1,3); return V,N,face_out(V,N,grid_tri(w,h))
def up(V,N,T): N=np.where(N[:,1:2]<0,-N,N); return V,N,face_out(V,N,T)
def box(p,lo,hi): lo,hi=np.array(lo,float),np.array(hi,float); q=np.abs(p-(lo+hi)/2)-(hi-lo)/2; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)
CURVE=np.array([(.0668,.0003),(.0700,.0004),(.0733,.0014),(.0757,.0040),(.0768,.0070),(.0771,.0094),(.0767,.0122),(.0755,.0152),(.0738,.0171),(.0721,.0179),(.0708,.0178),(.0697,.0172)])
def book():
    M=Bag(); slab=lambda p:np.minimum(box(p,(-.0660,.0024,-.0943),(.0690,.0157,.0943)),box(p,(-.0705,.0157,-.098),(.0700,.0181,.098))); near=lambda p:np.minimum(np.minimum(slab(p),box(p,(-.0705,0,-.098),(.064,.0024,.098))),p[...,1]+.0005)
    V,N,T,U=plate(-.0705,.0640,.098,0,.0024,.0028,.0006,-.0700,bottom=False); M.add(V,N,T,U,(1,1,1),ao(V,N,near,(.002,.005,.012),.25),'ledger',.0)
    # 書背：一圈皮，上下兩頭往裡面捲
    ends=[(.0880,-.0017),(.0966,-.0017),(.0974,-.0014),(.0978,-.0008),(.0976,-.0002),(.0968,0)]; mid=np.unique(np.concatenate([np.linspace(-.0955,.0955,27)]+[b+np.array((-.0034,-.0022,-.0013,-.0006,0,.0006,.0013,.0022,.0034)) for b in(-.0585,-.0195,.0195,.0585)]).round(5)); zz=np.concatenate([[-e[0] for e in ends],mid,[e[0] for e in ends[::-1]]]); of=np.concatenate([[e[1] for e in ends],[.00115*np.max([np.exp(-((z-b)/.0015)**4) for b in(-.0585,-.0195,.0195,.0585)]) for z in mid],[e[1] for e in ends[::-1]]])
    Q,t=smooth(CURVE,26); d=np.gradient(Q,axis=0); nn=np.stack([d[:,1],-d[:,0]],-1); nn/=np.linalg.norm(nn,axis=1,keepdims=True); s=t/t[-1]; soft=np.clip(np.minimum(s/.16,(1-s)/.22),0,1)**.7; O=np.where(of[:,None]>0,of[:,None]*soft[None],of[:,None]); G=np.stack([Q[None,:,0]+nn[None,:,0]*O,Q[None,:,1]+nn[None,:,1]*O,np.repeat(zz[:,None],26,1)],-1); V,N,T=patch(G); c=N.reshape(len(zz),26,3)[len(zz)//2,13]; 
    if c[0]<0: N=-N; T=face_out(V,N,T)
    U=np.stack([(SU+np.tile(s,len(zz))*SW)/N0,(np.repeat(zz,26)+BL/2)/BL],-1); M.add(V,N,T,U,(1,1,1),ao(V,N,near,(.002,.005,.012),.25),'ledger',.0)
    for e in(-1,1):                                                                                                                 # 書頭布：紅白相間的線
        a=np.linspace(0,2*np.pi,9); r=.00115; k=np.linspace(.17,.86,61); cx=np.stack([interp(k,s,Q[:,j]-nn[:,j]*.0031) for j in(0,1)],-1); nk=np.stack([interp(k,s,nn[:,j]) for j in(0,1)],-1); G=np.stack([cx[:,0,None]+nk[:,0,None]*np.cos(a)*r,cx[:,1,None]+nk[:,1,None]*np.cos(a)*r,e*.0956+np.repeat((np.sin(a)*r)[None],61,0)],-1); G+=(.00016*np.cos(np.arange(61)*np.pi))[:,None,None]*np.concatenate([nk,0*nk[:,:1]],1)[:,None]; V=G.reshape(-1,3); N=np.stack([nk[:,0,None]*np.cos(a),nk[:,1,None]*np.cos(a),np.repeat(np.sin(a)[None],61,0)],-1).reshape(-1,3); T=face_out(V,N,grid_tri(9,61)); c=np.where((np.arange(61)//2%2)[:,None,None],np.array((.62,.52,.36)),np.array((.24,.030,.020)))*np.ones((61,9,1)); M.add(V,N,T,V[:,:2]*4,c.reshape(-1,3),np.full(len(V),.55),'skin',.0)
    # 紙：九疊，每一疊都有一點沒對齊
    r=np.random.default_rng(12); h=PH/9; pages=lambda y:(EU+np.clip((y-.0024)/PH,0,1)*EW)/N0
    for i in range(9):
        y0=.0024+i*h; x0=-.0660+r.uniform(-.0005,.0007)+.0010*(1-((i-4)/4.5)**2); za,zb=-.0943+r.uniform(-.0004,.0006),.0943-r.uniform(-.0004,.0006); pr=[(.00036,y0),(.00008,y0+h*.16),(0,y0+h*.5),(.00008,y0+h*.84),(.00036,y0+h)]
        for face in range(3):
            ln=np.linspace(0,1,15); G=[]
            for ins,y in pr: G.append(np.stack([{0:x0+ins+0*ln,1:x0+ins+(.0690-x0-ins)*ln,2:x0+ins+(.0690-x0-ins)*ln}[face],y+.00010*np.sin(ln*9+i),{0:za+ins+(zb-za-2*ins)*ln,1:za+ins+0*ln,2:zb-ins+0*ln}[face]],-1))
            V,N,T=patch(np.array(G)); o=np.array([(-1,0,0),(0,0,-1),(0,0,1)][face],float)
            if (N@o).mean()<0: N=-N; T=face_out(V,N,T)
            M.add(V,N,T,np.stack([pages(V[:,1]),(V[:,2] if face==0 else V[:,0])/.2+.5+i*.07],-1),np.array((1.12,1.08,1.0))*r.uniform(.92,1.05),np.clip(ao(V,N,near,(.002,.005,.012),.25)*np.tile(np.array((.78,.94,1,.94,.78))[:,None],15).ravel()*1.5,0,1),'ledger',.05)
    gx=np.array((-.0655,-.02,.02,.045,.054,.060,.064,.068)); G=np.stack([np.stack([gx,.0157-.0016*np.exp(-(.068-gx)/.0050),np.full(8,z)],-1) for z in np.linspace(-.0938,.0938,5)]); V,N,T=up(*patch(G)); U=np.stack([.6444+(V[:,0]+.066)/.132*.2104,.2756+(.094-V[:,2])/.188*.4488],-1); M.add(V,N,T,U,np.array((.859,.797,.666)),np.clip(1-.5*np.exp(-(.068-V[:,0])/.006),0,1),'slip',.05)          # 翻開看到的那一頁
    # 夾在裡面的紙條
    for x,z,a,w,l,y,col,fc in((-.066,.040,185,.021,.0085,.0112,(.70,.60,.42),0),(-.066,-.012,176,.0085,.0125,.0068,(.40,.12,.075),0),(-.030,-.0943,266,.026,.0070,.0128,(.66,.60,.48),1),(-.046,-.0943,274,.0100,.0110,.0050,(.30,.36,.34),1)):
        a=np.radians(a); d=np.array((np.cos(a),np.sin(a))); n=np.array((-d[1],d[0])); u,v=np.meshgrid(np.linspace(-.5,.5,6),np.linspace(-1.2,1,8)); G=np.stack([x+d[0]*v*l+n[0]*u*w,y-.0016*np.clip(v,0,1)**2*(l/.01)+.0003*np.sin(u*5+x*90)*np.clip(v,0,1),z+d[1]*v*l+n[1]*u*w],-1); V,N,T=up(*patch(G)); q=np.concatenate([V,V-np.array((0,.00022,0))]); N=np.concatenate([N,-N]); T=np.concatenate([T,T[:,::-1]+len(V)]); M.add(q,N,T,q[:,[0,2]]*4,np.array(col),np.clip(ao(q,N,near,(.002,.005,.012),.3),0,1),'skin',.10)
    # 緞帶：從書裡垂下來，落在木箱上
    P=np.array([(.0350,.0098,-.0900),(.0348,.0096,-.0950),(.0344,.0082,-.0990),(.0336,.0046,-.1022),(.0322,.0014,-.1056),(.0300,.0005,-.1105),(.0276,.0004,-.1165),(.0270,.0005,-.1230),(.0286,.0012,-.1290),(.0318,.0004,-.1345)]); t=np.linspace(0,1,len(P)); q=np.linspace(0,1,40); C=np.stack([interp(q,t,P[:,k]) for k in range(3)],-1); tg=np.gradient(C,axis=0); sd=np.cross(tg,(0,1.,0)); sd/=np.linalg.norm(sd,axis=1,keepdims=True); w=np.array((-1,-.92,-.5,0,.5,.92,1)); hw=.0029; cut=np.clip((q-.965)/.035,0,1)[:,None]*(np.abs(w)[None]-.55)*.0042; dr=tg/np.linalg.norm(tg,axis=1,keepdims=True); G=C[:,None]+sd[:,None]*w[None,:,None]*hw+dr[:,None]*cut[...,None]; G[...,1]+=.00022*(1-w**2)[None]+.0002*np.sin(q*22)[:,None]*w[None]; V,N,T=patch(G); e=np.cross(sd,tg); e=np.where(e[:,1:2]+.3*(-e[:,2:3])<0,-e,e); 
    if (N*np.repeat(e,7,0)).sum(-1).mean()<0: N=-N; T=face_out(V,N,T)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]); U=np.stack([np.tile(w*hw,40)*16,np.repeat(L,7)*16],-1); q2=np.concatenate([V,V-N*.00025]); M.add(q2,np.concatenate([N,-N]),np.concatenate([T,T[:,::-1]+len(V)]),np.concatenate([U,U]),np.array((1.30,.72,.20))*np.where(np.abs(np.tile(w,80))>.95,.72,1.)[:,None],ao(q2,np.concatenate([N,-N]),near,(.002,.005,.010),.35),'linen',.10); M.save('book2')
def front():
    """封面：轉軸在 x=0，往 -x 蓋下去"""
    M=Bag(); V,N,T,U=plate(-BW,-.0004,.098,0,.0024,.0028,.0008,0); one=np.ones(len(V)); M.add(V,N,T,U,(1,1,1),np.where(N[:,1]<-.3,.8,1.),'ledger',.0)
    G=np.stack(np.meshgrid(np.linspace(-.1352,-.0045,5),np.linspace(-.093,.093,5)),-1); G=np.stack([G[...,0],np.full(G.shape[:2],-.0003),G[...,1]],-1); V,N,T=patch(G); N=np.tile((0,-1.,0),(len(V),1)); T=face_out(V,N,T); M.add(V,N,T,np.stack([.6460+(V[:,0]+.1352)/.1307*.2100,.2770+(.093-V[:,2])/.186*.446],-1),np.array((.859,.797,.666)),np.ones(len(V)),'slip',.05)            # 裡面的襯紙
    # 名牌：一張手撕過邊的紙，角有一點翹。x、z 和貼圖的對應不能改，名字是畫在貼圖上的（js/second/paper.js）
    r=np.random.default_rng(3); xs=np.concatenate([[-.107,-.1064,-.1050],np.linspace(-.100,-.048,9),[-.043,-.0416,-.041]]); zs=np.concatenate([[.012,.0126,.0140],np.linspace(.018,.052,7),[.056,.0574,.058]]); X,Z=np.meshgrid(xs,zs); eg=np.zeros_like(X); eg[0]=eg[-1]=1; eg[:,0]=eg[:,-1]=1; jx=r.normal(0,.00013,X.shape)*eg; jz=r.normal(0,.00013,X.shape)*eg; q=lambda a,b:np.exp(-(np.hypot(X-a,Z-b)/.0060)**1.5); y=.00268+.0010*q(-.107,.012)+.0005*q(-.041,.058)+.00010*np.sin(X*160+1)*np.sin(Z*130)-.00022*eg; V,N,T=up(*patch(np.stack([X+jx,y,Z+jz],-1))); M.add(V,N,T,np.stack([.05+(-.041-V[:,0])/.066*.40,.508+(.058-V[:,2])/.046*.486],-1),np.array((.859,.797,.666))*(1-.16*eg.ravel())[:,None],np.ones(len(V)),'slip',.05); M.save('bookcover2')

# ==================== 木箱：上面一塊板，兩頭包邊；四面是框和板 ====================
CX,CZ,TH=-.41495,-.18505,np.radians(17); C_,S_=np.cos(TH),np.sin(TH); turn=lambda V:np.stack([V[:,0]*C_+V[:,2]*S_,V[:,1],-V[:,0]*S_+V[:,2]*C_],-1); rc=np.random.default_rng(41); SOL=[]
def bar(lo,hi,r,grain,rgb=(1,1,1),skip=(),tile=(.20,.44),seg=.045,solid=True):
    """圓角的木頭，每一面的圓角可以不一樣：r=((x小,x大),(y小,y大),(z小,z大))，或一個數字"""
    lo,hi=np.array(lo,float),np.array(hi,float); r=np.full((3,2),r,float) if np.isscalar(r) else np.array(r,float); off=rc.random(2); c=np.array(rgb,float)*(1+rc.normal(0,.045)); 
    if solid: SOL.append((lo,hi))
    for ax in range(3):
        for sg in(0,1):
            if '-+'[sg]+'xyz'[ax] in skip: continue
            b,d=[k for k in range(3) if k!=ax]; L=[]
            for k in(b,d): m=max(1,int(np.ceil((hi[k]-lo[k]-r[k].sum())/seg))); L.append(np.concatenate([lo[k]+r[k,0]*np.array((0,.45)),np.linspace(lo[k]+r[k,0],hi[k]-r[k,1],m+1),hi[k]-r[k,1]*np.array((.45,0))]))
            B_,D=np.meshgrid(*L,indexing='xy'); q=np.zeros(B_.shape+(3,)); q[...,b]=B_; q[...,d]=D; q[...,ax]=hi[ax] if sg else lo[ax]; q=q.reshape(-1,3); i=np.clip(q,lo+r[:,0],hi-r[:,1]); e=q-i; R=np.where(e<0,r[:,0],r[:,1]); m=e/R; m/=np.linalg.norm(m,axis=1,keepdims=True); V=i+m*R; n=m/R; n/=np.linalg.norm(n,axis=1,keepdims=True); al=grain if grain!=ax else b; ac=[k for k in range(3) if k!=ax and k!=al][0]
            edge=1-np.clip((np.abs(m)>.12).sum(1)-1,0,1)*.0; put('teak',V,n,face_out(V,n,grid_tri(len(L[0]),len(L[1]))),np.stack([V[:,ac]/tile[0]+off[0]+ax*.31,V[:,al]/tile[1]+off[1]],-1),c*edge[:,None]*(1+.35*((np.abs(m)>.25).sum(1)>1))[:,None])
def chest():
    G.clear(); W,D=.3260,.2191; w,d=.3088,.2038; y1=.2140; red=np.array((1.00,.78,.65)); dk=red*.80; o,s=.0034,.0008; e=W/2-.030
    bar((-e,y1-.0100,-D/2),(e,y1,D/2),((s,s),(.0022,o),(o,o)),0,red,('-y',)); bar((-W/2,y1-.0100,-D/2),(-e,y1,D/2),((o,s),(.0022,o),(o,o)),2,red*.95,('-y',)); bar((e,y1-.0100,-D/2),(W/2,y1,D/2),((s,o),(.0022,o),(o,o)),2,red*1.03,('-y',))
    for x in(-1,1):
        for z in(-.066,.066): lathe((x*(W/2-.015),y1-.0004,z),[(.0034,0),(.0033,.0006),(.0028,.0008),(0,.0008)],7,14,'teak',rgb=red*.42,uvs=(.05,.02))                                              # 木釘
    bar((-w/2-.004,.1965,-d/2-.004),(w/2+.004,.2045,d/2+.0),((.0040,.0040),(.0050,.0010),(.0040,.0010)),0,dk,('+y','+z')); bar((-w/2-.0035,.0022,-d/2-.0035),(w/2+.0035,.0160,d/2),((.0022,.0022),(.0010,.0055),(.0022,.0010)),0,dk,('-y','+z'))   # 上下線板
    ya,yb,f=.0150,.1985,.0235
    for a,b in((-w/2,-w/2+f),(w/2-f,w/2)): bar((a,ya,-d/2),(b,yb,-d/2+.012),.0011,1,red,('+z','-y','+y'))                                                                             # 對著客人那一面
    for a,b in((ya,ya+.022),(yb-.022,yb)): bar((-w/2+f,a,-d/2+.0006),(w/2-f,b,-d/2+.012),.0010,0,red*.97,('+z','-x','+x'))
    bar((-w/2+f-.002,ya+.020,-d/2+.0075),(w/2-f+.002,yb-.020,-d/2+.012),.0005,0,dk*.8,('+z',)); bar((-w/2+f+.0065,ya+.0285,-d/2+.0022),(w/2-f-.0065,yb-.0285,-d/2+.012),((.013,.013),(.013,.013),(.0050,.001)),0,red*1.02,('+z',),seg=.06)
    for sx in(1,-1):                                                                                                                 # 左右兩面
        a=lambda t:sorted((sx*(w/2-t[0]),sx*(w/2-t[1]))); X=lambda t0,t1:a((t0,t1)); sk='-x' if sx>0 else '+x'
        for z0,z1 in((-d/2+.0008,-d/2+f),(d/2-f,d/2)): x=X(0,.012); bar((x[0],ya,z0),(x[1],yb,z1),.0011,1,red*.98,(sk,'-y','+y'))
        for y0,y2 in((ya,ya+.022),(yb-.022,yb)): x=X(.0006,.012); bar((x[0],y0,-d/2+f),(x[1],y2,d/2-f),.0010,2,red*.96,(sk,'-z','+z'))
        x=X(.0075,.012); bar((x[0],ya+.020,-d/2+f-.002),(x[1],yb-.020,d/2-f+.002),.0005,2,dk*.8,(sk,)); x=X(.0022,.012); bar((x[0],ya+.0285,-d/2+f+.0065),(x[1],yb-.0285,d/2-f-.0065),(((.0050,.0050)),(.013,.013),(.013,.013)),2,red,(sk,),seg=.06)
    bar((-w/2+.004,ya,d/2-.014),(w/2-.004,yb,d/2-.012),.0005,0,dk*.5,('-z',))
    # 陰影：板子之間的縫、檯面、上面那本書
    bk=np.radians(12-17); cb,sb=np.cos(bk),np.sin(bk); bx,bz=(-.412-CX),(-.190-CZ); ox,oz=bx*C_-bz*S_,bx*S_+bz*C_
    def near(p):
        k=p[...,1]+.0005
        for lo,hi in SOL: k=np.minimum(k,box(p,lo,hi))
        q=p-np.array((ox,y1+.0005,oz)); q=np.stack([q[...,0]*cb-q[...,2]*sb,q[...,1],q[...,0]*sb+q[...,2]*cb],-1); return np.minimum(k,box(q,(-.0705,0,-.098),(.0768,.0181,.098)))
    M=Model(lambda V,N:N[:,1]<-.9)
    for tex,L in G.items():
        k=0; Vs,Ns,Ts,Us,Cs=[],[],[],[],[]
        for V,N,T,uv,rgb in L: Vs.append(V); Ns.append(N); Ts.append(T+k); Us.append(uv); Cs.append(rgb); k+=len(V)
        V,N,T,uv,c=np.concatenate(Vs),np.concatenate(Ns),np.concatenate(Ts),np.concatenate(Us),np.concatenate(Cs); A=ao(V,N,near,(.0022,.006,.014,.035),.22); print('  ',tex,len(V),'點',len(T),'面'); M.add(turn(V)+np.array((CX,0,CZ)),turn(N),T,uv,c,A,tex,.0)
    M.save('chest')

if __name__=='__main__':
    import sys
    if 'mesh' not in sys.argv: ledger()
    if 'tex' not in sys.argv: book(); front(); chest()
