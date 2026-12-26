/* 字體：先算出這個遊戲用得到哪些字，只跟 Google Fonts 拿那些字，手機不必下載整套中文字型。
   玩家自己寫的句子可能有別的字，等他真的要寫的時候，才補上完整的字型。 */
import { T } from './story.js';
import { CARDS } from './cards.js';

const FAMILY = { serif: 'Noto+Serif+TC:wght@500', bold: 'Noto+Serif+TC:wght@600', sans: 'Noto+Sans+TC', hand: 'LXGW+WenKai+TC' };
const glyphs = (src) => {
  const seen = new Set('0123456789%：「」年月日靈魂配方　'), walk = (v) => { if (typeof v === 'string') for (const c of v) seen.add(c); else if (typeof v === 'function') walk(v('', '', '', '')); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
  src.forEach(walk); return [...seen].filter((c) => c > ' ').sort().join('');
};
const sheet = (q, first) => new Promise((ok) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = `https://fonts.googleapis.com/css2?${q}&display=swap`; l.onload = l.onerror = ok; first ? document.head.prepend(l) : document.head.append(l); });

export function loadFonts(need = { serif: [T, CARDS], sans: [T, CARDS], hand: [T, CARDS] }) {
  for (const k in need) { const all = [...glyphs(need[k])], most = 750; for (let i = 0; i < all.length; i += most) sheet(`family=${FAMILY[k]}&text=${encodeURIComponent(all.slice(i, i + most).join(''))}`); }    // 網址有長度上限（大約八百個字），字太多就分幾次拿
}

// 補上完整的字型；放在最前面，已經有的字就不會重複下載
let whole = null;
export const wholeFonts = () => (whole ??= sheet(`family=${FAMILY.hand}&family=${FAMILY.serif}`, true));
export const ready = (text) => Promise.all(['400 40px "LXGW WenKai TC"', '500 40px "Noto Serif TC"', '400 30px "Noto Sans TC"'].map((f) => document.fonts?.load(f, text).catch(() => {})));
