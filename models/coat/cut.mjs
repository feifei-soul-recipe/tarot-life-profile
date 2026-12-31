/* 把很密的大衣變輕：近看用的誤差半毫米以內，遠看用的三毫米。node cut.mjs 近看最多幾面 遠看最多幾面 */
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { pathToFileURL } from 'url';
const R = createRequire(process.env.MESHOPT || path.join(process.cwd(), 'x.js')); const { MeshoptSimplifier: S } = await import(pathToFileURL(path.join(path.dirname(R.resolve('meshoptimizer')), 'meshopt_simplifier.js')).href); await S.ready;
const f32 = (f) => { const b = fs.readFileSync(f); return new Float32Array(b.buffer, b.byteOffset, b.length / 4); }, V = f32('cut/v.bin'), b = fs.readFileSync('cut/i.bin'), I = new Uint32Array(b.buffer, b.byteOffset, b.length / 4), K = +process.env.K || 10, n = V.length / K;
const P = new Float32Array(n * 3), A = new Float32Array(n * (K - 3)); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) P[i * 3 + k] = V[i * K + k]; for (let k = 3; k < K; k++) A[i * (K - 3) + k - 3] = V[i * K + k]; }
const go = (I, tris, e, wn, wu, fl) => S.simplifyWithAttributes(I, P, 3, A, K - 3, [wn, wn, wn, wu, wu, .02, 0, ...Array(K - 10).fill(.0)], null, tris * 3, e, ['ErrorAbsolute', ...fl]);
const [near, far] = [+process.argv[2] || 15000, +process.argv[3] || 4200]; const a = go(I, near, 1, .0045, .02, []), c = go(a[0], far, 1, .0030, .01, ['Prune']);
fs.writeFileSync('cut/near.bin', Buffer.from(Uint32Array.from(a[0]).buffer)); fs.writeFileSync('cut/far.bin', Buffer.from(Uint32Array.from(c[0]).buffer)); console.log('近', I.length / 3, '→', a[0].length / 3, '誤差', (a[1] * 1000).toFixed(2), 'mm；遠', c[0].length / 3, '誤差', (c[1] * 1000).toFixed(2), 'mm');
