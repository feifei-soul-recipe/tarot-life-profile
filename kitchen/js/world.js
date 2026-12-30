/* 3D 世界：載入模型、燈光、鏡頭、湯鍋、後製。
   故事怎麼走寫在 night.js；這裡只管「看起來、動起來」。 */
import { createGL, decodeModel, strands, Node, v3, quat, m4, clamp, mix, smooth } from './gl.js';
import * as S from './shaders.js';
import { phrases, breakInto } from './text.js';

export const POT = [0.545, 0.0605, 0.015];                       // 鍋底中心
const PIVOT = [0.02, 1.876, -0.06];                              // 燈繩掛在天花板的位置
export const CUT = [-0.535, 0.058, 0.212];                      // 白蘿蔔的切口
// 碗和湯勺裡面的形狀 [半徑, 高度]：湯加到多高，湯面就有多大
const BOWL_IN = [[0, 0.0130], [0.026, 0.0145], [0.050, 0.0265], [0.0665, 0.0500], [0.0715, 0.0690]], CUP = { r: 0.03885, y: 0.0157, rim: [0.0351, -0.0009] };   // CUP：湯勺裡面是一個球面，球心在 y，勺口在 rim
const inner = (t, y) => { for (let i = 1; i < t.length; i++) if (y <= t[i][1]) return mix(t[i - 1][0], t[i][0], clamp((y - t[i - 1][1]) / (t[i][1] - t[i - 1][1]))) + 0.0012; return t[t.length - 1][0]; };
const STILL = new Float32Array(24).fill(9), SOUP_R = 0.1166, ONE = [1, 1, 1], I4 = m4.trs([0, 0, 0], [0, 0, 0, 1], 1);
const lin = (hex) => { const n = parseInt(hex.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255].map((c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }); };
export const ease = { io: (t) => t * t * t * (t * (t * 6 - 15) + 10), out: (t) => 1 - (1 - t) ** 3, slow: (t) => Math.sin(t * Math.PI / 2), in: (t) => t * t * t, lin: (t) => t, back: (t) => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2 };
/* 這一段時間平均一格花多久。偶爾頓一下（剛好在載東西）的那幾格不算，免得白白把畫面縮小；如果常常頓，那就是真的慢，照實算 */
export const steady = (laps) => { const s = [...laps].sort((a, b) => a - b), top = s[s.length >> 1] * 2.5, k = s.filter((x) => x <= top), use = k.length > s.length * 0.85 ? k : s; return use.reduce((a, x) => a + x, 0) / use.length; };
/* 畫質：畫得太慢就縮小一點，快了再慢慢放大。f 是最近一格平均幾秒，slow 是多慢才算慢，回傳要縮成幾倍。
   手機省電的時候系統只給三十格，縮小也不會變快：連試三次都沒用就還原，不要白白變糊。剛剛太慢的那個大小，過一陣子才會再試。 */
export const governor = () => {
  let k = 1, cool = 0, tries = 0, was = 1, base = 0, cap = 0, roof = 1, hold = 0, rest = 75;
  return (f, slow = 0.030) => {
    cool--; if (--hold === 0) { roof = 1; rest = Math.min(400, rest * 1.8); }
    if (f > slow && f > cap * 1.12 && k > 0.5) {
      if (!tries || f < base * 0.93) { tries = 0; was = k; base = f; } if (tries === 3) { k = was; cap = f; tries = 0; roof = 1; } else { tries++; roof = k * 0.95; hold = rest; k = Math.max(0.5, k * 0.86); } cool = 6;
    } else { tries = 0; if (f < 0.0175 && k < roof && cool <= 0) { k = Math.min(roof, k * 1.07); cool = 5; } }
    return k;
  };
};
export { v3, quat, m4, clamp, mix, smooth, Node, lin };

/* 鏡位：看著 at，從 dir 方向拍，畫面至少容納 w×h 公尺；直式、橫式都會自動退到剛好的距離 */
export const SHOTS = {
  title:  { at: [0.050, 0.385, -1.80], dir: [-0.004, 0.036, 1], w: 1.16, h: 2.12, fov: 44, focus: [0.06, 0.55, -1.8], ap: 0.50, full: 1, far: 2.72, wide: { at: [-0.36, 0.50, -1.80], w: 1.9, h: 1.36 } },
  lamp:   { at: [0.045, 0.600, -0.60], dir: [-0.02, -0.02, 1], w: 0.46, h: 0.74, fov: 40, focus: [0.08, 0.50, -0.03], ap: 0.55 },
  table:  { at: [0, 0.015, 0.035], dir: [0, 1, 0.92], w: 0.66, h: 0.42, fov: 32, focus: [0, 0.04, 0.06], ap: 0.75, low: { at: [0.030, 0.015, 0.035] } },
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
  potUp:  { at: [0.545, 0.135, 0.015], dir: [0.12, 1, 0.52], w: 0.29, h: 0.27, fov: 34, focus: [0.545, 0.13, 0.03], ap: 1.0, tall: { w: 0.325, h: 0.391, lift: 0.52 }, wide: { focus: [0.545, 0.115, 0.05], ap: 0.42 } },
  // 手上的事：點火、攪拌、試味道、盛湯
  stove:  { at: [0.545, 0.066, 0.050], dir: [-0.24, 0.190, 1], w: 0.30, h: 0.23, fov: 50, focus: [0.545, 0.040, 0.11], ap: 0.6, wide: { fov: 32, dir: [-0.24, 0.155, 1] } },
  stir:   { eye: [0.70, 0.56, 0.62], at: [0.43, 0.22, -0.40], fov: 60, lift: 0.16, focus: [0.545, 0.135, 0.02], ap: 0.62, wide: { eye: [0.756, 0.463, 0.520], at: [0.36, 0.21, -0.36], fov: 64, lift: 0.46 }, low: { fov: 70, lift: 0.62 } },       // low：手機打橫，鍋子讓到字的上面
  taste:  { at: [0.500, 0.300, 0.150], dir: [0.10, 0.62, 1], w: 0.17, h: 0.15, fov: 34, focus: [0.500, 0.300, 0.170], ap: 1.0 },
  serve:  { at: [0.475, 0.100, 0.130], dir: [-0.14, 1, 0.92], w: 0.42, h: 0.36, fov: 34, focus: [0.37, 0.06, 0.25], ap: 0.8, tall: { lift: 0.17 }, wide: { at: [0.475, 0.100, 0.115], h: 0.40 }, low: { h: 0.43, lift: 0.28 }, under: 860 },           // low：畫面高度不到 under，碗要讓到按鈕上面
  knob:   { at: [0.375, 0.02, -1.78], dir: [-0.30, 0.30, 1], w: 0.27, h: 0.27, fov: 30, focus: [0.408, 0.01, -1.76], ap: 0.9 },
  lock:   { at: [0.404, 0.000, -1.772], dir: [-0.62, 0.30, 1], w: 0.185, h: 0.185, fov: 30, focus: [0.406, 0.0, -1.765], ap: 0.8 },
  clock:  { at: [0.92, 0.92, -1.74], dir: [-0.34, -0.10, 1], w: 0.42, h: 0.40, fov: 30, focus: [0.92, 0.92, -1.72], ap: 0.8 },
  mirror: { eye: [0.0, 0.62, -2.46], at: [0.0, 0.60, -1.00], fov: 42, lift: 0.20, focus: [0.0, 0.36, -1.22], ap: 1.15, wide: { eye: [0.0, 0.61, -2.32], at: [0.0, 0.575, -1.00], fov: 43, lift: 0.42 } },
  bowl:   { at: [0.02, 0.060, -0.06], dir: [-0.10, 0.62, -1], w: 0.225, h: 0.21, fov: 34, focus: [0.02, 0.06, -0.10], ap: 1.05 },
};

export async function createWorld(canvas, { base = './assets/', quality = null, onProgress = () => {}, reduced = false, person = false, skip = [], flat = {}, small = [] } = {}) {      // person：會不會看到門外那個人（只有第一夜）
  const G = createGL(canvas); if (!G) return null; const { gl } = G;
  const mobile = matchMedia('(pointer:coarse)').matches, Q = quality ?? (mobile ? 1 : 2);
  const cfg = [{ sm: 1024, nb: 6, nf: 8, ms: 2, taps: 18, px: 0.62e6 }, { sm: 1536, nb: 9, nf: 13, ms: 4, taps: 28, px: 1.35e6 }, { sm: 2048, nb: 12, nf: 18, ms: 4, taps: 40, px: 2.1e6 }][Q];
  const sd = S.shadowDefs(cfg.nb, cfg.nf), P = {}, prog = (n, vs, fs, d = {}) => { P[n] = G.program(vs, fs, { ...sd, ...d }); };

  /* ---------- 載入 ---------- */
  let total = 1, done = 0; const tick = () => { done++; onProgress(clamp(done / total)); };
  const track = (p) => { total++; return p.then((r) => { tick(); return r; }); };
  // 網路斷一下很常見：隔一秒、三秒再試，真的不行才放棄
  const retry = async (f) => { for (const s of [1, 3]) try { return await f(); } catch { await new Promise((r) => setTimeout(r, s * 1000)); } return f(); };
  // 斷線、檔案不在、傳到一半斷掉，都算「載入失敗」：兩夜的 main.js 看到這幾個字，會跳出重試的畫面
  const json = (u) => retry(async () => { try { const r = await fetch(base + u); if (r.ok) return await r.json(); } catch { /* 跟下面一樣 */ } throw new Error('載入失敗 ' + u); }), picture = (u) => retry(() => G.loadImage(base + 't/' + u)), skin = (u) => retry(() => G.loadTex(base + 't/' + u));
  const T = {}, texP = {}, models = {};
  // 已經開始走動了，一格只交一張圖給顯示卡，不要擠在一起。畫得慢的裝置一格多交幾張，一秒至少三十張，不然會載很久
  let live = false, lap = 0; const line = [], turn = () => new Promise((r) => { if (!live) return r(); if (line.push(r) === 1) { lap = performance.now(); requestAnimationFrame(pass); } }), pass = (t) => { const n = Math.max(1, Math.round((t - lap) / 33)); lap = t; for (const r of line.splice(0, n)) r(); if (line.length) requestAnimationFrame(pass); }, upload = async (i, o) => { await turn(); return G.texImage(i, o); };
  const image = (f, o) => track(skin(f)).then((i) => upload(i, o)), sheet = (f, o) => skin(f).then((i) => upload(i, o));      // sheet：進場以後才載的，不算進度
  // skip：這一頁用不到的東西，不載。flat：一開始只隔著花玻璃看得到的材質，凹凸圖先用它的平均值頂著，進去以後再一張一張補（sharpen）。small：只隔著花玻璃看得到的大圖，用小張的
  const bumps = [], dot = (c) => { const k = document.createElement('canvas'); k.width = k.height = 1; const x = k.getContext('2d'); x.fillStyle = `rgb(${c})`; x.fillRect(0, 0, 1, 1); return G.texImage(k); };
  const tex = (n, plain) => texP[n] ??= Promise.all([image(n + (small.includes(n) ? '_s.webp' : '_a.webp'), { srgb: true }), plain ? null : flat[n] ? dot(flat[n]) : image(n + '_n.jpg')]).then(([a, nr]) => { T[n] = { a, n: nr }; if (flat[n]) bumps.push([n, async () => { T[n].n = await sheet(n + '_n.jpg'); }]); });
  const sharpen = async (only) => { for (const b of only ? bumps.filter((b) => only.includes(b[0])) : [...bumps]) { bumps.splice(bumps.indexOf(b), 1); await b[1]().catch(() => { /* 沒載到，就平平的 */ }); } };   // only：只補這幾種
  const load = (name) => models[name] ??= track(G.loadModel(`${base}m/${name}.json`).then(async (r) => { if (r) return r; const j = await json(`m/${name}.json`); return { list: await decodeModel(j), hair: j.hair }; })).then(async (j) => {
    const parts = j.list.map((d) => ({ g: d.g, tex: d.g.tex === 'own' ? name : d.g.tex, mesh: G.mesh(d) })); if (j.hair) { const h = strands(j.hair, [0, 0.62, 1.46]); parts.push({ g: { kind: 'hair', two: 1, base: h.I.length, metal: 0, glow: 0 }, tex: 'fskin', mesh: G.mesh(h) }); }
    await Promise.all(parts.filter((p) => p.tex !== 'none').map((p) => tex(p.tex, p.g.flat))); return parts;      // flat：光已經算好在貼圖裡，沒有凹凸圖
  });
  // 貼圖個別的調整：法線強度、粗糙度、明度
  const TUNE = { daikon: { th: 0.11 }, counter: { ns: 0.6, rg: 1.05 }, cabinet: { ns: 0.8 }, plaster: { ns: 0.8 }, enamel: { ns: 0.5 }, glaze: { ns: 0.6 }, linen: { ns: 0.9, sb: 0.5 }, steel: { ns: 0.28 }, fknit: { ns: 0.8 }, fskin: { ns: 0 }, fhand: { ns: 0.9 } };

  const env = async () => {
    const [L, img] = await Promise.all([track(json('light.json')), track(picture('env.png'))]);
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data, H = img.height / 2;
    ['EL', 'EW'].forEach((k, i) => { let y0 = i * H; T[k] = G.texHalf(L.lev.map(([w, h]) => { const o = new Float32Array(w * h * 4); for (let y = 0; y < h; y++) for (let q = 0; q < w; q++) { const s = ((y0 + y) * c.width + q) * 4, t = (y * w + q) * 4; for (let b = 0; b < 3; b++) o[t + b] = Math.exp(d[s + b] / 255 * L.env[i][1] + L.env[i][0]) - 1e-4; o[t + 3] = 1; } y0 += h; return { w, h, d: o }; })); });
    return L;
  };

  /* ---------- 狀態 ---------- */
  const st = {
    t: 0, frame: 0, run: false, sec: 0, skip: 0, lamp: 0, buzz: 0, ext: 1, rain: 1, flash: 0, exposure: 1, flip: 0, vig: 0.55, cold: 0, grain: 0.042, bloom: 0.055, dust: 1, amb: 1, black: 0,
    man: { a: 0.62, dist: 0.85, x: 0, y: 0, s: 1, follow: 1 }, sweep: [0.40, 0.66, 3.2], fog: 0, side: 0, slide: 1, fall: 0,      // slide：雨水往下滑得多快；fall：滑了多少
    soup: { on: true, level: 0.0705, broth: lin('#e2c8a0'), swirl: lin('#e2c8a0'), mix: 0, boil: 0.06, foam: 0, oil: 0.25, dome: 0, over: 0, puff: 1, spin: 0, turn: 0, wind: 0, fizz: 0, bob: 0, push: null },
    bowlSoup: { on: false, broth: lin('#e2c8a0'), oil: 0.5, fill: 1 }, spoon: { on: false, fill: 1 }, steam: { pot: 0.5, bowl: 0, spoon: 0, run: 0 }, flame: 0, pivot: [...PIVOT],
  };
  /* 第二夜掛進來的東西（第一夜都是空的）。
     before：正式畫之前（先畫一張屋裡的小圖，給玻璃用），第二個參數可以把共用的設定換掉；first：牆外先畫，擋住屋裡；last：雨；panes：門和窗的玻璃由誰畫
     puffs：桌上小碟的熱氣 { pos, size, a, seed }；pools：小碗裡的湯 { node, y, r, broth, oil, deep } */
  const plug = { before: null, first: null, last: null, panes: null }, puffs = [], pools = [];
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
  add('lid', { pos: [0.93, 0.001, -0.12] }); add('ladle', { on: false }); add('plate', { on: false, occ: [0, 0.010, 0, 0.050] }); add('dial', { pos: [POT[0], 0.0185, POT[2] + 0.107], amb: 1.6 }); add('figure', { on: false, fine: true }); add('fbody', { parent: nodes.figure }); add('fhead', { parent: nodes.figure });      // 手和袖口、身體、頭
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
  const cam = { a: SHOTS.title, b: SHOTS.title, t: 1, dur: 1, e: ease.io, fd: 2.7, focus: null, rate: 3.2, shake: 0, eye: [0, 0, 1], px: 0, py: 0, tx: 0, ty: 0, rest: 0, sway: 0, still: 0, near: 1 };
  let W = 0, H = 0, scale = 1, aspect = 1;
  const resolve = (s) => { if (aspect > 1 && s.wide) s = { ...s, ...s.wide }; if (aspect < 0.8 && s.tall) s = { ...s, ...s.tall }; if (s.low && aspect > 1 && canvas.clientHeight < (s.under || 480)) s = { ...s, ...s.low }; if (s.eye) { const e = v3.sub(s.eye, s.at), a = s.fovL && aspect > 1 ? s.fovL : s.fov; return { at: s.at, dir: v3.norm(e), d: v3.len(e), fov: a, lift: aspect < 0.8 ? (s.lift ?? 0.2) : (s.lift ?? 0.2) * 0.5, ap: s.ap, focus: s.focus || s.at }; } const safe = s.full ? 1 : aspect < 0.8 ? 0.64 : aspect < 1.25 ? 0.72 : 0.80, t0 = Math.tan(s.fov * Math.PI / 360), far = Math.max(s.h / safe / 2 / t0, s.w / 2 / (t0 * aspect)), d = Math.min(far, s.far || far); return { at: s.at, dir: v3.norm(s.dir), d, fov: Math.atan(t0 * far / d) * 360 / Math.PI, lift: s.full ? (s.lift || 0) : (s.lift ?? 1 - safe), ap: s.ap, focus: s.focus || s.at }; };
  const shoot = (s, dur = 2.4, e = ease.io) => { const n = typeof s === 'string' ? SHOTS[s] : s; cam.a = cam.t >= 1 ? cam.b : { ...freeze() }; cam.b = n; cam.t = dur > 0 ? 0 : 1; cam.dur = dur; cam.e = e; cam.focus = null; if (dur <= 0) cam.snap = true; return new Promise((ok) => { cam.ok = ok; if (dur <= 0) ok(); }); };
  let cur = null; const freeze = () => ({ frozen: cur, focus: cur.focus });
  const pick = (s) => (s.frozen ? s.frozen : resolve(s));
  const stepCam = (dt) => {
    if (cam.t < 1) { cam.t = Math.min(1, cam.t + dt / cam.dur); if (cam.t >= 1 && cam.ok) cam.ok(); }
    const a = pick(cam.a), b = pick(cam.b), k = cam.e(cam.t); const dir = v3.norm(v3.mix(a.dir, b.dir, k));
    cur = { at: v3.mix(a.at, b.at, k), dir, d: Math.exp(mix(Math.log(a.d), Math.log(b.d), k)), fov: mix(a.fov, b.fov, k), lift: mix(a.lift, b.lift, k), ap: mix(a.ap, b.ap, k), focus: cam.focus || b.focus };
    const s = 1 - Math.exp(-dt * 3.0); cam.px += (cam.tx - cam.px) * s; cam.py += (cam.ty - cam.py) * s;
    cam.rest = cam.still ? cam.px : cam.rest + (cam.px - cam.rest) * (1 - Math.exp(-dt / 1.6)); cam.sway = cam.px - cam.rest;     // sway：你剛剛往哪邊動、動多少；停下來就慢慢變回 0
    const m = reduced ? 0 : 1, t = st.t, r = v3.norm(v3.cross([0, 1, 0], dir)), u = v3.cross(dir, r), br = 0.0022 * cur.d * m, back = cur.d * (1 + Math.abs(st.side) * 0.55), k2 = 0.045 * Math.min(cur.d, 1.5) * m * (st.flip ? -1 : 1);           // 鏡子那一幕整個畫面左右翻過，手指往左，看到的也要往左
    const n1 = Math.sin(t * 0.61) * 0.6 + Math.sin(t * 1.13 + 1) * 0.4, n2 = Math.sin(t * 0.83 + 2) * 0.6 + Math.sin(t * 0.47) * 0.4, sh = cam.shake * 0.0022 * m;
    let eye = v3.mad(cur.at, dir, back); eye = v3.mad(eye, r, cam.px * k2 + n1 * br + (Math.sin(t * 61) + Math.sin(t * 43.7)) * sh * 0.5); eye = v3.mad(eye, u, cam.py * k2 * 0.6 + n2 * br + (Math.sin(t * 57) + Math.sin(t * 39.1)) * sh * 0.5);
    // 經過吊燈的時候，從燈罩下面走，也讓開拉繩
    const lx = eye[0] - lampPos[0], lz = eye[2] - lampPos[2], cap = lampPos[1] - 0.125 + Math.max(0, Math.hypot(lx, lz) - 0.20) * 1.1; if (eye[1] > cap) eye = [eye[0], cap + 0.04 * (1 - Math.exp((cap - eye[1]) / 0.04)), eye[2]];
    if (eye[1] < lampPos[1]) eye = [eye[0] - Math.exp(-(((lz - 0.03) / 0.10) ** 2)) * Math.max(0, 0.08 - Math.abs(lx - 0.061)), eye[1], eye[2]];
    const at = v3.mad(cur.at, u, Math.sin(t * 53) * sh * 0.35); cam.eye = eye;
    const view = m4.look(eye, at), proj = m4.persp(cur.fov, aspect, 0.04, 9); proj[9] -= cur.lift; proj[8] -= st.side; cam.vp = m4.mul(proj, view); cam.right = [view[0], view[4], view[8]]; cam.up = [view[1], view[5], view[9]]; cam.back = [view[2], view[6], view[10]];
    const fd = v3.len(v3.sub(cur.focus, eye)); cam.fd = cam.snap ? fd : cam.fd + (fd - cam.fd) * (1 - Math.exp(-dt * cam.rate)); cam.snap = false; cam.ap = cur.ap;
  };
  const focusOn = (p, rate = 3.2) => { cam.focus = p; cam.rate = rate; };
  const project = (p) => { const c = m4.pt(cam.vp, p); return [(c[0] * 0.5 + 0.5) * canvas.clientWidth, (0.5 - c[1] * 0.5) * canvas.clientHeight, c[3]]; };

  // 手指點在畫面上的 (x, y)，落在高度 h 的平面上是哪裡
  const ground = (x, y, h) => { const tn = Math.tan(cur.fov * Math.PI / 360), nx = x / canvas.clientWidth * 2 - 1, ny = 1 - y / canvas.clientHeight * 2, d = v3.sub(v3.add(v3.mul(cam.right, (nx - st.side) * tn * aspect), v3.mul(cam.up, (ny - cur.lift) * tn)), cam.back); return d[1] < -1e-3 ? v3.mad(cam.eye, d, (h - cam.eye[1]) / d[1]) : null; };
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
  const hump = () => st.soup.dome - Math.min(0.012, 0.0007 * st.soup.spin * st.soup.spin), level = (d = SOUP_R * 0.63) => POT[1] + st.soup.level + hump() * (1 - (d / SOUP_R) ** 2);
  const groups = [];                                                     // 每種食材一組 instance
  const pieceGroup = (id, parts) => { let g = groups.find((x) => x.id === id); if (!g) { const ps = parts.filter((p) => p.g.pcs.length); g = { id, ps, list: [], var: ps.flatMap((p) => p.g.pcs.map((c) => ({ p, c }))) }; ps.forEach((p) => { p.inst = gl.createBuffer(); p.data = new Float32Array(120 * 8); gl.bindBuffer(gl.ARRAY_BUFFER, p.inst); gl.bufferData(gl.ARRAY_BUFFER, p.data.byteLength, gl.DYNAMIC_DRAW); }); groups.push(g); } return g; };
  let onSplash = () => {}, onSecond = () => {}, beat = -1;
  // 從一個模型裡挑出幾塊，變成可以單獨拿起來的東西（罐子的布蓋、蜂蜜棒、瓶塞）。picks：[第幾組, 從哪裡, 到哪裡]
  const split = (parts, picks) => picks.map(([i, a = 0, b = parts[i].g.base]) => ({ ...parts[i], from: a, g: { ...parts[i].g, base: b - a, pcs: [] } }));
  // 往鍋裡丟：先往上，越過鍋緣，再落到 (x, z)。peak 是 0 就直接落下
  const toss = (p, x, z, peak) => { const g = 6.2; if (!peak) { const t = (Math.sqrt(0.0225 + 2 * g * Math.max(0.01, p[1] - POT[1] - st.soup.level)) - 0.15) / g; return [(x - p[0]) / t, -0.15, (z - p[2]) / t]; } const top = Math.max(peak, p[1] + 0.02), vy = Math.sqrt(2 * g * (top - p[1])), t = vy / g + Math.sqrt(2 * (top - POT[1] - st.soup.level) / g); return [(x - p[0]) / t, vy, (z - p[2]) / t]; };
  // 掉進鍋裡。from：從哪裡飛過去（沒給就從正上方掉）；at：落在湯面的哪裡；rest：直接浮在湯上
  const drop = (id, parts, { sink = 0, melt = 0, spread = 0.05, h = 0.36, scale: s0 = 1, from, at, rest, q: q0, peak = 0.27 } = {}) => {
    const g = pieceGroup(id, parts); if (!g.var.length || g.list.length >= 110) return; const v = (Math.random() * g.var.length) | 0, a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * spread;
    let tx = at ? at[0] : POT[0] + Math.cos(a) * r, tz = at ? at[2] : POT[2] + Math.sin(a) * r; const td = Math.hypot(tx - POT[0], tz - POT[2]), tl = SOUP_R - g.var[v].c.r * s0 - 0.006; if (td > tl) { tx = POT[0] + (tx - POT[0]) / td * tl; tz = POT[2] + (tz - POT[2]) / td * tl; }
    g.list.push({ k: v, r: g.var[v].c.r * s0, s: s0 * (0.92 + Math.random() * 0.16), p: from ? [...from] : [tx, rest ? POT[1] + st.soup.level : POT[1] + h + Math.random() * 0.03, tz], v: from ? toss(from, tx, tz, peak) : [(Math.random() - 0.5) * 0.10, rest ? 0 : -0.7, (Math.random() - 0.5) * 0.10], gr: from ? 6.2 : 9.8, q: q0 || quat.euler(Math.random() * 360, Math.random() * 360, 0), ax: v3.norm([Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5]), w: 260 * (Math.random() - 0.5), wet: rest ? 3 : 0, sink: sink * (0.4 + Math.random() * 1.2), melt, ph: Math.random() * 6, up: g.var[v].c.up, h: g.var[v].c.h });
  };
  // 切好的一碟。ring：圍一圈；row：並排；fan：一片壓一片；沒寫就是堆成一小堆（每塊找附近最低的地方躺下來）。點一下，從最上面那塊開始丟（launch）
  const LAY = [quat.euler(0, 0, 90), quat.id(), quat.euler(-90, 0, 0)];
  const heap = (id, parts, n, base, how) => {
    const g = pieceGroup(id, parts), out = []; if (!g.var.length) return out;
    for (let i = 0; i < n; i++) {
      const k = i % g.var.length, c = g.var[k].c, w = c.w; let x = 0, y = 0, z = 0, q = quat.euler(0, i * 97, 0);
      if (how === 'ring') { const a = i / n * 6.283 + 0.5, r = Math.min(0.036, w / Math.sin(Math.PI / n) * 1.02); x = Math.cos(a) * r; z = Math.sin(a) * r; }
      else if (how === 'fan') { const a = i / n * 6.283, r = w * 1.06; x = Math.cos(a) * r; z = Math.sin(a) * r; y = 0.0035 + i * 0.0009; q = quat.mul(quat.axis([-Math.cos(a) * 0.55 - Math.sin(a), 0, -Math.sin(a) * 0.55 + Math.cos(a)], -9), quat.euler(0, i * 40, 0)); }
      else if (how === 'row') { const m = Math.min(n, 4), up = i >= m, d = c.r > 0.045 ? 0.0185 : 0.0265; z = up ? 0.004 : (i - (m - 1) / 2) * d; y = up ? c.h * 1.7 : 0; q = quat.euler(0, (c.r > 0.045 ? 0 : 90) + [4, -5, 3, -4, 38][i % 5], 0); }
      else { let best = null; for (let t = 0; t < 24; t++) { const a = (i * 7 + t) * 2.39996, r = Math.max(0, 0.040 - w * 0.55) * Math.sqrt(((t * 5 + i) % 24) / 24), px = Math.cos(a) * r, pz = Math.sin(a) * r; let py = 0; for (const o of out) if (Math.hypot(o.x - px, o.z - pz) < (o.w + w) * 0.72) py = Math.max(py, o.y + o.h * 1.75); const cost = py * 3 + r * 0.1; if (!best || cost < best.cost) best = { x: px, y: py, z: pz, cost }; } ({ x, y, z } = best); if (y) q = quat.euler((i * 53) % 24 - 12, i * 97, (i * 31) % 24 - 12); }
      const o = { x, y, z, w, k, h: c.h, fix: 1, r: c.r, s: 1, v: [0, 0, 0], gr: 6.2, q: quat.mul(q, LAY[c.up]), ax: v3.norm([Math.sin(i), 0.3, Math.cos(i)]), wet: 0, sink: 0, melt: 0, ph: i, up: c.up, p: [base[0] + x, base[1] + y + c.h, base[2] + z] }; out.push(o); g.list.push(o);
    }
    return out.sort((a, b) => b.p[1] - a.p[1]);
  };
  const launch = (o, at, { melt = 0, peak = 0.27 } = {}) => { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * 0.055, tl = SOUP_R - o.r - 0.006; let x = at ? at[0] - POT[0] : Math.cos(a) * r, z = at ? at[2] - POT[2] : Math.sin(a) * r; const d = Math.hypot(x, z); if (d > tl) { x *= tl / d; z *= tl / d; } Object.assign(o, { fix: 0, wet: 0, melt, v: toss(o.p, POT[0] + x, POT[2] + z, peak), w: 300 * (Math.random() - 0.5) }); };
  const stepPieces = (dt) => {
    const s = st.soup, all = groups.flatMap((g) => g.list.filter((o) => !o.fix)), b = s.boil, sp = Math.abs(s.spin); s.turn = (s.turn + s.spin * dt) % 6.28318531; s.wind = clamp(s.wind + s.spin * dt * 0.18, -2.4, 2.4);
    s.fizz += (0.9 + b) * dt; s.bob += (1.3 + b * 7) * dt;                                        // 快慢會變的東西，要一格一格累加；直接用「時間 × 快慢」，火力一變就會亂跳
    for (const o of all) {
      if (!o.wet) { const lv = level(Math.hypot(o.p[0] - POT[0], o.p[2] - POT[2])); o.v[1] -= o.gr * dt; o.p = v3.mad(o.p, o.v, dt); o.q = quat.mul(quat.axis(o.ax, o.w * dt), o.q); if (o.p[1] < lv + o.r * 0.3) { o.wet = 1e-4; ripple(o.p[0], o.p[2], clamp(o.r * 45, 0.12, 1)); onSplash(o.r); o.v = [o.v[0] * 0.5, -0.16, o.v[2] * 0.5]; } continue; }
      o.wet += dt; const x = o.p[0] - POT[0], z = o.p[2] - POT[2], d = Math.hypot(x, z) + 1e-5, lim = SOUP_R - o.r - 0.004, w = 0.10 + b * 0.9 + s.spin * 0.8, ty = level(d) + 0.0012 - o.h * o.s * 0.36 - Math.min(0.05, Math.max(0, o.wet - 0.5) * o.sink * 0.02) + Math.sin(s.bob + o.ph) * (0.0008 + b * 0.0055);
      o.v[1] += ((ty - o.p[1]) * 90 - o.v[1] * 9) * dt; const cx = Math.sin(st.t * 0.7 + o.ph * 3) * (0.004 + b * 0.05), cz = Math.cos(st.t * 0.9 + o.ph * 5) * (0.004 + b * 0.05); const dr = 1 - Math.exp(-dt * (1.6 + sp * 0.9)), pull = sp * sp * 0.10;
      o.v[0] += (-z * w + cx - x * pull - o.v[0]) * dr; o.v[2] += (x * w + cz - z * pull - o.v[2]) * dr; if (s.push) { const ax = o.p[0] - s.push[0], az = o.p[2] - s.push[2], dd = Math.hypot(ax, az) + 1e-5, m = 0.030 + o.r * 0.8; if (dd < m) { o.v[0] += ax / dd * (m - dd) * 60 * dt; o.v[2] += az / dd * (m - dd) * 60 * dt; } } if (d > lim) { const k = (d - lim) * 14; o.v[0] -= x / d * k * dt * 10; o.v[2] -= z / d * k * dt * 10; o.p[0] = POT[0] + x / d * Math.min(d, lim + 0.004); o.p[2] = POT[2] + z / d * Math.min(d, lim + 0.004); }
      if (o.r > 0.006) for (const k of all) if (k !== o && k.wet && k.r > 0.006) { const ax = o.p[0] - k.p[0], az = o.p[2] - k.p[2], dd = Math.hypot(ax, az) + 1e-5, m = (o.r + k.r) * 0.72; if (dd < m) { o.v[0] += ax / dd * (m - dd) * 26 * dt; o.v[2] += az / dd * (m - dd) * 26 * dt; } }
      o.p = v3.mad(o.p, o.v, dt); const ax = [0, 0, 0]; ax[o.up] = 1; const u = quat.rot(o.q, ax), tl = v3.cross(u, [0, 1, 0]); o.q = quat.mul(quat.axis(tl, v3.len(tl) * 57.3 * (1 - Math.exp(-dt * 5))), o.q);
      o.q = quat.mul(quat.axis(o.ax, o.w * Math.exp(-o.wet * 2.2) * dt + (b * 40 + 2) * Math.sin(st.t + o.ph) * dt), o.q); if (o.melt) o.s -= dt * o.melt * Math.max(o.s, 0.35);
    }
    for (const g of groups) g.list = g.list.filter((o) => o.fix || o.s > 0.02);
  };
  // 舀進碗裡的料。list：{ id, parts, max }，max 是最多幾塊；n：大約共幾塊
  const garnish = (list, n = 7) => {
    const b = m4.pt(nodes.bowl.world(), [0, 0.0535, 0]), all = list.map((o) => ({ ...o, g: pieceGroup('b' + o.id, o.parts) })).filter((o) => o.g.var.length), L = [];
    for (let k = 0; k < Math.ceil(n / list.length); k++) for (const o of all) if (k < (o.max ?? n)) L.push([o, k]);         // 一輪一輪放，每種輪流放一塊
    // 怎麼擺：試四百種，挑最自然的。同一種的兩塊一樣高、一左一右，看起來就是一雙眼睛；全擠在一起、全偏一邊，又像分好類
    let seed = 7, best = { sum: 1e9, at: [] }; const rnd = (m) => (seed = seed * 16807 % 2147483647) % m;                    // 亂數固定：盛湯和結尾是同一碗
    const odd = (at) => { let sum = 0; for (const o of all) { const q = at.filter((_, i) => L[i][0] === o), w = o.id === 13 ? 3 : q.length < 3 ? 1 : 0.4; if (q.length > 1) sum += Math.abs(q.reduce((v, p) => v + p[0], 0) / q.length) * 45; q.forEach((p, i) => { for (const e of q.slice(0, i)) { const x = Math.abs(p[0] - e[0]), z = Math.abs(p[1] - e[1]); sum += w * ((x > 0.012 ? 2 * clamp(2 - z / x) * clamp(1.5 - Math.abs(p[0] + e[0]) / 0.03) : 0) + clamp(1.3 - Math.hypot(x, z) / 0.028)); } }); } return sum; };
    for (let t = 0; t < 400; t++) {
      const turn = t ? 0.5 + rnd(63) / 10 : 0.5, at = L.map((_, i) => { const a = i * 2.4 + turn, r = 0.012 + 0.033 * Math.sqrt((i % 7) / 7); return [Math.cos(a) * r, Math.sin(a) * r]; });
      if (t) for (let i = at.length - 1; i > 0; i--) { const j = rnd(i + 1); [at[i], at[j]] = [at[j], at[i]]; } const sum = odd(at); if (sum < best.sum - 1e-4) best = { sum, at };
    }
    L.forEach(([{ id, g }, k], i) => { const [x, z] = best.at[i], v = (k * 7 + id) % g.var.length, c = g.var[v].c, s1 = Math.min(1, 0.0125 / c.w), lay = LAY[c.up]; g.list.push({ k: v, fix: 1, r: c.r * s1, s: s1, wet: 1, p: [b[0] + x, b[1] + 0.0010 - c.h * s1 * 0.25, b[2] + z], v: [0, 0, 0], q: quat.mul(quat.euler(i * 47 % 16 - 8, i * 97, i * 31 % 16 - 8), lay), ax: [0, 1, 0], w: 0, sink: 0, melt: 0, ph: i }); });
  };
  const stream = { on: 0, a: 0, b: 0, col: [0.8, 0.5, 0.1], solid: 0, w: 0.0032, from: null, to: null };                // from、to 沒給，就是從正上方倒進鍋裡
  const stepStream = (dt) => { if (stream.on) { stream.b = Math.min(1, stream.b + dt * 3.4); stream.a = 0; if (stream.b >= 1 && !stream.bowl && Math.random() < dt * 16) { const e = stream.to || [POT[0] - 0.012, 0, POT[2] + 0.01]; ripple(e[0] + (Math.random() - 0.5) * 0.006, e[2], 0.45); } } else if (stream.b > 0) { stream.a += dt * 3.2; if (stream.a >= stream.b) { stream.a = stream.b = 0; } } };

  /* ---------- 畫面 ---------- */
  prog('obj', S.VS, S.FS_OBJ); prog('lm', S.VS, S.FS_OBJ, { LM: 1 }); prog('liq', S.VS, S.FS_OBJ, { LIQ: 1 }); prog('glass', S.VS, S.FS_OBJ, { GLASS: 1 }); prog('inst', S.VS, S.FS_OBJ, { INST: 1 });
  if (person) { prog('fine', S.VS, S.FS_OBJ, S.shadowDefs(cfg.nb + 3, cfg.nf * 2)); prog('hair', S.VS, S.FS_HAIR); }      // fine：手，影子要細，不能有網點
  prog('sh', S.VS_SHADOW, S.FS_NONE); prog('shi', S.VS_SHADOW, S.FS_NONE, { INST: 1 });
  prog('soup', S.VS_SOUP, S.FS_SOUP); prog('foam', S.VS_FOAM, S.FS_FOAM); prog('door', S.VS, S.FS_DOOR); prog('win', S.VS, S.FS_WINDOW); prog('steam', S.VS_BILL, S.FS_STEAM); prog('flame', S.VS_FLAME, S.FS_FLAME); prog('dust', S.VS_DUST, S.FS_DUST); prog('stream', S.VS_STREAM, S.FS_STREAM);
  prog('down', S.VS_FULL, S.FS_DOWN); prog('up', S.VS_FULL, S.FS_UP); prog('dof', S.VS_FULL, S.FS_DOF, { TAPS: cfg.taps }); prog('soft', S.VS_FULL, S.FS_SOFT); prog('final', S.VS_FULL, S.FS_FINAL);

  const grid = (nu, nv, f) => { const p = [], id = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) p.push(...f(i / nu, j / nv)); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i; id.push(a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1); } return G.mesh({ P: new Float32Array(p), I: new Uint16Array(id) }); };
  const quadMesh = (x0, x1, y0, y1) => G.mesh({ P: new Float32Array([x0, y0, 0, x1, y0, 0, x1, y1, 0, x0, y1, 0]), N: new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]), U: new Float32Array([x0, y0, x1, y0, x1, y1, x0, y1]), I: new Uint16Array([0, 1, 2, 0, 2, 3]) });
  const M = { soup: grid(72, 22, (u, v) => [Math.cos(u * 6.28318531) * v, 0, Math.sin(u * 6.28318531) * v]), foam: grid(420, 72, (u, v) => [u, v, 0]), glass: quadMesh(0.108, 0.698, 0.006, 1.002), win: quadMesh(-1.235, -0.635, 0.24, 1.08) };

  let sh = [], TG = null; const LATER = ['plate', 'bowl', 'figure', 'fbody', 'fhead'];                 // 一開始用不到的，等玩家填生日的時候再載
  const helper = G.aside(base + 't/');
  const [L] = await Promise.all([env(), image(small.includes('lm') ? 'lm_lamp_s.jpg' : 'lm_lamp.jpg', { wrap: false, mips: false }).then((t) => (T.LL = t)), image(small.includes('lm') ? 'lm_ext_s.jpg' : 'lm_ext.jpg', { wrap: false, mips: false }).then((t) => (T.LW = t)), image('haitang_n.jpg').then((t) => (T.hai = t)), image('shade.png', { wrap: false }).then((t) => (T.shade = t)), image('city.jpg', { wrap: false }).then((t) => (T.city = t)), image('noise.png').then((t) => (T.noise = t)),
    ...['static', ...Object.keys(nodes).map((n) => nodes[n].model || n)].filter((n, i, a) => a.indexOf(n) === i && !LATER.includes(n) && !skip.includes(n)).map((n) => load(n))]);
  const stat = await models.static; for (const n in nodes) { const m = nodes[n].model || n; if (models[m]) nodes[n].parts = await models[m]; }
  const pot = { parts: stat.filter((q) => q.tex === 'enamel'), ns: 1 };                 // 鍋子是整間廚房那個模型的一部分，單獨拿出來，才能只調它的表面
  const later = () => Promise.all(LATER.map(async (n) => { nodes[n].parts = await load(n); }));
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
  // 湯勺裡的湯：勺子歪了，湯面還是平的；高過勺口最低的那一點就留不住，所以湯面不會跑到勺子外面
  const cupSoup = () => { const M = nodes.ladle.world(), u = v3.norm([M[1], M[5], M[9]]), d = Math.max(CUP.y - mix(-0.0205, -0.0030, st.spoon.fill), (CUP.y - CUP.rim[1]) * u[1] + CUP.rim[0] * Math.hypot(u[0], u[2])), left = CUP.r - 0.0002 - d; return left > 0 ? { at: m4.pt(M, v3.mad([0, CUP.y, 0], u, -d)), r: (Math.sqrt(CUP.r ** 2 - d * d) + 0.0016) * Math.min(1, Math.sqrt(left / 0.0006)) } : null; };          // 最後一小口慢慢流光
  const extras = [];                                                     // 桌上的六樣食材等，由 night.js 加進來
  const tilt = (o, p) => ({ uTip: o.tip || [0, 0, 1, 9], uNeck: o.neck || [8, 9, 1, 1], uTop: o.tip ? p.top || 0 : 0 });    // 歪著的罐子：裡面的東西要流平
  // 近看的東西（node.near，碗也是）各照一張自己的影子：整間廚房共用的那張，一格有一公釐多，近看是一排鋸齒，東西一轉就跟著爬
  const nearT = [];
  const nearShadows = () => {
    let n = 0; const p = P.sh.use(), bowl = nodes.bowl, on = (e) => e.near && e.parts?.length && e.shown(); for (const o of [bowl, ...extras]) o.sh = null;
    for (const o of [...extras.filter(on).sort((a, b) => b.near - a.near).slice(0, 3), ...(on(bowl) ? [bowl] : [])]) {
      const c = m4.pt(o.world(), [0, 0.048, 0]), r = 0.10 * o.s, d = v3.len(v3.sub(c, lampPos)), t = Math.min(0.9, r / Math.sqrt(Math.max(1e-4, d * d - r * r))), vp = m4.mul(m4.persp(2 * Math.atan(t) * 180 / Math.PI, 1, 0.12, 3.0), m4.look(lampPos, c, [0, 0, -1])), T1 = nearT[n] ||= G.shadowTarget(1024); n++;
      bind(T1); gl.clear(gl.DEPTH_BUFFER_BIT); p.set({ uVP: vp }); for (const e of o === bowl ? [bowl, nodes.ladle, ...extras] : extras) { if (!e.parts || !e.shown() || e.cast === false) continue; const m = e.world(); if (v3.len(v3.sub([m[12], m[13], m[14]], c)) > 0.25) continue; p.set({ uM: m }); for (const q of e.parts) if (q.g.kind !== 'glass') { p.set(tilt(e, q)); q.mesh.draw(q.from || 0, q.g.base); } }
      o.sh = { uSM: vp, uSR: [0.12, 3.0, t], tSD: T1.tex, tSC: T1.tex };
    }
  };
  const withShadow = (o, p, draw) => { if (o.sh) p.set(o.sh); draw(); if (o.sh) p.set({ uSM: lampVP, uSR: common.uSR, tSD: shadowT.tex, tSC: shadowT.tex }); };
  // 門把和靠近門的鑰匙：告訴它門在哪裡、朝哪邊、玻璃多亮（鑰匙飛過來的時候慢慢換過去）
  const byDoor = (o, p, draw) => {
    if (o !== nodes.knob && o !== nodes.key) return draw(); const D = door.world(), n = v3.norm([D[8], D[9], D[10]]), c = m4.pt(D, [0.751, 0.015, 0.0214]), w = v3.dot(n, c), m = o.world(), k = 1 - smooth(0.16, 0.34, v3.dot(n, [m[12], m[13], m[14]]) - w);
    if (k > 0) p.set({ uBe: k, uBk: [...n, w], uBp: c.slice(0, 3), uPane: v3.mul([0.30, 0.50, 0.74], 0.6 * st.ext) }); draw(); if (k > 0) p.set({ uBe: 0 });
  };
  const drawParts = (o, prg, filt, mat) => { for (const p of o.parts) { if (!filt(p) || o.skip === p.tex || o.skip === true) continue; const g = p.g, t = T[p.tex], k = TUNE[p.tex] || {}; if (!t) continue; prg.set({ uM: mat, tA: t.a, tN: t.n, uMetal: g.metal, uGlow: g.glow * (p.tex === 'bulb' ? 5 : 5.5), uNS: (k.ns ?? 0.9) * (o.ns ?? 1), uRg: k.rg ?? 1, uSB: o.sb ?? k.sb ?? 0, uTh: k.th ?? 0, uGain: k.gain || ONE, uAmb: (o.amb ?? 1) * st.amb, uCol: g.col || [1, 1, 1], uAdd: o.hot ? [o.hot, o.hot * 0.8, o.hot * 0.55] : [0, 0, 0], ...tilt(o, p) }); p.mesh.draw(p.from || 0, g.base); } };
  const drawInst = (g, prg, full) => {
    for (const p of g.ps) {
      let off = 0; const rng = p.g.pcs.map((c) => { const s = off; for (const o of g.list) if (g.var[o.k].c === c && off < 120) { p.data.set([o.p[0], o.p[1], o.p[2], o.s, ...o.q], off * 8); off++; } return [s, off - s]; }); if (!off) continue;
      gl.bindVertexArray(p.mesh.vao); gl.bindBuffer(gl.ARRAY_BUFFER, p.inst); gl.bufferSubData(gl.ARRAY_BUFFER, 0, p.data, 0, off * 8);
      if (full) { const t = T[p.tex]; prg.set({ tA: t.a, tN: t.n, uMetal: 0, uGlow: 0, uNS: 0.9, uRg: 0.62, uGain: ONE, uAmb: 1, uAdd: [0, 0, 0] }); }
      p.g.pcs.forEach((c, i) => { const [s, n] = rng[i]; if (!n) return; prg.set({ uM: m4.trs([0, 0, 0], [0, 0, 0, 1], 1), uPc: c.c }); for (const [l, o] of [[6, 0], [7, 16]]) { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 32, s * 32 + o); gl.vertexAttribDivisor(l, 1); } gl.drawElementsInstanced(gl.TRIANGLES, c.count, p.mesh.type, c.start * p.mesh.bpe, n); });
    }
  };
  
  // 湯面上要有多少新顏色 → 紋路的門檻（紋路的深淺大約是常態分布，所以查它的反函數）
  const cut = (a) => { if (a < 1e-4) return 9; const t = Math.sqrt(-2 * Math.log(Math.min(0.5, a / 0.8))); return 0.5 + 0.103 * (t - (2.30753 + 0.27061 * t) / (1 + 0.99229 * t + 0.04481 * t * t)); };
  function render() {
    const s = st.soup, EL = lampNow, EW = st.ext * (1 + st.flash * 1.6); st.frame++;
    sh = L.sh[0].map((r, i) => r.map((c, k) => c * EL * L.k[0] + L.sh[1][i][k] * EW * L.k[1])).flat();
    common = { uVP: cam.vp, uEye: cam.eye, uLP: lampPos, uLO: lampRim, uLC: v3.mul(LC, lampNow), uLX: lampAxis, uTW: ONE, uSh: new Float32Array(sh), uFP: [POT[0], 0.045, POT[2]], uFC: [0.0005 * st.flame, 0.0015 * st.flame, 0.0040 * st.flame], uEL: EL * L.k[0], uEW: EW * L.k[1], uFocus: cam.fd, uAp: cam.ap, uT: st.t, uLods: 5, uFr: reduced ? 0 : st.frame % 64, uSM: lampVP, uSR: [0.12, 3.0, TAN], tEL: T.EL, tEW: T.EW, tSD: shadowT.tex, tSC: shadowT.tex };
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.depthMask(true);
    if (lampNow > 0.002 && !plug.calm?.()) {                                    // calm：燈和東西都沒在動的時候，影子不用每一格重算
      bind(shadowT); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.2, 2);
      const p = P.sh.use(); p.set({ uVP: lampVP, uM: I4, uTop: 0 }); for (const q of stat) if (q.tex !== 'plaster') q.mesh.draw(); each((o) => { if (o.cast === false) return; p.set({ uM: o.world() }); for (const q of o.parts) if (q.g.kind !== 'glass') { p.set(tilt(o, q)); q.mesh.draw(q.from || 0, q.g.base); } });
      const pi = P.shi.use(); pi.set({ uVP: lampVP }); for (const g of groups) if (g.list.length) drawInst(g, pi, false); nearShadows(); gl.disable(gl.POLYGON_OFFSET_FILL);
    }
    const solids = () => {
    // 靜態場景（烘焙光照）
    const occ = new Float32Array(48), top = plug.occ || 8; let on = 0; each((o) => { if (o.occ && on < top) { const w = m4.pt(o.world(), o.occ); occ.set([w[0], w[1], w[2], o.occ[3] * (typeof o.s === 'number' ? o.s : 1)], on++ * 4); } });
    let p = use('lm'); p.set({ tLL: T.LL, tLW: T.LW, uLS: [L.lm[0] * L.k[0], L.lm[1] * L.k[1]], uOcc: occ, uOccN: on }); drawParts({ parts: stat }, p, (q) => !pot.parts.includes(q), I4); drawParts(pot, p, () => true, I4);
    for (const k of person ? ['obj', 'fine'] : ['obj']) { p = use(k); p.set({ uOccN: 0 }); each((o) => { if (!person || !!o.fine === (k === 'fine')) byDoor(o, p, () => withShadow(o, p, () => drawParts(o, p, (q) => q.g.kind === 'std', o.world()))); }); }
    if (person && nodes.fhead.shown()) { p = use('hair'); const m = nodes.fhead.world(); p.set({ uCen: m4.pt(m, [0, 0.735, -0.012]).slice(0, 3) }); drawParts(nodes.fhead, p, (q) => q.g.kind === 'hair', m); }
    if (groups.some((g) => g.list.length)) { p = use('inst'); p.set({ uOccN: 0 }); for (const g of groups) if (g.list.length) drawInst(g, p, true); }
    p = use('liq'); p.set({ uOccN: 0 }); each((o) => withShadow(o, p, () => drawParts(o, p, (q) => q.g.kind === 'liquid', o.world())));
    if (s.on) { p = use('soup'); p.set({ tNo: T.noise, uC: [POT[0], POT[1] + s.level, POT[2]], uBroth: s.broth, uSwirl: s.swirl, uR: SOUP_R, uBoil: s.boil, uBub: s.fizz, uFoam: s.foam, uOil: s.oil, uMix: cut(s.mix), uWind: s.wind, uSpin: [s.turn, clamp(s.spin * 0.34, -1.5, 1.5)], uShade: 1, uDeep: 0.45, uDome: hump(), uShd: 1, uRip: rip }); M.soup.draw(); }
    const pool = (c, r, broth, oil, deep) => { p = use('soup'); p.set({ tNo: T.noise, uC: [c[0], c[1], c[2]], uBroth: broth, uSwirl: broth, uR: r, uBoil: -0.04, uBub: st.t * 0.9, uFoam: 0, uOil: oil, uMix: 9, uWind: 0, uSpin: [0, 0], uShade: 1, uDeep: deep, uDome: 0, uShd: 1, uRip: STILL }); M.soup.draw(); };
    if (st.bowlSoup.on && st.bowlSoup.fill > -0.06 && nodes.bowl.shown()) { const y = mix(0.0155, 0.0545, st.bowlSoup.fill); pool(m4.pt(nodes.bowl.world(), [0, y, 0]), inner(BOWL_IN, y) * nodes.bowl.s, st.bowlSoup.broth, st.bowlSoup.oil, 0.4); }
    if (st.spoon.on && st.spoon.fill > 0.02 && nodes.ladle.shown()) { const c = cupSoup(); if (c) pool(c.at, c.r, s.broth, 0.5, 0.35); }
    for (const b of pools) if (b.node.shown()) pool(m4.pt(b.node.world(), [0, b.y, 0]), b.r * b.node.s, b.broth, b.oil ?? 0.3, b.deep ?? 0.4);
    if (s.over > 0.005) { p = use('foam'); p.set({ tNo: T.noise, uC: POT, uOver: s.over, uPuff: s.puff, uBroth: s.broth }); M.foam.draw(); }
    };
    const plain = common; plug.before?.(solids, (f) => { common = f ? { ...plain, ...f(plain) } : plain; }); let p;
    bind(TG.main); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); plug.first?.(); if (!plug.shut?.()) solids();
    if (plug.panes) plug.panes(); else { if (door.shown() && door.glass !== false) { const m = st.man, bx = reduced ? 0 : Math.sin(st.t * 0.55) * 0.0018 + Math.sin(st.t * 0.23 + 1) * 0.0014, mx = 0.403 + m.x + bx + 0.030 * Math.tanh(cam.sway * 2) * m.follow, my = m.y + (reduced ? 0 : Math.sin(st.t * 1.35) * 0.0011); p = use('door'); p.set({ uM: door.world(), tH: T.hai, tM: T.shade, tNo: T.noise, uBack: v3.mul([0.30, 0.50, 0.74], 1.15 * st.ext), uGlowPos: st.sweep, uMan: [mx, my, m.s, 0], uDist: m.dist, uManA: m.a, uRain: st.slide, uFlash: st.flash, uFog: [mx, 0.655 + my, 0.10, st.fog] }); M.glass.draw(); }
    p = use('win'); p.set({ uM: m4.trs([0, 0, -1.84], [0, 0, 0, 1], 1), tCity: T.city, tNo: T.noise, uFall: st.fall, uWet: 1, uFlash: st.flash, uBack: v3.mul(ONE, 1.0 * st.ext) }); M.win.draw(); }
    // 透明的東西：保留景深用的 alpha
    gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE);
    p = use('glass'); p.set({ uOccN: 0 }); gl.enable(gl.CULL_FACE); for (const f of [gl.FRONT, gl.BACK]) { gl.cullFace(f); each((o) => drawParts(o, p, (q) => q.g.kind === 'glass', o.world())); } gl.disable(gl.CULL_FACE);
    // 倒下來的那一柱畫兩次：先把後面染成它的顏色（蜂蜜、麻油是透的），再加上它自己的顏色和反光
    if (stream.b > 0) { p = use('stream'); p.set({ uA0: stream.from || [POT[0] + 0.004, POT[1] + 0.46, POT[2]], uA1: stream.to || [POT[0] - 0.012, level() - 0.001, POT[2] + 0.01], uW: stream.w, uCut0: stream.a, uCut1: Math.max(stream.a + 0.001, stream.b), uCol: stream.col, uSolid: stream.solid, uLip: stream.bowl ? 1 : 0, uTint: 1 });      /* uLip：從勺口漫出來的，開頭是一片舌頭的樣子 */ gl.blendFuncSeparate(gl.ZERO, gl.SRC_COLOR, gl.ZERO, gl.ONE); G.strip(82); gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE); p.set({ uTint: 0 }); gl.depthMask(true); G.strip(82); gl.depthMask(false); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); }
    const bill = (o, n = 1) => { p.set(o); G.strip(4); };
    if (st.steam.pot > 0.01) { p = use('steam'); p.set({ tNo: T.noise, uRight: cam.right }); const a = st.steam.pot, r = Math.min(1.8, 0.8 + a * 0.35); for (let i = 0; i < 3; i++) bill({ uC: [POT[0] + [-0.035, 0.03, 0.0][i], POT[1] + 0.085, POT[2] + [-0.03, 0.0, 0.035][i]], uSz: [0.26 * r, 0.40 * r], uA: 0.42 * Math.min(2, a) * [0.8, 1, 0.8][i], uSeed: i * 3.7 + 0.4, uRun: st.steam.run }); }
    if (st.steam.bowl > 0.01 && nodes.bowl.shown()) { p = use('steam'); p.set({ tNo: T.noise, uRight: cam.right }); const c = m4.pt(nodes.bowl.world(), [0, 0.056, 0]), k = nodes.bowl.s; for (let i = 0; i < 2; i++) bill({ uC: [c[0] + [-0.012, 0.014][i] * k, c[1], c[2] + [-0.01, 0.012][i] * k], uSz: [0.13 * k, 0.24 * k], uA: 0.55 * st.steam.bowl, uSeed: i * 2.9 + 1.3, uRun: st.t * 0.8 }); }
    if (st.steam.spoon > 0.01 && nodes.ladle.shown()) { p = use('steam'); p.set({ tNo: T.noise, uRight: cam.right }); const c = cupSoup()?.at || m4.pt(nodes.ladle.world(), [0, -0.003, 0]); for (let i = 0; i < 2; i++) bill({ uC: [c[0] + [-0.008, 0.009][i], c[1], c[2]], uSz: [0.075, 0.13], uA: 0.62 * st.steam.spoon, uSeed: i * 2.3 + 5.1, uRun: st.t * 0.9 }); }
    if (puffs.length) { p = use('steam'); p.set({ tNo: T.noise, uRight: cam.right }); for (const o of puffs) if (o.a > 0.01) for (let i = 0; i < 2; i++) bill({ uC: [o.pos[0] + [-0.010, 0.011][i], o.pos[1], o.pos[2] + [-0.008, 0.009][i]], uSz: o.size, uA: 0.5 * o.a, uSeed: o.seed + i * 2.9, uRun: st.t * 0.8 }); }
    plug.last?.();
    gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE);
    if (st.flame > 0.01) { p = use('flame'); p.set({ tNo: T.noise }); const f = Math.min(1.6, st.flame); for (let i = 0; i < 34; i++) { const a = i / 34 * 6.2832 + 0.05 + 0.03 * Math.sin(i * 5.1), c = Math.cos(a), s = Math.sin(a), w = 0.86 + 0.14 * Math.sin(st.t * 9.1 + i * 2.7) * Math.sin(st.t * 5.3 + i); bill({ uC: [POT[0] + c * 0.050, 0.0365, POT[2] + s * 0.050], uUp: v3.norm([c, 0.30 + 0.10 * Math.sin(i * 3.7), s]), uSz: [0.0150, (0.018 + 0.038 * f) * w * (0.88 + 0.12 * Math.sin(i * 7.3))], uA: Math.min(1, f * 1.3), uSeed: i * 1.7 }); } }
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
    if (text) {
      if (document.fonts?.load) await document.fonts.load(`64px ${font}`, text).catch(() => {}); let n, ls, wide; const width = (l, k = 0.55) => x.measureText(l).width - (/[，。、？！…]$/.test(l) ? n * k : 0);
      const put = (size, cut) => { n = size; x.font = `400 ${n}px ${font}`; ls = []; for (const p of phrases(text)) { const l = ls[ls.length - 1]; if (l && width(l + p, 1) <= 850 && l.length + p.length <= 9) ls[ls.length - 1] += p; else ls.push(...(cut ? breakInto(p, (w) => width(w, 1), 850) : [p])); } wide = Math.max(...ls.map((l) => width(l))); return ls.length * n * 1.5 <= 470 && wide <= 826; };
      for (let k = 92, cut = false; !put(k, cut) && k > 20;) { k -= 4; if (!cut && k < 72) { cut = true; k = 92; } }                           // 先把字縮小一點，讓每個短句各佔一行；還是放不下，才在詞和詞中間換行
      const left = Math.max(80, (992 - wide) / 2 - 8); x.fillStyle = 'rgba(38,26,22,.97)'; x.strokeStyle = 'rgba(38,26,22,.55)'; x.lineWidth = n * 0.028; x.textBaseline = 'middle'; ls.forEach((l, i) => { const a = left + (i % 2) * 6, b = 294 + (i - (ls.length - 1) / 2) * n * 1.5; x.fillText(l, a, b); x.strokeText(l, a, b); }); }
    const t = G.texImage(c, { srgb: true }); if (T.slip.own) gl.deleteTexture(T.slip.a); T.slip = { a: t, n: T.slip.n, own: 1 };
  };

  /* ---------- 時間 ---------- */
  const hooks = new Set(), after = new Set(), halt = () => { hooks.clear(); tweens.length = 0; stream.on = 0; stream.a = stream.b = 0; };   // after：鏡頭動完才做的事（介面跟著東西走）
  function update(dt) {
    st.t += dt; st.slide += (st.rain - st.slide) * (1 - Math.exp(-dt * 1.6)); st.fall += st.slide * dt; st.steam.run += (0.9 + st.steam.pot * 0.5) * dt; stepTweens(dt); for (const h of hooks) h(dt, st.t); stepLamp(dt); stepPieces(dt); stepStream(dt); for (let i = 0; i < 6; i++) rip[i * 4 + 2] += dt;
    if (st.soup.boil > 0.15 && Math.random() < dt * 5 * st.soup.boil) ripple(POT[0] + (Math.random() - 0.5) * 0.15, POT[2] + (Math.random() - 0.5) * 0.15, 0.3 * st.soup.boil);
    // 鐘：故事開始的時候是兩點十七分，之後照真的時間走；skip 是小火慢慢煮的時候跳過的分鐘數。還沒開始（run）就停在同一分鐘裡
    st.sec = st.run ? st.sec + dt : (st.sec + dt) % 60; const sec = Math.floor(st.sec); if (sec !== beat) { beat = sec; onSecond(st.sec - sec); } const f = Math.min(1, (st.sec - sec) * 9), ss = sec - 1 + f + 0.12 * Math.sin(f * 3.14), mm = 17 + st.skip + st.sec / 60; nodes.hourhand.q = quat.axis([0, 0, 1], (2 + mm / 60) * -30); nodes.minutehand.q = quat.axis([0, 0, 1], mm * -6); nodes.sechand.q = quat.axis([0, 0, 1], (ss % 60) * -6);
    stepCam(dt); for (const f of after) f(dt);
  }
  let run = false, last = 0, acc = 0; const fit = governor(), laps = [];
  const loop = (now) => {
    if (!run) return; requestAnimationFrame(loop); const raw = (now - last) / 1000; last = now; const dt = clamp(raw, 0.001, 0.05); if (gl.isContextLost()) return;
    const w = canvas.width, h = canvas.height; resize(); update(dt); if (!plug.rest || canvas.width !== w || canvas.height !== h) render(); if (plug.rest) return;   // rest：整個畫面被紙蓋住的時候，時間照走、不用重畫
    // 跟不上就降一點解析度，順了再慢慢調回來
    if (raw < 0.25) { acc += raw; laps.push(raw); } if (acc > 1.2) { scale = fit(steady(laps), plug.brisk); acc = laps.length = 0; }
  };
  const start = () => { if (run) return; run = live = true; last = performance.now(); requestAnimationFrame(loop); }, stop = () => { run = live = false; };
  const pointer = (x, y) => { cam.tx = clamp(x, -1, 1); cam.ty = clamp(y, -1, 1); };
  const hit = (x, y, list) => { let best = null, bd = 1e9; for (const o of list) { const [sx, sy, w] = project(m4.pt(o.world(), o.center || [0, 0.04, 0])), r = Math.max(30, (o.radius || 0.06) / w / Math.tan(cur.fov * Math.PI / 360) * canvas.clientHeight / 2), d = Math.hypot(sx - x, sy - y); if (d < r && d < bd) { bd = d; best = o; } } return best; };
  // 拍一張固定尺寸的照片（分享圖用）
  const photo = (w, h, shot, tweak = () => {}) => { const keep = { a: cam.a, b: cam.b, t: cam.t, f: cam.focus, px: cam.px, py: cam.py, rest: cam.rest, fd: cam.fd }; const undo = tweak() || (() => {}); setSize(w, h); cam.a = cam.b = shot; cam.t = 1; cam.focus = null; cam.snap = true; cam.px = cam.py = cam.tx = cam.ty = cam.rest = 0; update(0.0001); render(); const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(canvas, 0, 0); undo(); Object.assign(cam, { a: keep.a, b: keep.b, t: keep.t, focus: keep.f, px: keep.px, py: keep.py, rest: keep.rest, fd: keep.fd }); resize(); update(0.0001); render(); return c; };
  resize(); update(0.001);
  // 門開 a 度：繞著外側的門邊轉，才不會卡進門框
  const DOOR = [...nodes.door.pos], openDoor = (a) => { const q = quat.euler(0, a, 0), h = [0, 0, -0.021]; nodes.door.q = q; nodes.door.pos = v3.add(DOOR, v3.sub(h, quat.rot(q, h))); };
  return { G, st, nodes, slices, extras, pot, plug, puffs, pools, S, prog, use, bind, M, sw, get size() { return [W, H]; }, get lampPos() { return lampPos; }, openDoor, cam, to, shoot, focusOn, place, facing, project, ground, get aspect() { return aspect; }, hit, swing, ripple, drop, split, heap, launch, level, garnish, paintSlip, stream, load, image, sheet, helper, later, sharpen, hooks, after, halt, start, stop, update, render, resize, setSize, pointer, photo, groups, T, onSplash: (f) => { onSplash = f; }, onSecond: (f) => { onSecond = f; }, get lampNow() { return lampNow; }, get info() { return { W, H, scale, Q, half, samples: cfg.ms }; }, clearPieces: () => groups.forEach((g) => { g.list = []; }) };
}
