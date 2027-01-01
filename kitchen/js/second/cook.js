/* 煮湯的人：站在爐子後面（第一夜你站的位置），面對門，低著頭，戴棒球帽和口罩。眼睛一直在帽簷後面，看不出是誰。
   stir 攪拌（1 在攪、0 停下來），listen 聽見你（0–1，帽簷抬一點、轉過來一點），nod 點一下頭，reach 左手往前伸（把紙條推過來、收回去）。
   只要改這幾個數字，動作會自己慢慢過去。 */
import { Node, quat, v3 } from '../world.js';

// 站的位置和轉身（模型裡臉朝 +z、右手在 -x，轉半圈就面對門）；後頸、右肩、左肩、手肘、手腕、湯勺都從腳邊量起
const AT = [0.493, 0, 0.585], TURN = quat.euler(0, 180, 0), BOW = 29, NECK = [0, 0.46, 0], SHOULDER = [-0.150, 0.360, 0.018], LEFT = [0.150, 0.360, 0.018], ELBOW = [-0.2733, 0.1949, 0.1956], WRIST = [-0.2711, 0.2591, 0.4331], HOLD = [-0.0520, 0.1050, 0.5800], ROUND = 0.020;      // ROUND：勺子繞的圈有多大
const FROM = v3.norm([-0.075, 0.25, 0]), LEAN = v3.norm([-0.6133, 0.7193, -0.3261]);                                                                       // 模型裡勺柄的方向、握著的方向
const fromTo = (a, b) => { const c = v3.cross(a, b), l = v3.len(c); return l < 1e-7 ? quat.id() : quat.axis(v3.mul(c, 1 / l), Math.atan2(l, v3.dot(a, b)) * 180 / Math.PI); }, LADLE = fromTo(FROM, LEAN);
/* 手臂：上臂、前臂兩段。手腕移到哪裡，手肘自己彎到對的位置 */
const UP = v3.sub(ELBOW, SHOULDER), FORE = v3.sub(WRIST, ELBOW), LU = v3.len(UP), LF = v3.len(FORE), U0 = v3.norm(UP), F0 = v3.norm(FORE), POLE = (() => { const d = v3.norm(v3.sub(WRIST, SHOULDER)); return v3.norm(v3.sub(UP, v3.mul(d, v3.dot(UP, d)))); })();
function bend(off) {
  const w = v3.add(WRIST, off), d = v3.sub(w, SHOULDER), l = Math.min(v3.len(d), (LU + LF) * 0.995), n = v3.norm(d), x = (LU * LU - LF * LF + l * l) / (2 * l), p = v3.norm(v3.sub(POLE, v3.mul(n, v3.dot(POLE, n)))), up = v3.add(v3.mul(n, x), v3.mul(p, Math.sqrt(Math.max(0, LU * LU - x * x)))), elbow = v3.add(SHOULDER, up);
  const a = fromTo(U0, v3.norm(up)), b = quat.mul(fromTo(quat.rot(a, F0), v3.norm(v3.sub(w, elbow))), a); return { a, b, elbow, hold: v3.add(elbow, quat.rot(b, v3.sub(HOLD, ELBOW))) };
}
// 要讓勺子在湯裡平平地繞圈，手腕該怎麼動（先量手腕往三個方向各動一點，勺子會到哪裡，再反過來算）
const SOLVE = (() => {
  const e = 0.004, m = [0, 1, 2].map((k) => { const o = [0, 0, 0]; o[k] = e; const p = bend(o).hold; o[k] = -e; return v3.mul(v3.sub(p, bend(o).hold), 0.5 / e); }), [a, b, c] = m, k = 1 / v3.dot(a, v3.cross(b, c)), r = [v3.cross(b, c), v3.cross(c, a), v3.cross(a, b)].map((v) => v3.mul(v, k));
  return (v) => r.map((q) => v3.dot(q, v));
})();
// 繞著一個點轉
const put = (p) => v3.add(AT, quat.rot(TURN, p)), about = (n, pivot, q, at = pivot) => { n.q = quat.mul(TURN, q); n.pos = put(v3.sub(at, quat.rot(q, pivot))); };

export async function createCook(W, { reduced = false, onStir = () => {} } = {}) {
  // 兩隻手在門外隔著玻璃看不清楚，標題出來以後才在背景載入（more），開門前會等它。sb：東西自己的影子要離開多少（world.js 的 TUNE），衣服的影子已經畫在圖裡，不用
  const part = (parts = []) => Object.assign(new Node({ parts, pos: [...AT], q: TURN }), { sb: 0 }), pic = async (u) => { for (const s of [1, 3]) try { return await W.G.loadImage(u); } catch { await new Promise((r) => setTimeout(r, s * 1000)); } return W.G.loadImage(u); }, [shade, ...models] = await Promise.all([pic('./assets/t/dress_b.jpg'), ...['cookf', 'cookarm', 'cookfhead'].map(W.load)]), [body, arm, head] = models.map(part), fore = part(), hand = part(); let rest = null;
  W.dress = W.G.texImage(shade, { wrap: false });                                                       // 衣服的影子，用法在 room.js
  const over = (n, base) => { const at = Node.prototype.world; n.world = () => Object.assign(at.call(n), { under: at.call(base) }); }; over(arm, body); over(fore, arm); over(hand, body);      // 袖子靠肩膀、手肘的地方跟著上一節走
  head.cast = false;                                                                              // 燈的影子只算到胸口的高度，頭的影子會在肩膀上切出一條硬線，所以不算
  let amp = 0, ear = 0, far = 0, a = 0, t = 0, dip = 0;
  // 鏡頭裡看不到的時候（看碟子、翻食譜）就不畫，手機比較不會熱
  const BOXES = [[[0.21, 0, 0.32], [0.78, 0.72, 0.83]], [[0.21, 0, -0.03], [0.80, 0.46, 0.60]]], hides = ([lo, hi]) => {               // 上半身、兩隻手；腳被檯面擋著，不用看
    const m = W.cam.vp, out = [0, 0, 0, 0, 0]; for (let i = 0; i < 8; i++) { const x = (i & 1 ? hi : lo)[0], y = (i & 2 ? hi : lo)[1], z = (i & 4 ? hi : lo)[2], [a, b, w] = [0, 1, 3].map((r) => m[r] * x + m[r + 4] * y + m[r + 8] * z + m[r + 12]), e = w * 1.05; if (a < -e) out[0]++; if (a > e) out[1]++; if (b < -e) out[2]++; if (b > e) out[3]++; if (w <= 0) out[4]++; } return out.includes(8);
  }, all = [body, arm, fore, hand, head], see = () => { const v = !BOXES.every(hides); for (const n of all) n.on = v; };
  const C = {
    stir: 1, listen: 0, reach: 0, body, arm, fore, hand, head, get amp() { return amp; },
    enter() { W.extras.push(...all); W.after.add(see); Object.assign(W.nodes.ladle, { on: true, parent: null, s: 1.22 }); amp = C.stir; ear = C.listen; far = C.reach = 0; C.step(0); },
    more() { return rest ??= Promise.all([['cookfore', fore], ['cookhand', hand]].map(async ([n, o]) => { o.parts = await W.load(n); })); },
    nod() { dip = 1; },
    step(dt) {
      t += dt; const k = (v) => 1 - Math.exp(-dt * v), was = Math.sin(a); amp += (C.stir - amp) * k(3.2); ear += (C.listen - ear) * k(2.6); far += (C.reach - far) * k(4); dip = Math.max(0, dip - dt * 1.5);
      a += dt * 2.5 * amp; if (dt && Math.sign(Math.sin(a)) !== Math.sign(was)) onStir(amp);
      const w = reduced ? 0 : 1, r = ROUND * amp, m = bend(SOLVE([r * Math.cos(a), 0, r * Math.sin(a)])); about(arm, SHOULDER, m.a); about(fore, ELBOW, m.b, m.elbow);
      W.nodes.ladle.pos = put(m.hold); W.nodes.ladle.q = quat.mul(TURN, quat.mul(m.b, LADLE)); about(hand, LEFT, quat.euler(-7 * far, 2 * far, 0));
      about(head, NECK, quat.euler(BOW + 1.1 * w * Math.sin(t * 0.9) + 5 * Math.sin(dip * Math.PI) - 5 * ear, 4 + 9 * ear + 0.8 * w * Math.sin(t * 0.53), 3 * ear + 0.5 * w * Math.sin(a + 1) * amp));
      const s = W.st.soup; s.spin = 0.9 * amp; s.wind = Math.min(s.wind, 0.8);                          // 攪再久，湯面的紋路也不會越繞越細
    },
  };
  return C;
}
