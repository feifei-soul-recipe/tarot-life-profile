/* 把模型檔變輕：拿掉不管走到哪都看不到的面（vis.py 算好的）；另外做一份遠看用的（J），位置誤差 3 毫米以內，受光的方向幾乎不變。
   node thin.mjs 來源資料夾 vis資料夾 目的資料夾 [名字…]　　用 meshoptimizer（MIT）的簡化 */
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { pathToFileURL } from 'url';
const R = createRequire(process.env.MESHOPT || path.join(process.cwd(), 'x.js')); const { MeshoptSimplifier: S } = await import(pathToFileURL(path.join(path.dirname(R.resolve('meshoptimizer')), 'meshopt_simplifier.js')).href); await S.ready;
const [src, vis, out, ...names] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const FAR = { e: 0.003, n: 0.60, u: 1.0, c: 0.30 };
// 會隨腿動的衣服和褲子：把走路的四個樣子也算進去（跟 street.js 的 VS_MAN 同一套），不然站著看是平的地方，走起來會破
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, cl = (x, a, b) => Math.min(b, Math.max(a, x));
const bend = (p, cy, cz, a) => { const s = Math.sin(a), k = Math.cos(a), y = p[1] - cy, z = p[2] - cz; p[1] = cy + y * k - z * s; p[2] = cz + y * s + z * k; };
const push = (p, x, h, k, z0, lx) => { if (p[1] > 0.86 || lx > 0.01) return; const d = 0.88 - p[1], t = h + k * sm(0.33, 0.47, d), z = -Math.tan(h) * Math.min(d, 0.39) - Math.tan(cl(t, -0.9, 0.9)) * Math.max(d - 0.39, 0), r = 1 / Math.max(Math.cos(t), 0.68), u = (p[0] - x) / 0.165, s = Math.sqrt(Math.max(0, 1 - u * u)); if (s <= 0) return;
  const b = sm(0.03, -0.03, z0), q = sm(0, 0.05, d) * sm(1, 0.5, Math.abs(u)); let m = -0.113 + 0.027 * sm(-0.03, 0.03, p[0]) - z + 0.108 * r * s, f = z + 0.088 * r * s - 0.150; m = 0.5 * (m + Math.sqrt(m * m + 0.0009)) * q * b; f = 0.5 * (f + Math.sqrt(f * f + 0.0009)) * q * (1 - b); p[2] += f - m; m += f; p[1] += m * m / (2 * d + 0.1); };
const WALK = [[-0.40, 0.07, 0.33, 0.17], [0.33, 0.17, -0.40, 0.07], [-0.10, 0.17, -0.21, 0.92], [-0.21, 0.92, -0.10, 0.17]], STEP = [[-0.40, 0.07, 0, 0], [0.33, 0.20, 0.10, 0.42], [-0.21, 0.98, -0.28, 0], [-0.44, 0.30, 0.16, 0]];
const POSE = { man: (p, L, k) => { const [a, b, c, d] = WALK[k], q = k % 2 ? -1 : 1, w = cl((0.93 - p[1]) / 0.56, 0, 1) ** 2, z = p[2]; p[2] += 0.10 * q * p[0] * w * 1.6; p[0] += 0.05 * q * w * p[2] * 1.4; push(p, 0.088, a, b, z, L[0]); push(p, -0.088, c, d, z, L[0]); return p; },
  leg: (p, L, k) => { const [h, n, a, t] = STEP[k]; bend(p, 0.055, 0.112, t * sm(0.098, 0.128, p[2]) * sm(0.09, 0.05, p[1])); bend(p, 0.088, -0.012, a * sm(0.150, 0.085, p[1])); bend(p, 0.462, -0.004, n * sm(0.535, 0.390, p[1])); bend(p, 0.880, 0, h); return p; } };
const npy = (f) => { const b = fs.readFileSync(f), h = b.readUInt16LE(8); return b.subarray(10 + h); };
const oct = (x, y) => { x /= 32767; y /= 32767; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const t = x; x = (1 - Math.abs(y)) * (t >= 0 ? 1 : -1); y = (1 - Math.abs(t)) * (y >= 0 ? 1 : -1); } const l = Math.hypot(x, y, z) || 1; return [x / l, y / l, z / l]; };
const T = [0, 0, 0, 0];
for (const name of names.length ? names : fs.readdirSync(src).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5))) {
  const j = JSON.parse(fs.readFileSync(`${src}/${name}.json`)), a = Uint8Array.from(Buffer.from(j.b, 'base64')).buffer, parts = []; let at = 0, note = '';
  const put = (t) => { const b = Buffer.from(t.buffer, t.byteOffset, t.byteLength), o = at; parts.push(b); at += b.length; if (at % 4) { parts.push(Buffer.alloc(4 - at % 4)); at += 4 - at % 4; } return [o, t.length]; };
  j.g.forEach((g, gi) => {
    const n = g.n, u16 = (r) => new Uint16Array(a, r[0], r[1]), p = u16(g.P), o = new Int16Array(a, g.N[0], g.N[1]), u = u16(g.U), C = new Uint8Array(a, g.C[0], g.C[1]), M = new Uint8Array(a, g.S[0], g.S[1]), L = g.L ? u16(g.L) : null; let I = Uint32Array.from(g.w === 2 ? u16(g.I) : new Uint32Array(a, g.I[0], g.I[1])); const t0 = I.length / 3;
    const P = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) P[i] = p[i] / 65535 * g.sz[i % 3] + g.lo[i % 3];
    // 1. 看不到的面。跟看得到的面共用一個點的就留著，邊上才不會漏縫
    const F = fs.existsSync(vis) ? fs.readdirSync(vis).filter((f) => f.split('_').slice(1, -1).join('_') === `${name}_${gi}`) : [], sec = [...new Set(F.map((f) => f.split('_')[0]))];
    if (sec.length) {
      const see = new Uint8Array(t0); for (const s of sec) { let k = 0; for (const f of F.filter((f) => f.startsWith(s + '_')).sort((x, y) => parseInt(x.split('_').pop()) - parseInt(y.split('_').pop()))) { const b = npy(vis + '/' + f); for (const v of b) see[k++] |= v; } if (k !== t0) throw new Error(`${name} ${gi} 對不上 ${k} ${t0}`); }
      const key = (i) => (p[i * 3] * 65536 + p[i * 3 + 1]) * 65536 + p[i * 3 + 2], near = new Set(); for (let t = 0; t < t0; t++) if (see[t]) for (let k = 0; k < 3; k++) near.add(key(I[t * 3 + k]));
      const K = []; for (let t = 0; t < t0; t++) if (see[t] || near.has(key(I[t * 3])) || near.has(key(I[t * 3 + 1])) || near.has(key(I[t * 3 + 2]))) K.push(I[t * 3], I[t * 3 + 1], I[t * 3 + 2]); I = Uint32Array.from(K);
    }
    const t1 = I.length / 3, ext = Math.max(...g.sz) || 1, mv = name === 'man' ? POSE[g.name] : null, w0 = L ? 12 : 10, w = w0 + (mv ? 12 : 0), A = new Float32Array(n * w); for (let i = 0; i < n; i++) { A.set(oct(o[i * 2], o[i * 2 + 1]), i * w); for (let k = 0; k < 2; k++) A[i * w + 3 + k] = u[i * 2 + k] / 65535 * g.us[k] + g.ulo[k]; for (let k = 0; k < 4; k++) A[i * w + 5 + k] = C[i * 4 + k] / 255; A[i * w + 9] = M[i] / 255; if (L) for (let k = 0; k < 2; k++) A[i * w + 10 + k] = L[i * 2 + k] / 65535; if (mv) for (let k = 0; k < 4; k++) A.set(mv([P[i * 3], P[i * 3 + 1], P[i * 3 + 2]], L ? [L[i * 2] / 65535, L[i * 2 + 1] / 65535] : [0, 0], k), i * w + w0 + k * 3); }
    const cut = (I, q, keep, fl) => { const e = ext, W = [q.n, q.n, q.n, q.u, q.u, q.c, q.c, q.c, q.c, q.c, ...(L ? [q.u, q.u] : []), ...(mv ? Array(12).fill(1) : [])].map((x) => x / e); return I.length ? S.simplifyWithAttributes(I, P, 3, A, w, W, null, Math.floor(I.length / 3 * keep) * 3, q.e, ['ErrorAbsolute', ...fl])[0] : I; };
    // 2. 近看用的：一個點都不動。遠看用的：另外做一份
    let J = g.pcs?.length ? null : cut(I, FAR, 0.06, ['Prune']); if (J && J.length > I.length * 0.75) J = null;
    const t2 = I.length / 3, t3 = J ? J.length / 3 : t2; T[0] += t0; T[1] += t1; T[2] += t2; T[3] += t3; note += `  ${g.name || g.tex} ${t0}→${t1}→${t2}｜${t3}`;
    Object.assign(g, { P: put(p.slice()), N: put(o.slice()), U: put(u.slice()), C: put(C.slice()), S: put(M.slice()), w: n > 65535 ? 4 : 2 }); if (L) g.L = put(L.slice()); g.I = put(n > 65535 ? I : Uint16Array.from(I)); if (J) g.J = put(n > 65535 ? J : Uint16Array.from(J)); else delete g.J; if (!g.pcs?.length) g.base = I.length;
  });
  j.b = Buffer.concat(parts).toString('base64'); fs.writeFileSync(`${out}/${name}.json`, JSON.stringify(j)); console.log(name + note);
}
console.log('全部', T.join(' → '));
