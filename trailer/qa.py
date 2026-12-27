# 成片檢查：python qa.py 30|15
import subprocess,sys,re,json,cv2,numpy as np
f=sys.argv[1]; p=f'ship/{f}.mp4'
j=json.loads(subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,codec_name,profile,width,height,r_frame_rate,nb_read_frames,duration,pix_fmt,color_space,color_range,sample_rate,channels:format=duration,size,bit_rate','-of','json',p],capture_output=True,text=True).stdout)
for s in j['streams']: print(' ',{k:v for k,v in s.items()})
print('  檔案 %.1f MB  %.1f Mbps  %.3f 秒'%(int(j['format']['size'])/1e6,int(j['format']['bit_rate'])/1e6,float(j['format']['duration'])))
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-vn','-f','null','-'],capture_output=True,text=True).stderr; s=e[e.rindex('Summary'):]; print('  響度',*(k+' '+re.search(k+r':\s+(-?[\d.]+)',s).group(1) for k in ('I','LRA','Peak')))
b=open(p,'rb').read(2000000); print('  moov 在前面',b.find(b'moov')<b.find(b'mdat') if b.find(b'mdat')>0 else True)
# 快閃：畫面切成 9×16 塊，量相對亮度；一秒內來回超過三次、範圍超過四分之一才算
c=cv2.VideoCapture(p); L=[];R=[]
while True:
    ok,im=c.read()
    if not ok: break
    q=cv2.resize(im,(36,64),interpolation=cv2.INTER_AREA).astype(np.float32)/255; q=np.where(q<=.04045,q/12.92,((q+.055)/1.055)**2.4); L.append(q@np.array([.0722,.7152,.2126],np.float32))
L=np.array(L); n=len(L); print('  解出',n,'格  全黑格',[i for i in range(n) if L[i].max()<.002][:3],'…',sum(L[i].max()<.002 for i in range(n)),'格')
ev=np.zeros((n,64,36),np.int8); ref=L[0].copy(); dr=np.zeros_like(ref,dtype=np.int8); ext=L[0].copy()
for i in range(1,n):
    d=L[i]-ext; up=(d>=.10)&(np.minimum(L[i],ext)<.8); dn=(d<=-.10)&(np.minimum(L[i],ext)<.8)
    flip=(up&(dr<=0))|(dn&(dr>=0)); ev[i][flip&up]=1; ev[i][flip&dn]=-1; dr=np.where(up,1,np.where(dn,-1,dr)).astype(np.int8); 
    ext=np.where(up|dn,L[i],np.where(dr>0,np.maximum(ext,L[i]),np.where(dr<0,np.minimum(ext,L[i]),ext)))
cnt=np.array([(ev[max(0,i-23):i+1]!=0).sum(0) for i in range(n)]); ar=(cnt>=7).mean((1,2)); print('  快閃：一秒內來回超過三次的面積，最大 %.0f%%（第 %d 格）  超過 25%% 的格數 %d'%(ar.max()*100,int(ar.argmax()),int((ar>.25).sum())))
