# 把聲音畫出來看：上面是音量（每格一點），下面是頻譜，直線是剪接點
import numpy as np, sys, cv2
from edl import *
film=int(sys.argv[1]); x=np.load(f'audio/{film}m.npy') if len(sys.argv)<3 else None
if x is None:
    import subprocess; r=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout; x=np.frombuffer(r,np.float32).reshape(-1,2)
SR=48000; m=x.mean(1); S,NF=starts(film); W=1800; img=np.zeros((1000,W,3),np.uint8)
rms=np.array([np.sqrt((x[int(f/24*SR):int((f+1)/24*SR)]**2).mean()) for f in range(NF)]); db=20*np.log10(rms+1e-6)
mid=np.fft.irfft(np.fft.rfft(m)*(np.fft.rfftfreq(len(m),1/SR)>250),len(m)); rm=20*np.log10(np.array([np.sqrt((mid[int(f/24*SR):int((f+1)/24*SR)]**2).mean()) for f in range(NF)])+1e-6)
X=lambda f:int(f/NF*W)
for g in range(-60,1,10): y=int(-g/60*280)+5; cv2.line(img,(0,y),(W,y),(45,45,45),1); cv2.putText(img,str(g),(2,y+12),0,.38,(110,110,110),1)
for c,arr in (((90,170,255),db),((255,200,90),rm)):
    pts=np.array([[X(i+.5),int(np.clip(-v,0,60)/60*280)+5] for i,v in enumerate(arr)]); cv2.polylines(img,[pts],False,c,1,cv2.LINE_AA)
n=4096; hop=max(1,(len(m)-n)//W); win=np.hanning(n); fr=np.fft.rfftfreq(n,1/SR); rows=680; F=30*2**(np.linspace(0,9.2,rows)); idx=np.searchsorted(fr,F).clip(1,len(fr)-1)
P=np.zeros((rows,W))
for i in range(W):
    a=min(len(m)-n,i*hop); s=np.abs(np.fft.rfft(m[a:a+n]*win))/n*4; P[:,i]=20*np.log10(s[idx]+1e-7)
v=np.clip((P+95)/75,0,1); sp=cv2.applyColorMap((v[::-1]*255).astype(np.uint8),cv2.COLORMAP_INFERNO); img[310:310+rows]=sp
for t,s,a,k in S: cv2.line(img,(X(t),0),(X(t),1000),(80,200,80),1); cv2.putText(img,s or '--',(X(t)+2,304),0,.36,(150,255,150),1)
for hz in (60,120,250,500,1000,2000,4000,8000): y=310+rows-1-int(np.log2(hz/30)/9.2*rows); cv2.putText(img,str(hz),(2,y),0,.36,(255,255,255),1)
cv2.imwrite(f'audio/{film}.png',img)
