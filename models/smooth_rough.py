"""粗糙度那一層（法線圖的藍色）的壓縮格子抹順，再加一點髮絲紋：python smooth_rough.py 原本的_n.jpg 新的_n.jpg 顏色圖_a.webp
只抹差很小的起伏（一格一格的台階），真的邊界不動；金屬的地方多一點橫的細紋"""
import sys,os,numpy as np,cv2
from PIL import Image
im=Image.open(sys.argv[1]); N=np.asarray(im.convert('RGB')).astype(np.float32); H,W=N.shape[:2]; A=np.asarray(Image.open(sys.argv[3]).convert('RGBA').resize((W,H),Image.BOX)).astype(np.float32); b=N[:,:,2]
s=b.copy()
for _ in range(3): s=cv2.bilateralFilter(s,11,14,4)
sat=A[:,:,:3].max(2)-A[:,:,:3].min(2); metal=((A[:,:,:3].mean(2)>140)&(sat<16)).astype(np.float32); metal=cv2.GaussianBlur(cv2.erode(metal,np.ones((3,3))),(0,0),1.2)
r=np.random.default_rng(5); n=r.normal(size=(H,W)).astype(np.float32); st=cv2.GaussianBlur(n,(0,0),sigmaX=9,sigmaY=.45); st/=st.std(); fine=cv2.GaussianBlur(n[::-1],(0,0),.7); fine/=fine.std()
out=s+metal*st*3.2+fine*.7; d=np.abs(s-b); print('抹掉的起伏 平均 %.2f 最大 %.0f'%(d.mean(),d.max()),'金屬的點',int((metal>.5).sum())); N[:,:,2]=np.clip(out,0,255)
Image.fromarray(np.clip(np.round(N),0,255).astype('u1')).save(sys.argv[2],'JPEG',quality=91,subsampling=0,optimize=True); print('檔案',os.path.getsize(sys.argv[1]),'→',os.path.getsize(sys.argv[2]))
