/* 第二夜的紙：點菜單、菜名標籤、解讀卡、結帳單。食譜本在 book.js。
   樣子照台灣麵店的點菜單：米色的紙、磚紅色印刷、上緣一排撕線，寫上去的字都是手寫體。 */
import { T, WORRY } from './story.js';
import { CARDS } from '../cards.js';
import { el, lines, btn, link } from '../ui.js';
import { drawInk, pad, pack } from './ink.js';
import { createBook, tail, teaser } from './book.js';
import { API } from './pay.js';

/* 一段字：最後幾個字綁在一起（見 book.js 的 tail）。字照原文，一個都沒動 */
const ends = (text, n = 4) => { const [a, b] = tail(text, n); return [a.join(''), el('span', 'nb', b)]; };
export const para = (cls, text, n = 4) => { const p = el('p', cls); p.append(...([...text].length < n * 3 ? [text] : ends(text, n))); return p; };
const money = (n) => n.toLocaleString('en-US'), touch = () => matchMedia('(pointer:coarse)').matches;
const mark = () => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 30 30'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = '<path pathLength="1" d="M5 14.500c2.600 2.200 4.600 5 6 8.200C14.300 15.800 19.400 9 27 3.500"/>'; return s; };
/* 名字：手寫的重畫一次筆畫，打字的用手寫字體。h 是高度 */
export function signature(n, h, { most = 1.25, pen = 0.062 } = {}) {
  if (!n?.ink) return el('span', 'typed', n?.text || ''); const c = el('canvas', 'sign'), a = n.ink.flat(), w = Math.min(4.2, Math.max(0.6, (Math.max(...a.map((p) => p[0])) - Math.min(...a.map((p) => p[0]))) / Math.max(0.35, Math.max(...a.map((p) => p[1])) - Math.min(...a.map((p) => p[1]))))) * h + 8, d = Math.min(3, devicePixelRatio || 1);
  c.width = w * d; c.height = h * d; c.style.width = w + 'px'; c.style.height = h + 'px'; c.setAttribute('role', 'img'); c.setAttribute('aria-label', T.ui.yourName); drawInk(c.getContext('2d'), n.ink, [3 * d, 3 * d, c.width - 6 * d, c.height - 6 * d], { pen, most }); return c;
}

export function createPanels(W, ui, snd, { reduced, HAND }) {
  const sheet = (c, ...kids) => { const s = el('div', 'sheet ' + c); s.append(...kids.filter(Boolean)); return s; }, panel = (c, ...kids) => { const p = el('div', 'panel ' + c); p.append(...kids.filter(Boolean)); return p; };
  const head = (title) => { const h = el('header'), t = el('h2', '', title), b = el('p', 'table'); b.append(el('small', '', T.slip.table), el('b', '', T.slip.no)); h.append(t, b); return h; };
  const small = (text, on) => { const b = el('button', 'tiny', text); b.type = 'button'; b.onclick = on; return b; };

  // 手機打字：點進去的時候紙移到最上面，鍵盤才不會蓋住。寫完點別的地方，等那一下點完紙才回去，不然按鈕會從手指底下跑掉
  const write = (i) => { let t = 0; i.onfocus = () => { clearTimeout(t); ui.typing(true); }; i.onblur = () => { t = setTimeout(() => { if (i.isConnected) ui.typing(false); }, 180); }; return i; };

  /* ---------- 點菜單：同一張紙，一格一格往下填 ---------- */
  function order() {
    return ui.ask((done) => {
      const form = el('form', 'panel order'), err = el('p', 'err'), go = btn(T.slip.next, 'paper'), O = {}, F = []; let at = 0; form.noValidate = true; go.type = 'submit'; err.hidden = true; err.setAttribute('role', 'alert');
      const field = (k, label, build) => { const s = el('section', 'f ' + k), h = el('div', 'top'), v = el('div', 'val'), b = el('div', 'body'), i = el('div', 'in'); h.append(lines('h3', '', label), v); b.append(i); s.append(h, b); F.push({ s, v, i, b, ...build(i, v) }); return s; };
      // 沒填到的提醒，寫在那一格的標題旁邊：紙的高度不變，正在寫的那一筆才不會歪掉
      const oops = (t, f) => { err.textContent = t; err.hidden = false; F[at].s.classList.add('bad'); f?.focus?.({ preventScroll: true }); return false; }, calm = () => { err.hidden = true; for (const f of F) f.s.classList.remove('bad'); };

      // 一、怎麼叫你
      const name = field('name', T.slip.name, (box, val) => {
        let typed = false, input = null, P = null; const wrap = el('div', 'write'), c = el('canvas'), ghost = el('span', 'ghost', touch() ? T.slip.writeHere.phone : T.slip.writeHere.desk), does = el('div', 'tools2'), wipe = small(T.slip.erase, () => { P.clear(); snd.paper(0.4); }), swap = small(T.slip.typeIt, () => { typed = !typed; paint(); }); c.setAttribute('role', 'img'); c.setAttribute('aria-label', T.slip.name); wipe.classList.add('gone');
        P = pad(c, { onStroke: (k) => { if (k === 'down') { ghost.classList.add('gone'); wipe.classList.remove('gone'); calm(); snd.pencil(1, 0.08); } if (k === 'clear') { ghost.classList.remove('gone'); wipe.classList.add('gone'); } }, onMove: () => { const t = performance.now(); if (t - last > 85) { last = t; snd.pencil(0.8, 0.10); } } }); let last = 0;
        const paint = () => { calm(); swap.textContent = typed ? T.slip.writeIt : T.slip.typeIt; wipe.hidden = typed; if (typed) { input ??= Object.assign(el('input'), { type: 'text', maxLength: 8, placeholder: T.slip.namePh, autocomplete: 'off', enterKeyHint: 'done', oninput: calm }); input.setAttribute('aria-label', T.slip.name); wrap.replaceChildren(input); ui.typing(true); input.focus({ preventScroll: true }); } else { ui.typing(false); wrap.replaceChildren(c, ghost); } };
        wrap.append(c, ghost); does.append(wipe, swap); box.append(wrap, does);
        return { read() { if (typed) { const t = input.value.replace(/\s+/g, ' ').trim(); if (!t) return oops(T.slip.nameErr, input); input.blur(); ui.typing(false); O.name = { text: t }; } else { if (P.empty) return oops(T.slip.nameErr); O.name = { ink: pack(P.strokes) }; } val.replaceChildren(signature(O.name, 46)); return true; } };
      });

      // 二、生日
      const birth = field('birth', T.slip.birth, (box, val) => {
        const row = el('div', 'ymd'), mk = (k, unit) => { const l = el('label'), s = el('select'); s.id = 'birth-' + k; s.setAttribute('aria-label', unit); l.append(s, el('span', '', unit)); row.append(l); return s; }, opt = (s, v, t = v) => { const o = el('option', '', t); o.value = v; s.append(o); }, Y = mk('y', T.ui.year), M = mk('m', T.ui.month), D = mk('d', T.ui.day), now = new Date().getFullYear();
        for (let y = now; y >= 1930; y--) { if (y === 1992) opt(Y, '', '　'); opt(Y, y); } opt(M, '', '　'); for (let m = 1; m <= 12; m++) opt(M, m); Y.value = M.value = '';
        const days = () => { const keep = +D.value, n = Y.value && M.value ? new Date(+Y.value, +M.value, 0).getDate() : 31; D.replaceChildren(); opt(D, '', '　'); for (let d = 1; d <= n; d++) opt(D, d); D.value = keep && keep <= n ? keep : ''; for (const s of [Y, M, D]) s.classList.toggle('empty', !s.value); }; days(); for (const s of [Y, M, D]) s.onchange = () => { days(); calm(); snd.pencil(0.8, 0.12); };
        const set = (v) => { O.birth = v; val.replaceChildren(el('span', 'hand', `${v.y}.${v.m}.${v.d}`)); };
        box.append(row, el('p', 'fine', T.slip.birthNote), small(T.slip.demo, () => { set({ y: 1975 + Math.floor(Math.random() * 30), m: 1 + Math.floor(Math.random() * 12), d: 1 + Math.floor(Math.random() * 28), demo: true }); next(); }));
        return { read() { const bad = [Y, M, D].find((s) => !s.value); if (bad) return oops(T.slip.birthErr, bad); set({ y: +Y.value, m: +M.value, d: +D.value }); return true; } };
      });

      // 三、什麼事讓你睡不著
      const worry = field('worry', T.slip.worry, (box, val) => {
        let pick = null, input = null; const grow = () => { input.style.height = 'auto'; input.style.height = input.scrollHeight + 1 + 'px'; }, list = el('div', 'ticks'); list.setAttribute('role', 'radiogroup'); list.setAttribute('aria-label', T.slip.worry);
        for (const w of WORRY.filter((w) => w.k !== 'none')) {
          const b = el('button', 'tick'), box2 = el('i'); b.type = 'button'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', 'false'); box2.append(mark()); b.append(box2, w.label ? lines('span', '', w.label) : el('span', '', T.slip.other)); let own = null; if (!w.label) { own = input = write(Object.assign(el('textarea'), { rows: 1, maxLength: 28, placeholder: T.slip.otherPh, autocomplete: 'off', enterKeyHint: 'done', oninput: grow, onkeydown: (e) => { if (e.key === 'Enter' && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); go.click(); } } })); input.setAttribute('aria-label', T.slip.other); input.hidden = true; }          // 229：注音、拼音正在選字，那一下 Enter 不算
          b.onclick = () => { pick = pick === w.k ? null : w.k; snd.pencil(1, 0.12); wait(0.09, () => snd.pencil(0.9, 0.10)); for (const x of list.querySelectorAll('.tick')) { const on = x === b && !!pick; x.classList.toggle('on', on); x.setAttribute('aria-checked', on); } const o = pick === 'other'; input.hidden = !o; ui.typing(o); if (o) { grow(); input.focus({ preventScroll: true }); } };
          list.append(b); if (own) list.append(own);
        }
        val.append(el('span', 'fine', T.slip.blank)); box.append(list); return { read() { const t = input.value.replace(/\s+/g, ' ').trim(); ui.typing(false); O.worry = !pick || (pick === 'other' && !t) ? { k: 'none' } : pick === 'other' ? { k: 'other', text: t } : { k: pick }; return true; } };
      });

      const show = () => { F.forEach((f, i) => { f.s.classList.toggle('on', i === at); f.s.classList.toggle('done', i < at); f.b.inert = i !== at; }); go.lastChild.textContent = at === F.length - 1 ? T.slip.give : T.slip.next; F[at].v.append(err); calm(); };
      const next = () => { if (++at < F.length) { snd.paper(0.35); show(); if (!touch()) F[at].b.querySelector('select, .tick')?.focus({ preventScroll: true }); return; } snd.paper(0.8); done(O); };
      form.onsubmit = (e) => { e.preventDefault(); if (F[at].read()) next(); }; form.append(sheet('form', head(T.slip.head), name, birth, worry), go); show(); return form;
    });
  }
  const wait = (sec, f) => { let t = 0; const h = (dt) => { t += dt; if (t >= sec) { W.hooks.delete(h); f(); } }; W.hooks.add(h); };

  /* ---------- 菜名：放在每一碟前面的小紙條，跟著 3D 走 ---------- */
  const board = document.getElementById('tags'); let tags = [], quiet = true;
  function tag(d, i, c) {
    const b = el('button', 'tag'); b.type = 'button'; b.append(el('b', '', CARDS[c.n].food), el('span', '', c.name), mark()); b.tabIndex = -1; board.append(b); const t = { d, b, c }; tags[i] = t; follow(); requestAnimationFrame(() => requestAnimationFrame(() => b.classList.add('in')));
  }
  const follow = () => { for (const t of tags) { if (!t) continue; const s = t.d.s ?? 1, p = W.project([t.d.pos[0], t.d.pos[1] + 0.004, t.d.pos[2] - 0.064 * s]); t.b.style.transform = `translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px)`; } };
  W.after.add(() => { if (tags.length && !quiet) follow(); });
  const pick = (q, next, hit, read = []) => ui.ask((done) => { for (const [i, t] of tags.entries()) { t.b.onclick = () => done(i); t.b.tabIndex = 0; t.b.classList.toggle('read', !!read[i]); } return panel('pick2', lines('p', 'note', q), btn(next, 'paper', () => done('next'))); }, hit).then((v) => { for (const t of tags) { t.b.onclick = null; t.b.tabIndex = -1; } return v; });

  /* ---------- 解讀卡：官方原文，一字不改 ---------- */
  const story = (c) => { const f = document.createDocumentFragment(); f.append(el('p', 'keys', c.keywords.join('・')), ...c.paragraphs.map((p) => para('say', p))); if (c.note) f.append(para('last', c.note)); return f; };
  // 比較長的紙，裡面自己上下滑；下面還有沒看完的，最下面就淡掉
  const long = (cls, ...kids) => { const box = el('div', 'scroll'), s = sheet(cls, box), fade = () => { s.classList.toggle('end', box.scrollTop + box.clientHeight > box.scrollHeight - 12); s.classList.toggle('down', box.scrollTop > 6); }; box.tabIndex = 0; box.append(...kids); box.onscroll = fade; requestAnimationFrame(fade); return s; };
  function reading(c, label = T.putDown) {
    return ui.ask((done) => { const h = el('header'), t = el('div'); t.append(el('h2', '', CARDS[c.n].food), el('p', 'card', c.name)); h.append(t, teaser(c.teaser)); return panel('read', long('recipe', h, story(c)), btn(label, 'paper', () => { snd.paper(0.4); done(); })); });
  }

  /* ---------- 結帳單：選方案、勾同意，送出就去付款（night.js 的 billScene 接手）。note：剛才沒連上，要說的那一句 ---------- */
  function bill(S, note) {
    return ui.ask((done) => {
      const B = T.bill, form = el('form', 'panel order bill'), item = el('div', 'item'), foot = el('div', 'pay'), list = el('div', 'ticks'), sum = el('p', 'sum'), total = el('b'), go = btn(B.pay, 'paper'), text = go.lastChild, label = (t) => { text.replaceChildren(t || B.pay, ...(t || API ? [] : [el('small', '', B.mock)])); }; let plan = B.plans.find((p) => p.k === S.plan) || B.plans[0], yes = !!note; form.noValidate = true; go.type = 'submit';
      item.append(el('b', '', B.what), el('small', '', B.also), signature(S.name, 46)); list.setAttribute('role', 'radiogroup'); const paint = () => { for (const [i, b] of [...list.children].entries()) { const on = B.plans[i] === plan; b.classList.toggle('on', on); b.setAttribute('aria-checked', on); } total.textContent = B.cur + money(plan.price); box.classList.toggle('on', yes); box.setAttribute('aria-checked', yes); if (yes) { agree.classList.remove('bad'); label(); } };
      for (const p of B.plans) { const b = el('button', 'tick plan'), i = el('i'), t = el('span'); b.type = 'button'; b.setAttribute('role', 'radio'); i.append(mark()); const n = el('b'); n.append(...p.name.split(/(?=＋)/).map((x) => el('span', 'ph', x))); t.append(n, ...[p.note].flat().map((x) => lines('small', '', x))); b.append(i, t, el('em', '', money(p.price))); b.onclick = () => { plan = p; snd.pencil(1, 0.12); paint(); }; list.append(b); }
      // 同意那一格：點方框、點字都算；中間那幾個字點下去，打開購買須知
      const agree = el('div', 'agree'), box = el('button', 'box'), say = el('p'), more = small(B.agree[1], () => terms()), tap = () => { yes = !yes; snd.pencil(1, 0.12); paint(); }; box.type = 'button'; box.setAttribute('role', 'checkbox'); box.setAttribute('aria-labelledby', say.id = 'agree'); box.append(el('i')); box.firstChild.append(mark()); box.onclick = tap; say.onclick = (e) => { if (!more.contains(e.target)) tap(); }; const link2 = el('span', 'nb'); link2.append(more, B.agree[2]); say.append(B.agree[0], link2, ...ends(B.agree[3])); agree.append(box, say);
      const terms = () => {
        const C = T.terms, h = el('header'), t = el('div'), kids = C.parts.flatMap(([title, ...p]) => [el('h3', '', title), ...p.map((x) => { const e = el('p'), [a, b] = (x[plan.k] || x).split(C.line[0]); if (b == null) e.append(...ends(a)); else { const l = el('a', '', C.line[0]); l.href = C.line[1]; l.target = '_blank'; l.rel = 'noopener noreferrer'; e.append(a, l, ...ends(b)); } return e; })]);
        t.append(el('h2', '', C.head)); h.append(t, el('p', 'which', `${plan.name}　${B.cur}${money(plan.price)}`)); const s = long('terms', h, ...kids), esc = (e) => { if (e.key === 'Escape') shut(); }, shut = () => { removeEventListener('keydown', esc); snd.paper(0.4); s.remove(); b.remove(); form.classList.remove('reading'); more.focus({ preventScroll: true }); }, b = btn(C.back, 'paper', shut);
        snd.paper(0.6); form.classList.add('reading'); form.append(s, b); b.focus({ preventScroll: true }); addEventListener('keydown', esc);
      };
      sum.append(el('span', '', B.sum), total); label(); paint();
      // 沒勾就按結帳：那一格變紅、按鈕說明白；紙比畫面長的時候它在最下面，捲過去給他看
      form.onsubmit = (e) => { e.preventDefault(); if (!yes) { agree.classList.add('bad'); box.focus({ preventScroll: true }); label(document.getElementById('live').textContent = B.first); const a = form.parentElement; a.scrollTo({ top: a.scrollHeight, behavior: reduced ? 'auto' : 'smooth' }); return; } S.plan = plan.k; snd.paper(0.8); ui.haptic(12); done(plan.k); };
      foot.append(go, link(B.back, () => done(null))); form.append(sheet('form', head(B.head), item, list, lines('p', 'how', B.how), sum, agree), ...(note ? [lines('p', 'note mock', note)] : []), foot); return form;
    });
  }
  const choice = (q, yes, no) => ui.ask((done) => panel('', lines('h2', 'ask', q), btn(yes, 'paper', () => done(true)), link(no, () => done(false))));

  /* ---------- 結尾 ---------- */
  function finish({ again, book }) {
    return new Promise(() => { const E = T.end, p = panel('end2', lines('h2', 'ask', E.title), btn(E.book, 'paper', book)), r = el('div', 'row'), a = el('a', 'link', E.site); a.href = E.url; a.target = '_blank'; a.rel = 'noopener'; r.append(a, link(E.again, again)); p.append(r); ui.panel(p); });
  }

  const P = {
    HAND, order, reading, bill, choice, finish, tag, pick,
    quiet(v) { quiet = v; board.classList.toggle('quiet', v); if (!v) follow(); }, clear() { for (const t of tags) t?.b.remove(); tags = []; },
  };
  P.book = createBook(W, ui, snd, { reduced, HAND, story, signature, para }); return P;
}
