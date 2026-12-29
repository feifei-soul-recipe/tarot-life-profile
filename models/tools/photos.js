// 印在紙上的照片，都是在巷子裡拍的：node photos.js 輸出資料夾 [him cat rain food]。先在專案根目錄開小伺服器（PORT 預設 8000）
// him 尋人啟事上撐傘的背影、cat 貓的啟事、rain 報紙的頭版、food 手冊裡的插圖（有食材、沒有食材各一張，印的時候用兩張的差別把食材剪下來）
const { chromium } = require('playwright'), fs = require('fs'), [,, out = 'photos', ...only] = process.argv; fs.mkdirSync(out, { recursive: true });
const FOOD = async () => {
 const {quat,m4,decodeModel}=await import('./js/gl.js');const F={},N=[6,12,10,11,20,19];for(const n of N){const parts=await W.load('f'+n);const j=await(await fetch(`assets/m/f${n}.json`)).json();let lo=[9,9,9],hi=[-9,-9,-9];const d=await decodeModel(j);d.forEach((q,i)=>{const nb=j.g[i].base??q.I.length;parts[i].nb=nb;for(let t=0;t<nb;t++)for(let k=0;k<3;k++){const v=q.P[q.I[t]*3+k];lo[k]=Math.min(lo[k],v);hi[k]=Math.max(hi[k],v)}});F[n]={parts,lo,hi}}
 const FO=N.map((n,i)=>{const f=F[n],c=f.lo.map((v,k)=>(v+f.hi[k])/2),r=Math.hypot(...f.lo.map((v,k)=>f.hi[k]-v))/2,s=.115/r,x=.30-(i%3)*.30,y=.27-Math.floor(i/3)*.30,q=quat.euler(-38,24,0),o=quat.rot(q,c.map(v=>v*s));return {parts:f.parts.filter(q=>q.g.kind!=='glass'),p:[x-o[0],y-o[1],-4.2-o[2]],q,s}});S.foods=FO;
 Object.assign(aim,{x:0,z:-5.0,y:0.12,yaw:0,pitch:0});Object.assign(me,aim);const ho=S.hall.uniforms;S.hall.uniforms=(...a)=>{const u=ho(...a);u.uLb=new Float32Array(28).fill(0);u.uLb.set([0,-9,0,0, 0,-9,0,0, .5,.9,-5.3,0, -.6,.6,-5.2,0]);u.uLbC=new Float32Array(21).fill(0);u.uLbC.set([1.9,1.7,1.5,1.0,1.1,1.25],6);return u};
 for(let i=0;i<30;i++)W.update(.05);W.st.grain=0;W.cam.fov=42;W.render();
};
const SHOT = {
  him: [960, 720, { x: 1.6, z: -4.6, yaw: 90, pitch: 0 }, () => { Object.assign(S.him, { on: true, a: 1, x: -1.3, z: -4.95, yaw: Math.PI / 2 + 0.2 }); W.st.exposure = 2.2; S.fog = 0.05; }],
  cat: [900, 760, { x: -0.50, y: -0.60, z: -2.62, yaw: -8.02, pitch: -6.88, fov: 26 }, () => { W.st.exposure = 1.9; }, () => { S.hand.p = [-0.45, -0.50, -2.64]; S.hand.a = 1.6; }],
  rain: [960, 720, { x: 4.2, z: -4.9, yaw: 90, pitch: -3 }, () => { W.st.exposure = 2.0; }],
  food: [1080, 720, { x: 0, y: 0.12, z: -5.0, yaw: 0, pitch: 0, fov: 42 }, FOOD],
};
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const n of only.length ? only : Object.keys(SHOT)) {
    const [w, h, c, js, last = () => {}] = SHOT[n], p = await b.newPage({ viewport: { width: 320, height: 240 } }); p.on('pageerror', (e) => console.log('錯誤', e.message));
    await p.goto(`http://localhost:${process.env.PORT || 8000}/kitchen/lane.html?dev`); await p.waitForFunction(() => window.W && (!window.S || !S.more || S.full), null, { timeout: 90000, polling: 200 }); await p.setViewportSize({ width: w, height: h });      // 先用小畫面載入，快很多
    const r = await p.evaluate(async ([w, h, c, js, last, food]) => {
      const run = (f) => (0, eval)('(' + f + ')')(), shot = () => { W.render(); return document.getElementById('scene').toDataURL('image/png'); };
      W.stop(); document.getElementById('poster')?.remove(); document.body.classList.add('ready'); S.me.on = false; S.umbrella = 0; W.setSize(w, h); Object.assign(aim, { ...c, yaw: c.yaw / 57.2958, pitch: c.pitch / 57.2958 }); Object.assign(me, aim); await run(js); for (let i = 0; i < 40; i++) W.update(0.04);
      await run(last); if (c.fov) W.cam.fov = c.fov; W.render(); const a = shot(); if (!food) return [a]; S.foods = []; return [a, shot()];
    }, [w, h, c, js.toString(), last.toString(), n === 'food']);
    r.forEach((u, i) => fs.writeFileSync(`${out}/${n === 'food' ? ['food_on', 'food_off'][i] : n}.png`, Buffer.from(u.split(',')[1], 'base64'))); console.log(n, w, h); await p.close();
  }
  await b.close();
})().catch((e) => { console.log('錯誤', e.message.slice(0, 600)); process.exit(1); });
