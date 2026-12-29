"""撐傘的人的大衣和靴子的貼圖，補五個地方：python coatfix.py 原本的_a.webp 新的_a.webp 原本的_n.jpg 新的_n.jpg 手的貼圖.npz
一、手靠著大衣時烤進去的黑手印。手會擺開，印子不能留在衣服上：指尖的點補掉，手掌那一段的陰影淡出，手臂貼著身側的那段照舊
二、背後的開衩。網站用的模型把開衩收成一道深褶，原本烤的陰影在這裡一格一格的：照立體的位置重算每一點有多暗
三、袖口。內裡戳到外面的地方烤成一塊一塊的黑，補亮
四、鞋底。踩在地上烤的，抬起腳來是一片死黑：換成有紋路的橡膠底
五、兩隻手的皮膚。垂著的那隻手重擺過（handfix.py），照新的位置重算陰影；指甲、指節、指縫也畫上去
其他地方只多存了一次檔。需要 out/m/man.json（man.py 做出來、還沒壓縮的那一份）"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
import cv2,numpy as np,sys,os
from PIL import Image
src,dst=sys.argv[1:3]; A=np.asarray(Image.open(src).convert('RGBA')).astype(float); al=A[:,:,3]/255; H,W=al.shape
x0,x1,y0,y1=196,420,286,404                                                   # 這一塊布在貼圖上的範圍（左前片，手垂在旁邊的位置）
sub=al[y0:y1,x0:x1].copy()
rgb=A[y0:y1,x0:x1,:3]; yy,xx=np.mgrid[y0:y1,x0:x1]
import json,base64
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
j=json.load(open(HERE + '/out/m/man.json')); raw=base64.b64decode(j['b']); g=j['g'][0]; U=np.frombuffer(raw,'<u2',g['U'][1],g['U'][0]).reshape(-1,2)/65535*np.array(g['us'])+np.array(g['ulo']); I=np.frombuffer(raw,'<u2',g['I'][1],g['I'][0]).reshape(-1,3).astype(int)
_,q=np.unique(np.round(U*8192).astype(int),axis=0,return_inverse=True); q=q.reshape(-1); J=q[I]; n=q.max()+1; _,lab=connected_components(coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),shape=(n,n)),False); c=lab[J[:,0]]
ctr=U[I].mean(1)*1024; t0=np.argmin(np.hypot(ctr[:,0]-310,ctr[:,1]-340)); T=(U[I[c==c[t0]]]*1024); m=np.zeros((H,W),'u1'); [cv2.fillPoly(m,[np.round(t*8).astype(int)],1,shift=3) for t in T]; print('這一片布的三角形',len(T),'範圍',T.reshape(-1,2).min(0),T.reshape(-1,2).max(0))
isl=cv2.dilate(m,np.ones((5,5),'u1'))[y0:y1,x0:x1].astype(bool)               # 邊緣多留兩個點，貼圖取樣時才不會吃到舊的顏色
nl,lb=cv2.connectedComponents((sub<.04).astype('u1')); f=lb[380-y0,258-x0]; flap=(lb==f)&(xx<285)&(xx>238)   # 口袋蓋壓住的地方，看不到，照舊
tip=np.zeros(sub.shape,'u1')
dark=(sub<.17)&~flap&(xx>285)                                                 # 指尖
tip=cv2.dilate(dark.astype('u1'),np.ones((5,5),'u1')); fill=cv2.inpaint((sub*255).astype('u1'),tip,4,cv2.INPAINT_TELEA)/255.; s2=np.where(tip>0,fill,sub); s2=np.where(flap,.5,s2)
k=np.clip((xx-212)/62.,0,1); k=k*k*(3-2*k); keep=1-.86*k                       # 往指尖的方向越來越淡
sm=cv2.GaussianBlur(s2,(0,0),2.2); g=s2-sm; new=1-(1-sm)*keep; new=np.clip(new+g*.5,0,1); w=isl&~flap; out=np.where(w,np.maximum(new,s2),sub)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
c=lin(rgb/255); r=(.65+.35*out)/(.65+.35*sub); c2=srgb(np.clip(c*r[...,None],0,1))*255; B=A.copy(); B[y0:y1,x0:x1,:3]=np.where(w[...,None],c2,rgb); B[y0:y1,x0:x1,3]=out*255
# ---------- 開衩：照立體的位置重算有多暗 ----------
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
g=j['g'][0]; P=np.frombuffer(raw,'<u2',g['P'][1],g['P'][0]).reshape(-1,3)/65535*np.array(g['sz'])+np.array(g['lo']); LX=np.frombuffer(raw,'<u2',g['L'][1],g['L'][0]).reshape(-1,2)[:,0]/65535
rng=np.random.default_rng(7); stp=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); body=LX[I].max(1)<.01; T3=P[I]; fn=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
_,q3=np.unique(np.round(P/2e-4).astype(int),axis=0,return_inverse=True); q3=q3.reshape(-1); ar=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); vn=np.zeros((q3.max()+1,3)); [np.add.at(vn,q3[I[:,k]],ar*body[:,None]) for k in range(3)]; vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
W3=lambda p:(1-stp(.045,.085,np.abs(p[...,0]+.03)))*(1-stp(.70,.755,p[...,1]))*(p[...,2]<-.03)
zone=body&(W3(T3.mean(1))>0)&(fn[:,2]<.35); print('開衩附近的三角形',zone.sum()); pos=np.full((H,W,3),np.nan); nrm=np.zeros((H,W,3)); own=np.zeros((H,W),bool)
for t in np.flatnonzero(zone):
    uv=U[I[t]]*W-.5; lo=np.floor(uv.min(0)-1).astype(int); hi=np.ceil(uv.max(0)+1).astype(int)+1; gx,gy=np.meshgrid(np.arange(max(0,lo[0]),min(W,hi[0])),np.arange(max(0,lo[1]),min(H,hi[1]))); e1,e2=uv[1]-uv[0],uv[2]-uv[0]; D=e1[0]*e2[1]-e1[1]*e2[0]
    if abs(D)<1e-9: continue
    rx,ry=gx-uv[0,0],gy-uv[0,1]; b1=(rx*e2[1]-ry*e2[0])/D; b2=(e1[0]*ry-e1[1]*rx)/D; b0=1-b1-b2; m=np.minimum(np.minimum(b0,b1),b2); hit=(m>-.9/max(1.,np.sqrt(abs(D))))&(~own[gy,gx]|(m>=0)); bb=np.stack([b0,b1,b2],-1); bb=np.clip(bb,0,1); bb/=bb.sum(-1,keepdims=True); yy_,xx_=gy[hit],gx[hit]; pos[yy_,xx_]=bb[hit]@T3[t]; nrm[yy_,xx_]=bb[hit]@vn[q3[I[t]]]; own[yy_,xx_]|=m[hit]>=0
w=np.nan_to_num(W3(np.nan_to_num(pos,nan=9.))); w[np.isnan(pos[:,:,0])]=0; ij=np.argwhere(w>.002); print('要重算的點',len(ij)); tree=BVHTree.FromPolygons([tuple(v) for v in P.tolist()],[tuple(f) for f in I[body].tolist()],all_triangles=True); R=64; k=np.arange(R)+.5; ph=k*2.399963; ct=np.sqrt(1-k/R); st_=np.sqrt(k/R); hemi=np.stack([st_*np.cos(ph),st_*np.sin(ph),ct],1); FAR=.13; ao0=B[:,:,3]/255; ao1=ao0.copy()
for y,x in ij:
    n=nrm[y,x]; n=n/max(1e-9,np.linalg.norm(n)); t=np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]); t/=np.linalg.norm(t); d=hemi@np.stack([t,np.cross(n,t),n]); o=Vector((pos[y,x]+n*.0022).tolist()); s_=0.
    for v in d:
        h=tree.ray_cast(o,Vector(v.tolist()),FAR); s_+=0 if h[0] is None else (1-h[3]/FAR)**.7
    ao1[y,x]=1-s_/R
a2=np.where(w>.002,np.clip(ao1,0,1)**1.35,np.nan); v_=np.nan_to_num(a2); c_=(~np.isnan(a2)).astype(float); a2=cv2.GaussianBlur(v_,(0,0),.9)/np.maximum(cv2.GaussianBlur(c_,(0,0),.9),1e-6); ao1=np.where(w>.002,ao0*(1-w)+a2*w,ao0)
q_=np.nan_to_num(pos,nan=9.); low=stp(.015,.010,np.abs(q_[...,0]+.045))*stp(.392,.376,q_[...,1])*(q_[...,2]<-.074); ao1=np.maximum(ao1,.50*low); print('下角露出來的裡布',int((low>.5).sum()),'點')      # 開衩最下面的缺角看得到裡布，不要死黑
base=lin(B[:,:,:3]/255)/(.65+.35*ao0)[...,None]; ys,xs=np.mgrid[0:H,0:W]; wool=np.median(base[430:640,170:230].reshape(-1,3),0); hemd=1-.30*(1-stp(.36,.42,np.nan_to_num(pos[:,:,1],nan=9.))); c3=base*(1-w[...,None])+wool*hemd[...,None]*w[...,None]
B[:,:,:3]=np.where(w[...,None]>.002,srgb(np.clip(c3*(.65+.35*ao1)[...,None],0,1))*255,B[:,:,:3]); B[:,:,3]=ao1*255
# ---------- 鞋底：前掌人字紋，鞋跟橫紋 ----------
g2=j['g'][1]; rd=lambda k,t,c:np.frombuffer(raw,t,g2[k][1],g2[k][0]).reshape(-1,c); LP=rd('P','<u2',3)/65535*np.array(g2['sz'])+np.array(g2['lo']); LU=rd('U','<u2',2)/65535*np.array(g2['us'])+np.array(g2['ulo']); LI=rd('I','<u2' if g2['w']==2 else '<u4',3).astype(int); T4=LP[LI]; c4=np.cross(T4[:,1]-T4[:,0],T4[:,2]-T4[:,0]); n4=c4/np.maximum(np.linalg.norm(c4,axis=1,keepdims=True),1e-12)
_,q4=np.unique(np.round(LU*8192).astype(int),axis=0,return_inverse=True); q4=q4.reshape(-1); J4=q4[LI]; m4=q4.max()+1; _,l4=connected_components(coo_matrix((np.ones(len(J4)*2),(np.r_[J4[:,0],J4[:,1]],np.r_[J4[:,1],J4[:,2]])),shape=(m4,m4)),False); isle=l4[J4[:,0]]
low4=(n4[:,1]<-.8)&(T4[:,:,1].max(1)<.036); pick=[i for i in np.unique(isle[low4]) if (n4[isle==i,1]<-.6).mean()>.5 and T4[isle==i][:,:,1].max()<.036 and np.ptp(T4[isle==i][:,:,2])>.05]; print('鞋底的片',pick)
def tread(x,z):
    """往下凸出多少（公尺）：溝是 0，紋路頂是 .0028"""
    f=lambda t,w:stp(0,.10,t%1)*(1-stp(1-w-.10,1-w,t%1)); fore=f((z+.42*np.abs(x))/.0135,.30)*stp(.0010,.0022,np.abs(x)); heel=f(z/.0118,.28); mid=np.ones_like(x)*.55
    return .0028*np.where(z>.036,fore,np.where(z<-.016,heel,mid))
sole=np.zeros((H,W)); hN=np.zeros((H,W,2)); hP=np.full((H,W,3),np.nan); ow=np.zeros((H,W),bool)
for t in np.flatnonzero(np.isin(isle,pick)):
    uv=LU[LI[t]]*W-.5; lo=np.floor(uv.min(0)-2).astype(int); hi=np.ceil(uv.max(0)+2).astype(int)+1; gx,gy=np.meshgrid(np.arange(max(0,lo[0]),min(W,hi[0])),np.arange(max(0,lo[1]),min(H,hi[1]))); e1,e2=uv[1]-uv[0],uv[2]-uv[0]; D=e1[0]*e2[1]-e1[1]*e2[0]
    if abs(D)<1e-9: continue
    M=np.linalg.inv(np.array([e1,e2]).T); dP=np.stack([T4[t][1]-T4[t][0],T4[t][2]-T4[t][0]],1)@M; r=np.stack([gx-uv[0,0],gy-uv[0,1]],-1); b12=r@M.T; bb=np.dstack([1-b12.sum(-1),b12]); mn=bb.min(-1); hit=(mn>-1.6/max(1.,np.sqrt(abs(D))))&(~ow[gy,gx]|(mn>=0)); p=T4[t][0]+r@dP.T; h0=tread(p[...,0],p[...,2]); du=p+dP[:,0]*.5; dv=p+dP[:,1]*.5; du0=p-dP[:,0]*.5; dv0=p-dP[:,1]*.5
    gxh=(tread(du[...,0],du[...,2])-tread(du0[...,0],du0[...,2]))/np.linalg.norm(dP[:,0]); gyh=(tread(dv[...,0],dv[...,2])-tread(dv0[...,0],dv0[...,2]))/np.linalg.norm(dP[:,1]); y_,x_=gy[hit],gx[hit]; hP[y_,x_]=p[hit]; hN[y_,x_]=np.stack([-gxh[hit],-gyh[hit]],-1); sole[y_,x_]=1; ow[y_,x_]|=mn[hit]>=0
k=sole>0; top=np.zeros((H,W)); top[k]=np.clip(tread(hP[k][:,0],hP[k][:,2])/.0028,0,1); wear=np.zeros((H,W)); wear[k]=np.exp(-((hP[k][:,2]-.095)/.035)**2-(hP[k][:,0]/.032)**2)+np.exp(-((hP[k][:,2]+.050)/.020)**2-(hP[k][:,0]/.026)**2)
nz=cv2.GaussianBlur(rng.normal(0,1,(H,W)),(0,0),1.1)*2.2; ao3=.34+.52*top; col=np.array([.034,.029,.025])*(1+.9*wear*top+.16*nz)[...,None]*(.55+.45*top)[...,None]; B[k,:3]=srgb(np.clip(col*(.65+.35*ao3)[...,None],0,1))[k]*255; B[k,3]=ao3[k]*255
# ---------- 皮膚 ----------
Z=np.load(sys.argv[5]); hand={}
def raster(uv,*at):
    """把三角形上的數值鋪到貼圖上，邊緣多留一點五個點"""
    out=[np.full((H,W,a.shape[-1]),np.nan) for a in at]; ow_=np.zeros((H,W),bool); on=np.zeros((H,W),bool)
    for t in range(len(uv)):
        q=uv[t]*W-.5; lo=np.floor(q.min(0)-2).astype(int); hi=np.ceil(q.max(0)+2).astype(int)+1; gx,gy=np.meshgrid(np.arange(max(0,lo[0]),min(W,hi[0])),np.arange(max(0,lo[1]),min(H,hi[1]))); M=np.array([q[1]-q[0],q[2]-q[0]]).T; D=np.linalg.det(M)
        if abs(D)<1e-9: continue
        b12=np.stack([gx-q[0,0],gy-q[0,1]],-1)@np.linalg.inv(M).T; bb=np.dstack([1-b12.sum(-1),b12]); mn=bb.min(-1); hit=(mn>-1.5/max(1.,np.sqrt(abs(D))))&(~ow_[gy,gx]|(mn>=0)); bb=np.clip(bb,0,1); bb/=bb.sum(-1,keepdims=True); y_,x_=gy[hit],gx[hit]; on[y_,x_]=True; ow_[y_,x_]|=mn[hit]>=0
        for o,a in zip(out,at): o[y_,x_]=bb[hit]@a[t]
    return on,out
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); all_=BVHTree.FromPolygons([tuple(v) for v in Z['P'].tolist()],[tuple(int(i) for i in f) for f in Z['I']],all_triangles=True); R2=48; k2=np.arange(R2)+.5; hem2=np.stack([np.sqrt(k2/R2)*np.cos(k2*2.399963),np.sqrt(k2/R2)*np.sin(k2*2.399963),np.sqrt(1-k2/R2)],1)
def dark(p,n,far,e=.0008):
    n=unit(n); t=unit(np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0])); d=hem2@np.stack([t,np.cross(n,t),n]); o=Vector((p+n*e).tolist()); s1=s2=0.
    for v in d:
        h=all_.ray_cast(o,Vector(v.tolist()),far)
        if h[0] is not None: s1+=(1-h[3]/far)**.7; s2+=max(0,1-h[3]/.014)
    return 1-s1/R2,1-s2/R2
# ---------- 袖口：內裡原本戳到外面，烘出來一塊一塊的黑。照新的樣子重算，只把太黑的地方補亮 ----------
sl=Z['sleeve']; ct_=Z['P'][Z['I'][sl]].mean(1); sel=np.zeros(len(sl),bool)
for w1,ax in Z['cuff']: h_=(ct_-w1)@ax; sel|=(h_>-.085)&(np.linalg.norm(ct_-w1-h_[:,None]*ax,axis=1)<.085)
f_=Z['I'][sl[sel]]; on,(ps,nr)=raster(Z['uv'][f_],Z['P'][f_],Z['nor'][f_]); old=B[:,:,3]/255; new=np.zeros((H,W)); q_=np.argwhere(on)
for y,x in q_: new[y,x]=dark(ps[y,x],nr[y,x],.13,.0016)[0]
new=cv2.GaussianBlur(new,(0,0),.8)/np.maximum(cv2.GaussianBlur(on.astype(float),(0,0),.8),1e-6); new=np.clip(new,0,1)**1.35; fade=np.zeros((H,W))
for w1,ax in Z['cuff']: p_=np.nan_to_num(ps,nan=9.)-w1; h_=p_@ax; fade=np.maximum(fade,stp(-.085,-.060,h_)*(np.linalg.norm(p_-h_[...,None]*ax,axis=2)<.09))
kk=np.where(on,stp(.10,.26,new-old)*fade,0); kk=cv2.GaussianBlur(cv2.dilate(kk,np.ones((3,3))),(0,0),.8)*on; ao5=old+(np.maximum(new,old)-old)*kk; B[:,:,:3]=np.where(kk[...,None]>.003,srgb(np.clip(lin(B[:,:,:3]/255)/(.65+.35*old)[...,None]*(.65+.35*ao5)[...,None],0,1))*255,B[:,:,:3]); B[:,:,3]=ao5*255; print('袖口補亮的點',int((kk>.5).sum()),'／',len(q_))
rough1=np.full((H,W),np.nan); hex_=lambda s:lin(np.array([int(s[i:i+2],16) for i in (1,3,5)])/255)
for sd in 'LR':
    on,(ps,nr,rs)=raster(Z['uv_'+sd],Z['tri_'+sd],Z['nor_'+sd],Z['rest_'+sd]); m=on; p=rs[m]; nl=np.zeros(m.sum()); red=np.zeros(m.sum()); rim=np.zeros(m.sum())
    for f,(j1,j2,j3,tp,dor) in enumerate(Z['fing_'+sd]):
        L=np.linalg.norm(tp-j3); d3=(tp-j3)/L; ax=np.cross(d3,dor); v=p-j3; t=v@d3/L; x=v@ax; h=v@dor; wd=[.0062,.0052,.0052,.0050,.0041][f]; near=(np.linalg.norm(v-np.outer(np.clip(t,0,1)*L,d3),axis=1)<.0135)&(h>.0005); u=np.abs(x)/wd; e=stp(1.12,.86,u)*stp(.40,.50,t+.06*u*u)*stp(1.03,.97,t); nl=np.maximum(nl,np.where(near,e,0)); o_=stp(1.45,1.1,u)*stp(.26,.38,t+.06*u*u)*stp(1.12,1.04,t); rim=np.maximum(rim,np.where(near,o_*(1-e),0))
        red=np.maximum(red,np.where(np.linalg.norm(v-np.outer(np.clip(t,.45,1)*L,d3),axis=1)<.0125,stp(.35,1.0,t)*.55,0))
        for c_,r_,k_ in ((j1,.0125,.55),(j2,.0095,.65),(j3,.0070,.35)): q=p-c_; red=np.maximum(red,np.exp(-(q**2).sum(1)/r_**2*.55)*np.clip((q@dor)/.004,0,1)*k_)
    old=B[:,:,3][m]/255
    if sd=='L': ab=np.array([dark(a,b,.10) for a,b in zip(ps[m],nr[m])]); ao=np.clip(ab[:,0],.10,1)**1.15; cr=ab[:,1]
    else: ab=np.array([dark(a,b,.10) for a,b in zip(ps[m],nr[m])]); ao=np.clip(np.minimum(ab[:,0],np.maximum(old,.12)+.25),.10,1); cr=ab[:,1]
    n_=(cv2.GaussianBlur(rng.normal(0,1,(H,W)),(0,0),2.2)*4.)[m]; n2_=(cv2.GaussianBlur(rng.normal(0,1,(H,W)),(0,0),.8)*1.7)[m]; mx=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]
    c=mx(np.tile(hex_('#c9a189'),(len(p),1)),hex_('#b88c76'),np.clip(.42+.22*n_+.10*n2_,0,1)); c=mx(c,hex_('#b06d5a'),red*.55); c=mx(c,hex_('#7a4438'),np.clip((1-cr)*1.1,0,1)*.62); c=mx(c,hex_('#8a5546'),rim*.42); c=mx(c,hex_('#d8b3a3'),nl*.75)
    fl=lambda a:(lambda q:cv2.GaussianBlur(np.where(m,q,0),(0,0),.7)/np.maximum(cv2.GaussianBlur(m.astype(float),(0,0),.7),1e-6))(np.zeros((H,W))+0*m if a is None else (lambda z:(z.__setitem__(m,a),z)[1])(np.zeros((H,W)))); ao=fl(ao)[m]
    B[m,:3]=srgb(np.clip(c*(.65+.35*ao)[:,None],0,1))*255; B[m,3]=ao*255; rough1[m]=(.47+.04*n_-.17*nl)*255; hand[sd]=m; print('皮膚',sd,m.sum(),'點 遮蔽平均 %.2f'%ao.mean(),'指甲',int((nl>.5).sum()))
from scipy.ndimage import distance_transform_edt
every=np.zeros((H,W),'u1'); [cv2.fillPoly(every,[np.round((q*W-.5)*16).astype(int)],1,shift=4) for q in np.concatenate([U[I],LU[LI]])]; hh=hand['L']|hand['R']; ds,(iy,ix)=distance_transform_edt(~hh,return_indices=True); gap=(ds<6)&(every==0)&~hh; B[gap]=B[iy[gap],ix[gap]]; rough1[gap]=rough1[iy[gap],ix[gap]]; hand['L']=hand['L']|gap      # 島和島中間的縫：用最近的皮膚補滿
B[:,:,3]=np.maximum(B[:,:,3],.13*255)                                     # 縫裡最暗也留一點光，不要死黑
Image.fromarray(np.clip(np.round(B),0,255).astype('u1')).save(dst+'.tmp','WEBP',quality=88,method=6,alpha_quality=88,exact=True); os.replace(dst+'.tmp',dst)
C=np.asarray(Image.open(dst).convert('RGBA')).astype(float); far=np.ones((H,W),bool); far[y0-8:y1+8,x0-8:x1+8]=False; far&=~(hand['L']|hand['R']); print('別處的差：顏色',np.abs(C-A)[far][:,:3].mean().round(2),'遮蔽',np.abs(C-A)[far][:,3].mean().round(2),'檔案',os.path.getsize(src),'→',os.path.getsize(dst))
from PIL import JpegImagePlugin
im=Image.open(sys.argv[3]); qt=im.quantization; n0=np.asarray(im.convert('RGB')).astype(float); px=np.interp(ys+.5,[428,478,528,625,640],[104,111,121.7,146.7,150.5]); isl0=(xs>88)&(xs<240)&(ys>428)&(ys<700)       # 大片布上只抹掉那條虛線，小片的整片換成乾淨的毛料
line=np.clip((5.5-np.abs(xs+.5-px))/2.5,0,1)*(1-stp(612,618,ys))*stp(428,432,ys); m=np.where(isl0,np.maximum(line,0)*(w>0),(w>.002)*1.)[...,None]; yy2,xx2=(ys-430)%150+470,(xs-0)%50+175; src_=n0[yy2,xx2]; n1=n0*(1-m)+src_*m; rough=np.where(isl0,n0[:,:,2],np.median(n0[470:620,175:225,2])*hemd**.5); n1[:,:,2]=np.where(m[...,0]>0,rough,n0[:,:,2])
nn=np.dstack([hN,np.ones((H,W))]); nn/=np.linalg.norm(nn,axis=2,keepdims=True); n1[k]=np.stack([nn[...,0]*.5+.5,nn[...,1]*.5+.5,.42+.10*(1-top)+.05*np.clip(nz,-1,1)],-1)[k]*255
sk=~np.isnan(rough1); n1[sk,2]=np.clip(rough1[sk],0,255)
Image.fromarray(np.clip(np.round(n1),0,255).astype('u1')).save(sys.argv[4]+'.tmp','JPEG',qtables=qt,subsampling=0,optimize=True); os.replace(sys.argv[4]+'.tmp',sys.argv[4]); n2=np.asarray(Image.open(sys.argv[4]).convert('RGB')).astype(float); far=m[...,0]==0; print('法線：別處的差',np.abs(n2-n0)[far].mean().round(3),'檔案',os.path.getsize(sys.argv[3]),'→',os.path.getsize(sys.argv[4]))
