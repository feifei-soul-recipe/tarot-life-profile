/* 走不出去的巷子。走到底又回到 22 號，一圈一種感覺：
     累    越走，前面那盞燈退得越遠。停下來，什麼都不按，門會自己靠過來。
     迷惘  招牌的字全是反的。把手機（或畫面）倒過來，水裡的巷子才是正的。
     轉身  前面一直有個撐傘的人，追不上；那個人停下來的地方，你都停過。出口在背後。
   stage：0 還不知道、1 累、2 迷惘、3 轉身、9 走出去過了。on：這一圈的怪事開始了。
   文字在 story.js 的 loop；每一圈都有只用手指的過法，三扇門從頭到尾都進得去。 */
import { clamp, mix, smooth, ease } from '../world.js';
import { M0, M1, UNIT, ZW } from './shape.js';
import { CARDS } from '../cards.js';
import { T } from './story.js';
import { ending } from './ending.js';

const DOOR = 0.06, KEY = 'lane.loop', PI = Math.PI, mod = (a, b) => ((a % b) + b) % b, wrap = (a) => a - Math.round(a / PI / 2) * PI * 2;
// 沒有停下來看過什麼的話，那個人就停在這幾個地方
const SPARE = [{ x: -2.6, yaw: 0 }, { x: 1.86, yaw: PI }, { x: 4.9, yaw: 0 }];

export function createLoop(A) {
  const { W, S, X, st, to, snd, body, say } = A, L = T.loop, { me } = body, him = S.him, ui = document.getElementById('ui');
  let stage = 0, on = false, way = 1, px = me.x, gap = 0, lap = false, run = 0, clock = 0, wait = 0, ringAt = 0, script = null; const told = new Set(), trail = [];
  let ride = null, flip = null, H = null, out = null;
  const save = () => A.save('sessionStorage', KEY, { stage });

  /* ---------- 說話：一句一句，不要疊在一起；有面板的時候先等一下 ---------- */
  const line = (t, sec = 4.2, who) => { say(t, sec, who); wait = st.t + sec + 0.6; };
  const tell = (id, t, sec, who) => { if (told.has(id) || st.t < wait || !A.free) return false; told.add(id); line(t, sec, who); return true; };
  // 一串話：[文字, 秒數, 說話的人或要做的事]
  const play = (list) => { script = list.map((q) => (Array.isArray(q) ? q : [q])); };
  const rain = (v, sec) => { to(X, 'rain', v, sec); snd.set('rain', v, sec); };

  /* ---------- 那個人怎麼走：want 是想走多快，face 是想朝哪裡 ----------
     慢慢加速、慢慢停；身體朝著走的方向，要轉彎就一邊走一邊轉。腳怎麼踏在 gait.js */
  const put = (x, z, yaw) => { Object.assign(him, { x, z, yaw, v: 0, push: 0, spin: 0 }); him.w.stand(x, z, yaw); };
  function stroll(dt, want, face, most = 1.2) {
    const e = wrap(face - him.yaw); him.spin += (clamp(e, -0.9, 0.9) * 22 - him.spin * 9.4) * dt; him.yaw += him.spin * dt;
    him.push += (clamp((want * Math.max(0, Math.cos(e)) - him.v) * 3, -1.7, most) - him.push) * (1 - Math.exp(-dt * 7)); him.v = Math.max(0, him.v + him.push * dt); him.x -= Math.sin(him.yaw) * him.v * dt; him.z += Math.cos(him.yaw) * him.v * dt;
  }

  /* ---------- 累：前面的燈一直退 ---------- */
  // 往前走 dx，前面那一段有門的巷子就跟著退；離得很近的那一段不動，隨時可以走回去
  function stretch(dx) {
    const g = S.ring, x = me.x, d = Math.sign(dx), n = Math.abs(dx), k = (a) => (a < 8 ? 0 : 1.12 * clamp((21 - a) / 4)), slide = (r, a) => { const p = n * k(a); if (!p) return; r.len += p; r.ph = mod(r.ph - p, UNIT); S.shift(-d * p); };
    if (d > 0) { if (x > M1) g.L.len += n * k(M1 + g.L.len - x); else slide(g.R, M0 - x); } else if (x < M0) g.R.len += n * k(x - M0 + g.R.len); else slide(g.L, x - M1);
    // 走過的路不用一直留著：後面那一段離得夠遠，就收掉一節
    if (d > 0 && x < M0 && x - M0 + g.R.len > 32) g.R.len -= UNIT; if (d < 0 && x > M1 && M1 + g.L.len - x > 32) g.L.len -= UNIT;
  }
  const ahead = () => (way > 0 ? (me.x > DOOR ? S.mains[1] : 0) : me.x < DOOR ? S.mains[2] : 0) + DOOR;
  function tired(dt, dx) {
    const gone = me.x > M1 || me.x < M0;
    if (ride) {
      const d = (ahead() - me.x) * way, push = body.push; if (push) ride.held += dt; else ride.held = 0; if (push && tell('ridden', L.ridden, 3)) ride.v *= 0.2; ride.v += ((push ? 0 : clamp(d * 0.42 - 1.2, 0.5, 3.3)) - ride.v) * (1 - Math.exp(-dt * (push ? 5 : 1.1)));
      if (ride.held > 1.6) { ride = null; body.ride = false; rain(1, 2); return; } body.slideBy(way * ride.v * dt); if (d < 4.4) arrive(); return;
    }
    if (!gone) return; if (A.free && Math.abs(dx) > 1e-4) { stretch(dx); run += Math.abs(dx); }
    [[5, 0], [15, 1], [26, 2], [38, 3], [50, 4]].forEach(([m, i]) => { if (run > m && run < m + 14) tell('tired' + i, L.tired[i], 3.8); }); if (run > 66) { told.delete('tired4'); run = 40; } body.heavy += (clamp((run - 14) / 30) - body.heavy) * (1 - Math.exp(-dt * 0.8)); snd.set('heart', 0.30 * body.heavy * (body.still > 1.5 ? 0.4 : 1), 0.6);
    if (run > 12 && A.free) { if (body.still > 1.3 && X.rain > 0.95) rain(0.45, 2.4); if (body.still > 2.2) tell('rest', L.rest, 2.6); if (body.still > 4.2) { ride = { v: 0, held: 0 }; body.ride = true; wait = 0; line(L.ride, 4); snd.note(50, 0.30); snd.note(57, 0.24, 0.5); to(body, 'heavy', 0, 2); snd.set('heart', 0, 2); if (A.reduced) arrive(true); } else if (body.still < 0.2 && X.rain < 0.6) rain(1, 2); }
  }
  async function arrive(now) {
    const x = ahead(); ride = null; stage = 2; on = false; lap = false; gap = 0; save(); told.delete('ridden'); const p = { x: x + way * -0.25, y: 0.5, z: W.aspect < 0.8 ? -5.1 : -4.7, yaw: 0, pitch: -0.05 }; now ? await body.jump(p) : await body.go(p, 3.6); body.ride = false; body.heavy = 0; rain(1, 5);
    snd.chord([50, 57, 62, 66], 0.30, 0.16); play([[CARDS[8].teaser, 6.5, CARDS[8].name], [L.next, 4]]);
  }

  /* ---------- 迷惘：字都反了，水裡才是正的 ---------- */
  function begin2() {
    on = true; clock = 0; flip = { hold: 0, done: false }; rain(0, 3); to(S, 'mir', 1, 4); to(st, 'exposure', 1.85, 4); body.keep = body.angle; A.dim(() => { S.flip = 1; ui.classList.add('mirrored'); }); Object.assign(him, { on: true, under: true, a: 0 }); put(me.x + body.fwd[0] * 5, -5, body.yaw); ['lost0', 'lost1', 'lost2', 'lost3', 'lost4', 'lostP'].forEach((k) => told.delete(k));
  }
  const upside = () => body.inv || Math.cos(body.roll) < -0.85;
  function lost(dt) {
    // 水裡那個人走在你前面；你轉到別的方向，那個人就淡掉，在新的前面出現
    const f = body.fwd, l = Math.hypot(f[0], f[2]) || 1, tx = me.x + f[0] / l * 5.2, tz = clamp(me.z + f[2] / l * 5.2, -7.0, -2.8), ex = tx - him.x, ez = tz - him.z, far = Math.hypot(ex, ez);
    if (far > 3.6) flip.hide = true; if (far > 0.9) flip.go = true; else if (far < 0.35) flip.go = false; him.a = clamp(him.a + (flip.hide ? -dt / 0.5 : dt / 0.9)); if (flip.hide && him.a === 0) { flip.hide = false; put(tx, tz, body.yaw); }
    stroll(dt, flip.go ? Math.min(2.1, far * 1.15) : 0, flip.go ? Math.atan2(-ex, ez) : body.yaw);
    if (flip.done) { if (!upside() && !flip.back) { flip.back = true; settle(); } return; }
    if (A.free) clock += dt; L.lost.forEach((t, i) => { if (clock > [1.6, 7, 15, 23, 33][i]) tell('lost' + i, t, 4.4); }); if (clock > 41 && body.felt) tell('lostP', L.lostPhone, 6); if (clock > (body.felt ? 36 : 21) && !flip.offered) { flip.offered = true; A.offer(L.flip, turnOver); }
    flip.hold = upside() && f[1] < 0.22 ? flip.hold + dt : 0; if (flip.hold > 1.0) right();
  }
  const turnOver = () => { A.offer(); snd.slide(0.7); to(body, 'over', PI, A.reduced ? 0.3 : 1.9, ease.io); if (body.aim.pitch > -0.18) body.go({ pitch: -0.24 }, 1.6); };
  function right() {
    flip.done = true; A.offer(); script = null; A.dim(() => { S.flip = 0; ui.classList.remove('mirrored'); }); snd.chord([50, 57, 61, 66, 69], 0.32, 0.14); line(CARDS[21].teaser, 6, CARDS[21].name); play([[() => { if (body.over) to(body, 'over', 0, A.reduced ? 0.3 : 2.0, ease.io); else if (body.inv) line(L.upright, 5); }]]);
  }
  function settle() { stage = 3; on = false; gap = 0; save(); body.keep = null; to(S, 'mir', 0, 3); to(st, 'exposure', 1.35, 4); to(him, 'a', 0, 1.2).then(() => { if (stage === 3 && !H) him.on = him.under = false; }); rain(0.7, 6); }

  /* ---------- 轉身：前面那個人，和背後的光 ---------- */
  function begin3() { on = true; clock = 0; H = { go: false, pace: 0, look: 0, stop: null, used: new Set(), n: 0, lx: null, chase: 0, back: 0 }; Object.assign(him, { on: true, under: false, a: 0 }); put(me.x + way * 12, -5.0, -way * PI / 2); to(him, 'a', 1, 2.5); }
  function follow(dt, dx) {
    const d = (him.x - me.x) * way, stops = trail.length > 1 ? trail : [...trail, ...SPARE], org = S.org(him.x), lx = him.x - org, brake = lx + way * him.v * him.v / 2.6; if (A.free) clock += dt; H.pace += (dx * way / Math.max(dt, 1e-3) - H.pace) * (1 - Math.exp(-dt * 5)); H.chase += Math.max(0, dx * way); H.back += Math.max(0, -dx * way);
    // 走到你停過的地方，那個人也會停下來看一看；你一靠近就走。brake：現在開始停，會停在哪裡
    if (!H.look && H.lx != null && Math.abs(brake - H.lx) < 1 && !out) { const s = stops.find((q) => !H.used.has(q) && (q.x - H.lx) * (q.x - brake) <= 0); if (s && d < 13) { H.used.add(s); H.stop = s; H.look = 5.4; } } H.lx = brake;
    if (H.look) { H.look = Math.max(0, H.look - dt); if (H.look < 4.4 && !H.said) { H.said = true; tell('stop' + H.n, L.stops[Math.min(2, H.n)], 4); H.n++; } if (d < 5.2 || !H.look) { H.look = 0; H.said = false; H.stop = null; } }
    // 你走近了，那個人才走；離得越近，那個人走得越快，你的腳越重：一直差那幾步
    if (d < 10.5) H.go = true; else if (d > 12.6) H.go = false; const want = H.look || !H.go ? 0 : Math.max(mix(0.95, 1.62, smooth(10.5, 5.2, d)), d < 5 ? Math.min(3, H.pace * 1.05 + (5 - d) * 0.6) : 0); body.heavy += ((out && out.faced ? 0 : 0.9 * smooth(9, 5.5, Math.abs(d))) - body.heavy) * (1 - Math.exp(-dt * 1.6));
    const side = Math.max(0.3, Math.abs(d) * Math.min(0.30, W.aspect * 0.36)), next = H.stop || stops.find((q) => !H.used.has(q) && (q.x - lx) * way > 0 && (q.x - lx) * way < 3), z = next ? (next.yaw ? -5.6 : -4.3) : -4.95 + 0.25 * Math.sin(him.x * 0.5);   // 直的手機看不寬，那個人不要走到畫面外面
    stroll(dt, want, H.look && him.v < 0.35 ? H.stop.yaw : way * (clamp((clamp(z, me.z - side, me.z + side) - him.z) * 0.5, -0.45, 0.45) - PI / 2), d < 5 ? 2.2 : 1.2);
    if (!out) { L.him.forEach((t, i) => { if (clock > [1.8, 6.5, 16][i] && (i < 2 || H.chase > 8)) tell('him' + i, t, 4); }); if ((H.n >= 2 && H.chase > 18) || H.chase > 44 || clock > 70 || H.back > 3.5) shine(H.back > 3.5); }
  }
  // 巷口的光：你往前走，它就跟在背後。轉過身，它才停下來等你
  function shine(near) { out = { t: 0, faced: false }; S.exit.x = me.x - way * (near ? 10 : 13); to(S.exit, 'a', 1, 5); to(S, 'sha', 0.9, 5); }
  function light(dt) {
    out.t += dt; const f = body.fwd[0] * -way / (Math.hypot(body.fwd[0], body.fwd[2]) || 1), d = Math.abs(S.exit.x - me.x); if (!out.faced) S.exit.x = me.x - way * Math.max(d > 13 ? 13 : d, 9);
    if (!out.faced && f > 0.5 && out.t > 1.2) { out.faced = true; to(him, 'a', 0, 2); rain(0.25, 5); snd.note(62, 0.3); snd.note(69, 0.24, 0.4); if (!told.has('turned')) { told.add('turned'); line(L.turned, 4.5); } }
    if (out.faced && f < -0.3 && d > 16) out.faced = false; if (!out.faced) L.light.forEach((t, i) => { if (out.t > [3, 11, 20][i]) tell('light' + i, t, 4); });
    if (out.faced && d < 2.7 && A.free) finish();
  }
  async function finish() { const o = out, w = -way; out = null; on = false; stage = 9; save(); A.save('localStorage', 'lane.done', 1); script = null; him.on = false; H = null; body.ride = true; await ending(A, w); if (o) calm(true); }

  /* ---------- 恢復原狀 ---------- */
  function calm(dawn) { ride = flip = H = out = script = null; on = false; body.ride = false; body.heavy = 0; body.keep = null; to(body, 'over', 0, 0.3); S.flip = 0; ui.classList.remove('mirrored'); to(S, 'mir', 0, 1); to(st, 'exposure', 1.35, 1); him.on = him.under = false; to(S.exit, 'a', 0, 1); to(S, 'sha', 0, 1); snd.set('heart', 0, 1); rain(dawn ? 0 : 1, 2); to(S, 'dawn', dawn ? 0.7 : 0, 2); A.offer(); }
  function restart() { calm(false); stage = 0; run = gap = 0; lap = false; told.clear(); trail.length = 0; save(); }

  // 整條巷子換原點的時候：走過空巷才算一圈
  body.moved.add((d) => { px += d; if (Math.abs(d) > 20) { if (gap > 4.5) lap = true; gap = 0; } });

  function frame(dt) {
    const dx = clamp(me.x - px, -0.6, 0.6), moved = Math.abs(me.x - px) < 0.7 ? dx : 0; px = me.x; const walking = body.walking && !body.shot && !A.place && !ride; if (walking && Math.abs(moved) / Math.max(dt, 1e-3) > 0.35 && !out) { const w = Math.sign(moved); if (!(stage === 3 && on)) way = w; }
    const gone = me.x > M1 || me.x < M0; if (gone) gap += Math.abs(moved);
    if (script && script.length && A.free && st.t > wait) { const [t, sec, who] = script.shift(); typeof t === 'function' ? t() : line(t, sec, who); }
    if (stage === 0) { if (lap && Math.abs(me.x - DOOR) < 5.6 && A.free) { stage = 1; lap = false; run = 0; save(); wait = 0; play([[L.again[0], 3.2], [L.again[1], 3.6], [L.again[2], 4]]); } else if (!lap && body.on && A.free && st.t > 110 && !gone) tell('more', L.more, 4.5); }
    else if (stage === 1) tired(dt, moved);
    else if (stage === 2) { if (!on && lap) { lap = false; begin2(); } if (on) lost(dt); }
    else if (stage === 3) { if (!on && A.free && Math.abs(moved) > 1e-3 && (gap > 1 || Math.abs(body.fwd[0]) > 0.6)) begin3(); if (on && H) follow(dt, moved); if (on && out) light(dt); }
    // 空巷的電話：走了一陣子還沒想到，它就會響
    if (st.t > ringAt && A.free && ((stage === 1 && run > 18 && !ride) || (stage === 2 && on && !flip.done && clock > 18) || (stage === 3 && on && !out && H.chase > 14))) { const b = S.blanks.map((q) => Math.abs(q.c + 0.58 - me.x)).sort((p, q) => p - q)[0] ?? 99; if (b < 9) { S.jig.ring = st.t; snd.ring(clamp(1.15 - b / 9, 0.15, 1)); ringAt = st.t + 3.4; } }
    // 你停下來看過的地方
    if (stage < 3 && body.on && A.free && !gone && body.still > 2.6 && body.still < 2.7 + dt) mark(me.x, Math.cos(body.yaw) > 0 ? 0 : PI);
  }
  const mark = (x, yaw) => { if (trail.length < 8 && !trail.some((q) => Math.abs(q.x - x) < 1.2)) trail.push({ x, yaw }); };
  { const v = A.read('sessionStorage', KEY)?.stage; stage = [1, 2, 3, 9].includes(v) ? v : 0; if (stage === 9) { S.dawn = 0.7; X.rain = 0; } }
  return { frame, restart, trail: (p, o) => { if (stage < 3 && p[0] > M0 && p[0] < M1 && S.mains.includes(o)) mark(p[0], p[2] > -4.9 ? 0 : PI); }, phone: () => L.phone[stage === 9 ? 4 : stage === 2 && !on ? 0 : stage], get stage() { return stage; }, get wet() { return stage !== 9; }, get debug() { return { stage, on, way, gap, lap, run, clock, ride, flip, H, out, trail, told: [...told] }; }, set(v) { stage = v; on = false; gap = 0; lap = false; } };
}
