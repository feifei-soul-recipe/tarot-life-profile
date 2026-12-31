/* 寄信：把信和附件包好，從自己的 Gmail 寄出去。
   Supabase 擋掉 25 和 587 這兩個寄信的出口，所以走 465，一連上就加密。 */
export type Wire = { readable: ReadableStream<Uint8Array>; writable: WritableStream<Uint8Array>; close(): void };
export type Dial = (host: string, port: number) => Promise<Wire>;
export type Letter = { from: string; subject: string; text: string; html: string; file: string; attach: string };

const enc = new TextEncoder(), dec = new TextDecoder();
const b64 = (s: string) => { const u = enc.encode(s); let t = ''; for (let i = 0; i < u.length; i += 6000) t += btoa(String.fromCharCode(...u.subarray(i, i + 6000))); return t; };          // 6000 是 3 的倍數，接起來才不會斷掉
const lines = (s: string) => b64(s).replace(/.{76}(?=.)/g, '$&\r\n');
/* 主旨、寄件人、檔名裡的中文：一段最多 45 個位元組，而且不把一個字切成兩半 */
function words(s: string) {
  const all: string[] = []; let t = '', n = 0;
  for (const c of s) { const k = enc.encode(c).length; if (n + k > 45) { all.push(t); t = ''; n = 0; } t += c; n += k; }
  return [...all, t].map((x) => `=?UTF-8?B?${b64(x)}?=`).join('\r\n ');
}
const name8 = (s: string) => "UTF-8''" + encodeURIComponent(s).replace(/['()*!]/g, (c) => '%' + c.charCodeAt(0).toString(16).toUpperCase());

export function pack(user: string, to: string, l: Letter) {
  const id = crypto.randomUUID().replaceAll('-', ''), A = 'out-' + id, B = 'in-' + id, part = (type: string, body: string, more = '') => `Content-Type: ${type}\r\nContent-Transfer-Encoding: base64\r\n${more}\r\n${lines(body)}\r\n`;
  return [
    `From: ${words(l.from)} <${user}>`, `To: <${to}>`, `Subject: ${words(l.subject)}`, `Date: ${new Date().toUTCString().replace('GMT', '+0000')}`, `Message-ID: <${id}@${user.split('@')[1]}>`,
    'MIME-Version: 1.0', 'Auto-Submitted: auto-generated', `Content-Type: multipart/mixed; boundary="${A}"`, '',
    `--${A}`, `Content-Type: multipart/alternative; boundary="${B}"`, '',
    `--${B}`, part('text/plain; charset=UTF-8', l.text) + `--${B}`, part('text/html; charset=UTF-8', l.html) + `--${B}--`, '',
    `--${A}`, part(`text/plain; charset=UTF-8;\r\n name="${words(l.file)}"`, '\uFEFF' + l.attach, `Content-Disposition: attachment;\r\n filename*=${name8(l.file)}\r\n`) + `--${A}--`, '',          // 最前面的 FEFF：手機和 Windows 打開文字檔才認得是中文，不會變亂碼
  ].join('\r\n');
}

/* 寄不出去就丟出錯誤，只寫停在哪一步、對方回的號碼；不寫信箱和密碼 */
export async function send(dial: Dial, box: { user: string; pass: string }, to: string, l: Letter) {
  let wire: Wire | null = null, late = false, bomb: ReturnType<typeof setTimeout> | undefined; const over = new Promise<never>((_, no) => { bomb = setTimeout(() => { late = true; try { wire?.close(); } catch { /* 已經斷了 */ } no(new Error('太久沒有回應')); }, 15000); });
  const work = (async () => {
    wire = await dial('smtp.gmail.com', 465).catch(() => { throw new Error('連不上'); }); if (late) { wire.close(); return; }
    const r = wire.readable.getReader(), w = wire.writable.getWriter(); let heard = ''; const cut = (step: string) => (e: Error): never => { throw new Error(`${step} 斷線：${e.message}`); };
    const hear = async (want: string, step: string) => {
      for (;;) {
        const m = /^(?:\d{3}-[^\n]*\n)*(\d{3})(?: [^\n]*)?\r?\n/.exec(heard); if (m) { heard = heard.slice(m[0].length); if (m[1][0] !== want) throw new Error(`${step} ${m[1]}`); return; }
        const { value, done } = await r.read().catch(cut(step)); if (done) throw new Error(`${step} 斷線`); heard += dec.decode(value, { stream: true });
      }
    };
    const tell = async (s: string, want: string, step: string) => { await w.write(enc.encode(s + '\r\n')).catch(cut(step)); await hear(want, step); };
    try {
      await hear('2', '打招呼'); await tell('EHLO localhost', '2', '打招呼'); await tell('AUTH PLAIN ' + b64(`\0${box.user}\0${box.pass}`), '2', '登入');
      await tell(`MAIL FROM:<${box.user}>`, '2', '寄件人'); await tell(`RCPT TO:<${to}>`, '2', '收件人'); await tell('DATA', '3', '內容'); await tell(pack(box.user, to, l) + '\r\n.', '2', '內容');          // 內容都是 base64，不會有一行用句點開頭
      await w.write(enc.encode('QUIT\r\n')).catch(() => {});
    } finally { try { wire.close(); } catch { /* 對方先掛斷 */ } }
  })();
  try { await Promise.race([work, over]); } finally { clearTimeout(bomb); work.catch(() => {}); }
}
