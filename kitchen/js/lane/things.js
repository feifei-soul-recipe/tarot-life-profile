/* 巷子裡碰得到的東西：點一下靠近，再點一下打開。
   有 n 的藏著一樣食材（n 是牌的號碼），其他的有話要說。名字和文字在 story.js 的 things。
   位置以有門的那一段為準；gap 的東西在空巷裡，以那一節的正中間為準。 */
import { v3, m4, quat, clamp, mix, ease } from '../world.js';
import { el, lines, btn, link } from '../ui.js';
import { cardNote } from '../sound.js';
import { CARDS } from '../cards.js';
import { T as FIRST } from '../story.js';
import { ZW, ZB, GY } from './shape.js';
import { EYE } from './body.js';
import { CRATE, PLANT, SAUCER, JAR, PLATE, MAIL, CAT } from './street.js';
import { COVER } from '../second/outside.js';
import { VEND, SCALE, METER, LOST, NET, PARCEL, STOOL, SACK, TOMATO, MIR, PHONE } from './back.js';
import { T } from './story.js';

/* p 看哪裡（光點也亮在這裡，g 是另外指定的位置）；r 想看清楚的範圍；d 眼睛在哪個方向；h 點得到的球 [x,y,z,半徑]；q 點得到的牆面 [x0,x1,y0,y1,z]（要蓋住看得到的樣子，葉尖、底座都算）；
   o 打開的是街上哪一塊（street.js 的 S.o）；l 靠近時手邊的光要多亮；f 食材藏在哪裡；s 打開的聲音 */
// 水溝蓋橫過整條巷子：點哪一段都算
const DRAIN = (x) => Array.from({ length: 13 }, (_, i) => [x, GY - 0.07, -7.42 + i * 0.42, 0.21]);
// 人孔蓋：每一段巷子都有一個
const LID = (gap) => ({ gap, p: [COVER[0], GY, COVER[1]], r: 0.44, l: 0.30, d: [-0.22, 1, -0.75], h: [[COVER[0], GY - 0.06, COVER[1], 0.36]], a: (a) => { a.clink(0.35); setTimeout(() => a.plop(0.010), 500); setTimeout(() => a.plop(0.007), 1300); } });
const L = {
  crate: { n: 19, o: 'crate', p: [5.98, -0.56, -2.16], r: 0.36, d: [-0.30, 0.55, -1], h: [[CRATE[0], -0.60, CRATE[2], 0.30], [CRATE[0], -0.88, CRATE[2], 0.30]], f: [5.98, -0.60, -2.16], s: (a) => { a.unlatch(0.35); } },
  shutter: { n: 16, o: 'shutter', p: [2.52, -0.78, ZW], r: 0.50, d: [0.12, 0.30, -1], q: [1.42, 3.70, GY, 1.30, ZW], f: [2.52, -0.96, -1.66], t: 1.3, s: (a) => { for (let i = 0; i < 9; i++) setTimeout(() => a.ratchet(0.32), i * 110); } },
  pot: { n: 20, o: 'pot', t: 1.25, p: [0.94, -0.82, -2.14], r: 0.34, d: [0.10, 0.45, -1], h: [[0.93, -0.80, -2.16, 0.22], [0.92, -0.46, -2.12, 0.18], [1.24, -0.84, -2.16, 0.17]], f: [0.93, -0.98, -2.16], s: (a) => { a.slide(1.2); } },
  mail: { n: 14, o: 'mail', p: [MAIL[0], MAIL[1], ZW - 0.10], r: 0.26, d: [0.12, 0.30, -1], h: [[MAIL[0], MAIL[1], ZW - 0.07, 0.17]], f: [MAIL[0], MAIL[1] + 0.03, ZW - 0.06], s: (a) => { a.clink(0.7); } },
  plate: { n: 22, p: [PLATE[0], PLATE[1], ZW], r: 0.17, d: [0.10, -0.04, -1], h: [[PLATE[0], PLATE[1], ZW, 0.13]], f: [PLATE[0], PLATE[1] - 0.115, ZW - 0.06], dy: -0.125, s: (a) => { a.ratchet(0.8); } },
  saucer: { n: 2, p: [-0.27, -0.84, -2.15], r: 0.25, d: [0.10, 0.75, -1], h: [[SAUCER[0], SAUCER[1] + 0.02, SAUCER[2], 0.085]], f: [SAUCER[0], SAUCER[1] + 0.03, SAUCER[2]], s: (a) => { a.clink(0.6); } },
  window: { n: 18, p: [-0.93, 0.60, ZW], r: 0.40, d: [0.12, 0.02, -1], q: [-1.32, -0.54, 0.13, 1.07, ZW], f: [-0.93, 0.36, ZW - 0.05], t: 1.5, s: (a) => { a.slide(0.8); setTimeout(() => a.slide(0.6), 480); } },
  scallion: { n: 13, o: 'scallion', p: [-0.90, -0.76, -2.20], r: 0.36, d: [0.08, 0.35, -1], h: [[-0.90, -0.80, -2.18, 0.27], [-1.09, -0.88, -2.18, 0.16], [-0.72, -0.88, -2.18, 0.15], [-0.90, -0.58, -2.16, 0.20]], f: [-0.90, -0.97, -2.30], s: (a) => { a.slide(1); } },
  pipe: { n: 5, p: [-1.92, -0.80, -1.98], r: 0.27, d: [0.16, 0.35, -1], q: [-2.02, -1.82, GY, 2.2, ZW - 0.05], f: [-1.92, -0.96, -2.02], s: (a) => { a.pick(1.4); setTimeout(() => a.pick(1), 260); setTimeout(() => a.plop(0.012), 520); } },
  leaves: { n: 9, o: 'leaves', p: [PLANT[0], -0.62, PLANT[2]], r: 0.42, d: [0.22, 0.50, -1], h: [[PLANT[0], -0.66, PLANT[2], 0.30], [PLANT[0] - 0.30, -0.52, PLANT[2], 0.18], [PLANT[0] + 0.30, -0.52, PLANT[2], 0.18], [PLANT[0], -0.42, PLANT[2], 0.18]], f: [PLANT[0], -0.80, PLANT[2]], s: (a) => { a.paper(0.8); } },
  jar: { n: 1, o: 'jar', p: [JAR[0], JAR[1] + 0.12, JAR[2]], r: 0.20, d: [0.10, 0.34, -1], h: [[JAR[0], JAR[1] + 0.09, JAR[2], 0.13]], f: [JAR[0], JAR[1] + 0.12, JAR[2]], s: (a) => { a.clink(0.8); } },

  net: { n: 12, p: [NET[0], -0.17, NET[2]], r: 0.29, d: [0.20, 0.08, 1], h: [[NET[0], -0.20, NET[2], 0.17]], f: [NET[0], -0.27, NET[2]], j: 'net', t: 0.8, s: (a) => { a.paper(0.6); } },
  sack: { n: 8, p: [SACK[0], -0.56, SACK[2]], r: 0.40, d: [0.10, 0.45, 1], h: [[SACK[0], -0.74, SACK[2], 0.29], [SACK[0], -0.42, SACK[2], 0.13]], f: [SACK[0], -0.46, SACK[2]], t: 0.7, s: (a) => { a.scoop(0.9); } },
  needle: { n: 11, o: 'needle', p: [SCALE[0], -0.40, SCALE[2]], r: 0.33, d: [0.10, 0.28, 1], h: [[SCALE[0], -0.42, SCALE[2], 0.27], [SCALE[0], -0.82, SCALE[2], 0.31]], f: [SCALE[0], -0.10, SCALE[2]], s: (a) => { a.clink(0.5); setTimeout(() => a.clink(0.3), 240); } },
  basket: { n: 7, p: [-2.08, -0.14, -7.56], r: 0.36, d: [0.25, 0.62, 1], h: [[-2.08, -0.12, -7.56, 0.24], [-2.62, -0.45, -7.56, 0.42], [-2.1, -0.70, -7.56, 0.32], [-3.14, -0.70, -7.56, 0.32]], f: [-2.08, -0.16, -7.56], s: (a) => { a.bell(); } },
  lost: { n: 17, o: 'lost', p: [-1.28, 0.44, ZB], r: 0.33, d: [0.10, 0, 1], q: [LOST[0], LOST[1], LOST[2], LOST[3], ZB], f: [-1.28, 0.24, ZB + 0.05], s: (a) => { a.paper(1); } },
  meter: { n: 4, o: 'meter', p: [METER[0] + 0.15, 0.42, ZB + 0.06], r: 0.31, d: [-0.30, 0.04, 1], q: [METER[0], METER[0] + 0.31, METER[1], METER[1] + 0.43, ZB + 0.13], f: [METER[0] + 0.15, 0.36, ZB + 0.08], s: (a) => { a.unlatch(0.4); } },
  parcel: { n: 21, o: 'parcel', p: [PARCEL[0], -0.84, PARCEL[2]], r: 0.36, d: [-0.16, 0.72, 1], h: [[PARCEL[0], -0.90, PARCEL[2], 0.24]], f: [PARCEL[0], -0.90, PARCEL[2]], s: (a) => { a.paper(1.2); } },
  vend: { n: 15, p: [(VEND[0] + VEND[1]) / 2, 0.27, VEND[2]], r: 0.56, d: [-0.04, 0.02, 1], q: [VEND[0], VEND[1], GY, 0.93, VEND[2]], h: [-0.60, -0.05, 0.50].map((y) => [1.86, y, VEND[2] - 0.38, 0.45]), f: [1.86, -0.74, VEND[2] - 0.05] },
  lid: { n: 3, o: 'lid', p: [STOOL[0], -0.48, STOOL[2]], r: 0.24, d: [-0.10, 0.50, 1], h: [[STOOL[0], -0.60, STOOL[2], 0.23], [STOOL[0], -0.88, STOOL[2], 0.21]], f: [STOOL[0] - 0.045, -0.50, STOOL[2]], s: (a) => { a.clink(0.8); } },
  tomato: { n: 6, o: 'tomato', p: [4.47, 0.20, TOMATO[2]], g: [TOMATO[0] - 0.02, 0.22, TOMATO[2] + 0.08], r: 0.38, d: [0.02, 0.22, 1], h: [[-0.24, 0.32, 0.16], [0, 0.18, 0.21], [0.17, 0.34, 0.14], [0.34, 0.18, 0.21], [0.58, 0.32, 0.16]].map(([x, y, r]) => [TOMATO[0] + x, y, TOMATO[2], r]), f: [4.47, 0.16, TOMATO[2] + 0.02], t: 0.9, s: (a) => { a.paper(0.6); } },
  phone: { n: 10, gap: true, o: 'phone', p: [PHONE[0], 0.20, ZB + 0.12], r: 0.42, d: [-0.22, 0.12, 1], h: [[PHONE[0], 0.24, ZB + 0.14, 0.42]], q: [PHONE[0] - 0.33, PHONE[0] + 0.33, -0.37, 0.97, ZB + 0.38], f: [PHONE[0] + 0.095, -0.10, ZB + 0.20], s: (a) => { a.unlatch(0.3); } },

  door21: { p: [0, 0.18, ZB], r: 1.10, d: [0.04, 0.02, 1], q: [-0.74, 0.74, GY, 1.60, ZB], s: (a) => { a.knock([0, 0.42, 0.84], 0.8); }, t: 1.9 },
  mirror: { p: MIR.c, r: 0.36, d: MIR.n, h: [[...MIR.c, 0.34]] },
  rice: { p: [-5.07, 0.62, ZB], r: 1.10, d: [0, -0.02, 1], q: [-6.36, -3.78, GY, 2.10, ZB] },
  warm: { p: [4.50, 0.55, ZB], r: 0.62, d: [0, 0, 1], q: [3.92, 5.08, 0, 1.06, ZB] },
  ac: { p: [5.44, 1.52, ZB + 0.30], r: 0.42, d: [0, -0.30, 1], q: [5.14, 5.74, 1.28, 1.82, ZB + 0.36], a: (a) => { a.plop(0.010); setTimeout(() => a.plop(0.007), 900); } },
  gas: { p: [-7.94, -0.72, -7.67], r: 0.46, d: [0.25, 0.20, 1], h: [[-8.12, -7.66], [-7.76, -7.68]].flatMap(([x, z]) => [[x, -0.86, z, 0.20], [x, -0.54, z, 0.19]]), a: (a) => { a.clink(1); setTimeout(() => a.clink(0.5), 320); } },
  garage: { p: [6.47, 0.12, ZB], r: 0.70, d: [0, 0.02, 1], q: [5.95, 7.00, GY, 1.26, ZB], s: (a) => { a.knock([0, 0.16], 0.6); setTimeout(() => a.knock([0], 0.25), 700); }, t: 1.3 },
  cover: LID(false), cover2: LID(true),
  drain: { p: [7.5, GY, -4.6], r: 0.34, l: 0.20, d: [-0.85, 1, 0.12], h: DRAIN(7.5), a: (a) => { [0, 420, 700, 1250].forEach((t, i) => setTimeout(() => a.plop(0.011 - i * 0.002), t)); } }, drain2: { p: [-8.5, GY, -4.6], r: 0.34, l: 0.14, d: [0.85, 1, -0.12], h: DRAIN(-8.5), a: (a) => { [0, 420, 700, 1250].forEach((t, i) => setTimeout(() => a.plop(0.011 - i * 0.002), t)); } },
  news: { gap: true, p: [-1.24, -0.90, -7.62], r: 0.27, d: [0.10, 0.95, 1], h: [[-1.24, -0.95, -7.62, 0.22]], a: (a) => { a.paper(0.8); } },
  cats: { gap: true, p: [1.57, 0.32, ZB], r: 0.27, d: [0.06, 0, 1], q: [1.42, 1.72, 0.12, 0.52, ZB] },
  flyer: { gap: true, p: [-1.45, 0.40, ZB], r: 0.27, d: [0.06, 0, 1], q: [-1.60, -1.30, 0.20, 0.60, ZB] },
};
/* 碰一下就有反應，不用走過去 */
const TOUCH = {
  cat: { h: [[CAT[0], CAT[1] + 0.13, CAT[2], 0.145]] },
  lamp: { h: [[3.6, 3.54, -5.4, 0.30]] }, lamp2: { gap: true, h: [[0, 3.54, -5.4, 0.30]] },
  awning: { q: [-7.0, -3.9, 1.20, 1.66, -2.45] }, fern: { h: [[-7.22, -0.62, -2.18, 0.32], [-7.56, -0.46, -2.18, 0.19], [-6.88, -0.46, -2.18, 0.19]] },
  iron: { gap: true, q: [-4.70, -2.30, GY, 1.25, ZW] }, iron2: { gap: true, q: [1.70, 4.50, GY, 1.30, ZW] }, iron3: { gap: true, q: [2.50, 4.90, GY, 1.28, ZB] }, iron4: { gap: true, q: [-3.45, -2.60, GY, 1.05, ZB] },
  ...Object.fromEntries([[6.3, ZW, 0], [-3.0, ZW, 1], [-7.2, ZW, 3], [2.5, ZW, 2], [-5.1, ZB, 0], [0.05, ZB, 1], [4.6, ZB, 3], [-7.4, ZB, 2], [-2.3, ZB, 2], [2.4, ZB, 2], [6.6, ZB, 2]].map(([x, z, i], k) => ['up' + k, { q: [x - 0.52, x + 0.52, 2.9, 3.8, z], i }])),
};
// 每一樣食材的模型：中心離底多高、半徑（公尺）
export const SIZE = [0, [0.051, 0.070], [0.022, 0.085], [0.056, 0.078], [0.015, 0.085], [0.012, 0.070], [0.030, 0.085], [0.016, 0.083], [0.030, 0.085], [0.019, 0.080], [0.012, 0.070], [0.022, 0.085], [0.038, 0.090], [0.021, 0.075], [0.071, 0.085], [0.013, 0.076], [0.016, 0.085], [0.018, 0.085], [0.046, 0.080], [0.048, 0.082], [0.022, 0.076], [0.016, 0.068], [0.012, 0.092]];
/* 食材旁邊單獨的那幾塊：[第幾組, 從第幾個索引, 到哪裡（沒寫就是到最後）]。第一夜把散落的留在桌上（night.js 的 LOOSE），巷子裡食材是浮起來的，沒碰到別塊的都不跟著飄。
   洋蔥是掉在旁邊的那片皮，黑巧克力多一小塊 */
const LOOSE = { 4: [[1, 14640]], 8: [[1, 43944]], 12: [[1, 0]], 15: [[0, 10368, 11712], [0, 13920]], 16: [[1, 41184]], 17: [[0, 83655]], 22: [[1, 39240]] };
export const tidy = (n, parts) => (LOOSE[n] ? parts.flatMap((q, i) => { const keep = []; let a = 0; for (const [g, from, to = q.g.base] of LOOSE[n]) if (g === i) { keep.push([a, from]); a = to; } keep.push([a, q.g.base]); return keep.filter(([x, y]) => y > x).map(([x, y]) => ({ ...q, from: x, g: { ...q.g, base: y - x } })); }) : parts);
export const HIDDEN = Object.keys(L).filter((k) => L[k].n).sort((a, b) => L[a].n - L[b].n);

const taste = (text) => { const e = el('p', 'taste'); for (const s of text.match(/[^。]+。?/g)) e.append(lines('span', 'tasteline', s)); return e; };        // 前一句是它的好，後一句是太過的時候，各站一行
export function createThings(A) {
  const { W, S, X, st, to, snd, body, say, panel, sheet, reduced } = A, { cam } = W, Q = T.bag, found = new Set((A.read('localStorage', 'lane.found') || []).filter((n) => n >= 1 && n <= 22));
  let cur = null, busy = false, was = null, spin = null;
  const orgs = (t) => (t.gap ? S.blanks.map((b) => b.c) : S.mains), put = (p, o) => [p[0] + o, p[1], p[2]], next = (t, x = body.me.x) => orgs(t).reduce((a, o) => (Math.abs(o + (t.p?.[0] ?? 0) - x) < Math.abs(a + (t.p?.[0] ?? 0) - x) ? o : a), orgs(t)[0] ?? 0);

  /* ---------- 點到哪一樣 ---------- */
  const cast = (t, o, e, r, w = 0.012) => {
    let best = null; for (const [x, y, z, R] of t.h || []) { const c = v3.sub([x + o, y, z], e), k = v3.dot(c, r); if (k > 0.1 && v3.len(v3.sub(v3.mul(r, k), c)) < R + w * k && (best == null || k < best)) best = k; }
    if (t.q) { const [x0, x1, y0, y1, z] = t.q, k = (z - e[2]) / r[2], m = w * 0.8 * k; if (k > 0.1) { const x = e[0] + r[0] * k - o, y = e[1] + r[1] * k; if (x > x0 - m && x < x1 + m && y > y0 - m && y < y1 + m && (best == null || k < best)) best = k; } } return best;
  };
  // 手指比滑鼠粗：還沒找到的東西，點在旁邊一點點也算，不會被它後面的窗戶或牆搶走
  const LOOSE = A.phone ? 0.020 : 0.014, hidden = (k) => L[k]?.n && !found.has(L[k].n);
  function pick(r, far = 11) {
    let best = null, soft = null; const e = cam.eye; for (const set of [L, TOUCH]) for (const k in set) { const t = set[k]; for (const o of orgs(t)) { if (t.gap) { const b = S.blanks.find((q) => q.c === o), x = o + (t.p?.[0] ?? t.h?.[0][0] ?? (t.q[0] + t.q[1]) / 2); if (x < b.lo || x > b.hi) continue; } const d = cast(t, o, e, r); if (d != null && d < far && (!best || d < best.d)) best = { k, o, d, touch: set === TOUCH }; if (!hidden(k)) continue; const q = cast(t, o, e, r, LOOSE); if (q != null && q < far && (!soft || q < soft.d)) soft = { k, o, d: q }; } }
    return soft && !hidden(best?.k) && (!best || soft.d < best.d + 0.3) ? soft : best;
  }
  // 正在近看一樣東西：別的東西一樣點得到。點在它自己身上，或只點到它旁邊的背景，都算它（same）
  function at(r) {
    const hit = pick(r); if (!cur) return hit; const v = v3.sub(put(cur.at || cur.t.p, cur.o), cam.eye), k = v3.dot(v, r), beside = k > 0 && v3.len(v3.sub(v, v3.mul(r, k))) < (cur.ar || cur.t.r);
    if (hit && hit.k !== cur.k && (!beside || hit.d < v3.len(v) - 0.06 || hidden(hit.k) || TOUCH[hit.k]?.h)) return hit; return hit || beside ? { same: true } : null;
  }

  /* ---------- 靠近、打開、離開 ---------- */
  async function open(k, o = next(L[k])) {
    if (cur?.k === k) return again(); const t = L[k], hop = !!cur, x = t.p[0] + o, keep = hop ? was : { ...body.aim }, e = A.leave(true);
    // 退回巷子的時候站回原來的地方；一樣接一樣看，走遠了，就退到眼前這一樣的前面
    was = keep && Math.abs(keep.x - x) < (hop ? 1.4 : 9) ? keep : hop ? { x, y: EYE, z: -4.9, yaw: t.p[2] > -4.9 ? 0 : Math.PI, pitch: -0.05 } : null; cur = { k, t, o, done: false }; A.loop?.trail(t.p, o); root.classList.add('close');
    const q = body.closeup(put(t.p, o), t.d, t.r); q.self = k === 'mirror'; body.shot = q; torch(put(t.p, o), q, t.l || 0.08); if (t.n) food(t.n); if (!(await (Math.abs(q.x - body.me.x) > 13 ? body.jump(q) : body.go(q))) || e !== A.epoch || !cur) return;
    t.a?.(snd); if (t.n && found.has(t.n) && k !== 'vend') return act(true); show();
  }
  const root = document.getElementById('ui'), N = (k = cur.k) => T.things[k], back = () => link(T.ui.back, A.away), head = (tag, name) => [tag && el('p', 'tag', tag), el('h2', '', name)];
  function show() {
    const { k, t } = cur, w = N(); if (k === 'vend') return choose(); if (k === 'phone') snd.set('ring', 0, 0.1);
    panel(...head('', w.name), lines('p', '', w.line), w.verb && btn(w.verb, 'call', again), back());
  }
  const again = () => { if (cur && !busy && !cur.done && !body.walking) { if (cur.t.n || N().verb) act(false); } };
  async function act(seen) {
    if (!cur || busy || cur.k === 'vend') return; const c = cur, { k, t } = c, w = N(), e = A.epoch, gone = () => e !== A.epoch; busy = c.done = true; body.whole();
    if (t.o || t.j) S.jig[t.j || t.o] = st.t; t.s?.(snd); buzz(10); const sec = seen ? 0.6 : t.t || 0.95;
    await Promise.all([t.o && to(S.o, t.o, 1, sec, ease.io), k === 'plate' && to(S, 'plate', 180, 0.9, ease.back), k === 'window' && to(S, 'wipe', 1, sec, ease.io), !t.o && A.wait(sec)]); if (gone()) return;
    busy = false; if (k === 'phone' && !c.hung) return talk(); if (k === 'mail' && !c.read) return note();
    if (t.n) return reveal(seen ? '' : w.after); panel(...head('', w.name), lines('p', '', w.after || w.line), back());
  }

  /* ---------- 食材浮上來 ---------- */
  // 手上的一點光：在你和東西中間，偏右上
  const torch = (p, e, a) => { const c = Array.isArray(e) ? e : [e.x, e.y, e.z], m = v3.mix(p, c, 0.55); S.hand.p = v3.add(m, [(p[2] > c[2] ? -1 : 1) * 0.14, 0.18, 0]); to(S.hand, 'a', a, 0.9); };
  const bag = {}, food = (n) => (bag[n] ??= W.load('f' + n).then((p) => { W.sharpen(p.map((q) => q.tex)); return tidy(n, p); }).catch(() => { bag[n] = null; return null; }));
  async function reveal(more = '') {
    cur.next = cur.tap = null; cur.done = true; const { t, o } = cur, n = t.n, C = CARDS[n], e = A.epoch, fresh = !found.has(n), parts = await food(n); if (e !== A.epoch) return;
    const v = v3.sub(put(v3.add(cur.at || t.p, [0, t.dy || 0, 0]), o), cam.eye), d = v3.len(v), wide = body.wide(), tn = Math.tan(body.shot.fov * Math.PI / 360), k = clamp(SIZE[n][1] / (0.62 * tn * Math.min(wide ? 0.80 : 0.62, W.aspect * (wide ? 0.58 : 0.90))), 0.34, d * 0.80);
    if (S.food?.c) { const f = S.food; S.food = null; S.foods = [...S.foods, f]; to(f, 's', 0, 0.35).then(() => { S.foods = S.foods.filter((q) => q !== f); }); }
    if (parts) { const a = put(t.f, o), b = v3.mad(cam.eye, v3.norm(v), k); spin = { a, m: v3.add(v3.mix(a, b, 0.25), [0, 0.12, 0]), b, u: 0, ang: -30, n, lean: cam.eye[2] > b[2] ? 14 : -14 }; S.food = { parts, p: a, q: quat.id(), s: 0.001 }; const f = S.food; to(f, 's', 1, reduced ? 0.2 : 0.9, ease.back); to(spin, 'u', 1, reduced ? 0.2 : 1.25, ease.io); body.shot.d = k; torch(b, cam.eye, 0.17); S.glow = 0; to(S, 'glow', 1.5, reduced ? 0.2 : 1.1, ease.out).then(() => { if (S.food === f) to(S, 'glow', 0.7, 1.6); }); }
    if (fresh) { found.add(n); A.save('localStorage', 'lane.found', [...found]); snd.note(cardNote(n) - 12, 0.42); snd.note(cardNote(n), 0.34, 0.16); snd.note(cardNote(n) + 7, 0.22, 0.36); buzz([12, 60, 18]); chip(); } else snd.note(cardNote(n) - 12, 0.26);
    const all = fresh && found.size === 22, i = [...found].indexOf(n) + 1; document.getElementById('live').textContent = `${Q.found(i)}，${C.food}`;
    panel(...head(fresh ? Q.found(i) : Q.again, C.food), el('p', 'card', C.name), more && lines('p', 'more', more), taste(C.taste), fresh && i === 1 && lines('p', 'first', Q.first), btn(Q.keep, 'paper', () => { A.away(); if (all) setTimeout(full, 900); }));
  }
  const full = () => { const a = A.anchor(T.end.manual, A.links.manual, 'paper'); A.leaveTo(a); snd.chord([50, 57, 62, 66, 69], 0.34); panel(el('h2', '', Q.all[0]), lines('p', '', Q.all[1]), a, link(T.ui.back, A.away)); };

  /* ---------- 幾樣特別的 ---------- */
  const day = () => { const d = new Date(); return d.getFullYear() * 372 + d.getMonth() * 31 + d.getDate(); }, buzz = (v) => { if (!reduced) try { navigator.vibrate?.(v); } catch { /* 不支援震動就算了 */ } };
  // 信箱：先讀今天的紙條，後面還有東西
  function note() { const k = FIRST.knocks, w = N(), more = () => { if (!busy) { cur.read = true; reveal(); } }; cur.done = false; cur.next = more; snd.paper(0.8); panel(el('p', 'tag', w.note), lines('p', 'hand', k[day() % k.length]), btn(w.more, 'call', more), back()); }
  // 電話：每一圈說的話不一樣（loop.js）。掛回去以後，退幣口會掉東西
  function talk() { const w = N(), hang = async () => { if (busy) return; busy = true; const e = A.epoch; snd.clink(0.9); await to(S.o, 'phone', 0, 0.5); if (e !== A.epoch) return; cur.hung = true; if (found.has(10)) { busy = false; return A.away(); } S.jig.phone = st.t; for (let i = 0; i < 3; i++) setTimeout(() => snd.clink(0.5 - i * 0.12), 200 + i * 130); await A.wait(0.75); busy = false; if (e === A.epoch) reveal(w.after); }; cur.next = hang; cur.done = false; panel(el('p', 'tag', w.name), lines('p', 'hand', A.loop?.phone() ?? T.loop.phone[0]), btn(w.hang, 'call', hang)); }
  // 心情販賣機：選一個像今晚的，掉出來的那一罐，背面有一句話。上排是冰的，下排是溫的，按鈕也照櫥窗排成兩排；櫥窗裡的罐子也可以直接點
  const CAN = { h: 0.131, r: 0.0465, home: [1.86, -0.7895, VEND[2] - 0.066] }, bare = (s) => s.replace(/｜/g, ''), CX = (i) => 1.43 + (110 + 170 * i) * 0.86 / 900;
  function choose() {
    const w = N(), rows = [T.signs.feel, T.signs.warm].map((L, hot) => { const row = el('div', hot ? 'row moods warm' : 'row moods'); L.forEach((f, i) => { const b = el('button', 'chip', f); b.type = 'button'; b.onclick = () => drop(i, !!hot); row.append(b); }); return row; }); cur.done = false; cur.next = null; cur.tap = shelf; to(S.o, 'vend', 0, 0.4); hide(); to(S.hand, 'a', 0.08, 0.4); aimAt(cur.t.p, cur.t.r, cur.t.d); W.load('can').catch(() => {}); panel(el('h2', '', w.name), lines('p', '', w.line), ...rows, back());
  }
  // 點到櫥窗裡的哪一罐：罐子、價格條、按鈕都算
  function shelf(r) {
    const e = cam.eye, k = (VEND[2] - 0.05 - e[2]) / r[2], x = e[0] + r[0] * k - cur.o, y = e[1] + r[1] * k, i = [0, 1, 2, 3, 4].findIndex((q) => Math.abs(CX(q) - x) < 0.081), up = y > 0.215 && y < 0.62, low = y > -0.165 && y < 0.205; if (i < 0 || !(up || low)) return false;
    drop(S.flip > 0.5 ? 4 - i : i, low); return true;
  }
  async function drop(i, hot = false) {
    if (busy) return; busy = true; const w = N(), e = A.epoch, gone = () => e !== A.epoch, t = cur.t, line = (hot ? w.warm : w.cans)[i], ready = S.can(i, hot, line).catch(() => null); cur.tap = null; snd.ratchet(0.7); buzz(12); panel(); S.blink(); await A.wait(reduced ? 0.1 : 0.34); if (gone()) return;
    aimAt([1.86, -0.60, VEND[2]], 0.36, [-0.10, 0.18, 1]); await A.wait(0.55); if (gone()) return; snd.unlatch(0.8); buzz([20, 40, 30]); to(S.o, 'vend', 0.10, 0.07).then(() => !gone() && to(S.o, 'vend', 0, 0.12)); const [parts] = await Promise.all([ready, A.wait(0.42)]); if (gone()) return;
    // 門往裡掀開，罐子從後面滾到前面，晃一下才停
    if (parts) { spin = { can: true, a: put(CAN.home, cur.o), m: null, b: null, z: -0.125, u: 0, ang: 0, face: 0, yaw: 0, lean: 15 }; S.food = { parts, p: spin.a, q: quat.id(), s: 1, h: CAN.h }; S.glow = 0; const g = spin; A.wait(0.20).then(() => { snd.slide(0.35); to(g, 'z', 0, reduced ? 0.2 : 0.8, ease.back).then(() => !gone() && snd.clink(0.45)); }); }
    await to(S.o, 'vend', 1, 0.5, ease.out); if (gone()) return; if (parts) { await A.wait(0.75); if (gone()) return; lift(); await A.wait(reduced ? 0.3 : 1.75); if (gone()) return; spin.face = 180; cur.tap = turn; }
    busy = false; if (hot) snd.chord([62, 66, 69, 74], 0.15, 0.11); const more = !found.has(t.n); cur.next = () => (more ? reveal() : choose()); document.getElementById('live').textContent = bare(line);
    const [, from, say] = bare(line).match(/^(?:(.*?)：)?(.*)$/);        // 冒號前面放小字，那句話自己站兩行
    panel(el('p', 'tag', [(hot ? T.signs.warm : T.signs.feel)[i], from].filter(Boolean).join('・')), lines('p', 'hand quote', say), btn(more ? T.things.mail.more : w.other, 'call', () => cur.next()), back());
  }
  // 罐子浮到眼前，站直，正面朝你
  function lift() {
    const g = spin, v = v3.sub(put(cur.at, cur.o), cam.eye), tn = Math.tan(body.shot.fov * Math.PI / 360), k = clamp(CAN.h / (tn * (body.wide() ? 0.62 : 0.40)), 0.40, v3.len(v) * 0.80); g.b = v3.mad(cam.eye, v3.norm(v), k); g.m = v3.add(g.a, [0, 0.02, 0.30]); g.yaw = Math.atan2(cam.eye[0] - g.b[0], cam.eye[2] - g.b[2]) * 57.2958;
    snd.pick(1.2); to(g, 'u', 1, reduced ? 0.2 : 1.35, ease.io); body.shot.d = k; torch(g.b, cam.eye, 0.17); to(S, 'glow', 0.5, 1.2);
  }
  // 點罐子：轉到另一面。點旁邊：下一步
  function turn(r) { const g = spin, c = S.food?.c; if (!g?.can || !c) return false; const v = v3.sub(c, cam.eye), k = v3.dot(v, r); if (v3.len(v3.sub(v, v3.mul(r, k))) > CAN.h * 1.05) return false; g.face += 180; snd.clink(0.22); buzz(6); return true; }
  const aimAt = (p, r, d) => { Object.assign(cur, { at: p, ar: r, ad: d }); const q = body.closeup(put(p, cur.o), d, r); body.shot = q; body.go(q, 1.0); };

  /* ---------- 收起來 ---------- */
  const hide = () => { const f = S.food; if (!f) return; const g = spin; to(f, 's', 0, 0.3).then(() => { if (S.food === f) { S.food = null; if (spin === g) spin = null; } }); to(S, 'glow', 0, 0.3); };
  function close() { if (!cur) return null; const { t, k } = cur; cur = null; busy = false; hide(); to(S.hand, 'a', 0, 0.5); root.classList.remove('close'); if (t.o) to(S.o, t.o, 0, 0.8); if (k === 'vend') to(S.o, 'vend', 0, 0.5); if (k === 'window') to(S, 'wipe', 0, 6); if (k === 'plate') to(S, 'plate', 0, 0.9, ease.io); const w = was; was = null; body.shot = null; return w; }
  body.moved.add((d) => { if (cur) cur.o += d; if (was) was.x += d; if (spin) for (const q of ['a', 'm', 'b']) if (spin[q]) spin[q] = put(spin[q], d); for (const f of S.foods) if (f.c) f.c = put(f.c, d); });

  /* ---------- 碰一下 ---------- */
  function touch(k, o) {
    const w = T.touch, t = TOUCH[k], name = k.replace(/\d+$/, ''); if (k === 'cat') return A.cat(); if (name === 'lamp') { snd.buzz(0.25, 0.5); A.dim(); return say(w.lamp); }
    if (name === 'up') { snd.pick(0.8); return say(w.up[t.i]); } if (name === 'awning') { for (let i = 0; i < 5; i++) setTimeout(() => { snd.plop(0.004 + Math.random() * 0.006); S.splash(o - 6.6 + Math.random() * 2.4, -2.62, 1); }, i * 120); return say(w.awning); }
    if (name === 'iron') { snd.ratchet(0.5); setTimeout(() => snd.ratchet(0.3), 90); return say(w.iron); } if (name === 'fern') { snd.paper(0.5); return say(w.fern); }
  }

  /* ---------- 光點：靠近了，還沒找到的東西會亮一下 ---------- */
  const dots = Object.keys(L).filter((k) => L[k].n || k === 'mirror' || k === 'door21').map((k) => { const b = el('button', 'spot glint'); b.type = 'button'; b.append(el('i')); b.setAttribute('aria-label', T.things[k].name); b.tabIndex = -1; b.ariaHidden = 'true'; b.onclick = () => { if (!body.dragged) open(k, b.o); }; A.nav.append(b); return { b, k, t: L[k], on: false }; });
  dots.push((() => { const b = el('button', 'spot glint'); b.type = 'button'; b.append(el('i')); b.setAttribute('aria-label', T.gadgets.cat.label); b.tabIndex = -1; b.ariaHidden = 'true'; b.onclick = () => { if (!body.dragged) A.cat(); }; A.nav.append(b); return { b, k: 'cat', t: { p: [CAT[0], CAT[1] + 0.40, CAT[2]] }, on: false }; })());
  function frame(dt) {
    if (spin?.can && S.food) {                                                      // 罐子：先躺著滾，再站起來，轉過去的時候慢慢停
      const f = S.food, g = spin, u = g.u, lay = quat.mul(quat.euler(-42 + g.z / CAN.r * 57.2958, 0, 0), quat.euler(0, 0, -90)), a = v3.add(g.a, [0, 0, g.z]); g.ang += (g.face - g.ang) * (1 - Math.exp(-dt * (reduced ? 40 : 3.6))); const up = quat.mul(quat.euler(g.lean, 0, 0), quat.euler(0, g.ang + g.yaw + (reduced ? 0 : 5 * Math.sin(st.t * 0.75) * u), 0));
      f.q = quat.slerp(lay, up, ease.io(clamp((u - 0.18) / 0.74))); f.c = g.b ? v3.mix(v3.mix(a, g.m, u), v3.mix(g.m, g.b, u), u) : a; f.c[1] += 0.004 * Math.sin(st.t * 1.5) * u;
    } else if (spin && S.food) { const f = S.food, g = spin, u = g.u; g.ang += dt * (reduced ? 0 : 34); f.q = quat.mul(quat.euler(g.lean, 0, 0), quat.euler(0, g.ang, 0)); const c = v3.mix(v3.mix(g.a, g.m, u), v3.mix(g.m, g.b, u), u); c[1] += 0.004 * Math.sin(st.t * 1.5); f.p = v3.sub(c, quat.rot(f.q, [0, SIZE[g.n][0] * f.s, 0])); }
    for (const f of [S.food, ...S.foods]) if (f?.c) f.p = v3.sub(f.c, quat.rot(f.q, [0, f.h * f.s, 0]));       // 縮小的時候，中間那一點不動
    if (S.gaze && S.food && cur?.k === 'saucer') S.gaze = null;
    const e = cam.eye, near = [], close = cur || A.place, box = close && root.classList.contains('has-panel') ? A.act.getBoundingClientRect() : null;   // 近看的時候，附近的也亮著，可以直接過去；面板底下的就不用了
    for (const q of dots) { q.want = false; const free = body.on && !A.modal && q.k !== cur?.k && !(q.t.n && found.has(q.t.n)); if (!free) continue; const o = next(q.t), p = put(q.t.g || q.t.p, o), d = v3.len(v3.sub(p, e)); if (d > 4.3) continue; const c = m4.pt(cam.vp, p), x = (c[0] * 0.5 + 0.5) * innerWidth, y = (0.5 - c[1] * 0.5) * innerHeight; if (c[3] > 0 && x > 26 && x < innerWidth - 26 && y > 66 && y < innerHeight - (close ? 26 : 110) && !(box && x > box.left - 14 && x < box.right + 14 && y > box.top - 14 && y < box.bottom + 14)) near.push([d, q, x, y, o]); }
    near.sort((a, b) => a[0] - b[0]).slice(0, close ? 3 : 5).forEach(([, q, x, y, o]) => { q.want = true; q.b.o = o; q.b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`; });
    for (const q of dots) if (q.want !== q.on) { q.on = q.want; q.b.classList.toggle('on', q.on); q.b.tabIndex = q.on ? 0 : -1; q.b.ariaHidden = q.on ? null : 'true'; }
  }

  /* ---------- 材料清單 ---------- */
  const count = () => found.size, badge = document.getElementById('bag'), chip = () => { badge.hidden = !found.size; badge.textContent = `${found.size}／22`; badge.setAttribute('aria-label', Q.count(found.size)); badge.title = T.ui.bag; };
  function list() {
    const ul = el('ul', 'stock'); for (const k of HIDDEN) { const n = L[k].n, has = found.has(n), li = el('li', has ? 'has' : ''), b = has ? el('button') : el('div'); if (has) { b.type = 'button'; b.onclick = () => { A.shut(); open(k); }; } b.append(el('b', '', has ? CARDS[n].food : '　'), lines('span', '', has ? CARDS[n].name : T.things[k].hint)); li.append(b); ul.append(li); } A.sheet(Q.head, lines('p', '', Q.count(found.size)), ul);
  }
  badge.onclick = list; chip();
  const poke = (r) => { if (busy || (r && cur?.tap?.(r))) return; if (cur?.next) cur.next(); else again(); };
  return { get cur() { return cur; }, get busy() { return busy; }, found, pick, at, open, touch, again: poke, close, frame, list, count, L, resize() { if (cur) { const q = body.closeup(put(cur.at || cur.t.p, cur.o), cur.ad || cur.t.d, cur.ar || cur.t.r); if (S.food) q.d = body.shot.d; body.shot = q; body.go(q, 0.5); } } };
}
