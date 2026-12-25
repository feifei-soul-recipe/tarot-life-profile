/* 分享：一條連結（朋友打開會先聽到你敲門），和一張不透露結局的圖卡 */
import { T } from './story.js';
import { phrases } from './text.js';

const LIVE = /(^|\.)github\.io$/.test(location.hostname) || /^https?:$/.test(location.protocol) && !/claude|localhost|127\.0\.0\.1/.test(location.hostname);
export const isLive = LIVE;                                            // 預覽環境裡，朋友打不開連結

// 連結只帶兩件事：第幾句話，和你點燈的節奏（百分之一秒）。朋友聽到的三下，就是那個節奏
export const link = (i, k = [0, 0.52, 1.04]) => { const u = new URL(location.href); u.search = ''; u.hash = ['knock', i + 1, Math.round((k[1] - k[0]) * 100), Math.round((k[2] - k[1]) * 100)].join('-'); return u.href; };
export const incoming = (hash = location.hash) => { const m = /^#knock-(\d{1,2})(?:-(\d{1,3})-(\d{1,3}))?$/.exec(hash), text = m && T.knocks[m[1] - 1]; if (!text) return null; const gap = (v) => Math.min(1.35, Math.max(0.28, (v || 52) / 100)), a = gap(m[2]); return { text, knock: [0, a, a + gap(m[3])] }; };

export async function send(i, knock) {
  const url = link(i, knock), text = T.knocks[i];
  if (navigator.share && matchMedia('(pointer:coarse)').matches) { try { await navigator.share({ title: T.title, text: `「${text}」\n`, url }); return 'shared'; } catch (e) { if (e.name === 'AbortError') return 'cancel'; } }
  return copy(`「${text}」\n${url}`);
}
async function copy(s) {
  try { await navigator.clipboard.writeText(s); return 'copied'; } catch { /* 有些瀏覽器不給剪貼簿權限，改用選取複製 */ }
  const t = document.createElement('textarea'); t.value = s; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;left:-9999px;top:0'; document.body.append(t); t.select(); let ok = false; try { ok = document.execCommand('copy'); } catch { ok = false; } t.remove(); return ok ? 'copied' : 'manual';
}

const SERIF = '"Noto Serif TC","Songti TC","PMingLiU",serif', SANS = '"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif';
const KIN = '，。、？！：；」』）…', TURNED = /[「」『』（）…—～0-9A-Za-z]/;      // 不放在行首的標點；直排時要轉九十度的字
const paint = (x, c, y, size, ch) => { if (!TURNED.test(ch)) return x.fillText(ch, c, y); x.save(); x.translate(c, y - size * 0.02); x.rotate(Math.PI / 2); x.fillText(ch, 0, 0); x.restore(); };
// 直排：照標點換行，一行最多 n 個字
const columns = (text, n) => {
  const out = []; let s = [];
  for (const p of phrases(text)) { const w = [...p]; if (s.length + w.length <= n) { s.push(...w); continue; } if (s.length) out.push(s); s = []; for (const c of w) { if (s.length < n || KIN.includes(c)) s.push(c); else { out.push(s); s = [c]; } } }
  if (s.length) out.push(s); return out;
};

/* 圖卡：中間是那扇門，他的話寫在右邊，你的話寫在左邊，像門聯 */
export function card(photo, his, mine) {
  const W = 1080, H = 1350, c = document.createElement('canvas'), x = c.getContext('2d'); c.width = W; c.height = H; x.drawImage(photo, 0, 0, W, H);
  let g = x.createLinearGradient(0, 0, W, 0); for (const [k, a] of [[0, 0.80], [0.17, 0.62], [0.30, 0], [0.70, 0], [0.83, 0.62], [1, 0.80]]) g.addColorStop(k, `rgba(13,10,8,${a})`); x.fillStyle = g; x.fillRect(0, 0, W, H);
  g = x.createLinearGradient(0, H * 0.78, 0, H); g.addColorStop(0, 'rgba(13,10,8,0)'); g.addColorStop(0.62, 'rgba(13,10,8,.90)'); g.addColorStop(1, 'rgba(13,10,8,.96)'); x.fillStyle = g; x.fillRect(0, H * 0.78, W, H * 0.22);
  x.textBaseline = 'middle'; x.textAlign = 'center';
  // 從右往左排：第一行在最右邊
  const top = 128, write = (who, text, right, col) => {
    let size = 54, ls; for (;;) { ls = columns(text, Math.floor((H - top - 60 - 236) / (size * 1.17))); if (ls.length * size * 1.36 <= 196 || size <= 34) break; size -= 2; } const step = size * 1.36, first = right ? W - 104 + (ls.length - 1) * step * 0.34 : 104 + (ls.length - 1) * step * 0.66;
    x.fillStyle = col; x.font = `500 25px ${SANS}`; [...who].forEach((ch, i) => paint(x, first, top - 34 + i * 31, 25, ch)); const y0 = top - 34 + [...who].length * 31 + 34; x.fillStyle = '#F8F4EF'; x.font = `500 ${size}px ${SERIF}`; x.shadowColor = 'rgba(10,8,6,.9)'; x.shadowBlur = 16; ls.forEach((l, k) => l.forEach((ch, i) => paint(x, first - k * step, y0 + i * size * 1.17, size, ch))); x.shadowBlur = 0;
  };
  write(T.names.g, his, true, '#E6B4AB'); write(T.names.y, mine, false, '#B3CBD8');
  // 品牌的圓：右上角留一個缺口
  const cx = 84, cy = H - 76; x.strokeStyle = '#E6B4AB'; x.lineWidth = 3; x.lineCap = 'round'; x.beginPath(); x.arc(cx, cy, 18, -0.42, -0.42 + Math.PI * 2 - 0.62); x.stroke();
  x.textAlign = 'left'; x.fillStyle = 'rgba(248,244,239,.92)'; x.font = `500 28px ${SERIF}`; x.fillText('靈魂配方　' + T.title, cx + 38, cy + 1); x.textAlign = 'right'; x.fillStyle = 'rgba(248,244,239,.78)'; x.font = `400 26px ${SANS}`; x.fillText(T.cardAsk, W - 66, cy + 1); x.textAlign = 'left';
  return c;
}
