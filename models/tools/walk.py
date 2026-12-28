"""撐傘的人走路時，腿會不會從大衣穿出來：python walk.py 結果.png
網站上大衣和腿的動作是在著色器裡算的（kitchen/js/lane/street.js 的 swing、flare、GAIT），這裡用同一套公式算一整個走路週期，從六個方向打光線，
列出每個姿勢看得到幾點腿、幾點空的、幾點褶子裡面，並畫成一張圖（黃：腿，綠：空的，青：褶子裡面）。改了那邊的數字，這裡也要跟著改。
需要 out/m/man.json（man.py 做出來、還沒壓縮的那一份）"""
import os,json,base64,numpy as np,sys,math,cv2
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,t:a+(b-a)*t
HERE = os.path.dirname(os.path.abspath(__file__))
def load(f=HERE + '/../out/m/man.json'):
    j=json.load(open(f)); raw=base64.b64decode(j['b']); R={}
    for g in j['g']:
        T=lambda k,t,c:np.frombuffer(raw,t,g[k][1],g[k][0]).reshape(-1,c)
        R[g['name']]=dict(P=T('P','<u2',3)/65535*np.array(g['sz'])+np.array(g['lo']),I=T('I','<u2' if g['w']==2 else '<u4',3).astype(int),L=T('L','<u2',2)/65535.)
    return R
def curve(k):
    def f(t):
        t%=1; i=0
        while k[i+1][0]<t: i+=1
        (a,p),(b,q)=k[i],k[i+1]; return mix(p,q,float(sst(0,1,(t-a)/(b-a))))
    return f
GAIT=[curve(k) for k in ([[0,23],[.12,18],[.32,1],[.52,-19],[.62,-13],[.78,16],[.90,25],[1,23]],[[0,4],[.14,15],[.40,4],[.52,10],[.72,56],[.94,4],[1,4]],[[0,1],[.08,-5],[.42,9],[.52,4],[.63,-16],[.80,1],[1,1]],[[0,0],[.42,0],[.58,24],[.68,0],[1,0]])]
def legs(step,amp,side): return [math.radians(f(step/2+(0 if side>0 else .5))*amp)*(1 if i==1 else -1) for i,f in enumerate(GAIT)]
def bend(p,cy,cz,a):
    s,k=np.sin(a),np.cos(a); y,z=p[:,1]-cy,p[:,2]-cz; o=p.copy(); o[:,1]=cy+y*k-z*s; o[:,2]=cz+y*s+z*k; return o
def leg(P,a,side):
    p=P.copy(); y,z=P[:,1],P[:,2]; p=bend(p,.055,.112,a[3]*sst(.098,.128,z)*sst(.09,.05,y)); p=bend(p,.088,-.012,a[2]*sst(.150,.085,p[:,1])); p=bend(p,.462,-.004,a[1]*sst(.535,.390,p[:,1])); p=bend(p,.880,0,a[0]); p[:,0]=p[:,0]*side+.088*side; return p
VIEW=dict(back=(0,-1),side=(1,0),front=(0,1),left=(-1,0),bq=(.7071,-.7071),bl=(-.7071,-.7071))
from concurrent.futures import ProcessPoolExecutor
YP=.81; LEN=.482; ZB,ZF=-.101,.138
def prof(ang,back,y0,z0,LEN=LEN):
    h,k=ang; w=k*sst(.535,.390,y0); y,z=y0-.462,z0+.004; s,c=np.sin(w),np.cos(w); y,z=.462+y*c-z*s,-.004+y*s+z*c; y-=.88; s,c=math.sin(h),math.cos(h); return .88+y*c-z*s, y*s+z*c
Y0=np.arange(.56,.20,-.02)
def reach(ang,back):
    y,z=prof(ang,back,Y0,np.interp(Y0,[.22,.30,.38,.46,.55],[-.081,-.083,-.087,-.092,-.096]) if back else np.full(len(Y0),.064)); dy,dz=YP-y,(ZB-z if back else z-ZF); r=np.hypot(dy,dz); t=np.arctan2(dz,np.maximum(dy,.02)); return float((t-np.maximum(0,r-LEN)*9).max())
FALL=(1,.96,.87,.72,.52,.27)
def angles(step,amp):
    R=[]
    for side in (1,-1):
        for back in (True,False):
            m=max((lambda r:r*(w if r>0 else 1+i))(reach(legs(step-i*.08,amp,side)[:2],back)) for i,w in enumerate(FALL)); x=m+.055; R.append(.5*(x+math.sqrt(x*x+.0012)))
    return R      # 右後 右前 左後 左前
def thin(P):
    q=.16*sst(.36,.45,P[:,1]); p=P.copy(); p[:,0]*=1-q; p[:,2]=mix(p[:,2],-.016,q); return p
def swing(M,A4,sw):
    P,Lx=M['P'],M['L'][:,0]; p=P.copy(); w=np.clip((.93-p[:,1])/.56,0,1)**2; x0,z0=P[:,0],P[:,2]; W=[.10*sw,.05*sw,.15*sw]; p[:,2]+=W[0]*x0*w*1.6; p[:,0]+=W[1]*w*p[:,2]*1.4
    d=np.maximum(.90-P[:,1],0); t=np.clip(d/.18,0,1); h=.18*(t**3-.5*t**4)+np.maximum(d-.18,0); s=sst(-.040,.045,x0); b=sst(.09,-.09,z0); e=mix(1,.5,sst(.14,.26,abs(x0))); f=(mix(A4[3],A4[1],s)*(1-b)-mix(A4[2],A4[0],s)*b)*e*(Lx<=.01)
    p[:,2]+=np.sin(f)*h; p[:,1]+=(1-np.cos(f))*h; p[:,0]*=1-.9*(1-np.cos(f))*np.clip(h/.3,0,1); return bend(p,1.330,-.030,W[2]*Lx)
def scan(R,step,amp,views=tuple(VIEW),px=.005,y0=.27,y1=.90,w=.40):
    A,B=legs(step,amp,1),legs(step,amp,-1); sw=math.sin(-A[0])/math.sin(.4); C=swing(R['man'],angles(step,amp),sw); LP=thin(R['leg']['P']); la,lb=leg(LP,A,1),leg(LP,B,-1); I=R['man']['I']; I=I[(C[I][:,:,1].min(1)<1.0)&(R['man']['L'][:,0][I].max(1)<.02)]
    n=len(C); V=np.concatenate([C,la,lb]); F=np.concatenate([I,R['leg']['I']+n,(R['leg']['I']+n+len(la))[:,::-1]]); nC=len(I); T=BVHTree.FromPolygons([tuple(v) for v in V.tolist()],[tuple(f) for f in F.tolist()],all_triangles=True); H,Wd=int((y1-y0)/px),int(2*w/px); out={}
    for k in views:
        dx,dz=VIEW[k]; r=(-dz,dx); D=Vector((-dx,0,-dz)); c=np.zeros((H,Wd),np.int8); z=np.full((H,Wd),9.); f=np.zeros((H,Wd))
        for iy in range(H):
            y=y1-(iy+.5)*px
            for ix in range(Wd):
                s=(ix+.5)*px-w; h=T.ray_cast(Vector((dx+r[0]*s,y,dz+r[1]*s)),D,2.5)
                if h[0] is None: continue
                g=h[1].dot(D); c[iy,ix]=2 if h[2]>=nC else (1 if g<0 else 3); z[iy,ix]=h[3]; f[iy,ix]=abs(g)
        bad=np.zeros((H,Wd),np.int8)
        for ix in range(Wd):
            j=np.flatnonzero(c[:,ix]==1); 
            if len(j)==0: continue
            for iy in np.flatnonzero((c[:,ix]==2)|(c[:,ix]==3)|(c[:,ix]==0)):
                q=j[(j>iy)]; u=j[j<iy]
                if len(q) and len(u) and abs(z[q[0],ix]-z[u[-1],ix])<.05 and (c[iy,ix]==0 or z[iy,ix]>min(z[q[0],ix],z[u[-1],ix])-.03): bad[iy,ix]=1+c[iy,ix]
        out[k]=(c,f,bad)
    return out
def pic(o):
    L=[]
    for k,(c,f,bad) in o.items():
        im=np.zeros(c.shape+(3,),np.uint8); g=40+170*f; im[c==1]=np.stack([g,g,g],-1)[c==1]; im[c==3]=np.stack([g*.9,g*.45,g*.3],-1)[c==3]; im[c==2]=np.stack([g*.3,g*.3,g],-1)[c==2]; im[bad==3]=(0,255,255); im[bad==1]=(0,255,0); im[bad==4]=(255,255,0); L.append(im)
    return np.hstack(L)
def one(a):
    step,amp=a; R=load(); o=scan(R,step,amp); return step,{k:'腿%d 空%d 裡%d'%tuple(int((v[2]==q).sum()) for q in (3,1,4)) for k,v in o.items()},pic(o)
if __name__=='__main__':
    steps=[i/12 for i in range(24)]; tot=0; P=[]
    with ProcessPoolExecutor(3) as ex:
        for s,b,im in ex.map(one,[(s,1.) for s in steps]): tot+=sum(int(v.split()[0][1:]) for v in b.values()); P.append(im); print('%.2f'%s,{k:v for k,v in b.items() if not v.startswith('腿0 空0')} or 'ok',[round(math.degrees(x)) for x in angles(s,1.)])
    print('腿露出來的點',tot); im=np.vstack(P[0:24:2]); cv2.imwrite(sys.argv[1],im); print(im.shape)
