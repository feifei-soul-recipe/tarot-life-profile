/* 屋裡第二夜才換掉的東西。廚房是兩夜共用的（world.js、assets/m/static.json），第一夜是從裡面往門口看，
   第二夜換成從門口往裡面看：鍋子、湯勺在最前面，櫃子、罐子、碗、牆都看得到，所以換成做得比較細的一份。第一夜的檔案不動。
   模型和貼圖：make/back.py（後面）、make/pot.py（鍋子、湯勺）、make/book.py（食譜本底下的木箱） */
import { VS, VS_SHADOW, FS_OBJ, FS_NONE } from '../shaders.js';
import { Node } from '../gl.js';
import { POT, m4 } from '../world.js';

/* 皮膚、布這種會透一點光的東西：很斜的面上，影子會漏出一條一條的亮線。算影子的時候，把面轉向燈一點就不會漏 */
const LEAK = 'if(thru<1.&&nl>-.45)sh=shadow(vW,N0,max(n0,0.));if(sss>.001&&uSR.z>=1.)sh=mix(1.,sh,smoothstep(0.,.06,n0));', SOFT = 'if(sss>.001)sh=shadow(vW,normalize(N0+2.*L),max(n0,0.));else if(nl>-.45)sh=shadow(vW,N0,max(n0,0.));';
/* 這裡是把共用的著色程式（shaders.js）換掉一小段。那邊的字一改，這裡就會對不上、又不會出錯，所以對不上的時候講一聲 */
const swapped = (s, a, b) => { if (!s.includes(a)) console.warn('room.js：shaders.js 改過了，這一段對不上', a.slice(0, 48)); return s.replace(a, b); };
/* 東西的邊緣：平滑處理時會取到三角形外面一點點，顏色、明暗、位置被算過頭，偶爾冒出一顆很亮的點（手指、衣服的邊），很細的東西會斷斷續續（燈的拉繩）。
   請顯示卡只在三角形裡面取（centroid） */
const within = (s, io) => swapped(swapped(s, `${io} vec4 vC;${io} float vS;`, `centroid ${io} vec4 vC;centroid ${io} float vS;`), `${io} vec3 vW,vN;`, `centroid ${io} vec3 vW,vN;`);
/* 衣服（make/dress.py）：布貼著布的地方、摺痕裡面、頭和手擋住燈的地方，影子先算好畫在 dress_b.jpg（tB）：紅＝燈照得到幾成、綠＝四周的光剩幾成、藍＝縫線、車線、小皺褶的明暗（乘 1.4）。
   aL 是那張圖上的位置，沒有的東西是 0，畫法不變。袖子在肩膀、手肘的地方，一半跟著上一節、一半跟著下一節（uB、uM 兩個位置取中間，比例放在 aS），手在攪湯的時候接縫才不會裂開。
   貼在一起的影子圖裡都有了，即時算的影子就離布面遠一點再看，邊緣才不會有鋸齒 */
const JOINT = 'float jk=aL.x<.0005?1.:aS;', change = (s, list) => list.reduce((s, [a, b]) => swapped(s, a, b), s);
const DRESS = (s) => change(s, [['uniform mat4 uM,', 'uniform mat4 uB,uM,'], ['vec4 w=uM*vec4(p,1.);vW=w.xyz;vN=mat3(uM)*n;', JOINT + 'vec4 w=mix(uB*vec4(p,1.),uM*vec4(p,1.),jk);vW=w.xyz;vN=mix(mat3(uB)*n,mat3(uM)*n,jk);']]);
const SHADE = (s) => change(s, [['in vec3 aP;', 'in vec3 aP;in float aS;in vec2 aL;'], ['uniform mat4 uM,', 'uniform mat4 uB,uM,'], ['gl_Position=uVP*uM*vec4(p,1.);', JOINT + 'gl_Position=uVP*mix(uB*vec4(p,1.),uM*vec4(p,1.),jk);']]);
const CLOTH = (s) => change(s, [['uniform sampler2D tA,tN;', 'uniform sampler2D tA,tN,tB;'], ['*uGain;vec3 nr=', '*uGain;float cl=step(.0005,vL.x);vec3 bk=mix(vec3(1.),texture(tB,vL).rgb,cl);bk.rg*=bk.rg;alb*=mix(1.,bk.b*1.4,cl);vec3 nr='], ['float ao=C.a,sss=clamp(vS,0.,1.),', 'float ao=C.a*bk.g,sss=mix(clamp(vS,0.,1.),.10,cl),'], ['if(sss>.001)sh=shadow(vW,', 'if(sss>.001)sh=shadow(vW+cl*.009*normalize(N0+2.*L),'], [' vec3 F0=mix(vec3(.04),alb,uMetal);', ' sh=min(sh,bk.r);\n vec3 F0=mix(vec3(.04),alb,uMetal);'], ['gi=irr(N)*ao*uAmb;', 'gi=irr(N)*ao*uAmb*mix(1.,.72,cl);']]);
/* static.json 裡要換掉的是哪幾個面：櫃子、層板和木箱、檯面；四個碗、鍋子裡面、五個罐子；鍋子外面和把手 */
const OLD = { cabinet: [[1404, 1512], [3024, 3888], [4212, 4320]], glaze: [[3976, 5736], [8088, 13496]], enamel: [[0, 5112]] };
const BOX = [[-1.36, -0.92, 0.99], [1.20, 0.60, 1.47]];

/* 只畫留下來的那幾段 */
function without(mesh, gone) {
  const runs = []; let at = 0; for (const [a, b] of [...gone, [mesh.count / 3, 0]]) { if (a > at) runs.push([at * 3, (a - at) * 3]); at = b; }
  return { ...mesh, draw() { for (const [s, n] of runs) mesh.draw(s, n); } };
}
/* 燈罩：從外面看，邊緣會透出一顆一顆的亮點，那是裡面發光的那一層和燈泡。它們輪廓上的三角形幾乎側對鏡頭，遠近算出來誤差很大，會搶到外殼前面。
   它們本來就只有從燈口才看得到，所以只准畫在燈口那一塊範圍裡（bright），鏡頭比燈口高就不畫；背對鏡頭的面也都不畫 */
const RIM = Array.from({ length: 24 }, (_, i) => [0.1705 * Math.cos(i * Math.PI / 12), -0.004, 0.1705 * Math.sin(i * Math.PI / 12)]);
function lampshade(W, gl, mesh, bright) {
  const cull = (a) => { gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); mesh.draw(...a); gl.disable(gl.CULL_FACE); };
  if (!bright) return { ...mesh, draw: (...a) => cull(a) };
  return { ...mesh, draw(...a) {
    const m = W.nodes.lamp.world(), at = m4.mul(W.cam.vp, m), c = m4.pt(m, RIM[0]), e = W.cam.eye; if ((e[0] - c[0]) * m[4] + (e[1] - c[1]) * m[5] + (e[2] - c[2]) * m[6] > 0) return;
    const p = RIM.map((q) => m4.pt(at, q)), [w, h] = W.view || W.size, span = (k, n) => { const v = p.map((q) => (q[k] * 0.5 + 0.5) * n), a = Math.max(0, Math.floor(Math.min(...v)) - 1); return [a, Math.min(n, Math.ceil(Math.max(...v)) + 1) - a]; };
    if (p.some((q) => q[3] < 0.05)) return cull(a); const [x, sx] = span(0, w), [y, sy] = span(1, h); if (sx <= 0 || sy <= 0) return;
    gl.enable(gl.SCISSOR_TEST); gl.scissor(x, y, sx, sy); cull(a); gl.disable(gl.SCISSOR_TEST);
  } };
}
function outside(m, [lo, hi]) {                                                                   // 整個在鏡頭外面
  const out = [0, 0, 0, 0, 0]; for (let i = 0; i < 8; i++) { const x = (i & 1 ? hi : lo)[0], y = (i & 2 ? hi : lo)[1], z = (i & 4 ? hi : lo)[2], [a, b, w] = [0, 1, 3].map((r) => m[r] * x + m[r + 4] * y + m[r + 8] * z + m[r + 12]); if (a < -w) out[0]++; if (a > w) out[1]++; if (b < -w) out[2]++; if (b > w) out[3]++; if (w <= 0) out[4]++; } return out.includes(8);
}

/* 隔著門上的玻璃看不出差別，所以標題出來以後才在背景載入（more），開門前會等它；載好再一次換上去 */
export function createRoom(W) {
  const frag = CLOTH(swapped(FS_OBJ, LEAK, SOFT)), vert = DRESS(VS), make = W.G.program;
  W.G.program = (...a) => { const p = make(...a), set = p.set; p.set = (o) => set.call(p, o.uM ? { ...o, uB: o.uM.under || o.uM } : o.uVP ? { ...o, tB: W.dress } : o); return p; };      // uB：上一節的位置（cook.js 給的），沒有就跟自己一樣
  try { W.prog('obj', within(vert, 'out'), within(frag, 'in')); } catch { W.prog('obj', vert, frag); } W.prog('sh', SHADE(VS_SHADOW), FS_NONE); W.G.program = make;
  const { gl } = W.G, image = async (u) => { for (const s of [1, 3]) try { return await W.G.loadImage(u); } catch { await new Promise((r) => setTimeout(r, s * 1000)); } return W.G.loadImage(u); }, pair = (to) => Promise.all(['a.webp', 'n.jpg'].map((k) => image(`./assets/t/${to}_${k}`))), swap = (name, [a, n]) => {                                                 // 整張貼圖換掉（牆；琺瑯：鍋子、鍋蓋、燈罩；鑄鐵：爐子）
    const old = W.T[name]; W.T[name] = { a: W.G.texImage(a, { srgb: true }), n: W.G.texImage(n) }; gl.deleteTexture(old.a); gl.deleteTexture(old.n);
  };
  for (const p of [...W.nodes.lamp.parts, ...W.nodes.bulb.parts]) if (p.tex === 'enamel' || p.g.glow) p.mesh = lampshade(W, gl, p.mesh, p.g.glow);
  const back = new Node({ parts: [], amb: 0.8 }), pot = new Node({ parts: [], pos: [POT[0], 0, POT[2]] }), chest = new Node({ parts: [], amb: 0.8 }), see = () => { back.on = !outside(W.cam.vp, BOX); };     // 看碟子、翻食譜的時候看不到後面，就不畫
  const bring = async () => {
    const [wall, enam, cast, stat, far, pan, ladle, box] = await Promise.all([...['wall', 'enam', 'cast'].map(pair), ...['static', 'back', 'pot2', 'ladle2', 'chest'].map(W.load)]);
    swap('plaster', wall); swap('enamel', enam); swap('iron', cast); for (const p of stat) if (OLD[p.tex]) p.mesh = without(p.mesh, OLD[p.tex]); W.nodes.ladle.parts = ladle; back.parts = far; pot.parts = pan; chest.parts = box;
  }; let rest = null;
  return { back, pot, chest, more() { return rest ??= bring(); }, enter() { W.extras.push(back, pot, chest); W.after.add(see); } };
}
