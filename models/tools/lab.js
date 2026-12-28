// 攝影棚：開頁面、停掉它自己的時鐘，一格一格推。lab({w,h,url}, async k => …)
const {chromium}=require('playwright');const fs=require('fs');
module.exports=async({w=270,h=480,page='lane.html',store,before},play)=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const c=await b.newContext({viewport:{width:w<h?390:844,height:w<h?Math.round(390*h/w):Math.round(844*h/w)},hasTouch:true,isMobile:true}),p=await c.newPage();
 p.on('pageerror',e=>console.log('PE',e.message,(e.stack||'').split('\n').slice(1,3).join('|')));p.on('console',m=>{if(m.type()==='error'&&!/404|fonts|ERR_/.test(m.text())){console.log('CON',m.text().slice(0,700));if(/著色器錯誤|連結錯誤/.test(m.text()))process.exit(1)}});
 if(store)await p.addInitScript(s=>{for(const w of Object.keys(s))for(const k of Object.keys(s[w]))window[w].setItem(k,JSON.stringify(s[w][k]))},store);
 if(before)await before(p);
 await p.clock.install();await p.goto('http://localhost:8000/kitchen/'+page+(page.includes('?')?'&':'?')+'dev');await p.waitForFunction(()=>window.W&&window.W.render,null,{timeout:55000,polling:200});await p.waitForFunction(()=>!window.S||!S.more||S.full,null,{timeout:60000,polling:200});
 await p.evaluate(([w,h])=>{W.stop();W.resize=()=>{};W.plug.rest=true;W.setSize(w,h);document.getElementById('poster')?.remove();
  window.shot=(q=.86)=>{W.render();return document.getElementById('scene').toDataURL('image/jpeg',q).slice(23)};},[w,h]);
 const k={p,b,ev:(f,a)=>p.evaluate(f,a),run:s=>p.clock.runFor(Math.round(s*1000)),save:async(f,q)=>fs.writeFileSync(f,Buffer.from(await p.evaluate(q=>shot(q),q),'base64'))};
 try{await play(k)}catch(e){console.log('ERR',e.message.slice(0,600));process.exitCode=1}await b.close()};
