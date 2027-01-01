/* 字型：只跟 Google Fonts 拿這一頁用到的字（整套中文要 2MB，手機不必下載）。
   客人的稱呼可能有別的字，等他要打的時候才補上完整的手寫字型 */
const sheet = (q, first) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = `https://fonts.googleapis.com/css2?${q}&display=swap`; first ? document.head.prepend(l) : document.head.append(l); };
const FAMILY = { 'Noto Sans TC': 'Noto+Sans+TC:wght@400;500', 'Noto Serif TC': 'Noto+Serif+TC:wght@500;600', 'LXGW WenKai TC': 'LXGW+WenKai+TC' }, HAND = 'LXGW WenKai TC', got = {};

/* more：程式之後才會放上去的字（按鈕、提醒…），先一起拿 */
export function dress(more) {
  for (const k in FAMILY) got[k] = new Set(k === 'Noto Serif TC' ? '' : '0123456789ABCDEFGHJKMNPQRSTVWXYZ-，。、・：「」' + JSON.stringify(more)); for (const c of '一二三四五、') got[HAND].add(c);
  const put = (e, t) => { const s = getComputedStyle(e).fontFamily, k = Object.keys(FAMILY).filter((k) => s.includes(k)).sort((a, b) => s.indexOf(a) - s.indexOf(b))[0]; if (k) for (const c of t) got[k].add(c); };
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); while (walk.nextNode()) if (!/^(SCRIPT|NOSCRIPT)$/.test(walk.currentNode.parentElement.tagName)) put(walk.currentNode.parentElement, walk.currentNode.data);
  for (const e of document.querySelectorAll('[placeholder]')) put(e, e.placeholder);
  for (const k in FAMILY) sheet(`family=${FAMILY[k]}&text=${encodeURIComponent([...got[k]].filter((c) => c > ' ').sort().join('') + ' 。')}`);
  sheet('family=Klee+One&text=' + encodeURIComponent('為'));                  // 手寫字型把「為」寫成「爲」，這個字換成現在的寫法（見 pickup.css 的 --hand）
}
let whole = false; export const handFor = (text) => { if (whole || [...text].every((c) => c <= ' ' || got[HAND].has(c))) return; whole = true; sheet(`family=${FAMILY[HAND]}`, true); };          // 放在最前面：已經有的字不會重複下載
