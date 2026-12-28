/* 調步態。對照的是真人走路的髖、膝、踝角度（教科書上常見的平均曲線，一圈取二十一個點，用手抄的，只當參考）。
   node tune.mjs            現在的步態有多接近，五種速度各印一行
   node tune.mjs tune 45 1  自己試四十五秒，把比較好的數字寫到 tune_1.json（最後一個數字是亂數的種子）
   滿意了，再把 tune_1.json 的數字抄回 kitchen/js/lane/gait.js 的 GAIT */
import { walker, GAIT, HIP } from './gait.mjs'; import fs from 'fs';
const D = Math.PI / 180, dt = 1 / 60;
export const KNEE = [5, 12, 17, 19, 17, 14, 10, 7, 6, 8, 13, 22, 35, 50, 59, 59, 50, 34, 16, 5, 5], HIPS = [24, 23, 21, 18, 14, 9, 5, 0, -4, -8, -11, -11, -7, 0, 8, 16, 22, 26, 26, 25, 24], ANKLE = [0, -5, -4, -1, 2, 4, 6, 8, 10, 9, 4, -6, -17, -16, -8, -2, 0, 1, 1, 0, 0];
const at = (A, p) => { const x = p * 20, i = Math.min(19, Math.floor(x)); return A[i] + (A[i + 1] - A[i]) * (x - i); };
/* 用固定的速度走幾秒，記下每一格 */
export const sim = (v, sec = 5.6, from = 3.4) => { const w = walker(), o = { x: 0, z: 0, yaw: 0 }, R = []; let V = 0; w.stand(0, 0, 0); for (let t = 0; t < sec; t += dt) { V = Math.min(v, V + 1.5 * dt); o.z += V * dt; w.move(dt, o); if (t > from) R.push({ y: w.hip - HIP, sink: w.sink, f: w.feet.map((f) => ({ on: f.on, p: f.p, a: f.a.map((x) => x / D), ay: f.ay, th: f.th, toe: f.a[3] })) }); } return R; };
/* 鞋底最低的地方離地多少 */
export const tipY = (f) => { const c = Math.cos(f.th), s = Math.sin(f.th), pt = (z, y) => f.ay + (y - 0.088) * c + (z + 0.012) * s, q = f.th - f.toe; return Math.min(pt(0.112, 0.055) + 0.064 * Math.sin(q) - 0.055 * Math.cos(q), pt(-0.07, 0), pt(0.1, 0)); };
/* 越小越好：關節的角度差多少、身體被迫低下去多少、腳在半空中有沒有擦到地、角度有沒有突然改變 */
export const cost = (show) => {
  let C = 0; const out = [];
  for (const [v, wt, kn] of [[0.5, 0.6, 0.78], [0.85, 0.8, 0.89], [1.2, 1.1, 0.98], [1.55, 1.2, 1.04], [1.9, 0.6, 1.08]]) {
    const R = sim(v), ac = [0, 0, 0]; let e = 0, n = 0, ov = 0, cl = 0, acs = 0, clr = 9, om = 0;
    for (let i = 2; i < R.length; i++) { om = Math.max(om, R[i].sink); ov += Math.max(0, R[i].sink - 0.002) * 2000; for (const s of [0, 1]) {
      const f = R[i].f[s], g = R[i - 1].f[s], h = R[i - 2].f[s], K = at(KNEE, f.p) * (f.p < 0.3 ? (kn - 0.8) * 1.6 + 0.62 : kn), H = at(HIPS, f.p) * (0.35 + 0.65 * kn), N = at(ANKLE, f.p) * (0.4 + 0.6 * kn);
      e += (f.p > 0.90 || f.p < 0.03 ? 4 : 1) * (f.a[1] - K) ** 2 + 1.4 * (-f.a[0] - H) ** 2 + 0.7 * (-f.a[2] - N) ** 2; n++;
      if (f.p > 0.66 && f.p < 0.94) { const y = tipY(f), want = f.p < 0.70 ? 0.004 : 0.014; clr = Math.min(clr, y); if (y < want) cl += (want - y) * 1000; }
      for (const j of [0, 1, 2]) { const a = Math.abs(f.a[j] - 2 * g.a[j] + h.a[j]) / dt / dt / 1000, lim = [4.5, 8, 9][j] * (v / 1.3 + 0.35); ac[j] = Math.max(ac[j], a); if (a > lim) acs += (a - lim) ** 1.5; }
    } }
    const c = e / n + ov * 15 / n + cl * 20 / n + acs * 88 / n; C += c * wt; out.push(`${v} 公尺/秒　角度差 ${Math.sqrt(e / n / 3.1).toFixed(1)}°　身體被迫低 ${(om * 1000).toFixed(1)} 毫米　腳尖最低離地 ${(clr * 1000).toFixed(0)} 毫米　角加速度 ${ac.map((x) => x.toFixed(1)).join('/')}　分數 ${c.toFixed(0)}`);
  }
  if (show) console.log(out.join('\n')); return C;
};
const LIM = { st: [0.60, 0.66], lead: [0.36, 0.56], hs: [12, 25], rise: [0.36, 0.66], off: [40, 70], bow: [0.6, 2.2], drop: [0.006, 0.050], drop1: [-0.01, 0.022], wave: [0.002, 0.028], wp: [0.20, 0.40], y1: [0.09, 0.19], y2: [0.04, 0.15], y3: [0.016, 0.085], y4: [0.006, 0.045], p1: [0, 12], p2: [4, 36], p3: [-10, 14], p4: [8, 28], t2: [0.34, 0.52], t3: [0.54, 0.72], t4: [0.76, 0.95], end: [0, 0.26] };
if (import.meta.url === `file://${process.argv[1]}`) {
  if (process.argv[2] !== 'tune') cost(true); else {
    const keys = Object.keys(LIM), sec = +process.argv[3] || 45, seed = +process.argv[4] || 1, T0 = Date.now(), copy = () => Object.fromEntries(keys.map((k) => [k, [...GAIT[k]]])); let x = copy(), best = cost(), sg = 0.10, n = 0, win = 0, r = seed * 7919; console.log('開始', best.toFixed(0));
    const rnd = () => { r = (r * 1103515245 + 12345) % 2147483648; return r / 2147483648; }, gs = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.2832 * rnd());
    while (Date.now() - T0 < sec * 1000) { const y = Object.fromEntries(keys.map((k) => [k, [...x[k]]])), both = rnd() < 0.3; for (const k of keys) if (rnd() < 0.2) { const [a, b] = LIM[k], d = gs() * sg * (b - a), i = rnd() < 0.5 ? 0 : 1; for (const j of both ? [0, 1] : [i]) y[k][j] = Math.min(b, Math.max(a, y[k][j] + d)); } Object.assign(GAIT, y); const c = cost(); n++; if (c < best) { best = c; x = y; win++; } if (n % 80 === 0) { sg = win > 9 ? Math.min(0.2, sg * 1.25) : Math.max(0.006, sg * 0.82); win = 0; } }
    Object.assign(GAIT, x); console.log('結束', best.toFixed(0), `試了 ${n} 次`); cost(true); fs.writeFileSync(`tune_${seed}.json`, JSON.stringify(x));
  }
}
