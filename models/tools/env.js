// 從巷子正中間往六個方向各拍一張（浮點數），給 env.py 拼成全景。node env.js 輸出資料夾
const lab=require('./lab.js'),fs=require('fs');const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
lab({w:256,h:256,page:'lane.html'},async k=>{
 await k.p.addScriptTag({path:__dirname+'/../../trailer/rig.js'});await k.ev(()=>window.RIG);await k.run(6);
 for(const sec of ['main','gap']){const r=await k.ev(async sec=>{
  const N=256,gl=W.G.gl,c=W.cam,g=sec==='gap'?S.blanks[0].c:0;X.rain=0;S.umbrella=0;S.him.on=false;S.me.on=false;Object.assign(F,{x:g,y:.35,z:-4.9,yaw:0,pitch:0,fov:90,self:false});W.update(.05);const t=W.G.target(N,N,{depth:true,half:true,samples:0});
  const D=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],res=[];const old=S.hall.mirror;let once=true;
  S.hall.mirror=(kit,common)=>{if(!once)return;once=false;const keep={...c},sh=S.shine;S.shine=0;const e=[g,.35,-4.9];
   for(const f of D){const up=Math.abs(f[1])>.5?[0,0,1]:[0,1,0],vw=m4.look(e,v3.add(e,f),up),vp=m4.mul(m4.persp(90,1,.05,60),vw);Object.assign(c,{eye:e,vp,right:[vw[0],vw[4],vw[8]],up:[vw[1],vw[5],vw[9]],back:[vw[2],vw[6],vw[10]],fwd:f,tn:1,side:0,lift:0});
    common(()=>({uVP:vp,uEye:e}));gl.bindFramebuffer(gl.FRAMEBUFFER,t.fb);gl.viewport(0,0,N,N);gl.clearColor(0,0,0,1);gl.clearDepth(1);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);kit.U.uSky&&0;S.hall.scene(kit);const a=new Float32Array(N*N*4);gl.readPixels(0,0,N,N,gl.RGBA,gl.FLOAT,a);res.push({x:[vw[0],vw[4],vw[8]],y:[vw[1],vw[5],vw[9]],f,a});}
   Object.assign(c,keep);S.shine=sh;common();};
  W.render();S.hall.mirror=old;return res.map(({x,y,f,a})=>{const b=new Uint8Array(a.buffer);let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode.apply(null,b.subarray(i,i+32768));return {x,y,f,b:btoa(s)}})},sec);
  fs.writeFileSync(out+'/'+sec+'.json',JSON.stringify(r));console.log(sec,r.length)}
});
