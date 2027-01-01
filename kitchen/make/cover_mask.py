# 口罩：立體剪裁。左右兩片在中間壓成一條線，表面平整沒有摺子；上緣在鼻樑尖起來、靠耳朵的兩側往內剪一個弧、耳帶是灰色的（caphead.py 會跑這一份）
# 布的顏色是 MASK（菲菲選的淺灰）、耳帶是 LOOP（線性光）；屋裡的燈偏黃，所以布本身要調得比看起來藍一點
from scipy.interpolate import CubicSpline
def hex_(x): c=np.array([int(x[i:i+2],16)/255 for i in(1,3,5)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
print('口罩'); WHITE=hex_(os.environ.get('MASK','#9CB3CC')); LOOP=np.array((.29,.365,.49))
spl=lambda ts,ps:CubicSpline(ts,np.array(ps,float),axis=0,bc_type='natural')
# ---------- 紙樣：中間那條線、靠耳朵那一側（還沒往內剪），每一個高度用一條平順的曲線接起來 ----------
OUTZ=ev('OUTZ',0.); RID=spl((0,.2,.4,.6,.8,1.),((0,.5785,.1112),(0,.5575,.1288+OUTZ),(0,.5345,.1285+OUTZ),(0,.5110,.1190+OUTZ),(0,.4895,.1030+OUTZ*.5),(0,.4735,.0805)))
EAR=spl((0,.5,1),((.0660,.5655,.0610),(.0660,.5425,.0630),(ev('CORX',.0665),.5190,ev('CORZ',.0560))))
K1=spl((0,.25,.5,.75,1),((.0200,-.0080,-.0060),(.0215,-.0030,-.0130),(.0220,-.0005,-.0150),(.0225,.0008,-.0125),(.0215,.0030,-.0045)))                # 從中間那條線往兩邊走的方向
K2=spl((0,.5,1),((-.0055,-.0050,.0320),(-.0055,-.0035,.0310),(-.0100,-.0140,.0130)))                                                         # 到臉頰的方向
NOTCH=ev('NOTCH',.150); amax=lambda b:1-NOTCH*np.sin(np.pi*np.clip((b-.17)/.77,0,1))**.85                                                       # 兩側往內剪的弧
RND=lambda u,w,h:h*(1-np.sqrt(np.clip(1-np.clip((u-(1-w))/w,0,1)**2,0,1)))                                                                      # 角是圓的
def raw(u,v):
    b0,b1=RND(u,.065,.13),1-RND(u,.035,.05); b=b0+(b1-b0)*v; a=(u*amax(b))[...,None]; p0,p3=RID(b),EAR(b); p1,p2=p0+K1(b),p3+K2(b); return (1-a)**3*p0+3*a*(1-a)**2*p1+3*a*a*(1-a)*p2+a**3*p3
# ---------- 貼著臉：邊緣離皮膚一點點，中間撐開，不會碰到臉 ----------
NA,NB=49,57; ug=np.sin(np.linspace(0,1,NA)*np.pi/2)*.25+np.linspace(0,1,NA)*.75; vg_=np.linspace(0,1,NB); U0,V0=np.meshgrid(ug,vg_); B0=raw(U0,V0)
def gridn(P): n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n=nzr(n); return np.where((n*(P-np.array((0,.53,.03)))).sum(-1,keepdims=True)<0,-n,n)
N0=gridn(B0); lo,hi=np.full(U0.shape,-.02),np.full(U0.shape,.05)
for _ in range(22): m=(lo+hi)/2; k=skull(B0-N0*m[...,None])<0; hi=np.where(k,m,hi); lo=np.where(k,lo,m)                                                  # 往裡面走多少會碰到皮膚
gap=(lo+hi)/2; arc=lambda P,ax:np.cumsum(np.concatenate([np.zeros_like(np.take(P,[0],ax)[...,0]),np.linalg.norm(np.diff(P,axis=ax),axis=-1)],ax),ax); la,lb=arc(B0,1),arc(B0,0); dt,db,ds=lb,lb[-1:]-lb,la[:,-1:]-la
ease=lambda d,w:np.exp(-(d/w)**2); want=np.minimum(gap,np.where(True,ev('NOSE',.0040),0)); g1_=gap+(want-gap)*ease(dt,.010); g1_=g1_+(np.minimum(g1_,ev('CHIN',.011))-g1_)*ease(db,.012); g1_=g1_+(np.minimum(g1_,.0018+.0100*V0**2)-g1_)*ease(ds,.012); g1_=np.maximum(g1_,.0016); mv=g1_-gap
from scipy.ndimage import gaussian_filter, map_coordinates
mv=np.maximum(gaussian_filter(mv,(1.6,1.6),mode='nearest'),.0013-gap); G0=B0+N0*mv[...,None]; G0[:,0,0]=0; N1=gridn(G0)
def at_(A,u,v): q=np.stack([np.interp(v,vg_,np.arange(NB)),np.interp(u,ug,np.arange(NA))]); return np.stack([map_coordinates(A[...,k],q,order=1,mode='nearest') for k in range(A.shape[-1])],-1)
print('  離皮膚最近',round(float(skull(G0).min())*1000,2),'毫米；中間長',round(float(arc(G0,0)[-1,0])*1000),'、側邊',round(float(arc(G0,0)[-1,-1])*1000),'、半邊寬',round(float(arc(G0,1)[NB//3,-1])*1000),'毫米')
# ---------- 貼圖：不織布，平的；邊緣有壓線，鼻樑的軟鐵絲微微鼓起來 ----------
MZ=(512,470); mw,mh=MZ; EDG=30; muv=lambda u,v:np.stack([(6+(u+1)/2*(mw-12))/mw,(6+np.clip(v,-.05,1.05)*(mh-EDG-22))/mh],-1); yy,xx=np.mgrid[0:mh,0:mw]; u=(xx-6)/(mw-12)*2-1; v=(yy-6)/(mh-EDG-22); s_u=np.clip(np.abs(u),0,1); c_v=np.clip(v,0,1); P3=at_(G0,s_u,c_v); P3=P3*np.stack([np.where(u<0,-1,1),0*u+1,0*u+1],-1)
ppx=1/np.maximum(np.linalg.norm(np.gradient(P3,axis=1),axis=-1)*1000,.05); ppy=1/np.maximum(np.linalg.norm(np.gradient(P3,axis=0),axis=-1)*1000,.05)
def edge_(L):
    """離這條邊幾毫米、沿著邊走了幾毫米"""
    f=np.linspace(0,len(L)-1,1200); L=np.stack([np.interp(f,np.arange(len(L)),L[:,k]) for k in range(3)],-1); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); d,i=cKDTree(L).query(P3*np.array((1,1,1))*np.stack([np.where(u<0,-1,1),0*u+1,0*u+1],-1)); return d*1000,l[i]*1000
(dT,lT),(dB,lB),(dS,lS),(dR,lR)=edge_(G0[0]),edge_(G0[-1]),edge_(G0[:,-1]),edge_(G0[:,0]); g1=lambda x,w:np.exp(-(x/w)**2); dash=lambda l,p,k:sm((np.cos(l*2*np.pi/p)+k)/.35)
n1,n2,n3=noise(P3,26),noise(P3+2,95),noise(P3+4,420); m=1+.006*n1+.006*n2+.014*n3; h=.016*n3+.006*n2; col=WHITE*m[...,None]
for d,l,w,dk,on in((dT-4.2,lT,.55,.30,dash(lT,4.2,.35)),(dS-2.8,lS,.55,.28,dash(lS,2.6,.75)),(dB-2.8,lB,.55,.26,dash(lB,2.6,.75))): s=g1(d,w)*on; h=h-.17*s+.05*g1(d,1.5); col=col*(1-dk*s)[...,None]                # 壓線
h=h+.16*sm((dT-5.6)/.8)*(1-sm((dT-9.6)/.8))*(1-sm((lT-36)/3.)); h=h-.05*g1(dR-1.9,.7); col=col*(1+.035*g1(dR,.9))[...,None]; col=col*(1+.025*g1(np.minimum(np.minimum(dT,dB),dS),.9))[...,None]
s=np.s_[mh-EDG:,:]; q=np.sin((xx+yy*.7)*2*np.pi/6.)*np.sin((xx-yy*.7)*2*np.pi/6.); col[s]=LOOP*(1+.16*q[s])[...,None]; h[s]=.10*q[s]; ppx[s]=ppy[s]=3.; ALB,HGT,ROU,PPM,DONE=np.clip(col,0,1),h,np.full((mh,mw),.90),ppx,np.ones((mh,mw),bool); finish('mask',(88,88),ppy)
import json as _j                                                                                        # TINTS='{"oat":"#D5DAD7"}'：同一塊布多染幾個顏色（只多存一張顏色圖，耳帶不變），比顏色的時候用
for nm_,hx_ in _j.loads(os.environ.get('TINTS','{}')).items():
    q_=ALB/WHITE*hex_(hx_); q_[s]=ALB[s]; q_=np.clip(q_,0,1); q_=np.where(q_<=.0031308,q_*12.92,1.055*np.maximum(q_,1e-9)**(1/2.4)-.055); Image.fromarray((q_*255).round().clip(0,255).astype('u1')).save(os.path.join(OUT,'../t/mask_'+nm_+'_a.webp'),quality=88,method=6)

RN=np.cross(np.gradient(G0[:,0],axis=0),np.array((1.,0,0))); RN=nzr(RN); RN=np.where((RN*(G0[:,0]-np.array((0,.53,.03)))).sum(-1,keepdims=True)<0,-RN,RN)                # 中間那條線朝外的方向
# ---------- 做成模型 ----------
keep_=PARTS; PARTS=[]; strip=lambda l,w,r:np.stack(np.broadcast_arrays((8+tri_(l[:,None]*1000*2.9,mw-20)*(mw-20))/mw,(mh-EDG+5+np.abs((w/np.pi+.5)%2-1)*(EDG-11))/mh),-1)
for sg in(-1,1):
    F=np.array((sg,1,1)); P,N=G0*F,N1*F; P[:,0,0]=sg*.0005; N[:,0]=nzr(N[:,0]+RN*ev('SOFTR',.10)); part(P,N,tris(NB,NA,P,N),muv(sg*U0,V0))
    for L,Q,UU,VV,away in((P[0],N[0],U0[0],V0[0],P[0]-P[1]),(P[-1],N[-1],U0[-1],V0[-1],P[-1]-P[-2]),(P[:,-1],N[:,-1],U0[:,-1],V0[:,-1],P[:,-1]-P[:,-2])):                      # 布邊的厚度
        o=nzr(away-Q*(away*Q).sum(-1,keepdims=True)); E=np.stack([L,L+o*.0003-Q*.0005,L-Q*.0012]); M=np.stack([nzr(o*.5+Q),o,nzr(o-Q*.3)]); part(E,M,tris(3,len(L),E,M),np.broadcast_to(muv(sg*UU,VV),(3,len(L),2)),1.)
    # 耳帶：壓在布上的那一小段比較扁、顏色深，再往耳朵拉過去
    for a0,b0,b1,ear in((ev('LU0',.800),.215,.090,(.0790,.5780,.004)),(ev('LD0',.800),.955,.865,(.0775,.5470,-.004))):
        t=np.linspace(0,1,9); on=at_(G0,a0+(1-a0)*t,b0+(b1-b0)*t)*F; no=nzr(at_(N1,a0+(1-a0)*t,b0+(b1-b0)*t)*F); on=on+no*.0009; e=np.array(ear)*F; t=np.linspace(0,1,24)[1:,None]; Q=on[-1]+(e-on[-1])*t
        for _ in range(12): dd=skull(Q); g=np.stack([skull(Q+np.eye(3)[k]*5e-4)-skull(Q-np.eye(3)[k]*5e-4) for k in range(3)],-1); g=nzr(g); Q=Q+g*np.maximum(.0018-dd,0)[:,None]*sm(t*12)
        path=np.concatenate([on,Q]); nn=np.concatenate([no,nzr(g*.5+no[-1]*.5)]); k=6; tube(path[k:],nn[k:],ev('LOOPR',.0018),strip,1.,.62,8)
        t_=nzr(np.gradient(on,axis=0)); s_=nzr(np.cross(t_,no)); q_=np.array((-1,-.82,-.35,.35,.82,1)); hh=np.array((-.0009,.0003,.0006,.0006,.0003,-.0009)); en=np.array((.0,1,1,1,1,1,1,1,.0)); wd=.0027*np.array((.82,1,1,1,1,1,1,1,.9))                   # 壓在布上的那一段：扁扁的一片
        E=on[:,None]+s_[:,None]*(q_[None,:,None]*wd[:,None,None])+no[:,None]*((-.0009+(hh+.0009)[None,:]*en[:,None])[...,None]); M=nzr(no[:,None]+s_[:,None]*np.array((-.9,-.5,0,0,.5,.9))[None,:,None]); l_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(on,axis=0),axis=1))]); part(E,M,tris(9,6,E,M),strip(l_,np.linspace(0,np.pi,6)[None,:],0),.80)
L=G0[:,0].copy(); L=np.concatenate([L,L[-1:]+(L[-1:]-L[-2:-1])*.6]); RN_=np.concatenate([RN,RN[-1:]]); w_=np.array((-.0005,0,.0005)); E=L[:,None]+np.stack([w_,0*w_,0*w_],-1)[None]+RN_[:,None]*(np.array((0,.0004,0))[None,:,None]); M=nzr(RN_[:,None]+np.stack([w_/.0005*.45,0*w_,0*w_],-1)[None]); vv=np.concatenate([vg_,[1.]]); part(E,M,tris(len(L),3,E,M),muv(np.broadcast_to(w_/.0005*.006,(len(L),3)),np.broadcast_to(vv[:,None],(len(L),3))),1.03)      # 中間壓起來的那一條
n=0; o=[]
for V,N,T,uv,c,a in PARTS: o.append((V,N,T+n,uv,c*a[:,None])); n+=len(V)
V,N,T,uv,c=(np.concatenate(q) for q in zip(*o)); add(V,N,T,uv,c,'mask',.16,'mask'); PARTS=keep_; print('  口罩',len(V),'點')
