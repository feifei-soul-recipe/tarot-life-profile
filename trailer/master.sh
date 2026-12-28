#!/bin/bash
# 母帶：量響度 → 補到 -14 LUFS → 限制峰值；master.sh 30|15
cd "$(dirname "$0")"; F=$1; mkdir -p audio; ${PY:-python3} - $F <<'P'
import numpy as np,sys,wave,subprocess,re
f=sys.argv[1]; x=np.load(f'audio/{f}.npy').astype(float); SR=48000
def wav(x,n):
    y=(np.clip(x,-1,1)*32767).astype('<i2'); w=wave.open(n,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
def lufs(n):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',n,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; s=e[e.rindex('Summary'):]; g=lambda k:float(re.search(k+r':\s+(-?[\d.]+)',s).group(1)); return g('I'),g('LRA'),g('Peak')
def limit(x,c=.80,look=.004,rel=.09):                       # 提前看 4 毫秒，超過就先壓下來
    from scipy.signal import resample_poly
    up=resample_poly(x,4,1,axis=0); pk=np.abs(up).max(1); pk=pk[:len(pk)//4*4].reshape(-1,4).max(1); pk=np.pad(pk,(0,max(0,len(x)-len(pk))))[:len(x)]; need=np.minimum(1,c/np.maximum(pk,1e-9)); L=int(look*SR)
    from numpy.lib.stride_tricks import sliding_window_view as sw
    m=sw(np.pad(need,(L,L),constant_values=1),2*L+1).min(1); k=np.exp(-1/(rel*SR)); g=np.empty(len(m)); v=1.0
    for i,a in enumerate(m): v=a if a<v else 1-(1-v)*k if False else min(a,v+(1-v)*(1-k)); g[i]=v
    h=np.hanning(L+2)[1:-1]; h/=h.sum(); g=np.convolve(np.pad(g,(L//2,L-1-L//2),mode='edge'),h,'valid')[:len(x)]; return x*np.minimum(g,1)[:,None]
g=1.0
for it in range(5):
    y=limit(np.tanh(x*g*.9)/.9); wav(y,f'audio/{f}.wav'); I,LRA,P=lufs(f'audio/{f}.wav'); 
    if abs(I+14)<.15: break
    g*=10**((-14-I)/20*.9)
print(f,'秒  I %.1f LUFS  LRA %.1f  峰值 %.1f dBTP  增益 %.2f'%(I,LRA,P,g)); np.save(f'audio/{f}m.npy',y.astype(np.float32))
P
