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

/* ---------- 被湯氣暈開的字 ----------
   先亂畫幾個像字又不是字的筆畫，再讓墨水往外化開，邊緣留一圈水痕 */
export function blot(chars, seed, size = 40) {
  const R = rng(seed * 7919 + 13), W = Math.round(size * (chars + 0.9)), H = Math.round(size * 2), make = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; }, fresh = make(), wet = make(), f = fresh.getContext('2d'), w = wet.getContext('2d');
  f.strokeStyle = INK; f.lineCap = 'round'; const line = (a, b, c, d, t) => { f.lineWidth = t; f.beginPath(); f.moveTo(a, b); f.quadraticCurveTo((a + c) / 2 + (R() - 0.5) * size * 0.10, (b + d) / 2 + (R() - 0.5) * size * 0.10, c, d); f.stroke(); };
  for (let i = 0; i < chars; i++) {
    const x = size * (0.45 + i + (R() - 0.5) * 0.12), y = size * (0.52 + (R() - 0.5) * 0.10), s = size * (0.82 + R() * 0.12), L = () => x + s * (0.08 + R() * 0.18), Rr = () => x + s * (0.72 + R() * 0.2), T = size * 0.075, n = 3 + Math.floor(R() * 3);
    for (let k = 0; k < n; k++) { const yy = y + s * (0.12 + (k + R() * 0.5) / n * 0.8); line(L(), yy, Rr(), yy - s * 0.04, T); }
    for (let k = 0, m = 1 + Math.floor(R() * 2); k < m; k++) { const xx = x + s * (0.25 + R() * 0.5); line(xx, y + s * R() * 0.25, xx + s * (R() - 0.5) * 0.12, y + s * (0.7 + R() * 0.28), T); }
    if (R() < 0.7) line(x + s * 0.5, y + s * (0.35 + R() * 0.2), x + s * 0.08, y + s * 0.95, T); if (R() < 0.6) line(x + s * 0.5, y + s * (0.4 + R() * 0.2), x + s * 0.94, y + s * 0.93, T);
  }
  // 墨的濃度：模糊兩次（細的留住筆畫的影子，粗的往外化開）
  const src = f.getImageData(0, 0, W, H).data, D = new Float32Array(W * H); for (let i = 0; i < D.length; i++) D[i] = src[i * 4 + 3] / 255;
  const blur = (a, r) => { const t = new Float32Array(a.length), o = new Float32Array(a.length), n = 2 * r + 1; for (let y = 0; y < H; y++) { let s = 0; for (let x = -r; x < W + r; x++) { s += x + r < W && x + r >= 0 ? a[y * W + x + r] : 0; if (x - r - 1 >= 0) s -= a[y * W + x - r - 1]; if (x >= 0 && x < W) t[y * W + x] = s / n; } } for (let x = 0; x < W; x++) { let s = 0; for (let y = -r; y < H + r; y++) { s += y + r < H && y + r >= 0 ? t[(y + r) * W + x] : 0; if (y - r - 1 >= 0) s -= t[(y - r - 1) * W + x]; if (y >= 0 && y < H) o[y * W + x] = s / n; } } return o; };
  const k = size / 40, near = blur(blur(D, Math.round(3 * k)), Math.round(3 * k)), far = blur(blur(blur(D, Math.round(6 * k)), Math.round(5 * k)), Math.round(4 * k));
  // 紙的纖維讓水走得不平均
  const cell = 9 * k, gx = Math.ceil(W / cell) + 2, gy = Math.ceil(H / cell) + 2, G = Float32Array.from({ length: gx * gy }, R), noise = (x, y) => { const a = x / cell, b = y / cell, i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v), g = (p, q) => G[(j + q) * gx + i + p]; return (g(0, 0) * (1 - s) + g(1, 0) * s) * (1 - t) + (g(0, 1) * (1 - s) + g(1, 1) * s) * t; };
  // 水漬：幾灘水連成一片，比字大一圈；墨在裡面有的地方濃、有的地方被沖淡
  const wells = Math.ceil(chars * 0.9) + 1, pool = Array.from({ length: wells }, (_, i) => [size * (0.55 + (i + R() * 0.6) / wells * (chars - 0.1)), size * (0.98 + (R() - 0.5) * 0.30), size * (0.60 + R() * 0.34), size * (0.46 + R() * 0.24)]), slow = (x, y) => noise(x * 0.36 + 3 * cell * 0.36, y * 0.36 + cell * 0.2);
  const out = w.createImageData(W, H), o = out.data; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = y * W + x, n = noise(x, y), m = slow(x, y); let q = 0; for (const [a, b, rx, ry] of pool) { const d = ((x - a) / rx) ** 2 + ((y - b) / ry) ** 2; q += Math.exp(-d * 1.5); } q = Math.min(1.4, q) * (0.62 + 0.76 * n);
    const wash = clamp((q - 0.30) / 0.10), tide = Math.exp(-(((q - 0.335) / 0.040) ** 2)), v = far[i] * (0.45 + 1.15 * n), rim = Math.exp(-(((v - 0.062) / 0.018) ** 2)), inside = clamp((v - 0.050) / 0.10), thin = 0.45 + 0.85 * m, edge = Math.min(1, x / (4 * k), y / (4 * k), (W - 1 - x) / (4 * k), (H - 1 - y) / (4 * k));
    const ink = inside * (0.14 + 1.0 * far[i] * (0.6 + 0.8 * n) + 0.42 * near[i] * near[i]) * thin + 0.13 * rim, a = clamp(ink + (1 - ink) * (0.115 * wash + 0.15 * tide) + (R() - 0.5) * 0.012) * edge, c = clamp(ink * 2.2); o[i * 4] = 60 + 62 * (1 - c); o[i * 4 + 1] = 47 + 48 * (1 - c); o[i * 4 + 2] = 45 + 32 * (1 - c); o[i * 4 + 3] = a * 255;
  } w.putImageData(out, 0, 0); return { fresh, wet, w: chars + 0.9 };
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
