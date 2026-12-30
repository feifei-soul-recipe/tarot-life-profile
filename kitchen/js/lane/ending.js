/* 走進光裡：那個人是誰、巷口的鎖、你帶來的六樣材料。
   生日只在這支裝置上計算，不存、不傳。六樣材料用 cards.js 的 external 算，跟第一夜同一個算法。 */
import { v3, quat, ease } from '../world.js';
import { el, lines, btn, link } from '../ui.js';
import { cardNote } from '../sound.js';
import { CARDS, external } from '../cards.js';
import { T as FIRST } from '../story.js';
import { SIZE, tidy } from './things.js';
import { T } from './story.js';

const E = T.end, U = FIRST.ui;

/* 年月日三個選單 */
function dates(done) {
  const form = el('form', 'panel place key'), box = el('div', 'dates'), err = el('p', 'err'), now = new Date().getFullYear(), opt = (s, v, t) => { const o = el('option', '', t); o.value = v; s.append(o); }, mk = (k, name) => { const l = el('label', '', name), s = el('select'); s.id = 'key-' + k; s.required = true; l.append(s); box.append(l); return s; };
  const Y = mk('y', U.year), M = mk('m', U.month), D = mk('d', U.day); err.hidden = true; err.setAttribute('role', 'alert'); for (let y = now; y >= 1930; y--) { if (y === 1992) opt(Y, '', U.pick); opt(Y, y, y); } Y.value = ''; opt(M, '', U.pick); for (let m = 1; m <= 12; m++) opt(M, m, m);
  const days = () => { const keep = +D.value, n = Y.value && M.value ? new Date(+Y.value, +M.value, 0).getDate() : 31; D.replaceChildren(); opt(D, '', U.pick); for (let d = 1; d <= n; d++) opt(D, d, d); D.value = keep && keep <= n ? keep : ''; }; days(); Y.onchange = M.onchange = days;
  form.noValidate = true; form.onsubmit = (e) => { e.preventDefault(); const bad = [Y, M, D].find((s) => !s.value); if (bad) { err.textContent = U.birthErr; err.hidden = false; bad.focus(); return; } done([+Y.value, +M.value, +D.value]); }; const go = btn(E.open, 'paper'); go.type = 'submit'; form.append(box, err, go); return form;
}

export async function ending(A, way) {
  const { W, S, X, st, to, snd, body, say, reduced, things } = A, face = { yaw: way > 0 ? -Math.PI / 2 : Math.PI / 2, pitch: 0.02, z: -4.9 }, far = { d: Math.max(1.5, (S.exit.x - body.me.x) * way) }, lead = () => { S.exit.x = body.me.x + way * far.d; }; let hook = null; W.after.add(lead); const root = document.getElementById('ui'); root.classList.add('bright'); A.modal = true;   // 光一直在前面 far.d 公尺：巷子換段也不會跑掉
  snd.set('rain', 0, 3); to(X, 'rain', 0, 3); say(E.him[0], 3); to(far, 'd', 6.2, 3.4, ease.io); to(S.exit, 'a', 1.55, 3); to(st, 'exposure', 1.65, 3); to(S, 'dawn', 0.3, 4); to(S, 'sha', 0, 1); await body.go(face, 2.6); body.slow = true;
  await A.wait(0.6); snd.chord([50, 57, 62, 66, 69, 74], 0.30, 0.16); say(E.him[1], 3.4, '', true); await A.wait(3.4); A.hush();
  const ask = (make) => new Promise((ok) => { A.modal = true; make(ok); });
  await ask((ok) => A.panel(lines('h2', 'big', E.line), btn(E.go, 'paper', ok)));

  /* 鎖：六個圈，等六樣材料 */
  const rings = () => { const r = el('div', 'six'); for (let i = 0; i < 6; i++) r.append(el('span')); return r; };
  const birth = await ask((ok) => { const f = dates(ok), r = rings(); f.prepend(el('h2', '', E.lock), lines('p', '', E.ask), r); f.append(link(E.skip, () => ok(null)), el('p', 'note', FIRST.birthNote)); A.show(f); });
  if (birth) {
    const six = external(...birth), r = rings(), list = [...r.children]; A.panel(el('h2', '', E.lock), r); const load = Promise.all(six.map((n) => W.load('f' + n).then((p) => tidy(n, p)).catch(() => null)));
    // 六樣材料一樣一樣浮上來，排在光的前面。它們比眼睛高，要往這邊傾，才看得到碟子裡裝什麼（矮的傾多一點）
    const wide = body.wide(), f = body.fwd, rt = v3.norm(v3.cross(f, [0, 1, 0])), D = 1.3, hh = W.cam.tn * D, hw = hh * W.aspect, gap = wide ? Math.min(0.24 * hw, 0.42 * hh) : 0.60 * hw, high = wide ? 0.26 : 0.52, size = gap * 0.44, spots = six.map((_, i) => [(i % 3 - 1) * gap, high * hh - Math.floor(i / 3) * gap * (wide ? 1.05 : 1.12)]), models = await load, base = () => v3.mad([body.me.x, body.me.y, body.me.z], f, D); body.focus = D;
    S.foods = []; const items = []; hook = () => { for (const o of items) { o.a += 0.45; const [x, y] = o.at, c = v3.add(v3.mad(base(), rt, x), [0, y + 0.006 * Math.sin(st.t * 1.3 + o.i) - 0.16 * (1 - o.u), 0]), q = quat.mul(quat.euler(0, way > 0 ? 90 : -90, 0), quat.mul(quat.euler(o.lean, 0, 0), quat.euler(0, o.a, 0))); o.f.q = q; o.f.p = v3.sub(c, quat.rot(q, [0, SIZE[o.n][0] * o.f.s, 0])); } S.hand.p = v3.add(v3.mad([body.me.x, body.me.y, body.me.z], f, 0.45), [0, 0.35, 0]); }; W.hooks.add(hook); to(S.hand, 'a', 0.42, 1.2);
    for (let i = 0; i < 6; i++) { const n = six[i]; list[i].textContent = CARDS[n].food; list[i].classList.add('in'); snd.note(cardNote(n) - 12, 0.40); snd.clink(0.35); if (models[i]) { const o = { f: { parts: models[i], p: base(), q: quat.id(), s: 0.001 }, i, n, at: spots[i], a: i * 60, u: 0, lean: SIZE[n][0] < 0.035 ? -46 : -28 }; items.push(o); S.foods.push(o.f); to(o.f, 's', size / SIZE[n][1], reduced ? 0.2 : 0.7, ease.back); to(o, 'u', 1, reduced ? 0.2 : 0.9, ease.out); } await A.wait(0.62); }
    await A.wait(0.5); snd.unlatch(0.7); snd.melody(six, 0.30, 0.34); const got = [...new Set(six)].filter((n) => things.found.has(n)).length, a = A.anchor(E.manual, A.links.manual, 'paper'); A.leaveTo(a, true);
    await ask((ok) => A.panel(el('p', 'tag', E.done), lines('h2', '', E.six), r, got ? el('p', 'note', E.got(got)) : null, a, link(E.stay, ok)));
  } else { const a = A.anchor(E.manual, A.links.manual, 'paper'); A.leaveTo(a, true); await ask((ok) => A.panel(el('p', 'tag', E.done), lines('h2', '', E.line), a, link(E.stay, ok))); }

  /* 留在巷子裡：天快亮了 */
  A.modal = false; A.panel(); for (const f of S.foods || []) to(f, 's', 0, 0.4); to(S.hand, 'a', 0, 0.4); await to(st, 'black', 1, 0.5); if (hook) W.hooks.delete(hook); W.after.delete(lead); root.classList.remove('bright'); S.foods = []; body.slow = false; body.focus = 0; body.ride = false; S.exit.a = 0; st.exposure = 1.35; S.dawn = 0.7; body.cut({ x: S.org(body.me.x) - 0.1, y: 0.5, z: W.aspect < 0.8 ? -6.1 : -5.6, yaw: 0, pitch: -0.05 }); await to(st, 'black', 0, 1.2); say(E.dawn[0], 3); setTimeout(() => say(E.dawn[1], 4), 3400);
}
