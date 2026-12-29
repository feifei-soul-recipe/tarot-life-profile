"""手的細節：手指的粗細、指背的皺褶、指甲、血管、皮膚的顏色。左手（hands.py）和右手（grip.py）都用這一份。
形狀做成三角網；皺褶、指甲這些很細的東西烘成每隻手自己的貼圖（assets/t/cookhand_*、cookfore_*），模型才不會太大。
要多裝兩個套件：pip install pillow xatlas（xatlas 用來把皮膚攤平成一張圖）。"""
from sdf import *
nz=lambda v:np.array(v,float)/np.linalg.norm(v)
gs=lambda x,w:np.exp(-(x/w)**2)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def wob(x,seed,f=1.):
    """一條平滑的亂數線"""
    r=np.random.default_rng(seed).standard_normal(64); q=x*f+20; i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); return r[i%64]*(1-t)+r[(i+1)%64]*t

# ==================== 手指 ====================
# 從指根（0）、第一個關節（1）、第二個關節（2）到指腹中心（3），寬、指背、指腹各是半徑的幾倍。關節寬一點、指節中間細一點，指腹有肉，指尖的背面比較平
STN=(-.3, 0,   .30, .55, .82, 1.0, 1.18,1.5, 1.82,2.0, 2.18,2.5, 2.8, 3.0)
WID=(1.02,1.02,.985,.950,.985,1.020,.995,.950,.975,1.000,1.005,1.025,1.000,.975)
BAK=(.98, .97, .90, .86, .92, .985,.930,.850,.880,.910,.870,.800,.745,.720)
PAD=(1.02,1.03,1.09,1.10,1.02,.960,1.02,1.08,1.00,.950,1.02,1.10,1.06,1.00)
THW=(1.02,1.02,.985,.950,.985,1.020,.960,.930,.990,1.030,1.040,1.070,1.030,.985)          # 大拇指：末節寬一點、扁一點
THB_=(.98,.97, .90, .86, .92, .970,.910,.850,.880,.900,.850,.770,.710,.690)
class Digit:
    """J：指根、兩個關節、指腹中心；R：這四個地方的半徑；up：指背大概的方向；hinge：關節的轉軸（彎起來的手指才需要）"""
    def __init__(s,J,R,up,hinge=None,thumb=False,crease=1.,nail=(.0118,.0062),seed=1):
        J=np.array(J,float); s.J=J; s.R=np.array(R,float); s.thumb=thumb; s.crease=crease; s.nail=nail; s.seed=seed; L=np.linalg.norm(np.diff(J,axis=0),axis=1); d=np.diff(J,axis=0)/L[:,None]; c=[0]+[min(.42*L[k-1],.42*L[k],.0080) for k in(1,2)]+[0]; P=[]; S=[]
        for i in range(3):
            a,b=J[i]+d[i]*c[i],J[i+1]-d[i]*c[i+1]; t=np.linspace(0,1,5)[:,None]; P+=list(a+(b-a)*t); S+=list(i+(c[i]+(L[i]-c[i]-c[i+1])*t[:,0])/L[i])
            if i<2: t=np.linspace(0,1,7)[1:-1,None]; e=J[i+1]+d[i+1]*c[i+1]; P+=list((1-t)**2*b+2*t*(1-t)*J[i+1]+t*t*e); S+=list(np.interp(t[:,0],(0,.5,1),(i+1-c[i+1]/L[i],i+1,i+1+c[i+1]/L[i+1])))
        P=np.array(P); s.P=P; s.st=np.array(S); s.AB=np.diff(P,axis=0); s.l2=(s.AB**2).sum(1); ln=np.sqrt(s.l2); s.al=np.concatenate([[0],np.cumsum(ln)]); T=s.AB/ln[:,None]; T=np.concatenate([T[:1],T[:-1]+T[1:],T[-1:]]); T/=np.linalg.norm(T,axis=1,keepdims=True)
        if hinge is not None:
            h=nz(hinge); D=np.cross(h,T); D/=np.linalg.norm(D,axis=1,keepdims=True); D=D if D[0]@np.array(up)>0 else -D
        else: u=np.array(up,float); D=u-T*(T@u)[:,None]; D/=np.linalg.norm(D,axis=1,keepdims=True)
        s.T,s.D,s.S=T,D,np.cross(T,D); s.aJ=np.interp((0,1,2,3),s.st,s.al); s.mid=P.mean(0); s.big=np.linalg.norm(P-s.mid,axis=1).max()+s.R.max()*1.1
    def local(s,p):
        """每個點在手指上的位置：st 第幾節、al 沿著手指走了多遠、x 往側面、y 往指背、z 超過指尖多少（負的是在指根後面）、d 離中線多遠"""
        if len(p)==0: return np.zeros((6,0))
        o=[]
        for i in range(0,len(p),30000):
            q=p[i:i+30000]; w=q[:,None]-s.P[:-1]; t=np.clip((w*s.AB).sum(-1)/s.l2,0,1); e=((w-t[...,None]*s.AB)**2).sum(-1); j=e.argmin(1); r=np.arange(len(q)); t=t[r,j]; v=w[r,j]-t[:,None]*s.AB[j]; m=lambda A:(lambda a:a/np.linalg.norm(a,axis=1,keepdims=True))((1-t)[:,None]*A[j]+t[:,None]*A[j+1])
            o.append(np.stack([s.st[j]+t*(s.st[j+1]-s.st[j]),s.al[j]+t*(s.al[j+1]-s.al[j]),(v*m(s.S)).sum(1),(v*m(s.D)).sum(1),np.where(j==len(s.l2)-1,np.maximum((v*s.T[-1]).sum(1),0),np.where(j==0,np.minimum((v*s.T[0]).sum(1),0),0)),np.sqrt(e[r,j])]))
        return np.concatenate(o,1)
    def half(s,st):
        r=interp(st,(-.3,0,1,2,3),(s.R[0]*1.03,*s.R)); return r*interp(st,STN,THW if s.thumb else WID),r*interp(st,STN,THB_ if s.thumb else BAK),r*interp(st,STN,PAD)
    def sdf(s,p):
        sh=p.shape[:-1]; p=p.reshape(-1,3); far=np.linalg.norm(p-s.mid,axis=1)-s.big; o=far+.004; m=far<.014; o[m]=s._sdf(p[m]); return o.reshape(sh)
    def _sdf(s,p):
        st,al,x,y,z,d=s.local(p); a,b,c=s.half(st); e=2.3; k=((np.abs(x)/a)**e+(np.abs(y)/np.where(y>0,b,c))**e+(np.abs(z)/np.where(z>0,s.R[3]*1.06,s.R[0]))**e)**(1/e); return d*(1-1/np.maximum(k,1e-4))
    # ---------- 皺褶和指甲：回傳往外鼓多少（公尺）、有多深的紋、指甲（0–1）、指甲上的位置 ----------
    def fine(s,p):
        st,al,x,y,z,d=s.local(p); a,b,c=s.half(st); ph=np.arctan2(x/a,y/np.where(y>0,b,c)); h=np.zeros(len(p)); cr=np.zeros(len(p)); on=np.exp(-(ph/1.15)**6); un=np.exp(-((np.pi-np.abs(ph))/1.25)**6)
        def line(u,dep,w,win):
            nonlocal h,cr
            g=gs(u,w); h=h-dep*win*g+.40*dep*win*(gs(u-2.1*w,1.1*w)+gs(u+2.1*w,1.1*w)); cr=np.maximum(cr,win*g*min(1,dep/.00030))
        r=np.random.default_rng(s.seed)
        for k,us,dep in((1,(-.0064,-.0049,-.0035,-.0022,-.0008,.0006,.0020,.0034,.0050),.00030),(2,(-.0027,-.0014,-.0002,.0011,.0024),.00020)):
            q=al-s.aJ[k]
            if s.thumb and k==1: dep*=.5
            for i,u0 in enumerate(us):
                e=1-(abs(u0)/.0075)**2*.55; line(q-u0*(1-.20*ph**2)-.00032*wob(ph,s.seed*31+i+k*9,2.6),dep*s.crease*e*r.uniform(.55,1.),.00034,on)
        for k,us,dep in((1,(-.0011,.0012),.00050),(2,(.0002,),.00045)):
            for i,u0 in enumerate(us): line(al-s.aJ[k]-u0-.0004*wob(ph,s.seed*17+i+k*5,1.7),dep*r.uniform(.8,1.),.00046,un)
        # 指甲
        ln,wn=s.nail; U=al+np.maximum(z,0)-(s.aJ[3]+s.R[3]*.80-ln/2); A=U/(ln/2); B=x/wn; m=np.where(A<0,2.5,3.0); e=(np.abs(A)**m+np.abs(B)**m)**(1/m); g=(e-1)*min(ln/2,wn); top=(1-sm(1.20,1.55,np.abs(ph)))*sm(1.9,2.1,st); nl=top*(1-sm(-.00012,.00016,g)); side=1-sm(.45,.85,A)
        h=h+top*(side*.00038*gs(g-.0009,.0010)-.00034*gs(g-.00004,.00026)+nl*(-.00012*side+.000008*np.sin(x*2*np.pi/.0011))); cr=np.maximum(cr,top*.80*gs(g-.00008,.00024))
        return h,cr,nl,A,B,st,ph,al
    def tint(s,st,ph):
        """關節、指尖紅一點"""
        on=np.exp(-(ph/1.5)**4); return .85*gs(st-1,.20)*on+.60*gs(st-2,.20)*on+.55*sm(2.35,2.95,st)+.25*(1-on)

# ==================== 烘成貼圖 ====================
def unwrap(V,N,T,size=1024,pad=5):
    import xatlas
    v=(V*100).astype('f4'); area=np.linalg.norm(np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]),axis=1).sum()/2                       # 用公分算：公尺的數字太小，它會切得很碎
    A=xatlas.Atlas(); A.add_mesh(v,T.astype('u4'),N.astype('f4')); c=xatlas.ChartOptions(); c.max_iterations=1; c.max_cost=6; c.normal_deviation_weight=1.
    o=xatlas.PackOptions(); o.resolution=0; o.texels_per_unit=float(np.sqrt(size*size*.60/area)); o.padding=pad; o.bilinear=True; A.generate(c,o); vm,I,uv=A[0]; print('   攤平：',A.chart_count,'片',A.width,'×',A.height,'每公分',round(o.texels_per_unit),'格'); return vm,I.astype(int),uv.astype(float),A.width,A.height
def raster(uv,T,w,h):
    """貼圖上每一格落在哪個三角形的哪裡"""
    U=uv*(w,h)-.5; idx=-np.ones((h,w),int); bc=np.zeros((h,w,3)); near=np.full((h,w),-9.)
    a,b,c=U[T[:,0]],U[T[:,1]],U[T[:,2]]; lo=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int)-1,0); hi=np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)+1,(w-1,h-1)); den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
    for t in range(len(T)):
        if abs(den[t])<1e-12: continue
        x=np.arange(lo[t,0],hi[t,0]+1); y=np.arange(lo[t,1],hi[t,1]+1)[:,None]; l0=((b[t,1]-c[t,1])*(x-c[t,0])+(c[t,0]-b[t,0])*(y-c[t,1]))/den[t]; l1=((c[t,1]-a[t,1])*(x-c[t,0])+(a[t,0]-c[t,0])*(y-c[t,1]))/den[t]; l2=1-l0-l1; m=np.minimum(np.minimum(l0,l1),l2)
        s=np.s_[lo[t,1]:hi[t,1]+1,lo[t,0]:hi[t,0]+1]; k=(m>-.35)&(m>near[s]) if True else None
        if k.any(): near[s][k]=np.minimum(m[k],0); idx[s][k]=t; bc[s][k]=np.stack([l0[k],l1[k],l2[k]],-1)
    return idx,bc
def spread(img,ok,n=10):
    """邊緣往外抹開，縮小的時候才不會有接縫"""
    img=img.copy(); ok=ok.copy()
    for _ in range(n):
        s=np.zeros_like(img); k=np.zeros(ok.shape)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            m=np.roll(ok,(dy,dx),(0,1)); s+=np.roll(img,(dy,dx),(0,1))*m[...,None]; k+=m
        f=(~ok)&(k>0); img[f]=s[f]/k[f][:,None]; ok=ok|f
    img[~ok]=img[ok].mean(0); return img
def bake(M,V,N,T,A,look,name,size=1024,sss=.40,ns=.9,q=(90,90),tag=None):
    """look(p,n,tag) → 往外鼓多少、顏色（線性光）、粗糙度。M：模型；A：每一點的陰影；tag：每一點屬於哪根手指（-1 是看離誰最近）"""
    from PIL import Image
    vm,T,uv,w,h=unwrap(V,N,T,size); V,N,A=V[vm],N[vm],A[vm]; tag=-np.ones(len(V),int) if tag is None else tag[vm]; idx,bc=raster(uv,T,w,h); ok=idx>=0; t=T[idx[ok]]; g_=tag[t[:,0]]; b=bc[ok][...,None]; P=(V[t]*b).sum(1); n=(N[t]*b).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True)
    # 跟網頁裡的算法一樣：貼圖的兩個方向在這個三角形上往哪裡
    e1,e2=V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]; u1,u2=uv[t[:,1]]-uv[t[:,0]],uv[t[:,2]]-uv[t[:,0]]; c2,c1=np.cross(e2,n),np.cross(n,e1); Tx=c2*u1[:,:1]+c1*u2[:,:1]; Ty=c2*u1[:,1:]+c1*u2[:,1:]; im=1/np.sqrt(np.maximum(np.maximum((Tx**2).sum(1),(Ty**2).sum(1)),1e-30)); Tx*=im[:,None]; Ty*=im[:,None]
    ta=np.cross(n,np.where(np.abs(n[:,:1])<.8,[[1.,0,0]],[[0,1.,0]])); ta/=np.linalg.norm(ta,axis=1,keepdims=True); tb=np.cross(n,ta); e=.00013; H=lambda q:look(q,n,g_)[0]
    ga=(H(P+ta*e)-H(P-ta*e))/(2*e); gb=(H(P+tb*e)-H(P-tb*e))/(2*e); g=-(ta*ga[:,None]+tb*gb[:,None])
    a11,a12,a22=(Tx*Tx).sum(1),(Tx*Ty).sum(1),(Ty*Ty).sum(1); r1,r2=(Tx*g).sum(1),(Ty*g).sum(1); dt=np.maximum(a11*a22-a12*a12,1e-9); mx,my=(a22*r1-a12*r2)/dt,(a11*r2-a12*r1)/dt; k=1/np.sqrt(1+mx**2+my**2)/ns; mx,my=mx*k,my*k; l=np.maximum(np.hypot(mx,my)/.95,1); mx,my=mx/l,my/l
    _,col,ro=look(P,n,g_); im_a=np.zeros((h,w,3)); im_n=np.zeros((h,w,3)); im_a[ok]=np.clip(col,0,1); im_n[ok]=np.stack([mx*.5+.5,my*.5+.5,ro],-1); im_a=spread(im_a,ok); im_n=spread(im_n,ok); srgb=np.where(im_a<=.0031308,im_a*12.92,1.055*np.maximum(im_a,1e-9)**(1/2.4)-.055)
    o=os.path.join(OUT,'../t/'); Image.fromarray((srgb*255).round().clip(0,255).astype('u1')).save(o+name+'_a.webp',quality=q[0],method=6); Image.fromarray((im_n*255).round().clip(0,255).astype('u1')).save(o+name+'_n.jpg',quality=q[1],subsampling=0,optimize=True)
    print('   貼圖',w,h,[os.path.getsize(o+name+x)//1024 for x in('_a.webp','_n.jpg')],'KB'); M.add(V,N,T,uv,(1,1,1),A,'own',sss); return M

# ==================== 皮膚的樣子 ====================
TONE=.66                     # 臉用的皮膚貼圖平均亮度是 .63，會再乘一次；手的膚色直接烘進貼圖，要自己乘，不然手會比臉白
SKIN=np.array((.62,.40,.29)); NAIL=np.array((.70,.450,.355))
def skin_look(digits,frame,veins=(),mcp=(),tone=TONE,wrist=None,soft=1.):
    """digits：手指；frame(p) → 手自己的座標（往大拇指、往指尖、往手背），原點在指節那一排的中間；veins：手背上的血管（那個座標裡的折線）；mcp：四個指節的位置"""
    def look(p,n,tag):
        q=frame(p); nb=frame(p+n*.001)-q; back=sm(.15,.60,nb[:,2]/.001); h=np.zeros(len(p)); cr=np.zeros(len(p)); red=np.zeros(len(p)); nail=np.zeros(len(p)); NA=np.zeros(len(p)); NB=np.zeros(len(p)); fg=np.zeros(len(p)); near=np.full(len(p),9.); who=np.zeros(len(p),int); al_=np.full((len(digits),len(p)),9.); far_=np.zeros(len(p))
        for i,D in enumerate(digits):
            w=np.linalg.norm(p-D.P.mean(0),axis=1)<.075; e=np.full(len(p),9.); e[w]=D.sdf(p[w]); al_[i]=e; m=e<near; m=np.where(tag>=0,tag==i,m); near=np.where(m,e,near); who=np.where(m,i,who)
        for i,D in enumerate(digits):
            k=np.nonzero((who==i)&(near<.004))[0]
            if len(k)==0: continue
            a,c,nl,A_,B_,st,ph,al=D.fine(p[k]); w=sm(.30,.62,st)*(1-sm(.0008,.0036,near[k])); far_[k]=sm(.34,.58,st); h[k]+=a*w; cr[k]=np.maximum(cr[k],c*w); red[k]=np.maximum(red[k],D.tint(st,ph)*w); nail[k]=nl; NA[k]=A_; NB[k]=B_; fg[k]=w
        v=np.zeros(len(p))
        for L,hh,ww in veins:
            L=np.array(L,float); d=np.full(len(p),9.); j=np.stack([q[:,0]+.0011*noise(p,95),q[:,1]+.0011*noise(p+3,95)],-1)
            for a,b in zip(L[:-1],L[1:]): ab=b-a; t=np.clip(((j-a)@ab)/(ab@ab),0,1); d=np.minimum(d,np.linalg.norm(j-a-t[:,None]*ab,axis=1))
            v=np.maximum(v,hh*gs(d,ww))
        v=v*back*(1-fg); h+=.00038*v
        for i,c in enumerate(mcp):
            d=np.stack([q[:,0]-c[0],q[:,1]-c[1]],-1); w=np.exp(-(d[:,0]/.0085)**4-(d[:,1]/.0080)**4)*back*(1-fg); red=np.maximum(red,.75*w)
            for j,u in enumerate((-.0046,-.0026,-.0008,.0012,.0032)): g=gs(d[:,1]-u-.0005*wob(d[:,0]*300,40+i*7+j),.00040); h-=.00010*soft*g*w; cr=np.maximum(cr,.32*g*w)
        if wrist is not None:
            for j,u in enumerate((-.0040,-.0012,.0022,.0058)): d=q[:,1]-wrist-u-.0010*wob(q[:,0]*120,70+j); w=back*np.exp(-(q[:,0]/.021)**4); g=gs(d,.00048); h-=.00013*g*w; cr=np.maximum(cr,.30*g*w)
        # 皮膚上細細的紋：兩種大小的網格
        n1,n2=noise(p,880),noise(p+7,1300); f=1-nail; gly=gs(n1,.20)+.7*gs(n2,.22); h-=.000022*gly*f*(.55+.45*back)
        lo,mi,hi=noise(p,45),noise(p+5,150),noise(p+11,620); tint=1+.045*lo[:,None]*np.array((.6,1,1.2))+.030*mi[:,None]*np.array((.5,1,1.1))+.016*hi[:,None]
        c=SKIN*tint; c=c*(1-np.clip(red,0,1)[:,None]*np.array((.015,.115,.125))); palm=(1-back)*(1-fg)+fg*0; c=c*(1+palm[:,None]*np.array((.04,.02,.02))); c=c*(1-v[:,None]*np.array((.105,.030,.005))); c=c*(1-.030*gly*f)[:,None]
        c=c*(1-np.clip(cr,0,1)[:,None]*np.array((.24,.36,.38)))
        al_[who,np.arange(len(p))]=9.; k=(1-sm(.0005,.0034,al_.min(0)))*far_; c=c*(1-k[:,None]*np.array((.62,.76,.81)))                                                    # 兩根手指靠在一起的縫：一道暗紅的線
        # 指甲：中間粉、根部有一點白、前緣白白的一圈
        tip=sm(.74,.84,NA+.05*NB**2); lun=1-sm(.80,.98,np.hypot((NA+1.02)/.50,NB/.62)); nc=NAIL*(1+.05*mi[:,None]); nc=nc*(1-lun[:,None]*np.array((-.06,-.14,-.17)))*(1-gs(NA-.72,.05)[:,None]*np.array((.03,.10,.10))); nc=nc*(1-tip[:,None])+np.array((.74,.61,.50))*tip[:,None]; c=c*f[:,None]+nc*nail[:,None]*(1-.30*np.clip(cr,0,1))[:,None]
        ro=np.clip(.575+.035*lo+.05*np.clip(cr,0,1)-.035*np.clip(red,0,1)+.02*hi,.4,.8)*f+(.300+.02*mi)*nail; return h,c*tone,ro
    return look
