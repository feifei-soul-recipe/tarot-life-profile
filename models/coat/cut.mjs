/* 把很密的大衣變輕。node cut.mjs near 最多幾面：近看用的，誤差半毫米以內（cut/i.bin → cut/near.bin）
   node cut.mjs far 最多幾面：遠看用的，誤差一毫米多，從 under.py 整理過的那份再變輕（cut/keep.bin、cut/v2.bin → cut/far.bin） */
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { pathToFileURL } from 'url';
const R = createRequire(process.env.MESHOPT || path.join(process.cwd(), 'x.js')); const { MeshoptSimplifier: S } = await import(pathToFileURL(path.join(path.dirname(R.resolve('meshoptimizer')), 'meshopt_simplifier.js')).href); await S.ready;
const [kind, tris] = [process.argv[2], +process.argv[3]], far = kind === 'far', rb = (f) => { const b = fs.readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); }, V = new Float32Array(rb(far ? 'cut/v2.bin' : 'cut/v.bin')), I = new Uint32Array(rb(far ? 'cut/keep.bin' : 'cut/i.bin')), K = +process.env.K || 10, n = V.length / K;
const P = new Float32Array(n * 3), A = new Float32Array(n * (K - 3)); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) P[i * 3 + k] = V[i * K + k]; for (let k = 3; k < K; k++) A[i * (K - 3) + k - 3] = V[i * K + k]; }
const [wn, wu] = far ? [.0030, .01] : [.0045, .02], c = S.simplifyWithAttributes(I, P, 3, A, K - 3, [wn, wn, wn, wu, wu, .02, 0, ...Array(K - 10).fill(.0)], null, tris * 3, 1, ['ErrorAbsolute', ...(far ? ['Prune'] : [])]);
fs.writeFileSync(`cut/${kind}.bin`, Buffer.from(Uint32Array.from(c[0]).buffer)); console.log(far ? '遠' : '近', I.length / 3, '→', c[0].length / 3, '誤差', (c[1] * 1000).toFixed(2), 'mm');
