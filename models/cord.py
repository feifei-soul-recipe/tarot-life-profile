"""漁夫帽的燈芯絨：一條一條直的絨，可以無縫接。python cord.py 輸出資料夾"""
import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
N=512; r=np.random.default_rng(3); y,x=np.mgrid[0:N,0:N]/N; K=34; f=lambda s,a=1:nd.gaussian_filter(r.normal(size=(N,N)),(s*a,s),mode='wrap')
n=lambda z:(z-z.mean())/z.std(); t=(x*K+n(f(26,1.6))*.05)%1; w=np.abs(np.sin(np.pi*t))**.55; pile=n(f(1.0,2.6)); big=n(f(20)); h=w*1.0+pile*.05
c=.60+.30*w+pile*.030+big*.018-.10*(w<.35); c=np.clip(c*.92,0,1); a=np.stack([c,c*.995,c*.985],-1); Image.fromarray((a*255).astype('u1')).save(sys.argv[1]+'/cord_a.webp',quality=82)
g=nd.gaussian_filter(h,.8,mode='wrap'); dx=(np.roll(g,-1,1)-np.roll(g,1,1))*2.2; dy=(np.roll(g,-1,0)-np.roll(g,1,0))*2.2; l=np.sqrt(dx*dx+dy*dy+1); ro=np.clip(.90-.05*w+pile*.015,0,1); Image.fromarray((np.stack([.5-dx/l*.5,.5+dy/l*.5,ro],-1)*255).astype('u1')).save(sys.argv[1]+'/cord_n.jpg',quality=84)
