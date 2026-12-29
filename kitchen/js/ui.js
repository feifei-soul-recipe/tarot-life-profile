/* 介面：字幕、按鈕、紙條。
   night.js 只說「現在要問什麼」，畫面長什麼樣、怎麼點都在這裡。
   字幕的時間跟著 3D 畫面走，所以切到別的分頁時，故事會停下來等。 */
import { T as FIRST } from './story.js';
import { phrases, words } from './text.js';

export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
export const lines = (tag, cls, text) => { const e = el(tag, cls); for (const p of phrases(text)) e.append(el('span', 'ph', p)); return e; };
const $ = (id) => document.getElementById(id);
const svg = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
export const ICON = {
  on: svg('<path d="M4 9.500h3.500L12 5.500v13l-4.500-4H4z"/><path d="M15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a7.800 7.800 0 0 1 0 11"/>'),
  off: svg('<path d="M4 9.500h3.500L12 5.500v13l-4.500-4H4z"/><path d="m16 9.500 5 5m0-5-5 5"/>'),
  menu: svg('<path d="M5 8h14M5 12h14M5 16h14"/>'), prev: svg('<path d="m14.500 6-6 6 6 6"/>'), next: svg('<path d="m9.500 6 6 6-6 6"/>'),
};
// iPhone 要在手指按下去的那一刻問過，才拿得到傾斜；別的手機不用問。不給也沒關係，改用手指
export const askTilt = () => { const D = globalThis.DeviceOrientationEvent; return D?.requestPermission ? D.requestPermission().then((v) => v === 'granted', () => false) : Promise.resolve(!!D); };
export const btn = (label, cls = '', on) => { const b = el('button', 'btn ' + cls); b.type = 'button'; b.append(el('i'), el('span', '', label)); if (on) b.onclick = on; return b; };
export const link = (label, on) => { const b = el('button', 'link', label); b.type = 'button'; b.onclick = on; return b; };

export const progress = (k, label = FIRST.ui.loading) => { const v = Math.round(k * 100); $('ui').style.setProperty('--p', v); $('go').lastChild.textContent = `${label} ${v}%`; };

export function createUI(W, { T = FIRST, reduced = false, onStart = () => {}, onWrite = () => {} } = {}) {    // T：台詞表，第二夜用自己的一份
  const root = $('ui'), sayBox = $('say'), act = $('act'), marks = $('marks'), live = $('live'), title = $('title'), page = document.documentElement;
  let epoch = 0, line = null, tap = null, hold = null, auto = true, keys = false, hinted = false, sim = 0, finger = matchMedia('(pointer:coarse)').matches;
  for (const n of ['paper', 'slip']) new Image().src = `assets/${n}.webp`;                          // 紙的質感先拿好，紙條出現時才不會閃一下
  const wide = () => root.clientWidth >= 720 && root.clientWidth > root.clientHeight * 1.1, cls = (k, v) => root.classList.toggle(k, v);
  new ResizeObserver(() => root.style.setProperty('--panel', act.offsetHeight + 'px')).observe(act);
  const text = () => { const l = !!sayBox.querySelector('.line:not(.out):not(.dim)'); cls('has-line', l); cls('has-text', l || !!act.firstChild); };

  /* ---------- 字幕 ---------- */
  const drop = (b) => { if (b.classList.contains('out')) return; b.classList.add('out'); setTimeout(() => { b.remove(); text(); }, 340); };
  // 一個短句差一點塞不進一行時，字先縮小一點，不要讓最後一兩個字自己掉到下一行。真的太長（自己寫的那一句）才換行：兩行差不多長，也不會斷在詞的中間
  const fit = (b, p) => {
    b.classList.add('one'); const k = sayBox.clientWidth / Math.max(1, ...[...p.children].map((e) => e.offsetWidth)); if (k >= 1) return; if (k > 0.74) { b.style.fontSize = Math.floor(parseFloat(getComputedStyle(b).fontSize) * k * 10) / 10 + 'px'; return; }
    b.classList.remove('one'); for (const ph of p.children) { const c = [...ph.children]; let i = 0; for (const s of words(ph.textContent)) { const w = el('span', 'ph'); w.append(...c.slice(i, i += [...s].length)); ph.append(w); } }
  };
  function say(str, o = {}) {
    line?.end(); const over = !!sayBox.querySelector('.line:not(.out)'); for (const b of sayBox.children) drop(b);
    const who = o.who || 'n', b = el('div', `line ${who}${o.big ? ' big' : ''}${o.dim ? ' dim' : ''}`), p = el('p'), name = T.names[who]; if (name) b.append(el('p', 'who', name)); p.setAttribute('aria-hidden', 'true');
    // 一個字一個字出現；他說話比較慢，遇到標點會停一下
    let t = over ? 0.12 : 0; const per = o.quick ? 0.05 : who === 'n' ? 0.040 : 0.078; for (const ph of phrases(str)) { const w = el('span', 'ph'); p.append(w); for (const c of ph) { const s = el('b', '', c); s.style.animationDelay = t.toFixed(2) + 's'; w.append(s); t += per + (who === 'n' ? 0 : '，、'.includes(c) ? 0.14 : '。？！…'.includes(c) ? 0.12 : 0); } }
    b.append(p); if (!hinted && !o.dim) { hinted = true; b.append(el('b', 'more', T.ui.tap)); b.lastChild.style.animationDelay = '1.2s'; } sayBox.append(b); fit(b, p); live.textContent = (name ? name + '：' : '') + str; text();
    const n = [...str].length, total = Math.max(o.min || 0, t + 0.3 + (o.quick ? 0.55 : 0.95) + n * (o.quick ? 0.05 : 0.082));
    return new Promise((ok) => {
      const L = { t: 0, end() { if (L.over) return; L.over = true; if (line === L) line = null; b.classList.remove('wait'); if (!o.stay) setTimeout(() => drop(b), 160); ok(); },
        skip() { if (L.t < 0.30) return; if (L.t < t) { b.classList.add('all'); L.t = Math.max(t, total - 1.6); } else L.end(); },
        step(dt) { L.t += dt; if (L.t < total) return; if (auto || o.quick || o.dim || o.flow) L.end(); else b.classList.add('wait'); } };
      line = L;
    });
  }

  /* ---------- 湯面上的那一圈：只有攪拌的時候才畫 ----------
     把世界裡的圓投影到畫面上，貼著湯面；右上角留一個缺口，還有一顆示範方向的點 */
  let track = null; W.after.add((dt) => track?.(dt));
  function orbit({ c, r }, fill) {
    marks.innerHTML = '<path class="under"/><path class="ink"/><path class="fill" pathLength="100"/><circle r="6"/>'; const [under, ink, done, dot] = marks.children, P = (a) => W.project([c[0] + Math.cos(a) * r, c[1], c[2] + Math.sin(a) * r]); let a0 = 0;
    track = (dt) => {
      let d = ''; for (let i = 0; i <= 44; i++) { const p = P(-0.35 + i / 44 * 5.75); d += (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1); } for (const e of [under, ink, done]) e.setAttribute('d', d);
      const f = Math.min(1, Math.max(0, fill())); done.style.strokeDasharray = `${(f * 100).toFixed(1)} 200`; done.style.opacity = f > 0.005 ? 1 : 0;
      if (!reduced) a0 += dt * 2.1; const p = P(-0.35 + (a0 % 5.75)); dot.setAttribute('cx', p[0].toFixed(1)); dot.setAttribute('cy', p[1].toFixed(1));
    };
    track(0);
  }

  /* ---------- 行動區 ---------- */
  const side = () => W.to(W.st, 'side', root.classList.contains('has-panel') && wide() ? -0.36 : 0, 0.9);
  let was = wide(); addEventListener('resize', () => { const now = wide(); if (now === was) return; was = now; side(); }); // 玩到一半把手機轉個方向
  const show = (node, panel) => { act.replaceChildren(node); cls('has-panel', !!panel); side(); text(); if (keys) [...act.querySelectorAll('[tabindex="0"],button,select,textarea,a')].find((e) => !e.disabled && e.offsetParent)?.focus({ preventScroll: true }); };
  const hide = () => { typing(false); act.replaceChildren(); marks.replaceChildren(); marks.classList.remove('used'); track = null; tap = null; hold = null; ui.holding = false; ui.hand = null; cls('has-panel', false); side(); text(); };
  /* 手機寫字：鍵盤會蓋住下半個畫面，瀏覽器或 App 還會把整頁往上推、或是壓扁。
     所以紙條移到最上面（鍵盤蓋不到，就不會被推），高度先固定住；等鍵盤收好、高度回來了才放開 */
  let still = 0;
  const typing = (on) => {
    if (on) { if (!finger) return; clearTimeout(still); if (!root.classList.contains('still')) page.style.setProperty('--h', innerHeight + 'px'); cls('writing', true); cls('still', true); return; }
    if (!root.classList.contains('writing')) return; cls('writing', false); const h = parseFloat(page.style.getPropertyValue('--h')), t = Date.now();
    const back = () => { scrollTo(0, 0); if (innerHeight < h - 40 && Date.now() - t < 1600) { still = setTimeout(back, 80); return; } page.style.removeProperty('--h'); cls('still', false); }; still = setTimeout(back, 240);
  };
  let turned = innerWidth; addEventListener('resize', () => { if (innerWidth === turned) return; turned = innerWidth; page.style.removeProperty('--h'); });   // 寫到一半把手機轉個方向：照新的大小來
  const quietLines = () => { line?.end(); for (const b of sayBox.children) drop(b); };
  const panel = (c, ...kids) => { const p = el('div', 'panel ' + c); p.append(...kids.filter(Boolean)); return p; };
  const slip = (label, on, c = '') => { const b = lines('button', 'slip ' + c, label); b.type = 'button'; b.onclick = on; return b; };
  // 分成兩半：橫的畫面跟桌上的食材一樣三個一排，才不會壓到旁邊的食材；直的畫面照樣連在一起
  const chips = (items, done) => { const row = el('div', 'row'), n = items.length > 3 ? Math.ceil(items.length / 2) : items.length; items.forEach((i, k) => { if (k % n === 0) row.append(el('span', 'half')); const c = el('button', 'chip', i.label); c.type = 'button'; c.onclick = () => done(i.v); row.lastChild.append(c); }); return row; };
  // 畫一塊面板，等玩家做出一個決定
  const ask = (build, onTap) => new Promise((ok) => { const e = epoch, done = (v) => { if (e !== epoch) return; hide(); ok(v); }; quietLines(); show(build(done), true); tap = onTap ? (x, y) => { const v = onTap(x, y); if (v != null) done(v); } : null; });
  // 下廚時的按鈕：下面多一個「夠了」，放過第一次才出現
  const cook = (b, end, fin) => { if (!end) return { node: b, used() {} }; const box = el('div', 'cook'), stop = link(end, fin); stop.hidden = false; stop.classList.add('later'); stop.disabled = true; box.append(b, stop); return { node: box, used() { stop.classList.remove('later'); stop.disabled = false; } }; };

  const ui = {
    holding: false, hand: null,                                            // hand：手指現在按在畫面的哪裡（按的是按鈕、或用鍵盤時是 null）
    say, ask, typing, clear() { quietLines(); hide(); },
    dark(v) { cls('on-dark', v); },
    haptic(p) { if (!reduced) try { navigator.vibrate?.(p); } catch { /* 不支援震動就算了 */ } },
    // 等東西載入；等超過半秒，才說一聲在找
    async busy(p) { const e = epoch; let b = null; const late = setTimeout(() => { if (e !== epoch) return; b = el('p', 'line dim all', T.ui.fetching); sayBox.append(b); }, 500); const r = await p; clearTimeout(late); if (b) drop(b); return e === epoch ? r : new Promise(() => {}); },

    // 按一下：點畫面任何地方也算
    press(label) { return new Promise((ok) => { const e = epoch, done = () => { if (e !== epoch) return; hide(); ok(); }; show(btn(label, 'call', done)); tap = done; }); },

    // 一下、一下地放：點按鈕，或直接點鍋子；按「夠了」或做滿為止
    taps(label, on, { end, done } = {}) {
      return new Promise((ok) => {
        const e = epoch, b = btn(label, 'call hold'), fin = () => { if (e !== epoch) return; hide(); ok(); }, box = cook(b, end, fin); let n = 0;
        const once = (x, y) => { if (e !== epoch) return; ui.haptic(8); on(x, y); if (++n === 1) box.used(); if (done()) fin(); };
        b.onpointerdown = (v) => { v.preventDefault(); once(); }; b.onclick = (v) => { if (v.detail === 0) once(); }; show(box.node); tap = once;
      });
    },

    // 按住；放手才算完成。auto：做完就自動往下。circle：在湯面上畫一圈。end：可以提早說「夠了」。sec：輔助工具點一下，等於按多久
    hold(label, { done, auto: now, circle, fill, end, sec = 1, step: each } = {}) {
      return new Promise((ok) => {
        const e = epoch, b = btn(label, 'call hold'), fin = () => { if (e !== epoch) return; W.hooks.delete(step); hide(); ok(); }, box = cook(b, end, fin); let used = false;
        const step = (dt) => { if (e !== epoch) return W.hooks.delete(step); if (sim > 0 && (sim -= dt) <= 0) hold?.(false); if (ui.holding && !used) { used = true; box.used(); marks.classList.add('used'); } each?.(dt); if (used && done() && (now || !ui.holding)) fin(); };
        show(box.node); if (circle) orbit(circle, fill); grip(b, false, sec); W.hooks.add(step);
      });
    },
    // 同一顆按鈕，做的事會變（鍋蓋、舀湯）：什麼時候變、什麼時候先收起來（rest），由 night.js 決定
    keep(label) {
      const e = epoch, b = btn(label, 'call hold'); show(b); grip(b, true);
      const until = (f) => new Promise((ok) => { const s = () => { if (e !== epoch || f()) { W.hooks.delete(s); if (e === epoch) ok(); } }; W.hooks.add(s); });
      return { until, label: (t) => { b.lastChild.textContent = t; live.textContent = t; b.classList.remove('later'); }, rest: () => b.classList.add('later'), released: () => until(() => !ui.holding), end: hide };
    },

    birth() {
      return ask((done) => {
        const form = el('form', 'panel'), dates = el('div', 'dates'), err = el('p', 'err'), last = ui.lastBirth || {}, mk = (k, name) => { const l = el('label', '', name), s = el('select'); s.id = 'birth-' + k; s.required = true; l.append(s); dates.append(l); return s; }, opt = (s, v, t) => { const o = el('option', '', t); o.value = v; s.append(o); };
        const Y = mk('y', T.ui.year), M = mk('m', T.ui.month), D = mk('d', T.ui.day), now = new Date().getFullYear(); err.hidden = true; err.setAttribute('role', 'alert');
        for (let y = now; y >= 1930; y--) { if (y === 1992) opt(Y, '', T.ui.pick); opt(Y, y, y); } opt(M, '', T.ui.pick); for (let m = 1; m <= 12; m++) opt(M, m, m);
        const days = () => { const keep = +D.value, n = Y.value && M.value ? new Date(+Y.value, +M.value, 0).getDate() : 31; D.replaceChildren(); opt(D, '', T.ui.pick); for (let d = 1; d <= n; d++) opt(D, d, d); D.value = keep && keep <= n ? keep : ''; }; Y.value = last.y || ''; M.value = last.m || ''; days(); D.value = last.d || ''; Y.onchange = M.onchange = days;
        form.noValidate = true; form.onsubmit = (e) => { e.preventDefault(); const bad = [Y, M, D].find((s) => !s.value); if (bad) { err.textContent = T.ui.birthErr; err.hidden = false; bad.focus(); return; } done(ui.lastBirth = { y: +Y.value, m: +M.value, d: +D.value }); };
        const go = btn(T.birthGo, 'paper'); go.type = 'submit'; const demo = link(T.birthDemo, () => { const y = 1975 + Math.floor(Math.random() * 30), m = 1 + Math.floor(Math.random() * 12), d = 1 + Math.floor(Math.random() * 28); done({ y, m, d, demo: true }); });
        form.append(el('h2', 'ask', T.birthAsk), dates, err, go, el('p', 'note', T.birthNote), demo); return form;
      });
    },

    // 桌上的食材：點名字、點東西都可以。next：不選了，往下走
    shelf(q, items, next, hitTest) { return ask((done) => panel('', lines('h2', 'ask', q), chips(items, done), next && btn(next, 'paper', () => done('next'))), hitTest); },
    reply(q, texts) { return ask((done) => { const box = el('div', 'slips'); texts.forEach((t) => box.append(slip(t, () => done(t)))); return panel('', lines('h2', 'ask', q), box); }); },
    card(c, label) {
      return ask((done) => { live.textContent = `${c.food}，${c.name}。${c.teaser}`; return panel('food', el('h2', '', c.food), el('p', 'card', c.name), lines('p', 'teaser', c.teaser), lines('p', 'taste', c.taste), btn(label, 'paper', () => done())); });
    },

    unsaid(q, opts) {
      return ask((done) => {
        const wrap = panel('');
        const list = () => { const box = el('div', 'slips'); opts.forEach((o) => box.append(slip(o.label, () => done(o.v)))); box.append(slip(T.unsaidOwn, own, 'open')); typing(false); wrap.replaceChildren(lines('h2', 'ask', q), box); };
        const own = () => {
          onWrite();
          const sheet = el('div', 'slip write'), a = el('textarea'), err = el('p', 'note', T.unsaidOwnHint), go = btn(T.unsaidOwnGo, 'paper'), does = el('div', 'does'); a.id = 'own-line'; a.maxLength = 28; a.rows = 2; a.placeholder = T.ui.ownPh; a.setAttribute('aria-label', q); a.autocomplete = 'off'; a.enterKeyHint = 'done';
          const send = () => { const v = a.value.replace(/\s+/g, ' ').trim(); if (!v) { err.textContent = T.ui.empty; err.className = 'err'; a.focus(); return; } a.blur(); done({ text: v }); }; a.onkeydown = (e) => { if (e.key === 'Enter' && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); send(); } }; go.onclick = send;   // 229：注音、拼音正在選字，那一下 Enter 不算
          sheet.append(a); does.append(go, link(T.ui.back, list)); wrap.replaceChildren(lines('h2', 'ask', q), sheet, err, does); typing(true); a.focus({ preventScroll: true });
        };
        list(); return wrap;
      });
    },

    /* ---------- 標題 ---------- */
    title({ friend, again, resume } = {}) {
      return new Promise((ok) => {
        const e = epoch, go = $('go'), fresh = $('fresh'); cls('on-title', true); title.classList.remove('out'); title.hidden = false; root.querySelector('.tools').hidden = true;
        title.querySelector('.hook').textContent = friend ? T.friendHook : again ? T.hookAgain : T.hook; const hint = title.querySelector('.hint'); hint.replaceChildren(...lines('p', '', again && !friend ? T.egg : matchMedia('(pointer:coarse)').matches ? T.soundHint.phone : T.soundHint.desk).childNodes); hint.hidden = !!resume; go.disabled = false; go.lastChild.textContent = resume ? T.ui.resume : friend ? T.friendGo : T.start; fresh.hidden = !resume; fresh.textContent = T.ui.fresh;
        const leave = (v) => { if (e !== epoch || go.disabled) return; if (resume) hinted = true; onStart(); askTilt(); go.disabled = true; root.onclick = null; title.classList.add('out'); setTimeout(() => { title.hidden = true; cls('on-title', false); root.querySelector('.tools').hidden = false; }, 700); ok(v); };
        // 只有一件事可以做的時候，點哪裡都算
        go.onclick = () => leave('go'); fresh.onclick = () => leave('fresh'); root.onclick = resume ? null : () => leave('go');
      });
    },
    set auto(v) { auto = v; if (v) line?.step(0); }, get auto() { return auto; },
    // 從頭開始：舊的流程停在原地，不再往下走
    abort() { epoch++; line = null; sayBox.replaceChildren(); hide(); cls('on-dark', false); W.hooks.add(frame); },
    panel: (node) => { quietLines(); show(node, true); }, put: (node) => show(node), hide,    // put：放在下面就好，不當成面板
  };

  // 按住的手勢：手指、滑鼠、空白鍵都可以；輔助工具只送出「點一下」時，用固定的時間代替
  function grip(b, toggle, sec = 1.0) {
    hold = (v, x, y) => { ui.hand = v && x != null ? [x, y] : null; if (ui.holding === v) return; ui.holding = v; b.classList.toggle('held', v); if (v) ui.haptic(6); };
    b.onpointerdown = (e) => { e.preventDefault(); b.setPointerCapture?.(e.pointerId); hold?.(true); }; b.onpointerup = b.onpointercancel = b.onlostpointercapture = () => hold?.(false); b.oncontextmenu = (e) => e.preventDefault();
    b.onclick = (e) => { if (e.detail !== 0 || spaced) return; if (toggle) hold?.(!ui.holding); else { sim = sec; hold?.(true); } };
  }
  const frame = (dt) => { line?.step(dt); }; W.hooks.add(frame);

  /* ---------- 點畫面、鍵盤 ---------- */
  let down = null, spaced = false; const CTRL = 'button,a,select,textarea,input,label,.panel,.menu,#title,#over';
  root.addEventListener('pointerdown', (e) => { keys = false; finger = e.pointerType !== 'mouse'; look(e); if (e.target.closest(CTRL)) return; down = [e.clientX, e.clientY]; if (hold) { hold(true, e.clientX, e.clientY); return; } if (tap && !line) { down = null; tap(e.clientX, e.clientY); } });
  addEventListener('pointerup', (e) => { if (hold && !e.target.closest?.('.hold')) hold(false); if (down && line && !hold && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 14) line.skip(); down = null; });
  addEventListener('pointercancel', () => { hold?.(false); down = null; }); addEventListener('blur', () => hold?.(false));
  root.addEventListener('contextmenu', (e) => { if (!e.target.closest('textarea,input,img,.url')) e.preventDefault(); });
  addEventListener('keydown', (e) => { if (e.key === 'Tab') keys = true; if (e.key !== ' ' && e.key !== 'Enter') return; const c = e.target.closest?.(CTRL); if (c && !c.classList.contains('hold')) return; keys = true; if (hold) { e.preventDefault(); spaced = true; if (!e.repeat) hold(true); return; } if (e.repeat || c) return; e.preventDefault(); if (line) line.skip(); else tap?.(); });
  addEventListener('keyup', (e) => { if (spaced && (e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); hold?.(false); setTimeout(() => { spaced = false; }, 50); } });

  // 手指或滑鼠移動、手機傾斜：鏡頭跟著偏一點
  const look = (e) => W.pointer(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2);
  addEventListener('pointermove', (e) => { look(e); if (ui.holding && ui.hand) ui.hand = [e.clientX, e.clientY]; }); let base = null; if (matchMedia('(pointer:coarse)').matches) addEventListener('deviceorientation', (e) => { if (e.gamma == null) return; base ??= [e.gamma, e.beta]; base = [base[0] + (e.gamma - base[0]) * 0.01, base[1] + (e.beta - base[1]) * 0.01]; W.pointer((e.gamma - base[0]) / 16, (e.beta - base[1]) / 20); });
  return ui;
}
