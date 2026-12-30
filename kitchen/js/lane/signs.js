/* 還留在網頁上畫的兩樣：樓上亮著的窗，還有販賣機掉出來的那一罐（選了哪一種心情才知道要寫什麼，字的內容在 story.js 的 signs）。
   其他印在東西上的字：門牌、海報、標籤、招牌，都印好在圖裡了（ink.js） */
import { T } from './story.js';

export const PANE = [0.003, 0.003, 0.997, 0.997];

export function paintSigns(G, { HAND }) {
  const serif = '"Noto Serif TC",serif', sans = '"Noto Sans TC",sans-serif', S = T.signs, tex = {};
  const paint = (w, h, f, o) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.textAlign = 'center'; x.textBaseline = 'middle'; f(x, w, h); return G.texImage(c, { wrap: false, ...o }); };
  const text = (x, font, col, s, a, b) => { x.font = font; x.fillStyle = col; x.fillText(s, a, b); }, down = (x, font, col, s, a, b, step) => [...s].forEach((c, i) => text(x, font, col, c, a, b + i * step));
  // 亮著的窗：兩邊的窗簾、裡面一點點東西的影子；顏色在模型上染
  tex.pane = paint(512, 512, (x, w, h) => { const g = x.createRadialGradient(290, 170, 20, 256, 250, 380); g.addColorStop(0, '#fffaf0'); g.addColorStop(0.45, '#cfc6b8'); g.addColorStop(1, '#77706a'); x.fillStyle = g; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(40,30,26,.40)'; x.fillRect(150, 372, 230, 12); for (const [a, b, c] of [[172, 318, 34], [214, 336, 26], [262, 300, 30], [312, 330, 40]]) x.fillRect(a, b, c, 372 - b); x.beginPath(); x.moveTo(290, 0); x.lineTo(290, 96); x.strokeStyle = 'rgba(40,30,26,.55)'; x.lineWidth = 5; x.stroke(); x.beginPath(); x.moveTo(246, 140); x.lineTo(268, 96); x.lineTo(312, 96); x.lineTo(334, 140); x.closePath(); x.fillStyle = 'rgba(60,44,36,.60)'; x.fill(); for (const [x0, x1] of [[0, 138], [392, 512]]) for (let i = x0; i < x1; i++) { const k = 0.5 + 0.5 * Math.sin((i - x0) * 0.21 + Math.sin(i * 0.05) * 1.6); x.fillStyle = `rgba(${118 + 70 * k},${104 + 62 * k},${92 + 54 * k},.94)`; x.fillRect(i, 0, 1, h); } });
  const cols = [['#7d6a8c', '#574566'], ['#3e5a78', '#263c55'], ['#6f8f54', '#4a6636'], ['#c06a4a', '#8f4229'], ['#b99a4a', '#86692a', '#7a5e22']], warm = [['#efe0c2', '#c9ad7c', '#7f6434'], ['#d6604a', '#a33d2b'], ['#f0b3ac', '#cf7f78', '#a14a45'], ['#f2b854', '#c98a2e', '#8c5a12'], ['#a5d0d4', '#639aa3', '#35707b']];      // 上排是冰的，下排是溫的。[罐身, 深一點的框, 小字（框的顏色太淡，字會看不清楚的才寫）]
  // 掉出來的那一罐：罐身攤開是一整圈，四分之一的地方是正面，四分之三的地方是背面。hot 是下面那排溫的，flip 是字反過來的那一圈
  tex.can = (i, hot, line, flip) => {
    const [col, deep, fine = deep] = (hot ? warm : cols)[i], name = [...(hot ? S.warm : S.feel)[i]], W = 1536, H = 1322, ink = '#2b211c', cream = '#f3ead8', [one, ...rows] = S.can[hot ? 'warm' : 'cold'];
    const a = paint(W, H, (x) => {
      x.fillStyle = col; x.fillRect(0, 0, W, H); const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(255,255,255,.07)'); g.addColorStop(0.5, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,0,0,.16)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
      x.fillStyle = deep; x.fillRect(0, 0, W, 92); x.fillRect(0, H - 124, W, 124); x.fillStyle = 'rgba(250,244,232,.88)'; x.fillRect(0, 106, W, 11); x.fillRect(0, H - 150, W, 11); x.fillStyle = 'rgba(250,244,232,.34)'; x.fillRect(0, 126, W, 3); x.fillRect(0, H - 160, W, 3);
      const side = (cx, f) => { x.save(); x.translate(cx, 0); if (flip) x.scale(-1, 1); f(); x.restore(); }, card = (w, y, h, r) => { x.fillStyle = cream; x.beginPath(); x.roundRect(-w / 2, y, w, h, r); x.fill(); x.strokeStyle = deep; x.lineWidth = 8; x.beginPath(); x.roundRect(-w / 2 + 18, y + 18, w - 36, h - 36, r - 16); x.stroke(); x.lineWidth = 2; x.beginPath(); x.roundRect(-w / 2 + 32, y + 32, w - 64, h - 64, r - 28); x.stroke(); };
      // 正面：跟櫥窗裡的一樣，近看多一行小字
      side(W / 4, () => { card(318, 178, 960, 159); const n = name.length, st = Math.min(226, 660 / n), f = Math.min(210, st * 0.96); name.forEach((c, k) => text(x, `700 ${f}px ${serif}`, ink, c, 0, 610 + (k - (n - 1) / 2) * st)); text(x, `500 38px ${sans}`, fine, one, 0, 1010); });
      // 背面：上面一句話，下面是小字和條碼
      side(W * 3 / 4, () => {
        card(470, 178, 960, 60); const L = line.replace(/^.*：/, '').split(/[，。｜]/).filter(Boolean), end = Math.max(...L.map((l, k) => k * 0.42 + (l.length - 1) * 1.06 + 0.5)), f = Math.min(L.length > 2 ? 90 : 100, 542 / end), wd = Math.min(f * 1.36, 345 / L.length);        // end：最低的那個字到哪裡（用字的大小當單位），不能碰到下面那條線
        L.forEach((l, k) => down(x, `400 ${f}px ${HAND}`, ink, l, ((L.length - 1) / 2 - k) * wd, 288 + k * f * 0.42, f * 1.06));
        x.fillStyle = deep; x.globalAlpha = 0.5; x.fillRect(-150, 866, 300, 2); x.globalAlpha = 1; x.textAlign = 'left'; [[S.can.name, name.join('')], ...rows].forEach(([k, v], j) => { text(x, `500 26px ${sans}`, fine, k, -150, 898 + j * 36); text(x, `400 26px ${sans}`, ink, v, -32, 898 + j * 36); }); x.textAlign = 'center';
        x.fillStyle = ink; for (let k = 0, q = -150; q < -10; k++) { const w = 2 + (k * 7 + i * 3) % 5; if (k % 2 === 0) x.fillRect(q, 1036, w, 50); q += w + (k % 3 === 1 ? 2 : 0); } text(x, `400 24px ${sans}`, ink, '0217 0022', 76, 1062);
      });
      for (let k = 0; k < 130; k++) { x.fillStyle = `rgba(${k % 4 ? '255,250,240' : '30,20,14'},${0.05 + (k * 31 % 10) / 80})`; x.fillRect((k * 7919) % W, (k * 104729) % H, 1 + k % 7, 1 + k % 2); }        // 碰來碰去留下的小刮痕
    }, { srgb: true, wrap: true });
    // 冰的罐子有水珠：每一顆都鼓起來。藍色是粗糙度，水珠比印刷亮
    const w = 1024, h = 881, n = document.createElement('canvas'); n.width = w; n.height = h; const y = n.getContext('2d'), I = y.createImageData(w, h), d = I.data; for (let k = 0; k < d.length; k += 4) { d[k] = d[k + 1] = 128; d[k + 2] = 104; d[k + 3] = 255; }
    if (!hot) { let sd = 7 + i * 131; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let k = 0; k < 1500; k++) { const r = 1.6 + 7.2 * rnd() ** 5 + 1.2 * rnd(), cx = rnd() * w, cy = 40 + rnd() * (h - 90), e = 0.86 + 0.40 * rnd(); for (let v = Math.max(0, Math.floor(cy - r * 1.3)); v <= Math.min(h - 1, cy + r * 1.3); v++) for (let u = Math.floor(cx - r); u <= cx + r; u++) { const a1 = (u - cx) / r, b1 = (v - cy) / (r * e), l = a1 * a1 + b1 * b1; if (l > 1) continue; const o = (v * w + (u + w) % w) * 4, s = 118 * Math.min(1, l * 1.25); d[o] = 128 + a1 * s; d[o + 1] = 128 + b1 * s; d[o + 2] = 26; } } }
    y.putImageData(I, 0, 0); return { a, n: G.texImage(n) };
  };
  // 鋁：很細的髮絲紋，藍色是粗糙度
  tex.alu = () => { const f = (c, v) => paint(256, 256, (x) => { x.fillStyle = c; x.fillRect(0, 0, 256, 256); for (let k = 0; k < 900; k++) { x.fillStyle = v(k); x.fillRect((k * 7919) % 256, (k * 104729) % 256, 14 + k * 13 % 70, 1); } }, { srgb: c[1] === 'd', wrap: true }); return { a: f('#d9dcdd', (k) => `rgba(${k % 2 ? '255,255,255' : '120,126,130'},.10)`), n: f('#80805e', (k) => `rgba(128,${k % 2 ? 140 : 116},${k % 3 ? 112 : 78},.30)`) }; };
  return tex;
}
