// 走路的姿勢存成檔，給 coat.py 檢查。node poses.mjs 姿勢.json
import fs from 'fs';import {walker} from './gait.mjs';const dt=1/60,P=[];
const grab=(w,o,name)=>P.push({name,o:[o.x,o.z,o.yaw],root:{...w.root},chest:{...w.chest},head:{...w.head},arm:[...w.arm],bag:w.bag.a,flare:w.flare(),feet:w.feet.map(f=>({h:[...f.h],yaw:f.yaw,roll:f.roll,a:[...f.a]}))});
for(const v of [.9,1.3,1.6,1.95]){const w=walker(),o={x:0,z:0,yaw:0};let V=0,n=0,last=-1;w.stand(0,0,0);for(let t=0;t<30&&n<12;t+=dt){V=Math.min(v,V+1.2*dt);o.z+=V*dt;w.move(dt,o,t);if(t>5){const k=Math.floor(w.ph*12);if(k!==last){last=k;n++;grab(w,o,`${v}m/s ${(w.ph%1).toFixed(2)}`)}}}}
// 起步、停下、原地轉身
{const w=walker(),o={x:0,z:0,yaw:0};let V=0,W=0;w.stand(0,0,0);for(let i=0,t=0;t<11;i++,t+=dt){const want=t<3?1.6:0;V+=Math.max(-1.7*dt,Math.min(1.2*dt,want-V));o.z+=V*dt;if(t>6){W+=(1.5708-o.yaw)*22*dt-9.4*W*dt;o.yaw+=W*dt}w.move(dt,o,t);if(t<2&&i%12===0)grab(w,o,'起步 '+t.toFixed(2));if(t>=3&&t<4.8&&i%12===0)grab(w,o,'停下 '+t.toFixed(2));if(t>=6&&t<8&&i%12===0)grab(w,o,'轉身 '+t.toFixed(2))}}
fs.writeFileSync(process.argv[2],JSON.stringify(P));console.log(P.length,'個姿勢');
