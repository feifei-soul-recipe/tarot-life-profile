/* 走得順不順：各種速度、起步、停下、原地轉身、繞圈、倒退、橫著走。node check.mjs
   腳滑：踩著地的腳移動了多少（應該是 0）；身體加速度：骨盆上下抖得多厲害（一般走路 3 以下，快走 6 以下，起步停下 10 以下）；關節最快：髖、膝、踝、腳尖每秒轉幾度 */
import { walker } from './gait.mjs';
const D = Math.PI / 180, dt = 1 / 60;
const go = (name, plan, sec, from = 0, limit = 6) => {
  const w = walker(), o = { x: 0, z: 0, yaw: 0 }, jump = [0, 0, 0, 0], p = []; let slip = 0, acc = 0, bad = false, steps = 0; w.stand(0, 0, 0);
  for (let t = 0; t < sec; t += dt) {
    plan(t, o, dt); w.move(dt, o, t); steps += w.fell.length; p.push({ y: w.hip, f: w.feet.map((f) => ({ on: f.on, x: f.x, z: f.z, a: [...f.a] })) }); if (p.length > 3) p.shift(); const [a, b, c] = p; if (!c || t <= from) continue; acc = Math.max(acc, Math.abs(c.y - 2 * b.y + a.y) / dt / dt);
    for (const i of [0, 1]) { const f = c.f[i], g = b.f[i]; for (const j of [0, 1, 2, 3]) { if (!Number.isFinite(f.a[j])) bad = true; jump[j] = Math.max(jump[j], Math.abs(f.a[j] - g.a[j]) / D / dt); } if (f.on && g.on) slip = Math.max(slip, Math.hypot(f.x - g.x, f.z - g.z)); }
  }
  const ok = !bad && slip < 1e-6 && acc < limit; if (!ok) process.exitCode = 1; console.log(ok ? 'ok  ' : 'BAD ', name.padEnd(8, '　'), `${String(steps).padStart(2)} 步　腳滑 ${(slip * 1000).toFixed(2)} 毫米　身體加速度 ${acc.toFixed(1)}　關節最快 ${jump.map((x) => x.toFixed(0)).join('/')}`, bad ? '有壞數字' : '');
};
const line = (v) => (t, o, dt) => { o.V = Math.min(v, (o.V || 0) + 1.3 * dt); o.z += o.V * dt; }, brake = (o, want) => { o.V = (o.V || 0) + Math.max(-1.6 * dt, Math.min(1.3 * dt, want - (o.V || 0))); o.z += o.V * dt; };
for (const v of [0.5, 0.9, 1.3, 1.6, 1.95]) go('直走 ' + v, line(v), 8, 3); for (const v of [0.6, 1.2, 1.6]) go('起步 ' + v, line(v), 3, 0, 10);
go('走走停停', (t, o) => brake(o, t < 3 ? 1.5 : t < 5.5 ? 0 : t < 8 ? 0.8 : 0), 11, 0, 10); go('原地轉身', (t, o) => { const g = t > 1 && t < 5 ? Math.PI / 2 : 0; o.w = (o.w || 0) + (10 * (g - o.yaw) - 6.4 * (o.w || 0)) * dt; o.yaw += o.w * dt; }, 9);
go('繞圈走', (t, o) => { o.yaw += 0.6 * dt; o.x -= Math.sin(o.yaw) * 1.2 * dt; o.z += Math.cos(o.yaw) * 1.2 * dt; }, 8, 1, 8); go('滑行 3.2', line(3.2), 8, 3, 400); go('倒退', (t, o) => { o.z -= Math.min(0.8, t) * dt; }, 6, 1, 30); go('橫著走', (t, o) => { o.x += Math.min(1.2, t) * dt; }, 6, 1, 90);
