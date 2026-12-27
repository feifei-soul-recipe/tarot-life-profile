# 整支片每幾格抽一張，排成一大張：python strip.py 片長 起 止 每幾格 寬 欄 輸出
import sys,cv2,numpy as np
film,a,b,st,w,cols,o=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),sys.argv[7]
sys.argv=['comp.py',str(film),'0','0','test']; import comp
L=list(range(a,b,st)); h=w*16//9; rows=(len(L)+cols-1)//cols; S=np.full((rows*(h+20),cols*(w+4),3),45,np.uint8)
for i,f in enumerate(L):
    im=cv2.resize((comp.frame(f)*255).astype(np.uint8),(w,h),interpolation=cv2.INTER_AREA); y=(i//cols)*(h+20); x=(i%cols)*(w+4); S[y+20:y+20+h,x:x+w]=im; cv2.putText(S,f'{f} {f/24:.2f}s',(x+2,y+14),0,.42,(200,230,200),1,cv2.LINE_AA)
cv2.imwrite(o,S,[cv2.IMWRITE_JPEG_QUALITY,88])
