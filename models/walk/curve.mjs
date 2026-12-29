// 把一圈的角度印出來，旁邊括號是真人的平均。node curve.mjs 速度
import { sim, tipY, KNEE, HIPS } from './tune.mjs';
const v = +process.argv[2] || 1.3, R = sim(v).map((r) => [r.f[0], r.y]).sort((a, b) => a[0].p - b[0].p), seen = new Set();
console.log(`速度 ${v}\n  %  髖(真人)   膝(真人)   踝 | 掌  踝高  腳尖離地  骨盆`);
for (const [f, y] of R) { const b = Math.round(f.p * 20); if (seen.has(b) || b > 20) continue; seen.add(b); console.log(String(Math.round(f.p * 100)).padStart(3), (-f.a[0]).toFixed(0).padStart(4), `(${HIPS[b]})`.padEnd(6), f.a[1].toFixed(0).padStart(4), `(${KNEE[b]})`.padEnd(5), f.a[2].toFixed(0).padStart(4), '|', (f.th * 57.3).toFixed(0).padStart(4), f.ay.toFixed(3), (tipY(f) * 1000).toFixed(0).padStart(4), (y * 1000).toFixed(0).padStart(5), f.on ? '踩著' : ''); }
