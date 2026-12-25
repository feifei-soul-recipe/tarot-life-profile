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
const KIN = '，。、？！：；」』）…';                                      // 不放在行首的標點
export function wrap(x, text, max) {
  const fit = (s) => x.measureText(s).width <= max, out = []; let s = '';
  for (const p of phrases(text)) { if (fit(s + p)) { s += p; continue; } if (s) out.push(s); s = ''; for (const c of p) { if (fit(s + c) || KIN.includes(c)) s += c; else { out.push(s); s = c; } } }
  if (s) out.push(s); return out;
}

/* 圖卡：上半是門外的影子，下半是兩個人各說的一句話 */
export function card(photo, his, mine) {
  const W = 1080, H = 1350, c = document.createElement('canvas'), x = c.getContext('2d'); c.width = W; c.height = H; x.drawImage(photo, 0, 0, W, H);
  let g = x.createLinearGradient(0, H * 0.40, 0, H); g.addColorStop(0, 'rgba(16,12,10,0)'); g.addColorStop(0.34, 'rgba(16,12,10,.78)'); g.addColorStop(1, 'rgba(16,12,10,.96)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  x.textBaseline = 'alphabetic'; const L = 92, max = W - L * 2;
  const say = (who, text, y, col) => { x.fillStyle = col; x.font = `500 28px ${SANS}`; x.fillText(who, L, y); x.fillStyle = '#F8F4EF'; x.font = `500 48px ${SERIF}`; const ls = wrap(x, text, max); ls.forEach((l, i) => x.fillText(l, L, y + 66 + i * 70)); return y + 66 + (ls.length - 1) * 70; };
  x.font = `500 48px ${SERIF}`; const n = wrap(x, his, max).length + wrap(x, mine, max).length; let y = H - 250 - (n - 2) * 70 - 172;
  y = say(T.names.g, his, y, '#D9A49B'); say(T.names.y, mine, y + 92, '#A9C0CC');
  // 品牌的圓：右上角留一個缺口
  const cx = L + 19, cy = H - 86; x.strokeStyle = '#C98F86'; x.lineWidth = 3; x.lineCap = 'round'; x.beginPath(); x.arc(cx, cy, 18, -0.42, -0.42 + Math.PI * 2 - 0.62); x.stroke();
  x.fillStyle = 'rgba(248,244,239,.9)'; x.font = `500 28px ${SERIF}`; x.fillText('靈魂配方　' + T.title, L + 56, cy + 10); x.textAlign = 'right'; x.fillStyle = 'rgba(248,244,239,.72)'; x.font = `400 26px ${SANS}`; x.fillText('敲你門的人，會說什麼？', W - L, cy + 10); x.textAlign = 'left';
  return c;
}
