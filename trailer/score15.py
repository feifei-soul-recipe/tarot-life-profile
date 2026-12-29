A=lambda s,k=0: at(film,s)+k
DUCK=[(A('a14',9),1),(A('a14',10),1)]
rn=stem('rain'); rn=rn+.6*np.roll(rn[:,::-1],SR*7,axis=0); rn=rn+.5*lp(rn,500)
def bed(f0,f1,ks,x=rn,off=0): n=int(sec(f1-f0)*SR); g=1.45*line([(k-f0,v) for k,v in ks],n); put('amb',x[off:off+n]*g[:,None],f0)
bed(0,245,[(0,.35),(19,.35),(21,1.2),(87,1.25),(92,0),(128,0),(132,1.1),(146,1.1),(160,.9),(190,.7),(228,.55),(240,.4),(245,.2)])
bed(249,276,[(249,0),(255,1.5),(276,1.5)],lp(rn,430,3),SR*4)
bed(275,310,[(275,1.35),(284,1.1),(308,.40),(310,.35)],rn,SR*9)
bed(310,360,[(310,.35),(318,.85),(360,.85)],rn,SR*12)
put('music',drone(4,245,[(4,0),(20,.45),(40,.9),(80,1.05),(90,1.15),(94,.62),(130,.66),(146,.8),(147,.35),(160,.7),(200,1.1),(229,1.5),(236,1.2),(245,1.6)],[(4,120),(40,260),(80,480),(94,240),(146,300),(160,520),(229,1500),(245,2600)]),4)
# ===== 電話就在眼前 =====
z=stem('ring'); put('fx',hp(z,250),.4,10.5,-.1,hall=.5,room=.7); put('low',boom(.45,110,40,.8,.6,.4),0,hall=.4); put('fx',whoosh(.6,220,2400,.9,-.3,.3,.93,.6,3),20-13.4,1,hall=.2)
for f,k,g in ((22,1,2.2),(27,2,2.0),(34,3,1.8)): pat('fx',f'step{k}',f,g,(-.12,.12)[k%2],hall=.35)
# ===== 22 號，一次又一次 =====
rev=lambda x:x[::-1]
put('low',boom(1.0,95,36,1.2,.6,.5),40,hall=.4); put('music',brass([26,38,45],.42,1.7),40,hall=.5); pat('fx','latch',39.8,.8,0,hall=.6)
put('fx',whoosh(.46,260,3600,1.5,-.8,.8,.55,.6,21),48,1,hall=.3); put('low',boom(.70,92,38,.7,.6,.5),57,hall=.3); put('music',piano(38),57,.8,hall=.4)
put('fx',whoosh(.36,300,4200,1.7,.8,-.8,.62,.6,22),65,1,hall=.3); put('low',boom(.75,90,38,.6,.6,.6),72,hall=.3); pat('fx','click0',71.8,1.8,.2,hall=.5)
put('low',boom(1.25,100,33,1.9,.75,.7),80,hall=.6); put('music',brass([26,38,39,45],.62,2.3,8,170,2300),80,hall=.7)
# ===== 倒過來 =====
n=int(sec(44)*SR); t=np.arange(n)/SR; u=np.clip(t/sec(36),0,1); gl=2**(-(u*u*(3-2*u))*7/12); o=np.zeros((n,2))
for f0,a,p in ((587.3,.5,-.5),(880,.38,.5),(1174.7,.22,-.2),(622.3,.12,.7)): ph=2*np.pi*np.cumsum(f0*gl*(1+.0022*np.sin(2*np.pi*4.6*t+f0)))/SR; o+=st(np.sin(ph)+.18*np.sin(2*ph),p)*a
o*=(np.minimum(1,t/.6)*np.minimum(1,np.maximum(0,sec(44)-t)/.3))[:,None]; put('music',o,90,.052,hall=1.0)
for f,m in ((100,69),(112,66),(123,62)): x=rev(piano(m,1)[:int(.8*SR)])*np.linspace(0,1,int(.8*SR))[:,None]; put('music',x,f-16,.55,hall=.6)
put('fx',whoosh(1.5,900,120,.75,-.7,.7,.55,.8,31),94,1,hall=.5); pat('fx','drop',103,1.4,-.4,hall=1.6)
# ===== 前面有人 =====
put('low',boom(.6,90,38,.8,.5,.3),130,hall=.3)
for f in (138,): put('low',boom(.42,74,42,.34,.8,.15),f); put('low',boom(.26,66,40,.30,.8,.1),f+4.4)
put('fx',hp(stem('step3'),90),138.2,2.0,.0,hall=1.1)                                                            # 前面那個人的腳步（踩下去的格子用 steps.mjs 算）
b0=A('a10',36); put('fx',stem('buzz'),b0-1,1.2,.05,hall=.4); pat('fx','click0',b0,2.4,.05,hall=1.0); put('low',boom(.95,64,30,1.1,.35,.4),b0,hall=.5)
x=rev(brass([50,51,57],.6,.5,12,300,3200)); put('music',x,b0+8.6-12,.34,hall=.3); put('fx',stem('buzz'),b0+7.6,1.1,.05,hall=.4); pat('fx','click',b0+8,1.8,.05,hall=.7); put('low',boom(.6,90,36,.9,.6,.5),b0+9,hall=.4)
d=sec(80); put('music',shepard(d,.30)*line([(0,0),(10,.45),(40,.9),(74,1.4),(79.5,1.5),(80,0)],int(d*SR))[:,None],150,.95,hall=.12)
# ===== 點一下門牌 =====
t=t_(.12); tap=np.sin(2*np.pi*(1050+700*np.exp(-t*90))*t)*np.exp(-t*48); put('fx',tap,A('a11',4),.17,0,room=.6); put('low',boom(.25,160,90,.18,.9,.7),A('a11',4)); pat('fx','flip',A('a11',5.6),2.1,0,hall=.3)
for f,m,g in ((16.5,59,.95),(20.3,71,.75),(25.1,78,.55)): put('music',piano(m),A('a11',f),g,(0,-.25,.25)[int(f)%3],hall=.3)
put('low',boom(.5,92,40,.7,.5,.3),A('a11',17),hall=.25)
# ===== 快剪、二十二樣 =====
for i,f in enumerate((190,195)): put('low',boom(.65+.08*i,100,40,.42,.95,.8),f,hall=.18)
for i,f in enumerate(range(160,230,5)): pat('fx','tock' if i%2 else 'tick',f-2.2,.55+.07*i,(-.55,.55)[i%2],hall=.12)
put('fx',stem('buzz')[:int(.24*SR)],189.6,1.6,.1,room=.4); pat('fx','click',190.2,1.8,.1,room=.4); pat('fx','meow',194.4,1.5,.15,hall=.35)
put('fx',riser(sec(70),.46),160,1,hall=.12)
L=[3,3,3]+[2]*12+[1]*7; NT=[50,54,57,62,64,66,69,71,74,76,78,81,83,86,88,90,93,95,98,100,102,105]; f=190; 
for i,(d,m) in enumerate(zip(L,NT)):
    if f>=199.5: put('music',piano(m)[:int(1.4*SR)],f,.42+.018*i,.6*np.sin(i*1.9),hall=.28)
    if i%3==0 and f>=199.5: put('low',boom(.45+.02*i,100,42,.3,.9,.5),f,hall=.1)
    f+=d
# ===== 回頭 =====
put('fx',whoosh(.62,240,5200,1.9,.9,-.9,.62,.65,41),A('a14',10)-3.5,1,hall=.3); put('low',boom(1.1,110,34,1.0,.6,.5),A('a14',21),hall=.4)
d=sec(11); x=sum(air(m,d,1,.32,.02,2600) for m in (50,57,62,66,69,74,78,81)); put('music',x,234,.66,hall=.2); put('fx',riser(sec(11),.62,17),234,1)
# ===== 黑。敲門。 =====
tone=lp(st(pinkish(3,77)),180,2); n=int(sec(65)*SR); put('amb',tone[:n]*line([(0,0),(4,1),(65,1)],n)[:,None],245,.020)
for f,k,g in ((A('a16',22),'knock',3.1),(A('a16',30),'knock2',3.0),(A('a16',38),'knock3',3.4)): put('key',stem(k),f-.25,g,0,hall=.10,room=.25); put('low',boom(.42,135,72,.22,.9,.2),f-.1)
# ===== 門開了 =====
pat('fx','latch',275.2,2.6,-.1,hall=.12); pat('fx','creak',277,1.9,-.05,hall=.10,room=.3)
n=int(sec(37)*SR); so=stem('soup')[SR:SR+n]; put('amb',so*line([(0,0),(12,.10),(33,.95),(37,0)],len(so))[:,None],275,1.5)
so=stem('stir')[int(.4*SR):int(.4*SR)+int(sec(35)*SR)]; put('fx',so*line([(0,0),(12,.08),(33,.9),(35,1)],len(so))[:,None],275,1.25,-.2,room=.3)
x=sum(air(m,sec(52),g,1.0,.9,b) for m,g,b in ((38,.9,500),(50,.9,700),(57,.8,800),(62,.7,900),(66,.55,1100),(69,.45,1300))); put('music',x,279,.30,hall=.25)
# ===== 片名 =====
for i,(m,g) in enumerate(((38,.95),(50,.85),(57,.72),(62,.66),(66,.6),(69,.55))): put('music',piano(m),310+i*1.4,g*1.35,(-.3,.3)[i%2]*.6,hall=.45)
put('low',boom(.8,80,36.7,1.6,.25,.1),310,hall=.4); x=sum(air(m,sec(54),1,.4,.3,900) for m in (38,45,50,57,62,66)); put('music',x,310,.13,hall=.3)
for f,m,g in ((322,74,.56),(331,78,.60),(341,71,.50)): put('music',piano(m),f,g*1.5,.18*np.sin(f),hall=.6)
for i in range(11): put('key',hp(stem('key' if i%2 else 'key2'),500),312+18+i-.3,6.5+(i%3),.25,room=.5)
for i,(f,g,p) in enumerate(((322,2.3,.22),(341,1.9,.10),(357.3,.7,.08))): pat('fx',f'step{i%4+1}',f-.6,g,p,hall=.35)
put('fx',lp(stem('ring'),4200),346,6.5,.3,hall=1.1)
