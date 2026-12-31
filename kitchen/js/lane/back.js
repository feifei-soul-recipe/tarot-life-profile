/* 對面那排房子，和兩頭空的巷子。站在巷子裡轉過身看，+x 在右邊。
   有字的東西（海報、門牌、招牌）在 ink.js。 */
import { v3, mix, clamp } from '../world.js';
import { ZW, ZB, GY, TOP, M0, M1, face, wall, blob, tube, rod, wire } from './shape.js';

const CON = [0.58, 0.57, 0.54], IRON = [0.24, 0.23, 0.22], WOOD = [0.36, 0.29, 0.235], DARK = [0.10, 0.10, 0.10], STEEL = [0.62, 0.64, 0.64], W1 = [1, 1, 1];
const TILE = { green: [0.57, 0.58, 0.53], sand: [0.66, 0.59, 0.52], blue: [0.60, 0.61, 0.58], pine: [0.40, 0.46, 0.42], grey: [0.62, 0.61, 0.57] };

/* 每一樣東西在哪裡：main.js、things.js 也用這些數字 */
export const VEND = [1.36, 2.36, ZB + 0.76], SCALE = [-4.60, GY + 0.42, -7.45], DIALC = [SCALE[0], SCALE[1] + 0.155, SCALE[2] + 0.128], METER = [0.86, 0.22, ZB], LOST = [-1.4565, -1.1035, 0.20, 0.70], NET = [-7.06, 0.055, ZB + 0.13], PARCEL = [0.98, GY, -7.50], STOOL = [2.90, GY, -7.46], SACK = [-5.92, GY, -7.50], TOMATO = [4.30, 0, ZB + 0.16], MIR = { c: [7.10, 1.62, ZB + 0.42], n: v3.norm([-0.78, -0.16, 0.60]), r: 0.29 }, PHONE = [0.58, 0.20, ZB + 0.10], BIKE = -2.62, RICE = [-5.075, 1.50, ZB + 0.36];
export const DISPLAY = [VEND[0] + 0.07, VEND[1] - 0.07, -0.26, 0.80];

const sheet = (s, x0, x1, y1, z, d, c) => { const q = d < 0 ? [x0, x1] : [x1, x0]; s.quad([q[0], GY, z - d * 0.022], [q[1], GY, z - d * 0.022], [q[1], y1, z - d * 0.022], [q[0], y1, z - d * 0.022], [0, 0, d], [[q[0], GY], [q[1], GY], [q[1], y1], [q[0], y1]], c, 5); };   // 鐵捲門那一片；軌道、底桿、上面的箱子是另外的模型
// 樓上的窗 [x, 寬, 哪一邊(1 對面、-1 我們這邊), 沒開燈的玻璃顏色｜亮著的是哪一間房間, 'a' 有雨遮、'c' 有鐵窗]。沒開燈的這裡只畫玻璃；亮著的牆上挖洞，裡面是真的房間（rooms，見 NOOKS）。框、窗台、晾著的衣服是另外的模型（high）
const OFF = [0.10, 0.13, 0.16];
export const UPS = {
  main: [[-7.4, 0.9, 1, OFF, 'a'], [-5.1, 1, 1, 'b', 'c'], [-2.3, 0.9, 1, [0.09, 0.12, 0.14], 'a'], [0.05, 1, 1, 'k', ''], [2.4, 0.9, 1, [0.09, 0.12, 0.14], 'c'], [4.6, 1, 1, 'l', 'a'], [6.6, 0.8, 1, OFF, ''],
    [6.3, 1, -1, 'l', 'a'], [-7.2, 1, -1, 'b', ''], [2.5, 1, -1, 't', 'c'], [-3.0, 1, -1, 'k', 'a']],
  gap: [[-3.5, 0.9, -1, [0.09, 0.12, 0.15], 'a'], [3.0, 0.9, -1, OFF, ''], [-4.4, 0.9, 1, OFF, 'c'], [3.6, 1, 1, 'b', 'a']],
};
const lit = (c) => typeof c === 'string', holes = (k, d) => UPS[k].filter((u) => u[2] === d && lit(u[3])).map(([x, w]) => [x - w / 2, x + w / 2, 2.95, 3.75]);
export const HOLES = holes('main', -1);                                       // 我們這一側牆上的洞（outside.js 砌牆的時候留）
export const upper = (s, [x, w, d, c]) => { if (!lit(c)) face(s, x - w / 2, x + w / 2, 2.95, 3.75, (d > 0 ? ZB : ZW) + d * 0.012, 8, { c, d }); };
/* 亮著的窗：哪一間（rooms 裡的 rm_ 什麼）、窗洞下緣正中間在哪裡、洞多大（半寬、高）、朝哪一邊 */
const nook = ([x, w, d, k]) => ({ k, p: [x, 2.95, d > 0 ? ZB : ZW], w: w / 2, h: 0.8, d });
export const NOOKS = { main: [...UPS.main.filter((u) => lit(u[3])).map(nook), { k: 'd', p: [4.5, 0.02, ZB], w: 0.55, h: 1, d: 1 }], gap: UPS.gap.filter((u) => lit(u[3])).map(nook) };
// 電線掛在哪裡：牆上伸出來的鐵架、斜撐、一顆白瓷礙子
const hook = (s, x, y, z) => { const w = z < -5 ? ZB : ZW; rod(s, [x, y + 0.045, w], [x, y + 0.045, z + (w - z) * -0.06], 0.011, IRON); rod(s, [x, y - 0.20, w], [x, y + 0.04, mix(w, z, 0.7)], 0.008, IRON); blob(s, [x, y + 0.012, z], [0.017, 0.026, 0.017], [0.86, 0.86, 0.82], 6); };
const lampOn = (s, x) => { // 掛在巷子中間的路燈：一條鋼索從這邊牆拉到對面。燈罩是模型（high）
  tube(s, (t) => { const z = mix(ZW, ZB, t), k = z > -5.4 ? (ZW - z) / (ZW + 5.4) : (z - ZB) / (-5.4 - ZB); return [x, 4.06 - 0.30 * k * k - 0.05 * Math.sin(k * 3.14), z]; }, 0.007, DARK, 8, 18, 5); blob(s, [x, 3.505, -5.4], [0.050, 0.060, 0.050], [0.80, 0.94, 1], 11, 0, 14); };
// 高的東西擺在哪裡：窗框照窗的寬度拉一點
const highOf = (k, more) => { const o = { winA: [], awn: [], winB: [], ...more }; for (const [x, w, d, , t] of UPS[k]) { const p = [x, 2.95, d > 0 ? ZB : ZW, d > 0 ? 0 : 180, w / 0.92]; o.winA.push(p); if (t === 'a') o.awn.push(p); if (t === 'c') o.winB.push([...p.slice(0, 4), 1]); } return o; };
export const HIGH = {
  main: highOf('main', { tank: [[-4.9, TOP, ZB - 0.9, 20], [2.9, TOP, ZW + 1.0, 200]], lampsh: [[3.6, 3.469, -5.4]], ant: [[6.7, TOP, ZB - 0.45, 12], [-1.5, TOP, ZB - 0.5, -24], [-6.2, TOP, ZW + 0.5, 160]] }),
  gap: highOf('gap', { tank: [[2.0, TOP, ZB - 0.95, 130]], lampsh: [[0, 3.469, -5.4]], ant: [[-2.6, TOP, ZB - 0.45, 30], [4.6, TOP, ZW + 0.5, 190]] }),
};

/* 有門的這一段：對面 */
export function buildBack(s, R) {
  const B = (a, b, c, m, l = 1) => s.box(a, b, c, m, { long: l });
  const row = [[M0, -6.47, TILE.green, 14, [[-7.95, -6.95, 0.05, 1.05]]], [-6.47, -3.62, TILE.pine, 14, [[-6.28, -3.86, GY, 1.36]]], [-3.62, -0.92, TILE.sand, 14, []], [-0.92, 1.24, W1, 0, [[-0.50, 0.50, GY, 1.16]]], [1.24, 3.36, TILE.blue, 14, []], [3.36, 5.78, TILE.grey, 14, [[3.95, 5.05, 0.02, 1.02]]], [5.78, M1, TILE.pine, 14, [[5.95, 7.00, GY, 1.26]]]];
  for (const [a, b, c, m, h] of row) { wall(s, a, b, GY, 2.28, ZB, 1, c, m, h); wall(s, a, b, 2.28, TOP, ZB, 1, m ? v3.mul(c, 0.94) : c, m, holes('main', 1)); if (a !== M0) B([a - 0.055, GY, ZB], [a + 0.055, TOP, ZB + 0.055], CON, 2); }
  B([M0, 2.28, ZB], [M1, 2.50, ZB + 0.07], CON, 2, 0); B([M0, TOP - 0.05, ZB - 0.12], [M1, TOP + 0.05, ZB + 0.06], CON, 2, 0); B([M0, TOP - 0.05, ZW - 0.06], [M1, TOP + 0.05, ZW + 0.12], CON, 2, 0);
  /* 米行：招牌、燈泡 */
  face(s, -6.29, -3.85, GY, 1.37, ZB - 0.090, 6, { d: 1, c: [0.10, 0.09, 0.08] });      // 門板、門框、招牌的木頭是模型（rice），字在 ink.js
  blob(s, [RICE[0], RICE[1] + 0.012, RICE[2]], [0.027, 0.032, 0.027], [1, 0.80, 0.52], 11, 0, 12);
  /* 21 號：紅色的鐵門、春聯 */
  for (const [a, b, c, d] of [[-0.56, -0.49, GY, 1.22], [0.49, 0.56, GY, 1.22], [-0.56, 0.56, 1.15, 1.22]]) B([a, c, ZB - 0.05], [b, d, ZB + 0.03], CON, 2);
  B([-0.80, 1.52, ZB], [0.80, 1.60, ZB + 0.55], CON, 2, 0); B([-0.62, GY, ZB], [0.62, -0.915, ZB + 0.40], CON, 2, 0);
  /* 車庫的鐵捲門、轉角的圓鏡 */
  sheet(s, 5.95, 7.00, 1.26, ZB, 1, [0.52, 0.47, 0.38]);
  // 樓上
  for (const w of UPS.main) if (w[2] > 0) upper(s, w); lampOn(s, 3.6);
  for (const [z, y, g] of [[ZB + 0.50, 3.62, 0.30], [ZB + 0.58, 3.46, 0.22], [ZW - 0.52, 3.70, 0.26]]) { wire(s, [M0, y, z], [-0.92, y + 0.05, z], g); wire(s, [-0.92, y + 0.05, z], [M1, y, z], g); hook(s, M0, y, z); hook(s, -0.92, y + 0.05, z); } wire(s, [-6.4, 3.4, ZB], [-3.75, 3.5, ZW], 0.5); wire(s, [0.95, 3.5, ZB], [1.55, 3.42, ZW], 0.42);
  for (const x of [M0, M1]) { for (const [a, b] of [[ZW - 0.13, ZW], [ZB, ZB + 0.13]]) B([x - 0.17, GY, a], [x + 0.17, TOP, b], CON, 2); s.quad([x - 0.15, GY + 0.004, ZW], [x + 0.15, GY + 0.004, ZW], [x + 0.15, GY + 0.004, ZB], [x - 0.15, GY + 0.004, ZB], [0, 1, 0], [[-0.15, ZW], [0.15, ZW], [0.15, ZB], [-0.15, ZB]], [0.42, 0.43, 0.42], 15); }
}

/* 兩頭空的巷子：十二公尺一節，正中間一盞路燈、一支公用電話 */
export function buildBlank(s) {
  const X = 6, B = (a, b, c, m, l = 1) => s.box(a, b, c, m, { long: l });
  wall(s, -X, X, GY, TOP, ZW, -1, W1, 0, [[-4.70, -2.30, GY, 1.25], [-1.05, -0.25, 0.25, 0.95], [1.70, 4.50, GY, 1.30]]); sheet(s, -4.70, -2.30, 1.25, ZW, -1, [0.44, 0.50, 0.46]); sheet(s, 1.70, 4.50, 1.30, ZW, -1, [0.50, 0.52, 0.55]);
  B([-1.12, 0.17, ZW - 0.08], [-0.18, 0.22, ZW + 0.02], CON, 2, 0);
  wall(s, -X, -1.9, GY, TOP, ZB, 1, TILE.sand, 14, [[-3.45, -2.60, GY, 1.05]]); wall(s, -1.9, X, GY, TOP, ZB, 1, TILE.green, 14, [[2.50, 4.90, GY, 1.28], ...holes('gap', 1)]); sheet(s, 2.50, 4.90, 1.28, ZB, 1, [0.46, 0.50, 0.52]); B([-1.95, GY, ZB], [-1.85, TOP, ZB + 0.055], CON, 2);
  for (const [a, b, c, d] of [[-3.51, -3.44, GY, 1.11], [-2.61, -2.54, GY, 1.11], [-3.51, -2.54, 1.05, 1.11]]) B([a, c, ZB - 0.05], [b, d, ZB + 0.03], CON, 2);
  for (const z of [ZW, ZB]) { const d = z === ZW ? -1 : 1; B([-X, 2.28, Math.min(z, z + d * 0.07)], [X, 2.50, Math.max(z, z + d * 0.07)], CON, 2, 0); B([-X, TOP - 0.05, Math.min(z + d * 0.06, z - d * 0.12)], [X, TOP + 0.05, Math.max(z + d * 0.06, z - d * 0.12)], CON, 2, 0); }
  for (const w of UPS.gap) upper(s, w);
  lampOn(s, 0); for (const [z, y, g] of [[ZB + 0.50, 3.62, 0.34], [ZB + 0.58, 3.46, 0.26], [ZW - 0.52, 3.70, 0.30]]) { wire(s, [-X, y, z], [-0.6, y + 0.04, z], g); wire(s, [-0.6, y + 0.04, z], [X, y, z], g); hook(s, -0.6, y + 0.04, z); }
  /* 公用電話：電話亭、話機、話筒是模型（phone），印上去的字在 ink.js；這裡只有亭子裡的燈管 */
  const [c] = PHONE; B([c - 0.215, 0.884, ZB + 0.142], [c + 0.215, 0.8905, ZB + 0.218], [0.86, 0.95, 1], 11, 0);
}
