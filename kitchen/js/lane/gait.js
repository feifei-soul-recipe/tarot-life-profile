/* 走路：腳踩下去就釘在地上，身體從腳上面過去。
   一個人一個 walker。每一格告訴它身體在哪裡、朝哪裡，它決定哪隻腳什麼時候離地、落在哪裡，再從腳的位置往回算踝、膝、髖要彎多少。
   骨盆、肩膀、頭、垂著的那隻手、傘、大衣的下襬，都跟著同一個節拍。停下來會把最後一步走完、兩腳並好；原地轉身是一小步一小步踏過去。
   單位是公尺和弧度。人的座標：+z 正前方，+x 左手邊，原點在兩腳中間的地上。yaw 往右轉是正的，跟 body.js 一樣。 */
import { clamp, mix, smooth } from '../world.js';

const TAU = Math.PI * 2, D = Math.PI / 180, wrap = (a) => a - Math.round(a / TAU) * TAU, mod = (a) => a - Math.floor(a);
// 骨架：髖、膝、踝、腳尖的關節在哪裡 [高, 前後]。跟 street.js 的 VS_MAN 是同一組數字
export const HIP = 0.880, SIDE = 0.088;
const KNEE = [0.462, -0.004], ANK = [0.088, -0.012], BALL = [0.055, 0.112], HEEL = -0.066, TIP = 0.176;
const TH = Math.hypot(HIP - KNEE[0], KNEE[1]), SH = Math.hypot(KNEE[0] - ANK[0], ANK[1] - KNEE[1]), A1 = Math.atan2(-KNEE[1], HIP - KNEE[0]), A2 = Math.atan2(KNEE[1] - ANK[1], KNEE[0] - ANK[0]);
const LONG = Math.sqrt(TH * TH + SH * SH + 2 * TH * SH * Math.cos(5 * D));            // 腿最長伸到這裡：膝蓋永遠留五度，不會打直鎖死

/* 步態：左邊是慢慢走，右邊是快走，中間照步子的大小混。對照真人走路的髖、膝、踝角度調出來的（調的工具在 models/walk/）
   st 一圈裡踩著地的比例；lead 腳落在身體前面多遠（幾步）；hs 腳跟著地時腳尖翹幾度；rise、off、bow 腳跟什麼時候離地、抬幾度、怎麼抬；
   drop、drop1、wave、wp 骨盆低多少、起伏多少；y、p、t 腳在半空中的高度、角度、時間；end 落地前還剩多少往前的速度 */
const GAIT = { st: [0.6022, 0.6], lead: [0.4637, 0.45], hs: [13.38, 15.08], rise: [0.5893, 0.4966], off: [49.29, 58.35], bow: [0.8004, 0.6], drop: [0.02259, 0.02482], drop1: [0.0001154, -0.0005064], wave: [0.007394, 0.01497], wp: [0.2394, 0.2422], y1: [0.148, 0.1258], y2: [0.1267, 0.102], y3: [0.01798, 0.02115], y4: [0.01133, 0.01298], p1: [12, 10.35], p2: [36, 36], p3: [2.173, -0.6257], p4: [11.86, 17.84], t2: [0.3411, 0.3937], t3: [0.7188, 0.6335], t4: [0.95, 0.95], end: [0.2072, 0.2563] };
/* 一步多大（公尺）：走得快，步子跟著大，節奏只快一點點 */
export const stepOf = (v) => (v > 1.95 ? 0.77 + (v - 1.95) * 0.30 : clamp(0.585 * Math.sqrt(Math.max(v, 0)), 0.16, 0.77));

/* 腳掌：th 是腳尖翹起來多少（負的是腳跟離地）。回傳腳踝在哪裡（原點在腳掌平放時髖的正下方）、腳尖要折多少。
   腳跟先著地，繞著腳跟放平；離地時先繞著前腳掌，再繞著腳尖 */
function sole(th) {
  if (th >= 0) { const c = Math.cos(th), s = Math.sin(th), z = ANK[1] - HEEL, y = ANK[0]; return { z: HEEL + z * c - y * s, y: y * c + z * s, toe: 0 }; }
  const e = -th, lim = 32 * D, bend = lim * (1 - Math.exp(-e / lim)), r = e - bend, c = Math.cos(e), s = Math.sin(e), k = Math.cos(r), n = Math.sin(r), bz = BALL[1] - TIP, by = BALL[0], z = ANK[1] - BALL[1], y = ANK[0] - BALL[0];
  return { z: TIP + bz * k + by * n + z * c + y * s, y: by * k - bz * n + y * c - z * s, toe: -bend };
}
/* 踩著地的時候腳掌的角度：u 從著地（0）到離地（1），k 是步子多大；tilt 是離地那一刻轉多快 */
const plant = (u, k, G) => { if (u < 0.15) return G.hs * D * k * (1 - smooth(0, 0.15, u)); if (u < G.rise) return 0; const t = (u - G.rise) / (1 - G.rise); return -G.off * D * k * t * t * (G.bow + (1 - G.bow) * t); }, tilt = (k, G) => -G.off * D * k * (3 - G.bow) / (1 - G.rise);
/* 腿：腳踝在髖的前面 z、下面 y。回傳髖、膝要轉多少（正的是往後） */
function bend(z, y) { const l = Math.min(Math.hypot(z, y), LONG), K = Math.acos(clamp((l * l - TH * TH - SH * SH) / (2 * TH * SH), -1, 1)); return [Math.atan2(-z, y) - Math.atan2(SH * Math.sin(K), TH + SH * Math.cos(K)) - A1, K + A1 - A2]; }
/* 平滑的曲線：經過每個點，中間沒有折角。m0、m1 是兩頭的斜率 */
function curve(K, m0, m1, t) {
  let i = 0; const n = K.length - 1; while (i < n - 1 && t > K[i + 1][0]) i++; const M = (j) => (j === 0 ? m0 : j === n ? m1 : (K[j + 1][1] - K[j - 1][1]) / (K[j + 1][0] - K[j - 1][0])), [x, a] = K[i], [e, b] = K[i + 1], h = e - x, u = clamp((t - x) / h);
  return ((2 * u - 3) * u * u + 1) * a + ((u - 2) * u + 1) * u * h * M(i) + (3 - 2 * u) * u * u * b + (u - 1) * u * u * h * M(i + 1);
}
// 大衣被腿頂開多少：從腰往下看，布的長度以內，腿最突出的是哪一點
function reach(h, k, back) {
  let best = -1; const sh = Math.sin(h), ch = Math.cos(h);
  for (let y0 = 0.56; y0 > 0.21; y0 -= 0.02) { const w = k * smooth(0.535, 0.39, y0), s = Math.sin(w), c = Math.cos(w), a = y0 - 0.462, b = back ? -0.067 - 0.0455 * y0 : 0.068, y = a * c - b * s - 0.418, z = a * s + b * c - 0.004, dy = -0.07 - y * ch + z * sh, dz = y * sh + z * ch, q = back ? -0.101 - dz : dz - 0.138; best = Math.max(best, Math.atan2(q, Math.max(dy, 0.02)) - Math.max(0, Math.hypot(dy, q) - 0.482) * 9); }
  return best;
}

export function walker() {
  const foot = (s) => ({ s, on: true, p: 0, t: 0, T: 1, x: 0, z: 0, yaw: 0, tx: 0, tz: 0, tyaw: 0, ax: 0, az: 0, ay: 0, th: 0, toe: 0, h: [0, 0, 0], roll: 0, a: [0, 0, 0, 0] }), G = {}, left = (y) => [Math.cos(y), Math.sin(y)], fore = (y) => [-Math.sin(y), Math.cos(y)];
  /* ph 走到第幾圈（一圈兩步）；k 步子多大（一般走路是 1）；kb 身體跟著動多少；feet 兩隻腳；cloth 大衣右後、右前、左後、左前各盪開多少；hip 骨盆真的多高，lift 照節拍該起伏多少（鏡頭用這個，比較平順）；fell 這一格剛著地的腳 */
  const w = { live: false, x: 0, z: 0, yaw: 0, vx: 0, vz: 0, v: 0, acc: 0, turn: 0, ph: 0.055, rate: 0, k: 0, kf: 1, kb: 0, sink: 0, dt: 0, hip: HIP, lift: 0, sway: 0, feet: [foot(1), foot(-1)], cloth: [0, 0, 0, 0], flap: [0, 0, 0, 0], fell: [], root: {}, chest: {}, head: {}, umb: {}, arm: [0, 0, 0], load: 0, bag: { a: 0, p: 0, u: 0 } };
  w.stand = (x, z, yaw) => { const l = left(yaw); Object.assign(w, { live: true, x, z, yaw, vx: 0, vz: 0, v: 0, acc: 0, turn: 0, ph: 0.055, rate: 0, k: 0, kf: 1, kb: 0, sink: 0 }); w.cloth.fill(0); w.flap.fill(0); Object.assign(w.bag, { a: 0, p: 0, u: 0 }); for (const f of w.feet) Object.assign(f, { on: true, x: x + l[0] * SIDE * f.s, z: z + l[1] * SIDE * f.s, yaw }); };
  w.shift = (dx, dz = 0) => { w.x += dx; w.z += dz; for (const f of w.feet) { f.x += dx; f.x0 += dx; f.tx += dx; f.z += dz; f.z0 += dz; f.tz += dz; } };
  /* 走一格：o 是身體現在的位置（x、z、yaw），t 是時間 */
  w.move = (dt, o, t = 0) => {
    w.fell.length = 0; if (!w.live || Math.hypot(o.x - w.x, o.z - w.z) > 0.9) w.stand(o.x, o.z, o.yaw); w.dt = dt; if (dt < 1e-5) return pose(o, t);
    const sm = (r) => 1 - Math.exp(-dt * r), a = sm(14), v0 = w.v; w.vx += ((o.x - w.x) / dt - w.vx) * a; w.vz += ((o.z - w.z) / dt - w.vz) * a; w.turn += (wrap(o.yaw - w.yaw) / dt - w.turn) * sm(8); w.x = o.x; w.z = o.z; w.yaw = o.yaw;
    const v = w.v = Math.hypot(w.vx, w.vz), go = v > 0.10, d = v > 0.05 ? [w.vx / v, w.vz / v] : fore(o.yaw), face = Math.cos(wrap(Math.atan2(-d[0], d[1]) - o.yaw)), s = go ? stepOf(v) * mix(0.52, 1, smooth(-0.3, 0.9, face)) : 0.16; w.kf += (clamp(face * 1.3, 0.12, 1) - w.kf) * sm(8); w.acc += ((v - v0) / dt - w.acc) * sm(5); w.k += ((go ? Math.min(s / 0.64, 1.18) : 0) - w.k) * sm(5); { const q = clamp((w.k - 0.62) / 0.58, -0.35, 1.05); for (const n in GAIT) G[n] = mix(GAIT[n][0], GAIT[n][1], q); }
    // 站著的時候，有哪隻腳沒站好，就把它踏好
    const l = left(o.yaw), home = (f, q) => [o.x + l[0] * q * f.s, o.z + l[1] * q * f.s], off = (f) => { const h = home(f, SIDE); return !f.on || Math.hypot(f.x - h[0], f.z - h[1]) > 0.030 || Math.abs(wrap(f.yaw - o.yaw)) > 0.16; }, need = !go && w.feet.some(off);
    w.kb += ((go ? w.k : need ? 0.42 : 0) - w.kb) * sm(5); w.rate += ((go ? v / (2 * s) : need ? 0.92 : 0) - w.rate) * sm(go || need ? 12 : 30);
    let step = w.rate * dt;
    // 對拍：踩著的那隻腳在身體後面多遠，就該走到這一圈的哪裡。起步、變快、轉彎的時候，節拍跟著腳走
    if (go) { let e = 0, n = 0; for (const f of w.feet) if (f.on) { const q = clamp(1 - Math.abs(f.p / G.st - 0.5) * 1.6, 0.15, 1); e += q * (G.lead / 2 - f.p - ((f.x - o.x) * d[0] + (f.z - o.z) * d[1]) / (2 * s)); n += q; } if (n) step += clamp(e / n * 4.5, -0.5 * w.rate, 1.0) * dt; }
    if (!go && !need) { const p = mod(w.ph * 2) / 2; step = p < 0.06 ? Math.min(step, 0.06 - p) : 0; } w.ph += step;
    const ahead = go ? G.lead * s : 0, narrow = mix(SIDE, 0.052, clamp(w.k));
    w.feet.forEach((f, i) => {
      const p = f.p = mod(w.ph + i / 2); if (p < G.st) { if (!f.on) { f.on = true; f.x = f.tx; f.z = f.tz; f.yaw = f.tyaw; w.fell.push({ x: f.x, z: f.z, k: w.k }); } f.th = plant(p / G.st, w.k * w.kf, G); return; }
      f.t = (p - G.st) / (1 - G.st); f.T = (1 - G.st) / Math.max(w.rate, 0.2); const rest = f.T * (1 - f.t);
      if (f.on) { const g = fore(f.yaw), th = Math.min(plant(1, w.k * w.kf, G), f.th), W = tilt(w.k * w.kf, G) * w.rate / G.st, A = sole(th), B = sole(th + W * 0.002), dz = (B.z - A.z) / 0.002; Object.assign(f, { on: false, x0: f.x + g[0] * A.z, z0: f.z + g[1] * A.z, y0: A.y, vx: g[0] * dz, vz: g[1] * dz, vy: (B.y - A.y) / 0.002, th0: th, w0: W, toe0: A.toe, yaw0: f.yaw }); }   // 離地：接著剛才的樣子和速度
      const h = home(f, narrow); f.tx = h[0] + w.vx * rest + d[0] * ahead; f.tz = h[1] + w.vz * rest + d[1] * ahead; f.tyaw = f.yaw0 + wrap(o.yaw + w.turn * Math.min(rest, 0.3) * 0.6 - f.yaw0);
    });
    const a0 = w.arm[0]; pose(o, t);
    if (w.load) { const b = w.bag, u = v * face - 0.6 * (w.arm[0] - a0) / dt; b.u += (u - b.u) * sm(20); for (let i = 0; i < 2; i++) { const da = b.p + b.u / 0.26; b.p += (-37 * b.a - 7.6 * da) * dt / 2; b.a = clamp(b.a + (b.p + b.u / 0.26) * dt / 2, -0.45, 0.45); } }          // 提著的袋子：從手垂下來 26 公分的鐘擺，手往前它就留在後面，慢半拍才跟上
    // 大衣：腿頂到就跟著出去，腿收回去以後照重力慢慢盪回來
    [[0, true], [0, false], [1, true], [1, false]].forEach(([i, back], j) => { const r = Math.max(0, reach(w.feet[i].a[0], w.feet[i].a[1], back) + 0.055), x0 = w.cloth[j]; w.flap[j] += (-27 * (x0 - (back ? 0.05 * v : 0)) - 6.5 * w.flap[j]) * dt; let x = x0 + w.flap[j] * dt; if (x < r) { w.flap[j] = clamp((r - x0) / dt, w.flap[j], 4); x = r; } w.cloth[j] = Math.max(x, 0); });
  };
  function pose(o, t) {
    const k = w.kb, l = left(o.yaw), c1 = (q) => Math.cos(TAU * (w.ph - q)), c2 = (q) => Math.cos(2 * TAU * (w.ph - q)), sway = w.sway = 0.020 * k * c1(0.31) + 0.005 * (1 - Math.min(1, k)) * Math.sin(t * 0.41), yaw = o.yaw + 4.5 * D * k * c1(0), list = 2.6 * D * k * c1(0.17), q = left(yaw), g0 = fore(o.yaw);
    // 腳踝在哪裡
    for (const f of w.feet) {
      if (f.on) { const a = sole(f.th), g = fore(f.yaw); f.ax = f.x + g[0] * a.z; f.az = f.z + g[1] * a.z; f.ay = a.y; f.toe = a.toe; continue; }
      const { t: u, T } = f, kk = Math.max(w.k, 0.18), kp = w.k * w.kf, e = sole(G.hs * D * kp), g = fore(f.tyaw), fly = (a, m, b, n) => ((2 * u - 3) * u * u + 1) * a + ((u - 2) * u + 1) * u * m * T + (3 - 2 * u) * u * u * b + (u - 1) * u * u * n * G.end * T, up = (n) => ANK[0] + n * kk, a = f.th0 / D;
      f.ax = fly(f.x0, f.vx, f.tx + g[0] * e.z, w.vx); f.az = fly(f.z0, f.vz, f.tz + g[1] * e.z, w.vz); f.yaw = f.yaw0 + wrap(f.tyaw - f.yaw0) * smooth(0.05, 0.95, u);
      f.ay = curve([[0, f.y0], [0.16, Math.max(f.y0 + 0.004, up(G.y1))], [G.t2, up(G.y2)], [G.t3, up(G.y3)], [G.t4, up(G.y4)], [1, e.y]], f.vy * T, 0, u); f.th = curve([[0, a], [0.13, a - G.p1 * kk], [G.t2, -G.p2 * kk], [G.t3, G.p3 * kk], [G.t4, G.p4 * kp], [1, G.hs * kp]], f.w0 * T / D, 0, u) * D; f.toe = f.toe0 * (1 - smooth(0, 0.34, u));
    }
    // 骨盆多高：照節拍起伏，但不能高到腿構不到。踩在後面那隻腳構不到，就先把腳跟抬起來
    const hip = (f, y) => [o.x + l[0] * sway + q[0] * SIDE * f.s, y + SIDE * f.s * Math.sin(list), o.z + l[1] * sway + q[1] * SIDE * f.s], top = (f) => { const h = hip(f, 0), d = Math.hypot(f.ax - h[0], f.az - h[2]); return f.ay + Math.sqrt(Math.max(0.05, LONG * LONG - d * d)) - h[1]; };
    let y = HIP - G.drop * k * k - G.drop1 * k + G.wave * k * k * c2(G.wp), m = y; w.lift = y - HIP;
    for (const f of w.feet) if (f.on) {
      if (top(f) < y && (f.x - o.x) * g0[0] + (f.z - o.z) * g0[1] < 0) { const g = fore(f.yaw), t0 = f.th, put = (th) => { const a = sole(th); f.th = th; f.ax = f.x + g[0] * a.z; f.az = f.z + g[1] * a.z; f.ay = a.y; f.toe = a.toe; return top(f); }; let lo = 0, hi = 1.25 + t0; for (let i = 0; i < 11; i++) { const n = (lo + hi) / 2; if (put(t0 - n) < y) lo = n; else hi = n; } put(t0 - hi); } m = Math.min(m, top(f));
    } else if (f.t > 0.35) { const n = top(f); if (n < y) m = Math.min(m, mix(y, n, smooth(0.35, 0.92, f.t))); }                                                      // 快要落地的那隻腳：身體先準備好
    w.sink += (y - m - w.sink) * (1 - Math.exp(-w.dt * (y - m > w.sink ? 30 : 9))); y = w.hip = y - w.sink;                                                         // 真的構不到，身體慢慢低下去，不要一下子掉
    for (const f of w.feet) { const h = f.h = hip(f, y), n = left(f.yaw), g = fore(f.yaw), ex = f.ax - h[0], ez = f.az - h[2], lat = ex * n[0] + ez * n[1], dn = h[1] - f.ay, [a, b] = bend(ex * g[0] + ez * g[1], Math.hypot(lat, dn)); f.roll = Math.atan2(lat, dn); f.a = [a, b, -f.th - a - b, f.toe]; }
    // 上半身：肩膀跟骨盆轉相反的方向，起步往前傾，停下來往後仰一點；頭是穩的。站著也會呼吸
    const br = Math.sin(t * 1.35), lean = clamp(w.acc * 2.4, -3, 3.2), look = clamp(o.look ?? w.turn * 0.14, -0.8, 0.8);
    Object.assign(w.root, { x: o.x + l[0] * sway, y, z: o.z + l[1] * sway, yaw, list, pitch: (0.6 * k + lean * 0.3) * D });
    Object.assign(w.chest, { yaw: o.yaw - 3.6 * D * k * c1(0.02) + look * 0.35, roll: -1.1 * D * k * c1(0.31), pitch: (2.0 * k + 0.9 * k * c2(0.08) + lean + 0.35 * br) * D });
    Object.assign(w.head, { yaw: o.yaw + look, roll: 0.4 * D * k * c1(0.31), pitch: (0.8 * k - 0.5 * k * c2(0.08) + lean * 0.25) * D });
    const n = 1 - 0.52 * w.load; w.arm[0] = (0.030 * k + 0.25 * k * c1(0.02)) * n + 0.012 * Math.sin(t * 0.9); w.arm[1] = -(0.05 + 0.08 * k + 0.11 * k * (1 - c1(0.07))) * (1 - 0.7 * w.load); w.arm[2] = 0.055 * Math.min(k, 1.2) * n + 0.092 * w.load;                                  // 左手：肩膀擺多少（正的往後）、手肘彎多少、往外開多少（不要擦到大衣）。提著東西（load）就擺得小、開得多
    Object.assign(w.umb, { pitch: 0.8 * k * c2(0.24) - lean * 0.5 + 0.35 * Math.sin(t * 0.83), roll: 1.2 * k * c1(0.46) + 0.40 * Math.sin(t * 0.61 + 1) });          // 傘：慢半拍，還有一點風（度）
  }
  w.flare = () => w.cloth.map((x) => (x + Math.sqrt(x * x + 0.0012)) / 2);
  return w;
}
