/* 一整晚的流程。台詞在 story.js、食材在 cards.js；這裡決定什麼時候發生什麼事。
   所有等待都跟著畫面的時間走：切到別的分頁，故事會停在原地等你。 */
import { T } from './story.js';
import { CARDS, external, hidden } from './cards.js';
import { SHOTS, POT, CUT, Node, quat, v3, m4, clamp, mix, lin, ease } from './world.js';
import { cardNote } from './sound.js';

const DEG = Math.PI / 180, DRAWER = 17 * DEG;
const LAY = { wide: [[-0.205, -0.055], [0, -0.055], [0.205, -0.055], [-0.205, 0.125], [0, 0.125], [0.205, 0.125]], tall: [[-0.105, -0.135], [0.105, -0.135], [-0.105, 0.035], [0.105, 0.035], [-0.105, 0.205], [0.105, 0.205]] };
const TURN = [14, -22, 8, -10, 25, -6];

const HAND = '"LXGW WenKai TC","Kaiti TC","BiauKai","Noto Serif TC",serif';

export function createNight(W, ui, snd, { reduced = false, onAct = () => {} } = {}) {
  const { st, nodes, to } = W; let S = {};
  const wait = (sec) => new Promise((ok) => { let t = 0; const h = (dt) => { t += dt; if (t >= sec) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); });
  const tall = () => W.G.canvas.clientHeight > W.G.canvas.clientWidth * 1.05;
  const shoot = (s, d = 2.4, e) => W.shoot(s, reduced ? Math.min(d, 0.9) : d, e);
  const say = (text, o) => ui.say(text, o);
  // 門外的人開口：玻璃起一點霧、影子靠近一點，鍋子和刀都先退到景深裡
  const HIM = [0.06, 0.62, -1.8];
  const he = async (text, o = {}) => { to(st, 'fog', 0.75, 0.5); if (o.look !== false) W.focusOn(HIM, 3.4); await say(text, { who: 'g', ...o }); to(st, 'fog', 0, 2.6); };
  const drawer = (d, sec) => { const h = nodes.drawer.home; return to(nodes.drawer, 'pos', [h[0] + Math.sin(DRAWER) * d, h[1], h[2] + Math.cos(DRAWER) * d], sec, ease.io); };
  const food = (n) => W.load('f' + n);

  function reset() {
    S = { taps: [], knock: [0, 0.52, 1.04], added: [], said: 0 }; W.clearPieces(); W.extras.length = 0;
    Object.assign(st, { lamp: 0, buzz: 0, ext: 0.92, rain: 1, flash: 0, exposure: 1, flip: 0, vig: 0.55, cold: 0, black: 0, fog: 0, side: 0, flame: 0, pivot: [0.02, 1.876, -0.06], amb: 1, dust: 1 }); Object.assign(st.man, { a: 0.62, dist: 0.8, x: 0, y: 0, s: 1, follow: 1 });
    Object.assign(st.soup, { on: true, level: 0.0705, broth: lin('#e2c8a0'), swirl: lin('#e2c8a0'), mix: 0, boil: 0.05, foam: 0, oil: 0.22, dome: 0, over: 0, puff: 1 }); Object.assign(st.steam, { pot: 0.25, bowl: 0 }); st.bowlSoup.on = false;
    for (const n of ['key', 'slip', 'bowl', 'figure']) { nodes[n].on = false; nodes[n].parent = null; nodes[n].s = 1; } nodes.door.on = true; nodes.door.q = quat.id(); nodes.lamp.skip = null; nodes.knob.q = quat.id(); drawer(0, 0); W.slices.forEach((s) => { s.on = false; });
    Object.assign(nodes.daikon, { pos: [...CUT], s: 1, on: true }); Object.assign(nodes.knife, { pos: [-0.435, 0.028, 0.325], q: quat.euler(90, 192, 0), on: true }); Object.assign(nodes.lid, { pos: [0.93, 0.001, -0.12], q: quat.id() }); Object.assign(nodes.clock, { pos: [0.92, 0.92, -1.745], q: quat.id() }); W.cam.shake = 0;
  }

  /* ---------- 一、點燈 ---------- */
  async function lampScene() {
    shoot('lamp', 3.4); await wait(1.5); await say(T.lampIntro);
    for (let i = 0; i < 3; i++) {
      await ui.press(T.lampAsk[i], { also: () => true }); S.taps.push(st.t); snd.lampClick(i === 2); W.swing(0.20 - i * 0.05, -0.12);
      if (i < 2) {                                                         // 閃一下：第一次門外的人還在，第二次就不見了
        Object.assign(st.man, i === 0 ? { a: 0.95, dist: 0.2 } : { a: 0 }); snd.buzz(0.30, 1); st.lamp = 0.9; await wait(0.07); st.lamp = 0.05; await wait(0.06); st.lamp = 0.8; await wait(i ? 0.22 : 0.15); st.lamp = 0; if (i === 0) Object.assign(st.man, { a: 0.62, dist: 0.8 }); await wait(0.10);
      } else { st.man.a = 0; snd.buzz(0.5, 0.8); st.lamp = 0.8; await wait(0.06); st.lamp = 0.2; await wait(0.08); st.buzz = 0.6; st.lamp = 1; to(st, 'buzz', 0, 0.9); snd.note(50, 0.42, 0.1, 5); snd.note(57, 0.26, 0.5, 5); }
    }
    let [a, b] = [S.taps[1] - S.taps[0], S.taps[2] - S.taps[1]]; const k = Math.min(1, 1.35 / Math.max(a, b)); S.knock = [0, Math.max(0.30, a * k), Math.max(0.30, a * k) + Math.max(0.30, b * k)];
    st.ext = 0.92; await wait(1.3);
  }

  /* ---------- 二、桌上的六樣 ---------- */
  const place = (i) => { const [x, z] = LAY[tall() ? 'tall' : 'wide'][i]; return [x, 0.0065, z]; };
  const dish = (parts, i, y) => { const [x, y0, z] = place(i), n = new Node({ parts, card: S.six[i], pos: [x, y ?? y0, z], q: quat.euler(0, TURN[i], 0), occ: [0, 0.025, 0, 0.046], home: i }); W.extras.push(n); return n; };
  const tableShot = () => (tall() ? 'tableP' : 'table');
  async function tableScene() {
    shoot(tableShot(), 3.2); await wait(1.4); await say(T.birthIntro[0]); S.birth = await ui.birth(); const { y, m, d } = S.birth; S.six = external(y, m, d); S.hid = hidden(y, m, d);
    const parts = await ui.busy(Promise.all(S.six.map(food))); S.hid.forEach(food); W.later();
    for (let i = 0; i < 6; i++) { const p = place(i), n = dish(parts[i], i, 0.13); to(n, 'pos', p, 0.42, ease.in).then(() => { snd.plop(0.004); }); snd.note(cardNote(S.six[i]) - 12, 0.42, 0.34, 3.2); await wait(0.50); }
    await wait(0.5); await say(T.shelf); const cnt = {}; S.six.forEach((n) => { cnt[n] = (cnt[n] || 0) + 1; }); for (const n in cnt) if (cnt[n] > 1) await say(T.repeat[Math.min(4, cnt[n])](CARDS[n].food));
    const uniq = [...new Set(S.six)];
    for (;;) {
      const pick = await ui.shelf(T.shelfAsk, uniq.map((n) => ({ v: n, label: CARDS[n].food })), T.shelfNext, (x, y2) => { const o = W.hit(x, y2, W.extras); return o ? o.card : null; }); if (pick === 'next') break;
      const o = W.extras.find((e) => e.card === pick), c = CARDS[pick]; await lookAt(o, [0, 0.085, 0.02], () => ui.card({ food: c.food, name: c.name, teaser: c.teaser, taste: c.taste }, T.shelfPut), () => shoot(tableShot(), 1.25));
    }
    ui.clear();
  }
  // 拿起來看：食材離開桌面慢慢轉，鏡頭湊近，其他的都糊掉
  const LOOK = (p) => ({ at: [p[0], p[1] + 0.036, p[2]], dir: [0.05, 0.52, 1], w: 0.215, h: 0.175, fov: 32, ap: 0.72, focus: [p[0], p[1] + 0.05, p[2] + 0.02] });
  async function lookAt(o, p, body, back) {
    const h = [...o.pos], q = [...o.q], s0 = o.s; snd.note(cardNote(o.card) - 12, 0.34); let a = TURN[o.home ?? 0]; const spin = (dt) => { a += dt * (reduced ? 0 : 20); o.q = quat.euler(7, a, 0); };
    shoot(LOOK(p), 1.25); to(o, 'q', quat.euler(7, a, 0), 0.5); to(o, 's', 1, 1.0); await to(o, 'pos', p, 1.0); W.hooks.add(spin); await body(); W.hooks.delete(spin); if (!back) return;
    back(); to(o, 'q', q, 0.8); to(o, 's', s0, 0.8); await to(o, 'pos', h, 0.8); snd.plop(0.003);
  }

  /* ---------- 三、沒說出口的那一句 ---------- */
  const SLIP = { pos: [-0.052, 0.0125, -0.058], q: quat.euler(0, 9, 0) };
  async function unsaidScene() {
    shoot('chest', 2.8); await wait(1.2); snd.drawer(0.5, 0.8); drawer(0.105, 0.9); await say(T.unsaidAsk[0]);
    const opts = S.hid.slice(0, 3).map((n) => ({ v: n, label: CARDS[n].unsaid })); const r = await ui.unsaid(T.unsaidAsk[1], opts); const cand = S.hid.filter((n) => !S.six.includes(n)), first = (cand.length ? cand : S.hid)[0];
    if (typeof r === 'number') { S.guest = r; S.line = CARDS[r].unsaid; S.note = S.line; } else if (r === 'none') { S.guest = first; S.line = CARDS[first].unsaid; S.note = T.unsaidNothing; } else { S.guest = first; S.line = r.text; S.note = r.text; S.own = true; }
    await ui.busy(W.paintSlip(S.note, HAND)); const s = nodes.slip, V = SHOTS.drawer, D = tall() ? 0.46 : 0.36, ny = tall() ? 0.30 : 0.24, eye = W.place(0, ny, D, V); s.on = true; s.parent = null; s.pos = W.place(0.2, -1.5, D, V); s.q = W.facing(-22, V); shoot('drawer', 1.5); snd.paper(1); W.focusOn(eye, 5); to(s, 'q', W.facing(-3, V), 1.5); await to(s, 'pos', eye, 1.5, ease.out);
    say(T.drawerLock[0], { stay: true }); await wait(reduced ? 2.6 : 2.3); snd.paper(0.7); W.focusOn(V.focus, 3); to(s, 'q', quat.euler(4, 25, 2), 1.3); await to(s, 'pos', [-0.372, 0.126, -0.010], 1.3); await wait(0.15); snd.paper(0.5);
    s.parent = nodes.drawer; const c = Math.cos(DRAWER), n = Math.sin(DRAWER), dx = -0.372 - nodes.drawer.pos[0], dz = -0.010 - nodes.drawer.pos[2]; s.pos = [c * dx - n * dz, 0.126 - 0.0155, n * dx + c * dz]; s.q = quat.euler(4, 8, 2); to(s, 'q', SLIP.q, 0.5); await to(s, 'pos', SLIP.pos, 0.5, ease.in); await wait(0.6);
    snd.drawer(0.55, 1); await drawer(0, 0.6); await wait(0.55); snd.lock(1); await wait(0.25); await say(T.drawerLock[1]);
  }

  /* ---------- 四、敲門 ---------- */
  const rap = (times) => { for (const t of times) wait(t + 0.02).then(() => { nodes.door.q = quat.euler(0, 0.16, 0); to(nodes.door, 'q', quat.id(), 0.16, ease.out); W.swing(0.018, 0.028); }); return wait(times[2] + 0.25); };
  const knock = (v = 1) => { snd.knock(S.knock, v); return rap(S.knock); };
  async function knockScene() {
    ui.clear(); shoot(tableShot(), 2.6); await wait(2.3); Object.assign(st.man, { a: 0, dist: 0.5 }); await knock(1); await wait(0.9); to(st.man, 'a', 0.95, 0.9); to(st.man, 'dist', 0.12, 2.6); shoot('door', 2.6); await wait(1.5); await say(T.knock[0]); await say(T.knock[1]); await say(T.knock[2]); await wait(0.5); shoot('close', 9); for (const l of T.greet) await he(l); await wait(0.3);
  }

  /* ---------- 五、切菜：切一刀，他說一句 ---------- */
  const sliceAt = (k, n) => ({ pos: [CUT[0] + 0.034 + 0.0172 * (n - k), 0.0425, CUT[2] + (n === k ? 0 : 0.002 * (k % 2))], q: quat.euler(0, 5 + (k % 3) * 3 - 3, -[80, 63, 58, 61, 57][k]) });
  async function cutScene() {
    ui.clear(); const kn = nodes.knife, q0 = quat.euler(0, 95, 0), tilt = quat.mul(q0, quat.euler(0, 0, 9)), up = [CUT[0] + 0.006, 0.142, CUT[2] + 0.10], dn = [CUT[0] + 0.004, 0.0745, CUT[2] + 0.094]; shoot('cut', 2.8); to(kn, 'q', tilt, 1.6); await to(kn, 'pos', up, 1.6); await wait(0.7);
    const lines = [...T.cutLead, ...CARDS[S.guest].say];
    for (let i = 0; i < 5; i++) {
      await ui.press(T.cutAsk, { also: () => true }); W.focusOn(SHOTS.cut.focus, 9); snd.chop(1); to(kn, 'q', q0, 0.07); await to(kn, 'pos', dn, 0.075, ease.in); W.cam.shake = 0.6; to(W.cam, 'shake', 0, 0.2);
      const s = W.slices[i]; s.on = true; s.pos = [CUT[0] + 0.008, CUT[1], CUT[2]]; s.q = quat.euler(0, 5, 0); W.slices.slice(0, i).forEach((o, k) => to(o, 'pos', sliceAt(k, i).pos, 0.26, ease.out)); to(s, 'q', sliceAt(i, i).q, 0.30, ease.in); to(s, 'pos', sliceAt(i, i).pos, 0.30, ease.in); nodes.daikon.s = [1 - 0.13 * (i + 1), 1, 1];
      await wait(0.12); to(kn, 'q', tilt, 0.34); await to(kn, 'pos', up, 0.34, ease.out); if (i === 4) { shoot('cutLook', 2.2); await wait(0.9); } await he(lines[i]); if (i < 4) W.focusOn(SHOTS.cut.focus, 3);
    }
    await wait(0.4); await he(T.cutBreak[0]); await wait(1.1); await he(T.cutBreak[1]); await say(T.cutAfter); to(kn, 'q', quat.euler(90, 192, 0), 1); to(kn, 'pos', [-0.435, 0.028, 0.325], 1);
  }

  /* ---------- 六、放進鍋裡 ---------- */
  const tint = (id, k) => { const c = lin(CARDS[id].broth), s = st.soup; s.swirl = c; to(s, 'mix', clamp(0.5 + k * 0.5), 0.9); wait(1.6).then(() => { to(s, 'broth', v3.mix(s.broth, c, 0.28 + 0.34 * k), 3.5); to(s, 'mix', 0, 4.2); }); if (id === 14 || id === 19) to(s, 'oil', 0.8, 2); };
  const HOW = { 1: { solid: 0.9, w: 0.0042 }, 3: { w: 0.0036 }, 14: { w: 0.0024 }, 18: { solid: 1, w: 0.0052 } };
  async function pourIn(id, label, limit) {
    const c = CARDS[id], parts = await ui.busy(food(id)), o = { spread: 0.055 }; let held = 0, amt = 0, next = 0; const run = (dt) => {
      if (!ui.holding || amt >= 1) { W.stream.on = 0; snd.set('pour', 0, 0.12); return; } held += dt; if (c.add === 'pour') { if (!W.stream.on) { Object.assign(W.stream, { on: 1, solid: 0, w: 0.0032, col: lin(c.broth), ...HOW[id] }); if (!HOW[id].solid) W.stream.col = { 3: [0.90, 0.52, 0.08], 14: [0.62, 0.26, 0.04] }[id]; } snd.set('pour', 0.55, 0.15); amt = held / 3.2; } else if (c.add === 'grain') { snd.set('pour', 0.28, 0.1); amt = held / 2.8; next -= dt; while (next < 0) { next += 0.034; W.drop(id, parts, { ...o, spread: 0.034, sink: { 4: 1, 8: 1, 22: 0.3 }[id] ?? 0, melt: id === 4 ? 1.6 : 0, h: 0.30 }); } } else { next -= dt; if (next < 0) { next = 0.27; amt += 1 / 10; W.drop(id, parts, { ...o, melt: id === 15 ? 0.05 : 0 }); } }
    };
    W.hooks.add(run); await ui.hold(label, { done: () => amt >= limit }); W.hooks.delete(run); W.stream.on = 0; snd.set('pour', 0, 0.12); tint(id, clamp(amt)); return clamp(amt);
  }
  async function addScene() {
    ui.clear(); shoot('pot', 2.8); to(st, 'flame', 1, 1.2); snd.set('flame', 1, 1.2); snd.set('boil', 0.16, 3); to(st.soup, 'boil', 0.16, 3); to(st.steam, 'pot', 0.7, 3); await wait(1.3); await say(T.addIntro); const left = [...new Set(S.six)];
    while (left.length && S.added.length < 3) {
      const r = await ui.choose(S.added.length ? T.addMore : T.addAsk, left.map((n) => ({ v: n, label: CARDS[n].food })), S.added.length ? { v: 'done', label: T.addDone } : null); if (r === 'done') break; left.splice(left.indexOf(r), 1); shoot('potUp', 1.6); const k = await pourIn(r, T.addHold, 0.01), much = k > 0.62; S.added.push({ id: r, k });
      await wait(0.8); shoot('pot', 1.8); await wait(1.3); await he(much ? CARDS[r].much : CARDS[r].just); await say(T.addNotes[S.said++]); W.focusOn(SHOTS.pot.focus, 3);
    }
  }

  /* ---------- 七、湯滾出來 ---------- */
  async function boilScene() {
    ui.clear(); const lid = nodes.lid, on = [POT[0] + 0.002, POT[1] + 0.1085, POT[2]]; shoot('pot', 1.4); await to(lid, 'pos', [0.72, 0.36, 0.0], 0.7); await to(lid, 'pos', on, 0.55, ease.in); snd.chop(0.5); snd.set('lid', 0.05, 0.1); await wait(1.0);
    let heat = 0.2, press = 0, line = 0, freed = false, t = 0; const s = st.soup, sim = (dt) => {
      t += dt; const h = ui.holding, goal = h ? 1 : 0.72; heat += (goal - heat) * (1 - Math.exp(-dt * (h ? 1.5 : 0.8))); if (h) press += dt; s.boil = heat; s.foam = heat; s.dome = 0.012 * heat; s.over = clamp(s.over + (h ? 0.115 : 0.05) * dt * (heat > 0.6 ? 1 : 0.4), 0, h ? 1 : Math.max(s.over, 0.55)); s.puff = 0.9 + 0.35 * heat + (h ? 0.12 * Math.sin(t * 19) : 0); st.steam.pot = 0.7 + heat * 1.3;
      const j = h ? 1 : 0.6, a = heat * heat * j; lid.pos = [on[0] + Math.sin(t * 47) * 0.0010 * a, on[1] + 0.0010 + Math.abs(Math.sin(t * 23) * Math.sin(t * 31)) * 0.0085 * a, on[2]]; lid.q = quat.euler(Math.sin(t * 29) * 2.1 * a, 0, Math.cos(t * 35) * 2.3 * a); W.cam.shake = a * (h ? 1.0 : 0.35); snd.level.lid = a * (h ? 1 : 0.55); if (Math.random() < dt * s.over * 2.2) snd.sizzle(0.6, s.over);
    }; W.hooks.add(sim); snd.set('boil', 0.75, 2.2); to(st.man, 'dist', 0, 3); to(st.man, 's', 1.05, 5); await wait(1.4); await say(T.boil, { stay: true });
    // 越用力壓，滾得越兇；他說出那句話之後，只剩下放手
    const ctl = ui.lid(T.boilAsk); await ctl.until(() => press > 0.35); snd.set('boil', 1, 0.5); shoot('potNear', 5); ctl.label(T.boilHard); await ctl.until(() => press > 1.7); to(st, 'fog', 0.9, 0.5); W.focusOn(HIM, 1.6); await say(T.boilSay, { who: 'g', quick: 1 }); await ctl.until(() => press > 3.4); await say(S.line, { who: 'g', big: 1, stay: true, quick: 1 }); await wait(0.5); ctl.label(T.boilLet); await ctl.released(); freed = true; W.hooks.delete(sim); ctl.end();
    // 一放手，什麼聲音都沒有了
    snd.hush(0.06); snd.stopRain(0.10); st.rain = 0; W.cam.shake = 0; to(st, 'fog', 0, 3); to(lid, 'q', quat.euler(0, 40, -8), 0.7, ease.out); to(lid, 'pos', [0.74, 0.34, -0.06], 0.7, ease.out).then(() => { to(lid, 'q', quat.id(), 0.9); to(lid, 'pos', [0.93, 0.001, -0.12], 0.9); }); to(s, 'boil', 0.03, 0.9); to(s, 'foam', 0, 1.6); to(s, 'dome', 0, 0.7); to(s, 'over', 0, 2.6); to(s, 'puff', 0.12, 1.1); W.focusOn(SHOTS.pot.focus, 2); to(st.man, 's', 1, 3); st.steam.pot = 2; to(st.steam, 'pot', 0.35, 5); to(st, 'flame', 0, 0.3); await wait(2.6); ui.clear(); for (const l of T.boilAfter) await say(l); await wait(0.6);
  }

  /* ---------- 八、雨停了，抽屜自己開了 ---------- */
  async function quietScene() {
    ui.clear(); snd.set('tone', 0.35, 4); snd.set('clock', 1, 1.5); to(st, 'exposure', 2.6, 1.6); shoot('clock', 2.6); await wait(2.0); await say(T.quiet); await wait(1.0); to(st, 'exposure', 1, 1.8); shoot('chest', 2.4); await wait(2.6); snd.lock(0.6); await wait(0.45); snd.drawer(0.8, 0.55); drawer(0.030, 1.1); const k = nodes.key, h = new Node({ parts: await food(S.guest), parent: nodes.drawer, pos: [0.078, 0.0115, -0.062], s: 0.62, q: quat.euler(0, 20, 0), card: S.guest }); W.extras.push(h);
    k.on = true; k.parent = nodes.drawer; k.pos = [0.012, 0.0150, -0.085]; k.q = quat.euler(0, 24, 0); await wait(1.1); await ui.press(T.drawerAsk, { also: () => true }); const IN = (x, z, w = 0.150) => ({ at: [x, 0.030, z], dir: [0.07, 1.45, 0.34], w, h: w * 0.86, fov: 32, ap: 0.75, focus: [x, 0.032, z] }); snd.drawer(0.6, 0.8); drawer(0.118, 0.8); shoot(IN(-0.408, -0.018), 2.0); await wait(1.5); await say(T.drawerIn[0]); shoot(IN(-0.362, -0.050, 0.125), 1.6); await wait(0.7); snd.keyPick(1); await say(T.drawerIn[1]); shoot(IN(-0.296, -0.060, 0.135), 1.6); await wait(0.6); snd.note(cardNote(S.guest) - 12, 0.36); await say(T.drawerIn[2]);
    const c = CARDS[S.guest], m = m4.pt(h.world(), [0, 0, 0]); h.parent = null; h.pos = [m[0], m[1], m[2]]; h.q = quat.euler(0, 37, 0); await lookAt(h, [-0.19, 0.10, 0.05], () => ui.card({ food: c.food, name: c.name, teaser: c.teaser, taste: T.hiddenNote }, T.hiddenAdd)); snd.keyPick(0.7); to(k, 'pos', [0.012, 0.20, -0.02], 0.9).then(() => { k.on = false; }); h.on = false; shoot('potUp', 2.2); await wait(1.7); const parts = await food(S.guest);
    if (c.add === 'pour') { Object.assign(W.stream, { on: 1, solid: 0, w: 0.003, col: lin(c.broth), ...HOW[S.guest] }); snd.set('pour', 0.3, 0.2); await wait(1.3); W.stream.on = 0; snd.set('pour', 0, 0.2); } else for (let i = 0; i < (c.add === 'grain' ? 26 : 3); i++) { W.drop(S.guest, parts, { spread: 0.05, h: 0.30, melt: S.guest === 4 ? 1.6 : 0 }); await wait(c.add === 'grain' ? 0.045 : 0.42); }
    tint(S.guest, 0.35); snd.chord([50, 57, 62, 66], 0.30, 0.16, 6); await wait(1.4); shoot('pot', 2.4); await wait(1.4);
  }

  /* ---------- 九、開門 ---------- */
  async function doorScene() {
    ui.clear(); shoot('door', 2.6); await wait(1.8); for (const l of T.leave) await he(l); to(st.man, 'dist', 0.9, 5); to(st.man, 'a', 0.45, 5); to(st.man, 's', 0.90, 6); await wait(1.1); const r = await ui.choose(T.replyAsk, T.reply.map((v) => ({ v, label: v })), null, { list: 1 }); S.reply = r; await say(r, { who: 'y' }); to(st.man, 'a', 0.95, 2.2); to(st.man, 's', 1, 2.2); await to(st.man, 'dist', 0.1, 2.6); await say(T.handle[0]);
    shoot('knob', 2.6); to(st, 'exposure', 1.8, 2); await wait(2.1); snd.ratchet(1); to(nodes.knob, 'q', quat.euler(0, 0, -16), 0.5); await wait(0.6); snd.ratchet(0.7); to(nodes.knob, 'q', quat.id(), 0.4); await say(T.handle[1]);
    const k = nodes.key, hole = [0.408, -0.0175, -1.7755], q0 = quat.euler(0, 180, -90); shoot('lock', 1.6); k.on = true; k.parent = null; k.s = 1.5; k.q = quat.mul(quat.euler(24, -20, 0), q0); k.pos = [hole[0] - 0.03, hole[1] - 0.13, hole[2] + 0.26]; to(k, 'q', q0, 1.3); await to(k, 'pos', [hole[0], hole[1], hole[2] + 0.086], 1.4); snd.keyIn(1); await to(k, 'pos', [hole[0], hole[1], hole[2] + 0.062], 0.35); let a = 0, tick = 0; const turn = (dt) => { if (!ui.holding) { a = Math.max(0, a - dt * 0.6); } else { a = Math.min(1, a + dt / 2.1); if (a - tick > 0.11) { tick = a; snd.ratchet(0.6 + a * 0.5); } } k.q = quat.mul(quat.euler(0, 0, -a * 180), q0); }; W.hooks.add(turn); await ui.hold(T.keyAsk, { done: () => a >= 1, auto: true }); W.hooks.delete(turn); snd.unlatch(1); await wait(0.9);
    // 先退回來看著整扇門，它才往外開。外面沒有人，也沒有光
    k.parent = nodes.door; k.pos = v3.sub(k.pos, nodes.door.pos); to(st, 'exposure', 1.1, 1.6); to(st.man, 'a', 0.55, 1.6); to(st.man, 'dist', 0.85, 1.6); shoot('door', 1.8); await wait(1.7); snd.creak(3.4, 1); to(st.man, 'a', 0, 1.5); to(st, 'ext', 0, 3.2, ease.lin); to(nodes.door, 'q', quat.euler(0, 96, 0), 3.6, ease.io); await wait(1.5); shoot({ ...SHOTS.door, eye: [0.05, 0.56, -1.05] }, 4.2, ease.in); await wait(1.6);
    snd.buzz(0.4, 0.8); st.lamp = 0.25; await wait(0.09); st.lamp = 0.8; await wait(0.22); snd.buzz(0.25, 0.8); st.lamp = 0.1; await wait(0.10); st.lamp = 0.55; await wait(0.14); st.lamp = 0; await to(st, 'black', 1, 0.6); snd.hush(0.4); snd.set('clock', 0, 0.4);
  }

  /* ---------- 十、一面鏡子 ---------- */
  const NEAR = { ...SHOTS.mirror, eye: [0, 0.60, -2.12], wide: { ...SHOTS.mirror.wide, eye: [0, 0.59, -2.10], at: [0, 0.545, -1.00] } };
  async function mirrorScene() {
    ui.clear(); await W.later(); await wait(1.3); snd.set('heart', 0.8, 1); ui.dark(true); await say(T.dark[0], { dim: 1, min: 2.0 }); await wait(0.9); await say(T.dark[1], { dim: 1, min: 2.4 }); await wait(2.0); await say(T.dark[2], { dim: 1, min: 2.0 }); await wait(1.2);
    // 鏡子裡：燈在你身後，鐘走回正的方向
    nodes.door.on = false; Object.assign(st, { flip: 1, ext: 0, exposure: 1.25, lamp: 0, pivot: [0.06, 2.2, -0.80], vig: 0.7 }); nodes.lamp.skip = 'board'; W.extras.length = 0; Object.assign(nodes.figure, { on: true, amb: 1.6, pos: [0, 0, -1.0], q: quat.euler(0, 180, 0) }); Object.assign(nodes.bowl, { on: true, parent: nodes.figure, pos: [0, 0.258, 0.238], s: 1 }); Object.assign(st.bowlSoup, { on: true, broth: [...st.soup.broth] }); st.steam.bowl = 1; nodes.clock.pos = [-0.62, 1.02, 1.44]; nodes.clock.q = quat.euler(0, 180, 0);
    const sway = (dt) => { nodes.figure.pos = [W.cam.px * -0.05, Math.sin(st.t * 1.5) * 0.0022, -1.0]; }; W.hooks.add(sway); shoot('mirror', 0); st.black = 0; ui.dark(false); snd.set('heart', 0, 0.3); snd.lampClick(true); snd.buzz(0.4, 0.6); st.lamp = 0.5; await wait(0.08); st.lamp = 0; await wait(0.35); st.buzz = 0.5; to(st, 'buzz', 0, 0.8); st.lamp = 0.35; to(st, 'lamp', 1, 2.6); await wait(1.6); await say(T.dark[3], { min: 2.6 }); snd.melody(S.six, 0.34); await wait(1.2);
    knock(0.55); for (const t of S.knock) wait(t + 0.03).then(async () => { st.lamp = 0.55; await wait(0.07); st.lamp = 1; }); await say(T.proof[0], { min: 2.8 }); const px = W.cam.tx; if (!reduced) { W.pointer(-0.9, 0); wait(1.5).then(() => W.pointer(px, 0)); } await say(T.proof[1], { min: 2.6 }); await say(T.proof[2], { min: 2.6 }); await wait(0.8); await say(T.truth, { big: 1, min: 3.6 }); shoot(NEAR, 7); await wait(0.6); await say(T.turn[0]); await say(T.turn[1]); await wait(0.6); await say(S.reply, { who: 'g2y', big: 1, min: 4.2 }); await wait(0.8); await to(st, 'black', 1, 1.6); W.hooks.delete(sway);
  }

  /* ---------- 十一、趁熱 ---------- */
  async function lastScene() {
    ui.clear(); Object.assign(st, { flip: 0, ext: 0.5, exposure: 1.12, vig: 0.55, lamp: 1, pivot: [0.02, 1.876, -0.06], rain: 0 }); st.man.a = 0; nodes.figure.on = false; nodes.lamp.skip = null; nodes.door.on = true; nodes.door.q = quat.euler(0, 62, 0); nodes.key.on = false; nodes.clock.pos = [0.92, 0.92, -1.745]; nodes.clock.q = quat.id(); W.clearPieces(); Object.assign(nodes.bowl, { on: true, s: 1, parent: null, pos: [0.02, 0.0065, -0.06], q: quat.id() }); const ids = [...new Set([...S.added.map((a) => a.id), S.guest])], list = []; for (const id of ids) if (CARDS[id].add !== 'pour') list.push({ id, parts: await food(id) }); W.garnish(list, 8); Object.assign(st.bowlSoup, { on: true, broth: [...st.soup.broth], oil: 0.5 }); st.steam.bowl = 1;
    shoot({ ...SHOTS.bowl, w: 0.30, h: 0.27 }, 0); shoot('bowl', 6, ease.out); await to(st, 'black', 0, 1.8); await wait(1.0); snd.chord([50, 57, 62, 66, 69], 0.34, 0.22, 7); await say(T.last, { big: 1, min: 3.4 }); await wait(0.8);
  }

  /* ---------- 朋友來敲門：從分享的連結進來 ---------- */
  async function friendScene({ text, knock: beat }) {
    S.knock = beat; Object.assign(st.man, { a: 0.7, dist: 0.6 }); shoot('door', 3); await wait(1.0); to(st.man, 'a', 0.95, 1.2); to(st.man, 'dist', 0.1, 1.8); await wait(1.1); await knock(1); await wait(1.0); to(st, 'fog', 0.75, 0.6);
    await say(text, { who: 'f', big: 1, min: 4 }); to(st, 'fog', 0, 2.6); to(st.man, 'dist', 0.95, 2.6); to(st.man, 'a', 0, 2.4); await wait(1.2); for (const l of T.friendAfter) await say(l);
  }

  /* ---------- 從中途接回來：把廚房擺成那一幕開始前的樣子 ---------- */
  async function restore(i) {
    st.lamp = 1; st.man.a = 0; const after = (n) => i > n;
    if (after(1) && i < 9) { const parts = await ui.busy(Promise.all(S.six.map(food))); parts.forEach((p, k) => dish(p, k)); W.later(); }
    if (after(2) && i < 9) { await W.paintSlip(S.note, HAND); Object.assign(nodes.slip, { on: true, parent: nodes.drawer, ...SLIP }); }
    if (after(3)) Object.assign(st.man, { a: 0.95, dist: 0.12 });
    if (after(4)) { W.slices.forEach((s, k) => Object.assign(s, { on: true, ...sliceAt(k, 4) })); nodes.daikon.s = [1 - 0.13 * 5, 1, 1]; }
    if (after(5)) { let c = st.soup.broth; for (const { id, k } of S.added) c = v3.mix(c, lin(CARDS[id].broth), 0.28 + 0.34 * k); st.soup.broth = c; if (i === 6) { st.flame = 1; st.soup.boil = 0.16; st.steam.pot = 0.7; snd.set('flame', 1); snd.set('boil', 0.16); } }
    if (after(6)) { st.rain = 0; st.flame = 0; snd.set('rain', 0, 0.1); snd.set('tone', 0.35); if (i === 8) snd.set('clock', 1); }
    if (after(8)) await W.later();
  }

  // friend：朋友敲門；saved：上次離開的地方；from／to／state：測試用
  async function play({ friend, saved, again, from = 0, to: last = 10, state } = {}) {
    reset(); Object.assign(S, state); shoot('title', 0); shoot({ ...SHOTS.title, h: 1.86, wide: { ...SHOTS.title.wide, w: 1.7, h: 1.2 } }, 26, ease.lin);
    let idle = !!friend; (async () => { while (idle) { await wait(1.8); if (idle) await rap(friend.knock); await wait(3.4); } })();
    const how = await ui.title({ friend: !!friend, again, resume: !!saved }); idle = false; snd.unlock(); snd.set('rain', 1, 2.2); snd.set('tone', 1, 3); snd.note(38, 0.4, 0.2, 6);
    if (saved && how !== 'fresh') { Object.assign(S, saved); from = saved.act; } if (from) await restore(from); else if (friend) await friendScene(friend);
    const acts = [lampScene, tableScene, unsaidScene, knockScene, cutScene, addScene, boilScene, quietScene, doorScene, mirrorScene, lastScene]; for (let i = from; i <= last; i++) { S.act = i; onAct(S); await acts[i](); }
    return S;
  }
  return { play, reset, get state() { return S; }, set state(v) { S = v; }, knock, wait, scenes: { lampScene, tableScene, unsaidScene, knockScene, cutScene, addScene, boilScene, quietScene, doorScene, mirrorScene, lastScene } };
}
