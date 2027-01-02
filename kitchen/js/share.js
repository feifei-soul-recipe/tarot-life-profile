/* 分享：一條連結（朋友打開會先聽到你敲門），和一張不透露結局的圖卡 */
import { T } from './story.js';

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

/* 圖卡：今晚那碗湯，和抹好的那張紙（recap.js 拍好的照片），下面一行是品牌，和留給朋友的一句話 */
export function card(photo) {
  const W = photo.width, H = photo.height, L = 92, cx = L + 19, cy = H - 78, c = document.createElement('canvas'), x = c.getContext('2d'); c.width = W; c.height = H; x.drawImage(photo, 0, 0);
  const g = x.createLinearGradient(0, H - 190, 0, H); g.addColorStop(0, 'rgba(16,12,10,0)'); g.addColorStop(0.5, 'rgba(16,12,10,.62)'); g.addColorStop(1, 'rgba(16,12,10,.86)'); x.fillStyle = g; x.fillRect(0, H - 190, W, 190);
  // 品牌的圓：右上角留一個缺口
  x.strokeStyle = '#C98F86'; x.lineWidth = 3; x.lineCap = 'round'; x.beginPath(); x.arc(cx, cy, 18, -0.42, -0.42 + Math.PI * 2 - 0.62); x.stroke();
  x.textBaseline = 'alphabetic'; x.fillStyle = 'rgba(248,244,239,.92)'; x.font = `500 29px ${SERIF}`; x.fillText('靈魂配方　' + T.title, L + 56, cy + 10); x.textAlign = 'right'; x.fillStyle = 'rgba(248,244,239,.80)'; x.font = `400 28px ${SANS}`; x.fillText(T.cardAsk, W - L, cy + 10);
  return c;
}
