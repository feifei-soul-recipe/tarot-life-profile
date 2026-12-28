"""把幾個模型檔併成一個：python3 merge.py 輸出.json 甲.json 乙.json …（甲.json:貼圖名 可以順便換貼圖）"""
import sys,json,base64,gzip
G=[];B=bytearray()
for a in sys.argv[2:]:
    f,_,tex=a.partition(':');j=json.load(open(f));b=base64.b64decode(j['b'])
    while len(B)%4:B.append(0)
    at=len(B);B.extend(b)
    for g in j['g']:
        for k in 'PNUCSLI':
            if k in g:g[k][0]+=at
        if tex and g['tex']=='own':g['tex']=tex
        G.append(g)
json.dump(dict(g=G,b=base64.b64encode(bytes(B)).decode()),open(sys.argv[1],'w'),separators=(',',':'));print(sys.argv[1],len(G),'塊',len(open(sys.argv[1]).read())//1024,'KB，壓縮後',len(gzip.compress(open(sys.argv[1],'rb').read(),9))//1024)
