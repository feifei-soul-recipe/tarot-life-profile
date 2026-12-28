/* 玩家的身體：站在哪裡、看哪裡、怎麼走。
   手指、滑鼠、鍵盤、手機的方向，都在這裡換成同一件事：aim 是要去的樣子，me 慢慢跟上。
   往前走有好幾種：兩指放大、按住畫面、「往前走」、滾輪、鍵盤，走起來都算同一種走路。
   單位是公尺和弧度。yaw 往右轉是正的，沒有上限，可以一直轉圈；面向 22 號是 0。 */
import { v3, m4, clamp, mix, smooth, ease } from '../world.js';
import { ZW, ZB, GY } from './shape.js';

export const EYE = 0.50;
const TAU = Math.PI * 2, D2R = Math.PI / 180, UP = [0, 1, 0], LOW = -1.22, HIGH = 0.98, PACE = 1.95, RUSH = 3.2, NEAR = [-6.85, -2.95];
const wrapPi = (a) => a - Math.round(a / TAU) * TAU;

export function createBody(W, S, { snd, reduced, phone, root, act }) {
  const { cam, st } = W, me = { x: 0, y: EYE, z: -6.7, yaw: 0, pitch: 0 }, aim = { ...me }, keys = new Set(), mouse = { x: 0, y: 0 }, nod = { yaw: 0, pitch: 0 }, gyro = { yaw: 0, pitch: 0, h: null, p: 0, q: 0 };
  let walk = null, drag = null, legs = 0, pace = 0, surge = 0, torso = me.yaw, twist = 0, spin = 0, side = 0, lift = 0, fov = 0, neck = 1, tn = 0.5, fwd = [0, 0, 1], wheel = 0, jumps = 0, turned = 0, focus = 4, ap = 0.10;
  // 兩指放大。reach：還要往前幾公尺；veer：往畫面中間的哪一邊；zoom：放大幾倍（zm 慢慢跟上），pin：放大的時候哪一點不動；G：這一次的手勢，from：手勢開始的時候看著哪裡；home：這樣東西本來是從哪個方向看的；back：正要轉回那個方向。auto：按一下「往前走」，就一直走
  let reach = 0, veer = 0, zoom = 1, zm = 1, pin = null, zy = 0, G = null, from = null, home = null, back = null, seen = null, auto = false, stuck = 0, hurry = 1;
  /* on：可以操作了；shot：正在靠近看一樣東西；slow：站在門前（手機轉得多，畫面只動一點）；ride：巷子自己在動，腳先不算；
     heavy：腳有多重；still：停了幾秒；far：一共走了幾公尺；roll：世界轉了多少，是 over（按鈕轉的）加上 turn（手機倒過來、系統又自己轉了畫面，補回去的）；inv：手機倒過來拿；keep：從哪個方向算起；lock：有事情要先回答，手勢先不算；
     aimed、spot、back、leave 由 main.js 接：這一點按下去會做什麼、兩指放大會過去哪裡、退回巷子、離開 */
  const B = { me, aim, on: false, shot: null, slow: false, ride: false, heavy: 0, still: 0, far: 0, push: 0, over: 0, turn: 0, roll: 0, inv: false, focus: 0, keep: null, felt: false, lock: false, aimed() {}, spot() {}, back() {}, leave() {}, halt() {}, moved: new Set() };
  const angle = () => (((screen.orientation?.angle ?? window.orientation ?? 0) % 360) + 360) % 360, wide = () => innerWidth >= 720 && innerWidth > innerHeight * 1.1, tall = () => W.aspect < 0.8;

  /* ---------- 走到某個地方、直接換到某個地方 ---------- */
  const near = (yaw, to = aim.yaw) => yaw + Math.round((to - yaw) / TAU) * TAU;                          // 同一個方向，挑轉得比較少的那一邊
  const stop = () => { if (walk) { const w = walk; walk = null; w.ok(false); } }, rest = () => { stop(); reach = pace = spin = 0; zoom = 1; pin = back = null; B.halt(); }, note = (o) => { home = B.shot || B.slow ? { yaw: o.yaw, pitch: o.pitch } : null; };
  B.go = (part, dur) => {
    const b = { ...aim, ...part }; b.yaw = near(b.yaw); const len = Math.hypot(b.x - aim.x, b.z - aim.z), turn = Math.abs(b.yaw - aim.yaw); rest(); note(b);
    return new Promise((ok) => { walk = { a: { ...aim }, b, t: 0, dur: reduced ? 0.5 : dur ?? clamp(0.9 + len * 0.40 + turn * 0.28, 1.0, 4.4) * hurry, run: hurry < 1 ? ease.out : ease.io, ok }; });
  };
  B.cut = (part) => { rest(); Object.assign(aim, part); aim.yaw = near(aim.yaw, me.yaw); Object.assign(me, aim); note(aim); };
  B.whole = () => { zoom = 1; pin = null; if (home && !walk) back = home; };                            // 放大或轉開了：回到看得到整樣東西的樣子
  // 太遠了：眨一下眼就到
  B.jump = async (part) => { const e = ++jumps; rest(); await W.to(st, 'black', 1, 0.26); if (e !== jumps) return false; B.cut(part); await W.to(st, 'black', 0, 0.45); return e === jumps; };
  B.stop = stop; Object.defineProperties(B, { walking: { get: () => !!walk || Math.abs(pace) > 0.25 }, goal: { get: () => (walk ? walk.b.x : aim.x) }, fwd: { get: () => fwd }, yaw: { get: () => me.yaw + nod.yaw }, legs: { get: () => (legs || auto ? 1 : 0) }, angle: { get: angle } }); B.wide = wide;
  // 靠近看一樣東西。p：看哪裡；dir：從東西這邊看出去，眼睛在哪個方向；r：想看清楚的範圍（半徑）
  B.closeup = (p, dir, r) => {
    const f = tall() ? 46 : 38, t = Math.tan(f * D2R / 2), d = clamp(r / (t * Math.min(wide() ? 0.80 : 0.62, W.aspect * (wide() ? 0.58 : 0.90))), 0.42, 4.6), e = v3.mad(p, v3.norm(dir), d); e[1] = Math.max(GY + 0.24, e[1]); e[2] = clamp(e[2], ZB + 0.34, ZW - 0.34);
    const q = v3.sub(p, e), l = v3.len(q); return { x: e[0], y: e[1], z: e[2], yaw: Math.atan2(-q[0], q[2]), pitch: Math.asin(q[1] / l), d: l, fov: f };
  };
  // 整條巷子換了原點：人跟著搬，感覺不到
  S.moved = (d) => { me.x += d; aim.x += d; if (walk) { walk.a.x += d; walk.b.x += d; } if (drag) drag.go = undefined; for (const f of B.moved) f(d); };
  // 把畫面往右推 x、往上推 y（k 是一格轉多少）：東西跟著手指走，所以看的方向相反
  const slide = (x, y, k) => { const c = Math.cos(B.roll), s = Math.sin(B.roll); swing(-(x * c + y * s) * k, -(y * c - x * s) * k); };
  const swing = (y, p) => { for (const o of walk ? [aim, me, walk.a, walk.b] : [aim, me]) { o.yaw += y; o.pitch = clamp(o.pitch + p, LOW, HIGH); } };
  B.slideBy = (d) => { me.x += d; aim.x += d; S.me.w.shift(d); };                                                          // 巷子自己靠過來：人沒有走，位置在動

  /* ---------- 每一格畫面 ---------- */
  const span = (r) => { const e = cam.eye; let t = 9; if (r[2] > 0.05) t = Math.min(t, (ZW - e[2]) / r[2]); if (r[2] < -0.05) t = Math.min(t, (ZB - e[2]) / r[2]); if (r[1] < -0.05) t = Math.min(t, (GY - e[1]) / r[1]); return clamp(t, 0.6, 9); }, hit = () => (B.shot ? B.shot.d : B.focus || span(fwd));   // 往這個方向看，多遠會碰到牆或地
  B.view = (dt) => {
    const br = reduced ? 0 : 1, glide = B.on && reach ? clamp(reach * 5, -2.4, RUSH) : 0, push = B.push = B.on ? clamp(B.legs + wheel + (keys.has('fore') ? 1 : 0) - (keys.has('aft') ? 0.7 : 0) + glide / PACE, -0.7, 1) : 0, want = B.ride ? 0 : glide || push * PACE, x = aim.x, z = aim.z; wheel *= Math.exp(-dt * 7); if (Math.abs(wheel) < 0.05) wheel = 0;
    if (B.ride && reach) { reach *= Math.exp(-dt * 4); if (Math.abs(reach) < 0.05) reach = 0; } if (!glide) veer = 0; if (want) { if (B.shot || B.slow) B.leave(); stop(); zoom = 1; pin = null; }
    if (walk) {
      walk.t = Math.min(1, walk.t + dt / walk.dur); const { a, b, run } = walk, k = run(walk.t), r = run(clamp(walk.t * 1.12)); for (const q of ['x', 'y', 'z']) aim[q] = mix(a[q], b[q], k); for (const q of ['yaw', 'pitch']) aim[q] = mix(a[q], b[q], r);
      if (walk.t >= 1) { const w = walk; walk = null; w.ok(true); }
    } else {
      const to = want * (1 - 0.34 * B.heavy); if (glide) { pace += (to - pace) * (1 - Math.exp(-dt * 14)); surge = 0; } else { surge += ((to - pace) * 64 - 16 * surge) * dt; pace += surge * dt; }   // 起步、停下都慢慢來，像真的有體重
      if (Math.abs(pace) > 0.015) { const y = me.yaw + nod.yaw + veer; aim.x -= Math.sin(y) * pace * dt; aim.z = clamp(aim.z + Math.cos(y) * pace * dt, Math.min(NEAR[0], z), Math.max(NEAR[1], z)); aim.y += (EYE - aim.y) * (1 - Math.exp(-dt * 4)); me.x += aim.x - x; me.z += aim.z - z; }
    }
    const dist = Math.hypot(aim.x - x, aim.z - z); B.far += dist; B.still = want || walk ? 0 : B.still + dt;
    if (glide && !walk) { reach -= pace * dt; if (Math.abs(reach) < 0.03 || dist < Math.abs(pace) * dt * 0.2) reach = 0; }   // 走到了，或前面是牆
    if (auto) { stuck = B.ride || walk || dist > 0.2 * dt ? 0 : stuck + dt; if (stuck > 1.2 || B.lock) B.halt(); }
    // 看：拖曳放手後會滑一下；鍵盤可以轉；手機轉多少，畫面就轉多少
    const turn = (keys.has('right') ? 1 : 0) - (keys.has('left') ? 1 : 0); if (turn && B.on) aim.yaw += turn * dt * 1.7; if (spin) { aim.yaw += spin * dt; spin *= Math.exp(-dt * 4.2); if (Math.abs(spin) < 0.02) spin = 0; }
    aim.pitch = clamp(aim.pitch, LOW, HIGH); { const k = 1 - Math.exp(-dt * 12); for (const q in me) me[q] += (aim[q] - me[q]) * k; }
    { const k = 1 - Math.exp(-dt * 26), g = (B.shot || B.slow ? 0.45 : 1) / zm, y = gyro.yaw * k, p = gyro.pitch * k; gyro.yaw -= y; gyro.pitch -= p; swing(y * g, p * g); }
    { const k = 1 - Math.exp(-dt * 6), g = drag ? 0 : B.shot ? 0.5 : 1; nod.yaw += (mouse.x * 0.055 * g - nod.yaw) * k; nod.pitch += (-mouse.y * 0.032 * g - nod.pitch) * k; }
    S.wrap(me.x); turned += wrapPi(B.turn - turned) * (1 - Math.exp(-dt * 7)); B.roll = B.over + turned;
    // 放大：手指中間的那一點留在原地。換了一樣東西，就從原來的大小開始看
    { const now = B.shot || B.slow; if (now !== seen) { seen = now; zoom = 1; pin = back = null; } if (!now && zoom > 1 && Math.abs(wrapPi(aim.yaw - zy)) > 0.7) { zoom = 1; pin = null; } const z0 = zm; zm += (zoom - zm) * (reduced ? 1 : 1 - Math.exp(-dt * 18)); if (Math.abs(zm - zoom) < 5e-4) zm = zoom; if (pin && zm !== z0) slide(-pin[0], -pin[1], Math.tan(fov * D2R / 2) * (1 / z0 - 1 / zm)); }
    if (back) { const k = 1 - Math.exp(-dt * 8), y = back.yaw - aim.yaw, p = back.pitch - aim.pitch; swing(y * k, p * k); if (Math.abs(y) + Math.abs(p) < 2e-3) back = null; }

    /* 自己的身體：頭先轉過去，身體跟上，腳自己決定什麼時候踏出去（gait.js）。腳一著地，就有腳步聲和一圈漣漪；鏡頭跟著骨盆起伏 */
    const yaw = me.yaw + nod.yaw, w = S.me.w, off = w.v > 0.05 ? 0.9 * Math.sin(Math.atan2(-w.vx, w.vz) - yaw) * smooth(0.3, 1.1, w.v) : 0; twist += ((yaw + off - torso) * 30 - 11 * twist) * dt; torso = clamp(torso + twist * dt, yaw - 0.95, yaw + 0.95); Object.assign(S.me, { on: !B.shot || !!B.shot.self, x: me.x, z: me.z, yaw: torso, look: yaw - torso }); w.move(dt, S.me, st.t);   // 斜著走過去的時候，身體朝走的方向轉一點
    if (w.v > 0.35) for (const f of w.fell) { snd.step((0.5 + 0.35 * B.heavy) * (reduced ? 0.6 : 1)); S.splash(f.x, f.z, 0.8); }
    const soft = br * mix(0.55, 0.30, clamp(w.v - 2)) * (1 + 0.5 * B.heavy) * Math.min(1, (1.25 / Math.max(w.rate, 1)) ** 2), bob = soft * w.lift;   // 步子越急，晃得越小

    /* 鏡頭 */
    const p = me.pitch + nod.pitch + br * Math.sin(st.t * 0.61) * 0.0016, cp = Math.cos(p), ez = 1 - Math.exp(-dt * 4.5);
    fwd = [-Math.sin(yaw) * cp, Math.sin(p), Math.cos(yaw) * cp]; neck += ((B.shot ? 0 : 1) - neck) * ez; const rt = v3.norm(v3.cross(fwd, UP)), up0 = v3.cross(rt, fwd), sway = -soft * w.sway;
    cam.eye = v3.add([me.x, me.y + bob + br * Math.sin(st.t * 1.1) * 0.003, me.z], v3.add(v3.mul(fwd, 0.12 * neck), v3.mul(rt, sway + br * Math.sin(st.t * 0.83) * 0.004)));
    const F = B.shot ? B.shot.fov : W.aspect < 0.8 ? 62 : W.aspect < 1.3 ? 55 : 49, has = root.classList.contains('has-panel'); fov = fov ? fov + (F - fov) * ez : F; tn = Math.tan(fov * D2R / 2) / zm;
    side += ((has && wide() ? -0.36 : 0) - side) * ez; lift += ((B.shot && !wide() && has ? clamp(act.offsetHeight / innerHeight, 0, 0.44) : 0) - lift) * ez;
    const vw = m4.look(cam.eye, v3.add(cam.eye, fwd), v3.add(v3.mul(up0, Math.cos(B.roll)), v3.mul(rt, Math.sin(B.roll)))), pr = m4.persp(2 * Math.atan(tn) / D2R, W.aspect, 0.05, 40); pr[8] -= side; pr[9] -= lift; cam.vp = m4.mul(pr, vw);
    cam.right = [vw[0], vw[4], vw[8]]; cam.up = [vw[1], vw[5], vw[9]]; cam.back = [vw[2], vw[6], vw[10]]; Object.assign(cam, { fwd, tn, side, lift }); ap += ((B.shot ? 0.075 : 0.10) - ap) * ez; focus += (hit() - focus) * (1 - Math.exp(-dt * (B.shot ? 6 : 3.5))); cam.ap = ap; cam.fd = focus;   // 引擎每一格會把焦距改回廚房的，這裡再蓋過去
  };
  B.ray = (x, y) => { const nx = (x / innerWidth * 2 - 1 - side) * tn * W.aspect, ny = (1 - y / innerHeight * 2 - lift) * tn; return v3.norm(v3.add(v3.add(v3.mul(cam.right, nx), v3.mul(cam.up, ny)), fwd)); };

  /* ---------- 兩指放大：跟看照片一樣，手指打開就靠近，合起來就退遠 ----------
     巷子裡是真的往前走，走到牆邊再放大；兩指中間有東西或有門，就直接過去。
     近看的時候是放大。縮回原來的大小會停住，再縮一次才退回巷子。 */
  const begin = () => { G ??= { s: 1, done: false, big: zoom > 1.04 }; spin = 0; back = null; B.halt(); if (zoom < 1.04) from = { yaw: aim.yaw, pitch: aim.pitch }; };
  const finish = () => { const g = G; G = null; if (zoom < 1.04 && zoom !== 1) zoom = 1; if (g && !g.done && zoom === 1 && !walk && (B.shot || B.slow)) { pin = null; back = from; } };
  const scale = (k, x, y) => {
    if (!G || G.done || !B.on || B.lock || !(k > 0)) return; const near = B.shot || B.slow; G.s *= k;
    if (k > 1 && G.s > 1.3 && !(near && G.big)) { const go = B.spot(x, y); if (go) { G.done = true; hurry = 0.62; go(); hurry = 1; return; } }
    const r = B.ray(x, y), flat = Math.hypot(r[0], r[2]), h = Math.atan2(-r[0], r[2]), c = Math.cos(h), room = Math.abs(c) < 0.5 ? 9 : Math.max(0, ((c > 0 ? NEAR[1] : NEAR[0]) - aim.z) / c);
    if (near || (k < 1 ? zoom > 1 : flat < 0.72 || room - Math.max(0, reach) < 0.12)) {
      pin = [(x / innerWidth * 2 - 1 - side) * W.aspect, 1 - y / innerHeight * 2 - lift]; zoom = clamp(zoom * k, near ? (G.big ? 0.94 : 0.6) : 1, near ? 3 : 2.6); zy = aim.yaw; if (near && zoom < 0.8) { G.done = true; pin = null; B.back(); } return;
    }
    if (walk) stop(); const d = span(r) * flat; reach = clamp(reach + Math.log(k) * (k > 1 ? clamp(d, 1.4, 5.5) : 3), -2.2, Math.min(room, 2.2)); if (reach <= 0) veer = 0; else if (k > 1) veer = wrapPi(h - me.yaw - nod.yaw) * clamp((7 - d) / 3);
  };

  /* ---------- 手指、滑鼠：拖曳是看，按住是走，點一下是碰 ---------- */
  const FREE = '.tools,.panel,#over,#title,.turn,#walk', AWAY = '.tools,#over,#title,#walk,select', fingers = new Map(); let two = null, pinched = -1e4;
  const setLegs = (v) => { legs = B.on ? v : 0; root.classList.toggle('walking', !!legs || auto); };
  const pair = () => { const [a, b] = [...fingers.values()]; return { d: Math.max(24, Math.hypot(a[0] - b[0], a[1] - b[1])), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; };
  const drop = () => { const d = drag; if (!d) return; clearTimeout(d.timer); if (d.hold) setLegs(0); root.classList.remove('drag'); drag = null; };
  root.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'touch') { if (B.on && !e.target.closest(AWAY)) fingers.set(e.pointerId, [e.clientX, e.clientY]); if (fingers.size > 1) { if (!two) { drop(); two = pair(); begin(); } return; } }
    if (!B.on || drag || e.button > 0 || e.target.closest(FREE)) return; spin = 0; back = null; const spot = !!e.target.closest('.spot'), d = drag = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), v: 0, moved: false, hold: false, spot, go: spot ? null : B.aimed(e.clientX, e.clientY) };   // 走著的時候東西會移動，按下去的那一刻指著什麼，就是什麼
    if (!spot && !B.shot) d.timer = setTimeout(() => { if (drag === d && !d.moved && !auto && !B.lock) { d.hold = true; setLegs(1); } }, 300);
  });
  addEventListener('pointermove', (e) => {
    if (fingers.has(e.pointerId)) { fingers.set(e.pointerId, [e.clientX, e.clientY]); if (two) { const m = pair(), k = m.d / two.d; if (B.shot || B.slow) slide(m.x - two.x, two.y - m.y, 2 * tn / innerHeight); two = m; return scale(k, m.x, m.y); } }
    if (e.pointerType === 'mouse' && !drag) { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = e.clientY / innerHeight * 2 - 1; } if (!drag || e.pointerId !== drag.id) return; const d = drag;
    if (!d.moved && !d.hold && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) > 9) { d.moved = true; clearTimeout(d.timer); root.classList.add('drag'); if (walk && !B.shot && !B.slow) stop(); }
    if (d.moved || d.hold) {
      const k = 2 * tn / innerHeight * (phone ? 2.0 : 1.25) * (B.shot ? 0.45 : 1), c = Math.cos(B.roll), s = Math.sin(B.roll), dx = e.clientX - d.x, dy = d.y - e.clientY, X = dx * c + dy * s, Y = dy * c - dx * s, now = performance.now();
      aim.yaw -= X * k; aim.pitch = clamp(aim.pitch - Y * k * 0.75, LOW, HIGH); if (walk) { walk.b.yaw -= X * k; walk.a.yaw -= X * k; } d.v = mix(d.v, -X * k / Math.max(0.008, (now - (d.last || now - 16)) / 1000), 0.4); d.last = now;
    }
    d.x = e.clientX; d.y = e.clientY;
  });
  const lift2 = (e, cancel) => {
    // 兩指放開一指：剩下的那一指接著看四周，不算點了一下
    if (fingers.delete(e.pointerId) && two) { pinched = performance.now(); if (fingers.size > 1) { two = pair(); return; } two = null; finish(); const q = [...fingers][0]; if (q) drag = { id: q[0], x: q[1][0], y: q[1][1], x0: q[1][0], y0: q[1][1], t: 0, v: 0, moved: true, hold: false, spot: false, last: pinched }; return; }
    if (!drag || e.pointerId !== drag.id) return; const d = drag; clearTimeout(d.timer); root.classList.remove('drag'); if (d.hold) setLegs(0); setTimeout(() => { if (drag === d) drag = null; }, 0);
    if (d.moved && !reduced && !B.shot && !cancel && performance.now() - d.last < 60) spin = clamp(d.v, -3.4, 3.4); if (cancel || d.moved || d.hold || d.spot || performance.now() - d.t > 600 || B.lock) return; (d.go === undefined ? B.aimed(e.clientX, e.clientY) : d.go)?.();
  };
  addEventListener('pointerup', (e) => lift2(e)); addEventListener('pointercancel', (e) => lift2(e, true)); Object.defineProperty(B, 'dragged', { get: () => !!drag?.moved || !!two || performance.now() - pinched < 400 });
  // 滑鼠滾輪：巷子裡是走，近看的時候是放大。觸控板的兩指放大，瀏覽器會說成按著 Ctrl 的滾輪；Mac 的 Safari 另外有 gesture
  let quiet = 0; const later = (ms) => { clearTimeout(quiet); quiet = setTimeout(finish, ms); };
  root.addEventListener('wheel', (e) => {
    if (e.target.closest('#over,.panel')) return; if (B.on || e.ctrlKey) e.preventDefault(); if (!B.on || B.lock) return; const dy = e.deltaY * (e.deltaMode ? 33 : 1);
    if (!e.ctrlKey && !B.shot && !B.slow && !G) { wheel = clamp(wheel - Math.sign(dy) * 0.45, -0.7, 1); return; } begin(); scale(Math.exp(-clamp(dy, -60, 60) * (e.ctrlKey ? 0.012 : 0.0024)), e.clientX, e.clientY); later(e.ctrlKey ? 260 : 700);
  }, { passive: false });
  let last = 1; for (const k of ['gesturestart', 'gesturechange', 'gestureend']) document.addEventListener(k, (e) => { if (e.target.closest?.('#over')) return; e.preventDefault(); if (two || legs || !B.on || !e.scale) return; if (k === 'gesturestart') { last = 1; drop(); begin(); } else { scale(e.scale / last, e.clientX, e.clientY); last = e.scale; later(200); } });
  // 有幾根手指，以瀏覽器說的為準：漏接了一次放開，也不會把下一指當成第二指
  for (const k of ['touchstart', 'touchend', 'touchcancel']) addEventListener(k, (e) => {
    const n = e.touches.length; if (n === 1 && fingers.size > 1) { const q = [...fingers].pop(); fingers.clear(); fingers.set(...q); two = G = null; }
    if (!n) { fingers.clear(); if (two) { two = null; finish(); } const d = drag; if (d) setTimeout(() => { if (drag === d) drop(); }, 60); }
  }, { passive: true });
  for (const k of ['touchstart', 'touchmove']) root.addEventListener(k, (e) => { if (e.touches.length > 1 && e.cancelable && !e.target.closest('#over')) e.preventDefault(); }, { passive: false });   // 瀏覽器不要把整頁放大
  // 畫面下面的「往前走」：按一下就一直走，再按一下停；按住是走到放開為止。鍵盤和輔助工具也能用
  B.button = (b, [go, halt]) => {
    let t0 = 0, held = false; const paint = () => { b.classList.toggle('held', held); b.classList.toggle('auto', auto); b.lastChild.textContent = auto ? halt : go; root.classList.toggle('walking', !!legs || auto); };
    B.halt = () => { if (auto) { auto = false; stuck = 0; paint(); } };
    const press = () => { if (auto) return B.halt(); t0 = performance.now(); held = true; setLegs(1); paint(); }, off = (tap) => { if (!held) return; held = false; setLegs(0); if (tap && B.on && performance.now() - t0 < 350) auto = true; paint(); };
    b.addEventListener('pointerdown', (e) => { if (e.button > 0) return; press(); try { b.setPointerCapture(e.pointerId); } catch { /* 手指已經離開了 */ } }); b.addEventListener('pointerup', () => off(true)); for (const k of ['pointercancel', 'lostpointercapture', 'blur']) b.addEventListener(k, () => off(false));
    b.addEventListener('keydown', (e) => { if (e.key !== 'Enter' && e.key !== ' ') return; e.preventDefault(); if (!e.repeat) press(); }); b.addEventListener('keyup', () => off(true));
    b.addEventListener('click', (e) => { if (e.detail === 0 && B.on) { const y = me.yaw; B.go({ x: aim.x - Math.sin(y) * 3, z: clamp(aim.z + Math.cos(y) * 3, ...NEAR), y: EYE }); } });
  };

  /* ---------- 鍵盤 ---------- */
  const KEY = { ArrowUp: 'fore', ArrowDown: 'aft', ArrowLeft: 'left', ArrowRight: 'right', KeyW: 'fore', KeyS: 'aft', KeyA: 'left', KeyD: 'right' };
  addEventListener('keydown', (e) => { const k = KEY[e.code]; if (!k || !B.on || e.metaKey || e.ctrlKey || e.altKey || e.target.closest?.('select,textarea,input,#over') || root.classList.contains('has-over')) return; e.preventDefault(); if (k === 'aft') B.halt(); keys.add(k); });
  addEventListener('keyup', (e) => { keys.delete(KEY[e.code]); }); addEventListener('blur', () => { keys.clear(); setLegs(0); B.halt(); }); document.addEventListener('visibilitychange', () => { if (document.hidden) B.halt(); });

  /* ---------- 手機的方向：把手機當成一扇窗，轉到哪裡就看到哪裡 ---------- */
  const neg = (v) => v.map((n) => -n), axis = (q, X, Y) => (q === 90 ? X : q === 270 ? neg(X) : q === 180 ? neg(Y) : Y);
  addEventListener('deviceorientation', (e) => {
    if (e.beta == null || e.gamma == null || !phone) return; B.felt = true; const [a, b, c] = [e.alpha || 0, e.beta, e.gamma].map((v) => v * D2R), ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cg = Math.cos(c), sg = Math.sin(c);
    const q = angle(), base = B.keep ?? q, look = [-(ca * sg + sa * sb * cg), -(sa * sg - ca * sb * cg), -cb * cg], X = [ca * cg - sa * sb * sg, sa * cg + ca * sb * sg, -cb * sg], Y = [-sa * cb, ca * cb, sb], up = axis(base, X, Y), was = B.inv;
    if (!B.inv && up[2] < -0.55) B.inv = true; else if (B.inv && up[2] > -0.15) B.inv = false; B.turn = B.keep != null && B.inv ? wrapPi((q - base) * D2R) : 0;
    const s = (B.inv ? -1 : 1) * -Math.sign(look[2]) * clamp((Math.abs(look[2]) - 0.80) / 0.17, 0, 1), h = Math.atan2(look[0] + up[0] * s, look[1] + up[1] * s), p = Math.asin(clamp(look[2], -1, 1));   // 幾乎躺平（或舉過頭頂）的時候，才改用手機的上緣當方向
    if (gyro.h != null && gyro.q === q && was === B.inv) { const dy = wrapPi(h - gyro.h), dp = p - gyro.p; if (Math.abs(dy) < 0.8 && Math.abs(dp) < 0.8) { gyro.yaw += dy; gyro.pitch += dp; } } gyro.h = h; gyro.p = p; gyro.q = q;
  });
  return B;
}
