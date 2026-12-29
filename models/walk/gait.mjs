// 讀網站上真的在用的 gait.js（只把 world.js 的三個小函式換成自己的，才不用開瀏覽器）
import fs from 'fs';import path from 'path';import {fileURLToPath,pathToFileURL} from 'url';import os from 'os';
const here=path.dirname(fileURLToPath(import.meta.url)),src=here+'/../../kitchen/js/lane/gait.js',line="import { clamp, mix, smooth } from '../world.js';";
const s=fs.readFileSync(src,'utf8');if(!s.includes(line))throw new Error('gait.js 的開頭改過了，這裡也要改');const f=path.join(fs.mkdtempSync(path.join(os.tmpdir(),'gait-')),'gait.mjs');
fs.writeFileSync(f,s.replace(line,'const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};').replace('const GAIT = {','export const GAIT = {'));
const M=await import(pathToFileURL(f));export const {stepOf,GAIT,HIP,SIDE}=M;
// 左手提著一袋菜：手擺得小、開得多。LOAD=0 是空手
export const walker=(...a)=>Object.assign(M.walker(...a),{load:process.env.LOAD==='0'?0:1});
