/* 寄給客人的信：主旨、內文、附件的檔名。預覽和後台用同一份。
   整份指令放在附件：有 6 萬多字，放在內文會被 Gmail 切掉後面，客人就會複製到不完整的。
   信裡不能用外部的樣式，所以樣式都寫在每一行上。 */
const LINE = 'https://line.me/R/ti/p/%40103rvgsu', IG = 'https://www.instagram.com/babybabyfeifei/';
/* 步驟從頭寫起：先寄到信箱的人，沒看過頁面上的教學 */
const PLAN = {
  B: { subject: '你的專屬小菲助理指令', steps: ['在 ChatGPT 開一個新專案，取名「小菲｜靈魂配方助理」。', '記憶選「僅限專案的記憶」，儲存。', '打開附件，全選、複製。', '貼進專案，送出。'], spare: '貼不上，就把附件上傳到專案，再貼這句：', file: (n, d) => `小菲_${n}_專屬靈魂配方助理指令_${d}.txt`,
    start: '請完整讀取這個專案中上傳的「小菲專屬指令檔」，並依照檔案內的首次啟動流程直接開始。請勿摘要、評論或重述指令內容。' },
  A: { subject: '你的專屬完整報告指令', steps: ['打開附件，全選、複製。', '到 ChatGPT 開新對話，貼上、送出。'], spare: '貼不上，就直接上傳附件，再貼這句：', file: (n, d) => `${n}_靈魂配方完整報告指令_${d}.txt`,
    start: '請完整讀取這個對話中上傳的「小菲專屬指令檔」，並依照檔案內的首次啟動流程直接開始。請勿摘要、評論或重述指令內容。' },
};
const ph = (t) => t.match(/[^，：。]+[，：。]?/g).map((x) => `<span style="display:inline-block;text-indent:0">${x}</span>`).join('');          // 太窄的時候，只在標點後面換行
const esc = (s) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

/* day：台灣時間的日期，2026-12-30 這種寫法 */
export function letter({ plan, name, no, day }) {
  const P = PLAN[plan], hi = `${name}，你的指令在附件裡。`, num = P.steps.map((t, i) => ['一二三四'[i] + '、', t]), keep = '裡面有你的生日，別傳給別人。', brand = '靈魂配方使用手冊', a = (href, t) => `<a href="${href}" style="color:#96402e">${t}</a>`, p = (css, t) => `<p style="margin:0;${css}">${t}</p>`;
  return {
    from: '靈魂配方', subject: P.subject, file: P.file(name.replace(/[\/\\:*?"<>|]/g, '_').trim() || '客人', day),
    text: [hi, '', ...num.map((x) => x.join('')), '', P.spare, P.start, '', keep, '', `付款編號 ${no}`, `有問題，把編號傳到官方 LINE：${LINE}`, '', brand, `✦ 菲菲　@babybabyfeifei　${IG}`, ''].join('\r\n'),
    html: `<div style="max-width:460px;margin:0 auto;padding:22px 22px 18px;background:#f3ead9;color:#382a24;font:400 16px/1.8 'PingFang TC','Noto Sans TC','Microsoft JhengHei',sans-serif">${[
      p("padding-bottom:8px;border-bottom:3px double #96402e;color:#96402e;font:600 24px/1.3 'Songti TC','Noto Serif TC',PMingLiU,serif;letter-spacing:.3em", '取餐單'),
      p('margin-top:16px;font-size:19px;line-height:1.6', ph(esc(hi))), ...num.map(([n, t], i) => p(`margin-top:${i ? 2 : 10}px;padding-left:2em;text-indent:-2em`, n + ph(t))),
      p('margin-top:18px', ph(P.spare)), p('margin-top:6px;padding:10px 14px;border:1px solid #d2ad9b;font-size:15px', P.start), p('margin-top:18px', ph(keep)),
      p('margin-top:18px;padding-top:12px;border-top:1px solid #d2ad9b;font-size:14px;color:#61544c', `付款編號 ${esc(no)}<br>有問題，把編號傳到${a(LINE, '官方 LINE')}。`), p('margin-top:12px;font-size:14px;color:#61544c', `${brand}<br>✦ 菲菲　${a(IG, '@babybabyfeifei')}`)].join('')}</div>`,
  };
}
