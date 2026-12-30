// 每一個鏡頭：page 哪一頁、dur 幾秒、n 疊幾個瞬間、pre 先擺好、at(t) 這一刻的樣子
(()=>{const P=Math.PI,sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k,io=(x)=>{x=Math.min(1,Math.max(0,x));return x*x*x*(x*(x*6-15)+10)},out=(x)=>{x=Math.min(1,Math.max(0,x));return 1-Math.pow(1-x,3)},inn=(x)=>{x=Math.min(1,Math.max(0,x));return x*x*x};
// 一連串的時間點：[[秒,值],…]，中間平滑
const key=(t,ks,e=io)=>{if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<=ks[i][0]){const [a,b]=[ks[i-1],ks[i]];return mix(a[1],b[1],(ks[i][2]||e)((t-a[0])/(b[0]-a[0])))}return ks[ks.length-1][1]};
// 走路：頭會上下、左右輕輕晃。d 走了幾公尺
const gait=(d,k=1)=>{const s=d/.62;F.step=s;F.amp=1;F.y=.5+k*.013*Math.sin(s*2*P);F.roll=k*.006*Math.sin(s*P);return s};
const base=()=>{Object.assign(S,{mark:0,umbrella:0,card:0,flip:0,mir:0,lit:0,shop:1,vend:1,lamps:1,exit:{x:0,a:0},sha:0,fog:.10,food:null,foods:[],glow:0,wipe:0});for(const k in S.o)S.o[k]=0;Object.assign(S.him,{on:false,under:false,a:0});Object.assign(W.st,{t:300,grain:0,vig:.30,exposure:1.45,black:0,cold:0,bloom:.07});Object.assign(X,{rain:1,street:1.45,glow:1,haze:1});X.door(0);if(window.things)things.lit=0;Object.assign(F,{x:0,y:.5,z:-4.9,yaw:0,pitch:0,roll:0,fov:62,fd:4,ap:.10,side:0,lift:0,self:false,step:0,amp:0,hand:1,seed:0})};
Object.assign(window,{key,sm,mix,io,out,inn,gait,base,PI:P,ON:1});if(window.S&&S.hall&&!S.hall.film){const u0=S.hall.uniforms;S.hall.film=1;S.hall.uniforms=(X)=>({...u0(X),uOn:window.ON})}
window.SHOTS={
 // 往巷子裡走，22 號在左邊
 alley:{dur:4,at(t){const d=t*1.05;gait(d);F.x=8.6-d;F.z=-4.75;F.yaw=key(t,[[0,1.60],[4,1.50]]);F.pitch=-.045;F.fov=66;F.fd=6;F.ap=.06}},
 // 走過 22 號：頭轉過去看門
 pass:{dur:3,at(t){const d=t*1.35;gait(d);F.x=2.7-d;F.z=-4.4;F.yaw=key(t,[[0,1.35],[1.0,1.05],[2.1,.10],[3,-.05]]);F.pitch=key(t,[[0,-.04],[3,.02]]);F.fov=66;F.fd=key(t,[[0,5],[2,2.6]]);F.ap=.08}},
 // 前面有人
 him:{dur:4,roll:2,pre(){Object.assign(S.him,{on:true,a:1,x:-3.2,z:-4.9,yaw:P/2})},at(t){const d=t*.95;gait(d,.8);F.x=5-d;S.him.x=-2.4-d;S.him.z=-4.95+.1*Math.sin(t);F.z=-4.8;F.yaw=P/2;F.pitch=-.02;F.fov=44;F.fd=key(t,[[0,3],[1.6,7.4]]);F.ap=.10}},
 // 雨停了，地上是鏡子，世界慢慢倒過來
 mirror:{dur:4,pre(){Object.assign(S,{mir:1,flip:1});X.rain=0;W.st.exposure=1.9;W.st.rain=0},at(t){F.x=6-t*.5;F.z=-4.7;F.yaw=1.50;F.pitch=-.10;F.fov=70;F.roll=key(t,[[0,0],[4,P]]);F.fd=6;F.ap=.03}},
 up:{dur:2.5,pre(){S.umbrella=1},at(t){F.x=3.6;F.z=-5.0;F.yaw=P/2;F.pitch=key(t,[[0,.95],[2.5,1.12]]);F.fov=70;F.fd=.6;F.ap=.05}},
 door:{dur:4,pre(){S.umbrella=0},at(t){X.door(key(t,[[0,0],[.6,0],[3.6,78]]));F.x=.10;F.y=.52;F.z=key(t,[[0,-3.6],[4,-2.9]]);F.yaw=0;F.pitch=0;F.fov=60;F.fd=key(t,[[0,1.7],[3,2.6]]);F.ap=.06}},
 turn:{dur:2,pre(){S.exit={x:-6,a:1};S.sha=0;S.mark=0;X.rain=.4},at(t){F.x=4;F.z=-4.9;F.yaw=key(t,[[0,-P/2],[.5,-P/2],[1.1,P/2]]);F.pitch=-.03;F.fov=66;F.fd=6;F.ap=.05}},

 // 米行、貓、水窪、傘
 cat:{dur:2,pre(){S.gaze=[2,-.2,-4]},at(t){if(t>.5)S.gaze=null;F.x=-.44;F.y=-.66;F.z=-2.78+t*.05;F.yaw=.06;F.pitch=.0;F.fov=36;F.fd=.62;F.ap=.12;S.hand={p:[-.62,-.45,-2.75],a:.05}}},
 card:{dur:2.5,pre(){S.card=0;S.paintCard?.(22,{name:'愚者'})},at(t){S.card=key(t,[[.2,0],[1.4,1]]);F.x=2.05;F.y=.42;F.z=-4.05-key(t,[[0,1.10],[2.5,.86]]);F.yaw=0;F.pitch=-1.02;F.fov=58;F.fd=1.7;F.ap=.05},ev(t){if(t===0||Math.abs(t-1)<.01)S.splash(2.1,-4.0,1)}},
 wipe:{dur:2,at(t){thing('window',t,{o:0,push:.12});S.wipe=key(t,[[.15,0],[1.25,1]])}},
 mail:{dur:1.6,at(t){thing('mail',t,{push:.10});S.o.mail=key(t,[[.25,0],[.8,1]],out)}},
 shutter:{dur:1.8,at(t){thing('shutter',t,{push:.25});S.o.shutter=key(t,[[.15,0],[1.3,1]])}},
 crate:{dur:1.6,pre(){S.lit=1},at(t){thing('crate',t,{push:.12});S.o.crate=key(t,[[.2,0],[.9,1]])}},
 parcel:{dur:1.6,at(t){thing('parcel',t,{push:.12});S.o.parcel=key(t,[[.2,0],[.9,1]])}},
 meter:{dur:1.6,at(t){thing('meter',t,{push:.1});S.o.meter=key(t,[[.2,0],[.8,1]],out)}},
 lost:{dur:1.8,at(t){thing('lost',t,{push:.12});S.o.lost=key(t,[[.5,0],[1.3,1]])}},
 plate:{dur:1.6,at(t){thing('plate',t,{push:.05,hand:.10});S.plate=key(t,[[.3,0],[1.1,180]])}},
 vend:{dur:2,at(t){S.vend=t<.25?0:t<.33?.9:t<.5?.1:t<.56?1:t<.62?.3:1;thing('vend',t,{push:.35,hand:0})}},
 phone:{dur:2.4,at(t){thing('phone',t,{gap:1,push:.15,hand:.03});S.o.phone=key(t,[[1.2,0],[1.7,1]],out)}},
 booth:{dur:3,at(t){const c=S.blanks[0].c+PHONE_X();F.x=c+.75;F.z=-4.05-t*.25;F.yaw=PI-.20;F.pitch=0;F.fov=56;F.fd=3.6;F.ap=.07}},
 // 二十二樣食材，在雨裡浮起來
 storm:{dur:4,async pre(){W.st.exposure=1.5;await foods([1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22],(i)=>{const a=i*2.39996,r=.35+.95*Math.sqrt((i+.5)/22);return {c:[Math.cos(a)*r*.75,0,Math.sin(a)*r*1.15],sp:.6+.5*((i*37%11)/11),ph:i*1.7,ax:v3.norm([Math.sin(i*3.1),1,Math.cos(i*1.7)])}});S.hand={p:[0,.6,-4.6],a:.30}},at(t){S.foods.forEach((f,i)=>{const u=out(Math.max(0,(t-.05*i%.9)/2.6));f.p=[.05+f.c[0],-1.02+1.05*u+.50*Math.sin(f.ph)*u+.03*Math.sin(t*1.3+f.ph),-4.35+f.c[2]*.6];f.q=quat.axis(f.ax,f.ph*57+t*38*f.sp);f.s=1.15*out(Math.min(1,u*3))});F.x=.05;F.y=key(t,[[0,.05],[4,.38]]);F.z=key(t,[[0,-6.7],[4,-5.9]]);F.yaw=0;F.pitch=-.03;F.fov=54;F.fd=1.9;F.ap=.12}},
 // 一樣一樣閃過去
 one:{dur:2,async pre(){await foods([...Array(22)].map((_,i)=>i+1));S.hand={p:[.35,.95,-3.4],a:.30}},at(t){const n=Math.min(21,Math.floor(t*24/2));S.foods.forEach((f,i)=>{const z=SIZE_[f.n];f.s=i===n?1.9*(.085/z[1]):0;f.q=quat.mul(quat.euler(-16,0,0),quat.euler(0,20+t*140+i*50,0));f.p=v3.add([.05,.50,-3.35],quat.rot(f.q,[0,-z[0]*f.s,0]))});F.x=.05;F.y=.5;F.z=-4.05;F.yaw=0;F.pitch=0;F.fov=46;F.fd=.70;F.ap=.16}},

 /* ---- 第一夜（index.html）：廚房裡面，看著門 ---- */
 man:{page:'index.html',dur:3,pre(){kit1();W.st.lamp=.12;W.st.exposure=1.5},at(t){Object.assign(W.st.man,{a:key(t,[[0,.25],[1.8,.97]]),dist:key(t,[[0,.95],[2.0,.10]]),x:0,y:0,s:1,follow:0});look([.05,.52,key(t,[[0,-.10],[3,-.42]])],[.06,.50,-1.8]);F.fov=48;F.fd=1.6;F.ap=.12}},
 bulb:{page:'index.html',dur:2,pre(){kit1()},at(t){W.st.lamp=t<.35?0:t<.42?.7:t<.55?.05:t<.60?.9:t<.70?.25:1;look([.10,.40,.86-t*.05],[.07,.47,-.05]);F.fov=50;F.fd=.92;F.ap=.12}},
 flame:{page:'index.html',dur:1.6,pre(){kit1();W.st.lamp=.35;W.st.exposure=1.5},at(t){W.st.flame=t<.3?0:t<.38?1.5:key(t,[[.38,1.5],[.9,.85]]);look([.40,.17,.52-t*.03],[.545,.075,.05]);F.fov=40;F.fd=.48;F.ap=.10}},
 pot:{page:'index.html',dur:2.4,pre(){kit1();W.st.lamp=1;W.st.flame=.8;Object.assign(W.st.soup,{boil:.8,mix:1,oil:.4});W.st.steam.pot=1.2},at(t){look([.70-t*.02,.42-t*.02,.50-t*.03],[.52,.11,.0]);F.fov=46;F.fd=.58;F.ap=.12}},
 clock:{page:'index.html',dur:2,pre(){kit1();W.st.lamp=.5;W.st.exposure=2.1},at(t){look([.80,.90,-.95-t*.04],[.92,.92,-1.745]);F.fov=40;F.fd=.80;F.ap=.10}},
 /* ---- 第二夜（second.html）：門外、門裡 ---- */
 open:{page:'second.html',dur:5,pre(){kit2(true)},at(t){X.door(key(t,[[0,0],[.3,0],[2.9,100]]));look([key(t,[[0,.04],[5,.10]]),.55,key(t,[[0,-3.55],[1.2,-3.5],[5,-1.95]])],[key(t,[[0,.06],[5,.30]]),key(t,[[0,.42],[5,.24]]),-.6]);F.fov=60;F.fd=key(t,[[0,1.7],[2.2,2.9],[5,1.6]]);F.ap=.07}},
 cook:{page:'second.html',dur:4,pre(){kit2(false)},at(t){cook.stir=t<1.6?1:0;cook.listen=t<2.0?0:1;look([key(t,[[0,-.10],[4,-.02]]),.50,key(t,[[0,-1.36],[4,-1.10]])],[.42,.30,-.30]);F.fov=52;F.fd=.95;F.ap=.12}},
 ladle:{page:'second.html',dur:2.4,pre(){kit2(false);Object.assign(W.st.soup,{boil:.6});W.st.steam.pot=1.1},at(t){look([.16,.40,-.42+t*.03],[.53,.09,.02]);F.fov=46;F.fd=.62;F.ap=.12}},

 /* ======== 正式的鏡頭：dur 用格數算（24 格一秒） ======== */
 a1:{dur:70/24,n:3,pre(){S.lamps=0;W.st.exposure=1.7},at(t){const f=t*24;ON=S.lamps=f<10?0:f<12?.8:f<16?.04:f<18?1:f<21?.22:1;S.vend=f<15?0:f<18?.7:f<22?.1:1;S.shop=f<18?.1:f<21?.6:1;X.street=1.45*(.45+.55*S.lamps);const s0=f<25?0:f<40?.75*((f-25)/15)**2:.75+(f-40)/10,d=.62*s0;gait(d,sm(25,38,f));F.x=10.6-d-t*.05;F.z=-4.75;F.yaw=key(t,[[0,1.60],[70/24,1.53]]);F.pitch=key(t,[[0,.05],[70/24,-.02]]);F.fov=64;F.fd=8;F.ap=.05}},
 a2:{dur:30/24,n:(i)=>i<20?9:4,pre(){W.st.exposure=1.6},at(t){p22(t/(31/24))}},
 a2b:{dur:12/24,n:3,shut:.15,pre(){W.st.exposure=1.9},at(t){thing('plate',.2+t,{push:.04,hand:.018});F.fov=25-t*2;F.ap=.03}},
 a3:{dur:30/24,n:4,pre(){W.st.exposure=1.7},at(t){const f=t*24,k=Math.min(2,Math.floor(f/10+1e-6)),u=f-k*10,s0=.25+u/10,d=.62*s0*1.25+k*3.4;gait(s0*.62,1.3);F.x=-8.6-d;F.z=[-4.6,-4.9,-4.7][k];F.yaw=[1.52,1.60,1.55][k];F.pitch=-.03;F.fov=66;F.fd=6;F.ap=.05}},
 a4:{dur:30/24,n:(i)=>i<12?9:3,pre(){W.st.exposure=1.6;S.gaze=[.4,.3,-4]},at(t){const f=t*24;S.lamps=f<14?1:f<16?.2:f<18?1:f<19?.4:1;p22(.35+.65*t/(30/24))}},
 a5:{dur:7/24,n:14,shut:.8,pre(){W.st.exposure=1.8},at(t){F.x=7-t*36;F.z=-4.5;F.y=.5+.02*Math.sin(t*40);F.yaw=1.45;F.roll=.03*Math.sin(t*30);F.fov=80;F.fd=6;F.ap=.03}},
 a6:{dur:8/24,n:2,pre(){W.st.exposure=2.0;W.st.lamp=0},at(t){p22(.86+.14*t/(8/24))}},
 a7:{dur:5/24,n:16,shut:.9,pre(){W.st.exposure=1.8},at(t){F.x=4-t*52;F.z=-4.9;F.yaw=1.62;F.roll=-.05*Math.sin(t*30);F.fov=86;F.fd=6;F.ap=.03}},
 a8:{dur:10/24,n:7,pre(){W.st.exposure=1.6;Object.assign(S.him,{on:true,a:1,x:.27,z:-2.72,yaw:0})},at(t){p22(.90+.10*t/(10/24))}},
 a9:{dur:50/24,n:(i)=>i<10||i>44?4:9,pre(){Object.assign(S,{mir:1,flip:1});X.rain=0;W.st.exposure=2.1},at(t){const u=t/(50/24);F.x=6.2-t*.7;F.z=-4.75;F.yaw=1.52;F.pitch=-.07;F.fov=72;F.roll=key(u,[[0,0],[.14,0],[1,PI]]);F.fd=7;F.ap=.02;F.hand=.6}},
 a10:{dur:50/24,n:6,roll:2,pre(){W.st.exposure=1.75;Object.assign(S.him,{on:true,a:1,z:-4.9,yaw:PI/2})},at(t){const f=t*24,d=t*1.0;gait(d,.8);F.x=6-d;const off=f>=39;ON=S.lamps=f<36?1:f<38?.25:f<39?.9:f<43?.02:f<44?.7:f<45?.1:1;X.street=1.45*(.35+.65*S.lamps);S.him.a=off?0:1;S.him.x=.6-d;F.z=-4.8;F.yaw=PI/2;F.pitch=-.015;F.fov=44;F.fd=key(t,[[0,2.4],[.7,5.4]]);F.ap=.11}},
 a11:{dur:40/24,n:(i)=>i>6&&i<17?20:i>4&&i<20?6:2,async pre(){W.st.exposure=1.75;S.lit=0;await foods([22]);S.food=S.foods[0];S.foods=[]},at(t){const f=t*24,p=things.L.plate.p,z=SIZE_[22];thing('plate',.3+t,{push:.03,hand:.035});const e=[F.x,F.y,F.z];F.fov=40;F.pitch-=.115;S.plate=180*(f<6?0:f<17?1.045*io((f-6)/11):mix(1.045,1,sm(17,21,f)));const u=out((f-15)/14),b=[mix(p[0],e[0],.38),mix(p[1]-.105,e[1],.38)+.004*Math.sin(t*5),mix(p[2],e[2],.38)],a=[p[0],p[1]-.085,p[2]-.03],k=.62*out((f-14)/9);S.food.s=f<14?.001:Math.max(.001,k);S.food.q=quat.mul(quat.euler(-24,0,0),quat.euler(0,-30+f*2.6,0));S.food.p=v3.add(v3.mix(a,b,u),quat.rot(S.food.q,[0,-z[0]*S.food.s,0]));S.glow=.70*sm(14,24,f);F.fd=v3.len(v3.sub(p,e))*mix(1,.80,u);F.ap=.03}},
 a10b:{dur:20/24,n:3,pre(){S.umbrella=1;W.st.exposure=1.6},at(t){F.x=3.6-t*.30;F.z=-5.0;F.yaw=PI/2;F.pitch=key(t,[[0,1.12],[20/24,1.25]]);F.roll=.52+.02*Math.sin(t*2);F.fov=70;F.fd=.6;F.ap=.05}},
 a12a:{dur:24/24,n:3,shut:.15,pre(){W.st.exposure=1.6},at(t){thing('phone',.4+t,{gap:1,push:.30,hand:.03});S.o.phone=.05*Math.abs(Math.sin(t*70))}},
 a12b:{dur:10/24,n:3,shut:.2,pre(){W.st.exposure=1.6},at(t){const f=t*24;S.vend=f<2?0:f<3?.9:f<4?.1:1;thing('vend',.6+t,{push:.55,hand:0})}},
 a12v:{dur:10/24,n:(i)=>i<4?9:4,async pre(){W.st.exposure=1.9;S.o.vend=1;const {T}=await import('/kitchen/js/lane/story.js'),parts=await S.can(0,false,T.things.vend.cans[0]);S.food=null;S.foods=[{parts,p:[0,0,0],q:quat.id(),s:1}]},at(t){const f=t*24,o=S.foods[0],c=[1.78,-.735+.030*out(f/6),-6.34];S.hand={p:[2.26,-.02,-5.55],a:.34};o.q=quat.mul(quat.euler(13,0,0),quat.euler(0,-20+23*out(f/5),0));o.p=v3.sub(c,quat.rot(o.q,[0,.131,0]));F.x=1.78;F.y=-.62;F.z=-5.76-t*.10;F.yaw=PI;F.pitch=-.10;F.fov=40;F.fd=.60;F.ap=.09}},
 a12c:{dur:10/24,n:3,shut:.3,pre(){W.st.exposure=1.9;S.gaze=[2,-.2,-4]},at(t){S.gaze=t<.06?[2,-.2,-4]:null;F.x=-.39;F.y=-.655;F.z=-2.72+t*.10;F.yaw=.0;F.pitch=.0;F.fov=34;F.fd=.56;F.ap=.12;S.hand={p:[-.62,-.42,-2.72],a:.06}}},
 a12d:{dur:10/24,n:2,pre(){W.st.exposure=1.6;S.card=.2;S.paintCard?.(22,{name:'愚者'});S.splash(2.1,-4.0,1)},at(t){S.card=.25+.75*sm(0,.2,t);F.x=2.05;F.y=.02-t*.2;F.z=-4.05-.62;F.yaw=0;F.pitch=-1.04;F.fov=54;F.fd=1.22;F.ap=.05}},
 a12g:{dur:10/24,n:3,shut:.12,pre(){W.st.exposure=2.0},at(t){thing('lost',.2+t,{push:.30,hand:.045});F.fov=35-6*t;F.pitch+=.052;S.o.lost=.10+.35*sm(.05,.42,t)}},
 a12h:{dur:10/24,n:3,shut:.15,pre(){W.st.exposure=1.7},at(t){thing('parcel',.3+t,{push:.25,hand:.05});F.fov=25;F.pitch-=.092;F.yaw+=.024;S.o.parcel=0}},
 a12i:{dur:10/24,n:4,shut:.25,pre(){W.st.exposure=1.7},at(t){thing('mail',.2+t,{push:.25,hand:.045});F.fov=38;S.o.mail=key(t,[[.02,0],[.24,1]],out)}},
 a12e:{page:'index.html',dur:10/24,n:2,pre(){kit1();W.st.lamp=.30;W.st.exposure=1.7},at(t){const f=t*24;W.st.flame=f<2?0:f<4?1.7:1.1;look([.40,.17,.50-t*.08],[.545,.075,.05]);F.fov=40;F.fd=.48;F.ap=.10}},
 a12f:{page:'index.html',dur:10/24,n:2,pre(){kit1();W.st.lamp=1;W.st.man.a=0;W.st.flame=.9;Object.assign(W.st.soup,{boil:1,mix:1,oil:.4});W.st.steam.pot=1.6;W.st.exposure=1.35},at(t){look([.70-t*.06,.40-t*.05,.46-t*.08],[.52,.13,.0]);F.fov=46;F.fd=.54;F.ap=.12}},
 a13:{dur:40/24,n:2,async pre(){W.st.exposure=1.45;await foods([...Array(22)].map((_,i)=>i+1));S.hand={p:[.35,.95,-3.4],a:.34}},at(t){const f=Math.floor(t*24+1e-6),L=[3,3,3,2,2,2,2,2,2,2,2,2,2,2,2,1,1,1,1,1,1,1];let n=0,c=0;while(n<21&&f>=c+L[n])c+=L[n++];S.foods.forEach((o,i)=>{const z=SIZE_[o.n];o.s=i===n?1.9*(.085/z[1])*(1+.06*Math.min(1,t)):0;o.q=quat.mul(quat.euler(-16,0,0),quat.euler(0,20+t*150+i*50,0));o.p=v3.add([.05,.50,-3.35],quat.rot(o.q,[0,-z[0]*o.s,0]))});F.x=.05;F.y=.5;F.z=-4.05+t*.06;F.yaw=0;F.pitch=0;F.fov=46;F.fd=.70;F.ap=.16}},
 a14:{dur:30/24,n:(i)=>i<12?2:i<22?14:3,shut:.6,pre(){Object.assign(S,{exit:{x:-7,a:1},sha:1});X.rain=.35;W.st.exposure=1.7},at(t){const f=t*24;F.x=3.2;F.z=-4.9;F.yaw=key(f,[[0,-PI/2],[8,-PI/2],[12,-PI/2-.07],[21,PI/2+.03],[25,PI/2]]);F.pitch=key(f,[[0,-.20],[12,-.20],[21,-.02]]);F.fov=key(f,[[0,62],[12,60],[21,72]]);F.fd=6;F.ap=.04;W.st.exposure=1.7+Math.max(0,f-20)*1.5}},
 a16:{page:'index.html',dur:50/24,n:2,pre(){kit1();W.st.lamp=.06;W.st.exposure=1.75},at(t){const f=t*24,k=[22,30,38].reduce((s,c)=>s+(f>=c&&f<c+4?Math.sin((f-c)*2.6)*Math.exp(-(f-c)*.9):0),0);Object.assign(W.st.man,{a:key(f,[[0,.15],[20,.97]]),dist:key(f,[[0,1.0],[20,.10]]),x:0,y:0,s:1,follow:0});W.nodes.door.q=quat.euler(0,.35*k,0);look([.05,.52,key(f,[[0,-.05],[50,-.45]],x=>x)],[.06,.50,-1.8]);F.y+=k*.0012;F.fov=48;F.fd=1.6;F.ap=.12}},
 a17:{page:'second.html',dur:80/24,n:(i)=>i>5&&i<47?10:4,pre(){kit2(true);W.st.exposure=1.55},at(t){const f=t*24,g=x=>x*x*(3-2*x),go=(a,b)=>a+(b-a)*(f<14?0:Math.pow(g(Math.min(1,(f-14)/82)),.92)/Math.pow(g(66/82),.92));X.turn=80*sm(0,5,f);X.door(key(f,[[0,0],[5,0],[46,101]],x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2.6)/2));cook.stir=f<58?1:0;cook.listen=f<62?0:1;look([go(.03,.17),go(.55,.58),go(-3.62,-1.27)],[go(.06,.455),go(.42,.275),go(-.6,.25)]);F.fov=go(58,55);F.fd=key(f,[[0,1.7],[30,3.7],[80,1.75]]);F.ap=.07}},
 a18:{dur:100/24,n:5,roll:2,pre(){W.st.exposure=1.25;Object.assign(S.him,{on:true,a:1,z:-3.1,yaw:-PI/2})},at(t){const u=Math.min(Math.max(t-2.8,0),.8),d=.66*(Math.min(t,2.8)+u-u*u/1.6);S.him.x=-2.0+d;F.x=.05;F.y=.42;F.z=-7.1+t*.05;F.yaw=0;F.pitch=.02;F.fov=50;F.fd=.55;F.ap=.055;F.hand=.5}},
};
// 走過來，注意到 22 號：u 0→1
window.p22=(u)=>{const e=out(u),y=io(Math.min(1,u/.72));gait(e*2.1,1-e);F.x=mix(2.5,.41,e);F.z=mix(-4.55,-3.95,e);F.yaw=mix(1.12,.01,y);F.pitch=mix(-.03,.045,e);F.fov=mix(60,50,e);F.fd=mix(5,2.05,y);F.ap=.07};
window.look=(e,p)=>{const g=v3.sub(p,e),l=v3.len(g);Object.assign(F,{x:e[0],y:e[1],z:e[2],yaw:Math.atan2(-g[0],g[2]),pitch:Math.asin(g[1]/l),roll:0})};
window.kit1=()=>{night.reset();Object.assign(W.st,{t:300,run:true,grain:0,vig:.30,exposure:1.25,black:0,bloom:.07});Object.assign(F,{hand:1,side:0,lift:0,seed:2});document.getElementById('ui')?.remove()};
window.kit2=(outdoor)=>{night.reset?.();Object.assign(W.st,{t:300,run:true,grain:0,vig:.30,exposure:1.30,black:0,bloom:.07});Object.assign(F,{hand:1,side:0,lift:0,seed:4});X.set(outdoor);if(!outdoor)W.openDoor(0)};
// 靠近一樣東西：位置照遊戲裡的，再慢慢推進去
window.thing=(id,t,{push=.1,hand=.10,gap=0}={})=>{const q=things.L[id],o=gap?S.blanks[0].c:0,p=[q.p[0]+o,q.p[1],q.p[2]],f=46*Math.PI/180,k=Math.tan(f/2),d=Math.min(4.6,Math.max(.42,q.r/(k*Math.min(.62,W.aspect*.9))))-push*t,e=v3.mad(p,v3.norm(q.d),d);e[1]=Math.max(-1.02+.24,e[1]);const g=v3.sub(p,e),l=v3.len(g);Object.assign(F,{x:e[0],y:e[1],z:e[2],yaw:Math.atan2(-g[0],g[2]),pitch:Math.asin(g[1]/l),fov:46,fd:l,ap:.085,hand:1.4});const m=v3.mix(p,e,.55);S.hand={p:v3.add(m,[(p[2]>e[2]?-1:1)*.14,.18,0]),a:hand}};
window.PHONE_X=()=>things.L.phone.p[0];
// 食材：放在巷子裡
window.foods=async(list,f)=>{const {tidy}=await import('/kitchen/js/lane/things.js'),o=await Promise.all(list.map(n=>W.load('f'+n).then(p=>tidy(n,p))));S.foods=o.map((parts,i)=>({parts,n:list[i],p:[0,-9,0],q:quat.id(),s:1,...f?.(i,list[i])}));return S.foods};
})();
