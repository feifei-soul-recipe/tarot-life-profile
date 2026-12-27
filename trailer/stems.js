// 用遊戲自己的聲音引擎，離線算成音檔（雨、電話、敲門、門、湯、鋼琴……）。輸出 48k 立體聲 float32
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('PE',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text())});await p.goto('http://localhost:8000/kitchen/assets/light.json');
 await p.evaluate(async()=>{const {createSound}=await import('/kitchen/js/sound.js');
  window.stem=async(sec,play,seed=7)=>{let s=seed>>>0;const R=Math.random;Math.random=()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
   const SR=48000,ctx=new OfflineAudioContext(2,Math.ceil(sec*SR),SR);let tk=null;const SI=window.setInterval,AC=window.AudioContext;window.setInterval=(f)=>{tk=f;return 0};window.AudioContext=function(){return ctx};Object.defineProperty(ctx,'state',{get:()=>'running'});
   const snd=createSound();snd.unlock();window.setInterval=SI;window.AudioContext=AC;const ev=[];const at=(t,f)=>ev.push([Math.max(0,t),f]);play(snd,at);
   for(let t=.09;t<sec;t+=.09)ev.push([t,()=>tk()]);const slots=new Map();for(const [t,f] of ev){const q=Math.round(t*SR/128)*128/SR;if(q>=sec)continue;(slots.get(q)||slots.set(q,[]).get(q)).push(f)}
   for(const [q,fs] of slots){if(q<=0)fs.forEach(f=>f());else ctx.suspend(q).then(()=>{fs.forEach(f=>f());ctx.resume()})}
   const o=await ctx.startRendering();Math.random=R;const L=o.getChannelData(0),Q=o.getChannelData(1),x=new Float32Array(L.length*2);for(let i=0;i<L.length;i++){x[2*i]=L[i];x[2*i+1]=Q[i]}const u=new Uint8Array(x.buffer);let r='';for(let i=0;i<u.length;i+=32768)r+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(r)}});
 const J={
  rain:[34,(s,at)=>{s.set('rain',1,.05)}],
  ring:[3.2,(s)=>{s.ring(1)}],
  click:[1.6,(s)=>{s.lampClick(true)}], click0:[1.2,(s)=>{s.lampClick(false)}], buzz:[1.0,(s)=>{s.buzz(.42,1)}],
  knock:[3,(s)=>{s.knock([0],1)}], knock2:[3,(s)=>{s.knock([0],.92)}], knock3:[3.4,(s)=>{s.knock([0],1.08)}],
  latch:[2.4,(s)=>{s.unlatch(1)}], creak:[4,(s)=>{s.creak(1.75,1)}],
  soup:[7,(s,at)=>{s.set('boil',.42,.05);s.set('flame',.7,.05);s.set('tone',.8,.05)}], stir:[4,(s,at)=>{for(let i=0;i<6;i++){at(i*.62,()=>s.set('stir',.95,.16));at(i*.62+.30,()=>s.set('stir',.12,.22))}at(3.6,()=>s.set('stir',0,.1))}],
  step1:[1,(s)=>s.step(1)], step2:[1,(s)=>s.step(.85),21], step3:[1,(s)=>s.step(1.1),33], step4:[1,(s)=>s.step(.9),45],
  flip:[1.6,(s,at)=>{s.ratchet(1);at(.40,()=>s.clink(.9))}], clink:[1.4,(s)=>s.clink(1)], paper:[1.2,(s)=>s.paper(1.2)], ignite:[1.6,(s,at)=>{s.spark(1);at(.07,()=>s.ignite(1))}], meow:[1.8,(s)=>s.meow(1)], drop:[1.6,(s)=>s.plop(.013)], unl:[2,(s)=>s.unlatch(.7)], lid:[1.4,(s)=>s.clink(.8),55], page:[1.2,(s)=>s.page(1)], stamp:[1.4,(s)=>s.stamp(1)],
  tock:[1,(s,at)=>{s.set('clock',1);at(.09,()=>s.tock())}], tick:[1,(s,at)=>{s.set('clock',1);at(.09,()=>{s.tock()});at(.45,()=>s.tock())}], key:[.5,(s)=>s.pick(1.6)], key2:[.5,(s)=>s.pick(1.3),91],
  heart:[8,(s)=>{s.set('heart',1)}],
 };
 fs.mkdirSync('stems',{recursive:true});for(const k in J){const [sec,f,seed]=J[k];const x=await p.evaluate(([sec,f,seed])=>stem(sec,eval('('+f+')'),seed||7),[sec,f.toString(),seed]);fs.writeFileSync('stems/'+k+'.f32',Buffer.from(x,'base64'))}
 // 鋼琴：每個音各一條，之後在混音裡排
 const N=[38,45,50,54,57,59,62,64,66,69,71,74,76,78,81,83,86,88,90,93,95,98,100,102,105,107,110];for(const n of N){const x=await p.evaluate((n)=>stem(5.5,(s)=>s.note(n,.62,0,4.6)),n);fs.writeFileSync('stems/p'+n+'.f32',Buffer.from(x,'base64'))}
 console.log(Object.keys(J).length+N.length,'條');await b.close()})();
