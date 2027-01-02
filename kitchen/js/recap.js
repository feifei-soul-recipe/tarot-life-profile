/* 結尾的總結「今晚這一鍋」：一張紙滑到碗旁邊，今晚放進去的，照下鍋的順序，用湯一道一道抹出來。
   抹得多長，就是佔這一鍋的多少，旁邊寫著百分比，全部加起來是 100%；這是配方，不是分數。最後一道是抽屜裡拿出來的那一樣。
   紙是 3D 的，跟碗在同一盞燈下面。紙面上的字、湯、乾和濕，每一格重新畫成兩張貼圖：一張顏色，一張凹凸和光澤，
   所以剛抹上去的湯會反光，放一會兒才慢慢乾。最後一頁的圖卡，拍的也是這張紙和那碗湯（photo）。 */
import { Node, quat, v3, m4, clamp, mix, smooth, lin, ease } from './world.js';
import { CARDS } from './cards.js';
import { cardNote } from './sound.js';
import { T } from './story.js';

const PW = 1400, PH = 1090, M = 0.190 / PW, FAR = 720, X0 = 98;                                      // 紙面用「點」來量：一點是 M 公尺；FAR：最長的一道；X0：每一道從哪裡開始
const HAND = '"LXGW WenKai TC","Kaiti TC","BiauKai","Noto Serif TC",serif';

/* ---------- 各佔多少（百分比）----------
   寫成整數以後，加起來還是剛好 100；桌上拿的放得一樣多，數字就一樣，分不平的那一點算給最後一樣；只放一點點的，至少寫 1% */
const TIE = 1e-6;                                                                                     // 真的一樣多（同樣幾塊、都倒滿）
export const share = (ks) => {
  const sum = (a) => a.reduce((x, y) => x + y, 0), all = sum(ks) || 1, v = ks.map((k) => Math.max(k, all * 0.0105)), raw = v.map((k) => k / sum(v) * 100), end = ks.length - 1; let best = null, low = Infinity;
  for (let m = 0; m < 1 << end; m++) {                                                                // 桌上的每一樣，試試看往下寫還是往上寫；最後一樣拿剩下的
    const p = raw.slice(0, end).map((r, i) => Math.floor(r + TIE) + (m >> i & 1)); p.push(100 - sum(p)); if (p[end] < 1) continue;
    let c = sum(p.map((x, i) => (x - raw[i]) ** 2)); for (let i = 1; i <= end; i++) for (let j = 0; j < i; j++) { const d = ks[i] - ks[j], e = p[i] - p[j]; if (Math.abs(d) < TIE ? e : d * e < 0) c += i === end ? 4 : 8; }
    if (c < low) { low = c; best = p; }
  }
  return best;
};

/* ---------- 紙有多高（公尺，量過底下的桌布）----------
   直的：後半張鋪在桌布上，過了布邊，前半張慢慢貼到木頭。橫的：整張在桌布上，架在兩道比較高的皺褶中間。角落微微翹起來 */
const SMALL = 0.88;
export const bend = (up) => (x, y) => {
  const r = (a, b, n) => Math.max(0, 1 - Math.hypot(x - a, y - b) / n) ** 2, z = (PH / 2 - y) * M, lie = up ? mix(0.0011, 0.0043, smooth(-0.046, 0.022, z)) : mix(mix(0.0048, 0.0070, smooth(0, 280, x)) - 0.0007 * Math.sin(Math.PI * clamp((x - 360) / 800)) + 0.0006 * smooth(1100, PW, x), 0.0044 + 0.0026 * Math.exp(-(((x - 300) / 150) ** 2)), smooth(0.55, 1, y / PH)) / SMALL;
  return lie + 0.00022 * Math.sin(x * 0.0047 + 1) * Math.sin(y * 0.0056 + 0.4) + 0.0028 * r(PW, PH, 470) + 0.0022 * r(0, 0, 300) + 0.0010 * r(PW, 0, 260);
};

/* ---------- 紙面：只重畫有在變的地方 ---------- */
const FS = `
in vec2 vU;layout(location=0) out vec4 oA;layout(location=1) out vec4 oN;
uniform sampler2D tS,tB,tI;uniform vec4 uR[4],uK[4],uE[4],uC[4];uniform vec4 uLab[4];
float sq(float x){return x*x;}
vec3 hash(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
/* 一道湯，在紙上的 p 這一點。r：起點、長度、亂數；e：油亮多少、粗細（只有一點點的時候，是小小的一滴）。
   回傳 x 湯多厚，y 湯面多高，z 離邊緣多遠（裡面是正的），w 湯勺走到多遠的時候會抹到這裡 */
vec4 soup(vec2 p,vec4 r,vec4 e){
 vec2 q=p-r.xy;float s=q.x,L=r.z,sd=r.w;q.y+=2.6*sin(s*.0075+sd*6.)+(sd-.5)*.024*(s-L*.5);
 vec3 a=texture(tB,(p+sd*vec2(377.,211.))/512.).rgb;float fl=texture(tB,(p*.42+sd*591.)/512.).g,br=texture(tB,vec2(s*.9+sd*100.,q.y*1.15+sd*433.)/512.).b;
 float run=clamp(s/${FAR}.,0.,1.2),load=1.05-.74*pow(run,1.35),dry=clamp(1.-load,0.,1.),end=1.05-.74*pow(L/${FAR}.,1.35);          // 抹得越遠，湯越少，越看得到一絲一絲的
 float hw=e.w*(42.*(1.-.10*smoothstep(.3,1.,run))+6.*(fl-.5)),c=hw*.92,y=abs(q.y),d=hw-y;if(s<c)d=min(d,hw-length(vec2((c-s)*1.02,q.y)));
 float ec=hw*mix(.30,.95,clamp(end,0.,1.)),tip=L+(br-.5)*120.*dry;if(s>tip-ec)d=min(d,hw-length(vec2((s-tip+ec)*hw/ec,q.y)));
 d+=((a.r-.5)*(5.+7.*dry)+(a.g-.5)*5.)*e.w;float in_=smoothstep(-1.3,1.3,d),cov=in_*smoothstep(.0,.17,load-dry*((1.-br)*1.05+(.5-a.r)*1.25)+.02);
 float pool=exp(-max(d,0.)/4.5),pud=exp(-dot(vec2(s-c*1.15,q.y*.8),vec2(s-c*1.15,q.y*.8))/(hw*hw*1.25)),lift=end*exp(-sq((s-tip+ec*.9)/(hw*.75)))*(1.-sq(q.y/hw)*.5);
 float th=cov*((.50+.55*load)*(.76+.52*fl)*(1.+.34*(br-.5))+pool*(.16+.34*load)+.34*pud+.24*lift);
 float hl=cov*((1.-exp(-max(d,0.)/8.))*(.42+.5*load)+.32*pud+.22*lift+.22*(br-.5)*(.35+dry)+.16*(fl-.5));
 // 湯面上的小油花
 vec2 g=vec2(s,q.y)/27.+sd*17.,id=floor(g);vec3 h=hash(id);float R=(.10+.24*h.z*h.z)*27.,dist=length((g-id-.5-(h.xy-.5)*.42)*27.),has=step(h.x*.6+h.y*.4,e.y*(.55+.6*load))*step(7.,d)*cov;
 float m=has*(1.-smoothstep(R-1.4,R+.6,dist)),ring=has*exp(-sq((dist-R)/1.3));th*=1.-.30*m;th+=.20*ring*(.4+load);hl+=m*.30*(1.-sq(min(dist/R,1.)));
 float u=(s-c)-hw*sqrt(max(0.,1.-sq(min(y/hw,1.))))+(br-.5)*18.,w=u>0.?u:(length(vec2(s-c,q.y))/hw-1.)*26.;
 return vec4(th,hl,d,w);}
float on(float w,vec4 k){return smoothstep(0.,8.,k.x-w);}
float lift(vec4 a,vec4 k){return a.y*on(a.w,k)*(1.+.9*k.w*exp(-max(k.x-a.w,0.)/20.));}
void main(){
 vec2 p=vU*vec2(${PW}.,${PH}.);float g=texture(tB,p/512.).r,gx=texture(tB,(p+vec2(1.,0.))/512.).r,gy=texture(tB,(p+vec2(0.,1.))/512.).r;
 vec3 c=texture(tS,vU).rgb;vec2 sl=vec2(gx-g,gy-g)*.62;float rough=.90,ink=texture(tI,vU).r,see=1.;
 for(int i=0;i<4;i++){vec4 r=uR[i];if(r.z<=0.||abs(p.y-r.y)>110.)continue;vec4 k=uK[i],e=uE[i];
  vec4 a=soup(p,r,e);float v=on(a.w,k),age=max(0.,k.y-e.x*clamp(a.w/max(r.z,1.),0.,1.)),th=a.x*v*(1.+.55*k.w*exp(-max(k.x-a.w,0.)/20.)),cov=smoothstep(.02,.16,th);
  float T=(3.4+9.*min(a.x,1.4)+5.*(texture(tB,p*1.7/512.).g-.5))*e.z,wet=cov*(1.-smoothstep(T*.86,T,age)),shine=smoothstep(.30,.95,wet);       // 薄的地方先乾，一塊一塊地乾
  // 邊緣的紙會慢慢吸進去一圈；有油的湯，那一圈不會退
  float o=max(-a.z,0.)+6.*(g-.5),halo=smoothstep(0.,60.,k.x-a.w)*exp(-sq(o/(4.+6.5*sqrt(age))))*(1.-cov);
  c*=1.-halo*(.10+.05*e.y)*mix(1.,.45+.5*e.y,smoothstep(9.,30.,age));
  c*=exp(-uC[i].rgb*th*(1.+.9*(texture(tB,p*.83/512.).g-.5)+.7*(g-.5))*mix(1.24,1.,wet))*mix(1.,.90,wet);rough=mix(rough-.16*halo,.17+.10*(1.-min(a.x,1.)),shine);
  vec4 ax=soup(p+vec2(1.,0.),r,e),ay=soup(p+vec2(0.,1.),r,e);float h0=lift(a,k);sl=sl*(1.-.80*wet)+vec2(lift(ax,k)-h0,lift(ay,k)-h0)*mix(.9,5.2,wet);
  float x=(p.x-uLab[i].x)/max(uLab[i].y,1.),n=uLab[i].z;if(x>-.05)see=smoothstep(0.,1.,(k.z*(n+2.6)-clamp(floor(x*n),0.,n))/1.6);}
 c*=mix(vec3(1.),vec3(.0035,.0021,.0016),min(1.,ink*1.55)*see*(.95+.5*(g-.5)));
 vec2 m=-sl;m/=max(1.,length(m)/.92);oA=vec4(c*.52,1.);oN=vec4(m*.5+.5,rough,1.);}`;
const VS = 'out vec2 vU;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vU=p*.5+.5;gl_Position=vec4(p,0.,1.);}';

/* 湯在紙上的顏色：照那樣食材把湯染成的顏色，越厚越深。很淡的湯（豆腐、白米）在白紙上會看不見，讓它至少深到像弄濕的樣子 */
const PAPER = lin('#f0e7d5'), stain = (id) => { const k = lin(CARDS[id].broth).map((v, i) => -Math.log(Math.min(0.995, v / PAPER[i]))), l = 0.3 * k[0] + 0.6 * k[1] + 0.1 * k[2], add = Math.max(0, 0.34 - l); return k.map((v, i) => v + add * [0.72, 1, 1.5][i]); };

export function createRecap(W, ui, snd, { reduced = false, wait } = {}) {
  const { G, st, nodes, to } = W, { gl } = G; let kit = null, pics = null, made = null, off = null, rush = 0, night = 0;    // rush：點了幾下畫面（趕著走的人）
  const tall = () => G.canvas.clientWidth < G.canvas.clientHeight * 1.05;
  const pic = async (f) => { for (const s of [1, 3, 0]) try { return await G.loadImage(`./assets/t/${f}`); } catch (e) { if (!s) throw e; await new Promise((r) => setTimeout(r, s * 1000)); } };
  const load = () => (pics ??= Promise.all([pic('sheet_a.webp'), pic('soupmap.jpg')]).catch((e) => { pics = null; throw e; }));

  /* ---------- 紙的形狀：照圖上透明的邊剪下來，再讓它不那麼平 ---------- */
  function outline(img) {
    const c = document.createElement('canvas'); c.width = PW; c.height = PH; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, PW, PH); const d = x.getImageData(0, 0, PW, PH).data; c.width = c.height = 0; const A = (a, b) => d[(b * PW + a) * 4 + 3];
    const edge = (f) => { let was = 0; for (let i = 0; i < 90; i++) { const v = f(i); if (v >= 128) return i - (v - 128) / Math.max(1, v - was) + 1; was = v; } return 0; }, near = (v, n) => Math.min(n - 1, Math.max(0, Math.round(v)));
    const L = (y) => edge((i) => A(i, near(y, PH))), R = (y) => PW - edge((i) => A(PW - 1 - i, near(y, PH))), U = (x) => edge((i) => A(near(x, PW), i)), D = (x) => PH - edge((i) => A(near(x, PW), PH - 1 - i)), o = [], s = 2.5;
    for (let x = L(20); x < R(20); x += s) o.push([x, U(x) + 1]); for (let y = U(PW - 20); y < D(PW - 20); y += s) o.push([R(y) - 1, y]); for (let x = R(PH - 20); x > L(PH - 20); x -= s) o.push([x, D(x) - 1]); for (let y = D(20); y > U(20); y -= s) o.push([L(y) + 1, y]); return o;
  }
  function sheet(edge, h) {
    const P = [], N = [], U = [], I = [], add = (x, y, dip = 0) => { const e = 5, n = v3.norm([(h(x - e, y) - h(x + e, y)) / (2 * e * M), 1, (h(x, y - e) - h(x, y + e)) / (2 * e * M)]); P.push((x - PW / 2) * M, h(x, y) - dip, (y - PH / 2) * M); N.push(...n); U.push(x / PW, y / PH); return P.length / 3 - 1; };
    const a = 40, nx = 44, ny = 34, g = []; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) g.push(add(mix(a, PW - a, i / nx), mix(a, PH - a, j / ny))); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = j * (nx + 1) + i, q = k + nx + 1; I.push(g[k], g[q], g[k + 1], g[k + 1], g[q], g[q + 1]); }
    const b = a + 5, o = edge.map(([x, y]) => [add(x, y), add(clamp(x, b, PW - b), clamp(y, b, PH - b), 0.00003)]); o.forEach(([p, q], i) => { const [p1, q1] = o[(i + 1) % o.length]; I.push(p, q, p1, p1, q, q1); });
    const n = P.length / 3, C = new Uint8Array(n * 4).fill(128); for (let i = 3; i < n * 4; i += 4) C[i] = 255;
    return { mesh: G.mesh({ P: new Float32Array(P), N: new Float32Array(N), U: new Float32Array(U), C, S: new Uint8Array(n), I: new Uint16Array(I) }), base: I.length };
  }

  /* ---------- 紙上寫什麼、抹多長 ---------- */
  const name = (r, rows) => (r.last && rows.some((q) => q !== r && q.id === r.id) ? T.recap.again(CARDS[r.id].food) : CARDS[r.id].mark);
  function write(rows) {
    const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = PW; c.height = PH; x.fillStyle = '#000'; x.fillRect(0, 0, PW, PH); x.fillStyle = x.strokeStyle = '#fff'; x.textBaseline = 'middle';
    const put = (t, a, b, n) => { x.lineWidth = n * 0.060; x.lineJoin = 'round'; x.fillText(t, a, b); x.strokeText(t, a, b); }, font = (n) => { x.font = `400 ${n}px ${HAND}`; }, N = 86, NUM = 76;
    font(84); put(T.recap.title, X0 - 4, 146, 84); share(rows.map((r) => r.k)).forEach((v, i) => { rows[i].pct = v; }); font(NUM); rows.forEach((r) => { r.num = T.recap.part(r.pct); r.nw = x.measureText(r.num).width; }); font(N); rows.forEach((r) => { r.text = name(r, rows); r.w = x.measureText(r.text).width; r.all = r.w + 30 + r.nw; });
    // 長短照百分比，最多的那一道最長。旁邊還要寫得下字；寫不下，每一道照比例一起縮短
    const n = rows.length - 1, most = Math.max(...rows.map((r) => r.pct)), far = Math.min(FAR, ...rows.map((r) => (PW - 70 - X0 - 34 - r.all) * most / r.pct)), step = n > 2 ? 154 : 172, top = n > 2 ? 318 : n > 1 ? 370 : 440;
    rows.forEach((r, i) => { r.y = top + step * i + (i === n ? 104 : 0); r.L = Math.max(30, far * r.pct / most); r.seed = ((r.id * 37 + i * 53) % 97) / 97; r.x = X0 + r.L + 34; put(r.text, r.x, r.y + 3, N); r.sec = mix(0.38, 0.62, r.L / FAR); r.p = -30; r.age = r.lab = r.bead = 0; }); font(NUM); rows.forEach((r) => put(r.num, r.x + r.w + 30, r.y + 5, NUM)); return c;
  }

  /* ---------- 準備：圖、形狀、字、畫紙面的程式 ---------- */
  function drop() { night++; made = null; off?.(); if (!kit) return; const i = W.extras.indexOf(kit.node); if (i >= 0) W.extras.splice(i, 1); W.hooks.delete(kit.tick); kit.free(); delete W.T.recap; kit = null; }
  async function ready(rows, up = tall()) {
    drop(); const mine = night, [img, map] = await load(); if (document.fonts?.load) await document.fonts.load(`86px ${HAND}`, T.recap.title + '0123456789%' + rows.map((r) => CARDS[r.id].mark + T.recap.again(CARDS[r.id].food)).join('')).catch(() => {});
    if (mine !== night) return new Promise(() => {});                                                               // 準備到一半按了「從頭開始」：前一晚就停在這裡，紙不會跑到新的一晚去
    const ink = write(rows), { mesh, base } = sheet(outline(img), bend(up)), low = W.info.Q === 0, w = low ? 1050 : PW, h = Math.round(w * PH / PW), prg = G.program(VS, FS), src = [G.texImage(img, { srgb: true, wrap: false }), G.texImage(map), G.texImage(ink, { wrap: false })], fb = gl.createFramebuffer(), lv = 1 + Math.floor(Math.log2(w)), an = gl.getExtension('EXT_texture_filter_anisotropic');
    const out = [gl.SRGB8_ALPHA8, gl.RGBA8].map((f) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, lv, f, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 6); return t; });
    ink.width = ink.height = 0; gl.bindFramebuffer(gl.FRAMEBUFFER, fb); out.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0)); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('紙面畫不出來');
    const four = (f) => new Float32Array([0, 1, 2, 3].flatMap((i) => (rows[i] ? f(rows[i]) : [0, 0, 0, 0]))), R = four((r) => [X0, r.y, r.L, r.seed]), C = four((r) => [...stain(r.id), 0]), OIL = { 14: 0.62, 3: 0.10, 19: 0.34, 6: 0.30, 7: 0.42, 18: 0.20 }, lab = four((r) => [r.x, r.w, [...r.text].length, 0]);
    const paint = (list, wide) => {                                                                                 // wide：這張紙在畫面上有多寬（拍圖卡的時候先說好；平常自己量）
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, w, h); for (const c of [gl.DEPTH_TEST, gl.BLEND, gl.CULL_FACE]) gl.disable(c);
      prg.use().set({ tS: src[0], tB: src[1], tI: src[2], uR: R, uC: C, uE: four((r) => [r.sec, OIL[r.id] ?? 0.14, r.last ? 4 : 1, clamp(r.L / 90)]), uLab: lab, uK: four((r) => [r.p, r.age, r.lab, r.bead]) });
      if (list) { gl.enable(gl.SCISSOR_TEST); for (const r of list) { gl.scissor(0, Math.max(0, Math.floor((r.y - 112) / PH * h)), w, Math.ceil(224 / PH * h)); G.quad(); } gl.disable(gl.SCISSOR_TEST); } else G.quad();
      for (const t of out) { gl.bindTexture(gl.TEXTURE_2D, t); gl.generateMipmap(gl.TEXTURE_2D); }
      // 縮小的時候，字不要跟著糊掉：顏色那一張少縮半級（凹凸那一張照常，反光才不會閃）
      const q = node.world(), a = W.project(m4.pt(q, [-PW / 2 * M, 0, 0])), b = W.project(m4.pt(q, [PW / 2 * M, 0, 0])), px = wide || Math.hypot(a[0] - b[0], a[1] - b[1]) * W.info.W / G.canvas.clientWidth; gl.bindTexture(gl.TEXTURE_2D, out[0]); gl.texParameterf(gl.TEXTURE_2D, gl.TEXTURE_MAX_LOD, Math.max(0, Math.log2(w / Math.max(1, px)) - 0.6));
    };
    const node = new Node({ on: false, parts: [{ g: { kind: 'std', base, metal: 0, glow: 0 }, tex: 'recap', mesh }] }), sig = (r) => `${r.p} ${r.lab} ${r.bead}`; W.T.recap = { a: out[0], n: out[1] }; let whole = true, beat = 0, turn = 0;
    const tick = (dt) => {
      for (const r of rows) if (r.p > -30) r.age += dt; let list = rows.filter((r) => r.sig !== (r.sig = sig(r))); if (whole) { whole = false; paint(); return; }
      if (!list.length) { if ((beat += dt) < 0.05) return; beat = 0; const wet = rows.filter((r) => r.p > -30 && r.age < (r.last ? 80 : 20)); if (!wet.length) return; list = [wet[turn++ % wet.length]]; } paint(list);
    };
    return (kit = { rows, node, up, tick, paint, free() { mesh.free(); [...src, ...out].forEach((t) => gl.deleteTexture(t)); gl.deleteFramebuffer(fb); gl.deleteProgram(prg.p); } });
  }
  const prepare = (rows) => { made = ready(rows).then((k) => { k.paint(); return k; }).catch((e) => { console.warn(e); return null; }); };      // 趁畫面還是黑的時候先做好，輪到它出場才不會頓一下

  /* ---------- 時間 ----------
     大家看到這裡，今晚已經結束了，不讓人等：前三道一個接一個，字跟著湯出來，兩句話跟著畫面一起說。
     點一下畫面（或按空白鍵），剩下的一次抹完；再點一下，就到最後一頁 */
  const run = (sec, f) => new Promise((ok) => { let t = 0; const h = (dt) => { t = Math.min(sec, t + dt * (rush ? 6 : 1)); f?.(t / sec); if (t >= sec) { W.hooks.delete(h); ok(); } }; W.hooks.add(h); });
  let talk = null; const tell = async (t, sec, o) => { talk = { at: Date.now(), last: !sec }; const said = ui.say(t, o); await (sec && ui.auto ? Promise.race([said, run(sec)]) : said); talk = null; };
  function listen() {
    const root = document.getElementById('ui'), ctl = (e) => e.target.closest?.('button,a,select,textarea,input,label,.panel,.menu,#title,#over'); let at = null;
    // 字幕設成「點一下才往下」的人，點掉一句就只是下一句；最後一句才剛出來，先讓它說完（這兩種都交給字幕自己處理）
    const hurry = () => { if (talk && (!ui.auto || (talk.last && Date.now() - talk.at < 700))) return; rush++; if (talk) ui.clear(); };
    const on = [[root, 'pointerdown', (e) => { at = ctl(e) ? null : [e.clientX, e.clientY]; }], [window, 'pointerup', (e) => { if (at && Math.hypot(e.clientX - at[0], e.clientY - at[1]) < 14) hurry(); at = null; }], [window, 'keydown', (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat && !ctl(e)) hurry(); }]];
    for (const [o, k, f] of on) o.addEventListener(k, f, true); off = () => { for (const [o, k, f] of on) o.removeEventListener(k, f, true); off = null; };                       // true：比字幕先知道
  }

  /* ---------- 抹一道：湯先走，字跟在後面 ---------- */
  async function stroke(r, sec, e = ease.out) {
    r.sec = sec; r.p = -29.9; r.bead = 1; snd.note(r.note, r.last ? 0.36 : 0.30, 0, r.last ? 5 : 2.6); snd.brush?.(rush ? 0.12 : sec, r.last ? 0.8 : 1, clamp(r.L / FAR));
    run(sec, (x) => { r.p = mix(-29.9, r.L + 90, e(x)); }).then(() => run(0.9, (x) => { r.bead = 1 - ease.out(x); })); await run(sec * 0.6); run(r.last ? 0.5 : 0.36, (x) => { r.lab = x; }); if (r.last) await run(0.2);
  }

  /* ---------- 紙放哪裡、鏡頭看哪裡 ----------
     碗和右邊的木盒中間只有 18 公分。直的畫面，紙放在碗前面；橫的畫面，紙縮小一點放在中間。都從你面前推過去，一路不會碰到碗和木盒 */
  const seat = () => (kit.up ? { pos: [0.020, 0, -0.213], s: 1 } : { pos: [-0.146, 0, -0.080], s: SMALL }), FROM = [0.04, 0.0015, -0.30];
  const shot = () => (kit.up ? { at: [0.020, 0.006, -0.213], dir: [-0.04, 1.50, -1], w: 0.2035, h: 0.20, fov: 34, full: 1, lift: -0.09, focus: [0.020, 0.006, -0.215], ap: 0.62 } : { at: [-0.110, 0.012, -0.078], dir: [-0.04, 1.34, -1], w: 0.340, h: 0.200, fov: 34, full: 1, lift: innerHeight < 480 ? 0.33 : 0.27, focus: [-0.146, 0.008, -0.082], ap: 0.62 });
  const near = (r) => { const a = shot(), x0 = 40, x1 = Math.max(...kit.rows.map((q) => q.x + q.all)) + 60, k = clamp((x1 - x0) / PW, kit.up ? 0.78 : 0.74, 1); return { ...a, at: k0(x0 + PW * k / 2, mix(PH / 2, r.y - 40, (1 - k) * 3)), focus: k0(X0 + r.L * 0.6, r.y), w: a.w * k, h: a.h * k, ap: 0.9, lift: a.lift }; };
  const k0 = (x, y) => m4.pt(kit.node.world(), [(x - PW / 2) * M, 0.006, (y - PH / 2) * M]).slice(0, 3);

  /* ---------- 最後兩句：只說今晚做了什麼 ---------- */
  function words(rows) {
    const R = T.recap, last = rows[rows.length - 1], on = rows.slice(0, -1), food = (r) => CARDS[r.id].food, pct = share(rows.map((r) => r.k)), pm = Math.max(...pct), km = Math.max(...rows.map((r) => r.k)), top = rows.filter((r, i) => pct[i] === pm || r.k > km - TIE), same = on.some((r) => r.id === last.id);
    return [on.length < 2 ? R.only(food(on[0])) : top.length === rows.length ? R.all : on.length === top.length && !top.includes(last) ? R.even(R.num[on.length]) : R.most(top.map((r) => (r === last ? R.final : food(r))).join(R.and)), (same ? R.lateSame : R.late)(food(last))];
  }

  /* ---------- 整段 ---------- */
  async function play(rows) {
    if (!made || (kit && kit.up !== tall())) prepare(rows); const k = await Promise.race([made, wait(0.8).then(() => null)]); if (!k) return drop(); rows = k.rows;                    // 準備好以後手機轉了方向，就重做一張；圖載不到、或是還沒到，就不放這一段，直接到最後一頁
    const used = new Set(); for (const r of rows) { r.note = cardNote(r.id) - 12; while (used.has(r.note)) r.note += 12; used.add(r.note); }   // 每一道一個音，跟它下鍋時同一個；剛好同音，後面的高八度
    const { node } = k, { pos: home, s } = seat(), turn = (a) => quat.euler(0, 180 + a, 0), last = rows[rows.length - 1], [most, late] = words(rows), sec = (t) => (reduced ? 0.01 : t), away = (t) => t * t; Object.assign(node, { on: true, s, pos: v3.add(home, FROM), q: turn(-8) }); W.extras.push(node); W.hooks.add(k.tick);
    const live = document.getElementById('live'); if (live) live.textContent = `${T.recap.title}：${rows.map((r) => `${r.text} ${r.num}`).join('、')}`;
    // 紙推過來。放好以後，點畫面才算數：前面那句「趁熱。」點太快，不會把這一段也點掉
    rush = 0; W.shoot(shot(), sec(1.4)); await wait(reduced ? 0.1 : 0.15); snd.slide(0.9); wait(0.2).then(() => snd.paper(0.5)); to(node, 'q', turn(1.4), sec(1.1), ease.out); await to(node, 'pos', home, sec(1.0), ease.out); listen();
    for (const r of rows) if (r !== last) { stroke(r, r.sec); await run(0.56); }
    // 說第一句。說著說著旁邊暗下來，開始抹最後一道；字出來的時候，說第二句
    if (!rush) await tell(most, 0.35 + most.length * 0.075, { stay: 1 });
    snd.set('tone', 0, 0.5); to(st, 'vig', 0.72, 0.9); if (!reduced) W.shoot(near(last), 3.4); await stroke(last, mix(0.9, 1.4, last.L / FAR), ease.io);
    if (rush < 2) { snd.chord(rows.map((r) => r.note), 0.20, 0.12, 6); await tell(late, 0, { min: rush ? 1.8 : 2.5, quick: rush && ui.auto }); }
    // 收起來，鏡頭回到那碗湯。紙離開畫面中間，最後一頁就可以上來了，不用等它走完
    off?.(); ui.clear(); W.shoot('bowl', sec(1.6)); to(st, 'vig', 0.55, 1.2); snd.set('tone', 0.35, 3); snd.paper(0.4); to(node, 'q', turn(-7), sec(0.55), away); to(node, 'pos', v3.add(home, [0.03, 0.004, -0.34]), sec(0.55), away).then(() => { if (kit === k) drop(); }); await wait(sec(0.4));
  }
  /* ---------- 圖卡 ----------
     同一盞燈、同一碗湯，整張抹好的紙放在碗前面，從上面拍一張。手機、電腦、直的橫的，拍出來都一樣。紙做不出來（圖載不到），就只拍那碗湯 */
  const CARD = { at: [0.020, 0.010, -0.150], dir: [-0.04, 1.12, -1], w: 0.262, h: 0.20, fov: 28, full: 1, lift: -0.008, focus: [0.020, 0.010, -0.180], ap: 0.45 }, ALONE = { at: [0.02, 0.040, -0.06], dir: [-0.10, 1.12, -1], w: 0.215, h: 0.20, fov: 28, full: 1, lift: 0.06, focus: [0.02, 0.055, -0.10], ap: 0.6 };
  async function photo(rows, w, h) {
    const k = await ready(rows, true).catch((e) => { console.warn(e); return null; }), pct = share(rows.map((r) => r.k)), text = `${T.recap.title}：${rows.map((r, i) => `${name(r, rows)} ${T.recap.part(pct[i])}`).join('、')}`;
    if (k) { for (const r of k.rows) Object.assign(r, { p: r.L + 90, lab: 1, age: r.last ? 1.2 : 2.6 }); Object.assign(k.node, { on: true, ...seat(), q: quat.euler(0, 181.4, 0) }); k.paint(null, w * 0.85); W.extras.push(k.node); }
    try { return { photo: W.photo(w, h, k ? CARD : ALONE, () => { const { lamp, side, vig, exposure } = st; Object.assign(st, { lamp: 1, side: 0, vig: 0.95, exposure: 1.12 }); return () => Object.assign(st, { lamp, side, vig, exposure }); }), text }; } finally { drop(); }
  }
  // 這一段不管出什麼錯，都要走得到最後一頁
  const safe = (rows) => play(rows).catch((e) => { console.warn(e); drop(); ui.clear(); W.shoot('bowl', 1.2); to(st, 'vig', 0.55, 1.2); snd.set('tone', 0.35, 3); });
  return { load, prepare, play: safe, drop, words, photo, get kit() { return kit; } };
}
