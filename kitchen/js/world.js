/* 3D 世界：載入模型、燈光、鏡頭、湯鍋、後製。
   故事怎麼走寫在 night.js；這裡只管「看起來、動起來」。 */
import { createGL, decodeModel, Node, v3, quat, m4, clamp, mix, smooth } from './gl.js';
import * as S from './shaders.js';

export const POT = [0.545, 0.0605, 0.015];                       // 鍋底中心
const PIVOT = [0.02, 1.876, -0.06];                              // 燈繩掛在天花板的位置
export const CUT = [-0.535, 0.058, 0.212];                      // 白蘿蔔的切口
const SOUP_R = 0.1166, ONE = [1, 1, 1], I4 = m4.trs([0, 0, 0], [0, 0, 0, 1], 1);
const lin = (hex) => { const n = parseInt(hex.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255].map((c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }); };
export const ease = { io: (t) => t * t * t * (t * (t * 6 - 15) + 10), out: (t) => 1 - (1 - t) ** 3, in: (t) => t * t * t, lin: (t) => t, back: (t) => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2 };
export { v3, quat, m4, clamp, mix, smooth, Node, lin };

/* 鏡位：看著 at，從 dir 方向拍，畫面至少容納 w×h 公尺；直式、橫式都會自動退到剛好的距離 */
export const SHOTS = {
  title:  { at: [0.050, 0.385, -1.80], dir: [-0.004, 0.036, 1], w: 1.16, h: 2.12, fov: 44, focus: [0.06, 0.55, -1.8], ap: 0.50, full: 1, wide: { at: [-0.36, 0.50, -1.80], w: 1.9, h: 1.36 } },
  lamp:   { at: [0.045, 0.600, -0.60], dir: [-0.02, -0.02, 1], w: 0.46, h: 0.74, fov: 40, focus: [0.08, 0.50, -0.03], ap: 0.55 },
  table:  { at: [0, 0.015, 0.035], dir: [0, 1, 0.92], w: 0.66, h: 0.42, fov: 32, focus: [0, 0.04, 0.06], ap: 0.75 },
  tableP: { at: [0, 0.015, 0.045], dir: [0, 1, 0.80], w: 0.43, h: 0.62, fov: 34, focus: [0, 0.04, 0.06], ap: 0.70 },
  chest:  { at: [-0.385, 0.075, -0.09], dir: [0.36, 0.62, 1], w: 0.36, h: 0.30, fov: 34, focus: [-0.385, 0.06, -0.07], ap: 1.0 },
  drawer: { at: [-0.372, 0.040, -0.022], dir: [0.16, 1.45, 0.72], w: 0.30, h: 0.25, fov: 34, focus: [-0.372, 0.03, -0.03], ap: 0.9 },
  door:   { eye: [0.040, 0.56, -0.24], at: [0.060, 0.555, -1.80], fov: 45, fovL: 40, lift: 0.26, focus: [0.06, 0.62, -1.8], ap: 0.55 },
  close:  { eye: [0.050, 0.62, -0.62], at: [0.060, 0.655, -1.80], fov: 40, fovL: 36, lift: 0.22, focus: [0.06, 0.66, -1.8], ap: 0.55 },
  // 切菜、煮湯：手邊的東西在前面，門外的人一直在後面
  cut:    { eye: [-0.70, 0.30, 0.80], at: [-0.34, 0.13, -0.5], fov: 52, lift: 0.18, focus: [-0.515, 0.05, 0.21], ap: 0.62, wide: { eye: [-0.74, 0.34, 0.88], at: [-0.16, 0.10, -0.5], fov: 49, lift: 0.24 } },
  cutLook: { eye: [-0.66, 0.44, 0.60], at: [0.03, 0.46, -1.80], fov: 36, fovL: 34, lift: 0.26, focus: [0.06, 0.6, -1.8], ap: 0.70 },
  pot:    { eye: [0.74, 0.46, 0.70], at: [0.36, 0.24, -0.5], fov: 52, lift: 0.18, focus: [0.545, 0.13, 0.03], ap: 0.62, wide: { eye: [0.88, 0.46, 0.74], at: [0.24, 0.19, -0.5], fov: 48, lift: 0.26 } },
  potNear: { eye: [0.71, 0.42, 0.56], at: [0.37, 0.24, -0.5], fov: 50, lift: 0.17, focus: [0.545, 0.15, 0.05], ap: 0.62, wide: { eye: [0.82, 0.42, 0.60], at: [0.27, 0.20, -0.5], fov: 47, lift: 0.26 } },
  potUp:  { at: [0.545, 0.135, 0.015], dir: [0.12, 1, 0.52], w: 0.29, h: 0.27, fov: 34, focus: [0.545, 0.13, 0.03], ap: 1.0 },
  knob:   { at: [0.375, 0.02, -1.78], dir: [-0.30, 0.30, 1], w: 0.27, h: 0.27, fov: 30, focus: [0.408, 0.01, -1.76], ap: 0.9 },
  lock:   { at: [0.404, 0.000, -1.772], dir: [-0.62, 0.30, 1], w: 0.185, h: 0.185, fov: 30, focus: [0.406, 0.0, -1.765], ap: 0.8 },
  clock:  { at: [0.92, 0.92, -1.74], dir: [-0.34, -0.10, 1], w: 0.42, h: 0.40, fov: 30, focus: [0.92, 0.92, -1.72], ap: 0.8 },
  mirror: { eye: [0.0, 0.62, -2.46], at: [0.0, 0.60, -1.00], fov: 42, lift: 0.20, focus: [0.0, 0.55, -1.15], ap: 0.85, wide: { eye: [0.0, 0.61, -2.32], at: [0.0, 0.575, -1.00], fov: 43, lift: 0.42 } },
  bowl:   { at: [0.02, 0.060, -0.06], dir: [-0.10, 0.62, -1], w: 0.225, h: 0.21, fov: 34, focus: [0.02, 0.06, -0.10], ap: 1.05 },
};

export async function createWorld(canvas, { base = './assets/', quality = null, onProgress = () => {}, reduced = false } = {}) {
  const G = createGL(canvas); if (!G) return null; const { gl } = G;
  const mobile = matchMedia('(pointer:coarse)').matches, Q = quality ?? (mobile ? 1 : 2);
  const cfg = [{ sm: 1024, nb: 6, nf: 8, ms: 2, taps: 18, px: 0.62e6 }, { sm: 1536, nb: 9, nf: 13, ms: 4, taps: 28, px: 1.35e6 }, { sm: 2048, nb: 12, nf: 18, ms: 4, taps: 40, px: 2.1e6 }][Q];
  const sd = S.shadowDefs(cfg.nb, cfg.nf), P = {}, prog = (n, vs, fs, d = {}) => { P[n] = G.program(vs, fs, { ...sd, ...d }); };

  /* ---------- 載入 ---------- */
  let total = 1, done = 0; const tick = () => { done++; onProgress(clamp(done / total)); };
  const track = (p) => { total++; return p.then((r) => { tick(); return r; }); };
  // 網路斷一下很常見：隔一秒、三秒再試，真的不行才放棄
  const retry = async (f) => { for (const s of [1, 3]) try { return await f(); } catch { await new Promise((r) => setTimeout(r, s * 1000)); } return f(); };
  const json = (u) => retry(() => fetch(base + u).then((r) => { if (!r.ok) throw new Error('載入失敗 ' + u); return r.json(); })), picture = (u) => retry(() => G.loadImage(base + 't/' + u));
  const T = {}, texP = {}, models = {};
  const image = (f, o) => track(picture(f)).then((i) => G.texImage(i, o));
  const tex = (n) => texP[n] ??= Promise.all([image(n + '_a.webp', { srgb: true }), image(n + '_n.jpg')]).then(([a, nr]) => (T[n] = { a, n: nr }));
  const load = (name) => models[name] ??= track(json(`m/${name}.json`)).then(async (j) => {
    const parts = decodeModel(j).map((d) => ({ g: d.g, tex: d.g.tex === 'own' ? name : d.g.tex, mesh: G.mesh(d) }));
    await Promise.all([...new Set(parts.map((p) => p.tex))].map(tex)); return parts;
  });
  // 貼圖個別的調整：法線強度、粗糙度、明度
  const TUNE = { counter: { ns: 0.6, rg: 1.05 }, cabinet: { ns: 0.8 }, plaster: { ns: 0.8 }, enamel: { ns: 0.5 }, glaze: { ns: 0.6 }, linen: { ns: 0.9 }, steel: { ns: 0.28 } };

  const env = async () => {
    const [L, img] = await Promise.all([track(json('light.json')), track(picture('env.png'))]);
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data, H = img.height / 2;
    ['EL', 'EW'].forEach((k, i) => { let y0 = i * H; T[k] = G.texHalf(L.lev.map(([w, h]) => { const o = new Float32Array(w * h * 4); for (let y = 0; y < h; y++) for (let q = 0; q < w; q++) { const s = ((y0 + y) * c.width + q) * 4, t = (y * w + q) * 4; for (let b = 0; b < 3; b++) o[t + b] = Math.exp(d[s + b] / 255 * L.env[i][1] + L.env[i][0]) - 1e-4; o[t + 3] = 1; } y0 += h; return { w, h, d: o }; })); });
    return L;
  };

  /* ---------- 狀態 ---------- */
  const st = {
    t: 0, frame: 0, lamp: 0, buzz: 0, ext: 1, rain: 1, flash: 0, exposure: 1, flip: 0, vig: 0.55, cold: 0, grain: 0.042, bloom: 0.055, dust: 1, amb: 1, black: 0,
    man: { a: 0.62, dist: 0.85, x: 0, y: 0, s: 1, follow: 1 }, sweep: [0.40, 0.66, 3.2], fog: 0, side: 0,
    soup: { on: true, level: 0.0705, broth: lin('#e2c8a0'), swirl: lin('#e2c8a0'), mix: 0, boil: 0.06, foam: 0, oil: 0.25, dome: 0, over: 0, puff: 1 },
    bowlSoup: { on: false, broth: lin('#e2c8a0'), oil: 0.5, foam: 0 }, steam: { pot: 0.5, bowl: 0 }, flame: 0, pivot: [...PIVOT],
  };
  const LC = [0.893, 0.608, 0.333].map((c) => c * 1.5);                // 燈的總強度（含燈罩反光）
  const nodes = {}, add = (n, o = {}) => (nodes[n] = new Node({ name: n, ...o })), draws = [];
  const lampNode = add('lamp', { cast: false }), bulb = add('bulb', { parent: lampNode, pos: [0, 0.029, 0], cast: false });
  const door = add('door', { pos: [-0.343, 0, -1.8], amb: 0.45 });
  add('knob', { parent: door, pos: [0.751, 0.045, 0.021], amb: 0.45 });
  add('drawer', { pos: [-0.415 + Math.sin(17 * Math.PI / 180) * 0.1025, 0.0155, -0.185 + Math.cos(17 * Math.PI / 180) * 0.1025], q: quat.euler(0, 17, 0), amb: 0.8 }).home = [-0.415 + Math.sin(17 * Math.PI / 180) * 0.1025, 0.0155, -0.185 + Math.cos(17 * Math.PI / 180) * 0.1025];
  add('key', { on: false }); add('slip', { on: false });
  add('knife', { pos: [-0.435, 0.028, 0.325], q: quat.euler(90, 192, 0) });
  add('daikon', { pos: [...CUT], q: quat.euler(0, 5, 0), occ: [-0.055, 0, 0, 0.034] });
  add('bowl', { on: false }); add('grille', { pos: [-0.935, 0.66, -1.86], amb: 0.4 });
  add('clock', { pos: [0.92, 0.92, -1.745], amb: 0.7 }); add('hourhand', { parent: nodes.clock, amb: 0.7 }); add('minutehand', { parent: nodes.clock, amb: 0.7 }); add('sechand', { parent: nodes.clock, amb: 0.7 });
  add('lid', { pos: [0.93, 0.001, -0.12] }); add('figure', { on: false, amb: 0.35, ns: 1 });
  const slices = [0, 1, 2, 3, 4].map((i) => add('slice' + i, { on: false, model: 'slice' + (i % 3) }));

  /* ---------- 補間 ---------- */
  const tweens = [];
  const to = (o, k, v, dur = 0.6, e = ease.io) => new Promise((ok) => {
    for (let i = tweens.length - 1; i >= 0; i--) if (tweens[i].o === o && tweens[i].k === k) { tweens[i].ok(); tweens.splice(i, 1); }
    if (dur <= 0) { o[k] = v; return ok(); }
    tweens.push({ o, k, a: Array.isArray(o[k]) ? [...o[k]] : o[k], b: v, t: 0, dur, e, ok, q: k === 'q' });
  });
  const stepTweens = (dt) => { for (const w of [...tweens]) { w.t += dt; const x = Math.min(1, w.t / w.dur), y = w.e(x); w.o[w.k] = w.q ? quat.slerp(w.a, w.b, y) : Array.isArray(w.a) ? w.a.map((c, i) => mix(c, w.b[i], y)) : mix(w.a, w.b, y); if (x >= 1) { const i = tweens.indexOf(w); if (i >= 0) tweens.splice(i, 1); w.ok(); } } };

  /* ---------- 鏡頭 ---------- */
  const cam = { a: SHOTS.title, b: SHOTS.title, t: 1, dur: 1, e: ease.io, fd: 2.7, focus: null, rate: 3.2, shake: 0, eye: [0, 0, 1], px: 0, py: 0, tx: 0, ty: 0, near: 1 };
  let W = 0, H = 0, scale = 1, aspect = 1;
  const resolve = (s) => { if (aspect > 1 && s.wide) s = { ...s, ...s.wide }; if (s.eye) { const e = v3.sub(s.eye, s.at), a = s.fovL && aspect > 1 ? s.fovL : s.fov; return { at: s.at, dir: v3.norm(e), d: v3.len(e), fov: a, lift: aspect < 0.8 ? (s.lift ?? 0.2) : (s.lift ?? 0.2) * 0.5, ap: s.ap, focus: s.focus || s.at }; } const safe = s.full ? 1 : aspect < 0.8 ? 0.64 : aspect < 1.25 ? 0.72 : 0.80, tn = Math.tan(s.fov * Math.PI / 360), d = Math.max(s.h / safe / 2 / tn, s.w / 2 / (tn * aspect)); return { at: s.at, dir: v3.norm(s.dir), d, fov: s.fov, lift: s.full ? (s.lift || 0) : 1 - safe, ap: s.ap, focus: s.focus || s.at }; };
  const shoot = (s, dur = 2.4, e = ease.io) => { const n = typeof s === 'string' ? SHOTS[s] : s; cam.a = cam.t >= 1 ? cam.b : { ...freeze() }; cam.b = n; cam.t = dur > 0 ? 0 : 1; cam.dur = dur; cam.e = e; cam.focus = null; if (dur <= 0) cam.snap = true; return new Promise((ok) => { cam.ok = ok; if (dur <= 0) ok(); }); };
  let cur = null; const freeze = () => ({ frozen: cur, focus: cur.focus });
  const pick = (s) => (s.frozen ? s.frozen : resolve(s));
  const stepCam = (dt) => {
    if (cam.t < 1) { cam.t = Math.min(1, cam.t + dt / cam.dur); if (cam.t >= 1 && cam.ok) cam.ok(); }
    const a = pick(cam.a), b = pick(cam.b), k = cam.e(cam.t); const dir = v3.norm(v3.mix(a.dir, b.dir, k));
    cur = { at: v3.mix(a.at, b.at, k), dir, d: Math.exp(mix(Math.log(a.d), Math.log(b.d), k)), fov: mix(a.fov, b.fov, k), lift: mix(a.lift, b.lift, k), ap: mix(a.ap, b.ap, k), focus: cam.focus || b.focus };
    const s = 1 - Math.exp(-dt * 3.0); cam.px += (cam.tx - cam.px) * s; cam.py += (cam.ty - cam.py) * s;
    const m = reduced ? 0 : 1, t = st.t, r = v3.norm(v3.cross([0, 1, 0], dir)), u = v3.cross(dir, r), br = 0.0022 * cur.d * m, back = cur.d * (1 + Math.abs(st.side) * 0.55), k2 = 0.045 * Math.min(cur.d, 1.5) * m;
    const n1 = Math.sin(t * 0.61) * 0.6 + Math.sin(t * 1.13 + 1) * 0.4, n2 = Math.sin(t * 0.83 + 2) * 0.6 + Math.sin(t * 0.47) * 0.4, sh = cam.shake * 0.0022 * m;
    let eye = v3.mad(cur.at, dir, back); eye = v3.mad(eye, r, cam.px * k2 + n1 * br + (Math.sin(t * 61) + Math.sin(t * 43.7)) * sh * 0.5); eye = v3.mad(eye, u, cam.py * k2 * 0.6 + n2 * br + (Math.sin(t * 57) + Math.sin(t * 39.1)) * sh * 0.5);
    const at = v3.mad(cur.at, u, Math.sin(t * 53) * sh * 0.35); cam.eye = eye;
    const view = m4.look(eye, at), proj = m4.persp(cur.fov, aspect, 0.04, 9); proj[9] -= cur.lift; proj[8] -= st.side; cam.vp = m4.mul(proj, view); cam.right = [view[0], view[4], view[8]];
    const fd = v3.len(v3.sub(cur.focus, eye)); cam.fd = cam.snap ? fd : cam.fd + (fd - cam.fd) * (1 - Math.exp(-dt * cam.rate)); cam.snap = false; cam.ap = cur.ap;
  };
  const focusOn = (p, rate = 3.2) => { cam.focus = p; cam.rate = rate; };
  const project = (p) => { const c = m4.pt(cam.vp, p); return [(c[0] * 0.5 + 0.5) * canvas.clientWidth, (0.5 - c[1] * 0.5) * canvas.clientHeight, c[3]]; };

  // 畫面上某個位置（-1～1）、離鏡頭 depth 公尺的點；以及讓一張紙正對鏡頭的方向
  const place = (nx, ny, depth, s) => { const c = s ? resolve(s) : cur, d = v3.norm(c.dir), r = v3.norm(v3.cross([0, 1, 0], d)), u = v3.cross(d, r), tn = Math.tan(c.fov * Math.PI / 360) * depth, eye = v3.mad(c.at, d, c.d); return v3.mad(v3.mad(v3.mad(eye, d, -depth), r, (nx - st.side) * tn * aspect), u, (ny - c.lift) * tn); };
  const facing = (roll = 0, s) => { const d = v3.norm((s ? resolve(s) : cur).dir), r = v3.norm(v3.cross([0, 1, 0], d)), u = v3.cross(d, r); return quat.mul(quat.axis(d, roll), quat.basis(r, d, v3.mul(u, -1))); };

  /* ---------- 燈：搖晃與閃爍 ---------- */
  const sw = { a: 0, b: 0, va: 0, vb: 0 };
  const swing = (x, z = 0) => { sw.va += x; sw.vb += z; };
  let lampPos = [0.02, 0.745, -0.06], lampAxis = [0, -1, 0], lampRim = [0.02, 0.7265, -0.06], lampVP, lampNow = 0;
  const TAN = 1.80;
  const stepLamp = (dt) => {
    const n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n; for (let i = 0; i < n; i++) { sw.va += (-8.52 * sw.a - 0.34 * sw.va) * h; sw.a += sw.va * h; sw.vb += (-8.52 * sw.b - 0.34 * sw.vb) * h; sw.b += sw.vb * h; }
    const br = reduced ? 0 : 0.0035, q = quat.mul(quat.axis([0, 0, 1], (sw.a + Math.sin(st.t * 0.9) * br) * 57.3), quat.axis([1, 0, 0], (sw.b + Math.sin(st.t * 0.67 + 1) * br) * 57.3));
    lampNode.q = q; lampNode.pos = v3.add(st.pivot, quat.rot(q, [0, -1.15, 0])); lampPos = v3.add(st.pivot, quat.rot(q, [0, -1.131, 0])); lampRim = v3.add(st.pivot, quat.rot(q, [0, -1.1495, 0])); lampAxis = quat.rot(q, [0, -1, 0]);
    const f = Math.sin(st.t * 91) * Math.sin(st.t * 37.3) * Math.sin(st.t * 11.7); lampNow = st.lamp * (1 - st.buzz * clamp(0.35 + f * 1.4)) * (1 + 0.012 * Math.sin(st.t * 7.1) * Math.sin(st.t * 3.3));
    lampVP = m4.mul(m4.persp(2 * Math.atan(TAN) * 180 / Math.PI, 1, 0.12, 3.0), m4.look(lampPos, v3.add(lampPos, lampAxis), [0, 0, -1]));
  };

  /* ---------- 湯鍋：漣漪、掉進去的食材 ---------- */
  const rip = new Float32Array(24).fill(9); let ripI = 0;
  const ripple = (x, z, k = 1) => { rip.set([x - POT[0], z - POT[2], 0, k], ripI * 4); ripI = (ripI + 1) % 6; };
  const level = () => POT[1] + st.soup.level + st.soup.dome * 0.6;
  const groups = [];                                                     // 每種食材一組 instance
  const pieceGroup = (id, parts) => { let g = groups.find((x) => x.id === id); if (!g) { const ps = parts.filter((p) => p.g.pcs.length); g = { id, ps, list: [], var: ps.flatMap((p) => p.g.pcs.map((c) => ({ p, c }))) }; ps.forEach((p) => { p.inst = gl.createBuffer(); p.data = new Float32Array(120 * 8); gl.bindBuffer(gl.ARRAY_BUFFER, p.inst); gl.bufferData(gl.ARRAY_BUFFER, p.data.byteLength, gl.DYNAMIC_DRAW); }); groups.push(g); } return g; };
  let onSplash = () => {};
  const drop = (id, parts, { sink = 0, melt = 0, spread = 0.05, h = 0.36, scale: s0 = 1 } = {}) => {
    const g = pieceGroup(id, parts); if (!g.var.length || g.list.length >= 110) return; const v = (Math.random() * g.var.length) | 0, a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * spread;
    g.list.push({ k: v, r: g.var[v].c.r * s0, s: s0 * (0.92 + Math.random() * 0.16), p: [POT[0] + Math.cos(a) * r, POT[1] + h + Math.random() * 0.03, POT[2] + Math.sin(a) * r], v: [(Math.random() - 0.5) * 0.10, -0.7, (Math.random() - 0.5) * 0.10], q: quat.euler(Math.random() * 360, Math.random() * 360, 0), ax: v3.norm([Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5]), w: 260 * (Math.random() - 0.5), wet: 0, sink: sink * (0.4 + Math.random() * 1.2), melt, ph: Math.random() * 6, up: g.var[v].c.up, h: g.var[v].c.h });
  };
  const stepPieces = (dt) => {
    const all = groups.flatMap((g) => g.list.filter((o) => !o.fix)), lv = level(), b = st.soup.boil;
    for (const o of all) {
      if (!o.wet) { o.v[1] -= 9.8 * dt; o.p = v3.mad(o.p, o.v, dt); o.q = quat.mul(quat.axis(o.ax, o.w * dt), o.q); if (o.p[1] < lv + o.r * 0.3) { o.wet = 1e-4; ripple(o.p[0], o.p[2], clamp(o.r * 45, 0.12, 1)); onSplash(o.r); o.v = [o.v[0] * 0.5, -0.16, o.v[2] * 0.5]; } continue; }
      o.wet += dt; const x = o.p[0] - POT[0], z = o.p[2] - POT[2], d = Math.hypot(x, z) + 1e-5, lim = SOUP_R - o.r - 0.004, w = 0.10 + b * 0.9, ty = lv + 0.0012 - o.h * o.s * 0.36 - Math.min(0.05, Math.max(0, o.wet - 0.5) * o.sink * 0.02) + Math.sin(st.t * (1.3 + b * 7) + o.ph) * (0.0008 + b * 0.0055);
      o.v[1] += ((ty - o.p[1]) * 90 - o.v[1] * 9) * dt; const cx = Math.sin(st.t * 0.7 + o.ph * 3) * (0.004 + b * 0.05), cz = Math.cos(st.t * 0.9 + o.ph * 5) * (0.004 + b * 0.05); const dr = 1 - Math.exp(-dt * 1.6);
      o.v[0] += (-z * w + cx - o.v[0]) * dr; o.v[2] += (x * w + cz - o.v[2]) * dr; if (d > lim) { const k = (d - lim) * 14; o.v[0] -= x / d * k * dt * 10; o.v[2] -= z / d * k * dt * 10; o.p[0] = POT[0] + x / d * Math.min(d, lim + 0.004); o.p[2] = POT[2] + z / d * Math.min(d, lim + 0.004); }
      if (o.r > 0.006) for (const k of all) if (k !== o && k.wet && k.r > 0.006) { const ax = o.p[0] - k.p[0], az = o.p[2] - k.p[2], dd = Math.hypot(ax, az) + 1e-5, m = (o.r + k.r) * 0.72; if (dd < m) { o.v[0] += ax / dd * (m - dd) * 26 * dt; o.v[2] += az / dd * (m - dd) * 26 * dt; } }
      o.p = v3.mad(o.p, o.v, dt); const ax = [0, 0, 0]; ax[o.up] = 1; const u = quat.rot(o.q, ax), tl = v3.cross(u, [0, 1, 0]); o.q = quat.mul(quat.axis(tl, v3.len(tl) * 57.3 * (1 - Math.exp(-dt * 5))), o.q);
      o.q = quat.mul(quat.axis(o.ax, o.w * Math.exp(-o.wet * 2.2) * dt + (b * 40 + 2) * Math.sin(st.t + o.ph) * dt), o.q); if (o.melt) { o.s -= dt * o.melt * o.s; }
    }
    for (const g of groups) g.list = g.list.filter((o) => o.s > 0.15);
  };
  const garnish = (list, n = 7) => {
    const b = m4.pt(nodes.bowl.world(), [0, 0.0535, 0]); let i = 0;
    for (const { id, parts } of list) {
      const g = pieceGroup('b' + id, parts); if (!g.var.length) continue;
      for (let k = 0; k < Math.ceil(n / list.length); k++, i++) { const a = i * 2.4 + 0.5, r = 0.012 + 0.033 * Math.sqrt((i % 7) / 7), v = (k * 7 + id) % g.var.length, c = g.var[v].c, s1 = Math.min(1, 0.0125 / c.w), lay = c.up === 1 ? quat.id() : c.up === 0 ? quat.euler(0, 0, 90) : quat.euler(-90, 0, 0); g.list.push({ k: v, fix: 1, r: c.r * s1, s: s1, wet: 1, p: [b[0] + Math.cos(a) * r, b[1] + 0.0010 - c.h * s1 * 0.25, b[2] + Math.sin(a) * r], v: [0, 0, 0], q: quat.mul(quat.euler(i * 47 % 16 - 8, i * 97, i * 31 % 16 - 8), lay), ax: [0, 1, 0], w: 0, sink: 0, melt: 0, ph: i }); }
    }
  };
  const stream = { on: 0, a: 0, b: 0, col: [0.8, 0.5, 0.1], solid: 0, w: 0.0032 };
  const stepStream = (dt) => { if (stream.on) { stream.b = Math.min(1, stream.b + dt * 3.4); stream.a = 0; if (stream.b >= 1 && Math.random() < dt * 16) ripple(POT[0] - 0.012 + (Math.random() - 0.5) * 0.006, POT[2] + 0.01, 0.45); } else if (stream.b > 0) { stream.a += dt * 3.2; if (stream.a >= stream.b) { stream.a = stream.b = 0; } } };

  /* ---------- 畫面 ---------- */
  prog('obj', S.VS, S.FS_OBJ); prog('lm', S.VS, S.FS_OBJ, { LM: 1 }); prog('liq', S.VS, S.FS_OBJ, { LIQ: 1 }); prog('glass', S.VS, S.FS_OBJ, { GLASS: 1 }); prog('inst', S.VS, S.FS_OBJ, { INST: 1 });
  prog('sh', S.VS_SHADOW, S.FS_NONE); prog('shi', S.VS_SHADOW, S.FS_NONE, { INST: 1 });
  prog('soup', S.VS_SOUP, S.FS_SOUP); prog('foam', S.VS_FOAM, S.FS_FOAM); prog('door', S.VS, S.FS_DOOR); prog('win', S.VS, S.FS_WINDOW); prog('steam', S.VS_BILL, S.FS_STEAM); prog('flame', S.VS_BILL, S.FS_FLAME); prog('dust', S.VS_DUST, S.FS_DUST); prog('stream', S.VS_STREAM, S.FS_STREAM);
  prog('down', S.VS_FULL, S.FS_DOWN); prog('up', S.VS_FULL, S.FS_UP); prog('dof', S.VS_FULL, S.FS_DOF, { TAPS: cfg.taps }); prog('soft', S.VS_FULL, S.FS_SOFT); prog('final', S.VS_FULL, S.FS_FINAL);

  const grid = (nu, nv, f) => { const p = [], id = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) p.push(...f(i / nu, j / nv)); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i; id.push(a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1); } return G.mesh({ P: new Float32Array(p), I: new Uint16Array(id) }); };
  const quadMesh = (x0, x1, y0, y1) => G.mesh({ P: new Float32Array([x0, y0, 0, x1, y0, 0, x1, y1, 0, x0, y1, 0]), N: new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]), U: new Float32Array([x0, y0, x1, y0, x1, y1, x0, y1]), I: new Uint16Array([0, 1, 2, 0, 2, 3]) });
  const M = { soup: grid(72, 22, (u, v) => [Math.cos(u * 6.28318531) * v, 0, Math.sin(u * 6.28318531) * v]), foam: grid(360, 60, (u, v) => [u, v, 0]), glass: quadMesh(0.108, 0.698, 0.006, 1.002), win: quadMesh(-1.235, -0.635, 0.24, 1.08) };

  let sh = [], TG = null;
  const [L] = await Promise.all([env(), image('lm_lamp.jpg', { wrap: false, mips: false }).then((t) => (T.LL = t)), image('lm_ext.jpg', { wrap: false, mips: false }).then((t) => (T.LW = t)), image('haitang_n.jpg').then((t) => (T.hai = t)), image('shade.png', { wrap: false }).then((t) => (T.shade = t)), image('city.jpg', { wrap: false }).then((t) => (T.city = t)), image('noise.png').then((t) => (T.noise = t)),
    ...['static', ...Object.keys(nodes).map((n) => nodes[n].model || n)].filter((n, i, a) => a.indexOf(n) === i && n !== 'figure' && n !== 'bowl').map((n) => load(n))]);
  const stat = await models.static; for (const n in nodes) { const m = nodes[n].model || n; if (m !== 'figure' && m !== 'bowl') nodes[n].parts = await models[m]; }
  const later = () => Promise.all(['figure', 'bowl'].map(async (n) => { nodes[n].parts = await load(n); }));
  const shadowT = G.shadowTarget(cfg.sm);

  const resize = () => {
    const w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight, dpr = Math.min(devicePixelRatio || 1, 2.5); const k = Math.min(dpr, Math.sqrt(cfg.px / (w * h))) * scale; setSize(Math.max(2, Math.round(w * k)), Math.max(2, Math.round(h * k)));
  };
  let half = true;
  const setSize = (w, h) => {
    if (w === W && h === H && TG) return; W = w; H = h; aspect = w / h; canvas.width = w; canvas.height = h; if (TG) Object.values(TG).flat().forEach((t) => t.free());
    const mk = () => ({ main: G.target(w, h, { samples: cfg.ms, depth: true, half }), h1: G.target(Math.ceil(w / 2), Math.ceil(h / 2), { half }), h2: G.target(Math.ceil(w / 2), Math.ceil(h / 2), { half }), bl: [2, 3, 4, 5, 6].map((i) => G.target(Math.max(2, w >> i), Math.max(2, h >> i), { half })), bu: [2, 3, 4, 5].map((i) => G.target(Math.max(2, w >> i), Math.max(2, h >> i), { half })) });
    TG = mk(); if (!TG.main.ok || !TG.h1.ok) { half = false; Object.values(TG).flat().forEach((t) => t.free()); TG = mk(); }
  };

  const bind = (t) => { gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.fb : null); gl.viewport(0, 0, t ? t.w : W, t ? t.h : H); };
  let common = {};
  const use = (n) => { const p = P[n].use(); p.set(common); return p; };
  const each = (fn) => { for (const n in nodes) { const o = nodes[n]; if (o.parts && o.parts.length && o.shown()) fn(o); } for (const o of extras) if (o.parts && o.shown()) fn(o); };
  const extras = [];                                                     // 桌上的六樣食材等，由 night.js 加進來
  const drawParts = (o, prg, filt, mat) => { for (const p of o.parts) { if (!filt(p) || o.skip === p.tex) continue; const g = p.g, t = T[p.tex], k = TUNE[p.tex] || {}; if (!t) continue; prg.set({ uM: mat, tA: t.a, tN: t.n, uMetal: g.metal, uGlow: g.glow * (p.tex === 'bulb' ? 5 : 5.5), uNS: (k.ns ?? 0.9) * (o.ns ?? 1), uRg: k.rg ?? 1, uGain: k.gain || ONE, uAmb: (o.amb ?? 1) * st.amb, uCol: g.col || [1, 1, 1], uAdd: o.hot ? [o.hot, o.hot * 0.8, o.hot * 0.55] : [0, 0, 0] }); p.mesh.draw(0, g.base); } };
  const drawInst = (g, prg, full) => {
    for (const p of g.ps) {
      let off = 0; const rng = p.g.pcs.map((c) => { const s = off; for (const o of g.list) if (g.var[o.k].c === c && off < 120) { p.data.set([o.p[0], o.p[1], o.p[2], o.s, ...o.q], off * 8); off++; } return [s, off - s]; }); if (!off) continue;
      gl.bindVertexArray(p.mesh.vao); gl.bindBuffer(gl.ARRAY_BUFFER, p.inst); gl.bufferSubData(gl.ARRAY_BUFFER, 0, p.data, 0, off * 8);
      if (full) { const t = T[p.tex]; prg.set({ tA: t.a, tN: t.n, uMetal: 0, uGlow: 0, uNS: 0.9, uRg: 0.62, uGain: ONE, uAmb: 1, uAdd: [0, 0, 0] }); }
      p.g.pcs.forEach((c, i) => { const [s, n] = rng[i]; if (!n) return; prg.set({ uM: m4.trs([0, 0, 0], [0, 0, 0, 1], 1), uPc: c.c }); for (const [l, o] of [[6, 0], [7, 16]]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 32, s * 32 + o); gl.vertexAttribDivisor(l, 1); } gl.drawElementsInstanced(gl.TRIANGLES, c.count, p.mesh.type, c.start * p.mesh.bpe, n); });
    }
  };
  
  function render() {
    const s = st.soup, EL = lampNow, EW = st.ext * (1 + st.flash * 1.6); st.frame++;
    sh = L.sh[0].map((r, i) => r.map((c, k) => c * EL * L.k[0] + L.sh[1][i][k] * EW * L.k[1])).flat();
    common = { uVP: cam.vp, uEye: cam.eye, uLP: lampPos, uLO: lampRim, uLC: v3.mul(LC, lampNow), uLX: lampAxis, uTW: ONE, uSh: new Float32Array(sh), uFP: [POT[0], 0.045, POT[2]], uFC: [0.0002 * st.flame, 0.0006 * st.flame, 0.0016 * st.flame], uEL: EL * L.k[0], uEW: EW * L.k[1], uFocus: cam.fd, uAp: cam.ap, uT: st.t, uLods: 5, uFr: reduced ? 0 : st.frame % 64, uSM: lampVP, uSR: [0.12, 3.0, TAN], tEL: T.EL, tEW: T.EW, tSD: shadowT.tex, tSC: shadowT.tex };
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.depthMask(true);
    if (lampNow > 0.002) {
      bind(shadowT); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.2, 2);
      const p = P.sh.use(); p.set({ uVP: lampVP, uM: I4 }); for (const q of stat) if (q.tex !== 'plaster') q.mesh.draw(); each((o) => { if (o.cast === false) return; p.set({ uM: o.world() }); for (const q of o.parts) if (q.g.kind !== 'glass') q.mesh.draw(0, q.g.base); });
      const pi = P.shi.use(); pi.set({ uVP: lampVP }); for (const g of groups) if (g.list.length) drawInst(g, pi, false); gl.disable(gl.POLYGON_OFFSET_FILL);
    }
    bind(TG.main); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    // 靜態場景（烘焙光照）
    const occ = new Float32Array(32); let on = 0; each((o) => { if (o.occ && on < 8) { const w = m4.pt(o.world(), o.occ); occ.set([w[0], w[1], w[2], o.occ[3] * (typeof o.s === 'number' ? o.s : 1)], on++ * 4); } });
    let p = use('lm'); p.set({ tLL: T.LL, tLW: T.LW, uLS: [L.lm[0] * L.k[0], L.lm[1] * L.k[1]], uOcc: occ, uOccN: on }); drawParts({ parts: stat }, p, () => true, I4);
    p = use('obj'); p.set({ uOccN: 0 }); each((o) => drawParts(o, p, (q) => q.g.kind === 'std', o.world()));
    if (groups.some((g) => g.list.length)) { p = use('inst'); p.set({ uOccN: 0 }); for (const g of groups) if (g.list.length) drawInst(g, p, true); }
    p = use('liq'); p.set({ uOccN: 0 }); each((o) => drawParts(o, p, (q) => q.g.kind === 'liquid', o.world()));
    if (s.on) { p = use('soup'); p.set({ tNo: T.noise, uC: [POT[0], POT[1] + s.level, POT[2]], uBroth: s.broth, uSwirl: s.swirl, uR: SOUP_R, uBoil: s.boil, uFoam: s.foam, uOil: s.oil, uMix: s.mix, uShade: 1, uDeep: 0.45, uDome: s.dome, uShd: 1, uRip: rip }); M.soup.draw(); }
    if (st.bowlSoup.on && nodes.bowl.shown()) { const b = nodes.bowl, c = m4.pt(b.world(), [0, 0.0545, 0]); p = use('soup'); p.set({ tNo: T.noise, uC: [c[0], c[1], c[2]], uBroth: st.bowlSoup.broth, uSwirl: st.bowlSoup.broth, uR: 0.0675 * b.s, uBoil: 0, uFoam: 0, uOil: st.bowlSoup.oil, uMix: 0, uShade: 1, uDeep: 0.4, uDome: 0, uShd: 1, uRip: new Float32Array(24).fill(9) }); M.soup.draw(); }
    if (s.over > 0.005) { p = use('foam'); p.set({ tNo: T.noise, uC: POT, uOver: s.over, uPuff: s.puff, uBroth: s.broth, uAmt: s.over }); M.foam.draw(); }
    if (door.shown() && door.glass !== false) { const m = st.man; p = use('door'); p.set({ uM: door.world(), tH: T.hai, tM: T.shade, tNo: T.noise, uBack: v3.mul([0.30, 0.50, 0.74], 1.15 * st.ext), uGlowPos: st.sweep, uMan: [0.403 + m.x + cam.px * 0.075 * m.follow, m.y, m.s, 0], uDist: m.dist, uManA: m.a, uRain: st.rain, uFlash: st.flash, uFog: [0.403 + m.x + cam.px * 0.075 * m.follow, 0.655 + m.y, 0.10, st.fog] }); M.glass.draw(); }
    p = use('win'); p.set({ uM: m4.trs([0, 0, -1.84], [0, 0, 0, 1], 1), tCity: T.city, tNo: T.noise, uRain: st.rain, uWet: 1, uFlash: st.flash, uBack: v3.mul(ONE, 1.0 * st.ext) }); M.win.draw();
    // 透明的東西：保留景深用的 alpha
    gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE);
    p = use('glass'); p.set({ uOccN: 0 }); gl.enable(gl.CULL_FACE); for (const f of [gl.FRONT, gl.BACK]) { gl.cullFace(f); each((o) => drawParts(o, p, (q) => q.g.kind === 'glass', o.world())); } gl.disable(gl.CULL_FACE);
    if (stream.b > 0) { p = use('stream'); p.set({ uA0: [POT[0] + 0.004, POT[1] + 0.46, POT[2]], uA1: [POT[0] - 0.012, level() - 0.001, POT[2] + 0.01], uW: stream.w, uCut0: stream.a, uCut1: Math.max(stream.a + 0.001, stream.b), uCol: stream.col, uSolid: stream.solid }); gl.depthMask(true); gl.bindVertexArray(null); G.strip(82); gl.depthMask(false); }
    const bill = (o, n = 1) => { p.set(o); G.strip(4); };
    if (st.steam.pot > 0.01) { p = use('steam'); p.set({ tNo: T.noise, uRight: cam.right }); const a = st.steam.pot, r = Math.min(1.8, 0.8 + a * 0.35); for (let i = 0; i < 3; i++) bill({ uC: [POT[0] + [-0.035, 0.03, 0.0][i], POT[1] + 0.085, POT[2] + [-0.03, 0.0, 0.035][i]], uSz: [0.26 * r, 0.40 * r], uA: 0.42 * Math.min(2, a) * [0.8, 1, 0.8][i], uSeed: i * 3.7 + 0.4, uSpeed: 0.9 + a * 0.5 }); }
    if (st.steam.bowl > 0.01 && nodes.bowl.shown()) { p = use('steam'); p.set({ tNo: T.noise, uRight: cam.right }); const c = m4.pt(nodes.bowl.world(), [0, 0.056, 0]), k = nodes.bowl.s; for (let i = 0; i < 2; i++) bill({ uC: [c[0] + [-0.012, 0.014][i] * k, c[1], c[2] + [-0.01, 0.012][i] * k], uSz: [0.13 * k, 0.24 * k], uA: 0.55 * st.steam.bowl, uSeed: i * 2.9 + 1.3, uSpeed: 0.8 }); }
    gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE);
    if (st.flame > 0.01) { p = use('flame'); p.set({ tNo: T.noise, uRight: cam.right }); for (let i = 0; i < 18; i++) { const a = i / 18 * 6.2832; bill({ uC: [POT[0] + Math.cos(a) * 0.043, 0.036, POT[2] + Math.sin(a) * 0.043], uSz: [0.013, 0.019 + 0.012 * st.flame], uA: st.flame, uSeed: i * 1.7 }); } }
    if (lampNow > 0.05 && st.dust > 0) { p = use('dust'); p.set({ uA: st.dust, uPx: H * 1.6 }); G.points(150); }
    gl.disable(gl.BLEND); gl.depthMask(true); gl.disable(gl.DEPTH_TEST); TG.main.resolve();
    // 後製
    const px = (t) => [1 / t.w, 1 / t.h];
    bind(TG.h1); P.down.use().set({ t: TG.main.tex, uPx: px(TG.main), uTh: 0 }); G.quad();
    bind(TG.h2); P.dof.use().set({ t: TG.h1.tex, uPx: px(TG.h1), uR: Math.max(W, H) / 2 * 0.0145 }); G.quad();
    bind(TG.h1); P.soft.use().set({ t: TG.h2.tex, uPx: px(TG.h2) }); G.quad();
    let src = TG.h1; TG.bl.forEach((t, i) => { bind(t); P.down.use().set({ t: src.tex, uPx: px(src), uTh: i ? 0 : 0.85 }); G.quad(); src = t; });
    for (let i = TG.bu.length - 1; i >= 0; i--) { const t = TG.bu[i]; bind(t); P.up.use().set({ t: src.tex, uPx: px(src), uG: 1.0 }); G.quad(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); P.up.use().set({ t: TG.bl[i].tex, uPx: px(TG.bl[i]), uG: 0.6 }); G.quad(); gl.disable(gl.BLEND); src = t; }
    bind(null); P.final.use().set({ t: TG.main.tex, tD: TG.h1.tex, tB: src.tex, uRes: [W, H], uExp: st.exposure * (1 - st.black), uFlip: st.flip, uTime: reduced ? 0 : st.t, uVig: st.vig, uBloom: st.bloom, uCold: st.cold, uGrain: st.grain }); G.quad();
  }

  /* 紙條：把玩家的那句話寫在紙上 */
  const paintSlip = async (text, font) => {
    const c = document.createElement('canvas'), x = c.getContext('2d'), img = await picture('slip_a.webp'); c.width = 2048; c.height = 1176; x.drawImage(img, 0, 0, 2048, 1176); x.translate(16, 9);   // 紙只用到貼圖左上的四分之一
    if (text) { if (document.fonts?.load) await document.fonts.load(`64px ${font}`, text).catch(() => {}); let n = 96, ls; do { n -= 4; x.font = `400 ${n}px ${font}`; ls = []; for (const part of text.match(/[^，。？！…、]+[，。？！…、]*|[，。？！…、]+/g) || [text]) { let s = ls.length && x.measureText(ls[ls.length - 1] + part).width <= 850 && ls[ls.length - 1].length + part.length <= 9 ? ls.pop() : ''; for (const ch of part) { if (x.measureText(s + ch).width > 850 && !'，。、？！…'.includes(ch)) { ls.push(s); s = ch; } else s += ch; } ls.push(s); } } while (ls.length * n * 1.5 > 470); x.fillStyle = 'rgba(38,26,22,.97)'; x.strokeStyle = 'rgba(38,26,22,.55)'; x.lineWidth = n * 0.028; x.textBaseline = 'middle'; ls.forEach((l, i) => { const a = 84 + (i % 2) * 6, b = 294 + (i - (ls.length - 1) / 2) * n * 1.5; x.fillText(l, a, b); x.strokeText(l, a, b); }); }
    const t = G.texImage(c, { srgb: true }); if (T.slip.own) gl.deleteTexture(T.slip.a); T.slip = { a: t, n: T.slip.n, own: 1 };
  };

  /* ---------- 時間 ---------- */
  const hooks = new Set(), halt = () => { hooks.clear(); tweens.length = 0; stream.on = 0; stream.a = stream.b = 0; };
  function update(dt) {
    st.t += dt; stepTweens(dt); for (const h of hooks) h(dt, st.t); stepLamp(dt); stepPieces(dt); stepStream(dt); for (let i = 0; i < 6; i++) rip[i * 4 + 2] += dt;
    if (st.soup.boil > 0.15 && Math.random() < dt * 5 * st.soup.boil) ripple(POT[0] + (Math.random() - 0.5) * 0.15, POT[2] + (Math.random() - 0.5) * 0.15, 0.3 * st.soup.boil);
    // 兩點十七分。鐘面左右相反，指針逆著走：你一直是從鏡子裡看這間廚房
    const sec = Math.floor(st.t), f = Math.min(1, (st.t - sec) * 9), ss = sec - 1 + f + 0.12 * Math.sin(f * 3.14) , mm = 17 + (sec % 60) / 60; nodes.hourhand.q = quat.axis([0, 0, 1], (2 + mm / 60) * 30); nodes.minutehand.q = quat.axis([0, 0, 1], mm * 6); nodes.sechand.q = quat.axis([0, 0, 1], (ss % 60) * 6);
    stepCam(dt);
  }
  let run = false, last = 0, acc = 0, cnt = 0, cool = 0;
  const loop = (now) => {
    if (!run) return; requestAnimationFrame(loop); const raw = (now - last) / 1000; last = now; const dt = clamp(raw, 0.001, 0.05); if (gl.isContextLost()) return;
    resize(); update(dt); render();
    // 跟不上就降一點解析度，順了再慢慢調回來
    if (raw < 0.25) { acc += raw; cnt++; } if (acc > 1.2) { const f = acc / cnt; acc = cnt = 0; cool--; if (f > 0.030 && scale > 0.5) { scale = Math.max(0.5, scale * 0.86); cool = 6; } else if (f < 0.0175 && scale < 1 && cool <= 0) { scale = Math.min(1, scale * 1.07); cool = 5; } }
  };
  const start = () => { if (run) return; run = true; last = performance.now(); requestAnimationFrame(loop); }, stop = () => { run = false; };
  const pointer = (x, y) => { cam.tx = clamp(x, -1, 1); cam.ty = clamp(y, -1, 1); };
  const hit = (x, y, list) => { let best = null, bd = 1e9; for (const o of list) { const [sx, sy, w] = project(m4.pt(o.world(), o.center || [0, 0.04, 0])), r = Math.max(30, (o.radius || 0.06) / w / Math.tan(cur.fov * Math.PI / 360) * canvas.clientHeight / 2), d = Math.hypot(sx - x, sy - y); if (d < r && d < bd) { bd = d; best = o; } } return best; };
  // 拍一張固定尺寸的照片（分享圖用）
  const photo = (w, h, shot, tweak = () => {}) => { const keep = { a: cam.a, b: cam.b, t: cam.t, f: cam.focus, px: cam.px, py: cam.py, fd: cam.fd }; const undo = tweak() || (() => {}); setSize(w, h); cam.a = cam.b = shot; cam.t = 1; cam.focus = null; cam.snap = true; cam.px = cam.py = cam.tx = cam.ty = 0; update(0.0001); render(); const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(canvas, 0, 0); undo(); Object.assign(cam, { a: keep.a, b: keep.b, t: keep.t, focus: keep.f, px: keep.px, py: keep.py, fd: keep.fd }); resize(); update(0.0001); render(); return c; };
  resize(); update(0.001);
  return { G, st, nodes, slices, extras, cam, to, shoot, focusOn, place, facing, project, get aspect() { return aspect; }, hit, swing, ripple, drop, garnish, paintSlip, stream, load, later, hooks, halt, start, stop, update, render, resize, setSize, pointer, photo, groups, T, onSplash: (f) => { onSplash = f; }, get lampNow() { return lampNow; }, get info() { return { W, H, scale, Q, half, samples: cfg.ms }; }, clearPieces: () => groups.forEach((g) => { g.list = []; }) };
}
