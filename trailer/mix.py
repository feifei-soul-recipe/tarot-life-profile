# 配樂與音效：python mix.py 30|15  → audio/<片長>.wav（48k 立體聲）
import numpy as np, sys, os, wave
from scipy.signal import butter, sosfilt, fftconvolve
from edl import *
SR=48000; film=int(sys.argv[1]); S,NF=starts(film); T=NF/24; N=int(round(T*SR)); PAD=SR*7
rng=np.random.default_rng(22); D=os.path.dirname(os.path.abspath(__file__))
KS=('music','low','fx','amb','key'); BB=[{k:np.zeros((N+PAD,2)) for k in KS} for _ in (0,1)]; HH=[np.zeros((N+PAD,2)) for _ in (0,1)]; RR=[np.zeros((N+PAD,2)) for _ in (0,1)]
CUTF=[t for t,s,a,n in S if s is None][0]
sec=lambda f:f/24
def stem(n): return np.fromfile(f'{D}/stems/{n}.f32',np.float32).reshape(-1,2).astype(float)
def filt(x,kind,f,o=2): return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x,axis=0)
def st(x,p=0):                                              # 單聲道變立體聲，p 左右 -1..1
    if x.ndim==2: return x*np.array([min(1,1-p),min(1,1+p)])
    a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)*np.sqrt(2)
def put(bus,x,f,g=1,p=0,hall=0,room=0):                     # f 是格數（可以有小數）
    B,H,R=(BB[0],HH[0],RR[0]) if f<CUTF else (BB[1],HH[1],RR[1]); x=st(x,p)*g; i=int(round(sec(f)*SR)); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N+PAD-i); 
    if n<=0: return
    if bus: B[bus][i:i+n]+=x[:n]
    if hall: H[i:i+n]+=x[:n]*hall
    if room: R[i:i+n]+=x[:n]*room
def t_(s): return np.arange(int(s*SR))/SR
def env(n,a,d,curve=5):                                     # 起音 a 秒、衰減 d 秒
    t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(0,t-a)*curve/d)
def line(ks,n=None):                                        # [(格,值)…] → 每個取樣點的值
    n=n or N+PAD; return np.interp(np.arange(n)/SR*24,[k[0] for k in ks],[k[1] for k in ks])
def noise(s,seed=None): return (np.random.default_rng(seed) if seed is not None else rng).standard_normal(int(s*SR))
def pinkish(s,seed=None): x=noise(s,seed); return filt(x,'low',1200,1)*2.2+x*.12
# ---------- 殘響：巷子很長，房間很小 ----------
def ir(d,bright,pre=.02,seed=1):
    r=np.random.default_rng(seed); n=int(d*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for c in (0,1):
        w=r.standard_normal(n); a=filt(w,'low',bright,1)*np.exp(-t*6.9/d); b=filt(w,'low',bright*.30,1)*np.exp(-t*5.2/d)*1.6; o[:,c]=(a+b)*np.minimum(1,t/pre)
        for _ in range(9): k=int(r.uniform(.012,.11)*SR); o[k,c]+=r.uniform(-1,1)*2.2
    return o/np.sqrt((o**2).sum(0)).max()
HALL=ir(3.6,3200,seed=3); ROOM=ir(.75,4200,.004,seed=4)
def verb(x,h): return np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)] for c in (0,1)],1)
# ---------- 樂器 ----------
def boom(v=1,f0=92,f1=37,d=1.25,mid=.5,click=.35):          # 低音重擊：手機喇叭也要聽得到，所以加一點中頻
    t=t_(d*1.7); f=f1+(f0-f1)*np.exp(-t*17); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.4/d)*np.minimum(1,t/.003)
    x=np.tanh(x*2.1)*.46; n=len(t); sk=165+95*np.exp(-t*30); x+=mid*np.tanh(2.2*np.sin(2*np.pi*np.cumsum(sk)/SR)*np.exp(-t*13))*.44; x+=mid*filt(noise(1.7*d),'band',[150,620],2)[:n]*np.exp(-t*17)*1.25; x+=click*filt(noise(1.7*d),'band',[900,3800],1)[:n]*np.exp(-t*85)*.5; return x*v
def brass(ms,v=1,d=2.0,seed=5,lo=170,hi=1700,at=.03):       # 很低的長音一下：好幾個走音的鋸齒疊起來，由亮變暗
    r=np.random.default_rng(seed); t=t_(d); o=np.zeros((len(t),2))
    for m in ms:
        f=440*2**((m-69)/12)
        for det in (-.11,-.05,.0,.06,.12):
            ph=r.uniform(0,1); s=2*((f*2**(det/12)*t+ph)%1)-1; p=r.uniform(-.8,.8); o+=st(s,p)/len(ms)/5
    e=np.minimum(1,t/at)*np.exp(-t*3.2/d); a=filt(o,'low',lo,2); b=filt(o,'low',hi,2); k=np.exp(-t*3.6/d)[:,None]; o=np.tanh((a*(1-k)+b*k)*3.4)*e[:,None]; return hp(o,45)*v*1.35
def whoosh(d,f0,f1,v=1,p0=-.7,p1=.7,peak=.62,q=.55,seed=9):    # 掃過去的風：一段一段濾
    n=int(d*SR); x=noise(d,seed); o=np.zeros((n,2)); W=2048; hop=512; win=np.hanning(W); fr=np.fft.rfftfreq(W,1/SR)+1
    for i in range(0,n-W,hop):
        u=(i+W/2)/n; fc=f0*(f1/f0)**u; X=np.fft.rfft(x[i:i+W]*win)*np.exp(-.5*(np.log2(fr/fc)/q)**2); y=np.fft.irfft(X)*win; a=(u/peak)**2.4 if u<peak else ((1-u)/(1-peak))**1.6; o[i:i+W]+=st(y,p0+(p1-p0)*u)*a
    return o*v*.55
def riser(d,v=1,seed=11):                                   # 越來越高、越來越急
    n=int(d*SR); t=np.arange(n)/SR; u=t/d; w=whoosh(d,260,7200,1,-.3,.3,.985,.8,seed); f=110*2**(u**1.5*3); s=np.sin(2*np.pi*np.cumsum(f)/SR)*.10+np.sin(2*np.pi*np.cumsum(f*1.006)/SR)*.10
    tr=.62+.38*np.sin(2*np.pi*np.cumsum(4+22*u**2)/SR); return (w*1.0+st(s*(u**1.6)))*(tr[:,None])*v
def shepard(d,rate,v=1):                                    # 一直往上，永遠沒有到。像一整排弦樂往上滑
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); r=np.random.default_rng(6)
    for i in range(8):
        for q in range(3):
            x=(i+t*rate)%8; f=41.2*2**(x+r.uniform(-.018,.018))*(1+.004*np.sin(2*np.pi*r.uniform(4.6,6.0)*t+r.uniform(0,6))); a=np.exp(-.5*((x-3.0)/1.15)**2); ph=2*np.pi*np.cumsum(f)/SR+r.uniform(0,6)
            o+=st(a*sum(np.sin(h*ph)/h**1.35 for h in range(1,6)),r.uniform(-.8,.8))
    return filt(o,'low',3600,1)*(1+.12*np.sin(2*np.pi*7.3*t))[:,None]*v*.055
def piano(m,v=1): return stem(f'p{m}')*v
def air(m,d,v=1,at=.8,rel=1.2,bright=900,seed=2):           # 暖的長音：弦樂的影子
    r=np.random.default_rng(seed+m); n=int(d*SR); t=np.arange(n)/SR; f=440*2**((m-69)/12); o=np.zeros((n,2))
    for k in range(5):
        dt=2**(r.uniform(-.10,.10)/12); lf=1+.0016*np.sin(2*np.pi*r.uniform(3.6,5.4)*t+r.uniform(0,6)); s=np.zeros(n)
        for h in range(1,9):
            if f*h>9000: break
            s+=np.sin(2*np.pi*np.cumsum(f*dt*h*lf)/SR+r.uniform(0,6))/h/(1+(f*h/bright)**2)
        o+=st(s,r.uniform(-.8,.8))
    e=np.minimum(1,t/at)**1.4*np.minimum(1,np.maximum(0,(d-t)/rel)); return o*e[:,None]*v*.10
def drone(fa,fb,ks,cut):                                    # 底下一直在的 D
    n=int(sec(fb-fa)*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); c=np.interp(t*24+fa,[k[0] for k in cut],[k[1] for k in cut]); g=np.interp(t*24+fa,[k[0] for k in ks],[k[1] for k in ks])
    for f,a,p in ((36.71,.45,0),(36.86,.35,.3),(73.42,.8,-.4),(73.71,.7,.5),(110.0,.60,-.6),(110.4,.50,.6),(146.8,.38,.2),(147.3,.30,-.2),(174.6,.16,-.3)):
        s=np.zeros(n)
        for h in range(1,11): s+=np.sin(2*np.pi*f*h*t+h*1.7)/h**1.05/np.sqrt(1+(f*h/c)**4)
        o+=st(s,p)*a
    return o*(g*(1+.10*np.sin(2*np.pi*.23*t)))[:,None]*.055
def pat(bus,name,f,g=1,p=0,hall=0,room=0): put(bus,stem(name),f,g,p,hall,room)
def lp(x,f,o=2): return filt(x,'low',f,o)
def hp(x,f,o=2): return filt(x,'high',f,o)
exec(open(f'{D}/score{film}.py',encoding='utf-8').read())
# ---------- 合起來 ----------
c=int(sec(CUTF)*SR); g1=np.ones(N+PAD); k=int(.006*SR); g1[c-k:c]=np.linspace(1,0,k); g1[c:]=0; g2=np.zeros(N+PAD); g2[c:]=1
mix=np.zeros((N,2))
for B,H,R,g in ((BB[0],HH[0],RR[0],g1),(BB[1],HH[1],RR[1],g2)):
    wet=hp(verb(H,HALL),90)*.9+verb(R,ROOM)*.8; du=line(DUCK)[:,None]; mix+=(((B['music']+B['amb']+wet)*du+B['low']+B['fx']+B['key'])*g[:,None])[:N]
k=int(.10*SR); mix[-k:]*=np.linspace(1,0,k)[:,None]**.6
mix=hp(mix,24)
if len(sys.argv)>2:
    for k in KS: x=(BB[0][k]*g1[:,None]+BB[1][k]*g2[:,None])[:N]; print('%-6s %.1f dB  peak %.2f'%(k,20*np.log10(np.sqrt((x**2).mean())+1e-9),abs(x).max()))
os.makedirs(f'{D}/audio',exist_ok=True); np.save(f'{D}/audio/{film}.npy',mix.astype(np.float32)); print(film,'raw peak %.2f'%abs(mix).max())
