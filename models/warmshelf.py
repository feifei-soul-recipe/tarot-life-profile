"""販賣機下面那一格是溫的：光調暖、調亮一點。烤好 vend.json 以後跑一次，只動櫥窗（vendlit）裡的顏色，其他原樣不動。
（舊的檔案第三顆按鈕是暗的，也會一起亮起來。）
python warmshelf.py 原本的vend.json 新的vend.json [紅,綠,藍 要乘多少]"""
import sys,json,zlib,base64,os,numpy as np; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import handfix as hf
YY=lambda py:.80-py*1.06/1100                                                     # 畫布上的高度 → 公尺
WARM=np.array([1.5,1.24,.88])
def warm(P,f=WARM):
    """每一點要乘多少：下面那一格裡面全暖，下排的價格條暖一半，其他是 1"""
    y=P[:,1]; k=np.where((y<YY(582)+.0012)&(y>YY(904)-.0012),1.,0.); k=np.where((y<=YY(904)-.0012)&(y>YY(980)-.002),.45,k); return 1+(f-1)*k[:,None]
if __name__=='__main__':
    j=json.load(open(sys.argv[1])); D=hf.unpack(j); f=np.array([float(x) for x in sys.argv[3].split(',')]) if len(sys.argv)>3 else WARM
    pack=lambda j,D:(lambda t:([x['g'][0] for x in t],b''.join(hf.raw_(x) for x in t)))([hf.repack(a,b) for a,b in zip(j['g'],D)]); assert pack(j,D)[1]==hf.raw_(j),'拆開再裝回去要一模一樣'
    i=[g.get('name') for g in j['g']].index('vendlit'); g,d=j['g'][i],D[i]; P=d['P']/np.array([(1<<b)-1 for b in g['pb']])*np.array(g['sz'])+np.array(g['lo']); U=d['U']/8191*np.array(g['us'])+np.array(g['ulo']); u=U*[900,1100]
    dark=np.abs(u-[25,1100-615]).max(1)<2; dark|=np.abs(u-[25,615]).max(1)<2; red=(np.abs(u-[25,1100-595]).max(1)<2)|(np.abs(u-[25,595]).max(1)<2); print('暗的按鈕',dark.sum(),'點，紅的',red.sum(),'點')
    if dark.any(): d['U'][dark]=d['U'][red][0]; d['C'][dark]=np.round(np.median(d['C'][red&(P[:,1]<YY(904))],0)).astype(int)
    m=warm(P,f); m[red|dark]=1; C=d['C'][:,:3]/255.; d['C'][:,:3]=np.clip(np.round((np.clip(C**2.2*m,0,1))**(1/2.2)*255),0,255).astype(d['C'].dtype); print('變暖的點',(m!=1).any(1).sum())
    j['g'],z=pack(j,D); cc=zlib.compressobj(9,zlib.DEFLATED,-15,9); j['n']=len(z); j['b']=base64.b64encode(cc.compress(z)+cc.flush()).decode(); open(sys.argv[2],'w').write(json.dumps(j,separators=(',',':'))); print('檔案',os.path.getsize(sys.argv[1]),'→',os.path.getsize(sys.argv[2]))
