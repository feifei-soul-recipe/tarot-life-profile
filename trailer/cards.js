// 字卡：瀏覽器畫透明的字，一格一張。node cards.js 哪些…（不寫就全部）
const {chromium}=require('playwright'),fs=require('fs');const want=process.argv.slice(2);
const C={ // lines 每一行、y 中心在畫面的幾成、size 字級、dur 幾格、out 最後幾格淡出、fast 淡入幾格
 t1:{lines:['凌晨兩點十七分。'],y:.44,size:66,dur:36,out:6},
 t1b:{lines:['凌晨兩點十七分。'],y:.178,size:70,dur:27,out:5,fast:4},
 t2:{lines:['你一直往前走。'],y:.44,size:66,dur:28,out:4},
 t3:{lines:['又是 22 號。'],y:.170,size:72,dur:24,out:0,fast:5},
 t4:{lines:['這條巷子，','走不出去。'],y:.485,size:88,dur:46,out:5},
 t5:{lines:['前面有人。'],y:.170,size:72,dur:28,out:0,fast:6},
 t6:{lines:['看到的，幾乎都能打開。'],y:.170,size:58,dur:58,out:4,fast:6},
 t7:{lines:['二十二樣材料，','哪幾樣是你的？'],y:.178,size:70,dur:52,out:0,fast:6},
 t8:{lines:['回頭看看。'],y:.44,size:78,dur:22,out:5,fast:3},
 t9:{lines:['燈亮著，','就可以敲門。'],y:.47,size:70,dur:31,out:6,fast:4},
};
const BRAND='靈魂配方',NAME='深夜靈魂廚房',Q='靈魂配方 深夜靈魂廚房';
(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:1080,height:1920},deviceScaleFactor:2}),p=await c.newPage();
 const all=[...new Set([...Object.values(C).flatMap(x=>x.lines.join('')),BRAND,NAME,Q].join(''))].join('');
 await p.setContent(`<!doctype html><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@500;600&text=${encodeURIComponent(all)}"><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400&text=${encodeURIComponent(all)}"><style>
 *{margin:0;box-sizing:border-box}html,body{background:transparent;width:1080px;height:1920px;overflow:hidden}
 .c{position:absolute;left:0;right:0;text-align:center;color:#f4ebdd;font:600 66px/1.62 "Noto Serif TC";white-space:pre;transform:translateY(-50%)}
 .c span,.big span{display:inline-block;will-change:auto}.c{text-shadow:0 0 34px rgba(6,7,10,.62),0 2px 10px rgba(6,7,10,.55)}
 #title{position:absolute;left:0;right:0;top:300px;text-align:center;color:#f4ebdd;text-shadow:0 0 44px rgba(6,7,10,.75),0 3px 14px rgba(6,7,10,.6)}
 .brand{display:flex;justify-content:center;align-items:center;gap:20px;font:500 44px/1 "Noto Serif TC";letter-spacing:.22em;text-indent:.1em}
 .brand svg{width:50px;height:50px;fill:none;stroke:#cdb079;stroke-width:2.6;stroke-linecap:round;overflow:visible}.ring{stroke-dasharray:100}
 .big{margin-top:44px;font:600 122px/1.25 "Noto Serif TC";white-space:pre}
 #pill{position:absolute;left:50%;top:1366px;width:760px;height:112px;margin-left:-380px;border-radius:56px;border:2px solid rgba(244,235,221,.62);background:rgba(12,11,13,.62);display:flex;align-items:center;padding:0 40px 0 44px;gap:28px;color:#f4ebdd;font:400 42px/1 "Noto Sans TC";letter-spacing:.05em;white-space:pre}
 #pill svg{width:42px;height:42px;flex:none;fill:none;stroke:#f4ebdd;stroke-width:3.4;stroke-linecap:round;opacity:.9}#pill i{display:inline-block;width:3px;height:50px;background:#f4ebdd;margin-left:7px;vertical-align:-11px}
 </style><div id=box></div>`);await p.evaluate(()=>Promise.all(['600 66px "Noto Serif TC"','500 66px "Noto Serif TC"','400 42px "Noto Sans TC"'].map(f=>document.fonts.load(f,'靈魂配方凌晨22')))).then(r=>console.log('字型',r.map(x=>x.length).join(',')));
 await p.evaluate(([C,B,N,Q])=>{window.C=C;const cl=(x)=>Math.min(1,Math.max(0,x)),sm=(x)=>{x=cl(x);return x*x*(3-2*x)},out=(x)=>1-Math.pow(1-cl(x),3),box=document.getElementById('box');
  const chars=(s,f,{fast=8,lag=.8,grow=0,n0=0,sp=.14,size=66})=>{const L=[...s],n=L.length;return L.map((ch,i)=>{const k=sm((f-(i+n0)*lag)/fast);return `<span style="opacity:${k.toFixed(4)};filter:blur(${((1-k)*size*.13).toFixed(2)}px);margin:0 ${((sp/2+grow)*size).toFixed(3)}px;${ch===' '?'width:.26em':''}">${ch===' '?'&nbsp;':ch}</span>`}).join('')};
  window.card=(id,f)=>{const o=C[id],g=.018*f/24,k=o.out?1-sm((f-(o.dur-1-o.out))/o.out):1;let n=0;box.innerHTML=`<div class=c style="top:${o.y*100}%;font-size:${o.size}px;opacity:${k};filter:blur(${((1-k)*5).toFixed(2)}px)">${o.lines.map(l=>{const h=chars(l,f,{fast:o.fast||8,grow:g,n0:n,size:o.size,lag:o.fast<7?.5:.8});n+=[...l].length;return `<b style="display:inline-block;width:.52em"></b>`+h}).join('<br>')}</div>`};
  // 片名：圈先畫出來，再出字；搜尋框一個字一個字打
  window.title=(f,{pill=20,rate=2,big=6}={})=>{const kb=sm(f/9),r=out((f-1)/16),n=Math.max(0,Math.min([...Q].length,Math.floor((f-pill-10)/rate)+1)),kp=sm((f-pill)/8),typed=[...Q].slice(0,n).join(''),blink=n<[...Q].length||Math.floor((f-pill)/9)%2===0;
   box.innerHTML=`<div id=title><div class=brand style="opacity:${kb.toFixed(3)}"><svg viewBox="0 0 48 48"><path class=ring pathLength=100 style="stroke-dashoffset:${(100-94*r).toFixed(2)}" d="M36.6 9.3C32.6 6 27.6 4.6 22.4 5.2 12.2 6.4 4.6 14.9 4.9 25.2 5.2 35.8 13.8 43.4 24.3 43.3 34.9 43.2 43 35 43.2 24.6c0-1.3-.1-2.5-.4-3.7"/></svg>${B}</div><div class=big>${chars(N,f-big,{fast:10,lag:1.1,grow:.012*f/24,sp:.10,size:122})}</div></div><div id=pill style="opacity:${kp.toFixed(3)};transform:translateY(${((1-kp)*14).toFixed(2)}px)"><svg viewBox="0 0 24 24"><circle cx=10 cy=10 r=7 /><path d="M15.4 15.4 21 21"/></svg><span>${typed}<i style="opacity:${blink?1:0}"></i></span></div>`}},[C,BRAND,NAME,Q]);
 const snap=async(dir,n,clip,draw)=>{fs.rmSync('cards/'+dir,{recursive:true,force:true});fs.mkdirSync('cards/'+dir,{recursive:true});for(let f=0;f<n;f++){await draw(f);await p.screenshot({path:`cards/${dir}/${String(f).padStart(4,'0')}.png`,omitBackground:true,clip})}fs.writeFileSync(`cards/${dir}/box.json`,JSON.stringify(clip))};
 for(const id in C)if(!want.length||want.includes(id)){const o=C[id],h=Math.ceil(o.size*1.62*o.lines.length+90),y=Math.round(o.y*1920-h/2);await snap(id,o.dur,{x:0,y,width:1080,height:h},f=>p.evaluate(([i,f])=>card(i,f),[id,f]))}
 if(!want.length||want.includes('title30'))await snap('title30',86,{x:0,y:250,width:1080,height:1260},f=>p.evaluate(f=>title(f,{pill:22,rate:2,big:6}),f));
 if(!want.length||want.includes('title15'))await snap('title15',48,{x:0,y:250,width:1080,height:1260},f=>p.evaluate(f=>title(f,{pill:8,rate:1,big:2}),f));
 await b.close()})();
