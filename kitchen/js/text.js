/* 斷句：太長要換行的時候，只在標點後面換；一句話自己就太長，才在詞和詞中間換，不會把一個詞切成兩半 */
export const phrases = (t) => t.match(/[，。？！…、；：「『]*[^，。？！…、；：「」『』]+[，。？！…、；：」』]*/g) || [t];

const seg = globalThis.Intl?.Segmenter ? new Intl.Segmenter('zh-Hant', { granularity: 'word' }) : null;
const TAIL = /^[了著過的得地嗎吧呢啊喔啦嘛們]$/, NUM = /^[一二兩三四五六七八九十幾半]$/;
// 切成一個一個詞：標點和「了、的、嗎」跟著前面的詞；左引號、數字跟著後面的詞（「想了一整天」是「想了」和「一整天」）
export const words = (t) => {
  if (!seg) return [...t]; const out = []; let glue = true;
  for (const { segment: g, isWordLike: w } of seg.segment(t)) for (const s of /^[了著過].$/.test(g) && NUM.test(g[1]) ? [...g] : [g]) {
    if (!out.length || (w && !TAIL.test(s) || /[「『（《]/.test(s)) && !glue) out.push(s); else out[out.length - 1] += s;
    glue = /[「『（《]$/.test(s) || NUM.test(s);
  }
  return out;
};
// 分成幾行：每一行都放得下，行數越少越好，長短差不多。width(字) 回傳寬度
export const breakInto = (t, width, max) => {
  const w = words(t).flatMap((s) => (width(s) > max ? [...s] : [s])), cost = [0], from = [];
  for (let j = 1; j <= w.length; j++) { cost[j] = Infinity; for (let i = j - 1; i >= 0; i--) { const l = width(w.slice(i, j).join('')); if (l > max && i < j - 1) break; const c = cost[i] + max * max + (max - l) ** 2; if (c < cost[j]) { cost[j] = c; from[j] = i; } } }
  const out = []; for (let j = w.length; j > 0; j = from[j]) out.unshift(w.slice(from[j], j).join('')); return out;
};
