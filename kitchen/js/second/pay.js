/* 付款：跟後台 kitchen-pay 說話。結帳單和指令頁共用。
   API 空著就是試看：不連後台、不收錢，付款頁換成一張寫著「模擬付款（示意）」的紙。
   開通的時候填 https://（Supabase 專案代號）.supabase.co/functions/v1/kitchen-pay */
export const API = '';
export const TERMS = '2026-12-29-v4';                                            // 購買須知的版本：story.js 的 terms 改了，這裡跟著換

/* 只在這支裝置上記住付款編號（不記名字、生日），下次打開指令頁不用再找網址 */
export const last = {
  get() { try { return localStorage.getItem('kitchen.order') || ''; } catch { return ''; } },
  set(no) { try { localStorage.setItem('kitchen.order', no); } catch { /* 無痕模式可能不給存 */ } },
};
async function call(what, body) {
  const r = await fetch(`${API}/${what}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout?.(20000) });
  if (!r.ok) throw new Error(`付款後台 ${what} 回覆 ${r.status}`); return r.json();
}
/* 這一筆付了沒；付了就連指令一起拿回來 */
export const look = (no) => call('open', { no });
/* 開一張付款單。回傳的 go()：帶客人去 PAYUNi 的付款頁 */
export async function order(plan) {
  if (!API) return { go() { const f = document.createElement('iframe'); f.src = `pickup.html#demo-${plan}`; f.title = '付款後的指令頁'; f.allow = 'clipboard-write'; f.style.cssText = 'position:fixed;inset:0;z-index:99;width:100%;height:100%;border:0;background:#0b0807'; document.body.append(f); } };
  const { no, url, fields } = await call('order', { plan, terms: TERMS });
  return {
    go() {
      const f = document.createElement('form'); f.method = 'post'; f.action = url; f.hidden = true;
      for (const [k, v] of Object.entries(fields)) { const i = document.createElement('input'); i.type = 'hidden'; i.name = k; i.value = v; f.append(i); }
      last.set(no); addEventListener('pageshow', (e) => { if (e.persisted) location.reload(); }, { once: true });          // 從付款頁按上一頁回來：重新開始，不要停在一半
      document.body.append(f); f.submit();
    },
  };
}
