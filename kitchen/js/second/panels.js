/* 第二夜的紙：點菜單、解讀卡、食譜本、結帳單。 */
export function createPanels(W, ui, snd, { HAND }) {
  const later = (v) => new Promise((ok) => { let t = 0; const h = (dt) => { t += dt; if (t > 1.2) { W.hooks.delete(h); ok(v); } }; W.hooks.add(h); }); let n = 0;
  return { HAND, clear() {}, tag() {}, quiet() {}, order: () => later({ name: { text: '小滿' }, birth: { y: 1990, m: 6, d: 21 }, worry: { k: 'work' } }), reading: () => later(), pick: () => later(n++ % 2 ? 'next' : 1), book: () => later(), label() {} };
}
