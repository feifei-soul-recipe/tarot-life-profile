/* 蓋巷子用的小工具：貼在牆上的圖、圓的東西、管子、挖洞的牆。
   座標同 second/outside.js：公尺，地面 y=-1.02。我們這一側的牆 z=-1.905，對面 z=-7.9。 */
import { v3, clamp, mix } from '../world.js';
import { ZW, ZB, GY, TOP } from '../second/outside.js';
export { ZW, ZB, GY, TOP };
export const M0 = -8.5, M1 = 7.5, UNIT = 12;                              // 有門的這一段從哪到哪；兩頭空的巷子，每一節多長

// 貼在牆上的一張圖。d=-1：我們這一側（面向 -z）；d=1：對面（面向 +z）
export const face = (s, x0, x1, y0, y1, z, m, { c = [1, 1, 1], uv = [0, 0, 1, 1], d = -1 } = {}) => { const [a, b] = d < 0 ? [x1, x0] : [x0, x1], [u0, v0, u1, v1] = uv; s.quad([a, y0, z], [b, y0, z], [b, y1, z], [a, y1, z], [0, 0, d], [[u0, v1], [u1, v1], [u1, v0], [u0, v0]], c, m); };
// 任意方向的一張圖：中心、右、上
export const plate = (s, o, r, u, w, h, m, { c = [1, 1, 1], uv = [0, 0, 1, 1] } = {}) => { const n = v3.norm(v3.cross(r, u)), P = (a, b) => v3.mad(v3.mad(o, r, a * w / 2), u, b * h / 2), [u0, v0, u1, v1] = uv; s.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), n, [[u0, v1], [u1, v1], [u1, v0], [u0, v0]], c, m); };
// 挖了洞的牆：holes 是 [x0, x1, y0, y1]
export const wall = (s, x0, x1, y0, y1, z, d, c, m, holes = []) => {
  const cut = (a, b, i) => [...new Set([a, b, ...holes.flatMap((h) => [h[i], h[i + 1]])])].filter((v) => v >= a && v <= b).sort((p, q) => p - q), X = cut(x0, x1, 0), Y = cut(y0, y1, 2);
  for (let i = 0; i < X.length - 1; i++) for (let j = 0; j < Y.length - 1; j++) { const a = X[i], b = X[i + 1], e = Y[j], f = Y[j + 1], cx = (a + b) / 2, cy = (e + f) / 2; if (holes.some((h) => cx > h[0] && cx < h[1] && cy > h[2] && cy < h[3])) continue; s.quad([a, e, z], [b, e, z], [b, f, z], [a, f, z], [0, 0, d], [[a, e], [b, e], [b, f], [a, f]], c, m); }
};
export const blob = (s, c, r, col, m = 6, tilt = 0, n = 20) => s.grid(n, Math.round(n * 0.7), (u, v) => { const a = u * 6.28318, b = v * Math.PI, x = Math.cos(a) * Math.sin(b) * r[0], y = Math.cos(b) * r[1], z = Math.sin(a) * Math.sin(b) * r[2], k = Math.cos(tilt), q = Math.sin(tilt); const p = [c[0] + x, c[1] + y * k - z * q, c[2] + y * q + z * k]; p.uv = [u, v]; return p; }, col, m);
export const tube = (s, f, r, col, m = 6, n = 24, k = 8) => s.grid(k, n, (u, v) => { const t = clamp(v), p = f(t), d = v3.norm(v3.sub(f(t + 0.01), f(t - 0.01))), a = u * 6.28318, x = v3.norm(v3.cross(Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], d)), y = v3.cross(d, x), w = typeof r === 'function' ? r(t) : r; const o = v3.mad(v3.mad(p, x, Math.cos(a) * w), y, Math.sin(a) * w); o.uv = [u, v]; return o; }, col, m);
export const rod = (s, a, b, r, col, m = 8, k = 6) => tube(s, (t) => v3.mix(a, b, t), r, col, m, 1, k);
// 立著的圓環（輪子）：中心、半徑、粗細，axis 是輪軸的方向
export const ring = (s, c, R, r, axis, col, m = 8, n = 36, k = 6) => { const x = v3.norm(v3.cross(Math.abs(axis[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], axis)), y = v3.cross(axis, x); s.grid(k, n, (u, v) => { const a = v * 6.28318, b = u * 6.28318, d = v3.add(v3.mul(x, Math.cos(a)), v3.mul(y, Math.sin(a))), p = v3.mad(v3.mad(c, d, R + Math.cos(b) * r), axis, Math.sin(b) * r); p.uv = [u, v]; return p; }, col, m); };
// 垂下來的電線
export const wire = (s, a, b, sag, r = 0.008, n = 14) => tube(s, (t) => { const p = v3.mix(a, b, t); p[1] -= sag * (1 - (t * 2 - 1) ** 2); return p; }, r, [0.10, 0.10, 0.10], 8, n, 5);
