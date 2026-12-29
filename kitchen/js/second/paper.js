/* 3D 桌上那張點菜單、食譜本封面的標籤：紙的貼圖分成三塊
   左上：點菜單（紙條直著放），左下：封面標籤，右半邊：空白的內頁。名字寫上去以後，重畫一次就好 */
import { drawInk, INK } from './ink.js';
import { T, WORRY } from './story.js';

export function createPaper(W, HAND) {
  const RED = 'rgba(150,62,44,.92)'; let img = null, last = null;
  // 名字：手寫的就照筆畫畫，打字的就用手寫字體
  const name = (x, n, [a, b, w, h], pen) => { if (!n) return; if (n.ink) return drawInk(x, n.ink, [a, b, w, h], { pen }); x.save(); x.fillStyle = INK; x.textAlign = 'center'; x.textBaseline = 'middle'; let s = h * 0.86; x.font = `400 ${s}px ${HAND}`; s = Math.min(s, s * w / Math.max(1, x.measureText(n.text).width)); x.font = `400 ${s}px ${HAND}`; x.fillText(n.text, a + w / 2, b + h / 2 + s * 0.04); x.restore(); };
  // 點菜單：588 × 1024，上緣是撕線
  const form = (x, o) => {
    const L = 44, R = 544; x.strokeStyle = x.fillStyle = RED; x.textBaseline = 'middle'; x.textAlign = 'left'; x.font = '600 74px "Noto Serif TC",serif'; x.fillText(T.slip.head, L, 104); x.textAlign = 'right'; x.font = '600 58px "Noto Serif TC",serif'; x.fillText(T.slip.no, R - 8, 104); x.lineWidth = 3; x.strokeRect(R - 92, 62, 92, 82);
    const row = [176, 420, 560, 960]; x.lineWidth = 5; x.beginPath(); x.moveTo(L, row[0]); x.lineTo(R, row[0]); x.moveTo(L, row[3]); x.lineTo(R, row[3]); x.stroke(); x.lineWidth = 2.5; x.beginPath(); for (const y of [row[1], row[2]]) { x.moveTo(L, y); x.lineTo(R, y); } x.stroke(); x.textAlign = 'left'; x.font = '500 34px "Noto Sans TC",sans-serif'; x.fillText(T.slip.name, L + 4, 212); x.fillText(T.slip.birth, L + 4, 490); x.font = '500 29px "Noto Sans TC",sans-serif'; x.fillText(T.slip.worry, L + 4, 598);
    WORRY.slice(0, 5).forEach((w, i) => { const y = 662 + i * 58; x.lineWidth = 2.5; x.strokeRect(L + 6, y - 15, 30, 30); x.font = '400 26px "Noto Sans TC",sans-serif'; x.fillText(w.label || T.slip.other, L + 54, y + 1); if (o?.worry?.k === w.k) { x.save(); x.strokeStyle = INK; x.lineWidth = 6; x.lineCap = 'round'; x.beginPath(); x.moveTo(L + 8, y); x.lineTo(L + 20, y + 14); x.lineTo(L + 48, y - 26); x.stroke(); x.restore(); } });
    if (!o) return; name(x, o.name, [L + 60, 232, 390, 170]); x.save(); x.fillStyle = INK; x.font = `400 46px ${HAND}`; x.textAlign = 'right'; x.fillText(`${o.birth.y}.${o.birth.m}.${o.birth.d}`, R - 12, 492); x.restore();
  };
  // 封面標籤：印好的框和一條寫名字的線（名牌在貼圖上的範圍是 102–922 × 597–1169）
  const tag = (x) => {
    x.save(); x.strokeStyle = RED; x.lineWidth = 7; x.strokeRect(142, 636, 740, 494); x.lineWidth = 2.5; x.strokeRect(157, 651, 710, 464); x.globalAlpha = 0.7; x.lineWidth = 3; x.beginPath(); x.moveTo(214, 1068); x.lineTo(810, 1068); x.stroke();
    x.globalCompositeOperation = 'multiply'; for (const [a, b, r, k] of [[110, 600, 260, 0.20], [915, 1160, 330, 0.24], [900, 610, 170, 0.12], [330, 1150, 210, 0.10]]) { const g = x.createRadialGradient(a, b, 0, a, b, r); g.addColorStop(0, `rgba(150,112,62,${k * 2})`); g.addColorStop(1, 'rgba(150,112,62,0)'); x.globalAlpha = 1; x.fillStyle = g; x.fillRect(0, 588, 1024, 588); } x.restore();      // 舊了，角落泛黃
  };
  return {
    name,
    async paint(o, label) {
      const key = JSON.stringify([!!o, o?.name, o?.birth, o?.worry, label]); if (key === last) return; last = key; img ??= await W.G.loadImage('assets/t/slip_a.webp');
      const words = [T.slip.head, T.slip.no, T.slip.name, T.slip.birth, T.slip.worry, T.slip.other, ...WORRY.map((w) => w.label || '')].join(''); if (document.fonts?.load) await Promise.allSettled([document.fonts.load('600 60px "Noto Serif TC"', words), document.fonts.load('500 30px "Noto Sans TC"', words), document.fonts.load(`60px ${HAND}`, (o?.name?.text || '') + (label?.text || '') + '0123456789.')]);
      const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = 2048; c.height = 1176; x.drawImage(img, 0, 0, 128, 128, 0, 0, 1024, 588); x.drawImage(img, 40, 40, 80, 80, 0, 588, 1024, 588); x.drawImage(img, 40, 30, 80, 90, 1024, 0, 1024, 1176);
      x.save(); x.beginPath(); x.rect(0, 0, 1024, 588); x.clip(); x.translate(16, 588 + 9); x.rotate(-Math.PI / 2); form(x, o); x.restore(); tag(x); if (label) name(x, label, [190, 660, 640, 420], 0.05);
      const T3 = W.T, t = W.G.texImage(c, { srgb: true }); if (T3.slip.own) W.G.gl.deleteTexture(T3.slip.a); T3.slip = { a: t, n: T3.slip.n, own: 1 };
    },
  };
}
