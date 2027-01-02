/* 一整晚的流程。台詞在 story.js、食材在 cards.js；這裡決定什麼時候發生什麼事。
   所有等待都跟著畫面的時間走：切到別的分頁，故事會停在原地等你。 */
import { T } from './story.js';
import { CARDS, external, hidden } from './cards.js';
import { SHOTS, POT, CUT, Node, quat, v3, m4, clamp, mix, lin, ease } from './world.js';
import { cardNote } from './sound.js';
import { createRecap } from './recap.js';

const DEG = Math.PI / 180, DRAWER = 17 * DEG, SOUP = [POT[0], POT[1] + 0.0705, POT[2]];          // SOUP：湯面的中央
const LAY = { wide: [[-0.145, -0.055], [0.035, -0.055], [0.215, -0.055], [-0.145, 0.125], [0.035, 0.125], [0.215, 0.125]], tall: [[-0.105, -0.150], [0.105, -0.150], [-0.105, 0.025], [0.105, 0.025], [-0.105, 0.200], [0.105, 0.200]] };
const TURN = [14, -22, 8, -10, 25, -6], HAND = '"LXGW WenKai TC","Kaiti TC","BiauKai","Noto Serif TC",serif', FIRE = quat.euler(0, 0, -95), LOW = quat.euler(0, 0, -172);     // 爐子的旋鈕：大火、小火

/* 食材在鍋子旁邊的樣子。
   CUTS：先切好、裝在小碟子上，[幾塊, 怎麼擺, 切的時候有沒有刀聲, 點一下放幾塊]
   JARS：整罐拿起來倒。cap 是要先拿掉的蓋子、蜂蜜棒、瓶塞、木匙 [第幾組, 從哪裡, 到哪裡]，aside 是拿掉以後怎麼放 [往旁邊, 高度, 往前, 角度]，wide 是橫的畫面另外怎麼放
         level 是裡面裝到多高（罐子歪了還是平的），neck 是瓶肩 [從哪個高度開始縮, 縮完的高度, 縮之前的半徑, 縮之後的半徑]，bits 是會跟著流出來的顆粒，每幾秒一顆 */
const CUTS = { 2: [8, 'pile', 1], 5: [5, 'pile', 1], 6: [6, 'pile', 1], 7: [12, 'pile', 1, 2], 9: [6, 'pile', 1], 10: [6, 'pile'], 11: [6, 'fan', 1], 12: [6, 'pile', 1], 15: [8, 'pile'], 19: [8, 'pile', 1], 20: [7, 'fan', 1], 21: [4, 'row'] };
const JARS = {
  1: { h: 0.0985, r: 0.037, tilt: 66, cap: [[1, 26178, 30378], [2]], aside: [0.105, -0.0695, 0.012, 0, 20, 0], level: 0.064, neck: [0.0725, 0.0895, 0.0394, 0.0300], solid: 0.9, w: 0.0042, bits: 0.055 },
  3: { h: 0.0735, r: 0.040, tilt: 50, cap: [[2]], aside: [0.115, 0.0095, 0.040, 0, 25, 78], level: 0.0536, neck: [0.0560, 0.0690, 0.0404, 0.0326], solid: 0.35, w: 0.0036, col: [0.90, 0.52, 0.08] },
  14: { h: 0.129, r: 0.0095, tilt: 76, cap: [[2, 0, 1932]], aside: [0.065, -0.118, 0.018, 0, 0, 0], level: 0.075, neck: [0.0720, 0.0990, 0.0278, 0.0090], w: 0.0024, col: [0.62, 0.26, 0.04] },
  18: { h: 0.052, r: 0.042, tilt: 58, cap: [[0, 27822, 32682]], aside: [0.085, 0.0065, 0.020, 0, 60, -52], wide: [0.078, 0.0065, 0.046, 0, -32, -52], solid: 1, w: 0.0056 },
};
const EGGS = [[0, 0, 6480], [0, 6480, 12960], [0, 12960, 19440]], SINK = { 1: 0.4, 4: 1, 8: 1, 22: 0.3 };
/* 碟子外面散落的那幾顆：[第幾組, 從第幾個索引開始]。碟子拿起來的時候，它們留在桌上 */
const LOOSE = { 4: [1, 14640], 8: [1, 43944], 15: [0, 13920], 16: [1, 41184], 17: [0, 83655], 22: [1, 39240] };

const floats = (id) => (CARDS[id].add !== 'pour' || !!JARS[id].bits) && id !== 4 && id !== 15;               // 煮好以後，湯上還看不看得到：蜂蜜、麻油、味噌、粗鹽、黑巧克力都化開了，酒釀還有米粒
// 一樣食材把湯染過去多少。深的染得動淺的，淺的沖不淡深的（豆腐放進巧克力湯，湯還是深的）；鹽沒有顏色
const light = (c) => 0.3 * c[0] + 0.6 * c[1] + 0.1 * c[2], dye = (id, k, soup) => (0.28 + 0.34 * k) * (id === 4 ? 0.1 : light(lin(CARDS[id].broth)) > light(soup) ? 1 - 0.8 * clamp((0.6 - light(soup)) / 0.25) : 1);
const count = (id, k, few) => (id === 13 ? Math.max(1, Math.round(3 * k)) : CUTS[id] ? Math.max(1, Math.round((few ? 3 * (CUTS[id][3] || 1) : CUTS[id][0]) * k)) : 26);      // 放了幾成（k），是幾塊；few：抽屜裡的那一樣只切一點

export function createNight(W, ui, snd, { reduced = false, onAct = () => {} } = {}) {
  const { st, nodes, to } = W; let S = {}, pile = [];                                              // pile：小碟子上切好、還沒下鍋的
  W.pot.ns = 0.25;                                                                                 // 鍋面平滑一點：凹凸太重，光斜斜擦過鍋口會變成一排鋸齒
  const wait = (sec) => new Promise((ok) => { let t = 0; const h = (dt) => { t += dt; if (t >= sec) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); });
  const tall = () => W.G.canvas.clientHeight > W.G.canvas.clientWidth * 1.05;
  const recap = createRecap(W, ui, snd, { reduced, wait });
  // 今晚放了什麼、各放幾成。抽屜裡那一樣（few）只切一點，換算成跟桌上的一樣大小，才比得出誰多
  const tonight = () => { const few = clamp(((S.last ?? 0.55) - 0.25) / 0.3), cut = CUTS[S.guest]; return [...S.added.map(({ id, k }) => ({ id, k })), { id: S.guest, k: cut ? few * 3 * (cut[3] || 1) / cut[0] : few, last: true }]; };
  const shoot = (s, d = 2.4, e) => W.shoot(s, reduced ? Math.min(d, 0.9) : d, e);
  const say = (text, o) => ui.say(text, o);
  // 門外的人開口：玻璃起一點霧、影子靠近一點，鍋子和刀都先退到景深裡
  const HIM = [0.06, 0.62, -1.8];
  const he = async (text, o = {}) => { to(st, 'fog', 0.75, 0.5); if (o.look !== false) W.focusOn(HIM, 3.4); await say(text, { who: 'g', ...o }); to(st, 'fog', 0, 2.6); };
  const drawer = (d, sec) => { const h = nodes.drawer.home; return to(nodes.drawer, 'pos', [h[0] + Math.sin(DRAWER) * d, h[1], h[2] + Math.cos(DRAWER) * d], sec, ease.io); };
  const food = (n) => W.load('f' + n);
  // 鍋裡有哪幾樣、各幾塊（hidden：抽屜裡那一樣下鍋了沒）。舀進碗裡的，每一樣不會比鍋裡多；蛋一碗最多兩顆
  const inPot = (hidden) => { const last = S.last ?? 0.55; return [...S.added.map(({ id, k }) => ({ id, k, n: count(id, k) })), ...(hidden ? [{ id: S.guest, k: last, n: count(S.guest, (last - 0.25) / 0.3, 1) }] : [])]; };
  const bowlful = () => { const m = new Map(); for (const { id, n } of inPot(1)) if (floats(id)) m.set(id, (m.get(id) || 0) + n); return Promise.all([...m].map(async ([id, n]) => ({ id, parts: await food(id), max: id === 13 ? Math.min(2, n) : n }))); };
  // 碟子和散在外面的分開：[拿得起來的, 留在桌上的]
  const apart = (id, parts) => { if (!LOOSE[id]) return [parts, null]; const [g, a] = LOOSE[id]; return [W.split(parts, parts.map((p, i) => [i, 0, i === g ? a : p.g.base])), W.split(parts, [[g, a]])]; };

  // 拿起來、放過去：先直直往上，底部高過盒子和旁邊的碗盤（top），才往旁邊移
  const carry = (o, p, { top = 0.155, sec = 1.15, s = o.s, q = o.q } = {}) => new Promise((ok) => {
    const a = [...o.pos], s0 = o.s, q0 = [...o.q], y = Math.max(top, a[1], p[1]); let t = 0;
    const h = (dt) => { t = Math.min(1, t + dt / sec); const up = ease.io(clamp(t / 0.44)), go = ease.io(clamp((t - 0.31) / 0.50)), dn = ease.io(clamp((t - 0.64) / 0.36)); o.pos = [mix(a[0], p[0], go), mix(mix(a[1], y, up), p[1], dn), mix(a[2], p[2], go)]; o.s = mix(s0, s, go); o.q = quat.slerp(q0, q, go); if (t >= 1) { W.hooks.delete(h); ok(); } }; W.hooks.add(h);
  });

  /* ---------- 湯勺：勺口在 L.p，手握在 L.h，tip 是整支往 WAY 那個方向倒的角度 ---------- */
  const WAY = [-1, 0, 0], L = { p: [0, 0, 0], h: [0, 1, 0], tip: 0 }, GRIP = [0.130, 0.235, 0.064], REST = [[0.86, 0.46, 0.34], [1.02, 0.70, 0.46]];
  const pose = () => { const l = nodes.ladle; if (!l.on) return; const y = v3.norm(v3.sub(L.h, L.p)), f = v3.norm([L.h[0] - L.p[0], 0, L.h[2] - L.p[2]]), x = v3.norm(v3.mul(v3.sub(f, v3.mul(y, v3.dot(f, y))), -1)); l.pos = L.p; l.q = quat.mul(quat.axis([WAY[2], 0, -WAY[0]], L.tip), quat.mul(quat.basis(x, y, v3.cross(x, y)), quat.euler(0, 0, -9.5))); };
  // 把手只斜一點點，勺口就是平的。舀了湯以後都這樣拿，湯才留得住；移動時手和勺口一起走
  const upright = (p) => [p[0] + 0.0403, p[1] + 0.27, p[2] + 0.0200], bring = (p, sec, e) => { to(L, 'h', upright(p), sec, e); return to(L, 'p', p, sec, e); };
  const dip = (x = 0.02, z = 0.02, y = -0.029) => [SOUP[0] + x, SOUP[1] + y, SOUP[2] + z], grip = () => v3.add(SOUP, GRIP);
  async function ladleIn() { nodes.ladle.on = true; Object.assign(L, { p: [...REST[0]], h: [...REST[1]], tip: 0 }); Object.assign(st.spoon, { on: false, fill: 0 }); pose(); to(L, 'h', v3.add(grip(), [0, 0.17, 0]), 0.75); await to(L, 'p', dip(0.03, 0.02, 0.150), 0.75); to(L, 'h', grip(), 0.45); await to(L, 'p', dip(0.03, 0.02), 0.45); snd.scoop(0.6); W.ripple(L.p[0], L.p[2], 0.8); }
  async function ladleOut() { st.soup.push = null; to(L, 'h', v3.add(grip(), [0, 0.19, 0]), 0.45); await to(L, 'p', [L.p[0], SOUP[1] + 0.165, L.p[2]], 0.45); W.ripple(SOUP[0], SOUP[2], 0.5); to(L, 'h', REST[1], 0.65, ease.in); await to(L, 'p', REST[0], 0.65, ease.in); nodes.ladle.on = false; st.spoon.on = false; }

  function reset() {
    S = { v: 3, taps: [], knock: [0, 0.52, 1.04], added: [] }; recap.drop(); W.clearPieces(); W.extras.length = 0; W.hooks.add(pose);
    Object.assign(st, { run: false, sec: 0, skip: 0, lamp: 0, buzz: 0, ext: 0.92, rain: 1, slide: 1, flash: 0, exposure: 1, flip: 0, vig: 0.55, cold: 0, black: 0, fog: 0, side: 0, flame: 0, pivot: [0.02, 1.876, -0.06], amb: 1, dust: 1 }); Object.assign(st.man, { a: 0.62, dist: 0.8, x: 0, y: 0, s: 1, follow: 1 });
    Object.assign(st.soup, { on: true, level: 0.0705, broth: lin('#e2c8a0'), swirl: lin('#e2c8a0'), mix: 0, boil: 0.05, foam: 0, oil: 0.22, dome: 0, over: 0, puff: 1, spin: 0, push: null }); Object.assign(st.steam, { pot: 0.25, bowl: 0, spoon: 0 }); Object.assign(st.bowlSoup, { on: false, fill: 1 }); Object.assign(st.spoon, { on: false, fill: 0 }); Object.assign(W.stream, { on: 0, a: 0, b: 0, from: null, to: null, bowl: 0 });
    for (const n of ['key', 'slip', 'bowl', 'figure', 'ladle', 'plate']) { nodes[n].on = false; nodes[n].parent = null; nodes[n].s = 1; } nodes.door.on = true; W.openDoor(0); nodes.lamp.skip = null; nodes.knob.q = quat.id(); nodes.dial.q = quat.id(); drawer(0, 0); W.slices.forEach((s) => { s.on = false; s.parent = null; });
    Object.assign(nodes.daikon, { pos: [...CUT], s: 1, on: true }); Object.assign(nodes.knife, { pos: [...KNIFE.pos], q: KNIFE.q, on: true }); Object.assign(nodes.lid, { pos: [0.93, 0.001, -0.12], q: quat.id() }); Object.assign(nodes.clock, { pos: [0.92, 0.92, -1.745], q: quat.id() }); W.cam.shake = 0; nodes.bowl.near = 0;
  }

  /* ---------- 一、點燈 ---------- */
  // 門外的人從標題就站在那裡。燈亮，玻璃反光，他就淡一層；燈暗，他又慢慢變深，一次比一次深。只跟著燈變，不會忽然不見
  const LIT = 0.60, DARK = [0.62, 0.80, 0.92];
  async function lampScene() {
    let deep = DARK[0]; const m = st.man, here = m.a > 0.05, shade = (dt) => { const goal = mix(deep, LIT, clamp(st.lamp)); m.a += (goal - m.a) * (1 - Math.exp(-dt / (goal < m.a ? 0.09 : 0.5))); }; if (here) W.hooks.add(shade);
    st.run = true; shoot('lamp', 3.4); await wait(1.5); await say(T.lampIntro);
    for (let i = 0; i < 3; i++) {
      await ui.press(T.lampAsk[i]); S.taps.push(st.t); snd.lampClick(i === 2); W.swing(0.20 - i * 0.05, -0.12);
      if (i < 2) {                                                         // 接觸不良：閃一下又暗掉
        snd.buzz(0.30, 1); st.lamp = 0.9; await wait(0.07); st.lamp = 0.05; await wait(0.06); st.lamp = 0.8; await wait(i ? 0.22 : 0.15); st.lamp = 0; deep = DARK[i + 1]; await wait(0.10);
      } else { snd.buzz(0.5, 0.8); st.lamp = 0.8; await wait(0.06); st.lamp = 0.2; await wait(0.08); st.buzz = 0.6; st.lamp = 1; to(st, 'buzz', 0, 0.9); snd.note(50, 0.42, 0.1, 5); snd.note(57, 0.26, 0.5, 5); }
    }
    let [a, b] = [S.taps[1] - S.taps[0], S.taps[2] - S.taps[1]]; const k = Math.min(1, 1.35 / Math.max(a, b)); S.knock = [0, Math.max(0.30, a * k), Math.max(0.30, a * k) + Math.max(0.30, b * k)];
    st.ext = 0.92; await wait(1.3); W.hooks.delete(shade);
  }

  /* ---------- 二、桌上的六樣 ---------- */
  const near = (id) => +(id === 1);                                          // 酒釀罐子的布蓋很陡，放在桌上也要用近照的影子；其他的拿起來看的時候才用，在移動的半路上換，看不出來
  const place = (i) => { const [x, z] = LAY[tall() ? 'tall' : 'wide'][i]; return [x, 0.0065, z]; };
  const dish = (parts, i, from = [0, 0, 0]) => { const o = { pos: v3.add(place(i), from), q: quat.euler(0, TURN[i], 0) }, [main, loose] = apart(S.six[i], parts), n = new Node({ ...o, parts: main, card: S.six[i], occ: [0, 0.025, 0, 0.046], home: i, near: near(S.six[i]) }); W.extras.push(n); if (loose) W.extras.push(n.crumbs = new Node({ ...o, pos: [...o.pos], parts: loose, stay: 1 })); return n; };
  const dishes = () => W.extras.filter((e) => e.home != null), tableShot = () => (tall() ? 'tableP' : 'table');
  const askTable = (q, next) => { const d = dishes(); return ui.shelf(q, [...new Set(d.map((o) => o.card))].map((v) => ({ v, label: CARDS[v].food })), next, (x, y) => W.hit(x, y, d)).then((r) => (typeof r === 'number' ? d.filter((o) => o.card === r).at(-1) : r)); };   // 點到哪一個就是哪一個；按下面的字，有兩個一樣的就拿前面那個
  async function tableScene() {
    shoot(tableShot(), 3.2); await wait(1.4); await say(T.birthIntro[0]); S.birth = await ui.birth(); const { y, m, d } = S.birth; S.six = external(y, m, d); S.hid = hidden(y, m, d);
    const parts = await ui.busy(Promise.all(S.six.map(food))); S.hid.forEach(food); W.later();
    for (let i = 0; i < 6; i++) { const p = place(i), n = dish(parts[i], i, [0, 0.075, 0.98 - p[2]]); if (n.crumbs) to(n.crumbs, 'pos', p, 0.95, ease.slow); to(n, 'pos', p, 0.95, ease.slow); wait(0.72).then(() => { snd.plop(0.004); }); snd.note(cardNote(S.six[i]) - 12, 0.42, 0.34, 3.2); await wait(0.50); }
    await wait(0.5); await say(T.shelf); const cnt = {}; S.six.forEach((n) => { cnt[n] = (cnt[n] || 0) + 1; }); for (const n in cnt) if (cnt[n] > 1) await say(T.repeat[Math.min(4, cnt[n])](CARDS[n].food));
    for (;;) {
      const o = await askTable(T.shelfAsk, T.shelfNext); if (o === 'next') break;
      const h = [...o.pos], q = [...o.q]; await lookAt(o, [0, 0.155, 0.02], () => ui.card(CARDS[o.card], T.shelfPut)); shoot(tableShot(), 1.25); wait(0.5).then(() => { o.near = near(o.card); }); await carry(o, h, { q, sec: 1.0 }); snd.clink(0.5);
    }
    ui.clear();
  }
  // 拿起來看：食材離開桌面慢慢轉，鏡頭湊近，其他的都糊掉
  const LOOK = (p) => ({ at: [p[0], p[1] + 0.036, p[2]], dir: [0.05, 0.52, 1], w: 0.215, h: 0.175, fov: 32, ap: 0.72, focus: [p[0], p[1] + 0.05, p[2] + 0.02] });
  // 傾的方向固定朝著你，只繞自己的軸轉；順序反過來的話，傾的方向會跟著跑，像快停的陀螺一樣邊轉邊晃
  const held = (a) => quat.mul(quat.axis([1, 0, 0], 7), quat.axis([0, 1, 0], a));
  async function lookAt(o, p, body) {
    wait(0.45).then(() => { o.near = 2; }); snd.note(cardNote(o.card) - 12, 0.34); let a = TURN[o.home ?? 0]; const spin = (dt) => { a += dt * (reduced ? 0 : 20); o.q = held(a); };
    wait(0.25).then(() => shoot(LOOK(p), 1.25)); await carry(o, p, { s: 1, q: held(a), top: p[1], sec: 1.35 }); W.hooks.add(spin); await body(); W.hooks.delete(spin);
  }

  /* ---------- 三、點火，和沒說出口的那一句 ---------- */
  const SLIP = { pos: [-0.052, 0.0125, -0.058], q: quat.euler(0, 9, 0) };
  async function stoveScene() {
    ui.clear(); shoot('stove', 2.4); await wait(2.0); let a = 0, next = 0, lit = false;
    const turn = (dt) => { if (lit) a = Math.min(1, a + dt * 3); else if (ui.holding) { a = Math.min(1, a + dt / 1.25); next -= dt; if (a > 0.32 && next < 0) { next = 0.15; snd.spark(); ui.haptic(5); st.flame = 0.34; } } else { a = Math.max(0, a - dt * 2.6); next = 0; } if (!lit) { st.flame = Math.max(0, st.flame - dt * 4.5); if (a >= 1) { lit = true; snd.ignite(); ui.haptic([14, 30, 10]); to(st, 'flame', 1.35, 0.16, ease.out).then(() => to(st, 'flame', 1, 0.8)); snd.set('flame', 1, 0.5); } } nodes.dial.q = quat.slerp(quat.id(), FIRE, a); };
    W.hooks.add(turn); await ui.hold(T.stoveAsk, { done: () => lit, auto: true, sec: 1.6 }); await wait(1.2); W.hooks.delete(turn);
  }
  async function unsaidScene() {
    await stoveScene(); shoot('chest', 2.4); await wait(1.5); snd.drawer(0.5, 0.8); drawer(0.105, 0.9); await say(T.unsaidAsk[0]);
    // 固定三句（voice）：隱藏牌的都放；不夠三句，從桌上那六樣補，放得最多的先。抽屜裡的食材（guest）一定是隱藏牌，先挑桌上沒有的，每一張都已經在桌上，才會重複
    const off = S.hid.filter((n) => !S.six.includes(n)), many = (n) => S.six.filter((x) => x === n).length, three = [...new Set([...S.hid, ...[...S.six].sort((x, y) => many(y) - many(x))])].slice(0, 3);
    const r = await ui.unsaid(T.unsaidAsk[1], three.map((n) => ({ v: n, label: CARDS[n].unsaid })));
    if (r.text) Object.assign(S, { own: true, line: r.text, voice: null, guest: off[0] ?? S.hid[0] }); else Object.assign(S, { line: CARDS[r].unsaid, voice: r, guest: off.includes(r) ? r : off[0] ?? (S.hid.includes(r) ? r : S.hid[0]) });
    await ui.busy(W.paintSlip(S.line, HAND)); const s = nodes.slip, V = SHOTS.drawer, ny = tall() ? 0.30 : 0.24; let D = tall() ? 0.46 : 0.36; while (W.place(0, ny, D, V)[1] > 0.45) D += 0.01;   // 手機越長，鏡頭越高；紙條要留在燈光照得到的高度
    const eye = W.place(0, ny, D, V); s.on = true; s.parent = null; s.pos = W.place(0.2, -2.1, tall() ? D : D * 0.6); s.q = W.facing(-22); shoot('drawer', 1.5); snd.paper(1); W.focusOn(eye, 5); to(s, 'q', W.facing(-3, V), 1.5); await to(s, 'pos', eye, 1.5, ease.out);
    say(T.drawerLock[0], { stay: true }); await wait(reduced ? 2.6 : 2.3); snd.paper(0.7); W.focusOn(V.focus, 3); to(s, 'q', quat.euler(4, 25, 2), 1.3); await to(s, 'pos', [-0.372, 0.150, -0.010], 1.3); await wait(0.15); snd.paper(0.5);
    s.parent = nodes.drawer; const c = Math.cos(DRAWER), n = Math.sin(DRAWER), dx = -0.372 - nodes.drawer.pos[0], dz = -0.010 - nodes.drawer.pos[2], top = [c * dx - n * dz, 0.150 - 0.0155, n * dx + c * dz]; s.pos = top; s.q = quat.euler(4, 8, 2); await to(s, 'pos', [SLIP.pos[0], top[1], SLIP.pos[2]], 0.35); to(s, 'q', SLIP.q, 0.45); await to(s, 'pos', SLIP.pos, 0.45, ease.in); await wait(0.6);
    snd.drawer(0.55, 1); await drawer(0, 0.6); await wait(0.55); snd.lock(1); await wait(0.25); await say(T.drawerLock[1]);
  }

  /* ---------- 四、敲門 ---------- */
  const rap = (times) => { for (const t of times) wait(t + 0.02).then(() => { nodes.door.q = quat.euler(0, 0.16, 0); to(nodes.door, 'q', quat.id(), 0.16, ease.out); W.swing(0.018, 0.028); }); return wait(times[2] + 0.25); };
  const knock = (v = 1) => { snd.knock(S.knock, v); return rap(S.knock); };
  async function knockScene() {
    ui.clear(); shoot(tableShot(), 2.6); if (st.man.a < 0.05) st.man.dist = 0.95; to(st.man, 'a', 0.95, 2.2); to(st.man, 'dist', 0.12, 2.4); await wait(2.3); await knock(1); await wait(0.9); shoot('door', 2.6);   // 他先走近，才敲門
    await wait(1.5); await say(S.friend ? T.knockAgain : T.knock[0]); await say(T.knock[1]); await say(T.knock[2]); await wait(0.5); shoot('close', 9); for (const l of T.greet) await he(l); await wait(0.3);
  }

  /* ---------- 五、切菜：切一刀，他說一句 ---------- */
  // 切下來的薄片：右下角那條邊留在砧板上，往右倒 a 度；x 是那條邊離刀口多遠。後面的靠在前面的身上，第一片平躺
  const THICK = [0.0081, 0.0089, 0.0097], LEAN = 42, KNIFE = { pos: [-0.435, 0.028, 0.325], q: quat.euler(90, 192, 0) }, along = (d, y) => [CUT[0] + d * 0.9962, y, CUT[2] - d * 0.0872];
  const lean = (k, { x, a }) => { const h = THICK[k % 3], c = Math.cos(a * DEG), n = Math.sin(a * DEG); return { pos: along(x + 0.0312 * n - h * c, 0.0268 + 0.0312 * c + h * n), q: quat.euler(0, 5, -a) }; };
  const stack = (n) => { const x = []; for (let k = n; k >= 0; k--) x[k] = k === n ? 0.0225 : x[k + 1] + (k ? 2 * THICK[k % 3] / 0.743 : 0.0158); return x; };
  async function cutScene() {
    ui.clear(); const kn = nodes.knife, dk = nodes.daikon, q0 = quat.euler(0, 95, 0), tilt = quat.mul(q0, quat.euler(0, 0, 9)), up = [CUT[0] + 0.0109, 0.142, CUT[2] + 0.10], dn = [CUT[0] + 0.0104, 0.0745, CUT[2] + 0.094], P = [], lay = () => P.forEach((o, k) => Object.assign(W.slices[k], lean(k, o))); W.hooks.add(lay);
    shoot('cut', 2.8); await carry(kn, up, { q: tilt, top: 0.175, sec: 1.8 }); await wait(0.5);
    const lines = [...T.cutLead, ...(S.voice ? CARDS[S.voice].say : T.cutOwn)];
    for (let i = 0; i < 5; i++) {
      // 蘿蔔往前推一片的厚度，前面切好的一起被推開；刀落在中間，切下來的那片才倒下
      const h = 2 * THICK[i % 3] + 0.0036, at = stack(i); P.forEach((o, k) => to(o, 'x', at[k], 0.36)); to(dk, 'pos', along(h, CUT[1]), 0.40); await wait(i ? 0.30 : 0.1);
      await ui.press(T.cutAsk); W.focusOn(SHOTS.cut.focus, 9); snd.chop(1); to(kn, 'q', q0, 0.07); await to(kn, 'pos', dn, 0.075, ease.in); W.cam.shake = 0.6; to(W.cam, 'shake', 0, 0.2);
      dk.s = [1 - 0.13 * (i + 1), 1, 1]; await to(dk, 'pos', [...CUT], 0); const o = P[i] = { x: h, a: 0 }; W.slices[i].on = true; lay(); to(o, 'a', i ? LEAN : 90, 0.32, ease.in); to(o, 'x', at[i], 0.30);
      await wait(0.12); to(kn, 'q', tilt, 0.34); await to(kn, 'pos', up, 0.34, ease.out); if (i === 4) { shoot('cutLook', 2.2); await wait(0.9); } await he(lines[i]); if (i < 4) { W.focusOn(SHOTS.cut.focus, 7); await wait(0.25); }
    }
    await wait(0.4); await he(T.cutBreak[0]); await wait(1.1); await he(T.cutBreak[1]); await say(T.cutAfter); W.hooks.delete(lay); carry(kn, v3.add(KNIFE.pos, [0, 0.09, 0]), { q: KNIFE.q, top: 0.175, sec: 1.2 }).then(() => to(kn, 'pos', [...KNIFE.pos], 0.45));
  }

  /* ---------- 六、放進鍋裡 ---------- */
  // 鍋子旁邊放東西的位置；罐子一律從左邊拿起來倒，才看得到倒進去的樣子
  const beside = (id) => (tall() ? [0.540, 0.001, 0.252] : JARS[id] ? [0.400, 0.001, 0.172] : [0.385, 0.001, 0.160]), MOUTH = [0.510, 0.300, 0.030], POUR = v3.norm([1, 0, -0.25]);
  const splitJar = (parts, J) => { const body = []; parts.forEach((p, i) => { let at = 0; for (const [, a = 0, b = p.g.base] of J.cap.filter((c) => c[0] === i)) { if (a > at) body.push([i, at, a]); at = b; } if (at < p.g.base) body.push([i, at, p.g.base]); }); const jar = W.split(parts, body); if (J.level) jar.find((p) => p.g.kind !== 'glass').top = J.level; return [jar, W.split(parts, J.cap)]; };

  // 按住倒：罐子拿起來、歪過去；放手就放回旁邊。倒多久，就倒多少
  async function pour(o, id, b, all) {
    const J = JARS[id], [jar, cap] = splitJar(o.parts, J), c = new Node({ parts: cap, pos: [...o.pos], q: [...o.q], s: o.s, near: o.near }), [ax, ay, az, ...ar] = (!tall() && J.wide) || J.aside; W.extras.push(c); o.parts = jar; o.neck = J.neck; await carry(c, [b[0] + ax, ay * o.s + 0.001, b[2] + az], { top: 0.115, sec: 0.85, q: quat.euler(...ar) }); snd.clink(0.35);
    let k = 0, amt = 0, drip = 0, bit = 0; const p0 = [...o.pos], q0 = [...o.q], axis = v3.cross([0, 1, 0], POUR), Y = Math.atan2(-POUR[2], POUR[0]) / DEG;
    const run = (dt) => {
      const go = ui.holding && amt < 1; k = clamp(k + (go ? dt / 0.75 : -dt / 0.8)); const e = ease.io(clamp((k - 0.42) / 0.58)), q = quat.mul(quat.axis(axis, J.tilt * e), quat.euler(0, Y, 0)), lip = quat.rot(q, [J.r * o.s, J.h * o.s, 0]), up = ease.io(clamp(k / 0.52)), mv = ease.io(clamp((k - 0.26) / 0.74)), P1 = v3.sub(MOUTH, lip);
      o.q = quat.slerp(q0, q, clamp(k * 3)); o.pos = [mix(p0[0], P1[0], mv), mix(p0[1], P1[1], up), mix(p0[2], P1[2], mv)]; const u = quat.rot([-o.q[0], -o.q[1], -o.q[2], o.q[3]], [0, 1, 0]); o.tip = [clamp(-u[0] / u[1], -1.6, 1.6), clamp(-u[2] / u[1], -1.6, 1.6), 1 - 0.45 * amt, J.h - 0.002];
      const flow = go && k > 0.93; if (flow) { amt = Math.min(1, amt + dt / 3.2); if (!W.stream.on) Object.assign(W.stream, { on: 1, a: 0, b: 0, solid: J.solid || 0, w: J.w, col: J.col || lin(CARDS[id].broth), from: v3.add(o.pos, quat.rot(o.q, [J.r * o.s, J.h * o.s, 0])), to: [MOUTH[0] + 0.014, SOUP[1] - 0.001, MOUTH[2] - 0.003] }); if ((drip += dt) > 0.6) { drip = 0; ui.haptic(4); } if (J.bits && (bit += dt) > J.bits) { bit = 0; const { from: f, to: t } = W.stream, r = () => (Math.random() - 0.5) * 0.014; W.drop(id, all, { from: [f[0] + r() * 0.3, f[1], f[2] + r() * 0.4], at: [t[0] + r(), 0, t[2] + r()], peak: 0, sink: SINK[id] }); } } else W.stream.on = 0; snd.set('pour', flow ? 0.55 : 0, 0.12);
      if (k <= 0 && !ui.holding && amt > 0) { W.hooks.delete(run); snd.clink(0.6); }
    };
    W.hooks.add(run); await ui.hold(T.addHow.pour, { done: () => amt > 0.01, sec: 1.5 }); await wait(0.5); return amt;
  }
  // 一塊一塊放：點鍋子的哪裡，就丟到哪裡
  async function toss(id, parts, b, few) {
    const melt = id === 15 ? 0.05 : 0, spot = (x, y) => { const g = x != null && W.ground(x, y, SOUP[1]); return g && Math.hypot(g[0] - SOUP[0], g[2] - SOUP[2]) < 0.15 ? g : null; }; let used = 0;
    if (id === 13) {                                                       // 蛋：拿一顆起來，敲開
      const eggs = W.extras.filter((e) => e.egg), n = few ? 2 : 3;
      await ui.taps(T.addHow.piece(CARDS[id].one), (x, y) => { const e = eggs[used++], g = spot(x, y) || [SOUP[0] + (used - 2) * 0.05, 0, SOUP[2] + (used % 2 ? 0.03 : -0.03)], over = [g[0], 0.215, g[2]]; carry(e, v3.sub(over, v3.mul(quat.rot(e.q, e.egg), e.s)), { top: 0.215, sec: 0.62 }).then(() => { snd.crack(); ui.haptic(12); e.on = false; W.drop(13, parts, { from: over, at: g, q: quat.euler(0, used * 80, 0), peak: 0.216 }); }); }, { end: T.addEnough, done: () => used >= n }); await wait(0.9); return used / 3;
    }
    const n = pile.length, per = CUTS[id][3] || 1, off = () => (Math.random() - 0.5) * 0.05; await ui.taps(T.addHow.piece(CARDS[id].one), (x, y) => { const g = spot(x, y); for (let i = 0; i < per && used < n; i++) { const p = pile[used++], go = () => W.launch(p, g && i ? [g[0] + off(), 0, g[2] + off()] : g, { melt }); if (i) wait(0.08 * i).then(go); else go(); } snd.pick(); }, { end: T.addEnough, done: () => used >= n }); await wait(0.6); return used / n;
  }
  // 撒：手指在鍋子上來回抹，抹到哪裡、撒到哪裡
  async function sprinkle(id, parts) {
    let amt = 0, next = 0, a = 0, last = null; const each = (dt) => {
      if (!ui.holding || amt >= 1) { last = null; snd.set('pour', 0, 0.12); return; } a += dt * 5; let g = ui.hand && W.ground(ui.hand[0], ui.hand[1], SOUP[1]); if (!g) g = [SOUP[0] + Math.cos(a) * 0.05, SOUP[1], SOUP[2] + Math.sin(a * 0.7) * 0.05]; const d = Math.hypot(g[0] - SOUP[0], g[2] - SOUP[2]); if (d > 0.09) g = [SOUP[0] + (g[0] - SOUP[0]) * 0.09 / d, g[1], SOUP[2] + (g[2] - SOUP[2]) * 0.09 / d];
      const v = last ? Math.min(0.5, Math.hypot(g[0] - last[0], g[2] - last[2]) / Math.max(dt, 0.001)) : 0; last = g; amt = Math.min(1, amt + dt * (0.10 + v * 0.85)); snd.set('pour', 0.10 + v * 0.7, 0.08); next -= dt * (0.35 + v * 3.2); while (next < 0) { next += 0.034; W.drop(id, parts, { at: [g[0] + (Math.random() - 0.5) * 0.030, 0, g[2] + (Math.random() - 0.5) * 0.030], sink: SINK[id] ?? 0, melt: id === 4 ? 1.6 : 0, h: 0.20 }); }
    };
    await ui.hold(T.addHow.grain, { done: () => amt >= 1, auto: true, end: T.addEnough, sec: 1.8, step: each }); snd.set('pour', 0, 0.12); await wait(0.7); return clamp(amt, 0.05);
  }

  // 拿到自己這邊來（準備切）：一路離開畫面，等鏡頭也到了鍋子那邊才收掉，不會當著人的面忽然不見
  const fetch = (o, b) => carry(o, [mix(o.pos[0], b[0], 0.55), 0.10, 0.72], { sec: 1.15 }).then(() => wait(1.1)).then(() => { o.on = false; });
  // 把一樣食材拿到鍋子旁邊，加進去。o：桌上（或抽屜裡）的那一樣；few：只加一點
  async function addFood(o, few) {
    const id = o.card, c = CARDS[id], b = beside(id), parts = await ui.busy(food(id)), cut = CUTS[id], same = few ? [] : dishes().filter((e) => e !== o && e.card === id); for (const e of [o, ...same]) e.home = null; same.forEach((e, i) => wait(0.25 + 0.25 * i).then(() => fetch(e, b)));
    snd.note(cardNote(id) - 12, 0.30); wait(few ? 0.05 : 0.30).then(() => shoot('potUp', 1.8)); let k;
    if (cut) {                                                             // 先拿到手邊切，切好的從畫面下面推過來
      await ui.busy(W.later()); const [n, how, knife, per = 1] = cut, pl = nodes.plate, a = [b[0], b[1], b[2] + 0.34]; fetch(o, b); if (knife) wait(0.55).then(() => snd.mince(7)); await wait(1.15); pl.on = true; pl.pos = a; pile = W.heap(id, parts, few ? 3 * per : n, [0, 0.0075, 0], how); const rel = pile.map((p) => p.p), stick = () => pile.forEach((p, i) => { if (p.fix) p.p = v3.add(pl.pos, rel[i]); }); stick(); W.hooks.add(stick); await to(pl, 'pos', b, 0.7, ease.out); snd.clink(0.6); stick(); W.hooks.delete(stick); k = await toss(id, parts, b, few);
    } else {
      await carry(o, b, { sec: 1.7, q: quat.euler(0, 0, 0), top: 0.185 }); snd.clink(0.8);
      if (JARS[id]) k = await pour(o, id, b, parts); else if (id === 13) { o.on = false; for (const e of EGGS) { const p = W.split(o.parts, [e]), n = new Node({ parts: p, pos: [...o.pos], q: [...o.q], s: o.s, egg: [[-0.027, 0.021, 0.009], [0.023, 0.020, 0.023], [0.004, 0.021, -0.031]][EGGS.indexOf(e)] }); W.extras.push(n); } k = await toss(id, parts, b, few); } else k = await sprinkle(id, parts);
    }
    return k;
  }
  // 加完了，開始攪的時候，把旁邊的碟子、罐子和沒放完的往自己這邊收，離開畫面才拿掉
  async function putAway() {
    await wait(0.55); const back = [0, 0, 0.36], left = W.extras.filter((e) => e.home == null && !e.stay && e.on), bits = pile.filter((p) => p.fix), go = (o, k) => to(o, k, v3.add(o[k], back), 0.8, ease.in);
    await Promise.all([go(nodes.plate, 'pos'), ...left.map((e) => go(e, 'pos')), ...bits.map((p) => go(p, 'p'))]);
    nodes.plate.on = false; pile = []; W.groups.forEach((g) => { g.list = g.list.filter((p) => !p.fix); }); W.extras.splice(0, W.extras.length, ...W.extras.filter((e) => e.home != null || e.stay));
  }
  // 湯的顏色只跟著攪拌走：下鍋的時候不變；攪起來，先拉出一絲一絲的新顏色，再慢慢化進整鍋。從頭到尾只往新的顏色走，不倒退
  const tint = (id, k) => { const s = st.soup; s.wind = 0; return { a: [...s.broth], b: lin(CARDS[id].broth), k: dye(id, k, s.broth), oil: [s.oil, id === 14 || id === 19 ? 0.8 : s.oil] }; };
  const blend = (m, run) => { const s = st.soup, all = 1 - (1 - run) ** 2, base = ease.io(clamp((run - 0.3) / 0.7)); s.swirl = m.b; s.broth = v3.mix(m.a, m.b, m.k * base); s.mix = m.k * (all - base) / (1 - m.k * base); s.oil = mix(m.oil[0], m.oil[1], all); };

  /* 攪拌：湯勺跟著手指走，畫圈，湯就跟著轉。mixed：攪勻以後的顏色（tint） */
  async function stir(mixed, turns = 2.2) {
    const s = st.soup, R = 0.050, w0 = 6.283 * 0.045 * turns; let run = 0, a = 0.5, drip = 0, buzz = 0; await ladleIn();
    const each = (dt) => {
      const x0 = L.p[0] - SOUP[0], z0 = L.p[2] - SOUP[2]; let x = x0, z = z0;
      if (ui.holding) { const g = ui.hand && W.ground(ui.hand[0], ui.hand[1], SOUP[1]); if (g) { x = g[0] - SOUP[0]; z = g[2] - SOUP[2]; const r = Math.hypot(x, z); if (r > R) { x *= R / r; z *= R / r; } } else { a += dt * 6.4; x = Math.cos(a) * R; z = Math.sin(a) * R; } }
      const f = Math.min(1 - Math.exp(-dt * 11), 0.42 * dt / Math.max(1e-5, Math.hypot(x - x0, z - z0))); x = mix(x0, x, f); z = mix(z0, z, f); const d = Math.hypot(x - x0, z - z0), v = d / Math.max(dt, 0.001), r2 = x * x + z * z, om = clamp((x0 * z - z0 * x) / Math.max(r2, 0.0006) / Math.max(dt, 0.001), -6.5, 6.5);
      s.spin += (om * clamp(r2 / 0.0009) - s.spin) * (1 - Math.exp(-dt * (v > 0.02 ? 1.7 : 0.4))); L.p = [SOUP[0] + x, SOUP[1] - 0.029, SOUP[2] + z]; s.push = L.p; run = Math.min(1, run + d / w0); blend(mixed, run); snd.set('stir', clamp(v / 0.30), 0.12);
      if ((drip += d) > 0.030) { drip = 0; W.ripple(L.p[0], L.p[2], 0.55); } if ((buzz += d) > w0 / turns) { buzz = 0; ui.haptic(6); snd.clink(0.16); }
    };
    await ui.hold(T.stirAsk, { circle: { c: SOUP, r: 0.070 }, fill: () => run, done: () => run >= 1, auto: true, sec: 2.7, step: each }); snd.set('stir', 0, 0.4); blend(mixed, 1); to(s, 'spin', 0, 4.5, ease.out); await ladleOut();
  }
  async function addScene() {
    ui.clear(); shoot('pot', 2.8); snd.set('boil', 0.16, 3); to(st.soup, 'boil', 0.16, 3); to(st.steam, 'pot', 0.7, 3); await wait(1.3); await say(T.addIntro);
    while (S.added.length < 3 && dishes().length) {
      ui.clear(); shoot(tableShot(), 1.9); await wait(1.1); const o = await askTable(S.added.length ? T.addMore : T.addAsk, S.added.length ? T.addDone : null); if (o === 'next') break;
      const r = o.card, k = await addFood(o), much = k > 0.62; S.added.push({ id: r, k }); const mixed = tint(r, k); shoot('stir', 1.7); putAway(); to(st.man, 'dist', 0.12, 2);
      // 你在攪，他在外面聞到了：先說聽到、聞到的，再說一句提點；短的就一起說。第二樣，他多問一句抽屜的事；第三樣，他把鍋子裡的都說出來
      const n = S.added.length, [hear, hint] = CARDS[r][much ? 'much' : 'just'], how = { look: false, flow: 1 }, first = n > 2 ? T.addAll(...S.added.map((a) => CARDS[a.id].food)) : hear, talk = async () => { await wait(1.6); if (n < 3 && (hear + hint).length <= 24) return he(hear + hint, how); await he(first, how); await he(hint, how); };
      await Promise.all([stir(mixed), talk()]); if (n === 2) { await wait(0.2); await he(T.addDrawer); } await say(T.addNotes[n - 1]);
    }
  }

  /* ---------- 七、小火慢慢煮，試味道 ---------- */
  // 一個多小時：火轉小，抬頭一看，已經三點半了。時間在看不到鐘的時候先跳過去，指針一直照平常走，不快轉給人看
  const SIMMER = 75;
  async function simmer() {
    ui.clear(); shoot('potUp', 1.6); await wait(1.0); shoot('stove', 1.7); await wait(1.3); snd.ratchet(0.4); to(nodes.dial, 'q', LOW, 0.9); to(st, 'flame', 0.34, 1.0); snd.set('flame', 0.35, 0.8); to(st.soup, 'boil', 0.09, 2); snd.set('boil', 0.08, 2); await wait(0.5); await say(T.simmer[0]); st.skip = SIMMER;
    shoot('clock', 2.2); await wait(0.8); to(st, 'exposure', 2.4, 1.4); await wait(1.6); await say(T.simmer[1]);          // 鍋子離開畫面以後，牆上才慢慢看得清楚
    to(st, 'exposure', 1, 1.4); shoot('door', 2.2); await wait(1.7); await say(T.simmer[2]); await wait(0.3);
  }
  async function tasteScene() {
    await simmer(); ui.clear(); shoot('potUp', 1.8); await wait(0.9); await ladleIn(); Object.assign(st.spoon, { on: true, fill: 1 }); await wait(0.25); snd.scoop(1); await to(L, 'h', upright(L.p), 0.40);
    await bring([SOUP[0] - 0.01, 0.285, SOUP[2] + 0.02], 0.8); to(st.steam, 'spoon', 1.15, 0.5); shoot('taste', 1.5); await bring([0.500, 0.300, 0.150], 1.2);
    to(st.steam, 'spoon', 0.45, 1.4); let t = 0; const hover = (dt) => { L.p = [0.500, 0.300 + Math.sin((t += dt) * 1.7) * 0.0012, 0.150]; }; W.hooks.add(hover); await wait(1.0); W.hooks.delete(hover);   // 在嘴邊停一下，等它不那麼燙
    to(st.steam, 'spoon', 0.1, 0.6); await bring([0.520, 0.235, 0.440], 0.95, ease.in); snd.sip(); ui.haptic(10); await wait(0.75); nodes.ladle.on = false; st.spoon.on = false; st.steam.spoon = 0;
    const sips = S.added.map((x) => CARDS[x.id].sip), kind = sips.map((s) => s.split('的')), n = sips.length; shoot('pot', 2.4); await say(n > 1 && kind.every((k) => k[1] === kind[0][1]) ? T.tasteSame[n - 2](...kind.map((k) => k[0]), kind[0][1]) : T.taste[n - 1](...sips)); await say(T.tasteLack); await wait(0.5); await he(T.tasteHim); await say(T.tasteAfter);
  }

  /* ---------- 八、湯滾出來 ---------- */
  async function boilScene() {
    ui.clear(); const lid = nodes.lid, seat = [POT[0] + 0.002, POT[1] + 0.1085, POT[2]]; shoot('pot', 1.4); await to(lid, 'pos', [0.86, 0.36, -0.06], 0.45); await to(lid, 'pos', [0.60, 0.34, 0.01], 0.45); await to(lid, 'pos', seat, 0.5, ease.in); snd.chop(0.5); snd.set('lid', 0.05, 0.1); await wait(0.3); to(nodes.dial, 'q', FIRE, 0.7); to(st, 'flame', 1.25, 0.9); snd.set('flame', 1, 0.6); await say(T.lidOn);
    let heat = 0.2, press = 0, t = 0; const s = st.soup, was = [s.boil, s.foam, st.steam.pot], sim = (dt) => {
      t += dt; const h = ui.holding, goal = h ? 1 : 0.72; heat += (goal - heat) * (1 - Math.exp(-dt * (h ? 1.5 : 0.8))); if (h) press += dt; const on = ease.io(Math.min(1, t / 1.6)); s.boil = mix(was[0], heat, on); s.foam = mix(was[1], heat, on); s.dome = 0.012 * heat * on; s.over = clamp(s.over + (h ? 0.115 : 0.05) * dt * (heat > 0.6 ? 1 : 0.4), 0, h ? 1 : Math.max(s.over, 0.55)); s.puff = 0.9 + 0.35 * heat + (h ? 0.12 * Math.sin(t * 19) : 0); st.steam.pot = mix(was[2], 0.7 + heat * 1.3, on);   // 從小火慢慢滾起來，不要忽然變濃
      const j = h ? 1 : 0.6, a = heat * heat * j; lid.pos = [seat[0] + Math.sin(t * 47) * 0.0010 * a, seat[1] + 0.0010 + Math.abs(Math.sin(t * 23) * Math.sin(t * 31)) * 0.0085 * a, seat[2]]; lid.q = quat.euler(Math.sin(t * 29) * 2.1 * a, 0, Math.cos(t * 35) * 2.3 * a); W.cam.shake = a * (h ? 1.0 : 0.35); snd.level.lid = a * (h ? 1 : 0.55); if (Math.random() < dt * s.over * 2.2) snd.sizzle(0.6, s.over);
    }; W.hooks.add(sim); snd.set('boil', 0.75, 2.2); to(st.man, 'dist', 0, 3); to(st.man, 's', 1.05, 5); await wait(1.4); await say(T.boil, { stay: true });
    // 越用力壓，滾得越兇；他說出那句話之後，只剩下放手
    const ctl = ui.keep(T.boilAsk); await ctl.until(() => press > 0.35); snd.set('boil', 1, 0.5); shoot('potNear', 5); ctl.label(T.boilHard); await ctl.until(() => press > 1.7); to(st, 'fog', 0.9, 0.5); W.focusOn(HIM, 1.6); await say(T.boilSay, { who: 'g', quick: 1 }); await ctl.until(() => press > 3.4); await say(S.line, { who: 'g', big: 1, stay: true, quick: 1 }); await wait(0.5); ctl.label(T.boilLet); await ctl.released(); W.hooks.delete(sim); ctl.end();
    // 一放手，什麼聲音都沒有了。鍋蓋先往上彈，離開鍋口才往旁邊
    const a0 = [...lid.pos], q0 = lid.q, tip = quat.euler(0, 40, -8); let f = 0; const pop = (dt) => { f = Math.min(1, f + dt / 0.75); const go = ease.io(clamp((f - 0.08) / 0.92)); lid.pos = [mix(a0[0], 0.72, go), mix(a0[1], 0.34, ease.out(f)), mix(a0[2], -0.02, go)]; lid.q = quat.slerp(q0, tip, go); if (f < 1) return; W.hooks.delete(pop); to(lid, 'q', quat.id(), 0.9); to(lid, 'pos', [0.93, 0.20, -0.12], 0.5).then(() => to(lid, 'pos', [0.93, 0.001, -0.12], 0.4)); }; W.hooks.add(pop);
    snd.hush(0.06); snd.stopRain(0.10); st.rain = 0; W.cam.shake = 0; to(st, 'fog', 0, 3); to(s, 'boil', 0.03, 0.9); to(s, 'foam', 0, 1.6); to(s, 'dome', 0, 0.7); to(s, 'puff', 0, 2.6).then(() => { s.over = 0; }); W.focusOn(SHOTS.pot.focus, 2); to(st.man, 's', 1, 3); st.steam.pot = 2; to(st.steam, 'pot', 0.35, 5); to(st, 'flame', 0.30, 0.4); to(nodes.dial, 'q', LOW, 0.4); await wait(2.6); ui.clear(); for (const l of T.boilAfter) await say(l); await wait(0.6);
  }

  /* ---------- 九、雨停了，抽屜自己開了 ---------- */
  async function quietScene() {
    ui.clear(); snd.set('tone', 0.35, 4); snd.set('clock', 1, 1.5); shoot('clock', 2.6); await wait(0.9); to(st, 'exposure', 2.6, 1.5); await wait(1.1); await say(T.quiet); await wait(1.0); to(st, 'exposure', 1, 1.8); shoot('chest', 2.4); await wait(2.6); const same = S.six.includes(S.guest), [parts] = apart(S.guest, await food(S.guest)); snd.lock(0.6); await wait(0.45); snd.drawer(0.8, 0.55); drawer(0.030, 1.1);
    const k = nodes.key, h = new Node({ parts, parent: nodes.drawer, pos: [0.078, 0.0115, -0.062], s: S.guest === 14 ? 0.51 : 0.60, q: quat.euler(0, 20, 0), card: S.guest }); W.extras.push(h); k.on = true; k.parent = nodes.drawer; k.pos = [0.010, 0.0150, -0.085]; k.q = quat.euler(0, 8, 0);
    await wait(0.8); await say(T.drawerSelf); await ui.press(T.drawerAsk); const IN = (x, z, w = 0.150) => ({ at: [x, 0.030, z], dir: [0.07, 1.45, 0.34], w, h: w * 0.86, fov: 32, ap: 0.75, focus: [x, 0.032, z], low: { lift: 0.32 } }); snd.drawer(0.6, 0.8); drawer(0.118, 0.8); shoot(IN(-0.408, -0.018), 2.0); await wait(1.5); await say(T.drawerIn[0]); shoot(IN(-0.362, -0.050, 0.125), 1.6); await wait(0.7); snd.keyPick(1); await say(T.drawerIn[1]); shoot(IN(-0.296, -0.060, 0.135), 1.6); await wait(0.6); snd.note(cardNote(S.guest) - 12, 0.36); await say(same ? T.drawerSame(CARDS[S.guest].food) : T.drawerIn[2]);
    // 直直拿出抽屜，離開盒口，才往旁邊移
    const m = m4.pt(h.world(), [0, 0, 0]); h.parent = null; h.pos = [m[0], m[1], m[2]]; h.q = quat.euler(0, 37, 0); await lookAt(h, [-0.19, 0.158, 0.05], () => ui.card({ ...CARDS[S.guest], taste: same ? T.hiddenSame : T.hiddenNote }, T.hiddenAdd)); snd.keyPick(0.7); to(k, 'pos', [0.010, 0.20, -0.085], 0.6).then(() => { k.on = false; });
    S.last = 0.25 + 0.3 * await addFood(h, 1); const mixed = tint(S.guest, S.last); snd.chord([50, 57, 62, 66], 0.30, 0.16, 6); shoot('stir', 1.8); putAway(); await wait(0.5); await swirl(mixed); shoot('pot', 2.2); await say(T.tasteRight); await wait(0.4);
  }
  // 最後這一圈，湯勺自己走
  async function swirl(mixed) { const s = st.soup, a0 = 0.6; let k = 0, d = 0; await ladleIn(); await new Promise((ok) => { const h = (dt) => { k = Math.min(1, k + dt / 2.6); const e = ease.io(k), a = a0 + e * 9.2, r = 0.048 * clamp(k * 5); L.p = v3.mix(L.p, [SOUP[0] + Math.cos(a) * r, SOUP[1] - 0.029, SOUP[2] + Math.sin(a) * r], 1 - Math.exp(-dt * 12)); s.push = L.p; s.spin += (4.2 * Math.sin(k * 3.14) - s.spin) * (1 - Math.exp(-dt * 2)); blend(mixed, e); snd.set('stir', 0.6 * Math.sin(k * 3.14), 0.15); if ((d += dt) > 0.16) { d = 0; W.ripple(L.p[0], L.p[2], 0.5); } if (k >= 1) { W.hooks.delete(h); snd.set('stir', 0, 0.3); to(s, 'spin', 0, 4, ease.out); ok(); } }; W.hooks.add(h); }); await ladleOut(); }

  /* ---------- 十、盛一碗 ---------- */
  const TIPPING = (x) => (x < 0.18 ? x * x / 0.36 : x < 0.65 ? x - 0.09 : 0.735 - (1 - x) ** 2 / 0.7) / 0.735;              // 倒湯的手：慢慢歪、穩穩倒，最後慢慢停
  const BOWL = [0.370, 0.001, 0.262], REST_MORE = 20;                                                 // 抽屜裡那一樣下鍋以後，又煮了二十分鐘
  async function serveScene() {
    ui.clear(); to(nodes.dial, 'q', quat.id(), 0.5); to(st, 'flame', 0, 0.5); await ui.busy(W.later()); const b = nodes.bowl, s = st.bowlSoup; Object.assign(s, { on: true, fill: -0.07, broth: [...st.soup.broth], oil: 0.5 }); Object.assign(b, { on: true, parent: null, s: 1, q: quat.id(), pos: [0.31, 0.001, 0.62], near: 1 }); shoot('serve', 2.0); await wait(0.5); to(b, 'pos', BOWL, 0.9, ease.out).then(() => snd.clink(1)); await wait(0.5); await ladleIn(); st.skip = SIMMER + REST_MORE;   // 鏡頭已經低頭看碗，看不到鐘了
    // 勺口停在碗的右上方，往碗那邊歪。提過來的路上，握把從右前方慢慢轉到後面，倒的時候才不會擋住勺口（turn：轉了幾成）
    const RIM = 0.0355, LIP = [BOWL[0] + 0.036, 0.160, BOWL[2]], turn = (p, k) => { const a = mix(0.46, -1.05, k); return [p[0] + 0.045 * Math.cos(a), p[1] + 0.27, p[2] + 0.045 * Math.sin(a)]; };
    const P = [dip(-0.005, 0.030), [0.520, 0.262, 0.075], v3.mad(LIP, WAY, -RIM)], H = [v3.add(P[0], [0.125, 0.235, 0.075]), upright(P[1])], q2 = (A, u) => { const a = ease.io(clamp(u / 0.55)), c = ease.io(clamp((u - 0.45) / 0.55)); return v3.mix(v3.mix(A[0], A[1], a), A[2], c); }; to(L, 'h', H[0], 0.3); await to(L, 'p', P[0], 0.3);
    let u = 0, live = true; const move = (dt) => { if (!live) return; u = clamp(u + (ui.holding ? dt / 1.45 : -dt / 1.1)); L.p = q2(P, u); L.h = v3.mix(H[0], turn(L.p, ease.io(clamp((u - 0.12) / 0.80))), clamp(u / 0.10)); }; W.hooks.add(move); Object.assign(st.spoon, { on: true, fill: 1 });
    const ctl = ui.keep(T.serveAsk[0]);
    for (let n = 0; n < 2; n++) {
      await ctl.until(() => u > 0.12); snd.scoop(1); W.ripple(L.p[0], L.p[2], 1); await ctl.until(() => u >= 1); ctl.label(T.serveAsk[1]); ui.haptic(8); await ctl.released(); live = false; ctl.rest();
      // 倒：勺口最低的那一點不動，整支勺子以它當軸心往碗那邊歪；湯就從那一點流出來，歪得越多，勺子裡剩得越少
      const f1 = n ? 1 : 0.52, spill = () => { const a = L.tip * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); L.p = v3.add(v3.mad(LIP, WAY, -RIM * c), [0, RIM * s, 0]); L.h = turn(L.p, 1); W.stream.from = v3.add(v3.mad(LIP, WAY, -0.0015), [0, 0.0014, 0]); W.stream.w = 0.0056 * mix(1, 0.5, clamp((L.tip - 12) / 34)); };
      W.hooks.add(spill); to(L, 'tip', 62, 2.0, TIPPING); await wait(0.30); Object.assign(W.stream, { on: 1, a: 0, b: 0, solid: 0.85, col: [...st.soup.broth], to: [BOWL[0], 0, BOWL[2]], bowl: 1 });
      // 湯柱的腳一直踩在湯面上；湯落到碗裡，碗裡才開始有湯
      const foot = () => { const k = clamp(s.fill * 4); W.stream.to = [BOWL[0] + 0.004 * k, BOWL[1] + mix(0.0155, 0.0545, s.fill), BOWL[2]]; }; foot(); W.hooks.add(foot); snd.set('pour', 0.8, 0.1); await wait(0.26); const up = to(s, 'fill', f1, 1.15); await wait(0.78); W.stream.on = 0; snd.set('pour', 0, 0.3); to(st.steam, 'bowl', n ? 1 : 0.5, 1.2); await up; W.hooks.delete(foot); W.hooks.delete(spill); st.spoon.fill = 0;
      if (n) { ctl.end(); W.garnish(await bowlful(), 8); const bits = W.groups.flatMap((g) => g.list.filter((p) => p.fix)).map((p) => [p, p.s]); let t = 0; const grow = (dt) => { t = Math.min(1, t + dt / 0.35); for (const [p, k] of bits) p.s = k * ease.out(t); if (t >= 1) W.hooks.delete(grow); }; W.hooks.add(grow); to(L, 'tip', 0, 0.5); break; }
      ctl.label(T.serveAsk[2]); to(L, 'tip', 0, 0.45); await Promise.all([to(L, 'p', P[1], 0.45), to(L, 'h', H[1], 0.45)]); await Promise.all([to(L, 'p', P[0], 0.45), to(L, 'h', H[0], 0.45)]); W.ripple(L.p[0], L.p[2], 0.8); st.spoon.fill = 1; u = 0; live = true;
    }
    W.hooks.delete(move); to(L, 'h', REST[1], 0.9, ease.in); to(L, 'p', REST[0], 0.9, ease.in).then(() => { nodes.ladle.on = false; st.spoon.on = false; }); shoot({ ...SHOTS.serve, wide: null, low: null, at: [BOWL[0], 0.055, BOWL[2] - 0.02], w: 0.27, h: 0.24, focus: [BOWL[0], 0.056, BOWL[2]] }, 2.6); await wait(0.9); await say(T.serveAfter); await wait(0.4);
  }

  /* ---------- 十一、開門 ---------- */
  async function doorScene() {
    recap.load().catch(() => {}); ui.clear(); shoot('door', 2.6); await wait(1.6); await say(T.carry); await wait(0.5); for (const l of T.leave) await he(l); to(st.man, 'dist', 0.9, 5); to(st.man, 'a', 0.45, 5); to(st.man, 's', 0.90, 6); await wait(1.1); const r = await ui.reply(T.replyAsk, T.reply); S.reply = r; await say(r, { who: 'y' }); to(st.man, 'a', 0.95, 2.2); to(st.man, 's', 1, 2.2); await to(st.man, 'dist', 0.1, 2.6); await say(T.handle[0]);
    shoot('knob', 2.6); to(st, 'exposure', 1.8, 2); await wait(2.1); snd.ratchet(1); to(nodes.knob, 'q', quat.euler(0, 0, -16), 0.5); await wait(0.6); snd.ratchet(0.7); to(nodes.knob, 'q', quat.id(), 0.4); await say(T.handle[1]);
    const k = nodes.key, hole = [0.408, -0.0175, -1.7755], q0 = quat.euler(0, 180, -90); shoot('lock', 1.6); k.on = true; k.parent = null; k.s = 1.5; k.q = quat.mul(quat.euler(24, -20, 0), q0); k.pos = W.place(0.5, -1.7, 0.52); to(k, 'q', q0, 1.3); await to(k, 'pos', [hole[0], hole[1], hole[2] + 0.086], 1.4); snd.keyIn(1); await to(k, 'pos', [hole[0], hole[1], hole[2] + 0.046], 0.5); let a = 0, tick = 0; const turn = (dt) => { if (!ui.holding) { a = Math.max(0, a - dt * 0.6); } else { a = Math.min(1, a + dt / 2.1); if (a - tick > 0.11) { tick = a; snd.ratchet(0.6 + a * 0.5); ui.haptic(5); } } k.q = quat.mul(quat.euler(0, 0, -a * 180), q0); }; W.hooks.add(turn); await ui.hold(T.keyAsk, { done: () => a >= 1, auto: true, sec: 2.4 }); W.hooks.delete(turn); snd.unlatch(1); await wait(0.9);
    // 先退回來看著整扇門，它才往外開。外面沒有人，也沒有光
    k.parent = nodes.door; k.pos = v3.sub(k.pos, nodes.door.pos); to(st, 'exposure', 1.1, 1.6); to(st.man, 'a', 0.55, 1.6); to(st.man, 'dist', 0.85, 1.6); shoot('door', 1.8); await wait(1.7); snd.creak(3.4, 1); to(st.man, 'a', 0, 1.5); to(st, 'ext', 0, 3.2, ease.lin); const D = { a: 0 }, open = () => W.openDoor(D.a); W.hooks.add(open); to(D, 'a', 90, 3.6, ease.io).then(() => W.hooks.delete(open)); await wait(1.5); shoot({ ...SHOTS.door, eye: [0.05, 0.56, -1.05] }, 4.2, ease.in); await wait(1.6);
    snd.buzz(0.4, 0.8); st.lamp = 0.25; await wait(0.09); st.lamp = 0.8; await wait(0.22); snd.buzz(0.25, 0.8); st.lamp = 0.1; await wait(0.10); st.lamp = 0.55; await wait(0.14); st.lamp = 0; await to(st, 'black', 1, 0.6); snd.hush(0.4); snd.set('clock', 0, 0.4);
  }

  /* ---------- 十二、一面鏡子 ---------- */
  const NEAR = { ...SHOTS.mirror, eye: [0, 0.60, -2.12], wide: { ...SHOTS.mirror.wide, eye: [0, 0.59, -2.10], at: [0, 0.545, -1.00] } };
  async function mirrorScene() {
    ui.clear(); await W.later(); await wait(1.3); snd.set('heart', 0.8, 1); ui.dark(true); await say(T.dark[0], { dim: 1, min: 2.0 }); await wait(0.9); await say(T.dark[1], { dim: 1, min: 2.4 }); await wait(2.0); await say(T.dark[2], { dim: 1, min: 2.0 }); await wait(1.2);
    // 鏡子裡：燈和鐘都在你身後，鐘面左右相反
    nodes.door.on = false; Object.assign(st, { flip: 1, ext: 0, exposure: 1.25, lamp: 0, pivot: [0.06, 2.2, -0.80], vig: 0.7 }); nodes.lamp.skip = 'board'; W.extras.length = 0; W.clearPieces(); Object.assign(nodes.figure, { on: true, amb: 0.80, pos: [0, 0, -1.0], q: quat.euler(0, 180, 0) }); nodes.fbody.amb = 1.25; nodes.fhead.amb = 0.30; Object.assign(nodes.bowl, { on: true, near: 0, parent: nodes.figure, pos: [0, 0.258, 0.238], s: 1, q: quat.id() }); Object.assign(st.bowlSoup, { on: true, fill: 1, broth: [...st.soup.broth] }); st.steam.bowl = 1; nodes.clock.pos = [-0.62, 1.02, 1.44]; nodes.clock.q = quat.euler(0, 180, 0);
    const show = { x: 0 }, NECK = [0, 0.60, -0.03], sway = () => {      // 呼吸：肩膀起伏一點點，頭慢慢地、不規則地動，手裡的碗是平的
      const t = reduced ? 0 : st.t, b = Math.sin(t * 1.35 + 0.5 * Math.sin(t * 0.31)), q = quat.euler(0.5 * Math.sin(t * 0.37) + 0.3 * b, 0.9 * Math.sin(t * 0.23 + 1), 0.45 * Math.sin(t * 0.29 + 2));
      nodes.figure.pos = [show.x + W.cam.sway * 0.04, b * 0.0008, -1.0]; nodes.fbody.pos = [0, b * 0.0015, 0]; nodes.fbody.q = quat.euler(b * 0.20, 0, 0.16 * Math.sin(t * 0.21)); nodes.fhead.pos = v3.add(v3.sub(NECK, quat.rot(q, NECK)), [0, b * 0.0021, b * 0.0010]); nodes.fhead.q = q;
    }; W.hooks.add(sway); shoot('mirror', 0); st.black = 0; ui.dark(false); snd.set('heart', 0, 0.3); snd.lampClick(true); snd.buzz(0.4, 0.6); st.lamp = 0.5; await wait(0.08); st.lamp = 0; await wait(0.35); st.buzz = 0.5; to(st, 'buzz', 0, 0.8); st.lamp = 0.35; to(st, 'lamp', 1, 2.6); await wait(1.6); await say(T.dark[3], { min: 2.6 }); snd.melody(S.six, 0.34); await wait(1.2);
    knock(0.55); for (const t of S.knock) wait(t + 0.03).then(async () => { st.lamp = 0.55; await wait(0.07); st.lamp = 1; }); await say(T.proof[0], { min: 2.8 }); const px = W.cam.tx; if (!reduced) { W.cam.still = 1; W.pointer(-0.9, 0); to(show, 'x', -0.045, 1.1); wait(1.6).then(async () => { W.pointer(px, 0); await to(show, 'x', 0, 1.4); W.cam.still = 0; }); } await say(T.proof[1], { min: 2.6 }); await say(T.proof[2], { min: 2.6 }); await wait(0.8); await say(T.truth, { big: 1, min: 3.6 }); shoot(NEAR, 7); await wait(0.6); await say(T.turn[0]); await say(T.turn[1]); await wait(0.6); await say(S.reply, { who: 'g2y', big: 1, min: 4.2 }); await wait(0.8); await to(st, 'black', 1, 1.6); W.hooks.delete(sway);
  }

  /* ---------- 十三、趁熱 ---------- */
  async function lastScene() {
    ui.clear(); Object.assign(st, { flip: 0, ext: 0.5, exposure: 1.12, vig: 0.55, lamp: 1, pivot: [0.02, 1.876, -0.06], rain: 0 }); st.man.a = 0; nodes.figure.on = false; nodes.lamp.skip = null; nodes.door.on = true; W.openDoor(62); nodes.key.on = false; nodes.clock.pos = [0.92, 0.92, -1.745]; nodes.clock.q = quat.id(); W.clearPieces(); Object.assign(nodes.bowl, { on: true, s: 1, parent: null, pos: [0.02, 0.0065, -0.06], q: quat.id() }); W.garnish(await bowlful(), 8); Object.assign(st.bowlSoup, { on: true, fill: 1, broth: [...st.soup.broth], oil: 0.5 }); st.steam.bowl = 1; recap.prepare(tonight());
    shoot({ ...SHOTS.bowl, w: 0.30, h: 0.27 }, 0); shoot('bowl', 6, ease.out); await to(st, 'black', 0, 1.8); await wait(1.0); snd.chord([50, 57, 62, 66, 69], 0.34, 0.22, 7); await say(T.last, { big: 1, min: 3.4 }); await wait(0.3);
    await recap.play(tonight());
  }

  /* ---------- 朋友來敲門：從分享的連結進來 ---------- */
  async function friendScene({ text, knock: beat }) {
    S.knock = beat; shoot('door', 3); await wait(0.6); to(st.man, 'a', 0.95, 1.5); to(st.man, 'dist', 0.1, 1.9); await wait(1.5); await knock(1); await wait(1.0); to(st, 'fog', 0.75, 0.6);
    await say(text, { who: 'f', big: 1, min: 4 }); to(st, 'fog', 0, 2.6); to(st.man, 'dist', 0.95, 2.6); to(st.man, 'a', 0, 2.4); await wait(1.2); for (const l of T.friendAfter) await say(l);
  }

  const acts = [lampScene, tableScene, unsaidScene, knockScene, cutScene, addScene, tasteScene, boilScene, quietScene, serveScene, doorScene, mirrorScene, lastScene];

  /* ---------- 從中途接回來：把廚房擺成那一幕開始前的樣子 ---------- */
  async function restore(i) {
    st.lamp = 1; const past = (f) => i > acts.indexOf(f), used = past(addScene) ? S.added.map((a) => a.id) : [];
    if (!past(addScene)) S.added = [];
    Object.assign(st, { run: true, sec: S.sec || 0, skip: past(quietScene) ? SIMMER + REST_MORE : past(tasteScene) ? SIMMER : 0 });
    if (past(tableScene) && !past(serveScene)) { const parts = await ui.busy(Promise.all(S.six.map(food))); parts.forEach((p, k) => { if (!used.includes(S.six[k])) dish(p, k); }); W.later(); }
    if (past(unsaidScene) && !past(serveScene)) { await W.paintSlip(S.line, HAND); Object.assign(nodes.slip, { on: true, parent: nodes.drawer, ...SLIP }); }
    if (past(unsaidScene) && !past(quietScene)) { const low = past(tasteScene); st.flame = low ? 0.34 : 1; nodes.dial.q = low ? LOW : FIRE; snd.set('flame', past(boilScene) ? 0 : low ? 0.35 : 1); }
    Object.assign(st.man, past(doorScene) ? { a: 0 } : past(knockScene) ? { a: 0.95, dist: 0.12 } : past(lampScene) ? { a: LIT } : {});
    if (past(cutScene)) { nodes.daikon.s = [1 - 0.13 * 5, 1, 1]; stack(4).forEach((x, k) => Object.assign(W.slices[k], { on: true, ...lean(k, { x, a: k ? LEAN : 90 }) })); }
    if (past(addScene)) { let c = st.soup.broth; for (const { id, k, n: m } of inPot(past(quietScene))) { c = v3.mix(c, lin(CARDS[id].broth), dye(id, k, c)); if (floats(id)) { const p = await food(id); for (let n = 0; n < m; n++) W.drop(id, p, { rest: 1, spread: 0.09 }); } if (id === 14 || id === 19) st.soup.oil = 0.8; } st.soup.broth = c; if (!past(boilScene)) { const b = past(tasteScene) ? 0.09 : 0.16; st.soup.boil = b; st.steam.pot = 0.7; snd.set('boil', b); } }
    if (past(boilScene)) { st.rain = st.slide = 0; snd.set('rain', 0, 0.1); snd.set('tone', 0.35); if (!past(doorScene)) snd.set('clock', 1); }
    if (past(quietScene)) await W.later();
  }

  // friend：朋友敲門；saved：上次離開的地方；from／to／state：測試用
  async function play({ friend, saved, again, from = 0, to: last = acts.length - 1, state } = {}) {
    reset(); Object.assign(S, state); shoot('title', 0); shoot({ ...SHOTS.title, h: 1.86, wide: { ...SHOTS.title.wide, w: 1.7, h: 1.2 } }, 26, ease.lin);
    let idle = !!friend; (async () => { while (idle) { await wait(1.8); if (idle) await rap(friend.knock); await wait(3.4); } })();
    const how = await ui.title({ friend: !!friend, again, resume: !!saved }); idle = false; snd.unlock(); snd.set('rain', 1, 2.2); snd.set('tone', 1, 3); snd.note(38, 0.4, 0.2, 6);
    if (saved && how !== 'fresh') { Object.assign(S, saved); from = saved.act; } if (from) { await to(st, 'black', 1, 0.45); await restore(from); if (from < acts.indexOf(mirrorScene)) to(st, 'black', 0, 1.1); } else if (friend) { S.friend = true; await friendScene(friend); }
    for (let i = from; i <= last; i++) { S.act = i; S.sec = Math.round(st.sec); onAct(S); await acts[i](); }
    return S;
  }
  return { play, reset, recap, photo: (w, h) => recap.photo(tonight(), w, h), get state() { return S; }, set state(v) { S = v; }, knock, wait };
}
