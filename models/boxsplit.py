"""從一組模型裡把某個範圍內的東西拆成自己的一組，之後才能自己動。只搬動，不改形狀。
python boxsplit.py 原本.json 新的.json 從哪一組 新的名字 x0,y0,z0 x1,y1,z1 [不要拆的：y 低於多少就留著]"""
import sys,json,zlib,base64,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import handfix as hf
def world(g,d): return d['P']/np.array([(1<<b)-1 for b in g['pb']])*np.array(g['sz'])+np.array(g['lo'])
def part(d,I,J):
    """只留用得到的點，照第一次用到的順序重新編號"""
    a=np.concatenate([I.reshape(-1)]+([J.reshape(-1)] if J is not None else [])); u,f=np.unique(a,return_index=True); o=u[np.argsort(f)]; n=np.full(len(d['P']),-1); n[o]=np.arange(len(o)); r={k:(v[o] if k not in('I','J') else v) for k,v in d.items()}; r['I']=n[I]
    if J is not None: r['J']=n[J]
    return r
def split(j,D,i,pick,name):
    """把第 i 組裡的這幾塊（pick 是塊的編號）拆成叫 name 的新的一組"""
    g,d=j['g'][i],D[i]; P=world(g,d); I=d['I']; c=hf.blocks(P,I); m=np.isin(c,pick); assert m.any() and not m.all(); v=np.zeros(len(P),bool); v[I[m].reshape(-1)]=True; J=d.get('J'); mj=v[J].all(1) if J is not None else None; assert J is None or (v[J].any(1)==mj).all(),'遠看的那一版有三角形跨在兩邊'
    a=part(d,I[~m],J[~mj] if J is not None else None); b=part(d,I[m],J[mj] if J is not None else None); g2=dict(g); g2['name']=name; Q=world(g,b); l,h=Q.min(0),Q.max(0); g2['lo']=[round(float(x),6) for x in l]; g2['sz']=[round(float(x),6) for x in h-l]; g2['pb']=[13,13,13]; b['P']=np.clip(np.round((Q-l)/(h-l)*8191),0,8191).astype(int); e=np.abs(world(g2,b)-Q).max()
    for q,r in ((g,a),(g2,b)): q['n']=len(r['P']); q['base']=q['ni']=r['I'].size; q['nj']=r['J'].size if 'J' in r else 0
    if not g2['nj']: g2.pop('nj')
    print('拆出',name,len(np.unique(pick)),'塊',m.sum(),'個三角形，位置誤差 %.4f mm'%(e*1000)); j['g']=j['g'][:i]+[g]+j['g'][i+1:]+[g2]; return j,D[:i]+[a]+D[i+1:]+[b]
def save(j,D,f,old):
    t=[hf.repack(x,y) for x,y in zip(j['g'],D)]; z=b''.join(hf.raw_(x) for x in t); cc=zlib.compressobj(9,zlib.DEFLATED,-15,9); j['g']=[x['g'][0] for x in t]; j['n']=len(z); j['b']=base64.b64encode(cc.compress(z)+cc.flush()).decode(); open(f,'w').write(json.dumps(j,separators=(',',':'))); print('檔案',os.path.getsize(old),'→',os.path.getsize(f))
    k=json.load(open(f)); E=hf.unpack(k); print([(x['name'],x['tex'],len(y['I']),len(y.get('J',[]))) for x,y in zip(k['g'],E)])      # 再打開一次對一遍
if __name__=='__main__':
    j=json.load(open(sys.argv[1])); D=hf.unpack(j); lo=np.array([float(x) for x in sys.argv[5].split(',')]); hi=np.array([float(x) for x in sys.argv[6].split(',')])
    i=[k for k,g in enumerate(j['g']) if g.get('name')==sys.argv[3] and g['tex']=='own'][0]; P=world(j['g'][i],D[i]); I=D[i]['I']; c=hf.blocks(P,I); pick=[k for k in np.unique(c) if (P[I[c==k]].reshape(-1,3).min(0)>lo).all() and (P[I[c==k]].reshape(-1,3).max(0)<hi).all()]
    save(*split(j,D,i,pick,sys.argv[4]),sys.argv[2],sys.argv[1])
