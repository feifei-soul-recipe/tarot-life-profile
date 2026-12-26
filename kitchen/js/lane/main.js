/* 配方巷大廳：開機、走路、看四周、三扇門和小機關。
   文字和連結在 story.js；東西長什麼樣在 street.js。 */
import { createWorld, v3, m4, clamp, mix, ease } from '../world.js';
import { createSound } from '../sound.js';
import { progress, el, lines, btn, link, ICON, askTilt } from '../ui.js';
import { loadFonts } from '../fonts.js';
import { createOutside } from '../second/outside.js';
import { createStreet, RECTS, MARKS, PUD, CORD, CAT, PLATE, MAIL } from './street.js';
import { T, LINKS as OWN } from './story.js';
import { T as FIRST } from '../story.js';
import { CARDS } from '../cards.js';

const $ = (id) => document.getElementById(id), root = $('ui'), reduced = matchMedia('(prefers-reduced-motion: reduce)').matches, phone = matchMedia('(pointer:coarse)').matches, HAND = '"LXGW WenKai TC","Kaiti TC","BiauKai","Noto Serif TC",serif';
const LINKS = { ...OWN, ...globalThis.LANE_LINKS };                       // 預覽版可以換掉連結
const read = (where, k) => { try { return JSON.parse(window[where].getItem(k)); } catch { return null; } }, save = (where, k, v) => { try { v == null ? window[where].removeItem(k) : window[where].setItem(k, JSON.stringify(v)); } catch { /* 無痕模式可能不給存，那就不存 */ } };
const D2R = Math.PI / 180, ZW = -1.905, GY = -1.02, EYE = 0.50, HREF = { back: LINKS.first, second: LINKS.second, shop: LINKS.manual };

/* 站的位置和看的地方；tall 是直的手機 */
const STOPS = {
  start:  { eye: [-0.55, EYE, -6.70], at: [0.10, 0.02, ZW], tall: { eye: [-0.75, EYE, -7.10] } },
  back:   { eye: [4.55, EYE, -4.15], at: [4.88, 0.16, ZW], tall: { eye: [4.60, EYE, -4.75], at: [4.88, -0.12, ZW] } },
  second: { eye: [-0.42, EYE, -4.00], at: [0.06, 0.08, ZW], tall: { eye: [-0.42, EYE, -4.65], at: [0.04, -0.14, ZW] } },
  board:  { eye: [-2.52, EYE, -3.35], at: [-2.62, 0.38, ZW], tall: { eye: [-2.50, EYE, -4.05], at: [-2.62, 0.20, ZW] } },
  shop:   { eye: [-4.75, EYE, -6.10], at: [-5.35, 0.28, ZW], tall: { eye: [-4.55, EYE, -6.35], at: [-5.12, 0.10, ZW] } },
  puddle: { eye: [2.05, EYE + 0.10, -5.55], at: [2.05, GY, -4.20], tall: { eye: [2.05, EYE + 0.10, -5.45], at: [2.05, GY, -4.32] } },
};
const ORDER = ['back', 'second', 'board', 'shop'], TAG = { back: [4.90, 1.36], second: [0.06, 1.33], board: [-2.62, 1.22], shop: [-4.95, 1.42] };
const TOYS = { puddle: [PUD[0], GY + 0.02, PUD[1]], plate: [PLATE[0], PLATE[1], ZW], mail: [MAIL[0], MAIL[1] - 0.04, ZW - 0.14], cat: [CAT[0], CAT[1] + 0.40, CAT[2]] };

/* ---------- 沒有 3D 也進得了門 ---------- */
document.querySelectorAll('.direct a').forEach((a, i) => { a.href = [LINKS.first, LINKS.second, LINKS.manual][i]; });
function plain(text, again) { const box = el('div', 'doors'); for (const k of ['back', 'second', 'shop']) box.append(anchor(T.places[k].tag, HREF[k])); const o = $('over'); o.replaceChildren(...[lines('p', 'ask', text), box, again && link(T.retry, () => location.reload())].filter(Boolean)); o.hidden = false; }
function anchor(label, href, cls = '') { const a = el('a', 'btn ' + cls); a.href = href; a.append(el('span', '', label)); return a; }

async function boot() {
  const seen = { back: !!read('localStorage', 'kitchen.seen'), second: !!read('localStorage', 'kitchen.second.seen') }; let up = false; const load = (k) => { if (!up) progress(k, T.loading); }; load(0);
  loadFonts({ serif: [T, CARDS], sans: [T], hand: [T, FIRST.knocks], bold: [T] }); $('title').querySelector('.hint').textContent = phone ? T.hint.phone : T.hint.desk;
  const probe = document.createElement('canvas').getContext('webgl2'); if (!probe) return plain(T.noGL); probe.getExtension('WEBGL_lose_context')?.loseContext();
  const snd = createSound(); let W, X, S;
  try {
    if (document.fonts?.load) await Promise.race([Promise.allSettled([document.fonts.load('600 90px "Noto Serif TC"', '靈魂配方使用手冊這條巷子'), document.fonts.load(`46px ${HAND}`, '如果人生像做菜第一夜二號菲'), document.fonts.load('700 90px "Noto Sans TC"', '配方巷22號0愚人')]), new Promise((r) => setTimeout(r, 3500))]);
    W = await createWorld($('scene'), { onProgress: (k) => load(k * 0.9), reduced }); if (!W) return plain(T.noGL);
    S = createStreet(W, { HAND, reduced }); X = await createOutside(W, { note: seen.back ? T.note.again : T.note.first, font: HAND, hall: S.hall }); load(1); up = true;
  } catch (e) { console.error(e); return plain(T.noLoad, true); }
  $('scene').addEventListener('webglcontextlost', (e) => { e.preventDefault(); plain(T.noLoad, true); });

  /* ---------- 屋裡：燈亮著，湯滾著，沒有人 ---------- */
  const { st, nodes, cam, to } = W; Object.assign(st, { run: false, lamp: 1, ext: 0.35, vig: 0.42, exposure: 1.35, flame: 0.75, dust: 0 }); st.man.a = 0; Object.assign(st.soup, { level: 0.0705, mix: 0, boil: 0.35 }); st.steam.pot = 0.85;
  for (const n of ['knife', 'daikon', 'key', 'slip']) nodes[n].on = false; nodes.door.on = true; X.door(0); X.set(true); X.street = 1.45; X.glow = 0.9;

  /* ---------- 鏡頭：自己的一套，像站在巷子裡的人 ---------- */
  const me = { x: 0, y: EYE, z: -6.7, yaw: 0, pitch: 0 }, aim = { ...me }, tilt = { yaw: 0, pitch: 0, x: 0, y: 0 }, nudge = { x: 0, y: 0 }; let place = null, walk = null, rate = 1, stride = 0, fwd = [0, 0, 1], fovY = 50, tn = 1, began = false, busy = false, side = 0;                                    // side：橫的畫面，面板在右邊，巷子就往左讓
  const tall = () => W.aspect < 0.8, stop = (k) => { const s = STOPS[k], v = tall() ? { ...s, ...s.tall } : s, d = v3.sub(v.at, v.eye); return { x: v.eye[0], y: v.eye[1], z: v.eye[2], yaw: Math.atan2(-d[0], d[2]), pitch: Math.atan2(d[1], Math.hypot(d[0], d[2])) }; };
  const limit = () => Math.max(0.5, 1.40 - Math.atan(tn * W.aspect)), bound = () => { aim.yaw = clamp(aim.yaw, -limit(), limit()); aim.pitch = clamp(aim.pitch, -0.85, 0.42); };
  const ray = (x, y) => { const nx = (x / innerWidth * 2 - 1 - side) * tn * W.aspect, ny = (1 - y / innerHeight * 2) * tn; return v3.norm(v3.add(v3.add(v3.mul(cam.right, nx), v3.mul(cam.up, ny)), fwd)); };
  function view(dt) {
    if (walk) { walk.t = Math.min(1, walk.t + dt / walk.dur); const k = ease.io(walk.t), a = walk.a, b = walk.b; for (const q of ['x', 'y', 'z', 'yaw', 'pitch']) aim[q] = mix(a[q], b[q], q === 'yaw' || q === 'pitch' ? ease.io(clamp(walk.t * 1.15)) : k); const v = walk.len * (walk.t < 1 ? 1 : 0) / walk.dur * 4 * walk.t * (1 - walk.t); stride += v * dt * 1.5; if (!reduced && Math.floor(stride) !== walk.foot) { walk.foot = Math.floor(stride); snd.step(0.55); } if (walk.t >= 1) { const ok = walk.ok; walk = null; ok(true); } }
    const s = 1 - Math.exp(-dt * 11 * rate); for (const q in me) me[q] += (aim[q] - me[q]) * s;
    const h = 1 - Math.exp(-dt * 7), g = place ? 0.55 : 1; nudge.yaw = (nudge.yaw || 0) + ((tilt.yaw + tilt.x * 0.075) * g - (nudge.yaw || 0)) * h; nudge.pitch = (nudge.pitch || 0) + ((tilt.pitch - tilt.y * 0.035) * g - (nudge.pitch || 0)) * h; nudge.x += ((tilt.yaw * 0.62 + tilt.x * 0.10) * g - nudge.x) * h;
    const br = reduced ? 0 : 1, bob = br * Math.sin(stride * Math.PI * 2) * 0.010 * (walk ? Math.sin(walk.t * Math.PI) : 0), yaw = clamp(me.yaw + nudge.yaw, -1.42, 1.42), p = me.pitch + nudge.pitch + br * Math.sin(st.t * 0.61) * 0.0016, cp = Math.cos(p);
    fwd = [-Math.sin(yaw) * cp, Math.sin(p), Math.cos(yaw) * cp]; cam.eye = [me.x - nudge.x * Math.cos(me.yaw) + br * Math.sin(st.t * 0.83) * 0.004, me.y + bob + br * Math.sin(st.t * 1.1) * 0.003, me.z];
    fovY = W.aspect < 0.8 ? 60 : W.aspect < 1.3 ? 54 : 48; tn = Math.tan(fovY * D2R / 2); side += ((root.classList.contains('has-panel') && innerWidth >= 720 && innerWidth > innerHeight * 1.1 ? -0.36 : 0) - side) * (1 - Math.exp(-dt * 4)); const vw = m4.look(cam.eye, v3.add(cam.eye, fwd)), pr = m4.persp(fovY, W.aspect, 0.06, 40); pr[8] -= side; cam.vp = m4.mul(pr, vw); cam.right = [vw[0], vw[4], vw[8]]; cam.up = [vw[1], vw[5], vw[9]]; cam.back = [vw[2], vw[6], vw[10]]; cam.ap = 0.10;
    const f = place === 'puddle' ? 1.9 : fwd[2] > 0.15 ? clamp((ZW - cam.eye[2]) / fwd[2], 1, 9) : 9; cam.fd += (f - cam.fd) * (1 - Math.exp(-dt * 3));
    S.step(dt); S.away = place ? ORDER.indexOf(place) + 1 : 0; spots();
  }
  W.after.add(view);
  const go = (part, dur) => { const b = { ...aim, ...part }, len = Math.hypot(b.x - aim.x, b.z - aim.z), turn = Math.abs(b.yaw - aim.yaw); walk?.ok(false); return new Promise((ok) => { walk = { a: { ...aim }, b, t: 0, dur: reduced ? 0.5 : dur ?? clamp(0.9 + len * 0.42 + turn * 0.25, 1.1, 3.6), len, foot: Math.floor(stride), ok }; }); };
  const enter = (k) => { const s = stop(k); Object.assign(aim, s); Object.assign(me, s); };
  enter('start');

  /* ---------- 字幕、面板 ---------- */
  const sayBox = $('say'), act = $('act'), over = $('over'); let sayT = 0, epoch = 0;
  const hush = () => { clearTimeout(sayT); for (const b of [...sayBox.children]) { b.classList.add('out'); setTimeout(() => b.remove(), 340); } root.classList.remove('has-text'); };
  const say = (t, sec = 4.2) => { hush(); const b = el('div', 'line n all'); b.append(lines('p', '', t)); sayBox.append(b); $('live').textContent = t; root.classList.add('has-text'); sayT = setTimeout(hush, sec * 1000); };
  new ResizeObserver(() => root.style.setProperty('--panel', act.offsetHeight + 'px')).observe(act);
  const panel = (...kids) => { act.replaceChildren(); if (kids.length) { const p = el('div', 'panel place'); p.append(...kids.filter(Boolean)); act.append(p); } root.classList.toggle('has-panel', !!kids.length); };
  const leaveTo = (a) => a.addEventListener('click', (e) => {               // 同一個網站就先暗下來再走；別的網站交給瀏覽器
    save('sessionStorage', 'lane.at', place); if (new URL(a.href, location.href).origin !== location.origin || e.metaKey || e.ctrlKey) return; e.preventDefault(); root.classList.add('leaving'); snd.hush(0.8); walk = null; const t = place === 'second' ? [0.10, -2.5] : place === 'shop' ? [-6.45, -2.7] : [4.9, -2.6]; go({ x: t[0], z: t[1], yaw: 0, pitch: 0 }, 1.5); setTimeout(() => { location.href = a.href; }, reduced ? 100 : 900);
  });
  const sheet = (title, ...kids) => { const back = document.activeElement, p = el('div', 'leaf'); p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', title); p.tabIndex = -1; p.append(el('h2', '', title), ...kids); const shut = () => { over.hidden = true; over.replaceChildren(); over.onclick = null; if (back?.isConnected) back.focus({ preventScroll: true }); }; over.replaceChildren(p, btn(T.ui.close, 'call', shut)); over.hidden = false; over.scrollTop = 0; over.onclick = (e) => { if (e.target === over) shut(); }; sheet.shut = shut; snd.paper(0.8); p.focus({ preventScroll: true }); };

  /* ---------- 三扇門、布告欄 ---------- */
  const door = (k, ask) => { const P = T.places[k]; panel(el('p', 'tag', P.tag), el('h2', '', P.name), lines('p', '', P.line), ask, link(T.ui.back, away)); };
  const opened = (k) => { const P = T.places[k], a = anchor(P.go, HREF[k], 'paper'); leaveTo(a); panel(el('p', 'tag', P.tag), el('h2', '', P.name), lines('p', '', P.done), a, link(T.ui.back, away)); };
  function show(k) {
    const P = T.places[k], e = epoch;
    if (k === 'back') return S.lit ? opened(k) : door(k, btn(P.ask, 'call', async () => { if (busy) return; busy = true; to(S, 'pull', -0.07, 0.10); setTimeout(() => to(S, 'pull', 0, 0.35, ease.back), 130); snd.lampClick(true); S.pull ??= 0; for (const [v, s] of [[0.7, 0.05], [0.1, 0.09], [0.9, 0.05], [0.35, 0.12], [1, 0.4]]) { if (reduced && v < 1) continue; await to(S, 'lit', v, s); } busy = false; if (e === epoch) opened(k); }));
    if (k === 'second') { if (X.open) return opened(k); let n = 0; const b = btn(P.ask[0], 'call', () => { if (busy) return; snd.knock([0]); if (!reduced) try { navigator.vibrate?.(12); } catch { /* 不支援震動就算了 */ } n++; if (n < 3) { b.lastChild.textContent = P.ask[n]; return; } busy = true; b.disabled = true; setTimeout(async () => { snd.unlatch(0.5); snd.creak(1.3, 0.35); const o = { a: 0 }, h = () => X.door(o.a); W.hooks.add(h); await to(o, 'a', 26, reduced ? 0.1 : 1.6, ease.out); W.hooks.delete(h); X.door(26); busy = false; if (e === epoch) opened(k); }, 650); }); return door(k, b); }
    if (k === 'shop') return opened(k);
    if (k === 'board') return door(k, btn(P.ask, 'call', about));
  }
  function about() {
    const A = T.about, ul = el('ul'); for (const [n, t, k] of A.doors) { const li = el('li'), b = el('button'); b.type = 'button'; b.append(el('b', '', n), el('span', '', t)); b.onclick = () => { sheet.shut(); visit(k); }; li.append(b); ul.append(li); }
    const f = el('p', 'find'); for (const [t, h] of [[A.line, LINKS.line], [A.ig, LINKS.ig]]) { const a = el('a', '', t); a.href = h; a.target = '_blank'; a.rel = 'noopener noreferrer'; f.append(a); } sheet(A.head, ...A.text.map((t) => lines('p', '', t)), ul, f);
  }
  async function visit(k) { epoch++; const e = epoch; panel(); hush(); S.gaze = null; place = k; to(S, 'card', 0, 0.5); turns(); if (await go(stop(k)) && e === epoch) { if (ORDER.includes(k)) show(k); return true; } return false; }
  function away() { epoch++; panel(); hush(); const s = { x: aim.x, y: EYE, z: tall() ? -6.4 : -6.0, pitch: -0.06, yaw: 0 }; place = null; to(S, 'card', 0, 0.6); turns(); go(s); }
  function stroll(x, z) { epoch++; panel(); hush(); place = null; to(S, 'card', 0, 0.6); go({ x: clamp(x, -6.4, 6.2), z: clamp(z, -6.9, -3.3), y: EYE, pitch: Math.max(aim.pitch, -0.12) }); turns(); }
  const near = (d) => { const list = d > 0 ? ORDER : [...ORDER].reverse(), X0 = { back: 4.9, second: 0.06, board: -2.62, shop: -4.95 }, i = list.indexOf(place); return i >= 0 ? list[i + 1] : list.find((k) => (X0[k] - (walk ? walk.b.x : aim.x)) * d < -1.1); };
  const turns = () => { $('left').disabled = !near(-1); $('right').disabled = !near(1); };

  /* ---------- 小機關 ---------- */
  let lastCard = 0, flip = 0; const day = () => { const d = new Date(); return d.getFullYear() * 372 + d.getMonth() * 31 + d.getDate(); };
  const toy = {
    async puddle() { if (place !== 'puddle' && !(await visit('puddle'))) return; const e = epoch; snd.step(1); let n; do n = 1 + Math.floor(Math.random() * 22); while (n === lastCard); lastCard = n; await to(S, 'card', 0, 0.35); if (e !== epoch) return; S.paintCard(n, CARDS[n]); snd.note(62 + (n * 7) % 12, 0.4); to(S, 'card', 1, 1.6, ease.out); panel(el('h2', '', CARDS[n].name), lines('p', '', CARDS[n].teaser), btn(T.gadgets.puddle.again, 'call', toy.puddle), link(T.ui.back, away)); $('live').textContent = T.gadgets.puddle.say(CARDS[n]); },
    plate() { const rear = flip % 360 === 0; flip += 180; snd.ratchet(0.8); to(S, 'plate', flip, 0.9, ease.back); if (rear) say(T.gadgets.plate.say, 5.5); else hush(); },
    mail() { snd.clink(0.7); const k = FIRST.knocks; sheet(T.gadgets.mail.head, lines('p', 'big', k[day() % k.length]), el('p', 'fine', T.gadgets.mail.again)); },
    cat() { snd.meow(0.8); if (!reduced) try { navigator.vibrate?.([20, 40, 20, 40, 20]); } catch { /* 不支援震動就算了 */ } const k = !seen.back && !S.lit ? 'back' : !seen.second && !X.open ? 'second' : 'shop', at = { back: [4.9, 0.2, -2.6], second: [0.1, 0.4, -2.2], shop: [-5, 0.2, -2.8] }[k]; S.gaze = at; setTimeout(() => { S.gaze = null; }, 4500); say(T.gadgets.cat.say[k]); if (!place) { const d = [at[0] - aim.x, ZW - aim.z]; setTimeout(() => { if (!walk && !place) { const yaw = clamp(Math.atan2(-d[0], d[1]), -limit(), limit()); go({ yaw }, 1.8); } }, 900); } },
  };

  /* ---------- 浮在畫面上的名字和光點 ---------- */
  const tags = [], nav = $('spots'); const spot = (k, p, isDoor) => { const b = el('button', 'spot ' + (isDoor ? 'tag' : 'toy')); b.type = 'button'; if (isDoor) b.append(el('span', '', T.places[k].tag)); else { b.append(el('i')); b.setAttribute('aria-label', T.gadgets[k].label); } b.onclick = () => { if (!drag?.moved) isDoor ? visit(k) : toy[k](); }; nav.append(b); tags.push({ b, k, p, isDoor, on: null }); };
  let drag = null; for (const k of ORDER) spot(k, [...TAG[k], ZW - 0.12], true); for (const k in TOYS) spot(k, TOYS[k], false);
  function spots() {
    for (const t of tags) { const c = m4.pt(cam.vp, t.p), x = (c[0] * 0.5 + 0.5) * innerWidth, y = (0.5 - c[1] * 0.5) * innerHeight, d = v3.len(v3.sub(t.p, cam.eye)), on = began && !walk && c[3] > 0 && x > 30 && x < innerWidth - 30 && y > 60 && y < innerHeight - 40 && (t.isDoor ? place !== t.k && !(place && Math.abs(t.p[0] - cam.eye[0]) > 3) : d < (t.k === 'puddle' ? 4.6 : 5.6) && place !== 'puddle' && !(place && y > innerHeight - act.offsetHeight - 50));
      if (on !== t.on) { t.on = on; t.b.classList.toggle('on', on); t.b.tabIndex = on ? 0 : -1; t.b.ariaHidden = on ? null : 'true'; } if (on) t.b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`; }
  }

  /* ---------- 手指、滑鼠、鍵盤、傾斜 ---------- */
  const FREE = '.tools,.panel,#over,#title,.turn';
  root.addEventListener('pointerdown', (e) => { if (!began || e.target.closest(FREE) || drag) return; drag = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), moved: false, spot: !!e.target.closest('.spot') }; });
  addEventListener('pointermove', (e) => {
    if (e.pointerType === 'mouse' && !drag) { tilt.x = e.clientX / innerWidth * 2 - 1; tilt.y = e.clientY / innerHeight * 2 - 1; } if (!drag || e.pointerId !== drag.id) return;
    if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) > 9) { drag.moved = true; root.classList.add('drag'); if (walk) { walk.ok(false); walk = null; } }
    if (drag.moved) { const k = 2 * tn / innerHeight * (phone ? 1.55 : 1.15); aim.yaw -= (e.clientX - drag.x) * k; aim.pitch += (e.clientY - drag.y) * k * 0.7; bound(); } drag.x = e.clientX; drag.y = e.clientY;
  });
  const lift = (e, cancel) => { if (!drag || e.pointerId !== drag.id) return; const d = drag; root.classList.remove('drag'); setTimeout(() => { if (drag === d) drag = null; }, 0); if (cancel || d.moved || d.spot || performance.now() - d.t > 600) return; tap(e.clientX, e.clientY); };
  addEventListener('pointerup', (e) => lift(e)); addEventListener('pointercancel', (e) => lift(e, true));
  function tap(x, y) {
    const r = ray(x, y), o = cam.eye, near2 = (p, q) => { const t = v3.dot(v3.sub(p, o), r); return t > 0 && v3.len(v3.sub(v3.mad(o, r, t), p)) < q; }; if (near2([CAT[0], CAT[1] + 0.14, CAT[2]], 0.17)) return toy.cat(); if (place === 'back' && !S.lit && near2(CORD, 0.14)) return act.querySelector('.btn')?.click();
    if (r[2] > 0.02) { const t = (ZW - o[2]) / r[2], p = v3.mad(o, r, t); if (p[1] > GY && t < 14) { for (const k in RECTS) { const q = RECTS[k]; if (p[0] > q[0] && p[0] < q[1] && p[1] > q[2] && p[1] < q[3]) { if (toy[k]) return toy[k](); if (place === k) return act.querySelector('.btn')?.click(); return visit(k); } } return; } }
    if (r[1] < -0.03) { const p = v3.mad(o, r, (GY - o[1]) / r[1]); if (((p[0] - PUD[0]) / PUD[2]) ** 2 + ((p[2] - PUD[1]) / PUD[3]) ** 2 < 1) return toy.puddle(); if (place === 'puddle') return; for (const k in MARKS) if (Math.hypot(p[0] - MARKS[k][0], p[2] - MARKS[k][1]) < 0.42) return visit(k); stroll(p[0], p[2] - 0.6); }
  }
  let base = null, felt = false; addEventListener('deviceorientation', (e) => {
    if (e.gamma == null || !phone) return; felt = true; const a = screen.orientation?.angle ?? window.orientation ?? 0, side = a === 90 ? e.beta : a === 270 || a === -90 ? -e.beta : e.gamma, up = a === 90 ? -e.gamma : a === 270 || a === -90 ? e.gamma : e.beta;
    if (!base || base[2] !== a || Math.abs(side - base[0]) > 80 || Math.abs(up - base[1]) > 80) base = [side, up, a]; base[0] += (side - base[0]) * 0.0016; base[1] += (up - base[1]) * 0.004;   // 慢慢把現在的拿法當成正中間
    tilt.yaw = clamp((side - base[0]) / 30, -1, 1) * 0.55; tilt.pitch = clamp((up - base[1]) / 30, -1, 1) * 0.20;
  });
  $('left').innerHTML = ICON.prev; $('right').innerHTML = ICON.next; for (const [id, d, t] of [['left', -1, T.ui.left], ['right', 1, T.ui.right]]) { $(id).setAttribute('aria-label', t); $(id).onclick = () => { const k = near(d); if (k) visit(k); }; }
  addEventListener('keydown', (e) => { if (!began) return; if (e.key === 'Escape') { if (!over.hidden) sheet.shut?.(); else if (!$('menuBox').hidden) menu(false); else if (place) away(); return; } if (!over.hidden) return; const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { const k = near(d); if (k) visit(k); } });

  /* ---------- 右上角 ---------- */
  const sound = $('sound'), burger = $('menu'), box = $('menuBox'), name = (b, t) => { b.setAttribute('aria-label', t); b.title = t; }, paint = () => { sound.innerHTML = snd.muted ? ICON.off : ICON.on; name(sound, snd.muted ? T.ui.soundOff : T.ui.soundOn); };
  snd.mute(!!read('localStorage', 'kitchen.silent')); paint(); burger.innerHTML = ICON.menu; name(burger, T.ui.menu); sound.onclick = () => { snd.mute(!snd.muted); save('localStorage', 'kitchen.silent', snd.muted || null); paint(); };
  const menu = (v) => { box.hidden = !v; burger.setAttribute('aria-expanded', v); if (!v) return; const item = (k) => { const a = el('a', '', T.places[k].tag); a.href = HREF[k]; return a; }, b = el('button', '', T.about.head); b.type = 'button'; b.onclick = () => { menu(false); about(); }; box.replaceChildren(item('back'), item('second'), item('shop'), b); };
  burger.onclick = () => menu(box.hidden); addEventListener('pointerdown', (e) => { if (!box.hidden && !e.target.closest('.tools')) menu(false); }, true);
  for (const k of ['pointerup', 'touchend', 'click', 'keydown']) addEventListener(k, () => { if (snd.on) snd.unlock(); }, true);

  /* ---------- 開場 ---------- */
  const g = $('go'); g.disabled = false; g.lastChild.textContent = T.go; let first = read('sessionStorage', 'lane.at');
  g.onclick = async () => {
    if (began) return; g.disabled = true; snd.unlock(); (globalThis.LANE_TILT || askTilt)(); for (const [k, v] of [['rain', 1], ['tone', 0.25], ['boil', 0.05]]) snd.set(k, v, 2);
    $('title').classList.add('out'); setTimeout(() => { $('title').hidden = true; root.classList.remove('on-title'); }, 700); if (first && STOPS[first]) { began = true; tools(); visit(first); return; }
    await go({ x: -0.1, z: tall() ? -6.1 : -5.6, yaw: 0, pitch: -0.05 }, 2.6); began = true; tools(); setTimeout(() => { if (!place) say(phone && !felt ? T.tiltOff : T.arrive[phone ? 'phone' : 'desk'], 5); }, 500);
  };
  const tools = () => { root.querySelector('.tools').hidden = false; $('left').hidden = $('right').hidden = false; turns(); };
  addEventListener('pageshow', (e) => { if (!e.persisted) return; root.classList.remove('leaving'); if (place) enter(place); for (const [k, v] of [['rain', 1], ['tone', 0.25]]) snd.set(k, v, 1); });   // 從門裡按上一頁回來
  let sized = innerWidth; addEventListener('resize', () => { if (innerWidth === sized) return; sized = innerWidth; if (place) go(stop(place), 0.6); });
  W.start(); requestAnimationFrame(() => document.body.classList.add('ready')); setTimeout(() => $('poster')?.remove(), 2500);
  if (/[?&]dev\b/.test(location.search)) Object.assign(window, { W, S, X, me, aim, visit, away, toy, tilt, enter, stop, act });
}
boot();
