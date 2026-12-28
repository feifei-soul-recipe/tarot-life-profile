# 六張拼成一張經緯度全景：上半張是有門的那一段，下半張是空巷。存的是 sqrt(c/6)
import sys,json,base64,numpy as np
from PIL import Image
d,out=sys.argv[1],sys.argv[2];W,H=512,256;R=[]
for sec in ('main','gap'):
    J=json.load(open(f'{d}/{sec}.json'));v,u=np.mgrid[0:H,0:W];a=((u+.5)/W-.5)*2*np.pi;t=(v+.5)/H*np.pi;D=np.stack([np.cos(a)*np.sin(t),np.cos(t),np.sin(a)*np.sin(t)],2);o=np.zeros((H,W,3));best=np.full((H,W),-1.)
    for q in J:
        A=np.frombuffer(base64.b64decode(q['b']),'<f4').reshape(256,256,4)[...,:3];A=np.nan_to_num(np.clip(A,0,60));z=D@np.array(q['f']);m=z>best;x=D@np.array(q['x'])/np.maximum(z,1e-6);y=D@np.array(q['y'])/np.maximum(z,1e-6);i=np.clip(((x*.5+.5)*256).astype(int),0,255);j=np.clip(((y*.5+.5)*256).astype(int),0,255);o[m]=A[j[m],i[m]];best[m]=z[m]
    print(sec,'平均',o.mean((0,1)).round(4),'最亮',o.max().round(2));R.append(o)
E=np.concatenate(R).reshape(H,2,W//2,2,3).mean((1,3));Image.fromarray((np.sqrt(np.clip(E/6,0,1))*255+.5).astype('u1')).save(out,quality=86,method=6);Image.fromarray((np.clip(E/1.2,0,1)**(1/2.2)*255).astype('u1')).resize((768,768)).save(out.replace('.webp','_look.jpg'));import os;print(os.path.getsize(out)//1024,'KB')
