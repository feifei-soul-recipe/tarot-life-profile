/* 玩家的身體：站在哪裡、看哪裡、怎麼走。
   手指、滑鼠、鍵盤、手機的方向，都在這裡換成同一件事：aim 是要去的樣子，me 慢慢跟上。
   單位是公尺和弧度。yaw 往右轉是正的，沒有上限，可以一直轉圈；面向 22 號是 0。 */
import { v3, m4, clamp, mix, ease } from '../world.js';
import { ZW, ZB, GY } from './shape.js';

export const EYE = 0.50;
const TAU = Math.PI * 2, D2R = Math.PI / 180, UP = [0, 1, 0], LOW = -1.22, HIGH = 0.98, PACE = 1.95, STEP = 0.70, NEAR = [-6.85, -2.95];
const wrapPi = (a) => a - Math.round(a / TAU) * TAU;

export function createBody(W, S, { snd, reduced, phone, root, act }) {
  const { cam, st } = W, me = { x: 0, y: EYE, z: -6.7, yaw: 0, pitch: 0 }, aim = { ...me }, keys = new Set(), mouse = { x: 0, y: 0 }, nod = { yaw: 0, pitch: 0 }, gyro = { yaw: 0, pitch: 0, h: null, p: 0, q: 0 };
  let walk = null, drag = null, legs = 0, pace = 0, amp = 0, foot = 0, spin = 0, side = 0, lift = 0, fov = 0, neck = 1, tn = 0.5, fwd = [0, 0, 1], wheel = 0, jumps = 0, turned = 0, focus = 4, ap = 0.10;
  /* on：可以操作了；shot：正在靠近看一樣東西；slow：站在門前（手機轉得多，畫面只動一點）；ride：巷子自己在動，腳先不算；
     heavy：腳有多重；still：停了幾秒；far：一共走了幾公尺；roll：世界轉了多少，是 over（按鈕轉的）加上 turn（手機倒過來、系統又自己轉了畫面，補回去的）；inv：手機倒過來拿；keep：從哪個方向算起 */
  const B = { me, aim, on: false, shot: null, slow: false, ride: false, heavy: 0, still: 0, far: 0, stride: 0, push: 0, over: 0, turn: 0, roll: 0, inv: false, focus: 0, keep: null, felt: false, tap() {}, leave() {}, moved: new Set() };
  const angle = () => (((screen.orientation?.angle ?? window.orientation ?? 0) % 360) + 360) % 360, wide = () => innerWidth >= 720 && innerWidth > innerHeight * 1.1, tall = () => W.aspect < 0.8;

  /* ---------- 走到某個地方、直接換到某個地方 ---------- */
  const near = (yaw, to = aim.yaw) => yaw + Math.round((to - yaw) / TAU) * TAU;                          // 同一個方向，挑轉得比較少的那一邊
  const stop = () => { if (walk) { const w = walk; walk = null; w.ok(false); } };
  B.go = (part, dur) => {
    const b = { ...aim, ...part }; b.yaw = near(b.yaw); const len = Math.hypot(b.x - aim.x, b.z - aim.z), turn = Math.abs(b.yaw - aim.yaw); stop(); spin = 0;
    return new Promise((ok) => { walk = { a: { ...aim }, b, t: 0, dur: reduced ? 0.5 : dur ?? clamp(0.9 + len * 0.40 + turn * 0.28, 1.0, 4.4), ok }; });
  };
  B.cut = (part) => { stop(); spin = pace = 0; Object.assign(aim, part); aim.yaw = near(aim.yaw, me.yaw); Object.assign(me, aim); };
  // 太遠了：眨一下眼就到
  B.jump = async (part) => { const e = ++jumps; stop(); await W.to(st, 'black', 1, 0.26); if (e !== jumps) return false; B.cut(part); await W.to(st, 'black', 0, 0.45); return e === jumps; };
  B.stop = stop; Object.defineProperties(B, { walking: { get: () => !!walk || Math.abs(pace) > 0.25 }, goal: { get: () => (walk ? walk.b.x : aim.x) }, fwd: { get: () => fwd }, yaw: { get: () => me.yaw + nod.yaw }, legs: { get: () => legs }, angle: { get: angle } }); B.wide = wide;
  // 靠近看一樣東西。p：看哪裡；dir：從東西這邊看出去，眼睛在哪個方向；r：想看清楚的範圍（半徑）
  B.closeup = (p, dir, r) => {
    const f = tall() ? 46 : 38, t = Math.tan(f * D2R / 2), d = clamp(r / (t * Math.min(wide() ? 0.80 : 0.62, W.aspect * (wide() ? 0.58 : 0.90))), 0.42, 4.6), e = v3.mad(p, v3.norm(dir), d); e[1] = Math.max(GY + 0.24, e[1]); e[2] = clamp(e[2], ZB + 0.34, ZW - 0.34);
    const q = v3.sub(p, e), l = v3.len(q); return { x: e[0], y: e[1], z: e[2], yaw: Math.atan2(-q[0], q[2]), pitch: Math.asin(q[1] / l), d: l, fov: f };
  };
  // 整條巷子換了原點：人跟著搬，感覺不到
  S.moved = (d) => { me.x += d; aim.x += d; if (walk) { walk.a.x += d; walk.b.x += d; } for (const f of B.moved) f(d); };
  const swing = (y, p) => { for (const o of walk ? [aim, me, walk.a, walk.b] : [aim, me]) { o.yaw += y; o.pitch = clamp(o.pitch + p, LOW, HIGH); } };
  B.slideBy = (d) => { me.x += d; aim.x += d; };                                                          // 巷子自己靠過來：人沒有走，位置在動

  /* ---------- 每一格畫面 ---------- */
  const hit = () => { if (B.shot) return B.shot.d; if (B.focus) return B.focus; const e = cam.eye; let t = 9; if (fwd[2] > 0.05) t = Math.min(t, (ZW - e[2]) / fwd[2]); if (fwd[2] < -0.05) t = Math.min(t, (ZB - e[2]) / fwd[2]); if (fwd[1] < -0.05) t = Math.min(t, (GY - e[1]) / fwd[1]); return clamp(t, 0.6, 9); };
  B.view = (dt) => {
    const br = reduced ? 0 : 1, push = B.push = B.on ? clamp(legs + wheel + (keys.has('fore') ? 1 : 0) - (keys.has('aft') ? 0.7 : 0), -0.7, 1) : 0, want = B.ride ? 0 : push, x = aim.x, z = aim.z; wheel *= Math.exp(-dt * 7); if (Math.abs(wheel) < 0.05) wheel = 0;
    if (want) { if (B.shot || B.slow) B.leave(); stop(); }
    if (walk) {
      walk.t = Math.min(1, walk.t + dt / walk.dur); const { a, b } = walk, k = ease.io(walk.t), r = ease.io(clamp(walk.t * 1.12)); for (const q of ['x', 'y', 'z']) aim[q] = mix(a[q], b[q], k); for (const q of ['yaw', 'pitch']) aim[q] = mix(a[q], b[q], r);
      if (walk.t >= 1) { const w = walk; walk = null; w.ok(true); }
    } else {
      pace += (want * PACE * (1 - 0.34 * B.heavy) - pace) * (1 - Math.exp(-dt * 7));
      if (Math.abs(pace) > 0.015) { const y = me.yaw + nod.yaw; aim.x -= Math.sin(y) * pace * dt; aim.z = clamp(aim.z + Math.cos(y) * pace * dt, Math.min(NEAR[0], z), Math.max(NEAR[1], z)); aim.y += (EYE - aim.y) * (1 - Math.exp(-dt * 4)); me.x += aim.x - x; me.z += aim.z - z; }
    }
    const dist = Math.hypot(aim.x - x, aim.z - z); B.far += dist; B.stride += dist / STEP; B.still = want || walk ? 0 : B.still + dt; amp += ((dist / Math.max(dt, 1e-3) > 0.35 ? 1 : 0) - amp) * (1 - Math.exp(-dt * 6));
    if (Math.floor(B.stride) !== foot) { foot = Math.floor(B.stride); if (!B.ride) { snd.step((0.5 + 0.35 * B.heavy) * (reduced ? 0.6 : 1)); S.splash(me.x + Math.cos(me.yaw) * (foot % 2 ? 0.1 : -0.1), me.z, 0.8); } }
    // 看：拖曳放手後會滑一下；鍵盤可以轉；手機轉多少，畫面就轉多少
    const turn = (keys.has('right') ? 1 : 0) - (keys.has('left') ? 1 : 0); if (turn && B.on) aim.yaw += turn * dt * 1.7; if (spin) { aim.yaw += spin * dt; spin *= Math.exp(-dt * 4.2); if (Math.abs(spin) < 0.02) spin = 0; }
    aim.pitch = clamp(aim.pitch, LOW, HIGH); { const k = 1 - Math.exp(-dt * 12); for (const q in me) me[q] += (aim[q] - me[q]) * k; }
    { const k = 1 - Math.exp(-dt * 26), g = B.shot || B.slow ? 0.45 : 1, y = gyro.yaw * k, p = gyro.pitch * k; gyro.yaw -= y; gyro.pitch -= p; swing(y * g, p * g); }
    { const k = 1 - Math.exp(-dt * 6), g = drag ? 0 : B.shot ? 0.5 : 1; nod.yaw += (mouse.x * 0.055 * g - nod.yaw) * k; nod.pitch += (-mouse.y * 0.032 * g - nod.pitch) * k; }
    S.wrap(me.x); turned += wrapPi(B.turn - turned) * (1 - Math.exp(-dt * 7)); B.roll = B.over + turned;

    /* 鏡頭 */
    const yaw = me.yaw + nod.yaw, p = me.pitch + nod.pitch + br * Math.sin(st.t * 0.61) * 0.0016, cp = Math.cos(p), bob = br * amp * (0.010 + 0.010 * B.heavy) * Math.sin(B.stride * TAU), ez = 1 - Math.exp(-dt * 4.5);
    fwd = [-Math.sin(yaw) * cp, Math.sin(p), Math.cos(yaw) * cp]; neck += ((B.shot ? 0 : 1) - neck) * ez; const rt = v3.norm(v3.cross(fwd, UP)), up0 = v3.cross(rt, fwd), sway = br * amp * 0.012 * Math.sin(B.stride * Math.PI);
    cam.eye = v3.add([me.x, me.y + bob + br * Math.sin(st.t * 1.1) * 0.003, me.z], v3.add(v3.mul(fwd, 0.12 * neck), v3.mul(rt, sway + br * Math.sin(st.t * 0.83) * 0.004)));
    const F = B.shot ? B.shot.fov : W.aspect < 0.8 ? 62 : W.aspect < 1.3 ? 55 : 49, has = root.classList.contains('has-panel'); fov = fov ? fov + (F - fov) * ez : F; tn = Math.tan(fov * D2R / 2);
    side += ((has && wide() ? -0.36 : 0) - side) * ez; lift += ((B.shot && !wide() && has ? clamp(act.offsetHeight / innerHeight, 0, 0.44) : 0) - lift) * ez;
    const vw = m4.look(cam.eye, v3.add(cam.eye, fwd), v3.add(v3.mul(up0, Math.cos(B.roll)), v3.mul(rt, Math.sin(B.roll)))), pr = m4.persp(fov, W.aspect, 0.05, 40); pr[8] -= side; pr[9] -= lift; cam.vp = m4.mul(pr, vw);
    cam.right = [vw[0], vw[4], vw[8]]; cam.up = [vw[1], vw[5], vw[9]]; cam.back = [vw[2], vw[6], vw[10]]; Object.assign(cam, { fwd, tn, side, lift }); ap += ((B.shot ? 0.075 : 0.10) - ap) * ez; focus += (hit() - focus) * (1 - Math.exp(-dt * (B.shot ? 6 : 3.5))); cam.ap = ap; cam.fd = focus;   // 引擎每一格會把焦距改回廚房的，這裡再蓋過去
    Object.assign(S.me, { on: !B.shot || !!B.shot.self, x: me.x, z: me.z, yaw, step: B.stride, amp: amp * (B.ride ? 0 : 1) });
  };
  B.ray = (x, y) => { const nx = (x / innerWidth * 2 - 1 - side) * tn * W.aspect, ny = (1 - y / innerHeight * 2 - lift) * tn; return v3.norm(v3.add(v3.add(v3.mul(cam.right, nx), v3.mul(cam.up, ny)), fwd)); };

  /* ---------- 手指、滑鼠：拖曳是看，按住是走，點一下是碰 ---------- */
  const FREE = '.tools,.panel,#over,#title,.turn,#walk';
  const setLegs = (v) => { legs = B.on ? v : 0; root.classList.toggle('walking', !!legs); };
  root.addEventListener('pointerdown', (e) => {
    if (!B.on || drag || e.button > 0 || e.target.closest(FREE)) return; spin = 0; const spot = !!e.target.closest('.spot'), d = drag = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), v: 0, moved: false, hold: false, spot };
    if (!spot && !B.shot) d.timer = setTimeout(() => { if (drag === d && !d.moved) { d.hold = true; setLegs(1); } }, 300);
  });
  addEventListener('pointermove', (e) => {
    if (e.pointerType === 'mouse' && !drag) { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = e.clientY / innerHeight * 2 - 1; } if (!drag || e.pointerId !== drag.id) return; const d = drag;
    if (!d.moved && !d.hold && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) > 9) { d.moved = true; clearTimeout(d.timer); root.classList.add('drag'); if (walk && !B.shot && !B.slow) stop(); }
    if (d.moved || d.hold) {
      const k = 2 * tn / innerHeight * (phone ? 2.0 : 1.25) * (B.shot ? 0.45 : 1), c = Math.cos(B.roll), s = Math.sin(B.roll), dx = e.clientX - d.x, dy = d.y - e.clientY, X = dx * c + dy * s, Y = dy * c - dx * s, now = performance.now();
      aim.yaw -= X * k; aim.pitch = clamp(aim.pitch - Y * k * 0.75, LOW, HIGH); if (walk) { walk.b.yaw -= X * k; walk.a.yaw -= X * k; } d.v = mix(d.v, -X * k / Math.max(0.008, (now - (d.last || now - 16)) / 1000), 0.4); d.last = now;
    }
    d.x = e.clientX; d.y = e.clientY;
  });
  const lift2 = (e, cancel) => {
    if (!drag || e.pointerId !== drag.id) return; const d = drag; clearTimeout(d.timer); root.classList.remove('drag'); if (d.hold) setLegs(0); setTimeout(() => { if (drag === d) drag = null; }, 0);
    if (d.moved && !reduced && !B.shot && !cancel && performance.now() - d.last < 60) spin = clamp(d.v, -3.4, 3.4); if (cancel || d.moved || d.hold || d.spot || performance.now() - d.t > 600) return; B.tap(e.clientX, e.clientY);
  };
  addEventListener('pointerup', (e) => lift2(e)); addEventListener('pointercancel', (e) => lift2(e, true)); Object.defineProperty(B, 'dragged', { get: () => !!drag?.moved });
  root.addEventListener('wheel', (e) => { if (!B.on || e.ctrlKey || e.target.closest('#over,.panel')) return; wheel = clamp(wheel - Math.sign(e.deltaY) * 0.45, -0.7, 1); }, { passive: true });
  // 畫面下面的「往前走」：給不方便按住畫面的人；鍵盤和輔助工具也能用
  B.button = (b) => {
    const off = () => { setLegs(0); b.classList.remove('held'); }; b.addEventListener('pointerdown', (e) => { if (e.button > 0) return; b.classList.add('held'); setLegs(1); try { b.setPointerCapture(e.pointerId); } catch { /* 手指已經離開了 */ } }); for (const k of ['pointerup', 'pointercancel', 'lostpointercapture', 'blur']) b.addEventListener(k, off);
    b.addEventListener('keydown', (e) => { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) { e.preventDefault(); b.classList.add('held'); setLegs(1); } }); b.addEventListener('keyup', off);
    b.addEventListener('click', (e) => { if (e.detail === 0 && B.on) { const y = me.yaw; B.go({ x: aim.x - Math.sin(y) * 3, z: clamp(aim.z + Math.cos(y) * 3, ...NEAR), y: EYE }); } });
  };

  /* ---------- 鍵盤 ---------- */
  const KEY = { ArrowUp: 'fore', ArrowDown: 'aft', ArrowLeft: 'left', ArrowRight: 'right', KeyW: 'fore', KeyS: 'aft', KeyA: 'left', KeyD: 'right' };
  addEventListener('keydown', (e) => { const k = KEY[e.code]; if (!k || !B.on || e.metaKey || e.ctrlKey || e.altKey || e.target.closest?.('select,textarea,input,#over') || root.classList.contains('has-over')) return; e.preventDefault(); keys.add(k); });
  addEventListener('keyup', (e) => { keys.delete(KEY[e.code]); }); addEventListener('blur', () => { keys.clear(); setLegs(0); });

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
