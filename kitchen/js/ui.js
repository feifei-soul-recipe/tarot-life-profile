/* 介面：字幕、圈、紙條、紙膠帶。
   night.js 只說「現在要問什麼、東西在哪裡」，畫面長什麼樣、怎麼碰都在這裡。
   字幕的時間跟著 3D 畫面走，所以切到別的分頁時，故事會停下來等。 */
import { T } from './story.js';
import { phrases, plain } from './text.js';

export const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
export const lines = (tag, cls, text) => { const e = el(tag, cls); for (const p of phrases(text)) e.append(el('span', 'ph', p)); return e; };
const $ = (id) => document.getElementById(id), clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const svg = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
export const ICON = {
  on: svg('<path d="M4 9.500h3.500L12 5.500v13l-4.500-4H4z"/><path d="M15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a7.800 7.800 0 0 1 0 11"/>'),
  off: svg('<path d="M4 9.500h3.500L12 5.500v13l-4.500-4H4z"/><path d="m16 9.500 5 5m0-5-5 5"/>'),
  menu: svg('<path d="M5 8h14M5 12h14M5 16h14"/>'), prev: svg('<path d="m14.500 6-6 6 6 6"/>'), next: svg('<path d="m9.500 6 6 6-6 6"/>'),
};
/* 品牌那個有缺口的圓，和圈字用的筆跡，都只在 index.html 畫一次 */
const RING = document.querySelector('.brand path').getAttribute('d'), pen = () => $('go').querySelector('.pen').cloneNode(true);
const ring = (...layers) => { const b = el('i'); b.innerHTML = `<svg viewBox="0 0 48 48" aria-hidden="true">${layers.map((c) => `<path class="${c}" pathLength="100" d="${RING}"/>`).join('')}</svg>`; return b.firstChild; };

export const btn = (label, on) => { const b = el('button', 'btn'); b.type = 'button'; b.append(pen(), el('span', '', label)); if (on) b.onclick = on; return b; };
export const link = (label, on) => { const b = el('button', 'link', label); b.type = 'button'; b.onclick = on; return b; };
export const foot = (left, right) => { const f = el('div', 'foot'); f.append(...[left, right].filter(Boolean)); return f; };

export const progress = (k) => { const v = Math.round(k * 100); $('ui').style.setProperty('--p', v); $('go').lastChild.textContent = `${T.ui.loading} ${v}%`; };

export function createUI(W, { reduced = false, onStart = () => {}, onWrite = () => {} } = {}) {
  const root = $('ui'), sayBox = $('say'), act = $('act'), marks = $('marks'), live = $('live'), title = $('title');
  for (const n of ['paper', 'slip', 'tape']) new Image().src = `assets/${n}.webp`;                 // 先拿好，第一張紙出現時才不會閃一下
  let epoch = 0, line = null, tap = null, hold = null, auto = true, keys = false, hinted = false, sim = 0, speaker = 'n';
  const wide = () => innerWidth >= 720 && innerWidth > innerHeight * 1.1, cls = (k, v) => root.classList.toggle(k, v);
  new ResizeObserver(() => root.style.setProperty('--panel', act.offsetHeight + 'px')).observe(act);
  const text = () => cls('has-text', !!sayBox.querySelector('.line:not(.out):not(.dim)') || !!act.firstChild);

  /* ---------- 字幕 ---------- */
  const drop = (b) => { if (b.classList.contains('out')) return; b.classList.add('out'); setTimeout(() => { b.remove(); text(); }, 340); };
  function say(str, o = {}) {
    line?.end(); for (const b of sayBox.children) drop(b);
    // 有人說話就加上引號；換人說話的時候，才寫是誰（g2y：他說過的話，現在輪到你聽，不寫是誰）
    const who = o.who || 'n', name = T.names[who], b = el('div', `line ${who}${o.big ? ' big' : ''}${o.dim ? ' dim' : ''}`), p = el('p'); if (name && who !== speaker) b.append(el('p', 'who', name)); if (who !== 'n') speaker = who; p.setAttribute('aria-hidden', 'true');
    // 一個字一個字出現；他說話比較慢，遇到標點會停一下
    let t = 0; const per = o.quick ? 0.05 : who === 'n' ? 0.040 : 0.078; for (const ph of phrases(name ? `「${str}」` : str)) { const w = el('span', 'ph'); p.append(w); for (const c of ph) { const s = el('b', c === '「' || c === '」' ? 'q' : '', c); s.style.animationDelay = t.toFixed(2) + 's'; w.append(s); t += c === '「' || c === '」' ? 0 : per + (who === 'n' ? 0 : '，、'.includes(c) ? 0.14 : '。？！…'.includes(c) ? 0.12 : 0); } }
    b.append(p); if (!hinted && !o.dim) { hinted = true; b.append(el('b', 'more', T.ui.tap)); b.lastChild.style.animationDelay = '1.2s'; } sayBox.append(b); live.textContent = (name ? name + '：' : '') + plain(str); text();
    const n = [...str].length, total = Math.max(o.min || 0, t + 0.3 + (o.quick ? 0.55 : 0.95) + n * (o.quick ? 0.05 : 0.082));
    return new Promise((ok) => {
      const L = { t: 0, end() { if (L.over) return; L.over = true; if (line === L) line = null; b.classList.remove('wait'); if (!o.stay) setTimeout(() => drop(b), 160); ok(); },
        skip() { if (L.t < 0.30) return; if (L.t < t) { b.classList.add('all'); L.t = Math.max(t, total - 1.6); } else L.end(); },
        step(dt) { L.t += dt; if (L.t < total) return; if (auto || o.quick || o.dim || o.flow) L.end(); else b.classList.add('wait'); } };
      line = L;
    });
  }

  /* ---------- 圈：跟著東西走 ---------- */
  let track = null; W.after.add((dt) => track?.(dt));
  // at()：東西在世界裡的位置。圈會夾在畫面裡，不會被切掉，也不會蓋到下面的字
  const follow = (nodes) => { track = () => { for (const [e, at, o = {}] of nodes) { const [x, y] = W.project(at()), m = o.m ?? 50; e.style.transform = `translate(${clamp(x, m, innerWidth - m).toFixed(1)}px,${clamp(y, 58, innerHeight - (o.b ?? 118)).toFixed(1)}px)`; o.step?.(e, x, y); } }; track(); };
  const spot = (label, { at, fill, circle, hold: h } = {}) => {
    const b = el('button', 'spot' + (h ? ' hold' : '') + (circle ? ' orbit' : '')); b.type = 'button'; let a0 = 0, last = -1;
    if (!circle) b.append(ring('under', 'ink', ...(h ? ['fill'] : []))); else { b.innerHTML = `<svg aria-hidden="true">${['under', 'ink', 'fill'].map((c) => `<path class="${c}" pathLength="100"/>`).join('')}<circle r="6"/></svg>`; }
    b.append(el('span', 'sr', label));
    // 畫圈的那一圈貼著湯面：把世界裡的圓投影到畫面上，右上角留一個缺口
    const P = (a) => W.project([circle.c[0] + Math.cos(a) * circle.r, circle.c[1], circle.c[2] + Math.sin(a) * circle.r]);
    const step = (e, x, y) => { if (fill) { const f = clamp(fill(), 0, 1); if (f !== last) { last = f; e.style.setProperty('--f', f.toFixed(3)); } } if (!circle) return;
      let d = ''; for (let i = 0; i <= 44; i++) { const p = P(-0.35 + i / 44 * 5.75); d += (i ? 'L' : 'M') + (p[0] - x).toFixed(1) + ' ' + (p[1] - y).toFixed(1); } for (const q of e.querySelectorAll('path')) q.setAttribute('d', d);
      if (!reduced) a0 += 0.035; const p = P(-0.35 + (a0 % 5.75)), c = e.querySelector('circle'); c.setAttribute('cx', (p[0] - x).toFixed(1)); c.setAttribute('cy', (p[1] - y).toFixed(1)); };
    marks.append(b); follow([[b, at, { step }]]); return b;
  };
  const cue = (label) => { const c = el('p', 'cue'), s = el('span', '', label); c.append(ring('ink'), s); return c; };

  /* ---------- 行動區 ---------- */
  const side = () => W.to(W.st, 'side', root.classList.contains('has-panel') && wide() ? -0.36 : 0, 0.9);
  let was = wide(); addEventListener('resize', () => { const now = wide(); if (now === was) return; was = now; side(); }); // 玩到一半把手機轉個方向
  const show = (node, kind) => { act.replaceChildren(node); cls('has-panel', kind === 'panel'); cls('has-bar', kind === 'bar'); side(); text(); if (keys) [...root.querySelectorAll('#marks button,#act button,#act [tabindex="0"],#act select,#act textarea,#act a')].find((e) => !e.disabled && e.tabIndex >= 0 && e.offsetParent)?.focus({ preventScroll: true }); };
  const hide = () => { act.replaceChildren(); marks.replaceChildren(); track = null; tap = null; hold = null; ui.holding = false; ui.hand = null; cls('has-panel', false); cls('has-bar', false); side(); text(); };
  const quietLines = () => { line?.end(); for (const b of sayBox.children) drop(b); };
  const panel = (c, ...kids) => { const p = el('div', 'panel ' + c); p.append(...kids.filter(Boolean)); return p; };
  const slip = (label, on, c = '') => { const b = lines('button', 'paper slip ' + c, label); b.type = 'button'; b.onclick = on; return b; };
  // 畫一塊面板，等玩家做出一個決定
  const ask = (build, onTap, kind = 'panel') => new Promise((ok) => { const e = epoch, done = (v) => { if (e !== epoch) return; hide(); ok(v); }; quietLines(); show(build(done), kind); tap = onTap ? (x, y) => { const v = onTap(x, y); if (v != null) done(v); } : null; });
  const relabel = (b, c, t) => { b.lastChild.textContent = t; c.lastChild.textContent = t; live.textContent = t; };

  const ui = {
    holding: false, hand: null,                                            // hand：手指現在按在畫面的哪裡（用鍵盤時是 null）
    say, clear() { quietLines(); hide(); speaker = 'n'; },
    dark(v) { cls('on-dark', v); },
    haptic(p) { if (!reduced) try { navigator.vibrate?.(p); } catch { /* 不支援震動就算了 */ } },
    // 等東西載入；等超過半秒，才說一聲在找
    async busy(p) { const e = epoch; let b = null; const late = setTimeout(() => { if (e !== epoch) return; b = el('p', 'line dim all', T.ui.fetching); sayBox.append(b); }, 500); const r = await p; clearTimeout(late); if (b) drop(b); return e === epoch ? r : new Promise(() => {}); },

    // 按一下：圈畫在東西上，點畫面任何地方也算
    press(label, at) { return new Promise((ok) => { const e = epoch, done = () => { if (e !== epoch) return; hide(); ok(); }; spot(label, { at }).onclick = done; show(cue(label)); tap = done; }); },

    // 一下、一下地放：每點一次就做一次，按「夠了」或做滿為止
    taps(label, at, on, { end, done } = {}) {
      return new Promise((ok) => {
        const e = epoch, c = cue(label), row = foot(c); let n = 0; const fin = () => { if (e !== epoch) return; hide(); ok(); }, once = (x, y) => { if (e !== epoch) return; ui.haptic(8); on(x, y); if (++n === 1 && end) row.append(btn(end, fin)); if (done()) fin(); };
        const b = spot(label, { at }); b.onpointerdown = (v) => { v.preventDefault(); once(v.clientX, v.clientY); }; b.onclick = (v) => { if (v.detail === 0) once(); }; row.classList.add('panel', 'bar'); show(row, 'bar'); tap = once;
      });
    },

    // 按住；放手才算完成。auto：做完就自動往下。circle：沿著一圈畫。end：可以提早說「夠了」。sec：輔助工具點一下，等於按多久
    hold(label, { at, fill, circle, done, auto: now, end, sec = 1, step: each } = {}) {
      return new Promise((ok) => {
        const e = epoch, b = spot(label, { at, fill, circle, hold: 1 }), c = cue(label), row = end ? foot(c) : c; let used = false; const fin = () => { W.hooks.delete(step); hide(); ok(); };
        const step = (dt) => { if (e !== epoch) return W.hooks.delete(step); if (sim > 0 && (sim -= dt) <= 0) hold?.(false); if (ui.holding && !used) { used = true; b.classList.add('used'); if (end) row.append(btn(end, () => { if (e === epoch) fin(); })); } each?.(dt); if (used && done() && (now || !ui.holding)) fin(); };
        if (end) row.classList.add('panel', 'bar'); show(row, end ? 'bar' : ''); grip(b, false, sec); W.hooks.add(step);
      });
    },
    // 同一個圈，做的事會變（鍋蓋、舀湯）：什麼時候變、做到什麼程度，由 night.js 決定
    keep(label, { at, fill } = {}) {
      const e = epoch, b = spot(label, { at, fill, hold: 1 }), c = cue(label); show(c); grip(b, true);
      const until = (f) => new Promise((ok) => { const s = () => { if (e !== epoch || f()) { W.hooks.delete(s); if (e === epoch) ok(); } }; W.hooks.add(s); });
      return { until, label: (t) => relabel(b, c, t), pressed: () => until(() => ui.holding), released: () => until(() => !ui.holding), end: hide };
    },

    birth() {
      return ask((done) => {
        const form = el('form', 'panel'), dates = el('div', 'paper dates'), err = el('p', 'err'), last = ui.lastBirth || {}, mk = (k, name) => { const l = el('label'), s = el('select'); s.id = 'birth-' + k; s.required = true; l.append(s, name); dates.append(l); return s; }, opt = (s, v, t) => { const o = el('option', '', t); o.value = v; s.append(o); };
        const Y = mk('y', T.ui.year), M = mk('m', T.ui.month), D = mk('d', T.ui.day), now = new Date().getFullYear(); err.hidden = true; err.setAttribute('role', 'alert');
        for (let y = now; y >= 1930; y--) { if (y === 1992) opt(Y, '', T.ui.pick); opt(Y, y, y); } opt(M, '', T.ui.pick); for (let m = 1; m <= 12; m++) opt(M, m, m);
        const days = () => { const keep = +D.value, n = Y.value && M.value ? new Date(+Y.value, +M.value, 0).getDate() : 31; D.replaceChildren(); opt(D, '', T.ui.pick); for (let d = 1; d <= n; d++) opt(D, d, d); D.value = keep && keep <= n ? keep : ''; }; Y.value = last.y || ''; M.value = last.m || ''; days(); D.value = last.d || ''; Y.onchange = M.onchange = days;
        form.noValidate = true; form.onsubmit = (e) => { e.preventDefault(); const bad = [Y, M, D].find((s) => !s.value); if (bad) { err.textContent = T.ui.birthErr; err.hidden = false; bad.focus(); return; } done(ui.lastBirth = { y: +Y.value, m: +M.value, d: +D.value }); };
        const go = btn(T.birthGo); go.type = 'submit'; const demo = link(T.birthDemo, () => { const y = 1975 + Math.floor(Math.random() * 30), m = 1 + Math.floor(Math.random() * 12), d = 1 + Math.floor(Math.random() * 28); done({ y, m, d, demo: true }); });
        form.append(el('h2', 'ask', T.birthAsk), dates, err, el('p', 'note', T.birthNote), foot(demo, go)); return form;
      });
    },

    // 桌上的食材：每一樣旁邊貼一段紙膠帶寫名字。點名字、點東西都可以
    table(q, items, action, hitTest) {
      return ask((done) => {
        const seen = new Set(); follow(items.map((i) => { const b = el('button', 'tape'); b.type = 'button'; b.append(el('span', '', i.label)); b.onclick = () => done(i.v); if (seen.has(i.v)) { b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); } seen.add(i.v); marks.append(b); b.style.margin = '-23px 0 0 0'; return [b, i.at, { m: 0, b: 90, step: (e, x, y) => { const w = e.offsetWidth / 2; e.style.transform = `translate(${(clamp(x, w + 4, innerWidth - w - 4) - w).toFixed(1)}px,${y.toFixed(1)}px)`; } }]; }));
        const p = panel('bar', lines('h2', 'ask', q), action && btn(action, () => done('next'))); return p;
      }, hitTest, 'bar');
    },
    reply(q, texts) { return ask((done) => { const box = el('div', 'slips'); texts.forEach((t) => box.append(slip(t, () => done(t)))); return panel('', lines('h2', 'ask', q), box); }); },
    card(c, label) {
      return ask((done) => { live.textContent = `${c.food}，${c.name}。${c.teaser}`; const n = el('div', 'name'); n.append(el('h2', '', c.food), el('p', 'card', c.name)); return panel('food', n, lines('p', 'teaser', c.teaser), lines('p', 'taste', c.taste), foot(btn(label, () => done()))); });
    },

    unsaid(q, opts) {
      return ask((done) => {
        const wrap = panel('');
        const list = () => { const box = el('div', 'slips'); opts.forEach((o) => box.append(slip(o.label, () => done(o.v)))); box.append(slip(T.unsaidNothing, () => done('none')), slip(T.unsaidOwn, own, 'blank')); wrap.replaceChildren(lines('h2', 'ask', q), box); };
        const own = () => {
          onWrite();
          const box = el('div', 'paper write'), a = el('textarea'), err = el('p', 'note', T.unsaidOwnHint), go = btn(T.unsaidOwnGo); box.append(a); a.id = 'own-line'; a.maxLength = 28; a.rows = 2; a.placeholder = T.ui.ownPh; a.setAttribute('aria-label', q); a.autocomplete = 'off'; a.enterKeyHint = 'done';
          const send = () => { const v = a.value.replace(/\s+/g, ' ').trim(); if (!v) { err.textContent = T.ui.empty; err.className = 'err'; a.focus(); return; } a.blur(); done({ text: v }); }; a.onkeydown = (e) => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); send(); } }; go.onclick = send;
          wrap.replaceChildren(lines('h2', 'ask', q), box, err, foot(link(T.ui.back, list), go)); a.focus();
        };
        list(); return wrap;
      });
    },

    /* ---------- 標題 ---------- */
    title({ friend, again, resume } = {}) {
      return new Promise((ok) => {
        const e = epoch, go = $('go'), fresh = $('fresh'); cls('on-title', true); title.classList.remove('out'); title.hidden = false; root.querySelector('.tools').hidden = true;
        title.querySelector('.hook').textContent = friend ? T.friendHook : again ? T.hookAgain : T.hook; const hint = title.querySelector('.hint'); hint.replaceChildren(...lines('p', '', again && !friend ? T.egg : matchMedia('(pointer:coarse)').matches ? T.soundHint.phone : T.soundHint.desk).childNodes); hint.hidden = !!resume; go.disabled = false; go.lastChild.textContent = resume ? T.ui.resume : friend ? T.friendGo : T.start; fresh.hidden = !resume; fresh.textContent = T.ui.fresh;
        const leave = (v) => { if (e !== epoch || go.disabled) return; if (resume) hinted = true; onStart(); go.disabled = true; title.onclick = null; title.classList.add('out'); setTimeout(() => { title.hidden = true; cls('on-title', false); root.querySelector('.tools').hidden = false; }, 700); ok(v); };
        // 只有一件事可以做的時候，點哪裡都算
        go.onclick = () => leave('go'); fresh.onclick = () => leave('fresh'); title.onclick = resume ? null : () => leave('go');
      });
    },
    set auto(v) { auto = v; if (v) line?.step(0); }, get auto() { return auto; },
    // 從頭開始：舊的流程停在原地，不再往下走
    abort() { epoch++; line = null; speaker = 'n'; sayBox.replaceChildren(); hide(); cls('on-dark', false); W.hooks.add(frame); },
    panel: (node) => { quietLines(); show(node, 'panel'); }, hide,
  };

  // 按住的手勢：手指、滑鼠、空白鍵都可以；輔助工具只送出「點一下」時，用固定的時間代替
  function grip(b, toggle, sec = 1.0) {
    hold = (v, x, y) => { ui.hand = v && x != null ? [x, y] : null; if (ui.holding === v) return; ui.holding = v; b.classList.toggle('held', v); if (v) { b.classList.add('used'); ui.haptic(6); } };
    b.onpointerdown = (e) => { e.preventDefault(); b.setPointerCapture?.(e.pointerId); hold?.(true, e.clientX, e.clientY); }; b.onpointerup = b.onpointercancel = b.onlostpointercapture = () => hold?.(false); b.oncontextmenu = (e) => e.preventDefault();
    b.onclick = (e) => { if (e.detail !== 0 || spaced) return; if (toggle) hold?.(!ui.holding); else { sim = sec; hold?.(true); } };
  }
  const frame = (dt) => { line?.step(dt); }; W.hooks.add(frame);

  /* ---------- 點畫面、鍵盤 ---------- */
  let down = null, spaced = false; const CTRL = 'button,a,select,textarea,input,label,.panel,.menu,#title,#over';
  root.addEventListener('pointerdown', (e) => { keys = false; look(e); if (e.target.closest(CTRL)) return; down = [e.clientX, e.clientY]; if (hold) { hold(true, e.clientX, e.clientY); return; } if (tap && !line) { down = null; tap(e.clientX, e.clientY); } });
  addEventListener('pointerup', (e) => { if (hold && !e.target.closest?.('.hold')) hold(false); if (down && line && !hold && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 14) line.skip(); down = null; });
  addEventListener('pointercancel', () => { hold?.(false); down = null; }); addEventListener('blur', () => hold?.(false));
  root.addEventListener('contextmenu', (e) => { if (!e.target.closest('textarea,input,img,.url')) e.preventDefault(); });
  addEventListener('keydown', (e) => { if (e.key === 'Tab') keys = true; if (e.key !== ' ' && e.key !== 'Enter') return; const c = e.target.closest?.(CTRL); if (c && !c.classList.contains('hold')) return; keys = true; if (hold) { e.preventDefault(); spaced = true; if (!e.repeat) hold(true); return; } if (e.repeat || c) return; e.preventDefault(); if (line) line.skip(); else tap?.(); });
  addEventListener('keyup', (e) => { if (spaced && (e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); hold?.(false); setTimeout(() => { spaced = false; }, 50); } });

  // 手指或滑鼠移動、手機傾斜：鏡頭跟著偏一點
  const look = (e) => W.pointer(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2);
  addEventListener('pointermove', (e) => { look(e); if (ui.holding && ui.hand) ui.hand = [e.clientX, e.clientY]; }); let base = null; if (matchMedia('(pointer:coarse)').matches) addEventListener('deviceorientation', (e) => { if (e.gamma == null) return; base ??= [e.gamma, e.beta]; base = [base[0] + (e.gamma - base[0]) * 0.01, base[1] + (e.beta - base[1]) * 0.01]; W.pointer((e.gamma - base[0]) / 16, (e.beta - base[1]) / 20); });
  // 手機鍵盤彈出時，把紙條往上推
  const vv = window.visualViewport; if (vv) { const kb = () => { const k = Math.max(0, innerHeight - vv.height - vv.offsetTop); root.style.setProperty('--kb', (k > 80 && vv.scale < 1.05 ? k : 0) + 'px'); }; vv.addEventListener('resize', kb); vv.addEventListener('scroll', kb); }
  return ui;
}
