"""毛衣和圍裙的布紋：一針一針的毛線、一條一條的棉麻線。python3 weave.py（輸出 ../assets/t/wool_*、canvas_*）"""
import os, numpy as np
from PIL import Image
OUT=os.environ.get('TOUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/t/'); N=512; rg=np.random.default_rng(22)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cloud(n,f,seed):                                                                                     # 可以無縫接起來的雜訊
    r=np.random.default_rng(seed); F=np.fft.fft2(r.normal(size=(n,n))); k=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)); F*=np.exp(-((k-f)/(f*.55))**2); a=np.fft.ifft2(F).real; return a/a.std()
def save(name,alb,h,rough,mm,q=82,slope=1.4):
    """alb 線性光的顏色；h 高度（毫米）；mm 一點多寬"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*mm); gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*mm); g=np.hypot(gx,gy); k=slope*np.tanh(g/slope)/np.maximum(g,1e-9); n=np.stack([-gx*k,gy*k,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    s=np.where(alb<=.0031308,alb*12.92,1.055*np.clip(alb,1e-6,1)**(1/2.4)-.055); Image.fromarray((np.clip(s,0,1)*255+.5).astype('u1')).save(OUT+name+'_a.webp',quality=q,method=6)
    Image.fromarray((np.clip(np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,rough],-1),0,1)*255+.5).astype('u1')).save(OUT+name+'_n.jpg',quality=q,subsampling=0); print(name,[os.path.getsize(OUT+name+e)//1024 for e in('_a.webp','_n.jpg')],'KB 平均',alb.mean((0,1)).round(3))

# ==================== 毛線：平針，一個 V 一個 V；粗細、鬆緊每一針都差一點點 ====================
COLS,ROWS,WIDE=22,30,.0770                                                                               # 一張貼圖有幾針、幾排、多寬（公尺）；一針 3.5 毫米
def wool():
    y,x=np.mgrid[0:N,0:N]; u=(x+.5)/N*COLS; v=(N-1-y+.5)/N*ROWS; wob=cloud(N,3,1)*.035; u=u+wob; v=v+cloud(N,3,2)*.05; W=WIDE*1000/COLS; HH=WIDE*1000/ROWS
    H=np.full((N,N),-1.); ID=np.zeros((N,N),int); TT=np.zeros((N,N)); DD=np.zeros((N,N)); jit=rg.normal(size=(ROWS,COLS,2,3))
    for dc in(-1,0,1):
        for dr in(-2,-1,0,1):
            for s in(0,1):
                c=np.floor(u).astype(int)+dc; r=np.floor(v).astype(int)+dr; j=jit[r%ROWS,c%COLS,s]; fu=(u-c-.5)*W; fv=(v-r)*HH; L=HH*1.62; t=np.clip(fv/L,0,1); sg=-1 if s==0 else 1
                cx=sg*W*(.055+.215*np.sin(np.clip(t*1.12,0,1)*np.pi*.62)**1.05)+j[...,0]*.035; slope=sg*W*.215*np.cos(np.clip(t*1.12,0,1)*np.pi*.62)*np.pi*.62*1.12/L; d=(fu-cx)/np.sqrt(1+slope**2); R=.80*(1+.05*j[...,1]); q=1-(d/R)**2; z=.62*np.sin(np.pi*np.clip(t,0,1)**.82)-.10*t; h=np.where((q>0)&(fv>0)&(fv<L),np.sqrt(np.maximum(q,0))*R*.92+z,-1.); k=h>H; H=np.where(k,h,H); ID=np.where(k,((r%ROWS)*COLS+c%COLS)*2+s,ID); TT=np.where(k,fv,TT); DD=np.where(k,d*sg,DD)
    H=np.maximum(H,-.15); ply=np.sin((TT*1.35+DD*1.25)*2*np.pi/.92+ID*2.4); fib=cloud(N,120,3); fuzz=cloud(N,60,4); body=smooth(-.10,.55,H); h=H+.050*ply*body+.028*fib+.022*fuzz
    for _ in range(1): h=(h*4+np.roll(h,1,0)+np.roll(h,-1,0)+np.roll(h,1,1)+np.roll(h,-1,1))/8                       # 毛線邊緣是毛的，不會一刀切
    deep=smooth(-.15,.95,H); tone=1+.055*rg.normal(size=COLS*ROWS*2)[ID]+.030*ply*body+.045*fib+.018*cloud(N,4,5)
    mel=smooth(1.35,2.4,cloud(N,75,6))*body; base=np.array((1.,1.,1.))*.86; a=base*(tone*(.20+.80*deep**1.25))[...,None]; a=a*(1-mel[...,None])+np.array((1.02,.98,.80))*1.0*mel[...,None]*(.6+.4*deep)[...,None]
    save('wool',a,h,np.clip(.93+.03*fib*0-.05*body,0,1),WIDE*1000/N)
# ==================== 帆布：平織，洗過很多次的棉麻，線有粗有細 ====================
TH,CW_=124,.1120                                                                                         # 幾條線、多寬（公尺）；一條 0.9 毫米
def canvas():
    y,x=np.mgrid[0:N,0:N]; mm=CW_*1000/N; u=(x+.5)/N*TH+cloud(N,5,11)*.10; v=(N-1-y+.5)/N*TH+cloud(N,5,12)*.10; iu,iv=np.floor(u).astype(int),np.floor(v).astype(int); fu,fv=u-iu-.5,v-iv-.5; up=((iu+iv)%2)*2-1
    ta,tb=rg.normal(size=TH),rg.normal(size=TH); la=np.random.default_rng(5).normal(size=(TH,48)); lb=np.random.default_rng(6).normal(size=(TH,48))
    def along(l,i,t): p=t/TH*48; k=np.floor(p).astype(int); f=p-k; f=f*f*(3-2*f); return l[i%TH,k%48]*(1-f)+l[i%TH,(k+1)%48]*f
    wa=.47*(1+.10*ta[iu%TH]+.12*along(la,iu,v)); wb=.47*(1+.10*tb[iv%TH]+.12*along(lb,iv,u))                           # 每條線的粗細，沿著線也會變
    ca=np.sqrt(np.clip(1-(fu/wa)**2,0,1)); cb=np.sqrt(np.clip(1-(fv/wb)**2,0,1)); ha=ca*.28+.16*up*np.cos(np.pi*fv)*ca; hb=cb*.28-.16*up*np.cos(np.pi*fu)*cb; H=np.maximum(ha,hb); warp=ha>hb; fib=cloud(N,150,13)
    tone=np.where(warp,1+.050*ta[iu%TH]+.045*along(la,iu,v),1+.050*tb[iv%TH]+.045*along(lb,iv,u))+.035*fib+.030*cloud(N,6,14); fleck=smooth(2.0,3.0,cloud(N,60,15)); a=np.array((1.,1.,1.))*.88*(tone*(.70+.30*smooth(.02,.34,H)))[...,None]*(1-.22*fleck[...,None]*np.array((.7,1,1.4)))
    save('canvas',a,H+.018*fib,np.clip(.90+.0*H,0,1),mm,slope=1.0)
if __name__=='__main__': wool(); canvas()
