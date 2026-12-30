/* 配方巷大廳：開機、三扇門、畫面上的字和按鈕。
   走路和看四周在 body.js，碰得到的東西在 things.js，走不出去的那幾圈在 loop.js 和 ending.js；
   文字和連結在 story.js，東西長什麼樣在 street.js、back.js、signs.js。 */
import { createWorld, v3, m4, clamp, ease } from '../world.js';
import { createSound } from '../sound.js';
import { progress, el, lines, btn, link, ICON, askTilt } from '../ui.js';
import { loadFonts } from '../fonts.js';
import { createOutside } from '../second/outside.js';
import { createStreet, RECTS, MARKS, PUD } from './street.js';
import { createBody, EYE } from './body.js';
import { createThings } from './things.js';
import { createLoop } from './loop.js';
import { T, LINKS as OWN } from './story.js';
import { T as FIRST } from '../story.js';
import { CARDS } from '../cards.js';

const $ = (id) => document.getElementById(id), root = $('ui'), reduced = matchMedia('(prefers-reduced-motion: reduce)').matches, phone = matchMedia('(pointer:coarse)').matches, HAND = '"LXGW WenKai TC","Kaiti TC","BiauKai","Noto Serif TC",serif';
const LINKS = { ...OWN, ...globalThis.LANE_LINKS };                       // 預覽版可以換掉連結
const read = (where, k) => { try { return JSON.parse(window[where].getItem(k)); } catch { return null; } }, save = (where, k, v) => { try { v == null ? window[where].removeItem(k) : window[where].setItem(k, JSON.stringify(v)); } catch { /* 無痕模式可能不給存，那就不存 */ } };
const ZW = -1.905, GY = -1.02, HREF = { back: LINKS.first, second: LINKS.second, shop: LINKS.manual };

/* 門前站的位置和看的地方；tall 是直的手機 */
const STOPS = {
  start:  { eye: [-0.55, EYE, -6.55], at: [0.10, 0.02, ZW], tall: { eye: [-0.75, EYE, -6.85] } },
  back:   { eye: [4.55, EYE, -4.15], at: [4.88, 0.16, ZW], tall: { eye: [4.60, EYE, -4.75], at: [4.88, -0.12, ZW] } },
  second: { eye: [-0.42, EYE, -4.00], at: [0.06, 0.08, ZW], tall: { eye: [-0.42, EYE, -4.65], at: [0.04, -0.14, ZW] } },
  board:  { eye: [-2.52, EYE, -3.35], at: [-2.62, 0.38, ZW], tall: { eye: [-2.50, EYE, -4.05], at: [-2.62, 0.20, ZW] } },
  shop:   { eye: [-4.75, EYE, -6.10], at: [-5.35, 0.28, ZW], tall: { eye: [-4.55, EYE, -6.35], at: [-5.12, 0.10, ZW] } },
  puddle: { eye: [2.05, EYE + 0.10, -5.55], at: [2.05, GY, -4.20], tall: { eye: [2.05, EYE + 0.10, -5.45], at: [2.05, GY, -4.32] } },
};
const DOORS = ['back', 'second', 'board', 'shop'], TAG = { back: [4.90, 1.36], second: [0.06, 1.33], board: [-2.62, 1.22], shop: [-4.95, 1.42] };

/* ---------- 沒有 3D 也進得了門 ---------- */
document.querySelectorAll('.direct a').forEach((a, i) => { a.href = [LINKS.first, LINKS.second, LINKS.manual][i]; });
// 廚房裡這些材質的凹凸，進門以前隔著花玻璃看不出來，先用平均值，進巷子以後再補
const FLAT = { board: [128, 128, 142], cabinet: [128, 128, 122], counter: [128, 128, 104], enamel: [128, 128, 41], glaze: [128, 128, 52], iron: [128, 128, 143], linen: [128, 128, 219], plaster: [128, 128, 209] };
function plain(text, again) { const box = el('div', 'doors'); for (const k of ['back', 'second', 'shop']) box.append(anchor(T.places[k].tag, HREF[k])); const o = $('over'); o.replaceChildren(...[lines('p', 'ask', text), box, again && link(T.retry, () => location.reload())].filter(Boolean)); o.hidden = false; }
function anchor(label, href, cls = '') { const a = el('a', 'btn ' + cls); a.href = href; a.append(el('span', '', label)); return a; }

async function boot() {
  const seen = { back: !!read('localStorage', 'kitchen.seen'), second: !!read('localStorage', 'kitchen.second.seen') }; let up = false; const load = (k) => { if (!up) progress(k, T.loading); }; load(0);
  loadFonts({ serif: [T, CARDS, FIRST.ui], sans: [T, FIRST.ui, FIRST.birthNote, Object.values(CARDS).map((c) => c.food)], hand: [T, FIRST.knocks], bold: [T, Object.values(CARDS).map((c) => [c.name, c.food])] }); $('title').querySelector('.hint').textContent = phone ? T.hint.phone : T.hint.desk;
  const probe = document.createElement('canvas').getContext('webgl2'); if (!probe) return plain(T.noGL); probe.getExtension('WEBGL_lose_context')?.loseContext();
  const snd = createSound(); let W, X, S;
  try {
    if (document.fonts?.load) await Promise.race([Promise.allSettled([document.fonts.load('600 90px "Noto Serif TC"', '靈魂配方使用手冊這條巷子尋人啟事心情販賣機'), document.fonts.load(`46px ${HAND}`, '如果人生像做菜第一夜二號菲慢火煮開千種味'), document.fonts.load('700 90px "Noto Sans TC"', '配方巷22號愚者公用電話')]), new Promise((r) => setTimeout(r, 3500))]);
    W = await createWorld($('scene'), { onProgress: (k) => load(k * 0.9), reduced, skip: ['knife', 'daikon', 'key', 'slip', 'ladle', 'slice0', 'slice1', 'slice2'], flat: FLAT, small: ['counter', 'lm'] }); if (!W) return plain(T.noGL); W.plug.brisk = 0.0205;                      // 走路要順：慢到每秒四十八格以下，就把畫面縮小一點
    S = createStreet(W, { HAND, reduced }); X = await createOutside(W, { slip: seen.back ? 'slip1' : 'slip0', hall: S.hall }); load(1); up = true;
  } catch (e) { console.error(e); return plain(T.noLoad, true); }
  $('scene').addEventListener('webglcontextlost', (e) => { e.preventDefault(); plain(T.noLoad, true); });

  /* ---------- 屋裡：燈亮著，湯滾著，沒有人 ---------- */
  const { st, nodes, cam, to } = W; Object.assign(st, { run: false, lamp: 1, ext: 0.35, vig: 0.42, exposure: 1.35, flame: 0.75, dust: 0 }); st.man.a = 0; Object.assign(st.soup, { level: 0.0705, mix: 0, boil: 0.35 }); st.steam.pot = 0.85;
  for (const n of ['knife', 'daikon', 'key', 'slip']) nodes[n].on = false; nodes.door.on = true; X.door(0); X.set(true); X.street = 1.45; X.glow = 0.9;

  const act = $('act'), over = $('over'), sayBox = $('say'), body = createBody(W, S, { snd, reduced, phone, root, act }), { me, aim } = body; let place = null, epoch = 0, busy = false, sayT = 0, modal = false, things = null, loop = null;
  const tall = () => W.aspect < 0.8, wait = (sec) => new Promise((r) => setTimeout(r, sec * 1000));
  const stop = (k) => { const s = STOPS[k], v = tall() ? { ...s, ...s.tall } : s, d = v3.sub(v.at, v.eye); return { x: v.eye[0], y: v.eye[1], z: v.eye[2], yaw: Math.atan2(-d[0], d[2]), pitch: Math.atan2(d[1], Math.hypot(d[0], d[2])) }; };
  body.cut(stop('start'));

  /* ---------- 字幕、面板、紙 ---------- */
  const hush = () => { clearTimeout(sayT); for (const b of [...sayBox.children]) { b.classList.add('out'); setTimeout(() => b.remove(), 340); } root.classList.remove('has-text'); };
  const say = (t, sec = 4.2, who = '', big = false) => { hush(); const b = el('div', `line n all${big ? ' big' : ''}`); if (who) b.append(el('p', 'who', who)); b.append(lines('p', '', t)); sayBox.append(b); $('live').textContent = t; root.classList.add('has-text'); sayT = setTimeout(hush, sec * 1000); };
  new ResizeObserver(() => root.style.setProperty('--panel', act.offsetHeight + 'px')).observe(act);
  const show = (p) => { act.replaceChildren(...(p ? [p] : [])); root.classList.toggle('has-panel', !!p); }, panel = (...kids) => { const k = kids.filter(Boolean); if (!k.length) return show(null); const p = el('div', 'panel place'); p.append(...k); show(p); };
  const offer = (label, fn) => { if (label) body.halt(); $('offer').replaceChildren(...(label ? [btn(label, 'call', fn)] : [])); root.classList.toggle('has-offer', !!label); };
  let shut = () => {}; const sheet = (title, ...kids) => { body.halt(); const back = document.activeElement, p = el('div', 'leaf'); p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', title); p.tabIndex = -1; p.append(el('h2', '', title), ...kids); shut = () => { over.hidden = true; over.replaceChildren(); over.onclick = null; root.classList.remove('has-over'); if (back?.isConnected) back.focus({ preventScroll: true }); }; over.replaceChildren(p, btn(T.ui.close, 'call', () => shut())); over.hidden = false; over.scrollTop = 0; over.onclick = (e) => { if (e.target === over) shut(); }; root.classList.add('has-over'); snd.paper(0.8); p.focus({ preventScroll: true }); };
  // 同一個網站就先暗下來再走；別的網站交給瀏覽器。here：不用走近，直接暗
  const leaveTo = (a, here) => a.addEventListener('click', (e) => {
    save('sessionStorage', 'lane.at', place); if (new URL(a.href, location.href).origin !== location.origin || e.metaKey || e.ctrlKey) return; e.preventDefault(); root.classList.add('leaving'); snd.hush(0.8); if (!here) { const o = near(PX[place] ?? 0), t = place === 'second' ? [0.10, -2.5] : place === 'shop' ? [-6.45, -2.7] : [4.9, -2.6]; body.go({ x: t[0] + o, z: t[1], yaw: 0, pitch: 0 }, 1.5); } setTimeout(() => { location.href = a.href; }, reduced ? 100 : 900);
  });
  // 路燈、招牌一起暗一下，暗的時候做 f
  const dim = async (f) => { const s = reduced ? 0.25 : 0.12, all = f ? ['lamps', 'vend', 'shop'] : ['lamps']; for (const k of all) to(S, k, f ? 0.03 : 0.25, s); await wait(s + 0.05); f?.(); await wait(0.14); for (const k of all) to(S, k, 1, 0.4); };

  /* ---------- 三扇門、布告欄 ---------- */
  const PX = { back: 4.9, second: 0.06, board: -2.62, shop: -4.95, puddle: PUD[0] }, near = (x) => S.mains.reduce((a, o) => (Math.abs(o + x - me.x) < Math.abs(a + x - me.x) ? o : a), 0);
  const leave = () => { epoch++; A.was = things.close(); panel(); hush(); place = null; body.slow = false; S.gaze = null; to(S, 'card', 0, 0.5); return epoch; };
  const away = () => { const p = place; leave(); body.go(A.was || { y: EYE, z: p ? (tall() ? -6.3 : -5.7) : clamp(aim.z, -6.6, -3.4), pitch: -0.05 }); };
  const door = (k, ask) => { const P = T.places[k]; panel(el('p', 'tag', P.tag), el('h2', '', P.name), lines('p', '', P.line), ask, link(T.ui.back, away)); };
  const opened = (k) => { const P = T.places[k], a = anchor(P.go, HREF[k], 'paper'); leaveTo(a); panel(el('p', 'tag', P.tag), el('h2', '', P.name), lines('p', '', P.done), a, link(T.ui.back, away)); };
  function arrive(k) {
    const P = T.places[k], e = epoch;
    if (k === 'back') return S.lit ? opened(k) : door(k, btn(P.ask, 'call', async () => { if (busy) return; busy = true; to(S, 'pull', -0.07, 0.10); setTimeout(() => to(S, 'pull', 0, 0.35, ease.back), 130); snd.lampClick(true); for (const [v, s] of [[0.7, 0.05], [0.1, 0.09], [0.9, 0.05], [0.35, 0.12], [1, 0.4]]) { if (reduced && v < 1) continue; await to(S, 'lit', v, s); } busy = false; if (e === epoch) opened(k); }));
    if (k === 'second') { if (X.open) return opened(k); let n = 0; const b = btn(P.ask[0], 'call', () => { if (busy) return; snd.knock([0]); if (!reduced) try { navigator.vibrate?.(12); } catch { /* 不支援震動就算了 */ } n++; if (n < 3) { b.lastChild.textContent = P.ask[n]; return; } busy = true; b.disabled = true; setTimeout(async () => { snd.unlatch(0.5); snd.creak(1.3, 0.35); const o = { a: 0 }, h = () => X.door(o.a); W.hooks.add(h); await to(o, 'a', 26, reduced ? 0.1 : 1.6, ease.out); W.hooks.delete(h); X.door(26); busy = false; if (e === epoch) opened(k); }, 650); }); return door(k, b); }
    if (k === 'shop') return opened(k);
    if (k === 'board') return door(k, btn(P.ask, 'call', about));
  }
  function about() {
    const Q = T.about, ul = el('ul'); for (const [n, t, k] of Q.doors) { const li = el('li'), b = el('button'); b.type = 'button'; b.append(el('b', '', n), lines('span', '', t)); b.onclick = () => { shut(); visit(k); }; li.append(b); ul.append(li); }
    const f = el('p', 'find'); for (const [t, h] of [[Q.line, LINKS.line], [Q.ig, LINKS.ig]]) { const a = el('a', '', t); a.href = h; a.target = '_blank'; a.rel = 'noopener noreferrer'; f.append(a); } sheet(Q.head, ...Q.text.map((t) => lines('p', '', t)), ul, f);
  }
  // 走到某扇門前面；太遠的話，眨一下眼就到
  async function visit(k, o = near(PX[k])) { const e = leave(); place = k; body.slow = true; const s = stop(k); s.x += o; if (DOORS.includes(k)) loop.trail([PX[k], 0, ZW], o); const ok = await (Math.abs(s.x - me.x) > 13 ? body.jump(s) : body.go(s)); if (e !== epoch || !ok) return false; if (DOORS.includes(k)) arrive(k); return true; }
  const stroll = (x, z) => { if (place || things.cur) leave(); const d = [x - me.x, z - me.z], l = Math.hypot(...d) || 1, k = Math.min(1, 7.5 / l); body.go({ x: me.x + d[0] * k, z: clamp(me.z + d[1] * k, -6.7, -3.1), y: EYE }); };
  // 左右兩個箭頭：往那一邊的下一站。巷子是一圈，空巷也算一站
  function hop(side) {
    const d = Math.cos(me.yaw) >= 0 ? -side : side, x = body.goal, list = S.mains.flatMap((o) => DOORS.map((k) => ({ k, o, x: PX[k] + o }))).concat(S.blanks.filter((b) => b.hi - b.lo > 8).map((b) => ({ x: b.c }))), q = list.filter((s) => (s.x - x) * d > 1.2).sort((a, b) => Math.abs(a.x - x) - Math.abs(b.x - x))[0];
    if (!q) return; if (q.k) return visit(q.k, q.o); leave(); body.go({ x: q.x, y: EYE, z: -5.0, yaw: d > 0 ? -Math.PI / 2 : Math.PI / 2, pitch: -0.03 });
  }

  /* ---------- 水窪、貓 ---------- */
  let last = 0; async function puddle(o) {
    if (place !== 'puddle' && !(await visit('puddle', o))) return; const e = epoch; snd.step(1); S.splash(PUD[0] + near(PUD[0]), PUD[1], 1.4); let n; do n = 1 + Math.floor(Math.random() * 22); while (n === last); last = n; await to(S, 'card', 0, 0.35); if (e !== epoch) return;
    S.paintCard(n, CARDS[n]); snd.note(62 + (n * 7) % 12, 0.4); to(S, 'card', 1, 1.6, ease.out); panel(el('h2', '', CARDS[n].name), lines('p', '', CARDS[n].teaser), btn(T.gadgets.puddle.again, 'call', () => puddle()), link(T.ui.back, away)); $('live').textContent = T.gadgets.puddle.say(CARDS[n]);
  }
  const cat = () => { snd.meow(0.8); if (!reduced) try { navigator.vibrate?.([20, 40, 20, 40, 20]); } catch { /* 不支援震動就算了 */ } const k = !seen.back && !S.lit ? 'back' : !seen.second && !X.open ? 'second' : 'shop'; S.gaze = { back: [4.9, 0.2, -2.6], second: [0.1, 0.4, -2.2], shop: [-5, 0.2, -2.8] }[k]; setTimeout(() => { S.gaze = null; }, 4500); say(T.gadgets.cat.say[k]); };

  /* ---------- 其他檔案要用的 ---------- */
  const A = { act, W, S, X, st, to, snd, body, reduced, phone, say, hush, panel, show, offer, sheet, shut: () => shut(), leave, away, visit, anchor, leaveTo, dim, wait, cat, read, save, links: LINKS, nav: $('spots'), was: null, get epoch() { return epoch; }, get place() { return place; }, get modal() { return modal; }, set modal(v) { modal = body.lock = v; }, get things() { return things; }, get loop() { return loop; }, get free() { return body.on && !place && !modal && !busy && !things.cur && over.hidden && !root.classList.contains('leaving'); } };
  things = createThings(A); loop = createLoop(A); body.leave = () => { if (!modal) leave(); }; body.back = () => { if (!modal) away(); };

  /* ---------- 這一點指到什麼：先看有沒有東西，再看是不是門，最後是地上 ----------
     go 是過去；item 是一樣東西或一扇門（兩指放大也會過去），d 是多遠；same 是正在看的那一樣，
     near 是近看的時候沒點到別的，也當作點它 */
  function target(x, y) {
    const r = body.ray(x, y), e = cam.eye, c = things.cur, hit = things.at(r), self = c && { same: true, near: !hit, go: () => things.again(r) }; if (hit?.same) return self;
    if (hit) return hit.touch ? { go: () => things.touch(hit.k, hit.o) } : { item: true, d: hit.d, go: () => things.open(hit.k, hit.o) };
    if (r[2] > 0.02) { const t = (ZW - e[2]) / r[2], p = v3.mad(e, r, t); if (p[1] > GY && t < 15) for (const o of S.mains) for (const k in RECTS) { const q = RECTS[k], lx = p[0] - o; if (lx > q[0] && lx < q[1] && p[1] > q[2] && p[1] < q[3]) return place === k ? { same: true, go: () => act.querySelector('.btn')?.click() } : { item: true, d: t, go: () => visit(k, o) }; } }
    if (r[1] < -0.02) {
      const p = v3.mad(e, r, (GY - e[1]) / r[1]), o = S.org(p[0]), lx = p[0] - o; if (c && Math.hypot(p[0] - c.t.p[0] - c.o, p[2] - c.t.p[2]) < 1.5) return self;
      if (((lx - PUD[0]) / PUD[2]) ** 2 + ((p[2] - PUD[1]) / PUD[3]) ** 2 < 1) return { go: () => puddle(o) }; if (place === 'puddle') return null; for (const k in MARKS) if (Math.hypot(lx - MARKS[k][0], p[2] - MARKS[k][1]) < 0.42) return { go: () => visit(k, o) }; return { floor: true, go: () => stroll(p[0], p[2]) };
    }
    return self || (r[1] > 0.52 && S.lid) ? self || { go: () => { snd.plop(0.004); setTimeout(() => snd.plop(0.006), 180); setTimeout(() => snd.plop(0.003), 300); say(T.touch.umbrella); } } : null;
  }
  body.aimed = (x, y) => (modal ? null : target(x, y)?.go ?? null);
  body.spot = (x, y) => { const q = modal ? null : target(x, y); return q?.item && q.d < 4.6 ? q.go : null; };

  /* ---------- 門上浮著的名字 ---------- */
  const tags = DOORS.map((k) => { const b = el('button', 'spot tag'); b.type = 'button'; b.append(el('span', '', T.places[k].tag)); b.onclick = () => { if (!body.dragged) visit(k, b.o); }; $('spots').append(b); return { b, k, on: null }; });
  { const b = el('button', 'spot toy'); b.type = 'button'; b.append(el('i')); b.setAttribute('aria-label', T.gadgets.puddle.label); b.onclick = () => { if (!body.dragged) puddle(b.o); }; $('spots').append(b); tags.push({ b, k: 'puddle', on: null }); }
  function names() {
    for (const t of tags) {
      const o = near(PX[t.k]), p = t.k === 'puddle' ? [PUD[0] + o, GY + 0.02, PUD[1]] : [TAG[t.k][0] + o, TAG[t.k][1], ZW - 0.12], c = m4.pt(cam.vp, p), x = (c[0] * 0.5 + 0.5) * innerWidth, y = (0.5 - c[1] * 0.5) * innerHeight, d = v3.len(v3.sub(p, cam.eye));
      const on = body.on && !modal && !things.cur && c[3] > 0 && x > 34 && x < innerWidth - 34 && y > 62 && y < innerHeight - (t.k === 'puddle' ? 110 : 60) && (t.k === 'puddle' ? !place && d < 4.6 : place !== t.k && d < 10 && !(place && Math.abs(p[0] - cam.eye[0]) > 3)); t.b.o = o;
      if (on !== t.on) { t.on = on; t.b.classList.toggle('on', on); t.b.tabIndex = on ? 0 : -1; t.b.ariaHidden = on ? null : 'true'; } if (on) t.b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`;
    }
  }
  W.after.add((dt) => { loop.frame(dt); body.view(dt); S.step(dt); S.away = DOORS.indexOf(place) + 1; things.frame(dt); names(); const aside = body.inv && Math.abs(Math.sin(body.turn)) > 0.7; root.classList.toggle('upside', body.inv && !body.turn); root.classList.toggle('aside', aside); if (aside) root.style.setProperty('--aside', Math.round(180 - body.turn / Math.PI * 180) + 'deg'); });   // 倒著拿的時候，字幕也要讀得到
  // 滑鼠移到碰得到的東西上面，游標會變
  if (!phone) { let at = 0; addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse' || !body.on || performance.now() - at < 70) return; at = performance.now(); if (modal || e.target !== root) return root.classList.remove('over'); const q = target(e.clientX, e.clientY); root.classList.toggle('over', !!q && !q.floor && !q.near && (!q.same || !things.cur?.done)); }); }

  /* ---------- 畫面上的按鈕、鍵盤 ---------- */
  $('left').innerHTML = ICON.prev; $('right').innerHTML = ICON.next; for (const [id, d, t] of [['left', -1, T.ui.left], ['right', 1, T.ui.right]]) { $(id).setAttribute('aria-label', t); $(id).onclick = () => { if (!modal && !body.dragged) hop(d); }; } body.button($('walk'), [T.ui.walk, T.ui.halt]); $('walk').lastChild.textContent = T.ui.walk;
  addEventListener('keydown', (e) => { if (!body.on || e.key !== 'Escape') return; if (!over.hidden) shut(); else if (!$('menuBox').hidden) menu(false); else if ((place || things.cur) && !modal) away(); });
  const sound = $('sound'), burger = $('menu'), box = $('menuBox'), name = (b, t) => { b.setAttribute('aria-label', t); b.title = t; }, paint = () => { sound.innerHTML = snd.muted ? ICON.off : ICON.on; name(sound, snd.muted ? T.ui.soundOff : T.ui.soundOn); };
  snd.mute(!!read('localStorage', 'kitchen.silent')); paint(); burger.innerHTML = ICON.menu; name(burger, T.ui.menu); sound.onclick = () => { snd.mute(!snd.muted); save('localStorage', 'kitchen.silent', snd.muted || null); paint(); };
  const menu = (v) => { box.hidden = !v; burger.setAttribute('aria-expanded', v); if (!v) return; body.halt(); const item = (k) => { const a = el('a', '', T.places[k].tag); a.href = HREF[k]; return a; }, row = (t, f) => { const b = el('button', '', t); b.type = 'button'; b.onclick = () => { menu(false); f(); }; return b; }; box.replaceChildren(item('back'), item('second'), item('shop'), row(T.about.head, about), row(T.ui.bag, things.list), ...(loop.stage ? [row(T.ui.again, again)] : [])); };
  const again = () => { if (modal) return; leave(); loop.restart(); body.jump(stop('start')); };
  root.addEventListener('contextmenu', (e) => { if (!e.target.closest('a,select')) e.preventDefault(); });   // 按住是往前走，不要跳出系統的選單
  burger.onclick = () => menu(box.hidden); addEventListener('pointerdown', (e) => { if (!box.hidden && !e.target.closest('.tools')) menu(false); }, true);
  // 碰到畫面的第一下就有雨聲，不一定要按到按鈕；接電話、切出去再回來，再碰一下就接回來
  const hear = () => { const first = !snd.on; snd.unlock(); if (first) for (const [k, v] of [['rain', loop.wet ? 1 : 0], ['tone', 0.25], ['boil', 0.05]]) snd.set(k, v, 2); };
  for (const k of ['pointerup', 'touchend', 'click', 'keydown']) addEventListener(k, hear, true);

  /* ---------- 開場 ---------- */
  const g = $('go'); g.disabled = false; g.lastChild.textContent = T.go; const first = read('sessionStorage', 'lane.at'), tools = () => { body.on = true; for (const q of [root.querySelector('.tools'), $('left'), $('right'), $('walk')]) q.hidden = false; };
  g.onclick = async () => {
    if (body.on) return; g.disabled = true; hear(); (globalThis.LANE_TILT || askTilt)();
    $('title').classList.add('out'); setTimeout(() => { $('title').hidden = true; root.classList.remove('on-title'); }, 700); if (first && STOPS[first]) { tools(); visit(first); return; }
    await body.go({ x: -0.1, z: tall() ? -6.1 : -5.6, yaw: 0, pitch: -0.05 }, 2.6); tools(); const L = T.arrive[phone ? (body.felt ? 'turn' : 'phone') : 'desk']; await wait(0.4); if (A.free) say(L[0], 4.6); await wait(5); if (A.free) say(L[1], 4.6);
  };
  addEventListener('pageshow', (e) => { if (!e.persisted) return; root.classList.remove('leaving'); if (place) { const s = stop(place); s.x += near(PX[place]); body.cut(s); } for (const [k, v] of [['rain', loop.wet ? 1 : 0], ['tone', 0.25]]) snd.set(k, v, 1); });   // 從門裡按上一頁回來
  let sized = innerWidth; addEventListener('resize', () => { if (innerWidth === sized) return; sized = innerWidth; if (place) { const s = stop(place); s.x += near(PX[place]); body.go(s, 0.6); } else things.resize(); });
  W.start(); setTimeout(() => S.more().then(() => W.sharpen(['cabinet', 'iron', 'glaze', 'enamel'])), 200); requestAnimationFrame(() => document.body.classList.add('ready')); setTimeout(() => $('poster')?.remove(), 2500);
  if (/[?&]dev\b/.test(location.search)) Object.assign(window, { W, S, X, A, me, aim, body, things, loop, visit, away, stop, act, puddle, hop, target });
}
boot();
