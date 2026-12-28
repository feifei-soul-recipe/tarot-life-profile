/* 旁邊的執行緒：進場以後才載的模型和圖片在這裡解開，走路的時候畫面才不會頓一下。主程式那一頭是 gl.js 的 aside() */
import { decodeModel } from './gl.js';

const ROWS = 256, paper = typeof OffscreenCanvas === 'function' ? new OffscreenCanvas(1, 1) : null, pen = paper?.getContext('2d', { willReadFrequently: true });
const open = (b) => createImageBitmap(b, { colorSpaceConversion: 'none' });
// 把一段資料包成一個只有這一段的 webp 檔
const webp = (kind, part) => {
  const n = part.length, h = new Uint8Array(20), v = new DataView(h.buffer); [...('RIFF    WEBP' + kind)].forEach((c, i) => { h[i] = c.charCodeAt(0); });
  v.setUint32(4, 12 + n + (n & 1), true); v.setUint32(16, n, true); return new Blob([h, part, new Uint8Array(n & 1)], { type: 'image/webp' });
};
/* 圖片解開以後交回去的是一排排的數字，不是圖片：Safari 把解好的圖從這裡交給主程式，內容會壞掉。
   貼圖的透明度不是透明，裡面放的是縫裡有多暗（書店裡是有多亮面），顏色和它都要原封不動，可是 Safari 會先把顏色乘上透明度，0 的地方顏色就不見了。
   所以帶透明度的 webp 先拆成兩張不透明的，各自解開再合起來。透明度在檔案裡本來就是一張圖，數字放在綠色，可是整張寫成全透明，照樣會不見；
   最前面插進 27 個位元（webp 規格的「預測 0 號」：每一點都加上不透明），就變成一張普通的圖。最上面一排和最左邊一排會跟著累加，解完再減回來 */
const picture = async (b, type) => {
  const u = new Uint8Array(b), v = new DataView(b), at = {}; if (/webp/.test(type)) for (let i = 12; i + 8 <= u.length;) { const n = v.getUint32(i + 4, true); at[String.fromCharCode(...u.subarray(i, i + 4))] = u.subarray(i + 8, i + 8 + n); i += 8 + n + (n & 1); }
  const X = at.VP8X, A = at.ALPH, how = A ? A[0] >> 2 & 3 : 0; let g = null;
  if (A) {
    if ((A[0] & 3) !== 1) throw 0; const s = A.subarray(1); g = new Uint8Array(9 + s.length); g[0] = 0x2f; new DataView(g.buffer).setUint32(1, (X[4] | X[5] << 8) | (X[7] | X[8] << 8) << 14, true); g.set([0xb9, 0x88, 0x88], 5);
    for (let i = 0; i <= s.length; i++) g[8 + i] = s[i] << 3 | s[i - 1] >> 5;
  }
  const [c, a] = await Promise.all([open(A ? webp('VP8 ', at['VP8 ']) : new Blob([b], { type })), g && open(webp('VP8L', g))]), w = c.width, h = c.height, r = w * 4; if (a && (a.width !== w || a.height !== h)) throw 0;
  const data = new Uint8Array(r * h), all = new Uint32Array(data.buffer); paper.width = w; paper.height = Math.min(h, ROWS); pen.imageSmoothingEnabled = false;
  for (let y = 0; y < h; y += ROWS) {                                          // 一次 256 排，不用多佔一整張的記憶體
    const n = Math.min(ROWS, h - y), o = y * w, read = (i) => { pen.drawImage(i, 0, y, w, n, 0, 0, w, n); return new Uint32Array(pen.getImageData(0, 0, w, n).data.buffer); };
    const p = read(c); if (a) { const q = read(a); for (let i = 0; i < p.length; i++) p[i] = (p[i] & 0xffffff) | (q[i] & 0xff00) << 16; } all.set(p, o);
  }
  c.close(); if (!a) return { width: w, height: h, data };
  a.close(); for (let i = r - 1; i > 3; i -= 4) data[i] -= data[i - 4]; for (let i = r * (h - 1) + 3; i > 3; i -= r) data[i] -= data[i - r];
  // 存檔的時候，透明度可能只記「跟旁邊差多少」：1 跟左邊比，2 跟上面比，3 兩邊一起比
  if (how) for (let y = 0, i = 3; y < h; y++) for (let x = 0; x < w; x++, i += 4) { const l = x ? data[i - 4] : 0, t = y ? data[i - r] : 0; data[i] += !x ? t : !y || how === 1 ? l : how === 2 ? t : Math.max(0, Math.min(255, l + t - data[i - r - 4])); }
  return { width: w, height: h, data };
};
const work = async (id, type, b) => {
  let out = null; const give = new Set();
  try {
    if (!b) throw 0; if (/^image/.test(type)) { out = await picture(b, type); give.add(out.data.buffer); }
    else { const j = JSON.parse(new TextDecoder().decode(b)), list = await decodeModel(j); out = { list, hair: j.hair || null }; for (const q of list) for (const k of ['P', 'N', 'U', 'C', 'S', 'L', 'I', 'J']) if (q[k]) give.add(q[k].buffer); }
  } catch { out = null; give.clear(); }                                      // 不行就回 null，主程式照原來的辦法再來一次
  postMessage({ id, out }, [...give]);
};
let last = Promise.resolve();                                                // 下載可以同時，解開一次一個，手機的記憶體才不會一下子衝高
onmessage = async ({ data: { id, type, url } }) => { let b = null; try { const r = await fetch(url); if (r.ok) b = await r.arrayBuffer(); } catch { /* 沒載到，也是回 null */ } last = last.then(() => work(id, type, b)); };
postMessage({ up: pen && typeof createImageBitmap === 'function' ? 2 : 1 });
