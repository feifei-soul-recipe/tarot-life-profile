// node film.js 鏡頭 寬 高 起格 止格 資料夾 [疊幾個瞬間] [每幾格一張]
const {chromium}=require('playwright'),fs=require('fs');const [,,name,w,h,from,to,dir,sub,every]=process.argv,Wd=+w,Hd=+h;
global.window={};require('./shots.page.js');const def=window.SHOTS[name];if(!def){console.log('沒有這個鏡頭',name);process.exit(1)}
(async()=>{const t0=Date.now(),b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const c=await b.newContext({viewport:{width:Wd>=1080?1080:540,height:Wd>=1080?1920:960}}),p=await c.newPage();
 p.on('pageerror',e=>console.log('PE',e.message,(e.stack||'').split('\n').slice(1,3).join('|')));p.on('console',m=>{if(m.type()==='error'&&!/404|fonts|ERR_/.test(m.text()))console.log('CON',m.text().slice(0,300))});
 await p.route('**/kitchen/js/main.js',async r=>{const f=await r.fetch();r.fulfill({response:f,body:(await f.text()).replace("snd.mute(!!silent.get());","Object.assign(window,{W,ui,snd,night});snd.mute(!!silent.get());")})});
 await p.clock.install();await p.goto('http://localhost:'+(process.env.FPORT||8000)+'/kitchen/'+(def.page||'lane.html')+'?dev');await p.waitForFunction(()=>window.W&&window.W.render,null,{timeout:240000,polling:200});await p.evaluate(()=>{W.resize=()=>{};W.plug.rest=true;W.setSize(135,240)});await p.waitForFunction(()=>!window.S||!S.more||S.full,null,{timeout:240000,polling:200});   // 還在載的時候畫小張就好，不然每一格都要等
 await p.evaluate(()=>window.room&&window.cook?Promise.all([cook.more(),room.more()]).then(()=>0):0);   // 第二夜：兩隻手和屋裡後面的東西是標題出來以後才載的，等它載完
 await new Promise(r=>setTimeout(r,1500));   // 剛載好的東西會在 0.7 秒裡慢慢浮出來，等它浮完再拍，不然第一格會透明
 await p.evaluate(([w,h])=>{W.stop();W.resize=()=>{};W.plug.rest=true;W.setSize(w,h);document.getElementById('poster')?.remove();return W.sharpen?.()},[Wd,Hd]);
 await p.addScriptTag({content:fs.readFileSync(__dirname+'/rig.js','utf8')});await p.evaluate(()=>window.RIG);await p.evaluate(async()=>{if(window.S)window.SIZE_=(await import('/kitchen/js/lane/things.js')).SIZE});await p.addScriptTag({content:fs.readFileSync(__dirname+'/shots.page.js','utf8')});
 fs.mkdirSync(dir,{recursive:true});const N=Math.round(def.dur*24),a=+from||0,z=Math.min(+to||N,N),ev=(every||'')[0]==='/'?Math.max(1,Math.ceil(N/+every.slice(1))):+every||1;
 await p.evaluate(async name=>{window.CUR=SHOTS[name];if(window.base&&window.S)base();await CUR.pre?.();if(window.S)for(const o of [S.him,S.me])if(o?.w&&!o.w.load)o.w.load=1;const R=CUR.roll||0,n=Math.max(24,R*24);for(let i=n;i>0;i--)skip(R?-i/24:0,t=>CUR.at(t));},name);
 for(let i=0;i<z;i++){const how=[i,+sub||(typeof def.n==='function'?def.n(i):def.n)||1,def.shut||.5];if(i<a||i%ev){await p.evaluate(([i,n,sh])=>{CUR.ev?.(i/24);skip(i/24,t=>CUR.at(t),{n,shut:sh})},how);continue}
  const s=await p.evaluate(([i,n,sh])=>{CUR.ev?.(i/24);return shoot(i/24,t=>CUR.at(t),{n,shut:sh})},how);fs.writeFileSync(`${dir}/${String(i).padStart(4,'0')}.jpg`,Buffer.from(s,'base64'))}
 console.log(name,a,z,((Date.now()-t0)/1000).toFixed(1)+'s');await b.close()})().catch(e=>{console.log('ERR',name,e.message.slice(0,500));process.exit(1)});
