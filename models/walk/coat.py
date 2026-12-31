"""撐傘的人走路時，腿會不會從大衣穿出來、垂著的手會不會插進大衣。
node poses.mjs 姿勢.json && python coat.py 姿勢.json 網站用的man.json 結果.png [網站用的bag.json]
大衣在 man.json 旁邊的 coat.json，會自己去找。大衣和手是分開的兩份：大衣的每一點自己記著哪裡是袖子（L 的第二個數是舉著的那隻手臂）
姿勢直接從 kitchen/js/lane/gait.js 來；下面的 man()、leg() 跟 street.js 的 VS_MAN 是同一套，改了那邊這裡也要改。
圖上黃的是看得到的腿，綠的是空的。需要 bpy、opencv"""
import os,sys,json,math,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0,p) for p in (HERE+'/..',os.environ.get('MDL','')) if p]
import handfix as hf
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from concurrent.futures import ProcessPoolExecutor
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
mix=lambda a,b,t:a+(b-a)*t
def load(f):
    j=json.load(open(f)); R={}
    c=os.path.join(os.path.dirname(f),'coat.json')
    if os.path.basename(f)!='coat.json' and 'man' in [g['name'] for g in j['g']] and os.path.exists(c): R['coat']={**load(c)['coat'],'coat':1}
    for g,d in zip(j['g'],hf.unpack(j)): R[g['name']]=dict(P=d['P']/np.array([(1<<b)-1 for b in g['pb']])*np.array(g['sz'])+np.array(g['lo']),I=d['I'][:g['base'][0]//3] if isinstance(g.get('base'),list) else d['I'],L=d['L']/4095.)
    return R
def bend(p,cy,cz,a): s,k=np.sin(a),np.cos(a); y,z=p[:,1]-cy,p[:,2]-cz; o=p.copy(); o[:,1]=cy+y*k-z*s; o[:,2]=cz+y*s+z*k; return o
def turn(p,c,r,w):
    r=np.array(r,float); L=np.linalg.norm(r)
    if L<1e-6: return p
    k=r/L; a=(L*w)[:,None]; q=p-c; u=np.cross(k,q); return q+u*np.sin(a)+np.cross(k,u)*(1-np.cos(a))+c
ry=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
def man(M,q):
    P,Lx=M['P'],M['L'][:,0]; r,c,h,o=q['root'],q['chest'],q['head'],q['o']; hem=-.6*(r['yaw']-o[2]); p=P.copy(); w=np.clip((.93-p[:,1])/.56,0,1)**2; p[:,2]-=hem*p[:,0]*w; p[:,0]+=hem*p[:,2]*w
    A=q['flare']; d=np.maximum(.90-P[:,1],0); t=np.clip(d/.18,0,1); H=.18*(t**3-.5*t**4)+np.maximum(d-.18,0); s=ss(-.040,.045,P[:,0]); b=ss(.09,-.09,P[:,2]); e=mix(1,.5,ss(.14,.26,abs(P[:,0]))); f=(mix(A[3],A[1],s)*(1-b)-mix(A[2],A[0],s)*b)*e*(Lx<=.01)
    p[:,2]+=np.sin(f)*H; p[:,1]+=(1-np.cos(f))*H; p[:,0]*=1-.9*(1-np.cos(f))*np.clip(H/.3,0,1)
    p=bend(p,1.075,-.012,q['arm'][1]*ss(1.125,1.02,P[:,1])*Lx); p=bend(p,1.330,-.030,q['arm'][0]*Lx)
    t=q['arm'][2]*Lx; X,Y=p[:,0]-.165,p[:,1]-1.330; p[:,0]=.165+X*np.cos(t)-Y*np.sin(t); p[:,1]=1.330+X*np.sin(t)+Y*np.cos(t)
    k=np.maximum.reduce([ss(.95,1.28,P[:,1]),ss(0,.5,Lx)]+([M['L'][:,1]] if M.get('coat') else [ss(.165,.180,-P[:,0])*ss(.97,1.01,P[:,1]),ss(.172,.180,P[:,2])*(P[:,1]>.9)]))
    p=turn(p,[0,1.45,.03],[h['pitch']-c['pitch'],c['yaw']-h['yaw'],h['roll']-c['roll']],ss(1.42,1.50,P[:,1])); p=turn(p,[0,1,0],[c['pitch']-r['pitch'],r['yaw']-c['yaw'],c['roll']-r['list']],k); p=turn(p,[0,.88,0],[r['pitch'],0,r['list']],ss(.50,.88,P[:,1]))
    return (p+[0,r['y']-.88,0])@ry(-r['yaw']).T+[r['x'],0,r['z']]
def leg(M,f,side):
    P=M['P']; a=f['a']; q=.16*ss(.36,.45,P[:,1]); p=P.copy(); p[:,0]*=1-q; p[:,2]=mix(p[:,2],-.016,q); y=P[:,1]; p=bend(p,.055,.112,a[3]*ss(.098,.128,p[:,2])*ss(.09,.05,p[:,1]))
    t=-f['roll']*side*ss(.150,.085,y); X,Y=p[:,0].copy(),p[:,1]-.088; p[:,0]=X*np.cos(t)-Y*np.sin(t); p[:,1]=X*np.sin(t)+Y*np.cos(t)+.088
    p=bend(p,.088,-.012,a[2]*ss(.150,.085,y)); p=bend(p,.462,-.004,a[1]*ss(.535,.390,y)); p=bend(p,.880,0,a[0]); p[:,0]*=side; p[:,1]-=.88; return p@rz(f['roll']).T@ry(-f['yaw']).T+f['h']
VIEW=dict(back=(0,-1),side=(1,0),front=(0,1),left=(-1,0),bq=(.7071,-.7071),bl=(-.7071,-.7071))
def scan(R,q,px=.006,y0=.25,y1=.90,w=.45):
    K=R.get('coat') or R['man']; C=man(K,q); la,lb=leg(R['leg'],q['feet'][0],1),leg(R['leg'],q['feet'][1],-1); o=np.array([q['root']['x'],0,q['root']['z']]); turn_=ry(q['o'][2]); C,la,lb=[(v-o)@turn_.T for v in (C,la,lb)]; I=K['I']; I=I[(C[I][:,:,1].min(1)<1.0)&(K['L'][:,0][I].max(1)<.02)]
    n=len(C); V=np.concatenate([C,la,lb]); F=np.concatenate([I,R['leg']['I']+n,(R['leg']['I']+n+len(la))[:,::-1]]); nC=len(I); T=BVHTree.FromPolygons([tuple(v) for v in V.tolist()],[tuple(f) for f in F.tolist()],all_triangles=True); H,Wd=int((y1-y0)/px),int(2*w/px); out={}
    for k,(dx,dz) in VIEW.items():
        r=(-dz,dx); D=Vector((-dx,0,-dz)); c=np.zeros((H,Wd),np.int8); z=np.full((H,Wd),9.); f=np.zeros((H,Wd))
        for iy in range(H):
            y=y1-(iy+.5)*px
            for ix in range(Wd):
                s=(ix+.5)*px-w; h=T.ray_cast(Vector((dx+r[0]*s,y,dz+r[1]*s)),D,2.5)
                if h[0] is None: continue
                g=h[1].dot(D); c[iy,ix]=2 if h[2]>=nC else (1 if g<0 else 3); z[iy,ix]=h[3]; f[iy,ix]=abs(g)
        bad=np.zeros((H,Wd),np.int8); L_=np.maximum.accumulate(c==1,1); R_=np.maximum.accumulate((c==1)[:,::-1],1)[:,::-1]      # 上下都是大衣、中間卻看到腿或空的，才算穿出來；空的還要左右也是大衣，不然只是輪廓收進去的地方
        for ix in range(Wd):
            j=np.flatnonzero(c[:,ix]==1)
            if len(j)==0: continue
            for iy in np.flatnonzero((c[:,ix]==2)|((c[:,ix]==0)&L_[:,ix]&R_[:,ix])):
                a=j[j>iy]; u=j[j<iy]
                if len(a) and len(u) and abs(z[a[0],ix]-z[u[-1],ix])<.05 and (c[iy,ix]==0 or z[iy,ix]>min(z[a[0],ix],z[u[-1],ix])-.03): bad[iy,ix]=1+c[iy,ix]
        out[k]=(c,f,bad)
    return out
def pic(o):
    L=[]
    for c,f,bad in o.values():
        im=np.zeros(c.shape+(3,),np.uint8); g=40+170*f; im[c==1]=np.stack([g,g,g],-1)[c==1]; im[c==3]=np.stack([g*.9,g*.45,g*.3],-1)[c==3]; im[c==2]=np.stack([g*.3,g*.3,g],-1)[c==2]; im[bad==3]=(0,255,255); im[bad==1]=(0,255,0); L.append(im)
    return np.hstack(L)
R=None
def one(a):
    global R
    f,q=a; R=R or load(f); o=scan(R,q); return q['name'],{k:(int((v[2]==3).sum()),int((v[2]==1).sum())) for k,v in o.items()},pic(o)
def hand(f,Q):
    A=load(f); H=A['man']; M=A.get('coat') or H; hv=np.flatnonzero((H['L'][:,0]>.98)&(H['P'][:,1]<.88)&(H['P'][:,0]>.15)); P,I=M['P'],M['I']; c=P[I].mean(1); N=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); out=(M['L'][:,0][I].max(1)<.02)&(c[:,1]<1.02)&(c[:,1]>.45)&(c[:,0]>0)&((N*np.c_[c[:,0],0*c[:,0],c[:,2]-.02]).sum(1)>0); W=[]
    for q in Q:
        C=man(M,q); T=BVHTree.FromPolygons([tuple(v) for v in C.tolist()],[tuple(int(i) for i in t) for t in I[out]],all_triangles=True); D=[]
        X=Vector((ry(-q['root']['yaw'])@np.array([1.,0,0])).tolist())
        for v in man(H,q)[hv]: v=Vector(v.tolist()); r=T.find_nearest(v)[3]; h=T.ray_cast(v,X,.3); D.append(-r if h[0] is not None and h[1].dot(X)>0 else r)      # 往外看會從裡面穿出去的，就是插進去了
        W.append((min(D)*1000,q['name']))
    print('垂著的手離大衣最近 %.1f mm（%s）'%min(W)); print('  其他',' '.join('%.0f'%w[0] for w in W))
GRIP=[.2321,.7427,.0558]                                                          # 跟 street.js 的 GRIP 一樣：手指勾著提把的地方
def bagged(B,q):
    """袋子走到哪裡：照 street.js 的 person() 算一遍"""
    r,c,(a0,a1,a2)=q['root'],q['chest'],q['arm']; p=np.array([GRIP]); p=bend(p,1.075,-.012,np.array([a1])); p=bend(p,1.330,-.030,np.array([a0])); t=max(a2,0); X,Y=p[:,0]-.165,p[:,1]-1.330; p=np.stack([.165+X*math.cos(t)-Y*math.sin(t),1.330+X*math.sin(t)+Y*math.cos(t),p[:,2]],1); one_=np.ones(1)
    p=turn(p,[0,1,0],[c['pitch']-r['pitch'],r['yaw']-c['yaw'],c['roll']-r['list']],one_); p=turn(p,[0,.88,0],[r['pitch'],0,r['list']],one_); at=((p+[0,r['y']-.88,0])@ry(-r['yaw']).T+[r['x'],0,r['z']])[0]
    k,s=math.cos(q['bag']),math.sin(q['bag']); return B@(ry(-c['yaw'])@np.array([[1,0,0],[0,k,-s],[0,s,k]])@rz(math.radians(3))).T+at
def bag(f,fb,Q):
    A=load(f); M=A.get('coat') or A['man']; R=load(fb); P,I=M['P'],M['I']; c=P[I].mean(1); N=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); out=(M['L'][:,0][I].max(1)<.02)&(c[:,1]<1.02)&(c[:,0]>0)&((N*np.c_[c[:,0],0*c[:,0],c[:,2]-.02]).sum(1)>0)
    for n,o in R.items():
        W=[]
        for q in Q:
            C=man(M,q); T=BVHTree.FromPolygons([tuple(v) for v in C.tolist()],[tuple(int(i) for i in t) for t in I[out]],all_triangles=True); X=Vector((ry(-q['root']['yaw'])@np.array([1.,0,0])).tolist()); D=[]
            for v in bagged(o['P'],q)[::3]: v=Vector(v.tolist()); d=T.find_nearest(v)[3]; h=T.ray_cast(v,X,.3); D.append(-d if h[0] is not None and h[1].dot(X)>0 else d)
            W.append((min(D)*1000,q['name'],100*np.mean(np.array(D)<0)))
        print('%s 離大衣最近 %.1f mm（%s），陷進去的點最多 %.1f%%'%(n,*min(W)[:2],max(w[2] for w in W))); print('  其他',' '.join('%.0f'%w[0] for w in W))
if __name__=='__main__':
    Q=json.load(open(sys.argv[1])); part=os.environ.get('PART'); Q=Q[int(part.split('/')[0])::int(part.split('/')[1])] if part else Q; tot=0; P=[]
    hand(sys.argv[2],Q); len(sys.argv)>4 and bag(sys.argv[2],sys.argv[4],Q)
    with ProcessPoolExecutor(int(os.environ.get('JOBS','3'))) as ex:
        for s,b,im in ex.map(one,[(sys.argv[2],q) for q in Q]): tot+=sum(v[0]+v[1] for v in b.values()); P.append(im); bad={k:'腿%d 空%d'%v for k,v in b.items() if sum(v)}; bad and print(s,bad)
    print(len(Q),'個姿勢，穿出來的點一共',tot); cv2.imwrite(sys.argv[3],np.vstack(P[::max(1,len(P)//10)]))
