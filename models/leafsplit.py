"""把盆栽的葉子拆成左右兩半，之後「撥開葉子」才能往兩邊撥。
書店門口那盆：照每一片葉子的根在中線的哪一邊；窗台兩株番茄：只拆兩株中間朝裡長的那些，繞著自己的莖轉開。
python leafsplit.py 原本的plants.json 新的plants.json"""
import sys,json,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import handfix as hf
from boxsplit import split,save,world
j=json.load(open(sys.argv[1])); D=hf.unpack(j); at=lambda n,t:[k for k,g in enumerate(j['g']) if g['name']==n and g['tex']==t][0]
def tops(i):
    P=world(j['g'][i],D[i]); I=D[i]['I']; c=hf.blocks(P,I); return [(k,P[np.unique(I[c==k])]) for k in range(c.max()+1)]
# 書店門口：根的位置（最低的那幾點）在中線左邊還是右邊
i=at('leaves','leafs'); R=[(k,q[q[:,1]<q[:,1].min()+.02].mean(0)) for k,q in tops(i)]; mx=np.median([r[1][0] for r in R]); left=[k for k,r in R if r[0]<mx]; print('中線',mx.round(3),'左',len(left),'右',len(R)-len(left)); j,D=split(j,D,i,left,'leavesL'); j['g'][i]['name']='leavesR'
# 窗台的番茄：莖在 x=4.30 和 4.64。朝中間長的葉子（連葉柄）拆出來
i=at('tomato','leafs'); T=tops(i); S1,S2=4.300,4.640
def inner(q,s,sg): 
    m=q.mean(0); far=np.abs(q[:,0]-s).max(); return (m[0]-s)*sg>.016 and q[:,1].max()-q[:,1].min()<.09 and far>.045
L=[k for k,q in T if q[:,0].min()>4 and q[:,0].mean()<4.47 and inner(q,S1,1)]; Rr=[k for k,q in T if q[:,0].mean()>=4.47 and inner(q,S2,-1)]; print('番茄 左株朝裡',len(L),'右株朝裡',len(Rr))
b=[q for k,q in T if k in L]; print('  離莖最近',[round(float(np.abs(q[:,0]-S1).min()),3) for q in b][:20])
P0=len(j['g']); j,D=split(j,D,i,L,'tomatoL'); i=at('tomato','leafs'); T=tops(i); Rr=[k for k,q in T if q[:,0].mean()>=4.47 and inner(q,S2,-1)]; j,D=split(j,D,i,Rr,'tomatoR'); save(j,D,sys.argv[2],sys.argv[1])
