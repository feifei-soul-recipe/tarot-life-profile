/* 付款後的指令頁（取餐單）。
   付了沒有，只聽後台的；指令也是後台確認收到錢以後才給（見 ../second/pay.js、supabase/functions/kitchen-pay）。
   稱呼、生日、性別只在這個分頁裡用，不會送出去。頁面上的說明文字照原本的 05、05b，寫在 pickup.html。 */
import { intakeOf, buildDataBlock, isFutureDate } from './facts.js';
import { API, look, order, last } from '../second/pay.js';
import { drawInk, bounds } from '../second/ink.js';
import { dress, handFor } from './type.js';

const $ = (id) => document.getElementById(id), B = document.body, all = (q) => [...document.querySelectorAll(q)], calm = matchMedia('(prefers-reduced-motion: reduce)').matches, wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const el = (tag, cls, t) => { const e = document.createElement(tag); if (cls) e.className = cls; if (t != null) e.textContent = t; return e; };
const TEXT = {
  B: { copy: '複製我的專屬小菲助理指令', done: '已複製你的專屬小菲助理指令', next: '回到剛建立的「小菲｜靈魂配方助理」專案，貼上並送出。小菲會為你準備完整命卡報告。', start: '請完整讀取這個專案中上傳的「小菲專屬指令檔」，並依照檔案內的首次啟動流程直接開始。請勿摘要、評論或重述指令內容。', file: (n, d) => `小菲_${n}_專屬靈魂配方助理指令_${d}.txt` },
  A: { copy: '複製我的專屬完整報告指令', done: '已複製你的專屬完整報告指令', next: '打開一個新的 ChatGPT 對話，貼上並送出。小菲會為你生成一次性的完整命卡報告。', start: '請完整讀取這個對話中上傳的「小菲專屬指令檔」，並依照檔案內的首次啟動流程直接開始。請勿摘要、評論或重述指令內容。', file: (n, d) => `${n}_靈魂配方完整報告指令_${d}.txt` },
  locked: '請先完成上方確認', copied: '已複製', saved: '已下載', gpt: ['貼到AI解讀', 'ChatGPT'],
  noCopy: '這個瀏覽器不讓網頁自動複製。長按下面這段文字，全選以後再複製。', noSave: ['下載失敗，請改用上方「', '」，直接貼到 ChatGPT。'],
  inApp: '若貼上時出現「訊息太長」，請改用下載檔案；若下載沒有反應，請使用 Safari 開啟此頁後再下載。',
  slow: '有些付款方式要等一下才會入帳。入帳以後，這一頁會自己打開。', slowPay: '照下面的資料去付款，入帳以後這一頁會自己打開。要先離開的話，把網址存起來。', where: { bank: '銀行代碼', acct: '帳號', code: '繳費代碼', sum: '金額', until: '期限' }, copy: '複製',
  opening: '正在打開付款頁', shut: '連不上，再按一次',
  demo: '（這是試看頁。正式開通以後，這裡是你原本的專屬指令全文。）',
};
const LINE = 'https://line.me/R/ti/p/%40103rvgsu', GPT = 'https://chatgpt.com', NO = /^K22(-[0-9A-HJKMNP-TV-Z]{4}){3}$/;
let plan = 'B', prompt = '', no = '';

/* ---------- 稱呼、生日、性別 ---------- */
const Y = $('by'), M = $('bm'), D = $('bd'), name = $('name'), made = $('made'), sex = () => document.querySelector('[name=sex]:checked')?.value || '';
const opt = (s, v, t = v) => { const o = el('option', '', t); o.value = v; s.append(o); }, year = new Date().getFullYear();
const days = () => { const keep = +D.value, n = Y.value && M.value ? new Date(+Y.value, +M.value, 0).getDate() : 31; D.replaceChildren(); opt(D, '', '　'); for (let d = 1; d <= n; d++) opt(D, d); D.value = keep && keep <= n ? keep : ''; };
for (let y = year; y >= 1930; y--) { if (y === 1992) opt(Y, '', '　'); opt(Y, y); } opt(M, '', '　'); for (let m = 1; m <= 12; m++) opt(M, m); Y.value = M.value = ''; days();
const born = () => (Y.value && M.value && D.value && !isFutureDate(+Y.value, +M.value, +D.value) ? [+Y.value, +M.value, +D.value] : null), cleanName = () => name.value.replace(/\s+/g, ' ').trim();
const wrong = (id, on) => { const f = $(id); f.classList.toggle('bad', on); f.querySelector('.err').hidden = !on; };
/* 還差哪幾項：[差了嗎, 在哪一格, 游標放哪裡] */
const missing = () => [[!cleanName(), 'fName', name], [!born(), 'fBirth', Y.value ? (M.value ? D : M) : Y], [!sex(), 'fSex', $('sexF')], [plan === 'B' && !made.checked, 'home', made]].filter((x) => x[0]);

const store = (k, v) => { try { return v === undefined ? JSON.parse(sessionStorage.getItem(k)) : sessionStorage.setItem(k, JSON.stringify(v)); } catch { return null; } };           // 只存在這個分頁，關掉就清掉
const remember = () => store('kitchen.pickup', { name: name.value, y: Y.value, m: M.value, d: D.value, sex: sex(), made: made.checked });
function fill(v) { if (v.name) name.value = v.name; if (v.y) Y.value = v.y; if (v.m) M.value = v.m; days(); if (v.d) D.value = v.d; for (const r of all('[name=sex]')) r.checked = r.value === v.sex; made.checked = !!v.made; }
/* 剛剛在點菜單上寫過的，先帶過來。手寫的名字照樣畫出來，但要再打一次字；借來看看的生日不算數 */
function recall() {
  const slip = store('kitchen.second'), kept = store('kitchen.pickup'); if (slip?.birth && !slip.birth.demo) fill(slip.birth); if (slip?.name?.text) name.value = slip.name.text; if (kept) fill(kept);
  const ink = slip?.name?.ink; if (!ink?.length) return; const c = $('sign'), h = 46, [a, b, r, l] = bounds(ink.map((s) => s)), w = Math.min(190, Math.max(0.6, (r - a) / Math.max(0.35, l - b)) * h + 8), k = Math.min(3, devicePixelRatio || 1);
  c.width = w * k; c.height = h * k; c.style.width = w + 'px'; c.style.height = h + 'px'; drawInk(c.getContext('2d'), ink, [3 * k, 3 * k, c.width - 6 * k, c.height - 6 * k], { pen: 0.062, most: 1.25 }); c.hidden = false; $('inkNote').hidden = false;
}

/* ---------- 複製 ---------- */
const btn = $('copy'), told = $('told'), label = (b, t) => { b.querySelector('span').textContent = t; }; let back = 0;
function paint() { const lock = missing().length > 0; btn.classList.toggle('lock', lock); if (!btn.classList.contains('ok')) label(btn, lock ? TEXT.locked : TEXT[plan].copy); if (lock) told.replaceChildren(); }
const instruction = () => prompt + '\n\n' + buildDataBlock(intakeOf(cleanName(), ...born(), sex())), see1 = (e, block) => e.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block });
async function put(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch { /* 有些內建瀏覽器不給，改用舊的方法 */ }
  const t = el('textarea'); t.value = text; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;top:0;left:0;opacity:0;font-size:16px'; B.append(t); t.select(); t.setSelectionRange(0, text.length); let ok = false; try { ok = document.execCommand('copy'); } catch { /* 真的不行 */ } t.remove(); return ok;
}
btn.onclick = async () => {
  const lack = missing(), miss = (id) => lack.some((x) => x[1] === id); for (const id of ['fName', 'fBirth', 'fSex']) wrong(id, miss(id)); $('remind').hidden = !miss('home');
  if (lack.length) { const [, id, focus] = lack[0]; see1(id === 'home' ? $('remind') : $(id), 'center'); focus.focus({ preventScroll: true }); return; }
  const text = instruction(); if (await put(text)) {
    clearTimeout(back); btn.classList.add('ok'); label(btn, TEXT.copied); back = setTimeout(() => { btn.classList.remove('ok'); paint(); }, 2600); told.replaceChildren(el('p', 'big', TEXT[plan].done), el('p', '', TEXT[plan].next));
    if (plan === 'A') { const a = el('a', '', TEXT.gpt[1]), q = el('p', 'gpt', TEXT.gpt[0] + ' '); a.href = GPT; a.target = '_blank'; a.rel = 'noopener noreferrer'; q.append(a); told.append(q); }
  } else { const t = el('textarea'); t.readOnly = true; t.value = text; t.rows = 5; t.setAttribute('aria-label', '專屬指令全文'); t.onfocus = () => t.select(); told.replaceChildren(el('p', '', TEXT.noCopy), t); }
};
for (const [id, e] of [['fName', name], ['fBirth', Y], ['fBirth', M], ['fBirth', D]]) e.addEventListener('input', () => { if (e !== name) days(); wrong(id, false); paint(); remember(); });
for (const r of all('[name=sex]')) r.onchange = () => { wrong('fSex', false); paint(); remember(); };
made.onchange = () => { $('remind').hidden = true; paint(); remember(); }; $('who').onsubmit = (e) => { e.preventDefault(); document.activeElement?.blur(); };

/* ---------- 四張教學圖，和下面四個步驟連在一起 ---------- */
const cards = $('cards'), steps = all('#steps li'), at = () => (cards.clientWidth ? Math.round(cards.scrollLeft / cards.clientWidth) : 0), turn = (i) => cards.scrollTo({ left: Math.max(0, Math.min(3, i)) * cards.clientWidth, behavior: calm ? 'auto' : 'smooth' }); let still = 0;
const mark = () => { const i = at(); $('count').textContent = `${i + 1}／4`; $('prev').disabled = i === 0; $('next').disabled = i === 3; steps.forEach((s, k) => s.classList.toggle('now', k === i)); };
$('prev').onclick = () => turn(at() - 1); $('next').onclick = () => turn(at() + 1); cards.addEventListener('scroll', () => { clearTimeout(still); still = setTimeout(mark, 80); }, { passive: true });
cards.onkeydown = (e) => { const k = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (k) { e.preventDefault(); turn(at() + k); } }; steps.forEach((s, i) => { s.dataset.to = i; s.onclick = () => turn(i); }); new ResizeObserver(mark).observe(cards);

/* ---------- 貼不上的時候：下載成檔案 ---------- */
if (/\bLine\//i.test(navigator.userAgent)) $('downHint').textContent = TEXT.inApp;
const flash = (b, t) => { const first = b.dataset.first ||= b.querySelector('span').textContent; label(b, t); clearTimeout(b.t); b.t = setTimeout(() => label(b, first), 2400); };
$('down').onclick = () => {
  if (missing().some((x) => x[1] !== 'home')) { btn.click(); return; }
  try {
    const d = new Date(), day = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((n) => String(n).padStart(2, '0')).join('-'), safe = cleanName().replace(/[\/\\:*?"<>|]/g, '_').trim() || '客人', a = el('a'), url = URL.createObjectURL(new Blob([instruction()], { type: 'text/plain;charset=utf-8' }));
    a.href = url; a.download = TEXT[plan].file(safe, day); B.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000); flash($('down'), TEXT.saved); $('got').hidden = false; see1($('got'), 'nearest');
  } catch { $('downHint').textContent = TEXT.noSave.join(TEXT[plan].copy); }
};
$('copyStart').onclick = async () => { if (await put($('starter').textContent)) flash($('copyStart'), TEXT.copied); };
for (const a of all('a.line')) a.href = LINE;

/* ---------- 換畫面 ---------- */
function see(what) {
  B.dataset.see = what; for (const e of all('[data-when]')) e.hidden = !e.dataset.when.split(' ').includes(what); for (const e of all('.orderNo')) e.textContent = no;
  const h = all(`[data-when~="${what}"] h1`).find((e) => e.offsetParent); $('live').textContent = h?.textContent || ''; if (what === 'ready') { $('starter').textContent = TEXT[plan].start; told.replaceChildren(); btn.classList.remove('ok'); paint(); mark(); }
}
/* 轉帳或超商繳費：要付到哪裡。號碼旁邊放一顆複製，十幾碼不用自己抄 */
let shown = '';
function where({ pay: p, amount }) {
  const key = JSON.stringify(p); if (key === shown) return; shown = key;
  const W = TEXT.where, rows = p?.no ? [p.bank && [W.bank, p.bank], [p.bank ? W.acct : W.code, p.no, 1], [W.sum, 'NT$ ' + amount.toLocaleString('en-US')], p.until && [W.until, p.until]].filter(Boolean) : [];
  $('where').replaceChildren(...rows.map(([k, v, take]) => { const r = el('div'), d = el('dd'), c = el('button', 'quiet'); d.append(el('span', '', v)); if (take) { c.type = 'button'; c.append(el('span', '', TEXT.copy)); c.setAttribute('aria-label', TEXT.copy + k); c.onclick = async () => { if (await put(v)) flash(c, TEXT.copied); }; d.append(c); } r.append(el('dt', '', k), d); return r; }));
  $('where').hidden = !rows.length; $('slowSay').textContent = rows.length ? TEXT.slowPay : TEXT.slow;
}

/* ---------- 問後台：這一筆付了沒 ----------
   剛付完那幾秒問得勤一點（PAYUNi 的通知通常慢一兩秒）；還沒入帳、沒付成功的，頁面開著就慢慢問，付了會自己打開 */
let round = 0, wake = null; const nap = (ms) => new Promise((ok) => { const t = setTimeout(ok, ms); wake = () => { clearTimeout(t); ok(); }; });
document.addEventListener('visibilitychange', () => { if (!document.hidden) wake?.(); });                      // 去銀行的 App 轉完帳回來，馬上問一次
async function start() {
  const me = ++round, mine = () => me === round; let tag = ''; try { tag = decodeURIComponent(location.hash.slice(1)); } catch { /* 網址壞掉就當作沒有 */ } if (!API) return demo(tag, mine);
  no = (tag || last.get()).trim().toUpperCase(); if (!NO.test(no)) return see('lost'); if (!tag) history.replaceState(null, '', '#' + no);
  see('wait'); shown = ''; const t0 = Date.now(); let bad = 0;
  for (;;) {
    let o = null; try { o = await look(no); bad = 0; } catch { bad++; } if (!mine()) return; const sec = (Date.now() - t0) / 1000, now = B.dataset.see; if (o?.plan) plan = B.dataset.plan = o.plan;
    if (o?.state === 'paid') { if (!o.text) return see('late'); prompt = o.text; last.set(no); const S = store('kitchen.second'); if (S) store('kitchen.second', { ...S, act: 6 }); return see('ready'); }               // 付好了，今晚就到這裡：回到廚房是重新開始，不會又走到結帳單
    if (o?.state === 'lost' || o?.state === 'closed') return see(o.state); if (bad > 2 && now === 'wait') return see('off');
    const next = !o ? now : o.state === 'waiting' ? 'slow' : o.state === 'failed' || (o.state === 'unpaid' && sec > 14) ? 'fail' : sec > 30 && now === 'wait' ? 'slow' : now;
    if (next === 'slow' && o) where(o); if (next !== now) see(next);
    await nap(next === 'wait' ? 2200 : sec < 600 ? 10000 : 60000); while (document.hidden && mine()) await nap(60000); if (!mine()) return;
  }
}
async function demo(tag, mine) { const k = /^demo-([AB])$/.exec(tag)?.[1]; if (!k) return see('lost'); plan = B.dataset.plan = k; no = 'K22-7H4M-QX9T-3WRE'; prompt = TEXT.demo; see('demo'); const ok = await new Promise((r) => { act.demoOk = () => r(true); act.demoNo = () => r(false); }); if (!mine()) return; scrollTo(0, 0); see('wait'); await wait(1600); if (mine()) see(ok ? 'ready' : 'fail'); }
const act = {
  again: start,
  async link(b) { if (await put(location.href)) flash(b, TEXT.copied); },
  async repay(b) {
    if (!API) return start(); b.dataset.first ||= b.textContent; b.disabled = true; label(b, TEXT.opening);
    try { const o = await order(plan); if (B.dataset.see === 'fail') { o.go(); await wait(8000); } label(b, b.dataset.first); } catch (e) { console.error(e); label(b, TEXT.shut); } b.disabled = false;          // 開單的時候剛好查到付款成功，就不要再付一次
  },
};
for (const b of all('[data-do]')) b.onclick = () => act[b.dataset.do]?.(b);
$('findNo').oninput = () => { $('findErr').hidden = true; };
$('find').onsubmit = (e) => { e.preventDefault(); const t = $('findNo').value.toUpperCase().replace(/O/g, '0').replace(/[IL]/g, '1').replace(/[^0-9A-Z]/g, '').replace(/^K22/, ''), n = 'K22-' + (t.match(/.{1,4}/g) || []).join('-'); if (!NO.test(n)) { $('findErr').hidden = false; $('findNo').focus(); return; } if (location.hash === '#' + n) start(); else location.hash = n; };
addEventListener('hashchange', start); dress(TEXT); recall(); handFor(name.value); name.addEventListener('input', () => handFor(name.value)); paint(); start();
