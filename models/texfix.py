"""大衣貼圖上剩下的細色線：speck.py 找到的點，旁邊是布的顏色才修，換成旁邊的中位數。指甲、指節、鈕釦不動，屬於手和臉的點一格都不碰。
../bl/env/bin/python texfix.py 貼圖.webp speck的結果.npz 新的貼圖.webp 品質 模型.json"""
import sys,json,numpy as np; from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA'); A=np.asarray(im).astype(np.float32).copy(); H,W=A.shape[:2]; z=np.load(sys.argv[2]); b=z['bad']; uv,C,M,Q=z['uv'][b],z['C'][b],z['M'][b],z['Q'][b]
l=M@np.array([.3,.59,.11]); cloth=(np.abs(M[:,0]-M[:,2])<26)&(l>50)&(l<125)&~((np.abs(Q[:,0])<.085)&(Q[:,2]>.13)&(l<60)); print('可疑',b.sum(),'在布上',cloth.sum())
S=np.zeros((H,W,3)); K=np.zeros((H,W))
for u,m in zip(uv[cloth],M[cloth]):
    x,y=u[0]*W-.5,u[1]*H-.5; cx,cy=int(round(x)),int(round(y))
    for j in range(cy-2,cy+3):
        for i in range(cx-2,cx+3):
            if 0<=i<W and 0<=j<H: w=max(0.,1-np.hypot(i-x,j-y)/2.4); S[j,i]+=m*w; K[j,i]+=w
# 手、臉那幾塊在貼圖上佔的格子：不碰
from scarffix import comps,world; import handfix as hf
j=json.load(open(sys.argv[5])); D=hf.unpack(j); g,d=j['g'][0],D[0]; P=world(g,d); I=d['I']; q,lab,nc=comps(P,I); us=d['U']/8191*np.array(g['us'])+np.array(g['ulo']); skin=np.zeros((H,W),bool)
big=np.argsort(-np.bincount(lab)); body=big[0]; own=np.zeros((H,W),bool)
for t in I[lab[I[:,0]]!=body]:
    a,b_,c=us[t]*[W,H]-.5; lo=np.floor(np.minimum(np.minimum(a,b_),c)).astype(int); hi=np.ceil(np.maximum(np.maximum(a,b_),c)).astype(int); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); f=lambda p,r:(r[0]-p[0])*(Y-p[1])-(r[1]-p[1])*(X-p[0]); e=[f(a,b_),f(b_,c),f(c,a)]; m=((e[0]>=-.6)&(e[1]>=-.6)&(e[2]>=-.6))|((e[0]<=.6)&(e[1]<=.6)&(e[2]<=.6)); ok=m&(X>=0)&(X<W)&(Y>=0)&(Y<H); own[Y[ok],X[ok]]=True
print('不碰的格子',own.sum()); K[own]=0
k=K>.05; T=S[k]/K[k][:,None]; d=np.abs(A[k][:,:3]-T).max(1); near=np.minimum(1,K[k]/.6)[:,None]; A[k,:3]=A[k,:3]*(1-near)+T*near; print('改了',k.sum(),'點，平均差',d.mean().round(1))
out=Image.fromarray(np.clip(np.round(A),0,255).astype(np.uint8),'RGBA'); out.save(sys.argv[3],'WEBP',quality=int(sys.argv[4]) if len(sys.argv)>4 else 90,alpha_quality=80,method=6,exact=True)
import os; B=np.asarray(Image.open(sys.argv[3]).convert('RGBA')).astype(np.float32); print('檔案',os.path.getsize(sys.argv[1]),'→',os.path.getsize(sys.argv[3]),'重新壓縮的誤差',np.abs(B-A)[...,:3].mean().round(2),'最大',np.abs(B-A)[...,:3].max())
