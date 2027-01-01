# 頭髮、臉、口罩，還有整顆頭的影子（cap.py 會接著跑這一份）
HAIR=np.array((.066,.045,.034)); ALL=[]
def add(V,N,T,uv,c,tex,sss,kind): ALL.append(dict(V=V,N=N,T=T,uv=uv,c=np.broadcast_to(np.asarray(c,float),V.shape).copy(),tex=tex,sss=sss,kind=kind))
def capd(p):    # 大概的帽子，只用來壓住頭髮
    x,y,z=p[...,0],p[...,1],p[...,2]; th=np.arctan2(x,z-Z0); d=ell(p,(0,.602,Z0-.002),(A,TOP-.602,B)); return smax(d,rim(th)-.002-y,.004)

print('頭髮')
def strand(n=512):
    """髮絲：細細的直線，深淺不一"""
    a,b,c=field(n,n,120,.7,71,.45,.4),field(n,n,44,.6,72,.5,.4),field(n,n,11,.8,73,.5,.4); h=.55*a+.55*b+.35*c; col=np.array((.050,.0335,.0255))*np.clip(1+.15*b+.10*a+.16*c,.3,2.)[...,None]*(1+np.array((.05,0,-.03))*c[...,None]); g=(np.roll(h,-1,1)-np.roll(h,1,1))*.5; save('strand',np.clip(col,0,1),np.clip(-g*.34,-.5,.5),.03*field(n,n,5,3,74),np.clip(.40+.04*b-.03*c,.2,.8),(84,86))
if os.environ.get('STRAND'): strand()
STR=np.array((1.,1.,1.)); V,N,T=surface(hair,(-.13,.45,-.13),(.13,.66,.16),.0066); V,N,T=trim(V,N,T,lambda v:v[:,2]>-.085); q=V-HC; th=np.arctan2(q[:,0],q[:,2]); uv=np.stack([(th/(2*np.pi)+.5)*16,V[:,1]/.13],-1); V,N,uv,T=wrapU(V,N,T,uv,16); add(V,N,T,uv,STR*.55,'strand',.0,'hair')
def outer(phi,y):                                                                                        # 頭髮的表面離中間多遠（臉那邊不挖空、下面不剪）
    e=np.stack([np.sin(phi),0*phi,np.cos(phi)],-1); c=np.stack([0*phi,y,0*phi+HC[2]],-1); lo,hi=np.full(phi.shape,.03),np.full(phi.shape,.14)
    for _ in range(18): m=(lo+hi)/2; k=hair(c+e*m[...,None],.40,False)<0; lo=np.where(k,m,lo); hi=np.where(k,hi,m)
    return (lo+hi)/2
rh=np.random.default_rng(31); LK=[]
for sd in(-1,1):
    LK+=[(sd*np.radians(a+rh.normal(0,1.2)),rh.uniform(.0085,.0125),rh.uniform(.0006,.0016),rh.uniform(.480,.4925),rh.normal(0,.05),rh.uniform(.80,1.02)) for a in np.linspace(TUCK,128,21)]                            # 底下那一層：寬一點
    LK+=[(sd*np.radians(rh.uniform(TUCK-1,122)),rh.uniform(.0030,.0062),rh.uniform(.0022,.0040),rh.uniform(.474,.500),rh.normal(0,.09),rh.uniform(.90,1.18)) for _ in range(19)]                                          # 上面：細的、長短不一
ph0,W0,OF,Y1,SW,TN=(np.array(v)[:,None] for v in zip(*LK)); tt=np.linspace(0,1,17)[None]; Y0=.6060; yy=Y0+(Y1-Y0)*tt; ph=ph0+SW*tt**2-np.sign(ph0)*.05*tt**3+.012*np.sin(tt*7+ph0*40); yc=np.maximum(yy,.5140); rr=outer(ph,yc); dy=np.maximum(.5140-yy,0); rr=rr-.0028+OF*np.clip(tt*6,0,1)*.8+.0014*np.sin(tt*np.pi)*np.sin(ph0*57)-.30*dy-7.*dy*dy
C=np.stack([np.sin(ph)*rr,yy,HC[2]+np.cos(ph)*rr],-1); e=np.stack([np.sin(ph),0*ph,np.cos(ph)],-1); tg=np.gradient(C,axis=1); tg/=np.linalg.norm(tg,axis=-1,keepdims=True); sdv=np.cross(tg,e); sdv/=np.linalg.norm(sdv,axis=-1,keepdims=True); nn=np.cross(sdv,tg); nn=np.where((nn*e).sum(-1,keepdims=True)<0,-nn,nn)
aa=np.linspace(-1,1,6); w=W0*(1-tt**5)**.85*(.80+.20*np.sin(tt*2.6+.3))+.0004; bul=.11*w; G=C[:,:,None]+sdv[:,:,None]*(aa[None,None,:,None]*w[...,None,None]/2)+nn[:,:,None]*((1-aa**2)[None,None,:,None]*bul[...,None,None]); Nn=nn[:,:,None]+sdv[:,:,None]*(aa[None,None,:,None]*.42); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)
nl=len(LK); k=6; off_=rh.random(nl); u=(off_[:,None,None]+aa[None,None]*(W0/2)[...,None]/.030); u=np.broadcast_to(u,G.shape[:3]); v=np.broadcast_to((yy/.13+off_[:,None]*3)[...,None],G.shape[:3]); i=(np.arange(16)[:,None]*k+np.arange(k-1)).ravel(); t1=np.concatenate([np.stack([i,i+1,i+k+1],-1),np.stack([i,i+k+1,i+k],-1)]); T=np.concatenate([t1+m*17*k for m in range(nl)]); V,N=G.reshape(-1,3),Nn.reshape(-1,3); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(f*N[T].sum(1)).sum(-1)<0; T[fl]=T[fl][:,::-1]
add(V,N,T,np.stack([u,v],-1).reshape(-1,2),np.broadcast_to((TN*(1-.30*np.exp(-(Y0-yy)/.020)))[...,None],G.shape[:3]).reshape(-1,1)*np.ones(3),'strand',.0,'hair')

print('臉'); lip=lambda V:np.clip(1.10-np.sqrt((V[:,0]/.0212)**2+((V[:,1]-.5254)/.0078)**2),0,1)*sm((V[:,2]-.088)/.006)
COL=D.unpack(os.environ.get('BODY') or os.path.join(HERE,'../assets/m/cookf.json'))[1]['V']; CX,CZ=.004,.022; c_=np.arctan2(COL[:,0]-CX,COL[:,2]-CZ); AT=np.linspace(-np.pi,np.pi,25); near_=lambda a:np.abs((c_-a+np.pi)%(2*np.pi)-np.pi)<.16
TOP=np.array([COL[near_(a),1].max() for a in AT]); INN=np.array([np.hypot(COL[:,0]-CX,COL[:,2]-CZ)[near_(a)&(COL[:,1]>t-.022)].min() for a,t in zip(AT,TOP)])                  # 領口：每個方向的高度、裡面有多寬
def into(V,N,T):
    """脖子收進領口裡：兩側和後面比領口寬的地方往裡縮，越往上越不縮；臉和下巴不動"""
    W=world(V); x,z=W[:,0]-CX,W[:,2]-CZ; a=np.arctan2(x,z); r=np.hypot(x,z); h=W[:,1]-np.interp(a,AT,TOP)-.003; lim=np.interp(a,AT,INN)-.0035+(1.1+7*sm((1.25-np.abs(a))/.5))*.003*np.log1p(np.exp(np.clip(h/.003,-30,30))); q=smin(r,lim,.007); q=np.where(q>r-1e-5,r,q); k=(q/np.maximum(r,1e-9))[:,None]
    W=np.stack([CX+x*k[:,0],W[:,1],CZ+z*k[:,0]],-1); v=(W-NECK)@BOWR+NECK; f=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); n=np.zeros_like(v); [np.add.at(n,T[:,i],f) for i in range(3)]; n=nzr(n); n=np.where((n*N).sum(-1,keepdims=True)<0,-n,n); w=np.clip((r-q)/.001,0,1)[:,None]; return v,nzr(N*(1-w)+n*w),T
def face(V,N,T):
    V,N,T=into(V,N,T); x,y=np.abs(V[:,0]),V[:,1]; l=np.clip(lip(V)*2.2,0,1); k=np.clip(1-(x/.0212)**2,0,1); line=.5262-.0006*k+.0006*np.exp(-(x/.0040)**2); ln=np.exp(-((y-line)/.0011)**2)*k**.8*(V[:,2]>.085); c=np.tile(SKIN,(len(V),1))*(1+.05*noise(V,60)+.03*noise(V,170))[:,None]; warm=np.exp(-((x-.034)/.018)**2-((y-.541)/.016)**2)*.5+np.exp(-(x/.014)**2-((y-.496)/.012)**2)*.35; c*=1-warm[:,None]*np.array((.02,.12,.14)); c*=1-l[:,None]*np.array((.04,.20,.17)); c*=1-ln[:,None]*np.array((.36,.50,.50)); add(V,N,T,V[:,[0,1]]*4,c*np.array([float(v) for v in os.environ.get('TONE','1.16,1.33,1.40').split(',')]),'skin',ev('SSS',.45),'skin')
BX=lambda v:(v[:,1]<.5620)&(v[:,1]>.4700)&(v[:,2]>.0300)
V,N,T=surface(skull,(-.074,.460,.018),(.074,.572,.132),.0021 if FACE=='bare' else .0042,4); V,N,T=trim(V,N,T,lambda v:(hair(v)>-.006)&(v[:,1]<.566)&(v[:,1]>.466)&(v[:,2]>.026)); face(V,N,T)
V,N,T=surface(skull,(-.10,.42,-.09),(.10,.71,.14),.0052); V,N,T=trim(V,N,T,lambda v:(hair(v)>-.010)&(v[:,1]>.425)&(v[:,1]<.606)&~BX(v)); face(V,N,T)

if FACE=='mask': exec(open(os.path.join(HERE,'cover_mask.py'),encoding='utf8').read())

n=0; o=[]
for V,N,T,uv,c,a in PARTS: o.append((V,N,T+n,uv,c*a[:,None])); n+=len(V)
V,N,T,uv,c=(np.concatenate(q) for q in zip(*o)); add(V,N,T,uv,c,'cap',.10,'cap')

# ==================== 影子：低著頭的樣子，對著吊燈和四周算一次 ====================
print('影子'); BODY=os.path.join(HERE,'../assets/m/cookf.json'); BODY=os.environ.get('BODY',BODY); body=D.unpack(BODY); n=0; MV,MT=[],[]
for g in ALL: MV.append(world(g['V'])); MT.append(g['T']+n); n+=len(g['V'])
for g in body: MV.append(g['V']); MT.append(g['T']+n); n+=len(g['V'])
MV,MT=np.concatenate(MV),np.concatenate(MT)
for g in ALL:
    o1,o2=D.light(world(g['V']),g['N']@BOWR.T,MV,MT,far=.10,lift=.0016,lamp=LAMP,axis=(0,-1,0),rad=.088,nd=128,nl=64); hr=g['kind']=='hair'; g['a']=np.clip(o1**(1.15 if hr else 1.25),.05,1); lit=np.clip((g['N']@BOWR.T*nzr(np.array(LAMP)-world(g['V']))).sum(-1)*4+.4,0,1)
    dark=dict(hair=.62,skin=.40,cap=.42,mask=.42)[g['kind']]; g['c']*=(dark+(1-dark)*(o2*lit+(1-lit)))[:,None]
    H.add(g['V'],g['N'],g['T'],g['uv'],g['c'],g['a'],g['tex'],g['sss'])
H.save('cookfhead')
