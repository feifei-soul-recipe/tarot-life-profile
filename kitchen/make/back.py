"""煮湯的人後面：櫃子、五個罐子、層板和四疊碗、牆。python3 back.py（輸出 assets/m/back.json，和 assets/t/ 裡的 back_*、teak_*、wall_*）
第一夜從裡面往門口看，這些東西在背後，做得很簡單；第二夜從門口往裡面看，就換成這一份。位置和大小跟 static.json 裡的一樣，牆上烘好的陰影才對得起來。
要多裝 pillow。"""
from sdf import *
from PIL import Image
TEX=os.path.join(OUT,'../t/'); rg=np.random.default_rng(22)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def save(name,alb,mx,my,ro,q=(88,88),nsize=None):
    """alb：線性光的顏色；mx、my：法線往貼圖兩個方向歪多少；ro：粗糙度"""
    s=np.where(alb<=.0031308,alb*12.92,1.055*np.maximum(alb,1e-9)**(1/2.4)-.055); Image.fromarray((s*255).round().clip(0,255).astype('u1')).save(TEX+name+'_a.webp',quality=q[0],method=6)
    n=Image.fromarray((np.stack([mx*.5+.5,my*.5+.5,ro],-1)*255).round().clip(0,255).astype('u1'))
    if nsize: n=n.resize(nsize,Image.LANCZOS)
    n.save(TEX+name+'_n.jpg',quality=q[1],subsampling=0,optimize=True); print('  ',name,alb.shape[:2],[os.path.getsize(TEX+name+x)//1024 for x in('_a.webp','_n.jpg')],'KB')

# ==================== 會接起來的亂數（四邊相接） ====================
def field(h,w,fu,fv,seed,su=.55,sv=.55):
    """fu、fv：左右、上下方向大約一張圖幾個起伏"""
    r=np.random.default_rng(seed); u=np.abs(np.fft.fftfreq(w)*w); v=np.abs(np.fft.fftfreq(h)*h)[:,None]; a=np.exp(-.5*(np.log(np.maximum(u,.35)/fu)/su)**2)*np.exp(-.5*(np.log(np.maximum(v,.35)/fv)/sv)**2); f=np.fft.ifft2(np.fft.fft2(r.standard_normal((h,w)))*a).real; return f/f.std()
def shift(a,dx,dy):
    """照著 dx、dy（格）去取，邊緣繞回來"""
    h,w=a.shape; y,x=np.mgrid[0:h,0:w].astype(float); x=(x+dx)%w; y=(y+dy)%h; i=np.floor(x).astype(int); j=np.floor(y).astype(int); s,t=x-i,y-j; return (a[j%h,i%w]*(1-s)+a[j%h,(i+1)%w]*s)*(1-t)+(a[(j+1)%h,i%w]*(1-s)+a[(j+1)%h,(i+1)%w]*s)*t

# ---------- 木頭：細的直紋，偶爾彎一下 ----------
def teak(n=1024):
    iso=lambda f,s:field(n,n,f,f,s); w1=field(n,n,1.6,1.0,1)*20+field(n,n,5,2.2,2)*5; g=shift(field(n,n,9,.8,3,.5)*.62+field(n,n,26,.9,4,.45)*.46+field(n,n,64,1.3,5,.4)*.30,w1,0); ring=np.clip(np.sin(g*2.3+field(n,n,3,.8,6)*.8),-1,1); fib=shift(field(n,n,150,3.5,7,.35,.5),w1,0); fin=shift(field(n,n,300,9,8,.3,.5),w1,0)
    po=shift(field(n,n,210,16,9,.30,.45),w1,0); pore=sm(1.55,2.35,po); t=np.clip(.50+.20*g+.12*ring+.055*fib+.03*fin+.05*iso(4,10),0,1)
    d,m,l=np.array((.062,.030,.016)),np.array((.142,.074,.040)),np.array((.235,.135,.074)); c=np.where(t[...,None]<.5,d+(m-d)*(t*2)[...,None],m+(l-m)*(t*2-1)[...,None]); c=c*(1-.55*pore)[...,None]*(1+.05*iso(2.2,11))[...,None]
    h=.10*g+.22*fib+.16*fin-1.0*pore; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5; save('teak',c,np.clip(-gx*.26,-.6,.6),np.clip(-gy*.26,-.6,.6),np.clip(.47-.05*t+.22*pore+.03*iso(6,12),.2,.9),(84,84),(768,768))
# ---------- 牆：抹平的灰泥，斜著的光照過去，看得到一道一道抹刀的邊 ----------
def wall(n=1024,m=1.30):
    """n：格；m：一張圖是牆上幾公尺"""
    iso=lambda f,s,k=.5:field(n,n,f,f,s,k,k); px=m/n; y,x=np.mgrid[0:n,0:n]*px; H=.00100*iso(1.8,30)+.00042*iso(4.2,31)+.00014*iso(10,32); r=np.random.default_rng(9); tone=np.zeros((n,n))
    for i in range(74):                                                                                                         # 每一刀：一片很平的面，一邊刮出細細的一條邊
        cx,cy,a=r.random()*m,r.random()*m,r.normal(.5,.55)+(np.pi if r.random()<.5 else 0); L,w=r.uniform(.16,.36),r.uniform(.030,.062); k=r.normal(0,1.6); dx,dy=(x-cx+m/2)%m-m/2,(y-cy+m/2)%m-m/2; u=dx*np.cos(a)+dy*np.sin(a); v=-dx*np.sin(a)+dy*np.cos(a)-k*u*u/2
        e=sm(L/2,L/2*.45,np.abs(u)); b=e*sm(w*1.05,w*.55,np.abs(v)); H=H*(1-.45*b)+b*(r.normal(0,.010)*v); H+=r.uniform(.05,.17)*1e-3*e*np.exp(-((v-w)/np.where(v>w,.0016,.0042))**2)*(.6+.4*np.sin(u*r.uniform(20,60)+i)); tone+=r.normal(0,.5)*b
    fine=.000022*iso(170,53,.45)+.000018*iso(360,54,.3); pit=sm(2.9,3.6,iso(150,55,.35)); H=H+fine-.00022*pit; gx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*px); gy=(np.roll(H,-1,0)-np.roll(H,1,0))/(2*px)
    c=np.array((.560,.485,.385))*(1+.040*iso(2.0,60)+.028*iso(6,61)+.016*iso(18,62)+.012*tone+.012*iso(70,63)-.10*pit)[...,None]*(1+np.array((0,.010,.024))*iso(3,64)[...,None]); print('   牆的坡度',np.percentile(np.hypot(gx,gy),(50,90,99)).round(3)); save('wall',np.clip(c,0,1),np.clip(-gx*2.1,-.7,.7),np.clip(-gy*2.1,-.7,.7),np.clip(.80+.02*iso(5,65)-.03*np.clip(tone,-1,1),.4,.95),(82,86),(768,768))

# ==================== 形狀 ====================
G={}                                                                                                                            # 同一種貼圖的東西放在一起
def put(tex,V,N,T,uv,rgb,a=None): G.setdefault(tex,[]).append((V,N,T,uv,np.broadcast_to(np.array(rgb,float),(len(V),3)).copy()))
def grid_tri(nu,nv): i=(np.arange(nv-1)[:,None]*nu+np.arange(nu-1)).ravel(); return np.concatenate([np.stack([i,i+1,i+nu+1],-1),np.stack([i,i+nu+1,i+nu],-1)])
def face_out(V,N,T): f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); k=(f*N[T].sum(1)).sum(-1)<0; T=T.copy(); T[k]=T[k][:,::-1]; return T
def rbox(lo,hi,r=.004,grain=0,seg=.08,rgb=(1,1,1),skip=('+z',),tex='teak',tile=(.46,.95)):
    """圓角的木板。grain：木紋順著哪個方向（0 x、1 y、2 z）"""
    lo,hi=np.array(lo,float),np.array(hi,float); off=rg.random(2); c=np.array(rgb,float)*(1+rg.normal(0,.05))
    for ax in range(3):
        for sg in(-1,1):
            if '-+'[sg>0]+'xyz'[ax] in skip: continue
            b,d=[k for k in range(3) if k!=ax]; L=[]
            for k in(b,d): m=max(1,int(np.ceil((hi[k]-lo[k]-2*r)/seg))); L.append(np.concatenate([[lo[k]],np.linspace(lo[k]+r,hi[k]-r,m+1),[hi[k]]]))
            B,D=np.meshgrid(*L,indexing='xy'); q=np.zeros(B.shape+(3,)); q[...,b]=B; q[...,d]=D; q[...,ax]=hi[ax] if sg>0 else lo[ax]; q=q.reshape(-1,3); i=np.clip(q,lo+r,hi-r); n=q-i; n/=np.linalg.norm(n,axis=1,keepdims=True); V=i+n*r; al=grain if grain!=ax else b; ac=[k for k in range(3) if k!=ax and k!=al][0]
            put(tex,V,n,face_out(V,n,grid_tri(len(L[0]),len(L[1]))),np.stack([V[:,ac]/tile[0]+off[0]+ax*.31,V[:,al]/tile[1]+off[1]],-1),c)
def smooth(P,n):
    """通過這些點的平滑線（折角的地方放兩個很近的點）"""
    P=np.array(P,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); t=np.linspace(0,s[-1],n); return np.stack([interp(t,s,P[:,0]),interp(t,s,P[:,1])],-1),t
def lathe(at,P,n,seg=48,tex='own',rect=(0,0,1,1),rgb=(1,1,1),axis='y',wave=None,uvs=None):
    """繞一圈的東西。P：輪廓 (半徑, 高度)，從外面底部往上、再往裡面；rect：在貼圖裡佔哪一塊"""
    Q,t=smooth(P,n); d=np.gradient(Q,axis=0); nr,ny=d[:,1],-d[:,0]; l=np.hypot(nr,ny)+1e-12; th=np.linspace(0,2*np.pi,seg+1); R=Q[:,0][:,None]+(wave(t[:,None]/t[-1],th[None]) if wave else 0); x,z=R*np.cos(th),R*np.sin(th); y=np.repeat(Q[:,1][:,None],seg+1,1)
    V=np.stack([x,y,z],-1); N=np.stack([(nr/l)[:,None]*np.cos(th),np.repeat((ny/l)[:,None],seg+1,1),(nr/l)[:,None]*np.sin(th)],-1)
    if wave: du=np.gradient(V,axis=1); du[:,0]=du[:,-1]=(V[:,1]-V[:,-2])/2; dv=np.gradient(V,axis=0); N2=np.cross(dv,du); N2/=np.linalg.norm(N2,axis=-1,keepdims=True)+1e-12; N=np.where((N2*N).sum(-1,keepdims=True)<0,-N2,N2)
    V,N=V.reshape(-1,3),N.reshape(-1,3); u=np.tile(np.linspace(0,1,seg+1),n); v=np.repeat(t/t[-1],seg+1); uv=np.stack([rect[0]+u*(rect[2]-rect[0]),rect[1]+v*(rect[3]-rect[1])],-1) if uvs is None else np.stack([u*uvs[0],v*uvs[1]],-1); T=face_out(V,N,grid_tri(seg+1,n))
    if axis=='z': V,N=[np.stack([a[:,0],a[:,2],-a[:,1]],-1) for a in(V,N)]; T=face_out(V,N,T)
    put(tex,V+np.array(at),N,T,uv,rgb); return t[-1],Q

# ---------- 櫃子：上面一排抽屜，下面是門 ----------
X0,X1,ZF,TOP=-.05,1.15,1.04,.30; WOOD=(1.,.97,.95); DARK=(.72,.70,.70); boxes=[]
def cabinet():
    P=.036; W=(X1-X0-4*P)/3; xs=[X0+i*(W+P) for i in range(4)]; zb=1.10
    rbox((X0-.040,TOP,1.000),(X1+.040,TOP+.030,1.452),.0075,0,rgb=(1.08,1.05,1.02),skip=('+z','-y'))                                                    # 檯面
    rbox((X0-.014,TOP-.016,ZF-.014),(X1+.014,TOP+.001,1.45),.006,0,rgb=DARK,skip=('+z','+y'))                                                             # 檯面下的線板
    for x in xs: rbox((x,-.90,ZF),(x+P,TOP-.014,zb),.003,1,rgb=WOOD,skip=('+z','-y','+y'))                                                                 # 直的框
    rbox((X0,-.90,ZF+.004),(X0+.02,TOP-.014,1.45),.002,1,rgb=WOOD,skip=('+x','+z','-y','+y')); rbox((X1-.02,-.90,ZF+.004),(X1,TOP-.014,1.45),.002,1,rgb=WOOD,skip=('-x','+z','-y','+y'))     # 側板
    for y0,y1 in((.258,TOP-.014),(.116,.146),(-.80,-.77)): rbox((X0+.004,y0,ZF+.0015),(X1-.004,y1,zb),.0025,0,rgb=WOOD)                                    # 橫的框
    rbox((X0+.01,-.90,1.072),(X1-.01,TOP-.02,1.09),.001,1,rgb=(.30,.28,.28),skip=('+z','+x','-x','+y','-y'),seg=.2)                                          # 縫裡面是暗的
    for i in range(3):
        a,b=xs[i]+P+.0025,xs[i+1]-.0025; rbox((a,.1485,ZF+.005),(b,.2555,1.08),.0035,0,rgb=(1.05,1.0,.97)); rbox((a+.020,.1665,ZF+.0015),(b-.020,.2375,1.06),.0055,0,rgb=(1.10,1.04,1.0))         # 抽屜
        knob(((a+b)/2,.202,ZF+.0015)); y0,y1=-.7675,.1135; F=.046
        for q0,q1,gr in(((a,y0),(a+F,y1),1),((b-F,y0),(b,y1),1),((a+F+.0004,y1-F),(b-F-.0004,y1),0),((a+F+.0004,y0),(b-F-.0004,y0+F),0)): rbox((*q0,ZF+.005),(*q1,1.08),.0032,gr,rgb=(1.04,1.0,.97))      # 門框
        rbox((a+F-.002,y0+F-.002,ZF+.017),(b-F+.002,y1-F+.002,1.08),.002,1,rgb=(.92,.88,.86)); rbox((a+F+.022,y0+F+.022,ZF+.0105),(b-F-.022,y1-F-.022,1.07),.0062,1,rgb=(1.06,1.0,.96))             # 門中間的板子
        knob((a+F*.5 if i!=1 else b-F*.5,.022,ZF+.005))
    boxes.extend([((X0,-.9,ZF+.004),(X1,TOP-.014,1.45)),((X0-.04,TOP,1.0),(X1+.04,TOP+.03,1.45))])
BRASS=(.52,.36,.17)
def knob(p): lathe(p,[(.0085,0),(.0088,.0012),(.0052,.0030),(.0045,.0065),(.0062,.0090),(.0108,.0125),(.0112,.0160),(.0085,.0195),(.0040,.0212),(.0001,.0216)],14,20,'brass',axis='z',rgb=BRASS,uvs=(1,.3))

# ---------- 罐子、碗：貼圖自己畫 ----------
S=1024; ALB=np.zeros((S,S,3)); MX=np.zeros((S,S)); MY=np.zeros((S,S)); RO=np.full((S,S),.5)
def paint(rect,L,Q,fn,pad=2):
    """rect：貼圖裡的哪一塊（格）；L：輪廓有多長；fn(s, th, r, y, X) → 顏色、高低（公尺）、粗糙度"""
    x0,y0,x1,y1=rect; w,h=x1-x0,y1-y0; j,i=np.mgrid[-pad:h+pad,-pad:w+pad]; s=np.clip((j+.5)/h,0,1)*L; th=((i+.5)/w)%1*2*np.pi; t=np.linspace(0,L,len(Q)); r=np.interp(s,t,Q[:,0]); y=np.interp(s,t,Q[:,1]); X=np.stack([r*np.cos(th),y,r*np.sin(th)],-1); c,H,ro=fn(s,th,r,y,X); dv=L/h; du=2*np.pi*np.maximum(r,.004)/w
    gx=np.gradient(H,axis=1)/du; gy=np.gradient(H,axis=0)/dv; gu,gv=1/(du*w)*(w/S),1/(dv*h)*(h/S); m=np.maximum(gu,gv); ys=np.clip(j+y0,0,S-1); xs=np.clip(i+x0,0,S-1); ALB[ys,xs]=np.clip(c,0,1); MX[ys,xs]=np.clip(-gx*m/gu,-.8,.8); MY[ys,xs]=np.clip(-gy*m/gv,-.8,.8); RO[ys,xs]=np.clip(ro,.05,.95)
def spots(X,n,r0,r1,seed,hi):
    """鐵點：小小的深色斑"""
    r=np.random.default_rng(seed); sh=X.shape[:-1]; o=np.zeros(sh); k=X.reshape(-1,3); a=r.random((n,3)); th=a[:,0]*2*np.pi; y=a[:,1]*hi; R=r0+(r1-r0)*a[:,2]**3
    t0=np.arctan2(k[:,2],k[:,0]); rad=np.hypot(k[:,0],k[:,2]); O=o.ravel()
    for i in range(n): d=np.hypot((np.angle(np.exp(1j*(t0-th[i]))))*rad,k[:,1]-y[i]); O=np.maximum(O,1-sm(R[i]*.6,R[i]*1.25,d))
    return O.reshape(sh)
CLAY=np.array((.250,.150,.095))
def runs(th,seed,n=17):
    """上面那層釉往下流：一條一條圓頭的，長短不一（0 到 1）"""
    r=np.random.default_rng(seed); o=np.zeros_like(th)
    for i in range(n): d=np.abs(np.angle(np.exp(1j*(th-(i+r.uniform(-.3,.3))*2*np.pi/n))))/(np.pi/n*r.uniform(.75,1.35)); o=np.maximum(o,r.uniform(.15,1)**1.3*np.sqrt(np.clip(1-d*d,0,1)))
    return o
def glaze(base,edge,foot=.007,seed=1,drip=None,rough=.22,spot=0,shine=.05,pool=.35,lip=None):
    """base：釉色；edge：口緣、轉折處釉比較薄的顏色；foot：底下沒上釉的高度；drip：(另一層釉的顏色, 流到哪個高度, 流多長)"""
    base,edge=np.array(base),np.array(edge)
    def f(s,th,r,y,X):
        n1,n2,n3=noise(X+seed,34),noise(X+seed*2,95),noise(X+seed*3,330); ring=np.sin(y*2*np.pi/.0064+1.7*noise(X*(.25,1,.25)+seed*4,42))*(.35+.65*sm(-.3,.5,noise(X*(.2,1,.2)+seed*5,26))); c=base*(1+.075*n1+.045*n2+.02*n3)[...,None]*(1+.014*ring)[...,None]; H=.000020*ring+.00010*n1+.000012*n2; top=y.max(); lo=sm(foot+.030,foot+.002,y); c=c*(1-pool*.55*lo)[...,None]                       # 釉往下流，底下厚、顏色深
        if spot: k=spots(X,spot,.0005,.0015,seed,top); c=c*(1-k[...,None])+np.array((.075,.042,.026))*k[...,None]*(.6+.4*(1-k))[...,None]
        ro=rough+shine*n1*.5+.02*n2
        if drip is not None:
            dc,dy,dl=np.array(drip[0]),drip[1],drip[2]; g=y-(dy-dl*runs(th,seed)+.0012*noise(X+seed,60)); k=sm(-.0010,.0012,g); c=c*(1-k)[...,None]+dc*(1+.07*n1+.05*n2)[...,None]*k[...,None]*(1-.28*np.exp(-(np.maximum(g,0)/.0035)**2))[...,None]; H=H+.00030*sm(-.0016,.0024,g)*(1-.40*sm(.003,.014,g)); ro=ro-.02*k
        if lip is not None: k=np.exp(-((s-lip)/.0024)**2); c=c*(1-k)[...,None]+edge*k[...,None]
        k=1-sm(foot-.0007,foot+.0007,y+.0009*n2+.0006*n1); c=c*(1-k)[...,None]+CLAY*(1+.10*n3+.08*n2)[...,None]*k[...,None]; H=H+.00022*n3*k-.0003*k; ro=ro*(1-k)+.84*k; return c,H,ro
    return f
def pot(at,P,n,rect,fn,seg=48,**k):
    L,Q=lathe(at,P,n,seg,rect=tuple((np.array(rect)+(.5,.5,-.5,-.5))/S),**k); paint(rect,L,smooth(P,400)[0],fn); return L
BY=TOP+.030; ZJ=1.24
def jars():
    # 深褐色的甕，木頭蓋子
    P=[(.036,0),(.041,.0015),(.0425,.006),(.053,.040),(.0598,.085),(.0585,.118),(.049,.146),(.0385,.160),(.0355,.167),(.0365,.173),(.0385,.1765),(.0380,.1795),(.0350,.1802),(.0325,.1780),(.0315,.170)]; pot((.10,BY,ZJ),P,40,(0,0,512,254),glaze((.040,.021,.013),(.230,.100,.035),.009,3,((.110,.042,.016),.128,.030),.17,lip=.2235))
    lathe((.10,BY+.1785,ZJ),[(.0330,-.004),(.0335,.0010),(.0405,.0016),(.0418,.0040),(.0405,.0085),(.030,.0110),(.0125,.0122),(.0072,.0150),(.0078,.0185),(.0112,.0225),(.0118,.0270),(.0085,.0308),(.0001,.0320)],26,36,'teak',rgb=(1.55,1.45,1.30),uvs=(.42,.10))
    # 米白色的矮罐，蓋子是一套的
    P=[(.040,0),(.0445,.0015),(.0460,.006),(.0590,.030),(.0655,.062),(.0625,.092),(.0505,.112),(.0440,.1185),(.0432,.1215),(.0445,.1240),(.0420,.1250),(.0400,.1215)]; cream=(.560,.480,.350); pot((.27,BY,ZJ),P,36,(516,0,1024,254),glaze(cream,(.300,.165,.080),.008,5,spot=70,rough=.24,lip=.171))
    pot((.27,BY+.1235,ZJ),[(.0400,0),(.0470,.0004),(.0482,.0026),(.0465,.0052),(.0330,.0128),(.0150,.0170),(.0078,.0195),(.0070,.0225),(.0105,.0265),(.0122,.0315),(.0098,.0362),(.0001,.0385)],28,(516,516,766,766),glaze(cream,(.300,.165,.080),-.01,6,spot=26,rough=.24,lip=.0085))
    # 灰藍色的高瓶
    P=[(.034,0),(.0385,.0015),(.0400,.006),(.0490,.050),(.0540,.100),(.0510,.150),(.0400,.186),(.0265,.206),(.0215,.218),(.0215,.228),(.0262,.2365),(.0268,.2392),(.0240,.2400),(.0195,.2350),(.0180,.222)]; pot((.48,BY,ZJ),P,42,(0,260,512,510),glaze((.150,.245,.255),(.300,.250,.170),.008,7,((.255,.345,.335),.150,.036),.25,lip=.300))
    # 暗紅色的圓罐，用布蓋著、棉繩綁起來
    P=[(.044,0),(.0500,.0015),(.0515,.006),(.0700,.030),(.0800,.066),(.0750,.098),(.0600,.118),(.0520,.125),(.0510,.131)]; pot((.80,BY,ZJ),P,32,(516,260,1024,510),glaze((.270,.058,.038),(.360,.170,.090),.008,9,((.200,.030,.022),.100,.026),.19))
    fold=lambda t,th:.0046*sm(.56,1,t)*(np.sin(th*12+1.1*np.sin(th*2+1))+.30*np.sin(th*25+2)); lathe((.80,BY,ZJ),[(.0001,.1440),(.020,.1436),(.040,.1412),(.0510,.1365),(.0548,.1300),(.0540,.1255),(.0580,.1215),(.0690,.1160),(.0800,.1085),(.0868,.1000)],28,96,'linen',rgb=(.95,.86,.70),wave=fold,uvs=(5,2))
    for y,r in((.1264,.0552),(.1240,.0553)): lathe((.80,BY+y,ZJ),[(r-.0010+.0013*np.cos(a),.0013*np.sin(a)) for a in np.linspace(np.pi,3*np.pi,9)],9,40,'linen',rgb=(.42,.13,.09),uvs=(9,.2))
    # 灰白色的高罐
    P=[(.034,0),(.0385,.0015),(.0400,.006),(.0470,.040),(.0535,.090),(.0515,.128),(.0430,.152),(.0385,.160),(.0380,.1635),(.0392,.1660),(.0368,.1668),(.0350,.1630)]; ash=(.520,.465,.370); pot((1.0,BY,ZJ),P,36,(0,516,512,766),glaze(ash,(.330,.190,.095),.008,11,((.120,.075,.045),.146,.030),.22,spot=40,lip=.205))
    pot((1.0,BY+.1655,ZJ),[(.0340,0),(.0402,.0004),(.0412,.0024),(.0395,.0050),(.0280,.0115),(.0125,.0150),(.0068,.0172),(.0062,.0200),(.0095,.0235),(.0108,.0280),(.0085,.0322),(.0001,.0345)],26,(772,516,1024,766),glaze((.120,.075,.045),(.330,.190,.095),-.01,12,rough=.22,lip=.0075))
    for x,r,h in((.10,.060,.18),(.27,.066,.15),(.48,.054,.21),(.80,.080,.14),(1.0,.054,.18)): boxes.append(('cyl',(x,BY,ZJ),r,h))
SY=.371; ZB=1.35
def bowls():
    P=[(.0225,.0045),(.0235,.0008),(.0262,0),(.0275,.0012),(.0272,.0070),(.0300,.0090),(.0440,.0190),(.0585,.0345),(.0655,.0490),(.0672,.0535),(.0668,.0546),(.0655,.0540),(.0625,.0440),(.0540,.0310),(.0390,.0175),(.0200,.0115),(.0001,.0105)]; L,Q=smooth(P,400)[1][-1],smooth(P,400)[0]; at=lambda y,o:np.interp(y,Q[:200,1],np.linspace(0,L,400)[:200])
    def line(two):
        g=glaze((.560,.520,.440),(.300,.200,.120),.0040,14 if two else 15,rough=.17,spot=24,pool=.15)
        def f(s,th,r,y,X):
            c,H,ro=g(s,th,r,y,X); w=.0004*noise(X,120); ou=s<L*.60; q=lambda y0,k:np.exp(-((y-y0-w)/k)**2)*ou; b=np.clip(q(.0475,.0009)+.9*q(.0112,.0008)+(.85*q(.0440,.0005) if two else 0),0,1)*(.75+.25*noise(X+4,260).clip(-1,1)); c=c*(1-b)[...,None]+np.array((.050,.085,.150))*b[...,None]; return c,H,ro
        return f
    R=((0,772,512,1022),(516,772,1024,1022)); painted=set()
    for x,n in((-1.2,3),(-1.03,2),(-.86,3),(-.69,1)):
        for k in range(n):
            t=(k+int(x*100))%2; rect=R[t]; f=(np.array(rect)+(.5,.5,-.5,-.5))/S; a=len(G.get('own',[])); lathe((x+rg.normal(0,.0012),SY+k*.0165,ZB+rg.normal(0,.0012)),P if k==n-1 else P[:12],30 if k==n-1 else 22,44,rect=tuple(f) if k==n-1 else (f[0],f[1],f[2],f[1]+(f[3]-f[1])*smooth(P[:12],9)[1][-1]/L))
            if t not in painted: paint(rect,L,Q,line(t)); painted.add(t)
        boxes.append(('cyl',(x,SY,ZB),.055,.045+.0165*(n-1)))
def shelf():
    rbox((-1.35,.349,1.262),(-.55,.371,1.452),.0055,0,rgb=(1.02,.98,.95)); boxes.append(((-1.35,.349,1.262),(-.55,.371,1.452)))
    for x in(-1.235,-.665):                                                                                                                  # 層板下面的木托架：前面是一道弧線
        a=np.linspace(0,np.pi/2,15); z,y=1.452-.158*(1-np.sin(a))**.9-.012,.350-.128*(1-np.cos(a))**.9-.012; z=np.concatenate([[z[0]]*2,z,[1.440]]); y=np.concatenate([[.350,y[0]+.0004],y,[.203]]); n=len(z); w=.0105
        for sx in(-1,1): V=np.concatenate([np.stack([np.full(n,x+sx*w),y,z],-1),np.stack([np.full(n,x+sx*w),np.full(n,.350),z],-1)]); T=grid_tri(n,2); N=np.tile((sx,0.,0.),(len(V),1)); put('teak',V,N,face_out(V,N,T),np.stack([V[:,2]/.46,V[:,1]/.95],-1),(.86,.82,.80))
        V=np.concatenate([np.stack([np.full(n,x-w),y,z],-1),np.stack([np.full(n,x+w),y,z],-1)]); N=np.stack([np.zeros(n),-np.gradient(z),np.gradient(y)],-1); N[:2]=(0,0,-1); N/=np.linalg.norm(N,axis=1,keepdims=True); N=np.concatenate([N,N]); put('teak',V,N,face_out(V,N,grid_tri(n,2)),np.stack([V[:,0]/.46+.3,np.tile(np.arange(n)*.012,2)],-1),(.92,.88,.85)); boxes.append(((x-w,.23,1.40),(x+w,.35,1.45)))

def near(p):
    """只用來算角落的陰影"""
    d=1.450-p[...,2]
    for b in boxes:
        if b[0]=='cyl': c=np.array(b[1]); q=p-c; e=np.stack([np.hypot(q[...,0],q[...,2])-b[2],np.abs(q[...,1]-b[3]/2)-b[3]/2],-1)
        else: lo,hi=np.array(b[0]),np.array(b[1]); e=np.abs(p-(lo+hi)/2)-(hi-lo)/2
        d=np.minimum(d,np.linalg.norm(np.maximum(e,0),axis=-1)+np.minimum(e.max(-1),0))
    return d
if __name__=='__main__':
    import sys
    if 'tex' in sys.argv or len(sys.argv)<2: teak(); wall()
    if 'mesh' in sys.argv or len(sys.argv)<2:
        cabinet(); jars(); shelf(); bowls(); M=Model(lambda V,N:N[:,2]>.42); SS={'linen':.18}
        for tex,L in G.items():
            o=np.cumsum([0]+[len(a[0]) for a in L]); V,N,uv,c=(np.concatenate([a[k] for a in L]) for k in(0,1,3,4)); T=np.concatenate([a[2]+k for a,k in zip(L,o)]); a=ao(V+N*.0015,N,near,(.010,.030,.075,.15),.22)
            if tex=='teak': a*=1-.45*sm(.012,.017,V[:,2]-ZF)*(V[:,1]<.29)*(V[:,2]<1.1)*(V[:,0]>X0+.01)*(V[:,0]<X1-.01)                                 # 門板凹進去的地方暗一點
            M.add(V,N,T,uv,c,a,'steel' if tex=='brass' else tex,SS.get(tex,0.)); M.g[-1]['metal']=.75 if tex=='brass' else 0
        M.save('back'); save('back',ALB,MX,MY,RO,(88,86))
