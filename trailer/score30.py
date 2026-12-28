A=lambda s,k=0: at(film,s)+k
DUCK=[(460,1),(461.5,.30),(470,.26),(474,1)]
# ===== 雨 =====
rn=stem('rain'); rn=np.concatenate([rn,rn[SR*3:SR*14]]); rn=rn+.6*np.roll(rn[:,::-1],SR*7,axis=0); rn=rn+.5*lp(rn,500)
def bed(f0,f1,ks,x=rn,off=0): n=int(sec(f1-f0)*SR); g=1.45*line([(k-f0,v) for k,v in ks],n); put('amb',x[off:off+n]*g[:,None],f0)
bed(0,490,[(0,.4),(6,1.15),(196,1.25),(203,0),(248,0),(256,1.0),(286,1.1),(300,1.25),(320,.9),(360,.7),(460,.55),(472,.6),(489,.2)])
bed(500,551,[(500,0),(510,1.5),(551,1.5)],lp(rn,430,3),SR*4)                     # 屋裡聽到的雨，悶悶的
bed(550,630,[(550,1.35),(562,1.2),(598,.42),(630,.30)],rn,SR*9)
bed(630,720,[(630,.3),(642,.85),(720,.85)],rn,SR*12)
# 傘底下：雨打在傘上
r=np.random.default_rng(4)
for i in range(150):
    f=r.uniform(299,322); x=filt(r.standard_normal(int(.05*SR)),'band',[r.uniform(700,1500),r.uniform(2200,4200)],1)*np.exp(-t_(.05)*r.uniform(90,220)); put('amb',x,f,r.uniform(.03,.12),r.uniform(-.9,.9),hall=.05)
# ===== 底下一直在的 D =====
put('music',drone(12,490,[(12,0),(22,.35),(98,.62),(110,.9),(170,1.0),(200,1.15),(206,.62),(250,.66),(285,.8),(287,.35),(300,.62),(360,.95),(420,1.15),(459,1.5),(461,.45),(471,.55),(480,1.2),(490,1.6)],[(12,120),(98,190),(200,480),(206,230),(286,300),(360,520),(459,1500),(461,220),(480,900),(490,2600)]),12)
# ===== 電話，很遠 =====
far=lp(stem('ring'),2600); put('fx',far,1,2.3,.35,hall=2.8); put('fx',far,50,1.6,.35,hall=2.8)
# ===== 路燈醒過來 =====
pat('fx','click',9.4,1.6,.1,hall=.8); put('fx',stem('buzz'),10,.55,.1,hall=.3); pat('fx','latch',15.6,1.5,.05,hall=1.0); put('low',boom(.55,150,58,.6,.9,.8),16,hall=.25); put('fx',stem('buzz'),17.5,.8,.1,hall=.3); pat('fx','click',20.6,1.3,.1,hall=.5)
n=int(sec(79)*SR); t=np.arange(n)/SR; hum=(np.sin(2*np.pi*120*t)+.45*np.sin(2*np.pi*240*t+1)+.25*np.sin(2*np.pi*480*t+2))*np.exp(-t*.9); put('amb',hum,21,.012,.1,hall=.2)
# ===== 腳步 =====
for f,k,g in ((40,1,2.2),(50,2,2.4),(60,3,2.6),(70,4,2.6),(76.5,1,2.2),(83.5,2,1.8),(115,3,3.0),(125,4,3.0),(135,1,3.0),(143.5,2,2.2)): pat('fx',f'step{k}',f-.6,g,(-.12,.12)[k%2],hall=.35)
# ===== 22 號，一次又一次 =====
rev=lambda x:x[::-1]
sw=whoosh(1.0,180,1500,.55,-.2,.2,.97,.7,3); put('fx',sw,100-24,1,hall=.2)
put('low',boom(1.0,95,36,1.7,.6,.5),100,hall=.5); put('music',brass([26,38,45],.42,2.2),100,hall=.6); pat('fx','latch',99.8,.8,0,hall=.8)
for f in (120,130): put('low',boom(.40,88,40,.55,.7,.4),f,hall=.2)
put('low',boom(.60,92,38,.9,.6,.4),140,hall=.35); put('music',piano(38,1.0),147,.9,hall=.5); put('fx',stem('buzz'),153.8,.7,.3,hall=.25); pat('fx','click0',154,1.0,.3,hall=.4); put('low',boom(.35,88,40,.5,.7,.4),160,hall=.2)
put('fx',whoosh(.46,260,3600,1.5,-.8,.8,.55,.6,21),168,1,hall=.35); put('low',boom(.75,90,38,.8,.6,.6),177,hall=.4); pat('fx','click0',176.8,1.8,.2,hall=.6)
put('fx',whoosh(.36,300,4200,1.7,.8,-.8,.62,.6,22),183,1,hall=.35)
put('low',boom(1.25,100,33,2.1,.75,.7),190,hall=.7); put('music',brass([26,38,39,45],.62,2.6,8,170,2300),190,hall=.8)
# ===== 雨停了，整個世界倒過來 =====
n=int(sec(56)*SR); t=np.arange(n)/SR; u=np.clip(t/sec(46),0,1); gl=2**(-(u*u*(3-2*u))*7/12); o=np.zeros((n,2))
for f0,a,p in ((587.3,.5,-.5),(880,.38,.5),(1174.7,.22,-.2),(622.3,.12,.7)): ph=2*np.pi*np.cumsum(f0*gl*(1+.0022*np.sin(2*np.pi*4.6*t+f0)))/SR; o+=st(np.sin(ph)+.18*np.sin(2*ph),p)*a
o*=(np.minimum(1,t/.8)*np.minimum(1,np.maximum(0,sec(56)-t)/.35))[:,None]; put('music',o,202,.050,hall=1.1)
for f,m in ((208,69),(222,66),(236,62)): put('music',rev(piano(m,1)[:int(1.1*SR)])*np.linspace(0,1,int(1.1*SR))[:,None],f-22,.55,hall=.7)
put('fx',whoosh(1.9,900,120,.75,-.7,.7,.55,.8,31),206,1,hall=.5)
for f in (213,231): pat('fx','drop',f,1.4,(-.4,.4)[f%2],hall=1.6)
# ===== 前面有人 =====
put('low',boom(.55,90,38,.9,.5,.3),250,hall=.35)
for f in (260,270,280): put('low',boom(.42,74,42,.34,.8,.15),f); put('low',boom(.26,66,40,.30,.8,.1),f+4.4)
for i,f in enumerate((251,265,278.2)): put('fx',hp(stem(f'step{i%4+1}'),90),f,2.0,.0,hall=1.1)                  # 前面那個人的腳步（踩下去的格子用 steps.mjs 算）
for i,f in enumerate((260.6,275.4)): pat('fx',f'step{(i+2)%4+1}',f,2.2,(-.15,.15)[i%2],hall=.2)                   # 自己的
put('fx',stem('buzz'),285.4,1.2,.05,hall=.4); pat('fx','click0',286.4,2.4,.05,hall=1.0); put('low',boom(.95,64,30,1.2,.35,.4),286.4,hall=.5)
x=rev(brass([50,51,57],.6,1.0,12,300,3200)); put('music',x,294.6-24,.34,hall=.3); put('fx',stem('buzz'),293.6,1.1,.05,hall=.4); pat('fx','click',294,1.8,.05,hall=.7); put('low',boom(.7,90,36,1.3,.6,.5),295,hall=.6)
# ===== 傘底下，那條一直往上的音 =====
d=sec(160); put('music',shepard(d,.24)*line([(0,0),(20,.35),(60,.75),(150,1.35),(159,1.5),(160,0)],int(d*SR))[:,None],300,.95,hall=.15)
# ===== 點一下門牌 =====
t=t_(.12); tap=np.sin(2*np.pi*(1050+700*np.exp(-t*90))*t)*np.exp(-t*48); put('fx',tap,A('a11',4),.17,0,room=.6); put('low',boom(.25,160,90,.18,.9,.7),A('a11',4)); pat('fx','flip',A('a11',5.6),2.1,0,hall=.3)
for f,m,g in ((16.5,59,.95),(20.3,71,.75),(25.1,78,.55)): put('music',piano(m),A('a11',f),g,(0,-.25,.25)[int(f)%3],hall=.35)
put('low',boom(.5,92,40,.8,.5,.3),A('a11',17),hall=.3)
# ===== 看到的都能打開：一剪一下 =====
CU=[360,370,375,380,390,400,405,410,415]
for i,f in enumerate(CU): put('low',boom(.55+.05*i,96+4*i,40,.42,.95,.8),f,hall=.18)
for i,f in enumerate(range(360,460,5)): pat('fx','tock' if i%2 else 'tick',f-2.2,.55+.06*i,(-.55,.55)[i%2],hall=.12)
z=stem('ring')[:int(.46*SR)]; put('fx',hp(z,300),360.2,8.0,-.1,hall=.5,room=.8); put('fx',stem('buzz'),370.6,1.5,.1,room=.4); pat('fx','click',372.4,2.0,.1,room=.4); pat('fx','unl',375.2,1.5,-.05,room=.5); pat('fx','clink',376.6,1.3,.1,room=.5); pat('fx','paper',380.4,2.0,0,room=.5); pat('fx','stamp',390,2.0,0,hall=.3)
pat('fx','lid',400.2,4.2,-.1,hall=.3); pat('fx','meow',404.6,1.5,.15,hall=.4); pat('fx','ignite',409.8,1.0,0,room=.3); x=stem('soup')[SR*2:SR*2+int(.5*SR)]; put('fx',x*np.linspace(1,0,len(x))[:,None]**.5,414.6,2.6)
put('fx',riser(sec(100),.42),360,1,hall=.12)
# ===== 二十二樣，一樣一個音，越來越快 =====
L=[3,3,3]+[2]*12+[1]*7; NT=[50,54,57,62,64,66,69,71,74,76,78,81,83,86,88,90,93,95,98,100,102,105]; f=420
for i,(d,m) in enumerate(zip(L,NT)):
    put('music',piano(m)[:int(1.6*SR)],f,.42+.018*i,.6*np.sin(i*1.9),hall=.30)
    if i%3==0: put('low',boom(.45+.02*i,100,42,.3,.9,.5),f,hall=.1)
    f+=d
put('low',boom(1.0,95,34,1.5,.6,.5),460,hall=.6); put('music',piano(38),461,.8,hall=.5)
# ===== 回頭 =====
put('fx',whoosh(.9,200,5200,1.9,.9,-.9,.60,.65,41),A('a14',9),1,hall=.4); put('low',boom(1.1,110,34,1.2,.6,.5),A('a14',21),hall=.4)
d=sec(14); x=sum(air(m,d,1,.42,.02,2600) for m in (50,57,62,66,69,74,78,81)); put('music',x,476,.62,hall=.2); put('fx',riser(sec(16),.62,17),474,1)
# ===== 黑。敲門。 =====
tone=lp(st(pinkish(6.5,77)),180,2); n=int(sec(140)*SR); put('amb',tone[:n]*line([(0,0),(10,1),(140,1)],n)[:,None],490,.020)
for f,k,p in ((507,3,.5),(515,4,.25)): put('fx',lp(stem(f'step{k}'),420),f,3.2,p,room=.8)
for f,k,g in ((A('a16',22),'knock',3.1),(A('a16',30),'knock2',3.0),(A('a16',38),'knock3',3.4)): put('key',stem(k),f-.25,g,0,hall=.10,room=.25); put('low',boom(.42,135,72,.22,.9,.2),f-.1)
# ===== 門開了 =====
pat('fx','latch',A('a17',.6),2.6,-.1,hall=.12); pat('fx','creak',A('a17',5),1.9,-.05,hall=.10,room=.3)
n=int(sec(84)*SR); so=stem('soup')[SR:SR+n]; put('amb',so*line([(0,0),(14,.10),(46,.95),(80,1.0),(84,0)],len(so))[:,None],A('a17',0),1.5)
so=stem('stir'); e=int(sec(58)*SR); so=so[len(so)-int(.52*SR)-e:len(so)-int(.52*SR)]; put('fx',so*line([(0,0),(14,.08),(44,.9),(58,1)],len(so))[:,None],A('a17',0),1.25,-.2,room=.3); pat('fx','clink',A('a17',58.5),1.7,-.15,room=.6)
x=sum(air(m,sec(96),g,1.9,1.3,b) for m,g,b in ((38,.9,500),(50,.9,700),(57,.8,800),(62,.7,900),(66,.55,1100),(69,.45,1300))); put('music',x,A('a17',10),.27,hall=.25)
put('music',piano(74),A('a17',47),.62,.2,hall=.6)
# ===== 片名 =====
for i,(m,g) in enumerate(((38,.95),(50,.85),(57,.72),(62,.66),(66,.6),(69,.55))): put('music',piano(m),630+i*1.6,g*1.35,(-.3,.3)[i%2]*.6,hall=.5)
put('low',boom(.8,80,36.7,2.2,.25,.1),630,hall=.4); x=sum(air(m,sec(96),1,.5,.6,900) for m in (38,45,50,57,62,66)); put('music',x,630,.13,hall=.3)
for f,m,g in ((648,69,.52),(658,74,.56),(668,78,.60),(678,76,.54),(691,71,.50)): put('music',piano(m),f,g*1.5,.18*np.sin(f),hall=.65)
for i in range(11): put('key',hp(stem('key' if i%2 else 'key2'),500),634+32+2*i-.3,6.5+(i%3),.25,room=.5)
for i,(f,g,p) in enumerate(((632,1.7,.85),(649,2.1,.62),(665.3,2.3,.42),(682,2.3,.22),(701,1.9,.10),(717.3,.7,.08))): pat('fx',f'step{i%4+1}',f-.6,g,p,hall=.35)      # 踩下去的格子用 steps.mjs 算，最後一下是把腳並好
put('fx',lp(stem('ring'),4200),706,6.5,.3,hall=1.2)
