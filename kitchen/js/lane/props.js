/* 細的東西：在 Blender 裡做好，把凹凸、顏色、縫裡的灰都烘進貼圖（做法在 models/）。
   main：有門的這一段，座標就是巷子的座標；gap：兩頭空的巷子，原點在那一節的正中間。
   一個檔案裡有好幾塊，名字跟 move 裡一樣的那一塊會動。glass 是透明的，最後才畫。 */
import { v3, m4, quat, clamp } from '../world.js';

const NEAR = 4;                                                              // 離得比這個遠（公尺），就畫三角形少的那一份，看不出來
const IN = 700, now = () => performance.now();                               // 剛載好的東西，在這麼多毫秒裡一點一點出現，不會突然跳出來

export function createProps(W, { move, seen }) {
  const { use, T, gl } = { ...W, gl: W.G.gl }, sets = { main: [], gap: [] }, at = (x) => m4.trs([x, 0, 0], [0, 0, 0, 1], 1);
  // far：離多遠就不畫了。小的東西不用看到巷子底。put：{名字:[[x,y,z,轉幾度,左右拉幾倍],…]}，同一個東西擺在好幾個地方
  const add = async (where, name, far = 16, put = {}) => {
    const parts = await W.load(name).catch(() => null), t = now(); if (!parts) return false;
    for (const q of parts) { const { lo, sz, name: id } = q.g, hi = v3.add(lo, sz), c = v3.mul(v3.add(lo, hi), 0.5); if (put[id]) for (const [x, y, z, a = 0, w = 1] of put[id]) { const h = v3.len(sz) / 2 * Math.max(1, w), m = m4.trs([x, y, z], quat.euler(0, a, 0), 1); for (let i = 0; i < 3; i++) m[i] *= w; const p = m4.pt(m, c); sets[where].push({ q, far, id, t, m, lo: [p[0] - h, p[1] - h, p[2] - h], hi: [p[0] + h, p[1] + h, p[2] + h], c }); } else sets[where].push({ q, far, id, t, lo, hi, c }); } sets[where].sort((a, b) => (a.q.tex < b.q.tex ? -1 : a.q.tex > b.q.tex ? 1 : 0)); return true;
  };
  // 眼睛離這樣東西的盒子多遠；會動的就拿中心來算
  const apart = (e, o, x, c) => (c ? v3.len(v3.sub(e, c)) - v3.len(o.q.g.sz) / 2 : Math.hypot(Math.max(o.lo[0] + x - e[0], e[0] - o.hi[0] - x, 0), Math.max(o.lo[1] - e[1], e[1] - o.hi[1], 0), Math.max(o.lo[2] - e[2], e[2] - o.hi[2], 0)));
  const each = (where, x, v, glass, f) => {
    for (const o of sets[where]) {
      if ((o.q.g.kind === 'glass') !== glass || o.q.g.tex === 'none' && !glass) continue; const m = !o.m && move[o.id], k = m ? m(x) : o.m ? m4.mul(at(x), o.m) : at(x), c = m4.pt(k, o.c);
      if (Math.abs(c[0] - v.eye[0]) < o.far * (v.self ? 0.7 : 1) && (m || seen(v.vp, o.lo, o.hi, x))) f(o, k, o.q.mesh.far && apart(v.eye, o, x, m && c) > NEAR * (v.self ? 0.5 : 1) ? o.q.mesh.far : [0, o.q.g.base]);
    }
  };
  return {
    add, sets, ready: (id) => sets.main.some((o) => o.id === id && now() - o.t > IN), get: (id) => { for (const k in sets) for (const o of sets[k]) if (o.id === id) return o.q.mesh; return null; },
    draw(where, u, v, x, lane) {
      if (!sets[where].length) return; const p = use('outTex'); p.set({ ...u, tG: lane, uNS: 1, uRg: 1.25 }); let t = null, n = now();
      each(where, x, v, false, ({ q, t: t0 }, m, part) => { const k = T[q.tex]; if (!k) return; if (k !== t) p.set({ tA: k.a, tN: k.n, uBk: q.tex === 'leafs' ? 2 : 1 }); t = k; p.set({ uM: m, uOff: clamp(1 - (n - t0) / IN) }); q.mesh.draw(...part); }); p.set({ uOff: 0 });
    },
    glass(where, u, v, x) { let p = null; each(where, x, v, true, ({ q }, m, part) => { p ??= use('hJar').set(u); p.set({ uM: m }); q.mesh.draw(...part); }); },
  };
}
