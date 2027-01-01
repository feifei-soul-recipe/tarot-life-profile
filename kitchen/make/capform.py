"""帽子的紙樣和模擬：六片洗過的棉布縫起來，圓圓的撐著，只留一點點布自己垂下來的皺摺。
python3 capform.py（輸出 cap.npz：每一顆點的位置、在哪一片、紙樣上的位置）。cap.py 再把它做成模型。
皺摺要多要少看 FOLD：.42 是菲菲選的（塌下來的四成）；0 是完全圓的（SMOOTH=1），1 是整片布自己塌下來的樣子。"""
import sys, os, time; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sdf import *
import drape as D
WEAR=os.environ.get('WEAR') or '/tmp/wear/'; os.makedirs(WEAR,exist_ok=True)
ev=lambda k,d:float(os.environ.get(k,d)); sm=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1)); nzr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
BOW=29.; R_=D.euler(BOW,4,0); DOWN=R_.T@np.array((0,-1.,0))                                                # 頭低著，所以重力是往前下方

# ==================== 尺寸（公尺） ====================
Z0,A,B=.006,.0850,.1015; FRONT=ev('FRONT',.6200); TM=np.radians(67)                                        # 帽圍的中心、左右和前後半徑；帽緣正前方的高度；帽簷佔多寬（正前方往兩邊各幾度）
ARC0=ev('ARC0',.106)                                                                                    # 帽簷接在帽身上的那條線有多彎
def bow(x,r): x=np.minimum(np.abs(x),r*.97); return r-np.sqrt(r*r-x*x)
def rim(th): s=np.abs(th); return FRONT-bow(A*np.sin(np.minimum(s,TM)),ARC0)-.005*sm((s-TM)/(np.pi-TM))
SEAM=np.pi/3; H_=ev('H',.0028); FULL=ev('FULL',.86); RISE=ev('RISE',.100)                                   # 一片 60 度；點和點的距離；撐開的時候多圓、多高
TOP=ev('TOP',.6950); FLAT=ev('FLAT',.86)
def crown0(th,ph,top=None):
    """撐開、燙平的帽子：th 從正前方量，ph 0 是帽緣、90 度是頂扣"""
    top=TOP if top is None else top
    y0=rim(th); c=np.cos(ph)**(FULL+(ev('FULLB',1.05)-FULL)*sm((np.abs(th)-1.2)/1.5)); h=np.sin(ph)**FLAT; return np.stack([A*c*np.sin(th),y0+(top-y0)*h,Z0-.008*h+B*c*np.cos(th)],-1)

PHI=np.linspace(0,np.pi/2,500); RA=np.linspace(-np.pi,np.pi,361)                                               # 每個方向，沿著帽身往上走了多遠
RS=np.concatenate([np.zeros((361,1)),np.cumsum(np.linalg.norm(np.diff(crown0(RA[:,None],PHI[None]),axis=1),axis=-1),1)],1); RL=RS[:,-1]
wrap=lambda th:(np.asarray(th)+np.pi)%(2*np.pi)-np.pi; EASE,EASEF=ev('EASE',0),ev('EASEF',0); DEP=lambda th,f=1.:np.interp(wrap(th),RA,RL)*(f+(EASE+(EASEF-EASE)*np.clip(np.cos(wrap(th)*.75),0,1)**2)*sm((f-.06)/.60))               # 從帽緣到頂扣，布有多長：比燙平的樣子再長一點點，才會鬆鬆的
def climb(f):                                                                                          # 走到幾成高的時候，每個方向的 ph
    return np.array([np.interp(f*RL[k],RS[k],PHI) for k in range(361)])
def width(f):
    """走到幾成高的時候，六片各有多寬（一半）"""
    P=crown0(RA,climb(f)); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); return np.diff(l[::60])/2*(1+ev('GIRTH',.01))

def pattern():
    """一排一排的點，越往上越少；縫線上的點兩片共用"""
    M=int(round(RL.mean()/H_)); rows=[]; n=0; P0=[]; tri=[]; tuv=[]; tsd=[]; tg=[]; prev=None
    for i in range(M+1):
        f=i/M; ph=climb(f); w=width(f); k=max(1,int(round(2*w.mean()/H_))) if i<M else 0
        if i==M: ids=np.full((6,1),n); P0.append(crown0(np.zeros(1),np.array([np.pi/2]))); n+=1; uu=np.zeros(1)
        else:
            uu=np.linspace(-1,1,k+1); th=(np.arange(6)[:,None]-3+(uu[None]+1)/2)*SEAM; ids=n+(np.arange(6)[:,None]*k+np.arange(k+1))%(6*k); q=th[:,:-1].ravel(); P0.append(crown0(q,np.interp(q,RA,ph))); n+=6*k
        rows.append((ids,uu,w,f))
        if prev is not None:
            a,ua,wa,fa=prev; b,ub,wb,fb=rows[-1]
            for g in range(6):
                ta=(g-3+(ua+1)/2)*SEAM; tb=(g-3+(ub+1)/2)*SEAM if len(ub)>1 else np.array([(g-2.5)*SEAM]); pa=np.stack([ua*wa[g],DEP(ta,fa)],-1); pb=np.stack([ub*wb[g],DEP(tb,fb)],-1); sa,sb=(1-np.abs(ua))*wa[g],(1-np.abs(ub))*wb[g]*(len(ub)>1); x,y=0,0
                while x<len(ua)-1 or y<len(ub)-1:
                    if y==len(ub)-1 or (x<len(ua)-1 and ua[x+1]+ (ua[x] if len(ub)>1 else -9)<=ub[y+1]+ub[y]+1e-9): tri.append((a[g,x],a[g,x+1],b[g,y])); tuv.append((pa[x],pa[x+1],pb[y])); tsd.append((sa[x],sa[x+1],sb[y])); tg.append(g); x+=1
                    else: tri.append((a[g,x],b[g,y+1],b[g,y])); tuv.append((pa[x],pb[y+1],pb[y])); tsd.append((sa[x],sb[y+1],sb[y])); tg.append(g); y+=1
        prev=rows[-1]
    return np.concatenate(P0),np.array(tri),np.array(tuv),rows,np.array(tsd),np.array(tg)          # tsd：離縫線多遠；tg：第幾片
def edges(T,U):
    """每條邊：兩頭、兩邊對面的點、攤平的長度、這四顆點攤平在同一個平面上的位置"""
    n=T.max()+1; E=[];O=[];L=[];W=[]
    for k in range(3): a,b,c=k,(k+1)%3,(k+2)%3; E.append(T[:,[a,b]]); O.append(T[:,c]); L.append(np.linalg.norm(U[:,a]-U[:,b],axis=1)); W.append(np.stack([np.linalg.norm(U[:,a]-U[:,c],axis=1),np.linalg.norm(U[:,b]-U[:,c],axis=1)],-1))
    E,O,L,W=np.concatenate(E),np.concatenate(O),np.concatenate(L),np.concatenate(W); sw=E[:,0]>E[:,1]; E[sw]=E[sw][:,::-1]; W[sw]=W[sw][:,::-1]; key=E[:,0]*n+E[:,1]; o=np.argsort(key,kind='stable'); k=key[o]; first=np.r_[True,k[1:]!=k[:-1]]; two=np.r_[~first[1:],False]&first; i=o[first]; pi=np.nonzero(two)[0]; a,b=o[pi],o[pi+1]
    def third(l,w): x=(w[:,0]**2-w[:,1]**2+l*l)/(2*l); return x,np.sqrt(np.maximum(w[:,0]**2-x*x,1e-14))
    l=(L[a]+L[b])/2; x1,y1=third(l,W[a]); x2,y2=third(l,W[b]); z=0*l; X=np.stack([np.stack([z,z],-1),np.stack([l,z],-1),np.stack([x1,y1],-1),np.stack([x2,-y2],-1)],1); return E[i],L[i],np.stack([E[a,0],E[a,1],O[a],O[b]],-1),X

# ==================== 頭 ====================
src=open(os.path.join(HERE,'headform.py'),encoding='utf8').read(); exec(src)
BRIM_LEN,TILT,SAG=ev('BRIM',.0720),np.radians(ev('TILT',7.)),ev('SAG',.9); ARC1=ev('ARC1',.068)                                       # 帽簷：多長、往下斜幾度、越往外越垂；最外面那一圈有多彎
def curl(dep): return ARC0+(ARC1-ARC0)*sm(np.clip(dep/BRIM_LEN,0,1)*.85+.15)                                   # 每一圈的弧度
def brimY(x,dep): r=curl(dep); return FRONT-.0012-bow(x,r)-np.tan(TILT)*dep-SAG*dep*dep
def scalp(p):
    """帽子裡面：頭皮加上壓扁的頭髮；前面多一塊帽簷，布塌下來會擱在上面"""
    d=skull(p)-.0052; x,y,z=p[...,0],p[...,1],p[...,2]; r=np.sqrt((x/A)**2+((z-Z0)/B)**2); dep=np.clip(np.hypot(x,z-Z0)*(1-1/np.maximum(r,1e-6)),0,.09); s=np.maximum(np.abs(y-(brimY(x,dep)-.004))-.004,np.maximum(1.006-r,0)*.09-(r-1.006)*0-.0*x); s=np.where((np.abs(np.arctan2(x,z-Z0))<TM+.05)&(dep<.05),s,.05); return np.minimum(d,s)

def wear(frames=int(ev('FRAMES',220)),save='cap'):
    V,T,U,rows,TS,TG=pattern(); E,L,Q,X=edges(T,U); n=len(V); area=np.zeros(n); f=np.abs((U[:,1,0]-U[:,0,0])*(U[:,2,1]-U[:,0,1])-(U[:,1,1]-U[:,0,1])*(U[:,2,0]-U[:,0,0]))/2; [np.add.at(area,T[:,k],f/3) for k in range(3)]
    rng_=np.random.default_rng(int(ev('SEED',5))); V0=V.copy(); V=V+nzr(V-np.array((0,.62,Z0)))*(.0016*noise(V,38)+.0008*noise(V,90))[:,None]
    seam=np.zeros(n,bool); high=np.zeros(n); [seam.__setitem__(ids[:,[0,-1]].ravel(),True) for ids,*_ in rows]; [high.__setitem__(ids.ravel(),fr) for ids,_,_,fr in rows]; dep=high*RL.mean()
    KB=ev('KB',1e-4); KS=ev('KS',1500.); cl=D.Cloth(); cl.points(V,.27*area,.0016,.0009,1,0); on=seam[E[:,0]]&seam[E[:,1]]&(np.abs(high[E[:,0]]-high[E[:,1]])>1e-6); L=np.where(on,L*ev('SHRINK',.965),L); cl.spring(E[:,0],E[:,1],L,1/np.where(on,KS*2,KS),1/np.where(on,KS*1.4,KS*.8))
    h=(dep[Q[:,0]]+dep[Q[:,1]])/2; kb=KB*np.where(h<.030,ev('BAND',5.),1.)*np.where(h>.142,ev('BUTTON',2.),1.); si=seam[Q[:,0]]&seam[Q[:,1]]; kb=np.where(si,kb*3.,kb); MEM=ev('MEM',.9); cl.fold(Q,X,kb,V0,np.clip(MEM*(1-ev('DENT',.3)*np.clip(noise(V0[Q[:,0]]+np.array((ev('DX',-.03),0,0)),34)*.9-.1,0,1)),0,1))
    for g in range(6): c=np.array([ids[g,0] for ids,*_ in rows]); cl.bend(c[:-2],c[1:-1],c[2:],H_**3/(KB*ev('TAPE',14.)*.010))                                                          # 縫線裡面有一條滾邊，比較挺
    cl.ready(); pin=np.concatenate([rows[i][0].ravel() for i in(0,1)]); cl.w[np.unique(pin)]=0; G=D.grid(scalp,(-.12,.52,-.13),(.12,.75,.18),.003); t0=time.time(); none=np.zeros((0,8)); g=DOWN*9.81
    for f in range(1,frames+1):
        k=sm(f/40.); 
        if 30<f<150: cl.v+=D.F(ev('GUST',.03)*(1-sm((f-110)/40.))*np.stack([noise(cl.x+np.array((3.1,f*.004,0)),26),.7*noise(cl.x+np.array((7.7,0,f*.004)),26),noise(cl.x+np.array((f*.004,5.3,0)),26)],-1)*(cl.w>0)[:,None])
        cl.step(G,none,none,grav=g*k,damp=6. if f>frames-50 else 1.5,mu=ev('MU',.9),mus=.4,sub=22)
        if f%55==0: l=np.linalg.norm(cl.x[cl.ci]-cl.x[cl.cj],axis=1); print(f,round(time.time()-t0,1),'秒 拉長',np.percentile(l/cl.cl,[1,50,99]).round(3),'速度',np.percentile(np.linalg.norm(cl.v,axis=1),[50,99]).round(4),'最高',cl.x[:,1].max().round(4),flush=True)
    d=skull(cl.x.astype('f8'))*1000; print('離頭皮(毫米)',[tuple(np.percentile(d[(high>=k/6)&(high<(k+1)/6)],[5,50,95]).round(1).tolist()) for k in range(6)])
    np.savez(WEAR+save+'.npz',x=cl.x,x0=V,T=T,U=U,seam=seam,high=high,TS=TS,TG=TG); return cl.x,T
def smooth(save='cap'):
    """圓圓的、沒有壓痕也沒有皺摺的帽子：直接照撐開的形狀，不讓布往下塌。只留下布該有的一點點軟：每一片中間微微鼓、縫線的地方微微收、帽緣上面收得比較快"""
    V,T,U,rows,TS,TG=pattern(); n=len(V); seam=np.zeros(n,bool); high=np.zeros(n); sd=np.zeros(n); [seam.__setitem__(ids[:,[0,-1]].ravel(),True) for ids,*_ in rows]; [high.__setitem__(ids.ravel(),fr) for ids,_,_,fr in rows]
    for ids,uu,w,fr in rows: sd[ids.ravel()]=((1-np.abs(uu))[None]*(np.ones(6)*w)[:,None]).ravel() if len(uu)>1 else 0
    C=np.array((0,.590,Z0)); E,L,_,_=edges(T,U); dg=np.bincount(np.r_[E[:,0],E[:,1]],minlength=n); lap=lambda q:np.stack([np.bincount(np.r_[E[:,0],E[:,1]],np.r_[q[E[:,1],k],q[E[:,0],k]],n) for k in range(3)],-1)/dg[:,None]
    x=V.copy(); d0=nzr(x-C); GAP=ev('GAP',.0068); push=np.zeros((n,1))                                      # 頭皮外面至少留這麼多
    for _ in range(60): e=np.maximum(GAP-skull(x),0)[:,None]; push=np.maximum(push*0,push+e); push=np.maximum(lap(np.repeat(push,3,1))[:,:1],push*(e>0)); x=V+d0*push
    for _ in range(int(ev('ROUND',30))): q=((lap(x)-x)*d0).sum(-1,keepdims=True); x=x+d0*q*(high>.02)[:,None]*.5; e=np.maximum(GAP-skull(x),0)[:,None]; x=x+d0*e
    N=np.zeros_like(x); f=np.cross(x[T[:,1]]-x[T[:,0]],x[T[:,2]]-x[T[:,0]]); [np.add.at(N,T[:,k],f) for k in range(3)]; N=nzr(N); N=N*np.sign((N*(x-C)).sum(-1,keepdims=True))
    up=sm(high/.10)*sm((1-high)/.12); puff=ev('PUFF',.0005)*sm(sd/.020)*up-ev('SEAMIN',.0003)*np.exp(-(sd/.0035)**2)*up; soft=ev('SOFT',.0009)*noise(V+np.array((ev('DX',-.03),0,0)),30)*up; x=x+N*(puff+soft)[:,None]
    l=np.linalg.norm(x[E[:,0]]-x[E[:,1]],axis=1); print('拉長',np.percentile(l/L,[1,50,99]).round(3),'最高',x[:,1].max().round(4)); d=skull(x)*1000; print('離頭皮(毫米)',[tuple(np.percentile(d[(high>=k/6)&(high<(k+1)/6)],[5,50,95]).round(1).tolist()) for k in range(6)])
    np.savez(WEAR+save+'.npz',still=1,x=x.astype('f4'),x0=V,T=T,U=U,seam=seam,high=high,TS=TS,TG=TG)
def mix(save='cap',fold=ev('FOLD',.42),low=ev('LOW',-1)):
    """圓的和塌下來的調在一起：整片往下塌的只留一點（low），一道一道的皺摺留 fold。頂扣旁邊照圓的"""
    low=fold*.4 if low<0 else low; raw=WEAR+'_wear.npz'
    if not (os.path.exists(raw) and ev('KEEP',0)): wear(save='_wear')
    smooth('_round'); W,Q=np.load(raw),np.load(WEAR+'_round.npz'); s,w,T,high=Q['x'].astype(float),W['x'].astype(float),W['T'],W['high']; n=len(s); assert (Q['T']==T).all()
    E,_,_,_=edges(T,W['U']); a,b=np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]]; dg=np.bincount(a,minlength=n)[:,None]; lap=lambda q:np.stack([np.bincount(a,q[b,k],n) for k in range(3)],-1)/dg
    d=w-s; l=d.copy(); fix=(high<1e-6)[:,None]
    for _ in range(260): l=np.where(fix,d,l+.6*(lap(l)-l))                                               # 大範圍的塌；剩下的就是皺摺
    x=s+(low*l+fold*(d-l))*sm((1-high)/.30)[:,None]; C=np.array((0,.590,Z0)); d0=nzr(x-C)
    for q in(.5,-.52)*3: x=x+d0*(high>.02)[:,None]*q*((lap(x)-x)*d0).sum(-1,keepdims=True)                     # 去掉一格一格的小凹凸（只往外、往內，縫線才不會歪）
    for _ in range(20): x=x+d0*np.maximum(.0061-skull(x),0)[:,None]
    np.savez(WEAR+save+'.npz',still=1-fold,x=x.astype('f4'),x0=W['x0'],T=T,U=W['U'],seam=W['seam'],high=high,TS=W['TS'],TG=W['TG']); print('皺摺',fold,'最高',x[:,1].max().round(4))
if __name__=='__main__': (smooth if ev('SMOOTH',0) else wear if ev('FOLD',.42)>=1 else mix)(save=sys.argv[1] if len(sys.argv)>1 else 'cap')
