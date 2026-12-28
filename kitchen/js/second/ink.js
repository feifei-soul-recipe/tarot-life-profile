/* 墨水：手寫的筆畫、被湯氣暈開的字、鏡片上的霧。
   暈開的字是亂數畫出來的一團墨，不是把真的字糊掉，所以後面沒有藏任何文字。 */
export const INK = '#382a24';
const TAU = Math.PI * 2, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const rng = (s) => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

/* ---------- 手寫 ----------
   一筆是一串 [x, y, t]：x、y 以寫字格的高度為 1，t 是毫秒。快的地方細、慢的地方粗 */
export const bounds = (S) => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const s of S) for (const [x, y] of s) { a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } return a > c ? [0, 0, 0, 0] : [a, b, c, d]; };
const pens = (s) => { let w = 1; return s.map((p, i) => { if (i) { const q = s[i - 1], v = Math.hypot(p[0] - q[0], p[1] - q[1]) / Math.max(4, p[2] - q[2]) * 1000; w += ((1.28 - 0.62 * clamp(v / 5)) - w) * 0.35; } return w; }); };
function trace(x, s, [ox, oy, k], pen, color, upto = 1e9) {
  x.strokeStyle = x.fillStyle = color; x.lineCap = x.lineJoin = 'round'; const W = pens(s), P = (i) => [ox + s[i][0] * k, oy + s[i][1] * k];
  if (s.length < 3) { const [a, b] = P(0); x.beginPath(); x.arc(a, b, pen * 0.62, 0, TAU); x.fill(); return; }
  for (let i = 1; i < s.length && i <= upto; i++) { const a = P(i - 1), b = P(i), m = i > 1 ? [(P(i - 2)[0] + a[0]) / 2, (P(i - 2)[1] + a[1]) / 2] : a, n = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; x.lineWidth = pen * W[i]; x.beginPath(); x.moveTo(m[0], m[1]); x.quadraticCurveTo(a[0], a[1], i === s.length - 1 ? b[0] : n[0], i === s.length - 1 ? b[1] : n[1]); x.stroke(); }
}
// 把筆畫放進一個框裡：[x, y, 寬, 高]。只縮放、不變形；小小的一個字不會被放得太大
export function fitInk(S, [x, y, w, h], most = 1.5) { const [a, b, c, d] = bounds(S), k = Math.min(w / Math.max(0.05, c - a), h / Math.max(0.05, d - b), h * most); return [x + (w - (c - a) * k) / 2 - a * k, y + (h - (d - b) * k) / 2 - b * k, k]; }
export function drawInk(ctx, S, box, { pen = 0.055, color = INK, most, t = 1 } = {}) {
  const at = fitInk(S, box, most), n = S.reduce((v, s) => v + s.length, 0) * clamp(t); let k = 0; for (const s of S) { if (k >= n) break; trace(ctx, s, at, Math.max(1.2, at[2] * pen), color, n - k); k += s.length; }
}
/* 寫字的格子：手指、滑鼠、觸控筆都可以 */
export function pad(canvas, { onStroke = () => {}, onMove = () => {}, color = INK, strokes = [] } = {}) {
  const x = canvas.getContext('2d'); let S = strokes, now = null, id = null, W = 1, H = 1, d = 1;
  const pen = () => H * 0.046, draw = () => { x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, W, H); for (const s of S) trace(x, s, [0, 0, H], pen(), color); };
  const size = () => { const r = canvas.getBoundingClientRect(), z = canvas.offsetWidth / (r.width || 1); W = r.width * z; H = r.height * z; if (!W || !H) return; d = Math.min(3, devicePixelRatio || 1); canvas.width = Math.round(W * d); canvas.height = Math.round(H * d); draw(); };
  new ResizeObserver(size).observe(canvas); size();
  const at = (e) => { const r = canvas.getBoundingClientRect(); return [(e.clientX - r.left) / r.height, (e.clientY - r.top) / r.height, Math.round(e.timeStamp)]; };
  canvas.onpointerdown = (e) => { if (id != null) return; e.preventDefault(); id = e.pointerId; try { canvas.setPointerCapture(id); } catch { /* 有的瀏覽器不給抓，沒關係 */ } now = [at(e)]; S.push(now); draw(); onStroke('down'); };
  canvas.onpointermove = (e) => { if (e.pointerId !== id || !now) return; for (const c of e.getCoalescedEvents?.() || [e]) { const p = at(c), q = now[now.length - 1]; if (Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.012) continue; now.push(p); } draw(); onMove(); };
  const up = (e) => { if (e.pointerId !== id) return; id = null; now = null; onStroke('up'); }; canvas.onpointerup = canvas.onpointercancel = up;
  return { get strokes() { return S; }, get empty() { return !S.length || S.reduce((n, s) => n + s.length, 0) < 4; }, clear() { S.length = 0; draw(); onStroke('clear'); }, draw };
}
// 存起來之前先瘦身：座標留三位小數，點太密的地方拿掉一些
export const pack = (S) => S.map((s) => s.filter((p, i) => i === 0 || i === s.length - 1 || s.length < 60 || i % 2 === 0).map(([x, y, t]) => [+x.toFixed(3), +y.toFixed(3), t - s[0][2]]));

/* ---------- 被湯打濕的一頁 ----------
   「字」是亂數畫出來的筆畫，不是把真的字糊掉，所以後面沒有藏任何文字。
   cells：每個字的位置 [{ x, y, w, fs }]，左上角、寬、字級，單位是畫面的點 */
// 筆畫的零件（一筆四個數：從哪裡到哪裡，字寬字高各 100）。左右或上下隨便配，看起來像字，但唸不出來
const PART = {
  left: [[30, 4, 6, 40, 19, 28, 19, 98], [10, 12, 22, 24, 4, 38, 16, 48, 4, 94, 26, 62], [2, 32, 38, 28, 20, 4, 20, 98, 18, 36, 2, 70], [6, 30, 7, 74, 6, 30, 34, 28, 34, 28, 32, 72, 7, 72, 32, 70]],
  right: [[44, 24, 98, 20, 42, 50, 100, 46, 71, 4, 71, 98, 54, 66, 62, 78], [46, 16, 95, 13, 72, 15, 48, 56, 58, 44, 92, 42, 92, 42, 56, 97, 62, 62, 96, 96], [48, 12, 49, 50, 48, 12, 94, 10, 94, 10, 92, 48, 49, 48, 92, 46, 68, 48, 46, 96, 78, 48, 80, 88, 80, 88, 99, 84], [42, 30, 99, 25, 70, 4, 44, 62, 56, 52, 92, 49, 57, 72, 90, 70, 56, 52, 57, 96, 92, 49, 90, 95]],
  top: [[50, 2, 50, 14, 10, 18, 8, 34, 10, 18, 92, 16, 92, 16, 86, 32], [6, 16, 94, 13, 32, 4, 34, 26, 68, 2, 64, 25], [22, 6, 30, 18, 76, 3, 64, 17, 10, 26, 90, 23]],
  under: [[14, 66, 8, 86, 34, 58, 38, 90, 38, 90, 76, 86, 54, 56, 60, 68, 84, 62, 92, 76, 28, 44, 74, 41], [22, 44, 24, 96, 22, 44, 80, 41, 80, 41, 78, 95, 24, 68, 78, 66, 24, 94, 78, 92], [6, 48, 94, 44, 46, 34, 10, 96, 52, 48, 92, 95, 34, 72, 64, 70], [18, 44, 84, 41, 12, 66, 90, 62, 4, 94, 97, 91, 38, 36, 40, 92, 62, 34, 60, 91]],
};
export function scrawl(cells, seed) {
  const R = rng(seed * 7919 + 13), S = [], any = (a) => a[Math.floor(R() * a.length)];
  for (const { x: left, y: top, w: wide, fs } of cells) {
    const w = wide * (0.80 + R() * 0.08), h = fs * (0.80 + R() * 0.10), x = left + (wide - w) / 2, y = top + fs * (0.06 + (R() - 0.5) * 0.06), T = fs * (0.050 + R() * 0.016), j = () => (R() - 0.5) * 6, put = (P) => { for (let i = 0; i < P.length; i += 4) { const a = x + w * (P[i] + j()) / 100, b = y + h * (P[i + 1] + j()) / 100, c = x + w * (P[i + 2] + j()) / 100, d = y + h * (P[i + 3] + j()) / 100; S.push([a, b, (a + c) / 2 + (R() - 0.5) * fs * 0.09, (b + d) / 2 + (R() - 0.5) * fs * 0.09, c, d, T]); } };
    if (R() < 0.6) { put(any(PART.left)); put(any(PART.right)); } else { put(any(PART.top)); put(any(PART.under)); }
  }
  return S;
}
export function sketch(x, S, color = INK) { x.strokeStyle = color; x.lineCap = 'round'; for (const [a, b, c, d, e, f, t] of S) { x.lineWidth = t; x.beginPath(); x.moveTo(a, b); x.quadraticCurveTo(c, d, e, f); x.stroke(); } }
/* 一大灘湯：從每一段墨的位置往外積，行和行之間連成一片，邊緣留一圈一圈的水痕；墨在水裡化開，順著往下流。
   要算很多點，所以寫成一段一段的（每個 yield 都可以停下來讓畫面先動）。最後給的 at(x, y) 是那一點有多濕：0 乾、1 濕、2 連墨都化開了 */
export function* soak(cells, S, seed, page) {
  const R = rng(seed * 104729 + 7), Z = 1.5, em = cells[0].fs, runs = []; for (const c of cells) { const l = runs[runs.length - 1]; if (l && Math.abs(l.y - c.y) < em * 0.5 && c.x > l.x && c.x - l.x - l.w < em * 0.6) l.w = c.x + c.w - l.x; else runs.push({ ...c }); }
  const X = Math.max(0, Math.min(...runs.map((r) => r.x)) - em * 3.2), Y = Math.max(0, runs[0].y - em * 2.8), X1 = Math.min(page.w, Math.max(...runs.map((r) => r.x + r.w)) + em * 3.2), Y1 = Math.min(page.h, runs[runs.length - 1].y + em * 5.2), W = Math.round((X1 - X) * Z), H = Math.round((Y1 - Y) * Z), F = em * Z, u = F / 36, make = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const blur = (a, r) => { r = Math.max(1, Math.round(r * u)); const t = new Float32Array(a.length), o = new Float32Array(a.length), n = 2 * r + 1; for (let y = 0; y < H; y++) { let s = 0; for (let x = -r; x < W + r; x++) { if (x + r < W && x + r >= 0) s += a[y * W + x + r]; if (x - r - 1 >= 0) s -= a[y * W + x - r - 1]; if (x >= 0 && x < W) t[y * W + x] = s / n; } } for (let x = 0; x < W; x++) { let s = 0; for (let y = -r; y < H + r; y++) { if (y + r < H && y + r >= 0) s += t[(y + r) * W + x]; if (y - r - 1 >= 0) s -= t[(y - r - 1) * W + x]; if (y >= 0 && y < H) o[y * W + x] = s / n; } } return o; };
  const grain = (cell) => { cell *= u; const gx = Math.ceil(W / cell) + 2, gy = Math.ceil(H / cell) + 2, G = Float32Array.from({ length: gx * gy }, R); return (x, y) => { const a = x / cell, b = y / cell, i = Math.min(gx - 2, Math.floor(a)), j = Math.min(gy - 2, Math.floor(b)), p = Math.min(1, a - i), q = Math.min(1, b - j), s = p * p * (3 - 2 * p), t = q * q * (3 - 2 * q), k = j * gx + i; return (G[k] * (1 - s) + G[k + 1] * s) * (1 - t) + (G[k + gx] * (1 - s) + G[k + gx + 1] * s) * t; }; }, n1 = grain(17), n2 = grain(58), n3 = grain(140), vein = grain(9);
  // 墨：同一份筆畫，留一點影子、化開一圈、再往外滲得很淡
  const c0 = make(), f = c0.getContext('2d', { willReadFrequently: true }); f.setTransform(Z, 0, 0, Z, -X * Z, -Y * Z); sketch(f, S, '#000'); const src = f.getImageData(0, 0, W, H).data, D = new Float32Array(W * H); for (let i = 0; i < D.length; i++) D[i] = src[i * 4 + 3] / 255; yield;
  let near = blur(D, 2); yield; near = blur(near, 2); yield; let mid = blur(D, 11); yield; mid = blur(mid, 9); yield; let far = blur(D, 18); yield; far = blur(far, 15); yield; far = blur(far, 12); yield;
  const run = new Float32Array(W * H); for (let x = 0; x < W; x++) { const k = Math.exp(-1 / ((10 + 46 * Math.max(0, vein(x, 40 * u) * 0.55 + n2(x, 90 * u) * 0.6 - 0.28)) * u)); let s = 0; for (let y = 0; y < H; y++) { const i = y * W + x; s = Math.max(s * k, mid[i]); run[i] = s; } } yield;
  // 水：每一段墨一排小水窪，段和段之間再補幾窪，最後一窪往下掛
  const B = runs.map((r) => ({ x: (r.x - X) * Z, y: (r.y - Y) * Z, w: r.w * Z })), pool = []; for (const b of B) for (let i = 0, n = Math.max(2, Math.round(b.w / F / 1.1)); i < n; i++) pool.push([b.x + b.w * (i + 0.5) / n + (R() - 0.5) * F * 0.5, b.y + F * (0.62 + R() * 0.75), F * (1.25 + R() * 0.55), F * (0.95 + R() * 0.75)]);
  for (let i = 1; i < B.length; i++) { const p = B[i - 1], q = B[i], a = p.x + p.w * 0.4, b = q.x + q.w * 0.4; for (let k = 1, n = Math.max(3, Math.ceil(Math.hypot(b - a, q.y - p.y) / F / 1.15)); k < n; k++) pool.push([a + (b - a) * k / n + (R() - 0.5) * F * 1.2, p.y + (q.y - p.y) * k / n + F * (0.45 + R() * 0.4), F * (1.5 + R() * 0.9), F * (1.1 + R() * 0.6)]); } { const z = B[B.length - 1]; pool.push([z.x + z.w * 0.7, z.y + F * 2.1, F * 1.5, F * 1.1]); }
  let Q = new Float32Array(W * H); for (let y = 0; y < H; y += 3) { for (let x = 0; x < W; x += 3) { let q = 0; for (const [a, b, rx, ry] of pool) q += Math.exp(-(((x - a) / rx) ** 2 + ((y - b) / ry) ** 2) * 1.2); q = Math.min(1.5, q) * (0.66 + 0.40 * n2(x, y) + 0.18 * n1(x, y) + 0.26 * n3(x, y)); for (let j = y; j < y + 3 && j < H; j++) for (let i = x; i < x + 3 && i < W; i++) Q[j * W + i] = q; } if (y % 48 === 0) yield; } Q = blur(Q, 3); yield;
  // 上色：湯是黃褐色，墨的外圍偏藍灰，中間最深。先算紙會被染暗多少，再換成一層半透明的顏色，不必靠混色模式
  const out = make(), o = out.getContext('2d'), I = o.createImageData(W, H), d = I.data, bell = (v, m, s) => Math.exp(-(((v - m) / s) ** 2));
  for (let y = 0; y < H; y++) { for (let x = 0; x < W; x++) {
    const i = y * W + x, q = Q[i]; if (q < 0.36 && mid[i] < 0.004) continue; const n = n1(x, y), m = n2(x, y), wash = clamp((q - 0.40) / 0.05), tide = bell(q, 0.425, 0.018) * 0.9 + bell(q, 0.60, 0.022) * 0.42 * m + bell(q, 0.82, 0.03) * 0.2, soup = wash * (0.10 + 0.10 * m) + tide * (0.24 + 0.2 * n), fade = clamp(0.18 + 1.25 * m * (0.55 + 0.7 * n));
    const ink = clamp((near[i] * 0.52 * clamp(1.5 - 1.5 * m) + mid[i] * 1.15) * fade + run[i] * 0.62 * (0.25 + 0.9 * m) * (0.5 + 0.7 * n) * wash), halo = clamp(far[i] * 2.1) * wash * 0.40, r = (1 - soup * 0.34) * (1 - ink * 0.80) * (1 - halo * 0.62), g = (1 - soup * 0.62) * (1 - ink * 0.84) * (1 - halo * 0.52), b = (1 - soup * 1.05) * (1 - ink * 0.82) * (1 - halo * 0.36), lo = Math.min(r, g, b), a = 1 - lo; if (a < 0.004) continue;
    d[i * 4] = 241 * (r - lo) / a; d[i * 4 + 1] = 231 * (g - lo) / a; d[i * 4 + 2] = 211 * (b - lo) / a; d[i * 4 + 3] = a * 255 + ((x * 73 + y * 151) % 17) / 17;
  } if (y % 24 === 0) yield; }
  o.putImageData(I, 0, 0);
  return { canvas: out, x: X, y: Y, w: W / Z, h: H / Z, at: (x, y) => { const a = Math.round((x - X) * Z), b = Math.round((y - Y) * Z); if (a < 0 || b < 0 || a >= W || b >= H) return 0; const i = b * W + a; return Q[i] < 0.425 ? 0 : far[i] > 0.055 || Q[i] > 0.95 ? 2 : 1; } };
}

/* ---------- 眼前的霧：手指擦得掉 ---------- */
export function mist(host, { reduced = false, onWipe = () => {} } = {}) {
  const c = document.createElement('canvas'), x = c.getContext('2d'); c.className = 'mist'; c.setAttribute('aria-hidden', 'true'); host.append(c); let W = 0, H = 0, d = 1, last = null, wiped = 0, live = true, drops = [], raf = 0, prev = 0, touched = false;
  const R = rng(20260217), puff = (r) => { const p = document.createElement('canvas'); p.width = p.height = r * 2; const q = p.getContext('2d'), g = q.createRadialGradient(r, r, 0, r, r, r); g.addColorStop(0, 'rgba(226,216,200,.50)'); g.addColorStop(0.5, 'rgba(222,211,194,.22)'); g.addColorStop(1, 'rgba(218,206,188,0)'); q.fillStyle = g; q.fillRect(0, 0, r * 2, r * 2); return p; };
  const fog = () => {
    const r = c.getBoundingClientRect(); W = r.width; H = r.height; if (!W || !H) return; d = Math.min(2, devicePixelRatio || 1); c.width = W * d; c.height = H * d; x.setTransform(d, 0, 0, d, 0, 0); x.globalCompositeOperation = 'source-over';
    x.fillStyle = 'rgba(190,178,162,.80)'; x.fillRect(0, 0, W, H); const p = puff(128); for (let i = 0; i < 64; i++) { const s = 0.6 + R() * 2.0; x.globalAlpha = 0.25 + R() * 0.55; x.drawImage(p, R() * W - 128 * s, (0.08 + R() * 0.96) * H - 128 * s, 256 * s, 256 * s); } x.globalAlpha = 1;
    x.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 9; i++) { const s = 0.5 + R() * 1.1; x.globalAlpha = 0.10 + R() * 0.16; x.drawImage(p, R() * W - 128 * s, R() * H * 0.5 - 128 * s, 256 * s, 256 * s); } x.globalAlpha = 1; { const g = x.createLinearGradient(0, 0, 0, H * 0.16); g.addColorStop(0, 'rgba(0,0,0,.42)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H * 0.16); } x.globalCompositeOperation = 'source-over';
    for (let i = 0, n = W * H / 330; i < n; i++) { const a = R() * W, b = R() * H, q = 0.4 + R() ** 4 * 2.7; x.fillStyle = `rgba(96,80,68,${0.10 + R() * 0.16})`; x.beginPath(); x.arc(a, b, q, 0, TAU); x.fill(); x.fillStyle = 'rgba(255,248,234,.34)'; x.beginPath(); x.arc(a - q * 0.3, b - q * 0.35, q * 0.42, 0, TAU); x.fill(); }
  };
  fog(); const tip = 44, soft = document.createElement('canvas'); soft.width = soft.height = tip * 2; { const q = soft.getContext('2d'), g = q.createRadialGradient(tip, tip, tip * 0.45, tip, tip, tip); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(0.72, 'rgba(0,0,0,.82)'); g.addColorStop(1, 'rgba(0,0,0,0)'); q.fillStyle = g; q.fillRect(0, 0, tip * 2, tip * 2); }
  const rub = (a, b) => { const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 9)); x.globalCompositeOperation = 'destination-out'; for (let i = 1; i <= n; i++) x.drawImage(soft, a[0] + (b[0] - a[0]) * i / n - tip, a[1] + (b[1] - a[1]) * i / n - tip); x.globalCompositeOperation = 'source-over'; wiped += Math.hypot(b[0] - a[0], b[1] - a[1]) * tip * 1.5 / (W * H); };
  // 擦過的地方，下緣會有水珠往下流
  const run = (t) => { raf = requestAnimationFrame(run); const dt = Math.min(0.05, (t - prev) / 1000); prev = t; for (const q of drops) { if (q.y > q.end) continue; const y0 = q.y; q.v += (90 + 160 * Math.sin(t / 170 + q.s) - q.v * 1.6) * dt; q.y += Math.max(6, q.v) * dt; x.globalCompositeOperation = 'destination-out'; x.lineCap = 'round'; x.lineWidth = q.r * 1.5; x.beginPath(); x.moveTo(q.x, y0 - 1); x.lineTo(q.x + Math.sin(q.y / 19 + q.s) * 0.7, q.y); x.stroke(); x.globalCompositeOperation = 'source-over'; } };
  if (!reduced) raf = requestAnimationFrame(run); const pt = (e) => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  c.onpointerdown = (e) => { e.preventDefault(); try { c.setPointerCapture(e.pointerId); } catch { /* 沒關係 */ } last = pt(e); rub([last[0] - 1, last[1]], last); touched = true; onWipe(wiped); };
  c.onpointermove = (e) => { if (!last) return; const p = pt(e); rub(last, p); if (!reduced && drops.length < 9 && Math.random() < 0.05) drops.push({ x: p[0] + (Math.random() - 0.5) * tip, y: p[1] + tip * 0.8, end: Math.min(H, p[1] + 80 + Math.random() * 240), v: 20, r: 1.6 + Math.random() * 1.8, s: Math.random() * 9 }); last = p; onWipe(wiped); };
  c.onpointerup = c.onpointercancel = () => { last = null; };
  return { el: c, get wiped() { return wiped; }, get touched() { return touched; }, clear(sec = 1.4) { if (!live) return; live = false; c.style.transition = `opacity ${reduced ? 0.01 : sec}s`; c.style.opacity = 0; c.style.pointerEvents = 'none'; setTimeout(() => { cancelAnimationFrame(raf); c.remove(); }, sec * 1000 + 80); } };
}
