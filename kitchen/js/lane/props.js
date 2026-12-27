/* 細的東西：在 Blender 裡做好，把凹凸、顏色、縫裡的灰都烘進貼圖（做法在 models/）。
   main：有門的這一段，座標就是巷子的座標；gap：兩頭空的巷子，原點在那一節的正中間。
   一個檔案裡有好幾塊，名字跟 move 裡一樣的那一塊會動。glass 是透明的，最後才畫。 */
import { v3, m4 } from '../world.js';

export function createProps(W, { move, seen }) {
  const { use, T, gl } = { ...W, gl: W.G.gl }, sets = { main: [], gap: [] }, at = (x) => m4.trs([x, 0, 0], [0, 0, 0, 1], 1);
  // far：離多遠就不畫了。小的東西不用看到巷子底
  const add = async (where, name, far = 16) => {
    const parts = await W.load(name).catch(() => null); if (!parts) return false;
    for (const q of parts) { const { lo, sz, name: id } = q.g, hi = v3.add(lo, sz); sets[where].push({ q, far, id, lo, hi, c: v3.mul(v3.add(lo, hi), 0.5) }); } sets[where].sort((a, b) => (a.q.tex < b.q.tex ? -1 : a.q.tex > b.q.tex ? 1 : 0)); return true;
  };
  const each = (where, x, v, glass, f) => { for (const o of sets[where]) { if ((o.q.g.kind === 'glass') !== glass) continue; const m = move[o.id], c = m ? null : o.c; if (c && Math.abs(c[0] + x - v.eye[0]) > o.far * (v.self ? 0.7 : 1)) continue; if (m) { const k = m(x); if (Math.abs(k[12] - v.eye[0]) < o.far) f(o, k); } else if (seen(v.vp, o.lo, o.hi, x)) f(o, at(x)); } };
  return {
    add, sets,
    draw(where, u, v, x, lane) {
      if (!sets[where].length) return; const p = use('outTex'); p.set({ ...u, tG: lane, uBk: 1, uNS: 1, uRg: 1.25 }); let t = null;
      each(where, x, v, false, ({ q }, m) => { const k = T[q.tex]; if (!k) return; if (k !== t) p.set({ tA: k.a, tN: k.n }); t = k; p.set({ uM: m }); q.mesh.draw(0, q.g.base); });
    },
    glass(where, u, v, x) { let p = null; each(where, x, v, true, ({ q }, m) => { p ??= use('hJar').set(u); p.set({ uM: m }); q.mesh.draw(0, q.g.base); }); },
  };
}
