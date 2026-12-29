/* 有字的東西：門牌、海報、標籤、招牌。
   圖是印好的（models/signs.py）：顏色、凹凸、粗糙分開，邊緣是真的撕口；每一樣在哪一張圖的哪裡，記在 inkmap.js。
   這裡只管貼在哪裡、紙怎麼捲。字反過來的那一圈，著色器把每一張圖從自己的正中間翻過來。 */
import { v3, mix, clamp } from '../world.js';
import { Shape } from '../second/outside.js';
import { ZW, ZB, GY, blob } from './shape.js';
import { DIALC, LOST, PARCEL, STOOL, PHONE } from './back.js';
import { INK } from './inkmap.js';

const SOFT = 0.012;

/* 一塊圖：f(u, k) 是上面每一點在哪裡（u 從左到右，k 從上到下，都是 0 到 1）。
   glow：自己會亮；metal：金屬，0 到 1；part：只用圖的一部分 [左, 上, 右, 下] */
function piece(sets, set, id, f, { nu = 1, nv = 1, c = [1, 1, 1], ao = 1, glow = false, metal = 0, part = [0, 0, 1, 1] } = {}) {
  const [n, u0, v0, u1, v1] = INK[id], s = ((sets[set] ??= {})[n] ??= new Shape()), [a, b, d, e] = part; s.l = [Math.round((u0 + u1) / 2 * 65535), 0];
  s.grid(nu, nv, (u, v) => { const p = f(u, 1 - v); p.uv = [mix(u0, u1, mix(a, d, clamp(u))), mix(v0, v1, mix(b, e, clamp(1 - v)))]; p.ao = typeof ao === 'function' ? ao(u, 1 - v) : ao; return p; }, c, glow ? 255 : Math.round(metal * 120));
}
/* 貼在牆上的一張：d = -1 是我們這一側，1 是對面。lift 是四個角各翹多高（左上、右上、左下、右下），wave 是中間不平 */
const paper = (sets, set, id, [x0, x1, y0, y1], z, d, { lift = [0, 0, 0, 0], wave = 0, n = [1, 1], seed = 1, shade = 0.55, ...o } = {}) => {
  const w = x1 - x0, h = y1 - y0, near = (a, b) => Math.max(0, 1 - Math.hypot(a * w, b * h) / (0.46 * Math.min(w, h) + 0.10 * Math.max(w, h))) ** 2;
  if (shade) { const r = SOFT, X = [x0 - r, x0 + r, x1 - r, x1 + r], Y = [y1 + r * 0.7, y1 - r, y0 + r, y0 - r * 1.5], T = [0, 0.47, 0.53, 1]; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) piece(sets, set, 'soft', (u, k) => [d > 0 ? mix(X[i], X[i + 1], u) : mix(X[3 - i], X[2 - i], u), mix(Y[j], Y[j + 1], k), z - d * 0.0006], { part: [T[i], T[j], T[i + 1], T[j + 1]], c: [0, 0, 0], ao: 0 }); }
  piece(sets, set, id, (u, k) => { const t = lift[0] * near(u, k) + lift[1] * near(1 - u, k) + lift[2] * near(u, 1 - k) + lift[3] * near(1 - u, 1 - k) + wave * (0.5 + 0.28 * Math.sin(u * 5.3 + k * 3.1 + seed) + 0.22 * Math.sin(k * 9.7 - u * 4.1 + seed * 2.7)) * Math.sqrt(Math.max(0, Math.sin(clamp(k) * Math.PI))); return [d > 0 ? x0 + u * w : x1 - u * w, y1 - k * h, z + d * t]; }, { nu: n[0], nv: n[1], ...o });
};

/* 尋人啟事：紙的上緣貼住，下面自然捲；最下面六條可以撕的，一條一條各彎各的。原點在上緣的中間 */
function lostSheet(sets) {
  const w = LOST[1] - LOST[0], h = LOST[3] - LOST[2], cut = 0.86, bow = (u, k) => 0.0016 + 0.0045 * Math.sin(u * 3.3 + 0.4) * k + 0.020 * k * k * k + 0.010 * Math.max(0, 1 - Math.hypot((1 - u) * 0.8, (cut - k) * 1.3) / 0.34) ** 2 + 0.0016 * Math.sin(k * 11 + u * 5) * Math.min(1, k * 4);
  piece(sets, 'lost', 'lost', (u, k) => [(u - 0.5) * w, -h * cut * k, bow(u, cut * k)], { nu: 14, nv: 22, part: [0, 0, 1, cut] });
  for (let i = 0; i < 6; i++) { const a = [0.42, 0.95, 0.20, 0.30, 1.25, 0.62][i], tw = [0.10, -0.22, 0.16, 0, 0.26, -0.18][i], L = h * (1 - cut); piece(sets, 'lost', 'lost', (u, k) => { const U = (i + 0.02 + 0.96 * u) / 6, t = 0.22 + a * k * 0.5; return [(U - 0.5) * w, -h * cut - L * k * Math.cos(t) * 0.999, bow(U, cut) + L * k * Math.sin(t) + tw * (u - 0.5) * k * 0.05]; }, { nu: 3, nv: 7, part: [(i + 0.02) / 6, cut, (i + 0.98) / 6, 1] }); }
}
/* 門牌：一片一公釐多的鐵，圓角，有側面。正面朝外，背面寫了字 */
function plate(sets, set, id, back) {
  const w = 0.205, h = 0.115, t = 0.0008, r = 0.006;
  piece(sets, set, id, (u, k) => [(0.5 - u) * w, (0.5 - k) * h, -t]); piece(sets, set, back, (u, k) => [(u - 0.5) * w, (0.5 - k) * h, t], { metal: 0.55 });
  const P = []; for (const [cx, cy, a0] of [[1, 1, 0], [-1, 1, 90], [-1, -1, 180], [1, -1, 270]]) for (let i = 0; i <= 5; i++) { const a = (a0 + i * 18) * Math.PI / 180; P.push([cx * (w / 2 - r) + Math.cos(a) * r, cy * (h / 2 - r) + Math.sin(a) * r]); }
  const [n, u0, v0, u1, v1] = INK[id], s = sets[set][n]; s.l = [Math.round((u0 + u1) / 2 * 65535), 0];
  for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], q = v3.norm([b[1] - a[1], a[0] - b[0], 0]), uv = ([x, y]) => [mix(u0, u1, 0.5 - x / w * 0.985), mix(v0, v1, 0.5 - y / h * 0.975)]; s.quad([...a, t], [...b, t], [...b, -t], [...a, -t], q, [uv(a), uv(b), uv(b), uv(a)], [0.8, 0.8, 0.8], 0); }
}

export function createInk(G, { BOARD, PLATE }) {
  const sets = {}, P = (...a) => paper(sets, ...a), S = (...a) => piece(sets, ...a);
  /* ---------- 我們這一側 ---------- */
  plate(sets, 'plate', 'front', 'rear'); { const [x, y] = PLATE; P('main', 'soft', [x - 0.118, x + 0.118, y - 0.080, y + 0.062], ZW - 0.0015, -1, { shade: 0, c: [0, 0, 0], ao: 0 }); }      // 門牌離牆一公分多，影子散開一點
  { const z = ZW - 0.0325, R = BOARD[1] - 0.03, T = BOARD[3] - 0.03, W = BOARD[1] - BOARD[0] - 0.06, H = T - BOARD[2] - 0.03, put = (id, u, k, w, h, o) => { const x = R - u * W, y = T - k * H; P('main', id, [x - w / 2, x + w / 2, y - h / 2, y + h / 2], z, -1, { n: [8, 10], ...o }); };
    put('about', 0.345, 0.445, 0.385, 0.590, { lift: [0.002, 0.003, 0.020, 0.030], wave: 0.004, seed: 2 }); put('door0', 0.815, 0.195, 0.215, 0.166, { lift: [0.004, 0.002, 0.014, 0.008], wave: 0.002, seed: 4 }); put('door1', 0.805, 0.485, 0.215, 0.166, { lift: [0.001, 0.006, 0.006, 0.018], wave: 0.002, seed: 7 }); put('door2', 0.818, 0.775, 0.215, 0.166, { lift: [0.005, 0.002, 0.016, 0.005], wave: 0.002, seed: 9 }); }
  S('sign', 'sign', (u, k) => [-4.58 - 1.64 * u, 2.04 - 0.34 * k, ZW - 0.117], { glow: true });
  /* ---------- 對面：米行、21 號、車庫、紙箱、椅子 ---------- */
  P('main', 'rice', [-5.92, -4.23, 1.605, 2.075], ZB + 0.054, 1, { shade: 0 });
  P('main', 'dial', [DIALC[0] - 0.110, DIALC[0] + 0.110, DIALC[1] - 0.110, DIALC[1] + 0.110], DIALC[2], 1, { shade: 0 });
  P('main', 'coupL', [-0.735, -0.595, -0.30, 0.60], ZB + 0.0215, 1, { lift: [0.004, 0.010, 0.012, 0.006], wave: 0.003, n: [4, 24], seed: 3 }); P('main', 'coupR', [0.595, 0.735, -0.30, 0.60], ZB + 0.0215, 1, { lift: [0.007, 0.003, 0.005, 0.022], wave: 0.003, n: [4, 24], seed: 5 }); P('main', 'coupT', [-0.36, 0.36, 1.255, 1.435], ZB + 0.0215, 1, { lift: [0.016, 0.002, 0.005, 0.012], wave: 0.003, n: [24, 5], seed: 8 });
  P('main', 'plate21', [0.85, 1.05, 0.75, 0.86], ZB + 0.0140, 1, { shade: 0 });
  P('main', 'garage', [6.00, 6.98, -0.02, 0.48], ZB - 0.0212, 1, { shade: 0 });
  { const [x, y, z] = PARCEL; P('main', 'parcel', [x - 0.13, x + 0.09, y + 0.045, y + 0.20], z + 0.1510, 1, { lift: [0.001, 0.007, 0.0015, 0.0025], wave: 0.0010, n: [10, 7], seed: 6 }); }
  { const [x, , z] = STOOL, o = [x + 0.075, GY + 0.514, z + 0.055], r = v3.norm([1, 0, -0.18]), up = v3.norm([0, 0.95, -0.30]), n = v3.norm(v3.cross(r, up)); S('main', 'stool', (u, k) => { const l = 0.0010 + 0.010 * k * k * u + 0.006 * (1 - u) * (1 - k) * (1 - k); return v3.mad(v3.mad(v3.mad(o, r, (u - 0.5) * 0.105), up, (0.5 - k) * 0.105), n, l); }, { nu: 6, nv: 6 }); }
  // 尋人啟事：兩條紙膠帶；後面夾著撕下來的那一條，掀開才看得到
  lostSheet(sets); { const xc = (LOST[0] + LOST[1]) / 2, y = LOST[3], strip = (cx, cy, a, z, w = 0.074, h = 0.032) => S('tape', 'strip', (u, k) => { const c = Math.cos(a), q = Math.sin(a), X = (u - 0.5) * w, Y = (0.5 - k) * h; return [cx + X * c - Y * q, cy + X * q + Y * c, z]; }); strip(LOST[0] + 0.030, y - 0.002, 0.62, ZB + 0.0095); strip(LOST[1] - 0.030, y - 0.004, -0.55, ZB + 0.0095);
    const a = -0.16; S('main', 'lost', (u, k) => { const X = (u - 0.5) * 0.058, Y = (0.5 - k) * 0.070; return [xc + 0.035 + X * Math.cos(a) - Y * Math.sin(a), y - 0.215 + X * Math.sin(a) + Y * Math.cos(a), ZB + 0.0025 + 0.002 * Math.sin(k * 3.1)]; }, { nu: 2, nv: 6, part: [1.02 / 6, 0.862, 1.98 / 6, 1] }); S('main', 'strip', (u, k) => [xc + 0.018 + (u - 0.5) * 0.052, y - 0.178 + (0.5 - k) * 0.022 + (u - 0.5) * 0.008, ZB + 0.0052]); }
  /* ---------- 電表的銘牌：跟著箱門轉 ---------- */
  S('meter', 'meter', (u, k) => [0.044 + 0.212 * u, 0.365 - 0.250 * k, -0.0010]);
  /* ---------- 空巷：電話、報紙、兩張海報 ---------- */
  { const [c] = PHONE, on = (id, x0, x1, y0, y1, z, o) => P('gap', id, [c + x0, c + x1, y0, y1], ZB + z, 1, { shade: 0, ...o });
    on('hood', -0.132, 0.132, 0.9255, 0.9905, 0.4290, { glow: true }); on('phname', -0.080, 0.110, 0.4305, 0.4775, 0.1556); on('lcd', -0.069, 0.085, 0.3630, 0.4070, 0.1489, { glow: true }); on('phline', -0.073, 0.165, 0.0510, 0.1130, 0.1556); on('phnum', -0.056, 0.006, -0.0180, 0.0060, 0.1556);
    for (let i = 0; i < 12; i++) { const x = -0.045 + (i % 3) * 0.040, y = 0.315 - Math.floor(i / 3) * 0.035; on('key' + i, x - 0.0148, x + 0.0148, y - 0.0124, y + 0.0124, 0.15615); } }
  S('gap', 'news', (u, k) => [-1.42 + 0.36 * u, GY + 0.1140 + 0.010 * u * u * k * k + 0.0012 * Math.sin(u * 7 + k * 4), -7.74 + 0.24 * k], { nu: 10, nv: 7 });
  P('gap', 'cats', [1.42, 1.72, 0.12, 0.52], ZB + 0.006, 1, { lift: [0, 0, 0.010, 0.020], wave: 0.003, n: [8, 10], seed: 2 }); P('gap', 'flyer', [-1.60, -1.30, 0.20, 0.60], ZB + 0.006, 1, { lift: [0, 0, 0.012, 0.004], wave: 0.002, n: [8, 10], seed: 5 });

  const out = {}; for (const k in sets) out[k] = Object.entries(sets[k]).map(([n, s]) => ({ n: 'ink' + n, mesh: s.mesh(G) })); return out;
}
// 布告欄的圖釘：紅色的塑膠頭
export const pins = (s, BOARD) => { const R = BOARD[1] - 0.03, T = BOARD[3] - 0.03, W = BOARD[1] - BOARD[0] - 0.06, H = T - BOARD[2] - 0.03; for (const [u, k, h] of [[0.345, 0.445, 0.590], [0.815, 0.195, 0.166], [0.805, 0.485, 0.166], [0.818, 0.775, 0.166]]) { const p = [R - u * W, T - k * H + h / 2 - 0.0155, ZW - 0.038]; blob(s, [p[0], p[1], p[2] - 0.004], [0.0062, 0.0062, 0.0040], [0.72, 0.16, 0.12], 8, 0, 12); blob(s, p, [0.0036, 0.0036, 0.0070], [0.72, 0.16, 0.12], 8, 0, 10); } };
