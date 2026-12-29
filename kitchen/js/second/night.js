/* 第二夜的流程：門外 → 進門點菜 → 六碟和菜罩底下 → 食譜本 → 結帳單（示意）。
   台詞在 story.js；紙條、食譜本這些東西長什麼樣在 panels.js；這裡決定什麼時候發生什麼事。
   所有等待都跟著畫面的時間走：切到別的分頁，故事會停在原地等你。 */
import { T, WORRY } from './story.js';
import { read } from './official.js';
import { CARDS, external, hidden } from '../cards.js';
import { Node, quat, v3, clamp, mix, smooth, lin, ease } from '../world.js';
import { cardNote } from '../sound.js';
import { createPaper } from './paper.js';
import { API, order } from './pay.js';

/* 鏡頭：eye 站在哪裡、at 看哪裡。wide 是橫的畫面，low 是手機橫放（畫面很矮，按鈕佔的地方比較大）。
   keep 是字幕不能蓋到的東西（門上的紙條、點菜單、菜名），room 是它下面還要再留幾個像素；螢幕太矮、放不下的時候，整個畫面會往上推 */
const VIEW = {
  far:   { eye: [-0.95, -0.02, -7.55], at: [-0.02, -0.10, -1.9], fov: 58, focus: [0.05, 0.4, -1.9], wide: { eye: [-1.05, -0.30, -7.1], at: [0.72, 0.12, -1.9], fov: 44 } },
  lane:  { eye: [-0.93, 0.02, -7.20], at: [-0.02, -0.08, -1.9], fov: 58, focus: [0.05, 0.4, -1.9], wide: { eye: [-1.03, -0.24, -6.8], at: [0.68, 0.13, -1.9], fov: 44 } },
  door:  { eye: [-0.50, 0.50, -3.55], at: [0.05, 0.30, -1.9], fov: 52, focus: [0.06, 0.3, -1.9], keep: [0.06, -0.255, -1.824], wide: { eye: [-0.50, 0.46, -3.50], at: [0.20, 0.20, -1.9], fov: 48 } },
  knob:  { eye: [-0.12, 0.40, -3.00], at: [0.16, 0.16, -1.9], fov: 50, lift: 0.28, focus: [0.40, 0.05, -1.9], wide: { eye: [-0.10, 0.40, -3.05], at: [0.37, 0.17, -1.9], fov: 44, lift: 0.3 }, low: { at: [0.53, 0.16, -1.9] } },          // 門上的紙條要讓開字幕和按鈕
  open:  { eye: [-0.02, 0.56, -3.62], at: [0.17, 0.10, -1.0], fov: 56, focus: [0.5, 0.35, 0.4], wide: { at: [0.23, 0.14, -1.0], fov: 48 } },
  enter: { eye: [0.04, 0.62, -1.95], at: [0.33, 0.13, 0.0], fov: 57, focus: [0.50, 0.35, 0.4], wide: { eye: [0.02, 0.58, -1.95], at: [0.27, 0.18, 0.0], fov: 50 } },
  cook:  { eye: [0.12, 0.56, -1.22], at: [0.485, 0.20, 0.20], fov: 53, focus: [0.50, 0.40, 0.42], ap: 0.3, wide: { eye: [0.02, 0.56, -1.26], at: [0.34, 0.22, 0.16], fov: 42 } },
  near:  { eye: [0.20, 0.52, -1.02], at: [0.505, 0.19, 0.18], fov: 53, lift: 0.1, focus: [0.42, 0.14, 0.16], ap: 0.3, keep: [0.330, 0.018, 0.040], wide: { eye: [0.06, 0.53, -1.04], at: [0.37, 0.22, 0.18], fov: 43, lift: 0.1 }, low: { eye: [0.00, 0.57, -1.34], at: [0.36, 0.21, 0.18], fov: 46 } },          // 帽子、湯勺和點菜單要同時看得到
  seat:  { eye: [0.02, 0.53, -0.93], at: [0.02, 0.0, 0.07], fov: 56, lift: 0.14, focus: [0.02, 0.05, 0.16], keep: [0.0, 0.018, -0.182], wide: { eye: [-0.02, 0.46, -0.98], at: [-0.02, 0.04, 0.10], fov: 48 } },
  slip:  { eye: [0.0, 0.46, -0.50], at: [0.0, 0.0, -0.11], fov: 38, lift: 0.1, focus: [0.0, 0.0, -0.10], wide: { eye: [0.0, 0.44, -0.50], at: [0.0, 0.0, -0.10], fov: 34 } },
  table: { eye: [0.0, 0.76, -0.68], at: [0.0, 0.0, 0.05], fov: 52, lift: 0.16, focus: [0.0, 0.02, -0.03], ap: 0.12, keep: [0.0, 0.011, -0.206], room: 42, wide: { eye: [0.0, 0.66, -0.60], at: [0.0, 0.0, 0.05], fov: 42 }, low: { fov: 50 } },
  cover: { eye: [0.02, 0.44, -0.46], at: [0.02, 0.05, 0.25], fov: 46, lift: 0.14, focus: [0.02, 0.08, 0.20], ap: 0.3, wide: { eye: [0.02, 0.40, -0.42], at: [0.02, 0.05, 0.25], fov: 42 } },
  under: { eye: [0.02, 0.71, -0.12], at: [0.02, 0.0, 0.235], fov: 43, lift: 0.18, focus: [0.02, 0.03, 0.28], ap: 0.2, wide: { eye: [0.02, 0.58, 0.02], at: [0.02, 0.0, 0.232], fov: 40 } },
  book:  { eye: [-0.385, 0.68, -0.60], at: [-0.415, 0.222, -0.20], fov: 43, lift: 0.1, focus: [-0.41, 0.23, -0.2], ap: 0.3, wide: { eye: [-0.375, 0.62, -0.58], at: [-0.405, 0.222, -0.19], fov: 38 } },
  pages: { eye: [-0.41, 0.66, -0.36], at: [-0.415, 0.222, -0.19], fov: 34, lift: 0, focus: [-0.41, 0.23, -0.2], ap: 0.3 },
  blur:  { eye: [-0.41, 0.66, -0.36], at: [-0.415, 0.222, -0.19], fov: 34, lift: 0, focus: [-0.41, 0.62, -0.34], ap: 1.6 },           // 食譜本蓋上來以後，後面的桌面就糊掉
  label: { eye: [-0.39, 0.54, -0.42], at: [-0.408, 0.232, -0.158], fov: 34, lift: 0.14, focus: [-0.41, 0.235, -0.16], ap: 0.3 },
};
const DOOR = 104;                                                         // 門開到幾度
/* 小碟的位置：從客人這邊看，左到右、上到下。菜罩在後面，食譜本放在右邊的抽屜櫃上 */
const COL = [1, 0, -1], ROW = [[0.150, 0.066], [0.137, -0.142]], TOP = 0.0065, SPOT = (i) => { const [x, z] = ROW[i < 3 ? 0 : 1]; return [COL[i % 3] * x, TOP, z]; }, COVER = [0.02, TOP, 0.270], BOOK = [-0.412, 0.2145, -0.190], BOARD = [-0.44, 0.030, 0.30];
const UNDER = { 2: [[0.081, 0.270], [-0.041, 0.270]], 3: [[0.080, 0.308], [-0.040, 0.308], [0.02, 0.204]] }, APART = { 2: [[0.098, 0.300], [-0.058, 0.300]], 3: [[0.108, 0.342], [-0.068, 0.342], [0.02, 0.230]] };      // APART：菜罩拿開以後往旁邊分開，名牌才不會貼到別的碟子
const BARE = new Set([2, 4, 8, 16, 18, 22]), SMALL = { 5: 0.92, 7: 0.90, 11: 0.84, 12: 0.78, 15: 0.92, 17: 0.86 };   // 自己就有碟子的，不再墊一層；太大的縮一點，才不會超出碟子

export function createNight(W, ui, snd, { X, cook, room, panels: P, reduced = false, known = false, onAct = () => {} }) {
  const { st, nodes, to } = W, paper = createPaper(W, P.HAND); let S = {}; W.plug.occ = 12;            // 碟子比第一夜多，接觸的影子也要多算幾個
  const wait = (sec) => new Promise((ok) => { let t = 0; const h = (dt) => { t += dt; if (t >= sec) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); });
  // 字幕佔掉畫面最下面多少：留白、按鈕的位置，再加上名字和一行字（很窄的手機會變兩行）
  const stage = document.querySelector('.stage'), act = document.getElementById('act'), caption = () => { const a = getComputedStyle(stage), b = getComputedStyle(act); return parseFloat(a.paddingBottom) + parseFloat(a.rowGap) + parseFloat(b.minHeight) + (innerWidth < 350 ? 118 : 84); };
  // keep 那一點本來會落在畫面多高；不到字幕上面的話，就把畫面往上推（lift）。橫的畫面 lift 只算一半，見 world.js
  const above = (v) => { const c = W.aspect > 1 ? { ...v, ...v.wide } : v, z = v3.norm(v3.sub(c.at, c.eye)), x = v3.norm(v3.cross(z, [0, 1, 0])), p = v3.sub(v.keep, c.eye), y = v3.dot(p, v3.cross(x, z)) / (v3.dot(p, z) * Math.tan(c.fov * Math.PI / 360)), low = 2 * (caption() + (v.room || 0)) / (stage.clientHeight || innerHeight) - 1, lift = Math.max(c.lift || 0, (low - y) / (W.aspect < 0.8 ? 1 : 0.5)); return { ...v, lift, wide: { ...v.wide, lift } }; };
  const shoot = (s, d = 2.4, e) => { let v = typeof s === 'string' ? VIEW[s] : s; if (v.low && innerHeight < 480 && innerWidth > innerHeight) v = { ...v, wide: { ...v.wide, ...v.low } }; if (v.keep) v = above(v); return W.shoot({ lift: 0, ap: 0.25, ...v }, reduced ? Math.min(d, 0.9) : d, e); };
  const say = (text, o) => ui.say(text, o);
  const she = async (text, o) => { cook.nod(); await ui.say(text, { who: 'c', ...o }); };          // 煮湯的人說話
  const rattle = () => { nodes.door.q = quat.euler(0, 0.18, 0); to(nodes.door, 'q', quat.id(), 0.18, ease.out); };        // 敲門時，門跟著震一下
  const bump = (v = 0.5) => { W.cam.shake = v; to(W.cam, 'shake', 0, 0.22); };

  function reset() {
    S = { v: 1, act: 0, taps: [], read: [] }; W.clearPieces(); W.extras.length = 0; W.puffs.length = 0; W.pools.length = 0; W.hooks.add(cook.step);
    Object.assign(st, { run: false, sec: 0, skip: 0, lamp: 1, buzz: 0, ext: 0.35, rain: 1, slide: 1, flash: 0, exposure: 1, flip: 0, vig: 0.42, cold: 0, black: 0, fog: 0, side: 0, flame: 0.75, pivot: [0.02, 1.876, -0.06], amb: 1, dust: 1 }); st.man.a = 0;
    Object.assign(st.soup, { on: true, level: 0.0705, broth: lin('#d9a765'), swirl: lin('#e6bd80'), mix: 1, boil: 0.35, foam: 0, oil: 0.4, dome: 0, over: 0, puff: 1, push: null }); Object.assign(st.steam, { pot: 0.85, bowl: 0, spoon: 0 }); st.bowlSoup.on = st.spoon.on = false; W.stream.on = 0;
    for (const n of ['key', 'slip', 'bowl', 'figure', 'plate', 'knife', 'daikon']) nodes[n].on = false; W.slices.forEach((s) => { s.on = false; }); nodes.door.on = true; W.openDoor(0); Object.assign(nodes.lid, { pos: [0.955, 0.001, -0.085], q: quat.id() }); W.cam.shake = 0;
    cook.stir = 1; cook.listen = 0; cook.reach = 0; cook.enter(); room.enter(); X.set(true); X.door(0); X.turn = 0; six = []; under = []; P.clear?.(); ready = Promise.all([props(), cook.more(), room.more()]);
  }

  /* ---------- 桌上的東西 ---------- */
  let era = 0, six = [], under = [], cover = null, book = null, front = null, ready = null;
  // 一碟：小碟子和食材一起動
  async function dish(n, pos, i = 0, s = 1) {
    const e = era, [parts, plate] = await Promise.all([W.load('f' + n), W.load('plate')]), bare = BARE.has(n), root = new Node({ pos: [...pos], s, occ: bare ? [0, 0.022, 0, 0.044] : [0, 0.012, 0, 0.056] }), a = 180 + (i * 37) % 50 - 25; root.n = n; root.center = [0, 0.03, 0]; root.radius = 0.075; if (e !== era) return root; W.extras.push(root);    // 等載入的時候已經從頭開始了，就不要再放上桌
    if (!bare) W.extras.push(new Node({ parts: plate, parent: root, q: quat.euler(0, i * 53, 0) })); W.extras.push(new Node({ parts, parent: root, pos: [0, bare ? 0 : 0.0052, 0], s: SMALL[n] || 1, q: quat.euler(0, a, 0) })); return root;
  }
  const gone = (list) => { for (const d of list) for (let i = W.extras.length - 1; i >= 0; i--) if (W.extras[i] === d || W.extras[i].parent === d) W.extras.splice(i, 1); };
  async function props() {
    const e = ++era, [c, b, f] = await Promise.all(['cover', 'book2', 'bookcover2'].map(W.load)); if (e !== era) return; cover = new Node({ parts: c, pos: [...COVER] }); book = new Node({ parts: b, pos: [...BOOK], q: quat.euler(0, 12, 0), occ: [0, 0.01, 0, 0.08] }); front = new Node({ parts: f, parent: book, pos: [0.070, 0.0157, 0] }); W.extras.push(cover, book, front);
    under = await Promise.all([8, 18].map((n, i) => dish(n, [UNDER[2][i][0], TOP, UNDER[2][i][1]], i, 0.88)));                          // 還不知道是誰的時候，先隨便放兩碟；隔著網子看不清楚
  }

  /* ---------- 一、門外：走過去、敲三下、轉開門 ---------- */
  // 走路：鏡頭一步一步，腳踩在積水上
  const walk = async (n, gap = 0.62) => { for (let i = 0; i < n; i++) { snd.step(0.9 - i * 0.04); if (!reduced) { W.cam.shake = 0.12; to(W.cam, 'shake', 0, 0.3); } await wait(gap); } };
  async function laneScene() {
    st.run = true; snd.set('boil', 0.22, 2); shoot('door', 8.6); walk(12, 0.68); await wait(0.8); await say(T.lane[0]); await say(T.lane[1]); await wait(2.6);
    for (let i = 0; i < 3; i++) { await ui.press(T.knockAsk[i]); S.taps.push(st.t); snd.knock([0], 1); ui.haptic(18); bump(0.5); rattle(); await wait(i < 2 ? 0.30 : 0.55); }
    cook.stir = 0; snd.set('stir', 0, 0.25); await wait(0.9); cook.listen = 1; await say(T.heard); await wait(0.3); await she(T.voice[0]); await she(T.voice[1]);
    await openScene();
  }
  async function openScene() {
    shoot('knob', 2.2); await wait(1.2); await ui.busy(ready); let a = 0, lit = false, click = 0;
    const turn = (dt) => { if (lit) a = Math.min(1, a + dt * 3); else if (ui.holding) { a = Math.min(1, a + dt / 1.1); if (a > click + 0.16) { click = a; snd.ratchet(0.5); ui.haptic(5); } } else { a = Math.max(0, a - dt * 2.4); click = Math.min(click, a); } if (a >= 1) lit = true; X.turn = 80 * ease.io(a); };
    W.hooks.add(turn); await ui.hold(T.knobAsk, { done: () => lit, auto: true, sec: 1.5 }); W.hooks.delete(turn); snd.unlatch(0.8); await wait(0.25);
    // 門往外開，人先退一步，再走進去
    const d = { a: 0 }, swing = () => X.door(d.a); W.hooks.add(swing); snd.creak(2.4, 0.8); to(d, 'a', DOOR, 3.0, ease.io); shoot('open', 2.2); snd.set('boil', 0.45, 2); snd.set('flame', 0.7, 2); cook.listen = 0.35;
    await wait(1.5); await say(T.come, { flow: true }); shoot('enter', 3.4); walk(5, 0.66); snd.set('rain', 0.75, 3); snd.set('tone', 1, 3); await wait(2.6);
    she(T.sit[0]); shoot('cook', 3.6); for (const t of [0.2, 0.9, 1.6]) wait(t).then(() => snd.step(0.6)); await pass(-1.60); W.hooks.delete(swing); inside(); snd.creak(0.9, 0.35); wait(0.9).then(() => snd.unlatch(0.5)); await wait(1.9);
    cook.listen = 0; cook.stir = 1; await she(T.sit[1]); await wait(0.2);
    if (known) { await say(T.place); await wait(0.3); }          // 玩過第一夜的人才會看到：煮湯的人站的，就是上次你站的位置
  }
  const pass = (z) => new Promise((ok) => { const h = () => { if (W.cam.eye[2] > z) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); });      // 等鏡頭走進門裡
  // 進屋以後，外面就不用畫了
  const inside = () => { X.set(false); W.openDoor(0); snd.set('rain', 0.75, 1); };

  /* ---------- 二、坐下來，點菜單 ---------- */
  const HAND = [0.340, TOP + 0.0012, 0.100], UNDER_HAND = [0.335, -0.16, 0.455];                    // 煮湯的人左手前面；檯面後面（紙條從那裡拿出來，也收回那裡）
  async function orderScene() {
    ui.clear(); shoot('seat', 3.2); await wait(2.4); const s = nodes.slip, y = TOP + 0.0012; await paper.paint(null); Object.assign(s, { on: true, parent: null, s: 1.5, pos: [...UNDER_HAND], q: quat.euler(0, 118, 0) }); cook.reach = 1; wait(1.1).then(() => { cook.reach = 0; }); snd.paper(0.8); to(s, 'q', quat.euler(0, 93, 0), 1.5, ease.io); ride(s, [UNDER_HAND, [0.335, y, 0.365], [0.300, y, 0.200], [0.0, y, -0.095]], 1.5); await say(T.slipIn); shoot('slip', 1.8); await wait(0.9);
    // 拿起來填：紙靠近眼前，接著就是畫面上的那一張
    const near = () => (W.aspect > 1 ? [-0.30, 0.20, -0.42] : [0, 0.20, -0.42]), flat = quat.euler(0, 93, 0); snd.paper(0.5); to(s, 'q', quat.mul(quat.euler(-34, 0, 0), flat), 0.5, ease.in); to(s, 'pos', near(), 0.5, ease.in).then(() => { s.on = false; }); await wait(0.28);
    const o = await P.order(); Object.assign(S, o); await ui.busy(Promise.all([fill(), ...table().map((c) => W.load('f' + c.n)), W.load('plate')]));
    // 遞回去：紙條滑回煮湯的人那邊，名字被看到了
    await paper.paint(S); s.on = true; s.pos = near(); to(s, 'q', flat, 0.7, ease.out); await to(s, 'pos', [0.0, y, -0.095], 0.7, ease.out); await wait(0.55); snd.paper(0.8); to(s, 'q', quat.euler(0, 110, 0), 1.3); to(s, 'pos', [...HAND], 1.3, ease.io); wait(0.6).then(() => { cook.reach = 1; }); await wait(0.6); shoot('near', 2.2); await wait(1.4); cook.stir = 0; cook.listen = 0.7; snd.set('stir', 0, 0.2); await wait(0.5); await say(T.named); await wait(0.3); cook.stir = 1; cook.listen = 0; cook.reach = 0; await she(WORRY.find((w) => w.k === S.worry.k).say);
  }
  // 點菜單收走
  const take = () => { const s = nodes.slip; if (!s.on) return; snd.paper(0.4); cook.reach = 1; wait(0.3).then(() => { cook.reach = 0; }); ride(s, [HAND, [0.335, HAND[1], 0.365], UNDER_HAND], 0.9).then(() => { s.on = false; paper.paint(null); }); };
  let who = null; const facts = () => { const { y, m, d } = S.birth, k = [y, m, d].join('-'); if (who?.k !== k) who = { k, ...read({ y, m, d }, external(y, m, d), hidden(y, m, d)) }; return who; }, table = () => facts().cards.flatMap((c) => Array(c.count).fill(c));                    // 桌上永遠是六碟：同一張牌出現兩次，就端兩次
  // 菜罩底下換成這個人的
  async function fill() { await ready; const h = facts().hidden, at = UNDER[h.length] || UNDER[3], next = await Promise.all(h.map((c, i) => W.load('f' + c.n))); gone(under); under = await Promise.all(h.map((c, i) => dish(c.n, [at[i][0], TOP, at[i][1]], i + 2, 0.88))); return next; }

  /* ---------- 三、六碟上桌，再看菜罩底下 ---------- */
  // 一碟的近照。橫的畫面卡片在右邊，介面會把畫面往左讓；窄的橫放手機（不到 720）介面不會讓，這裡自己往左讓。平板直拿的 lift 只算一半，所以寫大一點，碟子才不會被卡片蓋到
  const at = (p) => { const s = W.aspect > 1.1 && innerWidth < 720 ? 0.1 : 0; return { eye: [p[0] * 0.8, p[1] + 0.29, p[2] - 0.35], at: [p[0], p[1] + 0.026, p[2]], fov: 40, lift: W.aspect < 0.8 ? 0.52 : 0.98, focus: [p[0], p[1] + 0.03, p[2] - 0.01], ap: 0.55, wide: { eye: [p[0] * 0.8 - s, p[1] + 0.29, p[2] - 0.35], at: [p[0] - s, p[1] + 0.026, p[2]], lift: 0.0, fov: 36 } }; };
  // 端上來：煮湯的人從檯面後面拿起來，放到手邊，再推到你面前。後排的先繞過前排那幾碟
  const LANE = (p) => [[0.190, -0.20, 0.475], [0.190, 0.050, 0.405], [0.198, TOP, 0.300], ...(p[2] < 0 ? [[0.268, TOP, 0.070], [0.250, TOP, -0.080]] : [[0.212, TOP, 0.130]]), p];
  async function ride(o, pts, sec, e = ease.io) {      // 沿著幾個點走一條順的路
    const n = pts.length - 1, len = [0]; pts.forEach((q, i) => { if (i) len.push(len[i - 1] + v3.len(v3.sub(q, pts[i - 1]))); }); const k = { t: 0 }, go = () => { const s = k.t * len[n]; let i = 0; while (i < n - 1 && s > len[i + 1]) i++; const u = (s - len[i]) / (len[i + 1] - len[i]), [a, b, c, d] = [-1, 0, 1, 2].map((j) => pts[clamp(i + j, 0, n)]); o.pos = b.map((_, m) => 0.5 * (2 * b[m] + (c[m] - a[m]) * u + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * u * u + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * u * u * u)); if (o.pos[1] < TOP && o.pos[2] < 0.36) o.pos[1] = TOP; };
    W.hooks.add(go); go(); await to(k, 't', 1, sec, e); W.hooks.delete(go); go();
  }
  async function serve(i, quick) {
    const c = table()[i], p = SPOT(i), d = await dish(c.n, quick ? p : LANE(p)[0], i); six[i] = d;
    if (!quick) { wait(0.45).then(() => { snd.slide?.(0.8); cook.reach = 1; }); wait(0.8).then(() => { cook.reach = 0; }); await ride(d, LANE(p), 1.25); snd.clink(0.32); ui.haptic(5); } P.tag(d, i, c);
  }
  async function dishScene() {
    ui.clear(); const L = table(); shoot('cook', 1.6); snd.clink(0.4); wait(0.5).then(() => snd.clink(0.3)); await she(T.dishes); shoot('table', 2.4); take(); await wait(1.0);
    for (const i of [2, 1, 0, 5, 4, 3]) { serve(i); await wait(i === 0 ? 0.9 : 0.55); } await wait(0.7); const most = Math.max(...L.map((c) => c.count)), hero = L.findIndex((c) => c.count === most);
    if (most > 1) { await say(T.twice[Math.min(4, most)](CARDS[L[hero].n].food)); await she(T.twiceSay); } await she(T.first); await taste(six[hero], L[hero]); await she(T.slowly);
    await choose(six, L, T.tableAsk, T.tableNext, 'table');
  }
  async function taste(d, c) { P.quiet(true); shoot(at(d.pos), 1.7); snd.note(cardNote(c.n), 0.4, 0.05, 2.6); await wait(0.9); await P.reading(c); if (!S.read.includes(c.n)) S.read.push(c.n); onAct(S); }
  // 點哪一碟，就看哪一碟；看夠了再往下
  async function choose(list, L, q, next, back) { const v = VIEW[back]; for (;;) { shoot(W.aspect > 1 ? { ...v, keep: null, low: null } : v, 1.5); P.quiet(false); const i = await P.pick(q, next, (x, y) => { const h = W.hit(x, y, list); return h ? list.indexOf(h) : null; }, L.map((c) => S.read.includes(c.n))); if (i === 'next') { P.quiet(true); return; } await taste(list[i], L[i]); } }
  async function coverScene() {
    ui.clear(); shoot('cover', 2.4); await wait(1.2); await she(T.cover[0]); await she(T.cover[1]); await ui.press(T.coverAsk); await lift(); apart(); P.clear(); const L = facts().hidden; under.forEach((d, i) => P.tag(d, i, L[i])); shoot('under', 2.0); await she(T.coverAfter); await choose([...under, ...six], [...L, ...table()], T.tableAsk, T.coverNext, 'under'); P.clear();          // 前排那六碟也還看得到，點了一樣打得開
  }
  function apart(quick) { const at = APART[under.length] || APART[3]; if (!quick) snd.slide?.(0.5); under.forEach((d, i) => { const p = [at[i][0], TOP, at[i][1]]; if (quick) d.pos = p; else to(d, 'pos', p, 0.7 + i * 0.09, ease.out); }); }
  // 菜罩拿起來，放到旁邊的砧板上
  async function lift(sec = 1) { snd.clink(0.2); const c = cover; to(c, 'q', quat.euler(-14, 0, 10), 0.9 * sec); await to(c, 'pos', [0.0, 0.27, 0.27], 1.0 * sec, ease.io); to(c, 'q', quat.id(), 1.3 * sec); to(c, 'pos', BOARD, 1.4 * sec, ease.io).then(() => snd.clink(0.15)); await wait(0.5 * sec); }

  /* ---------- 四、食譜本 ---------- */
  async function bookScene() {
    ui.clear(); shoot('cook', 2.2); await wait(1.0); await she(T.book[0]); await she(T.book[1]); shoot('book', 2.4); await wait(1.6); await say(T.bookLook); await ui.press(T.bookAsk); snd.page(0.8); shoot('pages', 1.6); await to(front, 'q', quat.axis([0, 0, 1], -176), 1.1, ease.io); shoot('blur', 0.7);
    await P.book(facts(), S, { boil }); await closeBook();
  }
  async function boil() { snd.set('boil', 0.9, 0.4); snd.set('lid', 0.5, 0.2); st.soup.boil = 1; await wait(0.6); snd.gush(2.2, 1); snd.set('lid', 0, 0.8); wait(2).then(() => { snd.set('boil', 0.45, 2); st.soup.boil = 0.35; }); }
  async function closeBook() { await paper.paint(null, S.name); shoot('pages', 0.5); await wait(0.3); snd.page(0.7); await to(front, 'q', quat.id(), 0.9, ease.io); snd.clink(0.1); shoot('label', 2.4); await wait(1.6); await she(T.truth[0]); await say(T.truth[1]); }

  /* ---------- 五、要補回來嗎、結帳單、去付款；先不補的，走回巷子裡 ---------- */
  async function billScene() {
    ui.clear(); shoot('cook', 2.4); await wait(1.3); let note = '';
    if (await P.choice(T.ask, T.askYes, T.askNo)) for (;;) {
      shoot('slip', 2.2); snd.paper(0.8); await wait(0.7); const plan = await P.bill(S, note); if (!plan) break;
      const slip = order(plan).catch((e) => { console.error(e); return null; }); shoot('near', 2.2); await wait(0.9); await she(T.paid); const o = await ui.busy(slip);               // 他說話的時候，後台已經在開付款單了
      if (o) { say(T.bill.going, { dim: true, stay: true }); o.go(); if (!API) W.stop(); await new Promise(() => {}); }                                                              // 這一頁到這裡為止，付好會打開 pickup.html
      note = T.bill.fail;
    }
    shoot('near', 2.2); await wait(0.9); for (const l of T.later) await she(l); await wait(0.3);
  }
  async function endScene() {
    ui.clear(); shoot('cook', 3); snd.creak(1.4, 0.6); await wait(0.5); await to(st, 'black', 1, 1.1); snd.unlatch(0.7); outside(); X.rain = 0.42; st.rain = 0.45; snd.set('rain', 1.25, 1.5); snd.set('boil', 0.16, 1); snd.set('flame', 0, 1); snd.set('stir', 0.2, 1);
    shoot('door', 0); shoot('lane', 13, ease.io); (async () => { for (let i = 0; i < 9; i++) { await wait(0.9 + i * 0.06); snd.step(0.7 - i * 0.07); } })(); to(st, 'black', 0, 1.8); await wait(2.0); await say(T.leave); await wait(1.2); bye();
  }
  const outside = () => { P.clear(); X.set(true); X.door(0); X.turn = 0; cook.stir = 1; cook.listen = 0; };
  const bye = () => P.finish({ again: () => P.restart({}), book: async () => { ui.hide(); await P.book(facts(), S, { review: true }); bye(); } });

  /* 回到剛才那一刻：把桌上擺成那時候的樣子 */
  async function restore(from) {
    await ready; X.set(false); st.run = true; st.sec = S.sec || 0; snd.set('rain', 0.75, 1); snd.set('tone', 1, 2); snd.set('boil', 0.45, 1); snd.set('flame', 0.7, 1); await fill();
    if (from > 2) { await Promise.all([0, 1, 2, 3, 4, 5].map((i) => serve(i, true))); P.quiet(true); } if (from > 3) { cover.pos = [...BOARD]; apart(true); P.clear(); } await paper.paint(null, from > 4 ? S.name : undefined); shoot(from > 2 ? 'table' : 'seat', 0);
  }

  const acts = [laneScene, orderScene, dishScene, coverScene, bookScene, billScene, endScene];
  async function play({ again, saved, from = 0, to: last = acts.length - 1, state } = {}) {
    reset(); Object.assign(S, state); shoot('far', 0); shoot('lane', 24, ease.lin); const how = await ui.title({ again, resume: !!saved }); snd.unlock(); snd.set('rain', 2.1, 1.6); snd.set('stir', 0.35, 2); snd.note(38, 0.4, 0.2, 6);
    if (saved && how !== 'fresh') { Object.assign(S, saved); from = saved.act; } if (from > 1) { await ui.busy(ready); await to(st, 'black', 1, 0.45); await restore(from); to(st, 'black', 0, 1.1); }
    for (let i = from; i <= last; i++) { S.act = i; S.sec = Math.round(st.sec); onAct(S); await acts[i](); }
    return S;
  }
  return { play, reset, get state() { return S; }, set state(v) { S = v; }, wait, VIEW, dev: { paper, serve, lift, fill, closeBook, dish, facts, taste, shoot, get six() { return six; }, get under() { return under; }, get cover() { return cover; }, get book() { return book; }, get front() { return front; } } };
}
