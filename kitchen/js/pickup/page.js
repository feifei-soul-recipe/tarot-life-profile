/* 付款後的指令頁（取餐單）。
   付了沒有，只聽後台的；指令也是後台確認收到錢以後才給（見 ../second/pay.js、supabase/functions/kitchen-pay）。
   稱呼、生日、性別只在這個分頁裡用；客人有填信箱，才會交給後台寄一份給他。頁面上的說明文字寫在 pickup.html，是原本 05、05b 的縮短版。 */
import { intakeOf, buildDataBlock, isFutureDate } from './facts.js';
import { API, look, order, last, post, taken } from '../second/pay.js';
import { drawInk, bounds } from '../second/ink.js';
import { dress, handFor } from './type.js';

const $ = (id) => document.getElementById(id), B = document.body, all = (q) => [...document.querySelectorAll(q)], calm = matchMedia('(prefers-reduced-motion: reduce)').matches, wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const el = (tag, cls, t) => { const e = document.createElement(tag); if (cls) e.className = cls; if (t != null) e.textContent = t; return e; };
const TEXT = {
  B: { copy: '複製指令', done: '複製好了', next: '回到剛剛的專案，貼上、送出就好。', start: '請完整讀取這個專案中上傳的「小菲專屬指令檔」，並依照檔案內的首次啟動流程直接開始。請勿摘要、評論或重述指令內容。', file: (n, d) => `小菲_${n}_專屬靈魂配方助理指令_${d}.txt` },
  A: { copy: '複製指令', done: '複製好了', next: '開一個新對話，貼上、送出就好。', start: '請完整讀取這個對話中上傳的「小菲專屬指令檔」，並依照檔案內的首次啟動流程直接開始。請勿摘要、評論或重述指令內容。', file: (n, d) => `${n}_靈魂配方完整報告指令_${d}.txt` },
  locked: '上面填好就能複製', copied: '已複製', saved: '已下載', gpt: '打開 ChatGPT', keep: '這一頁 24 小時後會關閉，指令記得存好。', stay: '資料只留在這頁。',
  mail: { go: '複製指令，也寄一份', now: ['正在寄到 ', ''], ok: ['也寄了一份到 ', '。'], no: '信沒寄出去，先用複製的就好。', demo: '試看頁不會真的寄信。', bad: '信箱好像少了字，再看一下。', none: '先填信箱，才寄得到。', going: '正在寄' },
  noCopy: '長按下面的字，全選、複製就好。', noSave: ['下載失敗，改按上面的「', '」。'],
  inApp: '下載沒反應，換 Safari 打開再按一次。', again: '再打一次名字',
  slow: '有些付款方式比較慢，入帳後這一頁會自己打開。', slowPay: '照下面付款，入帳後這一頁會自己打開。', where: { bank: '銀行代碼', acct: '帳號', code: '繳費代碼', sum: '金額', until: '期限' }, copy: '複製',
  opening: '正在打開付款頁', shut: '連不上，再按一次',
  demo: '（這是試看頁。正式開通以後，這裡是你原本的專屬指令全文。）',
};
const LINE = 'https://line.me/R/ti/p/%40103rvgsu', GPT = 'https://chatgpt.com', NO = /^K22(-[0-9A-HJKMNP-TV-Z]{4}){3}$/;
let plan = 'B', prompt = '', no = '';

/* ---------- 稱呼、生日、性別 ---------- */
const Y = $('by'), M = $('bm'), D = $('bd'), name = $('name'), mail = $('mail'), made = $('made'), sex = () => document.querySelector('[name=sex]:checked')?.value || '';
const opt = (s, v, t = v) => { const o = el('option', '', t); o.value = v; s.append(o); }, year = new Date().getFullYear();
const days = () => { const keep = +D.value, n = Y.value && M.value ? new Date(+Y.value, +M.value, 0).getDate() : 31; D.replaceChildren(); opt(D, '', '　'); for (let d = 1; d <= n; d++) opt(D, d); D.value = keep && keep <= n ? keep : ''; };
for (let y = year; y >= 1930; y--) { if (y === 1992) opt(Y, '', '　'); opt(Y, y); } opt(M, '', '　'); for (let m = 1; m <= 12; m++) opt(M, m); Y.value = M.value = ''; days();
const born = () => (Y.value && M.value && D.value && !isFutureDate(+Y.value, +M.value, +D.value) ? [+Y.value, +M.value, +D.value] : null), cleanName = () => name.value.replace(/\s+/g, ' ').trim(), box = () => mail.value.replace(/\s+/g, ''), EMAIL = /^[\w.!#$%&'*+/=?^`{|}~-]{1,64}@([a-z\d-]+\.)+[a-z]{2,}$/i;
const wrong = (id, on) => { const f = $(id); f.classList.toggle('bad', on); const e = f.querySelector('.err'); if (f === $('fMail')) e.textContent = box() ? TEXT.mail.bad : TEXT.mail.none; e.hidden = !on; };
/* 還差哪幾項：[差了嗎, 在哪一格, 游標放哪裡] */
const missing = () => [[!cleanName(), 'fName', name], [!born(), 'fBirth', Y.value ? (M.value ? D : M) : Y], [!sex(), 'fSex', $('sexF')], [box() && !EMAIL.test(box()), 'fMail', mail], [plan === 'B' && !made.checked, 'home', made]].filter((x) => x[0]);

const store = (k, v) => { try { return v === undefined ? JSON.parse(sessionStorage.getItem(k)) : sessionStorage.setItem(k, JSON.stringify(v)); } catch { return null; } };           // 只存在這個分頁，關掉就清掉
const remember = () => store('kitchen.pickup', { name: name.value, y: Y.value, m: M.value, d: D.value, sex: sex(), mail: mail.value, made: made.checked, took: !$('spare').hidden });
function fill(v) { if (v.name) name.value = v.name; if (v.mail) mail.value = v.mail; if (v.y) Y.value = v.y; if (v.m) M.value = v.m; days(); if (v.d) D.value = v.d; for (const r of all('[name=sex]')) r.checked = r.value === v.sex; made.checked = !!v.made; }
/* 剛剛在點菜單上寫過的，先帶過來。手寫的名字照樣畫出來，但要再打一次字；借來看看的生日不算數 */
function recall() {
  const slip = store('kitchen.second'), kept = store('kitchen.pickup'); if (slip?.birth && !slip.birth.demo) fill(slip.birth); if (slip?.name?.text) name.value = slip.name.text; if (kept) { fill(kept); $('spare').hidden = !kept.took; }
  const ink = slip?.name?.ink; if (!ink?.length) return; const c = $('sign'), h = 46, [a, b, r, l] = bounds(ink.map((s) => s)), w = Math.min(190, Math.max(0.6, (r - a) / Math.max(0.35, l - b)) * h + 8), k = Math.min(3, devicePixelRatio || 1);
  c.width = w * k; c.height = h * k; c.style.width = w + 'px'; c.style.height = h + 'px'; drawInk(c.getContext('2d'), ink, [3 * k, 3 * k, c.width - 6 * k, c.height - 6 * k], { pen: 0.062, most: 1.25 }); c.hidden = false; name.placeholder = TEXT.again;
}

/* ---------- 複製 ---------- */
const btn = $('copy'), told = $('told'), label = (b, t) => { b.querySelector('span').textContent = t; }; let back = 0;
function paint() { const lock = missing().length > 0; btn.classList.toggle('lock', lock); if (!btn.classList.contains('ok')) label(btn, lock ? TEXT.locked : box() ? TEXT.mail.go : TEXT[plan].copy); if (lock) told.replaceChildren(); }
const stale = () => { $('laterErr').hidden = true; clearTimeout(back); btn.classList.remove('ok'); told.replaceChildren(); paint(); };          // 資料改了，剛剛複製的、寄的就是舊的
const instruction = () => prompt + '\n\n' + buildDataBlock(intakeOf(cleanName(), ...born(), sex())), see1 = (e, block) => e.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block });
async function put(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch { /* 有些內建瀏覽器不給，改用舊的方法 */ }
  const t = el('textarea'); t.value = text; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;top:0;left:0;opacity:0;font-size:16px'; B.append(t); t.select(); t.setSelectionRange(0, text.length); let ok = false; try { ok = document.execCommand('copy'); } catch { /* 真的不行 */ } t.remove(); return ok;
}
/* 第一次複製或下載成功，後台才開始算 24 小時。只寄到信箱的不算，之後還能回來複製 */
let owed = ''; const tick = () => { const n = owed; if (n) taken(n).then(() => { if (owed === n) owed = ''; }, (e) => console.error(e)); }, begin = () => { if (API) { owed = no; tick(); } };          // 沒送到，回到這一頁的時候再送一次
/* 有填信箱：後台把同一份指令放在附件寄出去，這裡只送稱呼、生日、性別和信箱。同一份資料再按一次，不會重寄 */
let sent = { key: '', job: null };
async function mailIt() { const who = { name: cleanName(), born: born(), sex: sex(), to: box() }, key = JSON.stringify([no, who]); if (sent.key !== key) sent = { key, job: post(no, who) }; try { await sent.job; } catch (e) { console.error(e); if (sent.key === key) sent.key = ''; throw e; } }
async function deliver(p) {
  const T = TEXT.mail, to = box(), say = ([a, b]) => { p.textContent = a + to + b; }; if (!API) { p.textContent = T.demo; return; }
  say(T.now); try { await mailIt(); say(T.ok); } catch { p.textContent = T.no; }
}
/* 先寄到信箱：只寄信，今天就到這裡，後面的步驟都不出現。專案不用先建好，信裡有寫 */
const later = $('later');
later.onclick = async () => {
  const lack = missing().filter((x) => x[1] !== 'home'); if (!box()) lack.push([true, 'fMail', mail]); for (const id of ['fName', 'fBirth', 'fSex', 'fMail']) wrong(id, lack.some((x) => x[1] === id));
  if (lack.length) { const [, id, focus] = lack[0]; see1($(id), 'center'); focus.focus({ preventScroll: true }); return; }
  const to = box(), first = later.textContent; $('laterErr').hidden = later.disabled = true; label(later, TEXT.mail.going);
  try { if (API) await mailIt(); $('sentTo').textContent = API ? to : TEXT.mail.demo; see('sent'); scrollTo(0, 0); } catch (e) { if (e.state) $('laterErr').textContent = TEXT.mail.no; $('laterErr').hidden = false; } later.disabled = false; label(later, first);
};
btn.onclick = async () => {
  const lack = missing(), miss = (id) => lack.some((x) => x[1] === id); for (const id of ['fName', 'fBirth', 'fSex', 'fMail']) wrong(id, miss(id)); $('remind').hidden = !miss('home');
  if (lack.length) { const [, id, focus] = lack[0]; see1(id === 'home' ? $('remind') : $(id), 'center'); focus.focus({ preventScroll: true }); return; }
  const text = instruction(), letter = box() ? el('p', 'post') : ''; if (await put(text)) {
    clearTimeout(back); btn.classList.add('ok'); label(btn, TEXT.copied); begin(); back = setTimeout(() => { btn.classList.remove('ok'); paint(); }, 2600); told.replaceChildren(el('p', 'big', TEXT[plan].done), el('p', '', TEXT[plan].next));
    if (plan === 'A') { const a = el('a', '', TEXT.gpt), q = el('p', 'gpt'); a.href = GPT; a.target = '_blank'; a.rel = 'noopener noreferrer'; q.append(a); told.append(q); }
    told.append(letter, el('p', 'fine keep', TEXT.keep));
  } else { const t = el('textarea'); t.readOnly = true; t.value = text; t.rows = 5; t.setAttribute('aria-label', '專屬指令全文'); t.onfocus = () => t.select(); told.replaceChildren(el('p', '', TEXT.noCopy), t, letter); }
  $('spare').hidden = false; remember(); if (letter) deliver(letter);          // 貼不上是複製以後才會遇到的事，這時候才給另一條路
};
for (const [id, e] of [['fName', name], ['fBirth', Y], ['fBirth', M], ['fBirth', D], ['fMail', mail]]) e.addEventListener('input', () => { if (e.tagName === 'SELECT') days(); wrong(id, false); stale(); remember(); });
for (const r of all('[name=sex]')) r.onchange = () => { wrong('fSex', false); stale(); remember(); };
mail.onchange = () => wrong('fMail', !!box() && !EMAIL.test(box())); made.onchange = () => { $('remind').hidden = true; paint(); remember(); }; $('who').onsubmit = (e) => { e.preventDefault(); document.activeElement?.blur(); };

/* ---------- 四張教學圖，下面只寫翻到的那一步 ---------- */
const cards = $('cards'), steps = all('#steps li'), at = () => (cards.clientWidth ? Math.round(cards.scrollLeft / cards.clientWidth) : 0), turn = (i) => cards.scrollTo({ left: Math.max(0, Math.min(3, i)) * cards.clientWidth, behavior: calm ? 'auto' : 'smooth' }); let still = 0;
const mark = () => { const i = at(); $('count').textContent = `${i + 1}／4`; $('prev').disabled = i === 0; $('next').disabled = i === 3; steps.forEach((s, k) => { s.hidden = k !== i; }); };
$('prev').onclick = () => turn(at() - 1); $('next').onclick = () => turn(at() + 1); cards.addEventListener('scroll', () => { clearTimeout(still); still = setTimeout(mark, 80); }, { passive: true });
cards.onkeydown = (e) => { const k = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (k) { e.preventDefault(); turn(at() + k); } }; new ResizeObserver(mark).observe(cards);

/* ---------- 貼不上的時候：下載成檔案 ---------- */
const hint = (t) => { $('downHint').textContent = t; $('downHint').hidden = false; }; if (/\bLine\//i.test(navigator.userAgent)) hint(TEXT.inApp);
const flash = (b, t) => { const first = b.dataset.first ||= b.querySelector('span').textContent; label(b, t); clearTimeout(b.t); b.t = setTimeout(() => label(b, first), 2400); };
$('down').onclick = () => {
  if (missing().some((x) => x[1] !== 'home')) { btn.click(); return; }
  try {
    const d = new Date(), day = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((n) => String(n).padStart(2, '0')).join('-'), safe = cleanName().replace(/[\/\\:*?"<>|]/g, '_').trim() || '客人', a = el('a'), url = URL.createObjectURL(new Blob([instruction()], { type: 'text/plain;charset=utf-8' }));
    a.href = url; a.download = TEXT[plan].file(safe, day); B.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000); flash($('down'), TEXT.saved); begin(); $('got').hidden = false; see1($('got'), 'nearest');
  } catch { hint(TEXT.noSave.join(TEXT[plan].copy)); }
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
  $('where').hidden = !rows.length; $('slowSay').replaceChildren(...(rows.length ? TEXT.slowPay : TEXT.slow).match(/[^，]+，?/g).map((t) => el('span', 'ph', t)));
}

/* 後台還沒設定寄信的信箱：信箱那一格整個不出現，才不會填了卻寄不出去 */
const noMail = () => { mail.value = ''; $('fMail').hidden = true; document.querySelector('.keepout').textContent = TEXT.stay; };

/* ---------- 問後台：這一筆付了沒 ----------
   剛付完那幾秒問得勤一點（PAYUNi 的通知通常慢一兩秒）；還沒入帳、沒付成功的，頁面開著就慢慢問，付了會自己打開 */
let round = 0, wake = null; const nap = (ms) => new Promise((ok) => { const t = setTimeout(ok, ms); wake = () => { clearTimeout(t); ok(); }; });
document.addEventListener('visibilitychange', () => { if (!document.hidden) { wake?.(); tick(); } });                      // 去銀行的 App 轉完帳回來，馬上問一次
async function start() {
  const me = ++round, mine = () => me === round; let tag = ''; try { tag = decodeURIComponent(location.hash.slice(1)); } catch { /* 網址壞掉就當作沒有 */ } if (!API) return demo(tag, mine);
  no = (tag || last.get()).trim().toUpperCase(); if (!NO.test(no)) return see('lost'); if (!tag) history.replaceState(null, '', '#' + no);
  see('wait'); shown = ''; const t0 = Date.now(); let bad = 0;
  for (;;) {
    let o = null; try { o = await look(no); bad = 0; } catch { bad++; } if (!mine()) return; const sec = (Date.now() - t0) / 1000, now = B.dataset.see; if (o?.plan) plan = B.dataset.plan = o.plan;
    if (o?.state === 'paid') { if (!o.text) return see('late'); prompt = o.text; if (!o.mail) noMail(); last.set(no); const S = store('kitchen.second'); if (S) store('kitchen.second', { ...S, act: 6 }); return see('ready'); }               // 付好了，今晚就到這裡：回到廚房是重新開始，不會又走到結帳單
    if (['lost', 'closed', 'used'].includes(o?.state)) return see(o.state); if (bad > 2 && now === 'wait') return see('off');
    const next = !o ? now : o.state === 'waiting' ? 'slow' : o.state === 'failed' || (o.state === 'unpaid' && sec > 14) ? 'fail' : sec > 30 && now === 'wait' ? 'slow' : now;
    if (next === 'slow' && o) where(o); if (next !== now) see(next);
    await nap(next === 'wait' ? 2200 : sec < 600 ? 10000 : 60000); while (document.hidden && mine()) await nap(60000); if (!mine()) return;
  }
}
async function demo(tag, mine) { const k = /^demo-([AB])$/.exec(tag)?.[1]; if (!k) return see('lost'); plan = B.dataset.plan = k; no = 'K22-7H4M-QX9T-3WRE'; prompt = TEXT.demo; see('demo'); const ok = await new Promise((r) => { act.demoOk = () => r(true); act.demoNo = () => r(false); }); if (!mine()) return; scrollTo(0, 0); see('wait'); await wait(1600); if (mine()) see(ok ? 'ready' : 'fail'); }
const act = {
  again: start,
  back() { see('ready'); $('fMail').scrollIntoView({ block: 'center' }); },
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
