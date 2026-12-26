/* 煮湯的人：從頭到尾只看得到背影。
   stir 攪拌（1 在攪、0 停下來），listen 側著頭聽（0–1），nod 點一下頭。只要改這幾個數字，動作會自己慢慢過去。 */
import { Node, quat, v3 } from '../world.js';

const AT = [0.52, 0, -0.50], SHOULDER = [-0.150, 0.360, 0.018], NECK = [0, 0.46, 0], HOLD = [0.53, 0.105, 0.02];   // 站的位置、右肩、後頸、湯勺
const from = v3.norm([-0.075, 0.25, 0]), to = v3.norm([-0.11, 0.19, -0.15]), side = v3.cross(from, to), LADLE = quat.axis(side, Math.asin(v3.len(side)) * 180 / Math.PI);
// 繞著一個點轉
const about = (n, pivot, q) => { n.q = q; n.pos = v3.add(AT, v3.sub(pivot, quat.rot(q, pivot))); };

export async function createCook(W, { reduced = false, onStir = () => {} } = {}) {
  const [body, arm, hand, head] = await Promise.all(['cook', 'cookarm', 'cookhand', 'cookhead'].map(async (n) => new Node({ parts: await W.load(n), pos: [...AT] })));
  let amp = 0, ear = 0, a = 0, t = 0, dip = 0;
  const C = {
    stir: 1, listen: 0, body, arm, hand, head, get amp() { return amp; },
    enter() { W.extras.push(body, arm, hand, head); Object.assign(W.nodes.ladle, { on: true, parent: null, s: 1.16 }); amp = C.stir; ear = C.listen; C.step(0); },
    nod() { dip = 1; },
    step(dt) {
      t += dt; const k = (v) => 1 - Math.exp(-dt * v), was = Math.sin(a); amp += (C.stir - amp) * k(3.2); ear += (C.listen - ear) * k(2.6); dip = Math.max(0, dip - dt * 1.5);
      a += dt * 2.5 * amp; if (dt && Math.sign(Math.sin(a)) !== Math.sign(was)) onStir(amp);
      const w = reduced ? 0 : 1, q = quat.euler(2.1 * Math.sin(a) * amp, 3.4 * Math.cos(a) * amp, 0), S = v3.add(AT, SHOULDER); about(arm, SHOULDER, q);
      W.nodes.ladle.pos = v3.add(S, quat.rot(q, v3.sub(HOLD, S))); W.nodes.ladle.q = quat.mul(q, LADLE);
      about(head, NECK, quat.euler(1.2 * w * Math.sin(t * 0.9) + 7 * Math.sin(dip * Math.PI) - 2.5 * ear, 15 * ear + 0.8 * w * Math.sin(t * 0.53), 8.5 * ear + 0.5 * w * Math.sin(a + 1) * amp));
      W.st.soup.spin = 0.9 * amp;
    },
  };
  return C;
}
