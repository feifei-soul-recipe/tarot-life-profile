// 那個人每一步踩下去是影片的第幾格：score30.py、score15.py 的腳步聲照這個放。node steps.mjs
// 鏡頭直接讀 shots.page.js，走路直接讀網站的 gait.js，時間切得跟 rig.js 的 shoot() 一模一樣
import {createRequire} from 'module';import {execFileSync} from 'child_process';import {fileURLToPath} from 'url';import path from 'path';import {walker} from '../models/walk/gait.mjs';
const here=path.dirname(fileURLToPath(import.meta.url)),any=()=>new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>0:any(),set:()=>true,apply:()=>any()});
globalThis.window=globalThis;for(const k of ['W','X','ui','snd'])globalThis[k]=any();globalThis.F={};globalThis.S=new Proxy({him:{},me:{}},{get:(t,k)=>k in t?t[k]:any()});globalThis.body=any();createRequire(import.meta.url)('./shots.page.js');
const falls=(name)=>{const d=SHOTS[name],h=S.him={on:false,x:0,z:0,yaw:0},w=walker(),out=[],n=typeof d.n==='number'?d.n:1;d.pre?.();let last=-1e9;const go=(T,q)=>{d.at(T);w.move(T>last+1e-6&&T-last<.2?T-last:q,{x:h.x,z:h.z,yaw:h.yaw},T);last=T;for(const f of w.fell)out.push([T*24,f.k])};
 for(let i=d.roll*24;i>0;i--)go(-i/24,1/24);for(let i=0;i<Math.round(d.dur*24);i++)for(let k=0;k<n;k++)go(i/24+.5/24*k/n,.5/24/n);return out};
const cuts=JSON.parse(execFileSync(process.env.PY||'python3',['-c','import json,edl;print(json.dumps({f:[[t,s,a,n] for t,s,a,n in edl.starts(f)[0]] for f in (30,15)}))'],{cwd:here}));
for(const f of [30,15])for(const [t,s,a,n] of cuts[f])if(s&&SHOTS[s].roll){console.log(`${f} 秒版　${s}　從第 ${t} 格開始`);console.log('   '+falls(s).filter(x=>x[0]>=0).map(([k,p])=>`${(t-a+k).toFixed(1)}${k<a||k>=a+n?'（剪掉了）':''} 力 ${p.toFixed(2)}`).join('、'))}
