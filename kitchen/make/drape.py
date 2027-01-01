"""布料模擬的 Python 這一頭：準備點和彈簧，交給 cloth.c 去算。"""
import numpy as np, ctypes as C, os, subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); SO=os.environ.get('CLOTH_SO') or '/tmp/cloth.so'; SRC=os.path.join(HERE,'cloth.c')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(SRC): subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',SRC,'-o',SO,'-lm'])
L=C.CDLL(SO); fp=np.ctypeslib.ndpointer('f4',flags='C'); ip=np.ctypeslib.ndpointer('i4',flags='C')
class Grid(C.Structure): _fields_=[('lo',C.c_float*3),('h',C.c_float),('n',C.c_int*3),('d',C.c_void_p)]
f_,i_=C.c_float,C.c_int
L.step.argtypes=[i_,fp,fp,fp,fp,ip,i_,ip,ip,fp,fp,fp,i_,ip,i_,ip,fp,i_,ip,i_,ip,fp,fp,fp,i_,ip,C.POINTER(Grid),fp,i_,fp,fp,ip,i_,ip,ip,fp,fp,f_,f_,f_,i_,f_,i_]; L.step.restype=None
L.color.argtypes=[i_,i_,ip,ip,ip]; L.color3.argtypes=[i_,i_,ip,ip]; L.color4.argtypes=[i_,i_,ip,ip]
L.light.argtypes=[i_,fp,fp,i_,fp,i_,ip,f_,i_,fp,f_,f_,fp,fp,f_,i_,fp,fp,fp]; L.light.restype=None
F=lambda a:np.ascontiguousarray(a,'f4'); I=lambda a:np.ascontiguousarray(a,'i4')

class Cloth:
    """一塊一塊加進來的布。springs：(i,j,長度,拉開多軟,壓縮多軟)；bends：(i,j,k,多軟)"""
    def __init__(s): s.x=[]; s.m=[]; s.thk=[]; s.off=[]; s.mask=[]; s.lay=[]; s.n=0; s.S=[]; s.B=[]; s.Q=[]; s.ex=[]
    def points(s,x,m,thk,off,mask,lay):
        x=np.asarray(x,float).reshape(-1,3); k=len(x); o=s.n; b=lambda v:np.broadcast_to(np.asarray(v),(k,)).copy(); s.x.append(x); s.m.append(b(m)); s.thk.append(b(thk)); s.off.append(b(off)); s.mask.append(b(mask)); s.lay.append(b(lay)); s.n+=k; return o
    def spring(s,i,j,l,k,c=None): i=np.asarray(i).ravel(); b=lambda v:np.broadcast_to(np.asarray(v,float),(len(i),)); s.S.append((i,np.asarray(j).ravel(),b(l),b(k),b(k if c is None else c)))
    def bend(s,i,j,k,a): i=np.asarray(i).ravel(); s.B.append((i,np.asarray(j).ravel(),np.asarray(k).ravel(),np.broadcast_to(np.asarray(a,float),(len(i),))))
    def fold(s,q,X,kb,shape=None,keep=0.):
        """兩個三角形共用一條邊的彎折。q：(邊的兩頭、兩邊對面的點)；X：這四顆點攤平以後的位置（每一條自己攤平）；kb：多硬；shape：布記得的樣子（每一點的位置），keep：記得幾成"""
        a,b,c,d=(X[:,k] for k in range(4)); cot=lambda u,v:(u*v).sum(-1)/np.maximum(np.abs(u[...,0]*v[...,1]-u[...,1]*v[...,0]),1e-12); c1,c2,c3,c4=cot(b-a,c-a),cot(b-a,d-a),cot(a-b,c-b),cot(a-b,d-b); area=(np.abs((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])+np.abs((b-a)[:,0]*(d-a)[:,1]-(b-a)[:,1]*(d-a)[:,0]))/2
        q=np.asarray(q); K=np.stack([c3+c4,c1+c2,-c1-c3,-c2-c4],-1); e=np.zeros((len(q),3)) if shape is None else (K[...,None]*shape[q]).sum(1)*np.broadcast_to(np.asarray(keep,float),(len(q),))[:,None]; s.Q.append((q,K,area/(3*np.broadcast_to(np.asarray(kb,float),(len(q),))),e))
    def near(s,i,j): s.ex.append((np.asarray(i).ravel(),np.asarray(j).ravel()))                       # 這兩點本來就貼著，不要互相推
    def ready(s):
        s.x=F(np.concatenate(s.x)); s.v=np.zeros_like(s.x); s.gf=np.ones(s.n,'f4'); s.w=F(1/np.concatenate(s.m)); s.thk,s.off=F(np.concatenate(s.thk)),F(np.concatenate(s.off)); s.mask,s.lay=I(np.concatenate(s.mask)),I(np.concatenate(s.lay))
        i,j,l,k,c=(np.concatenate([q[a] for q in s.S]) for a in range(5)); i,j=I(i),I(j); col=np.zeros(len(i),'i4'); g=L.color(s.n,len(i),i,j,col); o=np.argsort(col,kind='stable'); s.ci,s.cj,s.cl,s.ck,s.cc=I(i[o]),I(j[o]),F(l[o]),F(k[o]),F(c[o]); s.gs=I(np.concatenate([[0],np.cumsum(np.bincount(col,minlength=g))])); s.order=o
        if s.B: b=np.stack([np.concatenate([q[a] for q in s.B]) for a in range(3)],-1); a=np.concatenate([q[3] for q in s.B]); b=I(b); col=np.zeros(len(b),'i4'); g=L.color3(s.n,len(b),b,col); o=np.argsort(col,kind='stable'); s.bi,s.bc=I(b[o]),F(a[o]); s.bs=I(np.concatenate([[0],np.cumsum(np.bincount(col,minlength=g))]))
        else: s.bi,s.bc,s.bs=I(np.zeros((0,3))),F(np.zeros(0)),I([0])
        if s.Q: q,k,a,e_=(np.concatenate([v[e] for v in s.Q]) for e in range(4)); q=I(q); col=np.zeros(len(q),'i4'); g=L.color4(s.n,len(q),q.reshape(-1),col); o=np.argsort(col,kind='stable'); s.qi,s.qk,s.qa,s.qe=I(q[o]),F(k[o]),F(a[o]),F(e_[o]); s.qs=I(np.concatenate([[0],np.cumsum(np.bincount(col,minlength=g))]))
        else: s.qi,s.qk,s.qa,s.qe,s.qs=I(np.zeros((0,4))),F(np.zeros((0,4))),F(np.zeros(0)),F(np.zeros((0,3))),I([0])
        # 彈簧連著的、隔一格的，都不互相推
        import collections
        a=[np.concatenate([i,j]),np.concatenate([j,i])]; E=[np.stack(a,-1)]
        if s.B: b=s.bi; E+=[b[:,[0,2]],b[:,[2,0]]]
        if s.Q: b=s.qi; E+=[b[:,[2,3]],b[:,[3,2]]]
        for p,q in s.ex: E+=[np.stack([p,q],-1),np.stack([q,p],-1)]
        E=np.unique(np.concatenate(E),axis=0); s.exs=I(np.concatenate([[0],np.cumsum(np.bincount(E[:,0],minlength=s.n))])); s.exj=I(E[:,1]); print('  點',s.n,'彈簧',len(s.ci),'彎',len(s.bi),len(s.qi),'顏色',len(s.gs)-1,len(s.bs)-1,len(s.qs)-1)
    def step(s,grid,c0,c1,grav=(0,-9.81,0),damp=1.5,mu=.5,mus=.3,sub=20,dt=1/60,selfc=1):
        a,b=F(c0).reshape(-1,8),F(c1).reshape(-1,8); L.step(s.n,s.x,s.v,s.w,s.thk,s.lay,len(s.ci),s.ci,s.cj,s.cl,s.ck,s.cc,len(s.gs)-1,s.gs,len(s.bi),s.bi.reshape(-1),s.bc,len(s.bs)-1,s.bs,len(s.qi),s.qi.reshape(-1),s.qk.reshape(-1),s.qa,s.qe.reshape(-1),len(s.qs)-1,s.qs,C.byref(grid),s.off,len(a),a.reshape(-1),b.reshape(-1),s.mask,0,s.exs,s.exj,F(grav),s.gf,damp,mu,mus,sub,dt,selfc)

def grid(f,lo,hi,h):
    lo=np.array(lo,float); n=np.ceil((np.array(hi)-lo)/h).astype(int)+1; P=np.stack(np.meshgrid(*[lo[k]+np.arange(n[k])*h for k in range(3)],indexing='ij'),-1).reshape(-1,3); d=F(np.concatenate([f(q) for q in np.array_split(P,40)])); g=Grid((f_*3)(*lo),h,(i_*3)(*[int(k) for k in n]),d.ctypes.data); g.keep=d; return g

def unpack(path):
    """把網頁用的模型讀回來：每一塊的點、法線、貼圖位置、顏色、面"""
    import json,base64; j=json.load(open(path)); a=base64.b64decode(j['b']); out=[]
    for g in j['g']:
        r=lambda k,t:np.frombuffer(a,t,g[k][1],g[k][0]); P=r('P','<u2').reshape(-1,3)/65535*np.array(g['sz'])+np.array(g['lo']); x,y=(r('N','<i2').reshape(-1,2)/32767.).T; z=1-np.abs(x)-np.abs(y); m=z<0; X=np.where(m,(1-np.abs(y))*np.where(x>=0,1,-1),x); Y=np.where(m,(1-np.abs(x))*np.where(y>=0,1,-1),y); N=np.stack([X,Y,z],-1); N/=np.linalg.norm(N,axis=1,keepdims=True)
        out.append(dict(tex=g['tex'],V=P,N=N,U=r('U','<u2').reshape(-1,2)/65535*np.array(g['us'])+np.array(g['ulo']),C=r('C','u1').reshape(-1,4)/255.,S=r('S','u1')/255.,T=r('I','<u2' if g['w']==2 else '<u4').reshape(-1,3).astype(int)))
    return out
def euler(x,y,z):                                                                                        # 跟 js/gl.js 的 quat.euler 一樣：先 z、再 x、最後 y
    x,y,z=np.radians([x,y,z]); c,s=np.cos,np.sin; return np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
def bowed(path,nod=0.,listen=0.):
    """低著頭的頭：角度跟 js/second/cook.js 的 BOW、NECK 一樣"""
    R=euler(29+5*nod-5*listen,4+9*listen,3*listen); K=np.array((0,.46,0)); return [dict(g,V=(g['V']-K)@R.T+K,N=g['N']@R.T) for g in unpack(path)]

def hemi(n):                                                                                             # 半球上均勻、偏向正上方的方向（算四周的光）
    k=np.arange(n)+.5; r=np.sqrt(k/n); a=k*2.399963; return F(np.stack([r*np.cos(a),r*np.sin(a),np.sqrt(1-r*r)],-1))
def disk(n): k=np.arange(n)+.5; r=np.sqrt(k/n); a=k*2.399963; return F(np.stack([r*np.cos(a),r*np.sin(a)],-1))
def light(V,N,MV,MT,far=.10,lift=.0012,lamp=(0,1,0),axis=(0,-1,0),rad=.10,nd=96,nl=48,cell=.008):
    o1=np.zeros(len(V),'f4'); o2=np.zeros(len(V),'f4'); D,Q=hemi(nd),disk(nl); L.light(len(V),F(V),F(N),len(MV),F(MV),len(MT),I(MT),cell,nd,D,far,lift,F(lamp),F(axis),rad,nl,Q,o1,o2); return o1,o2
