/* 屋裡第二夜才換掉的東西。廚房是兩夜共用的（world.js、assets/m/static.json），第一夜是從裡面往門口看，
   第二夜換成從門口往裡面看：鍋子、湯勺在最前面，櫃子、罐子、碗、牆都看得到，所以換成做得比較細的一份。第一夜的檔案不動。
   模型和貼圖：make/back.py（後面）、make/pot.py（鍋子、湯勺）、make/book.py（食譜本底下的木箱） */
import { VS, VS_SHADOW, FS_OBJ, FS_NONE } from '../shaders.js';
import { Node } from '../gl.js';
import { POT } from '../world.js';

/* 皮膚、布這種會透一點光的東西：很斜的面上，影子會漏出一條一條的亮線。算影子的時候，把面轉向燈一點就不會漏 */
const LEAK = 'sh=nl>-.45?shadow(vW,N0,max(dot(N0,L),0.)):1.;', SOFT = 'sh=sss>.001?shadow(vW,normalize(N0+2.*L),max(dot(N0,L),0.)):nl>-.45?shadow(vW,N0,max(dot(N0,L),0.)):1.;';
/* 東西的邊緣：平滑處理時會取到三角形外面一點點，明暗和顏色被算過頭，偶爾冒出一小團綠的、紅的亮點。先限制在合理的範圍 */
const WILD = [['pow(vC.rgb*2.,', 'pow(clamp(vC.rgb,0.,1.)*2.,'], ['float ao=vC.a,sss=vS,', 'float ao=clamp(vC.a,0.,1.),sss=clamp(vS,0.,1.),']];
/* 再請顯示卡只在三角形裡面取顏色（centroid），手指、衣服的邊緣才不會有零星的亮點 */
const within = (s, io) => s.replace(`${io} vec4 vC;${io} float vS;`, `centroid ${io} vec4 vC;centroid ${io} float vS;`);
/* 衣服（make/dress.py）：布貼著布的地方、摺痕裡面、頭和手擋住燈的地方，影子先算好畫在 dress_b.jpg（tB）：紅＝燈照得到幾成、綠＝四周的光剩幾成、藍＝縫線、車線、小皺褶的明暗（乘 1.4）。
   aL 是那張圖上的位置，沒有的東西是 0，畫法不變。袖子在肩膀、手肘的地方，一半跟著上一節、一半跟著下一節（uB、uM 兩個位置取中間，比例放在 aS），手在攪湯的時候接縫才不會裂開。
   貼在一起的影子圖裡都有了，即時算的影子就離布面遠一點再看，邊緣才不會有鋸齒 */
const JOINT = 'float jk=aL.x<.0005?1.:aS;', two = (s, a, b) => { if (!s.includes(a)) throw new Error('著色器對不上 ' + a); return s.replace(a, b); }, change = (s, list) => list.reduce((s, [a, b]) => two(s, a, b), s);
const DRESS = (s) => change(s, [['uniform mat4 uM,', 'uniform mat4 uB,uM,'], ['vec4 w=uM*vec4(p,1.);vW=w.xyz;vN=mat3(uM)*n;', JOINT + 'vec4 w=mix(uB*vec4(p,1.),uM*vec4(p,1.),jk);vW=w.xyz;vN=mix(mat3(uB)*n,mat3(uM)*n,jk);']]);
const SHADE = (s) => change(s, [['in vec3 aP;', 'in vec3 aP;in float aS;in vec2 aL;'], ['uniform mat4 uM,', 'uniform mat4 uB,uM,'], ['gl_Position=uVP*uM*vec4(p,1.);', JOINT + 'gl_Position=uVP*mix(uB*vec4(p,1.),uM*vec4(p,1.),jk);']]);
const CLOTH = (s) => change(s, [['uniform sampler2D tA,tN;', 'uniform sampler2D tA,tN,tB;'], ['*uGain;vec3 nr=', '*uGain;float cl=step(.0005,vL.x);vec3 bk=mix(vec3(1.),texture(tB,vL).rgb,cl);bk.rg*=bk.rg;alb*=mix(1.,bk.b*1.4,cl);vec3 nr='], ['float ao=clamp(vC.a,0.,1.),sss=clamp(vS,0.,1.),', 'float ao=clamp(vC.a,0.,1.)*bk.g,sss=mix(clamp(vS,0.,1.),.10,cl),'], ['sss>.001?shadow(vW,', 'sss>.001?shadow(vW+cl*.009*normalize(N0+2.*L),'], [' vec3 F0=mix(vec3(.04),alb,uMetal);', ' sh=min(sh,bk.r);\n vec3 F0=mix(vec3(.04),alb,uMetal);'], ['gi=irr(N)*ao*uAmb;', 'gi=irr(N)*ao*uAmb*mix(1.,.72,cl);']]);
/* static.json 裡要換掉的是哪幾個面：櫃子、層板和木箱、檯面；四個碗、鍋子裡面、五個罐子；鍋子外面和把手 */
const OLD = { cabinet: [[1404, 1512], [3024, 3888], [4212, 4320]], glaze: [[3976, 5736], [8088, 13496]], enamel: [[0, 5112]] };
const BOX = [[-1.36, -0.92, 0.99], [1.20, 0.60, 1.47]];

/* 只畫留下來的那幾段 */
function without(mesh, gone) {
  const runs = []; let at = 0; for (const [a, b] of [...gone, [mesh.count / 3, 0]]) { if (a > at) runs.push([at * 3, (a - at) * 3]); at = b; }
  return { ...mesh, draw() { for (const [s, n] of runs) mesh.draw(s, n); } };
}
/* 燈罩裡面發光的那一層只比外殼小一點點，從外面看會透出一顆一顆的亮點：背對鏡頭的那一面不畫，中間再墊一層暗的（lining） */
function inward(gl, mesh) { return { ...mesh, draw(...a) { gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); mesh.draw(...a); gl.disable(gl.CULL_FACE); } }; }
function outside(m, [lo, hi]) {                                                                   // 整個在鏡頭外面
  const out = [0, 0, 0, 0, 0]; for (let i = 0; i < 8; i++) { const x = (i & 1 ? hi : lo)[0], y = (i & 2 ? hi : lo)[1], z = (i & 4 ? hi : lo)[2], [a, b, w] = [0, 1, 3].map((r) => m[r] * x + m[r + 4] * y + m[r + 8] * z + m[r + 12]); if (a < -w) out[0]++; if (a > w) out[1]++; if (b < -w) out[2]++; if (b > w) out[3]++; if (w <= 0) out[4]++; } return out.includes(8);
}

/* 隔著門上的玻璃看不出差別，所以標題出來以後才在背景載入（more），開門前會等它；載好再一次換上去 */
export function createRoom(W) {
  const frag = CLOTH(WILD.reduce((s, [a, b]) => s.replace(a, b), FS_OBJ.replace(LEAK, SOFT))), vert = DRESS(VS), make = W.G.program;
  W.G.program = (...a) => { const p = make(...a), set = p.set; p.set = (o) => set.call(p, o.uM ? { ...o, uB: o.uM.under || o.uM } : o.uVP ? { ...o, tB: W.dress } : o); return p; };      // uB：上一節的位置（cook.js 給的），沒有就跟自己一樣
  try { W.prog('obj', within(vert, 'out'), within(frag, 'in')); } catch { W.prog('obj', vert, frag); } W.prog('sh', SHADE(VS_SHADOW), FS_NONE); W.G.program = make;
  const { gl } = W.G, image = async (u) => { for (const s of [1, 3]) try { return await W.G.loadImage(u); } catch { await new Promise((r) => setTimeout(r, s * 1000)); } return W.G.loadImage(u); }, pair = (to) => Promise.all(['a.webp', 'n.jpg'].map((k) => image(`./assets/t/${to}_${k}`))), swap = (name, [a, n]) => {                                                 // 整張貼圖換掉（牆；琺瑯：鍋子、鍋蓋、燈罩；鑄鐵：爐子）
    const old = W.T[name]; W.T[name] = { a: W.G.texImage(a, { srgb: true }), n: W.G.texImage(n) }; gl.deleteTexture(old.a); gl.deleteTexture(old.n);
  };
  for (const p of W.nodes.lamp.parts) if (p.g.glow && p.tex === 'glaze') p.mesh = inward(gl, p.mesh);
  const back = new Node({ parts: [], amb: 0.8 }), pot = new Node({ parts: [], pos: [POT[0], 0, POT[2]] }), chest = new Node({ parts: [], amb: 0.8 }), lining = new Node({ parts: W.nodes.lamp.parts.filter((p) => p.tex === 'enamel'), parent: W.nodes.lamp, s: 0.9935, cast: false }), see = () => { back.on = !outside(W.cam.vp, BOX); };     // 看碟子、翻食譜的時候看不到後面，就不畫
  const bring = async () => {
    const [wall, enam, cast, stat, far, pan, ladle, box] = await Promise.all([...['wall', 'enam', 'cast'].map(pair), ...['static', 'back', 'pot2', 'ladle2', 'chest'].map(W.load)]);
    swap('plaster', wall); swap('enamel', enam); swap('iron', cast); for (const p of stat) if (OLD[p.tex]) p.mesh = without(p.mesh, OLD[p.tex]); W.nodes.ladle.parts = ladle; back.parts = far; pot.parts = pan; chest.parts = box;
  }; let rest = null;
  return { back, pot, chest, more() { return rest ??= bring(); }, enter() { W.extras.push(back, pot, chest, lining); W.after.add(see); } };
}
