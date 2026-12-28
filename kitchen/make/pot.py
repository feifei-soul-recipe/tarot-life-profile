"""鍋子、湯勺：第二夜在畫面最前面，換成做得細的一份。python3 pot.py（輸出 assets/m/pot2.json、ladle2.json，和 assets/t/ 裡的 enam_*、brush_*）
尺寸跟第一夜的一樣（static.json 的鍋子、ladle.json）：湯面多大、火在哪、手怎麼貼著勺柄，都是照那個尺寸算的。"""
import back as B
from back import *

# ==================== 貼圖 ====================
def enam(n=1024,m=.40):
    """琺瑯：很滑，只有一點點起伏，亮的地方才會微微晃。平均顏色跟 enamel_a 一樣（鍋蓋、燈罩也用這張）"""
    iso=lambda f,s,k=.5:field(n,n,f,f,s,k,k); px=m/n; r=np.random.default_rng(5); c=np.array((.716,.268,.226))*(1+.030*iso(2.2,1)+.014*iso(6,2)+.008*iso(40,3))[...,None]*(1+np.array((0,.018,.024))*iso(3,4)[...,None]); y,x=np.mgrid[0:n,0:n]*px
    for i in range(46): cx,cy,R=r.random()*m,r.random()*m,r.uniform(.00035,.00085); d=np.hypot((x-cx+m/2)%m-m/2,(y-cy+m/2)%m-m/2); k=(1-sm(R*.7,R*1.3,d))*r.uniform(.35,.8); c=c*(1-k)[...,None]+np.array((.16,.055,.040))*k[...,None]          # 幾顆小黑點
    H=.000036*iso(13,5)+.0000050*iso(46,6); g=lambda a:(np.roll(H,-1,a)-np.roll(H,1,a))/(2*px); save('enam',c,np.clip(-g(1)*2,-.5,.5),np.clip(-g(0)*2,-.5,.5),np.clip(.135+.012*iso(5,7)+.006*iso(60,8),.06,.3),(84,90),(768,768))
def brush(n=256):
    """不鏽鋼：順著長邊的細刷紋"""
    l=field(n,n,70,.8,11,.7,.4)*.6+field(n,n,24,.7,12,.5,.4)*.4; w=field(n,n,2,2,13); c=np.array((.560,.540,.505))*(1+.045*l+.03*w)[...,None]; save('brush',np.clip(c,0,1),np.clip(l*.050,-.4,.4),0*l,np.clip(.27+.030*l+.02*w,.1,.6),(80,86))

def cast(n=512):
    """鑄鐵：翻砂的細顆粒，不是石頭那種大疙瘩"""
    h=field(n,n,150,150,21,.4,.4)*.6+field(n,n,70,70,22,.4,.4)*.5+field(n,n,9,9,23)*.9; g=lambda a:(np.roll(h,-1,a)-np.roll(h,1,a))*.5; save('cast',np.array((.0125,.0115,.0105))*(1+.10*field(n,n,6,6,24)+.10*field(n,n,60,60,25))[...,None],np.clip(-g(1)*.17,-.5,.5),np.clip(-g(0)*.17,-.5,.5),np.clip(.56+.04*field(n,n,5,5,26)+.03*field(n,n,90,90,27),.3,.8),(80,86))

# ==================== 鍋子：原點在鍋子正中間、檯面的高度 ====================
OUTER=[(.086,.0561),(.0936,.0573),(.1035,.0601),(.1120,.0646),(.1184,.0713),(.1224,.0800),(.1246,.0900),(.1257,.1040),(.1262,.1200),(.1264,.1400),(.1264,.1520),(.1266,.1572),(.1276,.1604),(.1283,.1632)]
LIP=[(.1283,.1632),(.1283,.1656),(.1276,.1675),(.1263,.1687),(.1248,.1690),(.1232,.1685),(.1220,.1673),(.1212,.1655)]
INNER=[(.1212,.1655),(.1202,.1625),(.1193,.1590),(.1191,.1500),(.1197,.1367),(.1202,.1249),(.1200,.1131),(.1187,.1014),(.1162,.0899),(.1125,.0790),(.1070,.0700),(.1000,.0660),(.0900,.0655)]
CREAM,RIM=np.array((1.04,2.26,1.78)),np.array((.42,.62,.50)); PHI=np.radians((156.,-24.))
def rows(P,n): return smooth(P,n)[0]
def turn(Q,seg,col,a,tex='enamel',uv=lambda u,s,Q:np.stack([u*2,s/.40],-1),close=True):
    """Q：輪廓的點（疏密自己排）；col(th,s,Q)：顏色；a：陰影"""
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); d=np.gradient(Q,s,axis=0); th=np.linspace(0,2*np.pi,seg+1); n=len(Q); R,Y=Q[:,0][:,None],np.repeat(Q[:,1][:,None],seg+1,1); V=np.stack([R*np.cos(th),Y,R*np.sin(th)],-1).reshape(-1,3); nr,ny=d[:,1],-d[:,0]; l=np.hypot(nr,ny)+1e-12; N=np.stack([(nr/l)[:,None]*np.cos(th),np.repeat((ny/l)[:,None],seg+1,1),(nr/l)[:,None]*np.sin(th)],-1).reshape(-1,3)
    S=np.repeat(s,seg+1); u=np.tile(np.linspace(0,1,seg+1),n); return V,N,face_out(V,N,grid_tri(seg+1,n)),uv(u,S,V),col(np.tile(th,n),S,V)
def pot2():
    M=Model(lambda V,N:(N[:,2]>.55)&(np.hypot(V[:,0],V[:,2])>.1205)); Ro=lambda y:interp(y,[p[1] for p in OUTER],[p[0] for p in OUTER]); Ri=lambda y:interp(y,[p[1] for p in INNER[::-1]],[p[0] for p in INNER[::-1]])
    def shell(p):
        r=np.hypot(p[...,0],p[...,2]); y=p[...,1]; return np.maximum(np.maximum(r-Ro(np.clip(y,.0561,.1632)),np.maximum(y-.169,.0558-y)),-np.maximum(r-Ri(np.clip(y,.0655,.1655)),.131-y))
    scene=lambda p:np.minimum(np.minimum(shell(p),p[...,1]),np.maximum(np.hypot(p[...,0],p[...,2])-.105,np.abs(p[...,1]-.012)-.020))
    Q=np.concatenate([rows(OUTER,46),rows(LIP,20)[1:],rows(INNER,34)[1:]]); lo,lp=46,46+19
    def col(th,s,V):
        i=np.repeat(np.arange(len(Q)),97); y=V[:,1]; r=np.hypot(V[:,0],V[:,2]); c=np.ones((len(V),3)); k=sm(.092,.060,y)*(i<lo); c*=1-k[:,None]*np.array((.10,.24,.22)); k=sm(.155,.164,y)*(i<=lp)*.8; c*=1-k[:,None]*np.array((.05,.14,.13))                       # 底下、鍋緣顏色深一點
        t=np.where(i<lo,0,np.where(i>=lp,1,(i-lo)/(lp-lo))); e=np.exp(-((t-.50)/.17)**2)*(i>=lo)*(i<lp)*(.72+.28*np.sin(th*3+1)*np.sin(th*7)); ins=sm(.46,.60,t); q=CREAM*(1+.02*np.sin(th*5+2))[:,None]
        st=(.1405+.0022*np.sin(th*3+.6)+.0012*np.sin(th*11+2)); k=(i>=lp)*sm(st+.0030,st-.0020,y)*sm(.126,.131,y)*.30; q=q*(1-k[:,None]*np.array((.14,.42,.66)))                                                                                      # 湯滾過，鍋壁上淡淡一圈
        c=c*(1-ins)[:,None]+q*ins[:,None]; return c*(1-.8*e)[:,None]+RIM*(.8*e)[:,None]
    V,N,T,uv,c=turn(Q,96,col,None); M.add(V,N,T,uv,c,ao(V+N*.0015,N,scene,(.008,.022,.05,.10),.25),'enamel')
    t=np.linspace(0,2*np.pi,49)[:-1]; V=np.concatenate([[(0,.0561,0)],np.stack([.0862*np.cos(t),0*t+.0561,.0862*np.sin(t)],-1)]); N=np.tile((0,-1.,0),(49,1)); k=np.arange(48); T=np.stack([0*k,1+k,1+(k+1)%48],1); M.add(V,N,face_out(V,N,T),V[:,[0,2]]/.40,np.tile((.90,.76,.78),(49,1)),np.full(49,.25),'enamel')      # 鍋底：看不到，但是要封起來，不然燈光會從鍋口漏到桌上
    for f in PHI:                                                                                                                                                     # 兩邊的把手：跟鍋身融在一起
        er,et=np.array((np.cos(f),0,np.sin(f))),np.array((-np.sin(f),0,np.cos(f))); a=np.linspace(-np.pi/2,np.pi/2,56); pw=lambda v,e:np.sign(v)*np.abs(v)**e; tt=np.concatenate([[-.0365],.0365*pw(np.sin(a),.74),[.0365]]); aa=np.concatenate([[.112],.1235+.0420*pw(np.cos(a),.74),[.112]]); C=np.stack([aa,tt],-1); c0,c1=C[:-1],C[1:]
        def loop(p):
            q=np.stack([p@er,p@et],-1); d=np.full(len(p),9.)
            for u,v in zip(c0,c1): w=v-u; t=np.clip(((q-u)@w)/(w@w),0,1); d=np.minimum(d,np.linalg.norm(q-u-t[:,None]*w,axis=1))
            y=np.abs(p[:,1]-(.1415+.055*(q[:,0]-.125))); return ((d/.0060)**2.5+(y/.0066)**2.5)**.4*.0060-.0060
        body=lambda p:np.hypot(p[...,0],p[...,2])-Ro(np.clip(p[...,1],.0561,.1632)); g=lambda p:smin(body(p),loop(p),.011); mid=er*.144+np.array((0,.1425,0)); ex=np.abs(er)*.034+np.abs(et)*.056+np.array((0,.022,0)); V,N,T=surface(lambda p:np.maximum(g(p),-(p@er)+.112),mid-ex,mid+ex,.0024); V,N,T=trim(V,N,T,lambda p:(body(p)>.00012)&(p@er>.117))
        y=V[:,1]; k=sm(.155,.164,y)*.8; c=1-k[:,None]*np.array((.05,.14,.13)); th=np.arctan2(V[:,2],V[:,0]); th=np.angle(np.exp(1j*(th-f)))+f; M.add(V,N,T,np.stack([th/np.pi,(y-.056)/.40+(np.hypot(V[:,0],V[:,2])-.126)/.40],-1),c,ao(V,N,lambda p:np.minimum(g(p),p[...,1]),(.006,.014,.03),.35),'enamel')
    M.save('pot2')

# ==================== 湯勺：勺頭的口在 y=0，跟 ladle.json 同一個座標 ====================
AX,AW,AO_=np.array((-.1742,.9847,0)),np.array((.9847,.1742,0)),np.array((-.03789,0,0))                                                                  # 木柄的軸、正面、起點
def strip(st,lo,hi,hz,ex,seg,ax=AX,aw=AW,o=AO_,caps=(0,0)):
    """一根柄：每一站的前後（lo、hi）、左右（hz），斷面是圓角的方形；caps：兩頭圓圓地收起來，長多少"""
    st,lo,hi,hz=map(lambda v:np.array(v,float),(st,lo,hi,hz)); mid,ha=(lo+hi)/2,(hi-lo)/2
    for e,L in enumerate(caps):
        if L: b=np.linspace(0,np.pi/2,10)[1:]*(1 if e else 1); k=np.maximum(np.cos(b),.02); s0=st[-1] if e else st[0]; add=[s0+(1 if e else -1)*L*np.sin(b),np.full(9,mid[-1 if e else 0]),ha[-1 if e else 0]*k,hz[-1 if e else 0]*k]; add=add if e else [v[::-1] for v in add]; st,mid,ha,hz=[np.concatenate([u,v] if e else [v,u]) for u,v in zip((st,mid,ha,hz),add)]
    th=np.linspace(0,2*np.pi,seg+1); p=lambda v:np.sign(v)*np.abs(v)**(2/ex); a=mid[:,None]+ha[:,None]*p(np.cos(th)); z=hz[:,None]*p(np.sin(th)); V=o+st[:,None,None]*ax+a[...,None]*aw+z[...,None]*np.array((0,0,1.)); du=np.empty_like(V); du[:,1:-1]=V[:,2:]-V[:,:-2]; du[:,0]=du[:,-1]=V[:,1]-V[:,-2]; dv=np.gradient(V,axis=0); N=np.cross(du,dv); c=(V-(o+st[:,None,None]*ax+mid[:,None,None]*aw)); N*=np.where((N*c).sum(-1,keepdims=True)<0,-1,1); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-15
    V,N=V.reshape(-1,3),N.reshape(-1,3); u=np.tile(np.concatenate([[0],np.cumsum(np.hypot(np.diff(ha.max()*p(np.cos(th))),np.diff(hz.max()*p(np.sin(th)))))]),len(st)); return V,N,face_out(V,N,grid_tri(seg+1,len(st))),u,np.repeat(st,seg+1)
def ladle2():
    M=Model(); a=np.linspace(0,1,24); O=np.radians(64.3)*a; I=np.radians(64.6)*a[::-1]; Q=np.concatenate([np.stack([.0408*np.sin(O),.0155-.0408*np.cos(O)],-1),[(.03690,-.00130),(.03660,-.00045),(.03605,-.00010),(.03550,-.00025),(.03518,-.00070)],np.stack([.03885*np.sin(I),.0157-.03885*np.cos(I)],-1)]); Q[0,0]=Q[-1,0]=.0001; inn=np.arange(len(Q))>=29
    V,N,T,uv,c=turn(Q,64,lambda th,s,V:np.ones((len(V),3)),None,uv=lambda u,s,V:np.stack([s/.035,u*2],-1)); w=np.repeat(inn,65); r=np.hypot(V[:,0],V[:,2]); parts=[(V,N,T,uv,np.where(w,.55+.45*sm(-.024,-.002,V[:,1]),1.))]
    s=np.linspace(-.0070,.1400,64); cen=interp(s,[-.0070,.0100,.0280,.0600,.1400],[.0021,-.0007,-.0002,0,0]); V,N,T,u,v=strip(s,cen-.00125,cen+.00125,interp(s,[-.0070,.0040,.0160,.0300,.0900,.1400],[.0105,.0082,.0056,.0044,.0046,.0054]),4.2,28,np.array((-.1769,.9842,0)),np.array((.9842,.1769,0)),np.array((-.03702,0,0))); parts.append((V,N,T,np.stack([u/.030,v/.12],-1),np.ones(len(V))))
    o=np.cumsum([0]+[len(p[0]) for p in parts]); M.add(*(np.concatenate([p[k] for p in parts]) for k in(0,1)),np.concatenate([p[2]+k for p,k in zip(parts,o)]),np.concatenate([p[3] for p in parts]),(1,1,1),np.concatenate([p[4] for p in parts]),'brush'); M.g[-1]['metal']=.78                                                    # 廚房很暗，全鏡面的鐵會變成一片黑
    S=[.1365,.1439,.1514,.1588,.1662,.1736,.1810,.1885,.1959,.2033,.2107,.2182,.2256,.2330,.2404,.2440]; L=[-.0050,-.0054,-.0056,-.0057,-.0059,-.0060,-.0061,-.0062,-.0063,-.0064,-.0064,-.0064,-.0063,-.0062,-.0060,-.0059]; H=[.0056,.0060,.0061,.0062,.0063,.0064,.0064,.0064,.0063,.0062,.0061,.0059,.0057,.0055,.0053,.0052]; Z=[.0074,.0080,.0083,.0086,.0090,.0092,.0093,.0094,.0094,.0093,.0092,.0090,.0087,.0084,.0080,.0078]
    s=np.linspace(S[0],S[-1],34); q=[interp(s,S,v) for v in(L,H,Z)]; V,N,T,u,v=strip(s,*q,2.35,40,caps=(0,.0052)); k=1-.18*np.exp(-((v-.1375)/.004)**2); M.add(V,N,T,np.stack([u/.17+.12,v/.42+.3],-1),np.array((1.75,1.72,1.55))*k[:,None],np.ones(len(V)),'teak')
    P=[]; s=.1300+np.array((0,.0002,.0008,.0030,.0052,.0060,.0068,.0088,.0094,.0096)); e=np.array((-.0014,-.0006,-.0001,0,0,-.0003,0,0,-.0002,-.0009))                                                                 # 柄口的銅圈
    P.append(strip(s,-.0053-e,.0060+e,.0078+e,2.5,36)[:3])
    for t in(.1583,.1848):
        z0=interp(np.array([t]),S,Z)[0]-.0002; b=np.linspace(0,np.pi/2,7); r=.0026*np.cos(b); h=.0009*np.sin(b); th=np.linspace(0,2*np.pi,17)
        for sg in(-1,1): c=AO_+AX*t; V=(c+r[:,None,None]*(np.cos(th)[:,None]*AX+np.sin(th)[:,None]*AW)+(z0+h)[:,None,None]*np.array((0,0,sg))).reshape(-1,3); N=(np.cos(b)[:,None,None]*(np.cos(th)[:,None]*AX+np.sin(th)[:,None]*AW)*.35+np.sin(b)[:,None,None]*np.array((0,0,sg))+np.array((0,0,sg*.2))).reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True); P.append((V,N,face_out(V,N,grid_tri(17,7))))
    A=np.linspace(0,2*np.pi,45)[:,None]; b=np.linspace(0,2*np.pi,11); c=AO_+AX*.2520; e=np.cos(A)*AX+np.sin(A)*AW; V=(c+e[:,None]*(.0076+.00105*np.cos(b))[None,:,None]+(.00105*np.sin(b))[None,:,None]*np.array((0,0,1.))).reshape(-1,3); N=(e[:,None]*np.cos(b)[None,:,None]+np.sin(b)[None,:,None]*np.array((0,0,1.))).reshape(-1,3); P.append((V,N,face_out(V,N,grid_tri(11,45))))         # 掛勺子的圈
    o=np.cumsum([0]+[len(p[0]) for p in P]); V,N=(np.concatenate([p[k] for p in P]) for k in(0,1)); M.add(V,N,np.concatenate([p[2]+k for p,k in zip(P,o)]),np.stack([V[:,0]*20,V[:,1]*20],-1),np.array(BRASS)*1.5,np.ones(len(V)),'steel'); M.g[-1]['metal']=.72; M.save('ladle2')
if __name__=='__main__': enam(); brush(); cast(); pot2(); ladle2()
