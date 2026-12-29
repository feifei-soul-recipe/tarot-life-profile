/* 食譜本：一本舊帳本。前五頁是官方的免費內容，全部看得到；
   後面幾頁被湯打濕，一灘湯漬跨過好幾行。暈開的字是亂數畫的筆畫，沒有藏答案（見 ink.js 的 scrawl 和 soak）。
   頁面用官方原文，不改字；暈開的句子在 story.js 的 WET。 */
import { T, WET, WORRY } from './story.js';
import { CARDS } from '../cards.js';
import { balance } from './official.js';
import { el, lines, btn, ICON } from '../ui.js';
import { words as cut } from '../text.js';
import { scrawl, sketch, soak, mist, drawInk } from './ink.js';

/* 一段字切成詞，分成前面和最後幾個字。最後幾個字要綁在一起，才不會只剩一個字掉到下一行；綁的是完整的詞，不會把「所有」切成「所／有」。
   旁邊落單的一個字也一起帶走（「跨／領域合作」「掌控／感的一年」都不好讀）；不用帶的：前面是標點、自己是引號開頭、前面是「接收得到」的到這種本來就在尾巴的字 */
const lone = (w) => [...w.replace(/[，。、；：？！…「」『』《》（）了著過的得地嗎吧呢們]/g, '')].length < 2, stop = (w, more = '') => new RegExp(`[，。、；：？！…${more}]$`).test(w);
export const tail = (text, n = 4) => { const w = cut(text); let i = w.length, k = 0; while (i && (k < n || (k < 8 && !/^[「『《（]/.test(w[i]) && (lone(w[i]) || lone(w[i - 1])) && !stop(w[i - 1], lone(w[i]) ? '' : '到來去住完見起出掉')))) k += [...w[--i]].length; return [w.slice(0, i), w.slice(i).join('')]; };
/* 短句只在詞和詞中間換行：.hold 不讓字自己斷開，這裡用 wbr 標出可以換的位置（引號後面只有一個字時不換，「『我」要跟著「感覺到了」） */
const gap = (p) => { if (p.lastChild) p.append(el('wbr')); }, put = (p, text, end) => { const [a, b] = end ? tail(text) : [cut(text), '']; let q = false; for (const w of a) { if (!q && !/^[，。、；：？！」』》）]/.test(w)) gap(p); p.append(w); q = /^[「『《（].$/.test(w); } if (b) { gap(p); p.append(el('span', 'nb', b)); } };
const held = (cls, text) => { const p = el('p', cls); p.classList.add('hold'); put(p, text, true); return p; };
export const teaser = (text) => { const p = lines('p', 'teaser hold', text); for (const s of p.children) { const t = s.textContent; s.textContent = ''; put(s, t); } return p; };
export function createBook(W, ui, snd, { reduced, story, signature, para }) {
  const host = document.getElementById('book'), root = document.getElementById('ui'), B = T.pages, wait = (sec) => new Promise((ok) => { let t = 0; const h = (dt) => { t += dt; if (t >= sec) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); });

  /* ---------- 每一頁 ---------- */
  const page = (title, ...kids) => { const p = el('article', 'leaf'), s = el('div', 'scroll'), t = el('div', 'text'); s.tabIndex = -1; t.append(el('h2', title.length > 9 ? 'long' : '', title), ...kids.filter(Boolean)); s.append(t); p.append(s, el('i', 'shade')); const edge = () => { p.classList.toggle('down', s.scrollTop > 4); p.classList.toggle('more', s.scrollTop + s.clientHeight < s.scrollHeight - 60); }, look = new ResizeObserver(edge); s.onscroll = edge; look.observe(s); look.observe(t); return p; };          // 上面或下面還有字，那一邊就淡出去（60：頁尾本來就留白的兩行）
  // 可以展開的一段：先看到名字和一句話，點開是整段官方解讀
  function fold(c, { tag, open } = {}) {
    const s = el('section', 'fold'), b = el('button', 'row2'), t = el('span', 'who3'), m = el('span', 'more2'), d = el('div', 'body'), i = el('div', 'in'); b.type = 'button'; t.append(el('b', '', CARDS[c.n].food), el('span', '', c.name)); if (tag) t.append(el('em', '', tag)); b.append(t, m); i.append(story(c)); d.append(i);
    const set = (v) => { s.classList.toggle('on', v); b.setAttribute('aria-expanded', v); m.textContent = v ? B.close : B.open; d.inert = !v; }; b.onclick = () => { snd.page?.(0.25); set(!s.classList.contains('on')); }; set(!!open); s.append(b, teaser(c.teaser), d); s.set = set; s.n = c.n; return s;
  }
  function build(F, S) {
    const uniq = F.cards.filter((c, i, a) => a.findIndex((d) => d.n === c.n) === i), hero = uniq.reduce((a, b) => (b.count > a.count ? b : a)), other = uniq.find((c) => c !== hero) || hero, odd = F.hidden.find((c) => !uniq.some((d) => d.n === c.n)) || F.hidden[0], next = F.journey[F.journey.findIndex((j) => j.now) + 1], D = { A: hero.name, B: other.name, H: odd.name, N: next?.name || '', balance: balance(hero.n) };
    // 句子裡的 [4] 換成四個空位，像真的字一樣會換行；墨和湯漬等排好版再整頁一起畫（steep）。{A} 換成牌名。最後一個空位和後面的標點不分開，句號才不會自己掉到下一行
    // 最後幾個字、最後兩個空位不分開，下一行才不會只剩一個字
    const tie = (p) => { const e = p.lastChild; if (e.className === 'nb' && e.previousSibling?.className === 'blot') e.prepend(e.previousSibling); else if (e.className === 'blot' && e.previousSibling?.className === 'blot') { const k = el('span', 'nb'); k.append(e.previousSibling, e); p.append(k); } return p; };
    const wet = (k, no) => {
      const w = WET[k]; let i = 0; const cell = (first) => { const b = el('span', 'blot'); b.style.setProperty('--w', (0.90 + (++i * 37 + no * 11) % 17 / 80).toFixed(2) + 'em'); if (first) { b.setAttribute('role', 'img'); b.setAttribute('aria-label', T.ui.blot); } else b.setAttribute('aria-hidden', 'true'); return b; };
      const ps = w.lines.map((l) => { const p = el('p', 'say hold'), all = l.split(/(\[\d+\][，。、]?|\{\w+\})/).filter(Boolean); for (const part of all) { const m = part.match(/^\[(\d+)\]([，。、]?)$/), v = part.match(/^\{(\w+)\}$/); if (m) { gap(p); for (let n = +m[1], j = 1; j <= n; j++) { const b = cell(j === 1); if (j < n || !m[2]) p.append(b); else { const keep = el('span', 'nb'); keep.append(b, m[2]); p.append(keep); } } } else if (v && v[1] !== 'balance') p.append(el('b', 'card', D[v[1]])); else put(p, v ? D.balance : part, part === all[all.length - 1]); } return tie(p); });
      const mine = no === 2 && (S.worry?.k === 'other' ? B.wrote(S.worry.text) : WORRY.find((x) => x.k === S.worry?.k && x.label) && B.ticked(WORRY.find((x) => x.k === S.worry.k).label)), g = page(w.title, mine ? held('lead mine2', mine) : null, ...ps, para('of', B.of(w.of), 5)); g.wet = no; return g;
    };
    const list = (cards, at) => { const u = el('ul', 'menu2'); for (const c of cards) { const li = el('li'), b = el('button'); b.type = 'button'; b.append(el('b', '', CARDS[c.n].food), el('i'), el('span', '', c.count > 1 ? `${c.name} ×${c.count}` : c.name)); b.onclick = () => jump(at, c.n); li.append(b); u.append(li); } return u; };
    const year = (y, label) => { const s = el('section', 'yr'); s.append(el('p', 'cap', label), el('p', 'when', y.when), fold(y), para('say', y.text)); return s; }, five = () => { const o = el('ol', 'five'); for (const j of F.journey) { const li = el('li', j.now ? 'now' : ''); li.append(el('b', '', j.year), el('span', '', j.name), held('', j.line)); if (j.now) li.append(el('em', '', B.year.now)); o.append(li); } return o; };
    const worry = WORRY.find((w) => w.k === S.worry?.k)?.page || 'where';
    const sign = page(B.sign.title); sign.classList.add('mine'); { const box = el('div', 'name'); if (S.name?.ink) { const c = el('canvas'); c.setAttribute('role', 'img'); c.setAttribute('aria-label', T.ui.yourName); box.append(c); } else box.append(signature(S.name)); sign.querySelector('.text').append(box); }
    return [
      page(B.first.title, el('p', 'when', B.first.when), list(F.cards, 1), el('p', 'cap', B.first.under), list(F.hidden, 2)),
      page(B.six.title, el('p', 'lead', B.six.lead), ...uniq.map((c) => fold(c, { tag: c.count > 1 && B.six.times(c.count) }))),
      page(B.under.title, el('p', 'lead', B.under.lead), ...F.hidden.map((c) => fold(c))),
      page(B.whole.title, ...F.whole.flatMap((w) => [el('h3', '', w.title), para('say', w.text)])),
      page(B.year.title, year(F.annual, B.year.annual), year(F.birthday, B.year.birthday), el('p', 'cap', B.year.five), five()),
      wet('decide', 1), wet(worry, 2), wet('year', 3), wet('tune', 4), sign,
    ];
  }

  /* ---------- 被湯打濕的頁 ----------
     書翻開以後，趁客人看前幾頁的時候在背景一點一點畫好；畫面寬度變了，字會重新排，就重畫 */
  const words = (l) => [...l.querySelectorAll('.say')].flatMap((p) => { const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), a = []; while (w.nextNode()) a.push(w.currentNode); return a; }), dry = (l) => { l.querySelectorAll('.soak').forEach((c) => c.remove()); l.querySelectorAll('.damp').forEach((s) => s.replaceWith(s.textContent)); l.querySelectorAll('.say').forEach((p) => p.normalize()); };
  // 每個空位、每個字在哪裡。量的是一份看不見的副本：本尊可能還沒翻到，或正翻到一半
  function measure(l) {
    const c = l.cloneNode(true); c.className = 'leaf'; c.style.cssText = 'visibility:hidden;transition:none'; host.prepend(c); const t = c.querySelector('.text'), o = t.getBoundingClientRect(), fs = parseFloat(getComputedStyle(t).fontSize), g = document.createRange();
    const cells = [...c.querySelectorAll('.blot')].map((b) => { const r = b.getBoundingClientRect(); return { x: r.left - o.left, y: r.top - o.top - fs * 0.86, w: r.width, fs }; }), chars = words(c).map((n) => { let i = 0; return [...n.data].map((ch) => { g.setStart(n, i); g.setEnd(n, i += ch.length); const r = g.getBoundingClientRect(); return [ch, (r.left + r.right) / 2 - o.left, (r.top + r.bottom) / 2 - o.top]; }); }); c.remove(); return { cells, chars, w: o.width, h: o.height };
  }
  const lay = (l, c, name, { x, y, w, h }) => { c.className = `soak ${name}`; c.setAttribute('aria-hidden', 'true'); c.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px`; l.querySelector('.text').append(c); };
  let turnNo = 0; async function steep() {
    const me = ++turnNo, late = (ms) => new Promise((ok) => setTimeout(ok, ms)); await Promise.race([document.fonts?.ready, late(1500)]);
    for (const [k, l] of leaves.filter((l) => l.wet).entries()) {
      if (me !== turnNo || host.hidden) return; const wide = host.clientWidth; if (l.wide === wide) continue; dry(l); const m = measure(l), S = scrawl(m.cells, l.wet);
      if (!k && !l.classList.contains('ran')) { const c = document.createElement('canvas'), d = 1.3, h = Math.min(m.h, m.cells[m.cells.length - 1].y + 60), x = c.getContext('2d'); c.width = m.w * d; c.height = h * d; x.scale(d, d); sketch(x, S); lay(l, c, 'fresh', { x: 0, y: 0, w: m.w, h }); }          // 還沒打濕的樣子：看得出有字，看不出是什麼字（故意畫得粗一點，邊緣才會糊）。只有第一張會被看到
      const job = soak(m.cells, S, l.wet, m); let r, t = performance.now(); while (!(r = job.next()).done) if (performance.now() - t > 7) { await late(3); if (me !== turnNo) return; t = performance.now(); }
      lay(l, r.value.canvas, 'wet', r.value); words(l).forEach((n, j) => { const f = document.createDocumentFragment(); let run = null, was = -1; for (const [ch, x, y] of m.chars[j]) { const v = r.value.at(x, y); if (v !== was) { run = v ? el('span', v > 1 ? 'damp deep' : 'damp') : document.createTextNode(''); f.append(run); was = v; } if (v) run.textContent += ch; else run.data += ch; } n.replaceWith(f); }); l.wide = wide;
    }
  }
  let sized = 0; addEventListener('resize', () => { clearTimeout(sized); sized = setTimeout(() => { if (!host.hidden) steep(); }, 260); });

  /* ---------- 翻頁 ---------- */
  let leaves = [], at = 0, busy = false, more = 0, limit = Infinity, nav = null, onTurn = () => {};       // more：還在翻就又按了，翻完接著翻；limit：湯滾出來以前，最多翻到這一頁
  const jump = (to, n) => turn(to).then(() => { const f = [...leaves[to].querySelectorAll('.fold')].find((x) => x.n === n); if (!f) return; f.set(true); const s = leaves[to].firstChild; s.scrollTo({ top: Math.max(0, f.offsetTop - 14), behavior: reduced ? 'auto' : 'smooth' }); });
  async function turn(to) {
    if (to === at || to < 0 || to >= leaves.length || to > limit) return; if (busy) { more = Math.sign(to - at); return; } busy = true; const a = leaves[at], b = leaves[to], fwd = to > at; snd.page(0.8); ui.haptic(5); b.classList.remove('out', 'back'); b.inert = false; a.inert = true;
    if (fwd) host.insertBefore(b, a); else { b.classList.add('out'); host.append(b); void b.offsetWidth; } const m = fwd ? a : b, end = new Promise((ok) => { const f = () => { m.removeEventListener('transitionend', g); ok(); }, g = (e) => { if (e.target === m && e.propertyName === 'transform') f(); }; m.addEventListener('transitionend', g); setTimeout(f, reduced ? 60 : 760); });
    b.firstChild.scrollTop = b.top ?? 0; a.top = a.firstChild.scrollTop; if (fwd) a.classList.add('out'); else b.classList.remove('out'); at = to; paint(); await end; a.remove(); a.classList.remove('out'); busy = false; onTurn(at); if (more) { const d = more; more = 0; turn(at + d); }
  }
  const paint = () => { if (!nav) return; nav.no.textContent = `${at + 1} / ${leaves.length}`; nav.no.setAttribute('aria-label', T.ui.page(at + 1, leaves.length)); nav.prev.disabled = at === 0; nav.next.disabled = at === leaves.length - 1; };
  function bar() {
    const d = el('div', 'turns'), ic = (svg, label, on) => { const b = el('button', 'ic'); b.type = 'button'; b.innerHTML = svg; b.setAttribute('aria-label', label); b.onclick = on; return b; }, prev = ic(ICON.prev, T.ui.prev, () => turn(at - 1)), next = ic(ICON.next, T.ui.next, () => turn(at + 1)), no = el('span'); d.append(prev, no, next); nav = { ...nav, d, prev, next, no }; paint(); ui.put(d); return d;
  }
  // 往左右滑也可以翻；上下滑是看這一頁的下面
  let from = null; host.addEventListener('pointerdown', (e) => { from = e.target.closest('.mist') ? null : [e.clientX, e.clientY]; }); host.addEventListener('pointerup', (e) => { if (!from || !nav?.d?.isConnected) return; const dx = e.clientX - from[0], dy = e.clientY - from[1]; from = null; if (Math.abs(dx) > 46 && Math.abs(dx) > Math.abs(dy) * 1.7) turn(at + (dx < 0 ? 1 : -1)); }); host.addEventListener('pointercancel', () => { from = null; });
  addEventListener('keydown', (e) => { if (!nav?.d?.isConnected || host.hidden) return; if (e.key === 'ArrowRight') turn(at + 1); if (e.key === 'ArrowLeft') turn(at - 1); });

  function show() { host.replaceChildren(leaves[at]); leaves[at].classList.remove('out'); leaves[at].inert = false; host.hidden = false; root.classList.add('booking'); requestAnimationFrame(() => requestAnimationFrame(() => host.classList.add('in'))); setTimeout(() => { if (host.classList.contains('in')) W.plug.rest = true; }, reduced ? 50 : 900); }
  async function shut() { W.plug.rest = false; ui.hide(); nav = null; host.classList.remove('in'); snd.page(0.6); await wait(reduced ? 0.05 : 0.55); host.hidden = true; host.replaceChildren(); root.classList.remove('booking'); }
  const arrive = (n) => new Promise((ok) => { if (at >= n) return ok(); onTurn = (i) => { if (i >= n) { onTurn = () => {}; ok(); } }; });

  // 湯滾出來：先是霧，霧裡的字化開；擦掉霧，看到的已經是暈開的樣子
  async function spill(boil) {
    const she = (t) => ui.say(t, { who: 'c' }); ui.hide(); await wait(0.5); boil(); const m = mist(host, { reduced }); m.el.classList.add('rise'); wait(0.9).then(() => { for (const l of leaves) if (l.wet) l.classList.add('ran'); setTimeout(() => host.querySelectorAll('.fresh').forEach((c) => c.remove()), 3000); }); await wait(0.6); await she(T.spill[0]); for (let i = 0; i < 30 && !leaves[at].wide; i++) await wait(0.1);          // 手機慢的話，等這一頁畫好再讓人擦
    const phone = matchMedia('(pointer:coarse)').matches, go = btn(phone ? T.wipe.phone : T.wipe.desk, 'call soft', () => { gone = true; }); let gone = false; ui.put(go); let idle = 0; await new Promise((ok) => { const h = (dt) => { idle += dt; if (gone || m.wiped > 0.42 || idle > (m.touched ? 9 : 14)) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); }); ui.hide(); m.clear(1.3); await wait(0.9);
    await she(T.spill[1]); await ui.say(T.wiped);
  }
  // 最後一頁：名字一筆一筆寫出來，是你自己剛剛寫的字
  async function signing(S) {
    const box = leaves[at].querySelector('.name'), c = box.querySelector('canvas'); await wait(0.7);
    if (c) { const r = box.getBoundingClientRect(), d = Math.min(3, devicePixelRatio || 1), x = c.getContext('2d'), n = S.name.ink.reduce((v, s) => v + s.length, 0), sec = Math.min(3.2, 0.9 + S.name.ink.length * 0.16), starts = S.name.ink.reduce((a, s) => [...a, a[a.length - 1] + s.length], [0]); c.width = r.width * d; c.height = r.height * d; let t = 0, k = 0; await new Promise((ok) => { const h = (dt) => { t = Math.min(1, t + dt / sec); x.clearRect(0, 0, c.width, c.height); drawInk(x, S.name.ink, [18 * d, 14 * d, c.width - 36 * d, c.height - 28 * d], { t, most: 1.2 }); while (k < starts.length - 1 && starts[k] <= t * n) { snd.pencil(1, 0.16); k++; } if (t >= 1) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); }); }
    else { box.classList.add('in'); for (let i = 0; i < 5; i++) { snd.pencil(1, 0.14); await wait(0.17); } }
    await wait(0.5); await ui.say(c ? T.sign.hand : T.sign.typed);
  }

  /* 翻這本食譜。story 模式：湯會滾出來，最後看到自己的名字；review：看過的人回來翻，沒有霧，隨時可以合上 */
  return async function open(F, S, { boil = () => {}, review = false } = {}) {
    if (!leaves.length || leaves.k !== F.k + JSON.stringify([S.name, S.worry])) { leaves = build(F, S); leaves.k = F.k + JSON.stringify([S.name, S.worry]); } at = more = 0; busy = false; for (const l of leaves) l.top = 0; const first = leaves.findIndex((l) => l.wet), close = btn(T.signAfter, 'paper'); if (review) for (const l of leaves) l.classList.add('ran');
    limit = review ? Infinity : first; show(); steep(); await wait(0.7); bar(); if (review) { redraw(S); await new Promise((ok) => { close.classList.add('shut'); close.onclick = ok; nav.d.append(close); }); await shut(); return; }
    await arrive(first); more = 0; await spill(boil); limit = Infinity; bar(); const talk = ui.say(T.yours[0], { who: 'c', flow: true }).then(() => ui.say(T.yours[1], { who: 'c', flow: true })); const last = leaves.length - 1; await arrive(last); await talk; while (busy || at !== last) { await arrive(last); await wait(0.05); } ui.hide(); await signing(S);          // 他還在說話就往回翻的人：等翻回最後一頁，再寫名字
    await new Promise((ok) => { bar(); close.classList.add('shut'); close.onclick = ok; nav.next.replaceWith(close); }); await shut();
  };
  function redraw(S) { const l = leaves[leaves.length - 1]; if (!S.name?.ink) { l.querySelector('.name').classList.add('in'); return; } const run = onTurn; onTurn = (i) => { run(i); if (i !== leaves.length - 1) return; const box = l.querySelector('.name'), c = box.querySelector('canvas'), r = box.getBoundingClientRect(), d = Math.min(3, devicePixelRatio || 1); c.width = r.width * d; c.height = r.height * d; drawInk(c.getContext('2d'), S.name.ink, [18 * d, 14 * d, c.width - 36 * d, c.height - 28 * d], { most: 1.2 }); }; }
}
