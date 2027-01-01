// 把雕好的模型瘦身：看不出差別的面合併掉，外形、明暗、花紋都留著。跑完 Python 之後再跑這支。
// 先在別的資料夾 npm install meshoptimizer，再：MESHOPT=/那個資料夾/node_modules/meshoptimizer/index.js node slim.mjs 0.12 cookf cookfhead …
// 第一個數字是最多可以差多少（毫米）；後面可以接「/0.02」，讓上釉的東西反光更準（預設 0.055）；再接一個「/0.006」，明暗對得更準（預設 0.030），接縫旁邊才不會冒出小黑影。
// 現在用的：0.10 cookf cookfore cookhand cookarm pot2 ladle2 chest｜0.06 book2 bookcover2｜0.40/0.018 back。
// 頭分三次：0.10/0.055/0.010 cookfhead:0,1,2,3（頭髮、皮膚）｜0.07/0.06/0.002 cookfhead:5（帽子）｜0.05/0.05/0.004 cookfhead:4（口罩）。
// 名字後面可以接「:0,2」，只瘦這幾塊，其他的原封不動（手的皮膚已經瘦過，不要再瘦一次）。
// 只給第二夜自己的模型用，不要拿去跑第一夜的檔案。
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const { MeshoptSimplifier: S, MeshoptEncoder: E } = await import(process.env.MESHOPT || 'meshoptimizer'); await S.ready; await E.ready;
const DIR = process.env.OUT || path.join(path.dirname(fileURLToPath(import.meta.url)), '../assets/m/'), [how, ...names] = process.argv.slice(2), [mm, bend = 0.055, tone = 0.030] = how.split('/').map(Number), err = mm / 1000;
const MINE = new Set(['cookf', 'cookfhead', 'cookfore', 'cookhand', 'cookarm', 'back', 'pot2', 'ladle2', 'chest', 'book2', 'bookcover2']);

for (const word of names) { const [name, some] = word.split(':'), pick = some && new Set(some.split(',').map(Number));
  if (!MINE.has(name)) { console.log(name, '不是第二夜的模型，跳過'); continue; }
  const f = path.join(DIR, name + '.json'), before = fs.statSync(f).size, j = JSON.parse(fs.readFileSync(f, 'utf8')), raw = Buffer.from(j.b, 'base64'), a = new Uint8Array(raw).buffer, out = []; let at = 0, from = 0, to = 0;
  const put = (x) => { while (at % 4) { out.push(Buffer.alloc(1)); at++; } const r = [at, x.length]; out.push(Buffer.from(x.buffer, x.byteOffset, x.byteLength)); at += x.byteLength; return r; };
  for (const [gi, g] of j.g.entries()) {
    if (pick && !pick.has(gi)) { for (const [k, A] of [['P', Uint16Array], ['N', Int16Array], ['U', Uint16Array], ['C', Uint8Array], ['S', Uint8Array], ...(g.L ? [['L', Uint16Array]] : []), ['I', g.w === 2 ? Uint16Array : Uint32Array]]) g[k] = put(new A(a, ...g[k])); from += g.base / 3; to += g.base / 3; continue; }
    const P = new Uint16Array(a, ...g.P), N = new Int16Array(a, ...g.N), U = new Uint16Array(a, ...g.U), C = new Uint8Array(a, ...g.C), K = new Uint8Array(a, ...g.S), Q = g.L && new Uint16Array(a, ...g.L), I = Uint32Array.from(g.w === 2 ? new Uint16Array(a, ...g.I) : new Uint32Array(a, ...g.I)), n = g.n, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) {
      for (let k = 0; k < 3; k++) pos[i * 3 + k] = P[i * 3 + k] / 65535 * g.sz[k] + g.lo[k];
      let x = N[i * 2] / 32767, y = N[i * 2 + 1] / 32767, z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const t = x; x = (1 - Math.abs(y)) * (t >= 0 ? 1 : -1); y = (1 - Math.abs(t)) * (y >= 0 ? 1 : -1); } const l = Math.hypot(x, y, z) || 1; nor.set([x / l, y / l, z / l], i * 3);
      for (let k = 0; k < 2; k++) uv[i * 2 + k] = U[i * 2 + k] / 65535 * g.us[k] + g.ulo[k];
    }
    // 貼圖每公尺走多少：貼圖滑掉的距離，也換算成毫米來算
    let s3 = 0, s2 = 0; for (let t = 0; t < I.length; t += 3) { const [p, q, r] = [I[t], I[t + 1], I[t + 2]], d = (A, w, u, v) => A[u * w + v] - A[p * w + v], e = [0, 1, 2].map((k) => d(pos, 3, q, k)), h = [0, 1, 2].map((k) => d(pos, 3, r, k)); s3 += Math.hypot(e[1] * h[2] - e[2] * h[1], e[2] * h[0] - e[0] * h[2], e[0] * h[1] - e[1] * h[0]); s2 += Math.abs(d(uv, 2, q, 0) * d(uv, 2, r, 1) - d(uv, 2, q, 1) * d(uv, 2, r, 0)); }
    const W = Math.sqrt(s3 / Math.max(s2, 1e-12)), wq = Q ? 1 * 0.35 : 0, at8 = new Float32Array(n * 12); for (let i = 0; i < n; i++) { at8.set(nor.subarray(i * 3, i * 3 + 3), i * 12); at8.set(uv.subarray(i * 2, i * 2 + 2), i * 12 + 3); for (let k = 0; k < 4; k++) at8[i * 12 + 5 + k] = C[i * 4 + k] / 255; at8[i * 12 + 9] = K[i] / 255; if (Q) { at8[i * 12 + 10] = Q[i * 2] / 65535; at8[i * 12 + 11] = Q[i * 2 + 1] / 65535; } }
    const wn = err / bend, wc = err / tone, wu = Math.min(W * 0.35, 1), [T] = S.simplifyWithAttributes(I, pos, 3, at8, 12, [wn, wn, wn, wu, wu, wc, wc, wc, wc, wc, wq, wq], null, 0, err, ['ErrorAbsolute']);
    const [map, m] = E.reorderMesh(T, true, true), keep = (A, w) => { const B = new A.constructor(m * w); for (let i = 0; i < n; i++) if (map[i] !== 0xffffffff) for (let k = 0; k < w; k++) B[map[i] * w + k] = A[i * w + k]; return B; };
    from += I.length / 3; to += T.length / 3; const w = m < 65536 ? 2 : 4, o = [keep(P, 3), keep(N, 2), keep(U, 2), keep(C, 4), keep(K, 1), ...(Q ? [keep(Q, 2)] : [])]; Object.assign(g, { n: m, base: T.length, w }); ['P', 'N', 'U', 'C', 'S', 'L'].slice(0, o.length).forEach((k, i) => { g[k] = put(o[i]); }); g.I = put(w === 2 ? Uint16Array.from(T) : T);
  }
  j.b = Buffer.concat(out).toString('base64'); fs.writeFileSync(f, JSON.stringify(j)); console.log(name.padEnd(11), `面 ${from} → ${to}`, `｜${before >> 10} → ${fs.statSync(f).size >> 10} KB`);
}
