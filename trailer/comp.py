# 合成一格一格的畫面：python comp.py 30|15 起 止 輸出資料夾 [小圖寬]
import numpy as np, cv2, os, sys, json, glob
from edl import *
cv2.setNumThreads(1)
film,a0,a1,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; small=int(sys.argv[5]) if len(sys.argv)>5 else 0
D=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; S,NF=starts(film); a1=min(a1,NF); os.makedirs(out,exist_ok=True)
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u=(xx/W-.5)*2; v=(yy/H-.5)*2; VIG=(1-.20*np.clip((u*u*.55+v*v*.62)-.35,0,1.2))[...,None].astype(np.float32)
def band(y0,y1,y2,y3,k): t=yy[:,:1]/H; m=np.clip((t-y0)/max(y1-y0,1e-4),0,1)*np.clip((y3-t)/max(y3-y2,1e-4),0,1); return (1-k*(m*m*(3-2*m)))[...,None].astype(np.float32)
G_TOP=band(-.2,-.1,.20,.40,.50); G_MID=band(.28,.42,.52,.66,.34); G_TTL=band(-.2,-.1,.24,.44,.46)*band(.66,.72,.78,.86,.30)
rg=np.random.default_rng(3); GR=[cv2.GaussianBlur(rg.standard_normal((H+160,W+160)).astype(np.float32),(0,0),.75) for _ in range(3)]; GR=[g/g.std() for g in GR]
def load(s,i):
    if s is None: return np.zeros((H,W,3),np.float32)
    for p in (f'{D}/out/{s}/{i:04d}.jpg',):
        if os.path.exists(p): im=cv2.imread(p); return im.astype(np.float32)/255
    L=sorted(glob.glob(f'{D}/pv/{s}/*.jpg'))                    # 還沒算好的先用小圖頂著
    if not L: return np.zeros((H,W,3),np.float32)
    k=min(L,key=lambda q:abs(int(os.path.basename(q)[:4])-i)); return cv2.resize(cv2.imread(k),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
def move(im,sc=1,dx=0,dy=0,rot=0): return cv2.warpAffine(im,cv2.getRotationMatrix2D((W/2,H/2),rot,sc)+np.array([[0,0,dx],[0,0,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def over(im,png,x,y,k=1,s2=True,dy=0):
    o=cv2.imread(png,cv2.IMREAD_UNCHANGED)
    if o is None: return im
    o=o.astype(np.float32)/255; o[...,:3]*=o[...,3:]
    if s2: o=cv2.resize(o,(o.shape[1]//2,o.shape[0]//2),interpolation=cv2.INTER_AREA)
    if dy: o=cv2.warpAffine(o,np.array([[1,0,0],[0,1,dy]],np.float32),(o.shape[1],o.shape[0]))
    h,w=o.shape[:2]; y0,x0=int(y),int(x); r=im[y0:y0+h,x0:x0+w]; o=o[:r.shape[0],:r.shape[1]]; im[y0:y0+h,x0:x0+w]=r*(1-o[...,3:]*k)+o[...,:3]*k; return im
CARD={c:json.load(open(f'{D}/cards/{c}/box.json')) for c,*_ in CARDS[film]}; LEN={c:min([len(glob.glob(f'{D}/cards/{c}/*.png'))]+r) for c,_,*r in CARDS[film]}
def k_text(f,c,t0,fade=6): return sm(t0-1,t0+fade,f)*(1-sm(t0+LEN[c]-5,t0+LEN[c]+1,f))
K16=at(film,'a16'); HIT={30:[(100,1),(190,1.3),(295,.5),(481,.8)],15:[(40,1),(80,1.3),(157,.5),(236,.8)]}[film]+[(K16+22,.30),(K16+30,.30),(K16+38,.38)]   # 重擊、敲門：畫面跟著震
SNAP={'a2b':.05,'a12a':.05,'a12b':.06,'a12g':.06,'a12h':.06,'a12i':.05,'a12v':.05,'a12c':.05,'a12e':.05,'a12f':.05,'a8':.05,'a6':.03}
def frame(f):
    t,s,a,n=[q for q in S if q[0]<=f][-1]; l=f-t; i=a+l; im=load(s,i); sc=1;dx=dy=0
    # 動態模糊補一補：中間幾個瞬間之間的空隙
    if s in ('a5','a7'): im=sum(move(im,1+.0085*k) for k in range(6))/6
    if s=='a14' and 12<=i<=21: w=[9,25,45,61,61,61,45,31,15,7][i-12]; im=cv2.blur(im,(w,1),borderType=cv2.BORDER_REFLECT)
    if s=='a2' and 4<=i<=18: w=[5,7,9,11,13,13,13,13,11,11,9,7,7,5,3][i-4]; im=cv2.blur(im,(w,1),borderType=cv2.BORDER_REFLECT)
    if s=='a4' and i<=9: w=[11,11,9,9,7,7,5,5,3,3][i]; im=cv2.blur(im,(w,1),borderType=cv2.BORDER_REFLECT)
    if s=='a9' and 10<=i<=45: im=(im*2+move(im,rot=.22)+move(im,rot=-.22))/4
    if s in SNAP: sc*=1+SNAP[s]*(1-min(1,l/6))**3
    for h,g in HIT:
        if h<=f<h+12: q=f-h; e=g*np.exp(-q*.42); r=np.random.default_rng(q+h); sc*=1+.018*e+.006*min(1,3*e/g)*min(1,g); dx+=r.uniform(-15,15)*e; dy+=r.uniform(-19,19)*e
    if sc!=1 or dx or dy: im=move(im,sc,dx,dy)
    if s in SNAP and l<3 and s!='a6': im=im*(1+[.34,.16,.06][l])
    if s=='a16': k=sm(9,21,i) if film==30 else sm(19,23,i); im=im*k
    # 顏色：暗部留一點藍，亮部暖一點，對比再拉一點點
    y=im.mean(2,keepdims=True); im=np.clip(im,0,1); im=im+(im*im*(3-2*im)-im)*.16; im*=np.array([1.015,1.0,.995],np.float32)
    q=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.clip(q-.62,0,1); b=cv2.GaussianBlur(b,(0,0),13); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR); im+=b*np.array([.10,.17,.34],np.float32)
    im*=VIG
    # 遊戲介面：點一下的光圈、找到材料的面板（真的介面）
    if s=='a11':
        c=(.4955*W,.342*H)
        if 1<=i<=13:
            k=(i-1)/12; r=34+118*(1-(1-k)**3); al=(1-k)**1.3*.95; m=np.abs(np.sqrt((xx-c[0])**2+(yy-c[1])**2)-r); ring=np.clip(1.6+3.2*(1-k)-m,0,1)*al; d=np.clip((30-np.sqrt((xx-c[0])**2+(yy-c[1])**2))/6,0,1)*(1-sm(3,8,i))*.62; m=np.maximum(ring,d)[...,None]; im=im*(1-m)+np.array([.87,.92,.96],np.float32)*m
        if i>=17: im=over(im,f'{D}/ui/plate.png',0,0,sm(16.5,24,i),False,(1-sm(16.5,25,i))*22)
    for c,t0,*_ in CARDS[film]:
        j=f-t0
        if 0<=j<LEN[c]:
            b=CARD[c]; im=im*(1-(1-(G_TOP if c in ('t1b','t3','t5','t6','t7') else G_TTL if c.startswith('title') else G_MID))*k_text(f,c,t0,10)); im=over(im,f'{D}/cards/{c}/{j:04d}.png',b['x']+(0 if c.startswith('title') else 27 if c=='t4' else 21),b['y'])   # 句尾的標點很輕，往右掛一點，字才會落在正中間
        elif c.startswith('title') and j>=LEN[c]: b=CARD[c]; im=over(im*G_TTL,f'{D}/cards/{c}/{LEN[c]-1:04d}.png',b['x'],b['y'])
    if s is not None:
        r=np.random.default_rng(f*7+1); g=GR[f%3]; ox,oy=r.integers(0,160,2); g=g[oy:oy+H,ox:ox+W]; g=g[:,::-1] if f%2 else g; y=im.mean(2); im=im+(g*(.0065+.014*np.clip(y,0,1)**.5*(1-np.clip(y,0,1)*.6)))[...,None]
    return np.clip(im,0,1)
if __name__=='__main__':
    for f in range(a0,a1):
        im=(frame(f)*255+.5).astype(np.uint8)
        if small: im=cv2.resize(im,(small,small*16//9),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'{out}/{f:04d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    print(film,a0,a1,'ok')
