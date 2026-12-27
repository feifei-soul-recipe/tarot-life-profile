/* 配方巷大廳的街景：後門、書店、布告欄、信箱、門牌、水窪、貓，加上對面那排房子（back.js）。
   牆、地、雨、22 號的門都是第二夜的（js/second/outside.js），這裡用 hall 掛進去。
   巷子會繞回來：有門的那一段（十六公尺）左右各重複一次，中間接空的巷子。玩家離哪一段近，那一段就是原點。
   座標：公尺，地面 y=-1.02，我們這一側的牆 z=-1.905，對面 z=-7.9。面向 22 號站著，+x 在左邊。 */
import { Shape } from '../second/outside.js';
import { v3, quat, m4, clamp, mix, smooth } from '../world.js';
import { T } from './story.js';
import { ZW, ZB, GY, TOP, M0, M1, UNIT, face, blob, tube, rod } from './shape.js';
import { paintSigns, CELL } from './signs.js';
import { buildBack, buildBlank, buildWalker, VEND, DISPLAY, DIALC, METER, LOST, NET, PARCEL, STOOL, MIR, PHONE, RICE } from './back.js';

const DX = 4.84, MAIN = M1 - M0;                                           // DX：後門是同一種門，往左搬這麼遠
const BACK = [-0.41 + DX, 0.53 + DX, GY, 1.18], SHOPW = [-5.62, -3.98, -0.30, 1.14], SHOPD = [-6.90, -6.02, GY, 1.14];
export const PUD = [2.05, -4.05, 0.62, 0.66], LAMP = [DX + 0.06, 1.42, -2.28], CORD = [DX - 0.30, 0.62, -2.30], CAT = [-0.40, -0.908, -2.12], PLATE = [0.7425, 0.7575], MAIL = [0.755, 0.40], CRATE = [5.98, GY + 0.40, -2.17], PLANT = [-3.62, GY, -2.16], SAUCER = [-0.18, -0.908, -2.19], JAR = [-4.24, -0.285, -1.58];
const BOARD = [-3.02, -2.22, 0.06, 0.98];
/* 四個地方在牆上的範圍（點得到）和站的位置。其他碰得到的東西在 things.js */
export const RECTS = { back: BACK, second: [-0.41, 0.53, GY, 1.18], board: BOARD, shop: [-7.0, -3.9, GY, 2.1] };
export const MARKS = { back: [4.9, -3.05], second: [0.06, -3.05], board: [-2.62, -3.0], shop: [-4.9, -3.05] };

/* ---------- 著色器 ---------- */
// 遠的東西慢慢變成霧
const FOGGED = 'vec3 fogged(vec3 c){return mix(uMist.rgb,c,exp(-max(0.,length(vW-uEye)-5.5)*uMist.w));}\n';
// 後門的玻璃：沒開燈的廚房，只有外面透進來的一點冷光；拉了燈繩就暖起來
const fsBack = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;${FOGGED}uniform sampler2D tH;uniform mat4 uM;uniform float uLit;
float blob(vec2 p,vec2 c,vec2 r){vec2 d=(p-c)/r;return smoothstep(1.15,.85,length(d));}
vec3 room(vec2 q){float g=exp(-dot((q-vec2(-.22,.78))*vec2(1.,.8),(q-vec2(-.22,.78))*vec2(1.,.8))*2.2);vec3 c=vec3(.012,.022,.036)+vec3(.085,.165,.250)*g;vec3 w=vec3(.10,.050,.020)+vec3(.95,.52,.22)*exp(-dot(q-vec2(.06,.66),q-vec2(.06,.66))*5.)+vec3(.30,.155,.062)*exp(-dot(q-vec2(.06,.2),q-vec2(.06,.2))*1.6);
 float d=max(max(blob(q,vec2(.06,.93),vec2(.20,.11)),blob(q,vec2(.34,.10),vec2(.19,.15))),max(smoothstep(.05,-.02,q.y)*.9,blob(q,vec2(-.20,.14),vec2(.07,.17))*.8));return mix(c,w,uLit)*mix(1.,.16,d);}
void main(){gO=org(vW.x);vec3 W0=LOC(vW),D0=normalize(vW-uEye),V=-D0;vec3 h=texture(tH,vU/.150).rgb;vec2 n=h.xy*2.-1.;float t=.95/max(abs(D0.z),.25);vec2 q=(W0+D0*t).xy-vec2(${DX.toFixed(2)},0.);float a=ign(gl_FragCoord.xy+uFr*2.7)*6.2832;vec3 c=vec3(0.);
 for(int i=0;i<5;i++){float an=a+float(i)*2.4;c+=room(q+vec2(-n.x,n.y)*.16+vec2(cos(an),sin(an))*.05*sqrt((float(i)+.5)/5.))*.2;}c*=mix(.75,1.2,h.b);
 vec3 N=normalize(mat3(uM)*vec3(n*.80,-1.)),L;vec3 st=street(W0,L);if(dot(N,V)<0.)N=-N;float F=.04+.96*pow(1.-max(dot(N,V),0.),5.);c=c*(1.-F)+uSky*F*2.+st*(ggx(N,V,L,.16,.05)*1.2+.012);o=vec4(fogged(c),coc(vW));}`;
// 書店裡面：一盞燈泡，暖的
const fsShop = (C) => C + `
in vec3 vW,vN;in vec2 vU;in vec4 vC;in float vS;out vec4 o;${FOGGED}uniform sampler2D tP;uniform vec3 uSl;uniform float uSk;
void main(){gO=org(vW.x);vec3 N=normalize(vN),V=normalize(uEye-vW),Ng=cross(dFdx(vW),dFdy(vW));if(dot(Ng,V)<0.)Ng=-Ng;if(dot(N,Ng)<0.)N=-N;int m=int(vS*255.+.5);vec4 C=clamp(vC,0.,1.);vec3 alb=pow(C.rgb,vec3(2.2));if(m==9)alb=pow(texture(tP,tu(vU)).rgb,vec3(2.2))*.9;
 if(m==3){vec3 g=texture(tNo,vU*vec2(9.,.55)).rgb;alb*=.6+.8*g.r;}if(m==12){float s=fract(vU.y*5.);alb*=.75+.5*step(.12,s)*step(s,.88);alb=mix(alb,vec3(.55,.38,.16),step(.70,s)*step(s,.76)*step(.4,fract(vU.x*3.7))*.8);}
 vec3 l=uSl-LOC(vW);float d2=dot(l,l);l*=inversesqrt(d2);vec3 k=vec3(1.,.66,.36)*uSk/(d2+.10);vec3 c=alb*(k*(max(dot(N,l),0.)*.85+.15)+vec3(.050,.030,.016)*uSk)*C.a+k*ggx(N,V,l,.42,.04)*.6;if(m==11)c=alb*7.*uSk;o=vec4(fogged(c),coc(vW));}`;
// 櫥窗的玻璃：很乾淨，只看得到一點反光和雨珠
const fsGlass = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;
void main(){gO=org(vW.x);vec3 W0=LOC(vW),V=normalize(uEye-vW),L;vec3 c=vec3(0.);vec2 u=W0.xy*30.,g=floor(u);vec3 h=h3(g);vec2 d=fract(u)-.5-(h.xy-.5)*.5;float R=.05+.15*h.x,l=length(d);vec3 N=vec3(0.,0.,-1.);if(l<R&&h.z<.5){N=normalize(vec3(d/R*.8,-1.));c+=uGs[1]*.10*max(0.,-d.y/R);}
 vec3 st=street(W0,L);float F=.04+.96*pow(1.-max(dot(vec3(0.,0.,-1.),V),0.),5.);c+=mix(uMist.rgb,uSky,.35)*F*1.4+st*ggx(N,V,L,.10,.05);o=vec4(c*exp(-max(0.,length(vW-uEye)-5.5)*uMist.w),0.);}`;
// 天空：雲的底下有一點城市的光。霧的顏色跟它接得起來
const FS_SKY = `
in vec2 vU;out vec4 o;uniform vec3 uF,uX,uY,uZen;uniform sampler2D tNo;uniform vec4 uMist;uniform float uT;
void main(){vec3 d=normalize(uF+uX*(vU.x*2.-1.)+uY*(vU.y*2.-1.));float h=max(d.y,0.);vec2 q=d.xz/(h+.22);float n=texture(tNo,q*.055+uT*.0016).r*.62+texture(tNo,q*.14-uT*.0022).g*.38;o=vec4(mix(uMist.rgb,uMist.rgb*.55+uZen*(.25+1.5*n*n),smoothstep(0.,.45,h)),1.);}`;
const VS_SKY = 'out vec2 vU;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vU=p*.5+.5;gl_Position=vec4(p,.999999,1.);}';
// 透明的傘布：雨珠、一圈白邊，隔著它還看得到後面
const fsCloth = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform float uOnly;
void main(){if(uOnly>.5){o=vec4(0.,0.,0.,coc(vW));return;}gO=org(vW.x);vec3 V=normalize(uEye-vW),N=normalize(vN),L;if(dot(N,V)<0.)N=-N;vec3 st=street(LOC(vW),L);if(uLbC[4].g>.0005){vec3 q=uLb[4].xyz-vW;st+=uLbC[4]*.5/max(dot(q,q),.05);}
 vec2 q=vec2(vU.x*13.,vU.y*24.),c=floor(q);vec3 h=h3(c+floor(vU.x)*3.),k=vec3(0.);vec2 d=fract(q)-.5-(h.xy-.5)*.5;float R=(.10+.24*h.z)*step(h.x,.62),l=length(d),F=.05+.95*pow(1.-max(dot(N,V),0.),4.),a=.05+.30*F,rim=smoothstep(.955,.985,vU.y);
 k=uSky*(.45+2.*F)+st*(.03+.08*pow(max(dot(-V,L),0.),6.));a=mix(a,.55,rim);k+=(st*.20+uSky)*rim;if(l<R){float w=max(0.,dot(normalize(d+1e-4),normalize(vec2(-.5,-.8))));k+=(st*.55+uSky*2.)*pow(w,3.)*smoothstep(R,.2*R,abs(l-R*.7));a+=.10;}
 o=vec4(k,a);}`;
// 瓶子的玻璃：只有邊緣和一點亮光
const fsJar = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;
void main(){gO=org(vW.x);vec3 V=normalize(uEye-vW),N=normalize(vN);if(dot(N,V)<0.)N=-N;float F=.04+.96*pow(1.-max(dot(N,V),0.),3.5);vec3 h=uLb[3].xyz-vW;float d2=dot(h,h);h*=inversesqrt(d2);vec3 k=uLbC[3]/max(d2,.05);o=vec4(k*(ggx(N,V,h,.16,.05)+F*.10)+uSky*F*3.,.05+.42*F);}`;
// 巷口的那片光：像很濃的晨霧，從地面往上慢慢淡掉
const FS_EXIT = `
in vec2 vQ;out vec4 o;uniform vec3 uCol;uniform sampler2D tNo;uniform float uT;
void main(){float y=(vQ.y+1.)*3.6,z=vQ.x*1.16,n=texture(tNo,vec2(vQ.x*.20+uT*.004,y*.045-uT*.006)).r,m=texture(tNo,vec2(vQ.x*.55-uT*.007,y*.11)).g;o=vec4(uCol*exp(-y*.46)*(1.-.55*min(z*z,1.))*(.62+.50*n+.26*m)*smoothstep(1.,.55,vQ.y),0.);}`;
// 轉角的圓鏡：從鏡子的位置把巷子再畫一次，照著鏡面的弧度去看
const fsMir = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;${FOGGED}uniform sampler2D tMv;uniform mat4 uVm;uniform vec3 uMc,uMn,uMx,uMy;uniform float uMk2;
void main(){gO=org(vW.x);vec3 D0=normalize(vW-uEye),N=normalize(uMn+(uMx*vU.x+uMy*vU.y)*.62),R=reflect(D0,N),L;vec4 q=uVm*vec4(uMc+R*6.,1.);vec2 u=q.xy/max(q.w,.05)*.5+.5;float r=length(vU);
 vec3 c=mix(uSky*1.2,textureLod(tMv,clamp(u,.004,.996),0.).rgb,uMk2*step(0.,q.w))*vec3(.80,.86,.88)*(1.-.45*smoothstep(.72,1.,r)),st=street(LOC(vW),L);vec3 n=h3(floor(vU*26.));vec2 d=fract(vU*26.)-.5-(n.xy-.5)*.5;if(length(d)<.10+.14*n.z&&n.x<.35)c=c*.7+st*.05+uSky;c+=st*ggx(N,-D0,L,.10,.06)*.6;o=vec4(fogged(c),coc(vW));}`;

/* ---------- 形狀 ---------- */
/* 一整段房子收成一個模型，再照位置分成幾塊：看不到的不畫；很小的東西（葉子、車輪的鐵條）離遠了也不畫 */
function pack(G, s, size = 4) {
  const { P, I } = s, sets = new Map();
  for (let t = 0; t < I.length; t += 3) {
    const [a, b, c] = [0, 1, 2].map((k) => P.slice(I[t + k] * 3, I[t + k] * 3 + 3)), lo = [0, 1, 2].map((k) => Math.min(a[k], b[k], c[k])), hi = [0, 1, 2].map((k) => Math.max(a[k], b[k], c[k])), far = (lo[2] + hi[2]) / 2 < -4.9 ? 1 : 0, key = (hi[0] - lo[0] > 3.2 ? 'L' : Math.floor((lo[0] + hi[0]) / 2 / size)) + '|' + far; let g = sets.get(key); if (!g) sets.set(key, (g = { lo: [99, 99, 99], hi: [-99, -99, -99], big: [], fine: [] }));
    for (let k = 0; k < 3; k++) { g.lo[k] = Math.min(g.lo[k], lo[k]); g.hi[k] = Math.max(g.hi[k], hi[k]); } (v3.len(v3.cross(v3.sub(b, a), v3.sub(c, a))) < 1.6e-3 ? g.fine : g.big).push(I[t], I[t + 1], I[t + 2]);
  }
  const all = [], list = []; for (const g of sets.values()) { const at = all.length; for (const i of g.big) all.push(i); for (const i of g.fine) all.push(i); list.push({ lo: g.lo, hi: g.hi, at, n: g.big.length, m: g.big.length + g.fine.length }); }
  s.I = all; return { mesh: s.mesh(G), list, count: all.length };
}
// 這塊在不在畫面裡
const seen = (vp, lo, hi, x = 0) => { let o = 31; for (let i = 0; i < 8; i++) { const a = (i & 1 ? hi[0] : lo[0]) + x, b = i & 2 ? hi[1] : lo[1], c = i & 4 ? hi[2] : lo[2], w = vp[3] * a + vp[7] * b + vp[11] * c + vp[15], X = vp[0] * a + vp[4] * b + vp[8] * c + vp[12], Y = vp[1] * a + vp[5] * b + vp[9] * c + vp[13]; o &= (X < -w ? 1 : 0) | (X > w ? 2 : 0) | (Y < -w ? 4 : 0) | (Y > w ? 8 : 0) | (w < 0.05 ? 16 : 0); if (!o) return true; } return false; };

function outside(s, own, { R, blade }) {
  const WOOD = [0.36, 0.29, 0.235], ROSE = [0.42, 0.30, 0.275], CON = [0.60, 0.59, 0.56], IRON = [0.24, 0.23, 0.22], F = 0.03;
  /* 後門：木框、門檻、壁燈 */
  for (const [a, b, l] of [[[-0.425, -0.905, ZW - 0.028], [-0.338, 1.185, -1.868], 1], [[0.458, -0.905, ZW - 0.028], [0.545, 1.185, -1.868], 1], [[-0.445, 1.103, ZW - 0.034], [0.565, 1.200, -1.868], 0], [[-0.41, -0.912, ZW - 0.012], [0.53, -0.884, -1.86], 0]]) s.box([a[0] + DX, a[1], a[2]], [b[0] + DX, b[1], b[2]], WOOD, 3, { long: l });
  s.box([DX - 0.56, GY, -2.26], [DX + 0.68, -0.908, ZW], CON, 2, { long: 0 });
  s.lathe(LAMP, [[0.030, 0.135], [0.036, 0.095], [0.070, 0.082], [0.175, 0.012], [0.182, 0], [0.172, 0.004], [0.062, 0.070], [0.001, 0.074]], [0.20, 0.33, 0.31], 8, 32);
  tube(s, (t) => { const a = t * 1.571; return [LAMP[0], LAMP[1] + 0.13 + Math.sin(a) * 0.13, mix(LAMP[2], ZW, 1 - Math.cos(a))]; }, 0.013, IRON, 8); s.box([LAMP[0] - 0.05, LAMP[1] + 0.21, ZW - 0.02], [LAMP[0] + 0.05, LAMP[1] + 0.31, ZW], IRON, 8);
  // 後門旁邊：一疊空籃子、掃把
  for (let k = 0; k < 3; k++) {
    const q0 = s; s = k === 2 ? own('crate') : s; const y = GY + k * 0.20, x = 5.98 + k * 0.012, c = [[0.62, 0.30, 0.20], [0.24, 0.42, 0.50], [0.62, 0.30, 0.20]][k];
    for (let j = 0; j < 4; j++) { const lo = y + j * 0.046, hi = lo + 0.030; for (const z of [-2.36, -1.998]) s.box([x - 0.27, lo, z], [x + 0.27, hi, z + 0.018], c, 6); for (const q of [-0.27, 0.252]) s.box([x + q, lo, -2.342], [x + q + 0.018, hi, -1.998], c, 6); }
    s.box([x - 0.26, y, -2.35], [x + 0.26, y + 0.012, -1.99], c, 6); for (const q of [-0.255, 0.255]) for (const z of [-2.364, -2.006]) s.box([x + q - 0.015, y, z], [x + q + 0.015, y + 0.19, z + 0.030], c, 6); s = q0;
  }
  /* 布告欄：木框、軟木板、小雨遮 */
  const [bx0, bx1, by0, by1] = BOARD; s.box([bx0, by0, ZW - 0.030], [bx1, by1, ZW], [0.50, 0.39, 0.28], 6); for (const [a, b, l] of [[[bx0 - F, by0 - F, ZW - 0.05], [bx0 + 0.01, by1 + F, ZW], 1], [[bx1 - 0.01, by0 - F, ZW - 0.05], [bx1 + F, by1 + F, ZW], 1], [[bx0 - F, by0 - F, ZW - 0.052], [bx1 + F, by0 + 0.01, ZW], 0], [[bx0 - F, by1 - 0.01, ZW - 0.052], [bx1 + F, by1 + F, ZW], 0], [[bx0 - 0.10, by1 + 0.07, ZW - 0.24], [bx1 + 0.10, by1 + 0.095, ZW], 0]]) s.box(a, b, WOOD, 3, { long: l });
  s.lathe([-2.62, by1 + 0.012, ZW - 0.185], [[0.012, 0.055], [0.020, 0.040], [0.052, 0.004], [0.050, 0], [0.001, 0.030]], IRON, 8, 18);
  /* 信箱 */
  const [mx, my] = MAIL; s.box([mx - 0.115, my - 0.14, ZW - 0.125], [mx + 0.115, my + 0.11, ZW], [0.58, 0.17, 0.135], 8); own('mailid').box([mx - 0.125, my + 0.105, ZW - 0.140], [mx + 0.125, my + 0.128, ZW], [0.50, 0.14, 0.115], 8); s.box([mx - 0.080, my + 0.048, ZW - 0.128], [mx + 0.080, my + 0.064, ZW - 0.120], [0.05, 0.04, 0.04], 8);
  // 露出一角的紙條
  s.quad([mx + 0.045, my + 0.055, ZW - 0.126], [mx - 0.045, my + 0.055, ZW - 0.126], [mx - 0.040, my + 0.018, ZW - 0.158], [mx + 0.050, my + 0.022, ZW - 0.158], v3.norm([0, 0.65, -0.75]), [[0, 0], [1, 0], [1, 1], [0, 1]], [0.93, 0.89, 0.80], 6);
  /* 書店：玫瑰木的門面、櫥窗、門、條紋布篷、燈箱招牌 */
  const [w0, w1, wy0, wy1] = SHOPW, [d0, d1, , dy1] = SHOPD, zf = ZW - 0.055;
  s.box([w0 - 0.10, GY + 0.02, zf], [w1 + 0.10, wy0, ZW + 0.02], ROSE, 3, { long: 0 }); for (let i = 0; i < 3; i++) { const a = mix(w0, w1, i / 3) + 0.05, b = mix(w0, w1, (i + 1) / 3) - 0.05; s.box([a, GY + 0.16, zf - 0.016], [b, wy0 - 0.10, zf], [0.48, 0.345, 0.31], 3, { long: 0 }); }
  for (const x of [d0 - 0.11, d1, w1]) s.box([x, GY, zf - 0.012], [x + (x === d1 ? w0 - d1 : 0.11), wy1 + 0.02, ZW + 0.04], ROSE, 3);
  s.box([d0 - 0.13, wy1, zf - 0.02], [w1 + 0.13, wy1 + 0.13, ZW + 0.04], ROSE, 3, { long: 0 }); s.box([w0, wy0 - 0.02, zf - 0.05], [w1, wy0 + 0.025, ZW + 0.05], [0.48, 0.345, 0.31], 3, { long: 0 });
  s.box([(w0 + w1) / 2 - 0.018, wy0, ZW - 0.02], [(w0 + w1) / 2 + 0.018, wy1, ZW + 0.02], ROSE, 3); s.box([w0, 0.83, ZW - 0.02], [w1, 0.862, ZW + 0.02], ROSE, 3, { long: 0 });
  for (const [a, b, l] of [[[d0, GY + 0.10, -1.90], [d0 + 0.09, dy1, -1.86], 1], [[d1 - 0.09, GY + 0.10, -1.90], [d1, dy1, -1.86], 1], [[d0, GY + 0.10, -1.90], [d1, -0.42, -1.86], 0], [[d0, 1.05, -1.90], [d1, dy1, -1.86], 0]]) s.box(a, b, [0.48, 0.345, 0.31], 3, { long: l });
  tube(s, (t) => [d1 - 0.125, mix(-0.12, 0.22, t), -1.935 - 0.018 * Math.sin(t * 3.14)], 0.010, [0.78, 0.62, 0.36], 8, 10); s.box([d0 - 0.15, GY, -2.22], [d1 + 0.10, GY + 0.10, ZW + 0.02], CON, 2, { long: 0 });
  const A0 = d0 - 0.16, A1 = w1 + 0.16, st = 26, stripe = (u) => (Math.floor(clamp(u, 0, 0.9999) * st) % 2 ? [0.90, 0.84, 0.74] : [0.60, 0.42, 0.39]);
  for (let i = 0; i < st; i++) { const a = mix(A0, A1, i / st), b = mix(A0, A1, (i + 1) / st), c = stripe((i + 0.5) / st); s.quad([a, 1.60, ZW], [b, 1.60, ZW], [b, 1.33, -2.52], [a, 1.33, -2.52], v3.norm([0, 0.9, -0.4]), [[a, 0], [b, 0], [b, 0.7], [a, 0.7]], c, 7, [0.8, 0.8, 1, 1]); s.grid(6, 1, (u, v) => { const p = [mix(b, a, u), mix(1.33, 1.225 - 0.035 * Math.sin(u * 3.14159), v), -2.522]; p.uv = [p[0], v]; return p; }, c, 6); }
  s.box([-6.25, 1.68, ZW - 0.115], [-4.55, 2.06, ZW], IRON, 8);
  // 書店門口的兩盆
  for (const [x, z, k] of [[-3.62, -2.16, 1], [-7.22, -2.18, 1.15]]) { s.lathe([x, GY, z], [[0.001, 0.004], [0.095 * k, 0.004], [0.125 * k, 0.21], [0.138 * k, 0.215], [0.138 * k, 0.25], [0.120 * k, 0.25], [0.112 * k, 0.20], [0.001, 0.20]], [0.50, 0.42, 0.36], 6); const to = x === PLANT[0] ? own('leaves') : s; for (let i = 0; i < 30; i++) { const a = i * 2.4, r = 0.015 + 0.07 * Math.sqrt(i / 30), q = 0.75 + 0.5 * R(); blade(to, [x + Math.cos(a) * r, GY + 0.19, z + Math.sin(a) * r], (0.28 + 0.26 * R()) * k, 0.050, [Math.cos(a) * 0.5, Math.sin(a) * 0.4], [Math.cos(a) * 0.55, Math.sin(a) * 0.45], [0.34 * q, 0.50 * q, 0.28 * q], true, (R() - 0.5)); } }
  /* 貓的小碟子；鐵捲門後面黑黑的一小塊空間 */
  s.lathe(SAUCER, [[0.001, 0.004], [0.030, 0.004], [0.052, 0.016], [0.055, 0.017], [0.050, 0.020], [0.030, 0.010], [0.001, 0.009]], [0.80, 0.82, 0.80], 8, 24);
  { const z1 = ZW + 0.62, K = [0.16, 0.14, 0.12]; s.quad([1.42, GY, z1], [3.70, GY, z1], [3.70, 1.32, z1], [1.42, 1.32, z1], [0, 0, -1], [[0, 0], [1, 0], [1, 1], [0, 1]], K, 6); s.quad([1.42, GY + 0.002, ZW], [3.70, GY + 0.002, ZW], [3.70, GY + 0.002, z1], [1.42, GY + 0.002, z1], [0, 1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]], K, 6); for (const x of [1.42, 3.70]) s.quad([x, GY, ZW], [x, GY, z1], [x, 1.32, z1], [x, 1.32, ZW], [x < 2 ? 1 : -1, 0, 0], [[0, 0], [1, 0], [1, 1], [0, 1]], K, 6); }
  // 二樓幾扇沒睡的窗
  for (const [x, w, c] of [[6.3, 0.8, [0.96, 0.74, 0.46]], [-7.2, 0.9, [0.52, 0.66, 0.80]], [2.5, 0.9, [0.46, 0.58, 0.72]], [-3.0, 0.8, [0.88, 0.66, 0.42]]]) { face(s, x - w / 2, x + w / 2, 2.95, 3.75, ZW - 0.012, 13, { c, uv: CELL.pane }); for (const k of [-0.5, 0, 0.5]) s.box([x + k * w - 0.02, 2.93, ZW - 0.035], [x + k * w + 0.02, 3.77, ZW], [0.30, 0.31, 0.30], 8); s.box([x - w / 2 - 0.03, 2.90, ZW - 0.05], [x + w / 2 + 0.03, 2.95, ZW], CON, 2, { long: 0 }); s.box([x - w / 2 - 0.02, 3.75, ZW - 0.035], [x + w / 2 + 0.02, 3.79, ZW], [0.30, 0.31, 0.30], 8); }
}

function shopRoom(G, R, own) {
  const s = new Shape(), WD = [0.52, 0.36, 0.25], x0 = -7.0, x1 = -3.85, z0 = -1.86, z1 = -0.25, y1 = 1.75;
  s.quad([x0, GY, z0], [x1, GY, z0], [x1, GY, z1], [x0, GY, z1], [0, 1, 0], [[0, 0], [3, 0], [3, 1], [0, 1]], [0.42, 0.30, 0.22], 3); s.quad([x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1], [0, -1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]], [0.60, 0.52, 0.44], 6);
  s.quad([x0, GY, z1], [x1, GY, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, -1], [[0, 0], [1, 0], [1, 1], [0, 1]], [0.50, 0.38, 0.32], 6); for (const [x, n] of [[x0, 1], [x1, -1]]) s.quad([x, GY, z0], [x, GY, z1], [x, y1, z1], [x, y1, z0], [n, 0, 0], [[0, 0], [1, 0], [1, 1], [0, 1]], [0.56, 0.42, 0.35], 6);
  // 書架和書
  const pal = [[0.62, 0.30, 0.27], [0.80, 0.70, 0.54], [0.30, 0.40, 0.42], [0.66, 0.52, 0.28], [0.44, 0.24, 0.24], [0.42, 0.46, 0.36], [0.78, 0.58, 0.52], [0.26, 0.24, 0.30]];
  for (let k = 0; k < 6; k++) { const y = GY + 0.08 + k * 0.43; s.box([x0 + 0.1, y - 0.03, z1 - 0.30], [x1 - 0.1, y, z1], WD, 3, { long: 0 }); if (k === 5) break; for (let x = x0 + 0.15; x < x1 - 0.2;) { const w = 0.030 + 0.035 * R(), h = 0.24 + 0.13 * R(); if (R() < 0.07) { x += 0.16; continue; } const c = pal[Math.floor(R() * pal.length)], z = z1 - 0.27 + 0.03 * R(); s.box([x, y, z], [x + w, y + h, z1 - 0.03], c, 12, { ao: 0.72 + 0.28 * R() }); x += w + 0.003; } }
  for (let x = x0 + 0.1; x < x1; x += 0.735) s.box([x - 0.02, GY, z1 - 0.31], [x + 0.02, y1, z1], WD, 3);
  // 櫥窗平台：布、翻開的手冊、幾本疊著的書、三罐材料
  const Y = -0.285; s.box([-5.66, Y - 0.03, z0], [-3.94, Y, -1.30], WD, 3, { long: 0 });
  const bk = [-4.86, Y + 0.035, -1.60], tilt = 0.95, up = [0, Math.sin(tilt), Math.cos(tilt)], nn = [0, Math.cos(tilt), -Math.sin(tilt)], H = 0.46, Wd = 0.34; s.box([bk[0] - 0.30, Y, -1.66], [bk[0] + 0.30, Y + 0.03, -1.34], [0.40, 0.25, 0.20], 3, { long: 0 });
  for (const q of [1, -1]) s.grid(8, 1, (u, v) => { const a = u * Wd, lift = 0.028 * Math.sin(Math.min(1, u * 1.15) * 3.14159) + 0.004; const p = v3.mad(v3.mad([bk[0] + q * a, bk[1], bk[2]], up, v * H), nn, lift); p.uv = [0.5 - q * u * 0.5, 1 - v]; return p; }, [1, 1, 1], 9);
  { const c0 = v3.mad(bk, nn, -0.006); s.grid(1, 1, (u, v) => { const p = v3.mad([c0[0] + (u - 0.5) * 2 * (Wd + 0.018), c0[1], c0[2]], up, mix(-0.012, H + 0.012, v)); p.uv = [u, v]; return p; }, [0.50, 0.24, 0.22], 6); }
  let y = Y; for (let i = 0; i < 4; i++) { const h = 0.035 + 0.018 * R(), a = 0.17 + 0.03 * R(); s.box([-5.36 - a, y, -1.70 + 0.02 * R()], [-5.36 + a, y + h, -1.44], pal[(i * 3 + 1) % 8], 12); y += h; }
  for (const [x, c, h] of [[-4.24, [0.70, 0.48, 0.20], 0.17], [-4.10, [0.62, 0.26, 0.20], 0.13], [-4.36, [0.46, 0.50, 0.34], 0.12]]) { s.lathe([x, Y, -1.58], [[0.001, 0.001], [0.050, 0.001], [0.052, h - 0.02], [0.040, h], [0.001, h]], c, 6, 20); (x === JAR[0] ? own('jarlid') : s).lathe([x, Y + h, -1.58], [[0.043, 0], [0.043, 0.022], [0.001, 0.023]], [0.44, 0.30, 0.20], 3, 20); }
  // 燈
  const L = [-4.86, 0.80, -1.28]; tube(s, (t) => [L[0], mix(L[1] + 0.05, y1, t), L[2]], 0.004, [0.1, 0.1, 0.1], 6, 4); s.lathe([L[0], L[1], L[2]], [[0.020, 0.13], [0.040, 0.11], [0.150, 0.03], [0.148, 0.026], [0.03, 0.10]], [0.60, 0.33, 0.30], 6, 28); blob(s, L, [0.032, 0.040, 0.032], [1, 0.78, 0.48], 11);
  return { mesh: s.mesh(G), light: [L[0], L[1] - 0.03, L[2]] };
}

function catMeshes(G) {
  const FUR = [0.150, 0.135, 0.130], CREAM = [0.52, 0.47, 0.41], b = new Shape(), h = new Shape();
  b.lathe([0, 0, 0.02], [[0.001, 0.001], [0.082, 0.004], [0.094, 0.040], [0.088, 0.090], [0.070, 0.140], [0.052, 0.180], [0.042, 0.206], [0.001, 0.214]], FUR, 6, 26); blob(b, [0, 0.118, -0.034], [0.034, 0.050, 0.030], CREAM, 6, 0.15); for (const q of [-1, 1]) { tube(b, (t) => [q * mix(0.030, 0.026, t), mix(0.125, 0.010, t), mix(-0.032, -0.064, t)], (t) => mix(0.021, 0.015, t), FUR, 6, 12); blob(b, [q * 0.027, 0.011, -0.074], [0.017, 0.011, 0.022], CREAM); blob(b, [q * 0.066, 0.042, -0.004], [0.036, 0.046, 0.056], FUR); }
  tube(b, (t) => { const a = 0.6 + t * 2.9; return [Math.cos(a) * 0.108, 0.016 + 0.006 * Math.sin(t * 9), 0.018 - Math.sin(a) * 0.112 + 0.03 * t]; }, (t) => 0.017 * (1 - 0.35 * t ** 4), FUR, 6, 30);
  blob(h, [0, 0, 0], [0.056, 0.046, 0.048], FUR); blob(h, [0, -0.015, -0.036], [0.024, 0.017, 0.018], CREAM); blob(h, [0, -0.006, -0.053], [0.0058, 0.0042, 0.0045], [0.60, 0.34, 0.32]);
  for (const q of [-1, 1]) { h.grid(10, 1, (u, v) => { const a = u * 6.28318, k = 1 - v; const p = [q * (0.030 + 0.009 * v) + Math.cos(a) * 0.020 * k, 0.026 + 0.050 * v, 0.002 + Math.sin(a) * 0.011 * k]; p.uv = [u, v]; return p; }, FUR, 6); blob(h, [q * 0.0215, 0.003, -0.0412], [0.0098, 0.0078, 0.0062], [0.40, 0.33, 0.13], 11); blob(h, [q * 0.0217, 0.003, -0.0466], [0.0030, 0.0066, 0.0018], [0.02, 0.02, 0.02], 6); for (let i = 0; i < 3; i++) tube(h, (t) => [q * mix(0.014, 0.070, t), -0.014 + (i - 1) * 0.010 * t, -0.046 + 0.018 * t], 0.0006, [0.80, 0.78, 0.74], 6, 3); }
  return { body: b.mesh(G), head: h.mesh(G) };
}


/* ---------- 組起來 ---------- */
const at = (x, y = 0, z = 0) => m4.trs([x, y, z], [0, 0, 0, 1], 1), mul = m4.mul, ang = (x = 0, y = 0, z = 0) => quat.euler(x, y, z), mod = (a, b) => ((a % b) + b) % b, DEG = 180 / Math.PI;
// 繞著一個點轉：c 是軸的位置，q 是轉多少，off 是再搬開多少
const turn = (c, q, off = [0, 0, 0]) => mul(m4.trs(v3.add(c, off), q, 1), at(-c[0], -c[1], -c[2]));
// 小東西離多遠還要畫
const FAR = { shutter: 30, crate: 22, lost: 20, leaves: 16, meter: 16, pot: 16, scallion: 15 };

export function createStreet(W, { HAND, reduced }) {
  const { G, use, M, T: tx, nodes, cam, st } = W, { gl } = G;
  /* 整條街現在的樣子，main.js、things.js、loop.js 改這裡的數字：
     ring：兩頭空的巷子多長（L 是 +x 那一頭）；flip：字左右相反；mir：地面變成鏡子；o：東西打開多少；jig：被碰到的時間；him：前面那個撐傘的人；me：自己（只在倒影裡看得到） */
  const S = { lit: 0, card: 0, mark: 1, plate: 0, open: 0, shop: 1, away: 0, pull: 0, ring: { L: { len: UNIT, ph: 0 }, R: { len: UNIT, ph: 0 } }, flip: 0, mir: 0, shine: 1, wipe: 0, fog: 0.10, dawn: 0, lamps: 1, vend: 1, o: { shutter: 0, pot: 0, scallion: 0, crate: 0, mail: 0, leaves: 0, needle: 0, lost: 0, meter: 0, parcel: 0, vend: 0, lid: 0, phone: 0, jar: 0 }, jig: {}, me: { on: true, x: 0, z: -6, yaw: 0, step: 0, amp: 0 }, him: { on: false, x: 0, z: -5, yaw: 0, step: 0, amp: 0, a: 0, under: false }, exit: { x: 0, a: 0 }, sha: 0, glow: 0, hand: { p: [0, 0, 0], a: 0 }, food: null, foods: [], spots: [], umbrella: 1, hall: null, mains: [], blanks: [], near: 0 };
  const paint = (w, h, f, o) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return G.texImage(c, { wrap: false, ...o }); };
  const serif = '"Noto Serif TC",serif', sans = '"Noto Sans TC",sans-serif'; let tex = {}, mesh = {}, own = {}, blankOwn = {}, who = {}, room = null, figure = null;

  function textures() {
    const old = (x, w, h, n = 260) => { for (let i = 0; i < n; i++) { x.fillStyle = `rgba(${i % 3 ? '30,20,14' : '190,196,186'},${0.05 + (i * 37 % 10) / 90})`; x.fillRect((i * 7919) % w, (i * 104729) % h, 2 + i % 9, 1 + i % 4); } };
    const plate = (f) => paint(512, 288, (x, w, h) => { x.fillStyle = '#12544c'; x.fillRect(0, 0, w, h); x.strokeStyle = 'rgba(240,244,236,.92)'; x.lineWidth = 7; x.strokeRect(14, 14, w - 28, h - 28); x.fillStyle = '#eef1e8'; x.textAlign = 'center'; x.textBaseline = 'middle'; f(x, w, h); old(x, w, h); });
    tex = paintSigns(G, { HAND });
    tex.front = plate((x, w) => { x.font = `600 58px ${sans}`; x.fillText('配方巷', w / 2, 78); x.font = `700 142px ${sans}`; x.fillText('22', w / 2 - 26, 188); x.font = `600 50px ${sans}`; x.fillText('號', w / 2 + 104, 214); });
    tex.rear = plate((x, w) => { x.font = `700 150px ${sans}`; x.fillText(T.gadgets.plate.back[0], w / 2, 130); x.font = `600 52px ${sans}`; x.fillText(T.gadgets.plate.back[1], w / 2, 230); });
    tex.sign = paint(1024, 230, (x, w, h) => { const g = x.createRadialGradient(w / 2, h / 2, 40, w / 2, h / 2, w * 0.56); g.addColorStop(0, '#f6e6c8'); g.addColorStop(1, '#c79a63'); x.fillStyle = g; x.fillRect(0, 0, w, h); x.fillStyle = '#5a2722'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `600 118px ${serif}`; [...T.sign[0]].forEach((c, i) => x.fillText(c, w / 2 + (i - 1.5) * 168, 98)); x.font = `500 30px ${serif}`; [...T.sign[1]].forEach((c, i, a) => x.fillText(c, w / 2 + (i - (a.length - 1) / 2) * 38, 192)); old(x, w, h, 120); });
    tex.book = paint(1024, 700, (x, w, h) => { x.fillStyle = '#f1e6d0'; x.fillRect(0, 0, w, h); const g = x.createLinearGradient(w / 2 - 90, 0, w / 2 + 90, 0); g.addColorStop(0, 'rgba(90,60,40,0)'); g.addColorStop(0.5, 'rgba(90,60,40,.5)'); g.addColorStop(1, 'rgba(90,60,40,0)'); x.fillStyle = g; x.fillRect(w / 2 - 90, 0, 180, h); x.fillStyle = '#6a3a33'; x.textAlign = 'center'; x.font = `600 74px ${serif}`; x.fillText('靈魂配方', 256, 210); x.font = `500 46px ${serif}`; x.fillText('使用手冊', 256, 292); x.strokeStyle = '#a66f68'; x.lineWidth = 5; x.beginPath(); x.arc(256, 460, 74, -0.6, 5.0); x.stroke(); for (let i = 0; i < 6; i++) { const a = 610 + (i % 3) * 122, b = 90 + Math.floor(i / 3) * 235; x.strokeStyle = '#a66f68'; x.lineWidth = 4; x.strokeRect(a, b, 96, 172); x.fillStyle = ['#d9b7a8', '#c9cdb4', '#b9c8cd', '#ddc890', '#cfa9a2', '#c5b9ce'][i]; x.fillRect(a + 9, b + 9, 78, 154); x.beginPath(); x.fillStyle = 'rgba(106,58,51,.72)'; x.arc(a + 48, b + 86, 20 + i % 3 * 5, 0, 7); x.fill(); } x.fillStyle = 'rgba(80,55,45,.55)'; for (let i = 0; i < 4; i++) x.fillRect(612, 566 + i * 27, i === 3 ? 190 : 336, 5); });
    tex.notes = paint(1024, 1024, (x, w, h) => {
      const sheet = (cx, cy, sw, sh, r, c, f) => { x.save(); x.translate(cx, cy); x.rotate(r); x.fillStyle = 'rgba(30,18,10,.32)'; x.fillRect(-sw / 2 + 8, -sh / 2 + 12, sw, sh); x.fillStyle = c; x.fillRect(-sw / 2, -sh / 2, sw, sh); x.textAlign = 'center'; x.textBaseline = 'middle'; f(sw, sh); x.fillStyle = '#a5382c'; x.beginPath(); x.arc(0, -sh / 2 + 22, 12, 0, 7); x.fill(); x.restore(); };
      sheet(352, 520, 560, 860, -0.025, '#f3ead9', () => { x.fillStyle = '#8a3527'; x.font = `600 80px ${serif}`; x.fillText(T.about.head, 0, -310); x.fillStyle = '#33251f'; x.font = `400 46px ${HAND}`; ['如果人生像做菜，', '在查食譜之前，', '你可能要先知道，', '你有哪些材料。'].forEach((l, i) => x.fillText(l, 0, -170 + i * 82)); x.fillRect(-190, 180, 380, 3); x.font = `400 56px ${HAND}`; x.fillText('菲菲', 120, 270); });
      T.about.doors.forEach(([n], i) => sheet(832, 200 + i * 300, 300, 236, [0.05, -0.04, 0.03][i], ['#dfe6e6', '#f0dcae', '#ecd0c8'][i], () => { x.fillStyle = '#33251f'; x.font = `400 62px ${HAND}`; x.fillText(n, 0, 10); x.font = `400 40px ${HAND}`; x.fillText(['← 後門', '22 號', '巷底 →'][i], 0, 78); }));
    }, { srgb: true });
  }
  // 水裡的牌
  S.paintCard = (n, c) => { const t = paint(480, 840, (x, w, h) => { x.fillStyle = '#efe0c0'; x.fillRect(0, 0, w, h); x.strokeStyle = '#8f5a4f'; x.lineWidth = 7; x.strokeRect(24, 24, w - 48, h - 48); x.lineWidth = 2; x.strokeRect(38, 38, w - 76, h - 76); x.fillStyle = '#6a3a33'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `600 190px ${serif}`; x.fillText(String(n), w / 2, 330); x.lineWidth = 7; x.beginPath(); x.arc(w / 2, 325, 158, -0.55, 5.0); x.stroke(); x.font = `600 82px ${serif}`; x.fillText(c.name, w / 2, 640); }); if (tex.card) gl.deleteTexture(tex.card); tex.card = t; };

  /* ---------- 會動的東西：打開多少（o）、被碰到之後晃幾下（jig） ---------- */
  const O = (k) => S.o[k] || 0, J = (k, f = 11, d = 2.2) => { const t = st.t - (S.jig[k] ?? -99); return t < 4 ? Math.exp(-d * t) * Math.sin(t * f) : 0; };
  const MOVE = {
    shutter: () => at(0, 0.46 * O('shutter') + 0.012 * J('shutter', 26, 5)), pot: () => turn([0.93, GY, -2.07], ang(17 * O('pot') + 3 * J('pot'))), scallion: () => turn([-0.915, GY + 0.25, -2.13], ang(26 * O('scallion') + 5 * J('scallion'))), crate: () => turn([5.98, GY + 0.40, -1.98], ang(30 * O('crate') + 2 * J('crate'))), mailid: () => turn([MAIL[0], MAIL[1] + 0.106, ZW], ang(66 * O('mail') + 6 * J('mail'))), leaves: () => turn([PLANT[0], GY + 0.20, PLANT[2]], ang(16 * O('leaves'), 0, -30 * O('leaves') + 6 * J('leaves'))),
    net: () => m4.trs(NET, ang(0, 0, 9 * J('net', 6, 1)), 1), needle: () => m4.trs(DIALC, ang(0, 0, -62 * O('needle') - 14 * J('needle', 15, 3)), 1), lost: () => m4.trs([(LOST[0] + LOST[1]) / 2, LOST[3], ZB + 0.006], ang(-74 * O('lost') - 5 * Math.abs(J('lost'))), 1), meter: () => m4.trs([METER[0] + 0.005, METER[1] + 0.005, ZB + 0.137], ang(0, -112 * O('meter') - 3 * Math.abs(J('meter')), 0), 1),
    flapA: () => m4.trs([PARCEL[0], PARCEL[1] + 0.25, PARCEL[2] + 0.15], ang(118 * O('parcel') + 1.5), 1), flapB: () => m4.trs([PARCEL[0], PARCEL[1] + 0.249, PARCEL[2] - 0.15], ang(-112 * O('parcel') - 1), 1), flap: () => m4.trs([(VEND[0] + VEND[1]) / 2, -0.602, VEND[2] - 0.014], ang(66 * O('vend')), 1), lid: () => m4.trs([STOOL[0] - 0.045 - 0.075 * O('lid'), GY + 0.544 + 0.05 * Math.sin(Math.min(1, O('lid')) * 3.14) - 0.083 * O('lid'), STOOL[2] + 0.055 * O('lid')], ang(0, 40 * O('lid'), 0), 1),
  };
  const phoneM = (x) => m4.trs([x + PHONE[0] - 0.135 - 0.05 * O('phone') + 0.004 * J('ring', 60, 0.3), 0.245 + 0.05 * O('phone'), ZB + 0.180 + 0.17 * O('phone')], ang(0, -18 * O('phone'), -34 * O('phone')), 1);
  const doorM = (x) => { const q = ang(0, S.open), h = [0, 0, -0.021]; return m4.trs(v3.add([-0.343 + DX + x, 0, -1.8], v3.sub(h, quat.rot(q, h))), q, 1); };
  const kelly = m4.trs([0.751, 0.045, -0.021], ang(0, 180), 1), hub = [CAT[0], CAT[1] + 0.236, CAT[2] - 0.012]; let blink = 3, head = quat.id();

  /* ---------- 巷子怎麼排 ---------- */
  const layout = () => {
    const { L, R } = S.ring; S.mains = [0, MAIN + L.len, -(MAIN + R.len)]; S.blanks = []; for (const [g, a, d] of [[L, M1, 1], [R, M0, -1]]) for (let k = 0; k < 9; k++) { const c = a + d * (UNIT / 2 + UNIT * k - g.ph), n = d * (c - a) - UNIT / 2; if (n >= g.len) break; const x0 = a + d * Math.max(0, n), x1 = a + d * Math.min(g.len, n + UNIT); if (Math.abs(x1 - x0) > 0.01) S.blanks.push({ c, lo: Math.min(x0, x1), hi: Math.max(x0, x1) }); }
  };
  S.org = (x) => (x > M1 + S.ring.L.len / 2 ? S.mains[1] : x < M0 - S.ring.R.len / 2 ? S.mains[2] : 0);
  // 所有「在巷子裡某個地方」的東西一起搬
  const rips = [0, 1, 2, 3].map(() => ({ x: 0, z: 0, t: -9, a: 0 })); let ri = 0;
  S.splash = (x, z, a = 1) => { rips[ri] = { x, z, t: st.t, a }; ri = (ri + 1) % 4; };
  S.shift = (d) => { for (const r of rips) r.x += d; S.him.x += d; S.exit.x += d; S.hand.p = [S.hand.p[0] + d, S.hand.p[1], S.hand.p[2]]; if (S.food) S.food.p[0] += d; S.moved?.(d); };
  // 走過空巷的一半，就換成以下一段為原點；回傳座標要搬多少
  S.wrap = (x, fresh = () => ({ len: UNIT, ph: 0 })) => { const { L, R } = S.ring; let d = 0; if (x > M1 + L.len / 2) { d = -(MAIN + L.len); S.ring = { L: fresh(1), R: { len: L.len, ph: mod(-(L.ph + L.len), UNIT) } }; } else if (x < M0 - R.len / 2) { d = MAIN + R.len; S.ring = { R: fresh(-1), L: { len: R.len, ph: mod(-(R.ph + R.len), UNIT) } }; } if (d) { layout(); S.shift(d); } return d; };
  layout();

  /* ---------- 人和傘 ---------- */
  const person = (kit, u, o) => {
    const bob = 0.018 * o.amp * Math.abs(Math.cos(o.step * Math.PI)), B = m4.trs([o.x, bob, o.z], ang(0, 180 - o.yaw * DEG), 1); let p = use('out'); p.set({ ...u, tG: kit.lane, tP: tex.atlas, tK: tex.atlas, uM: B }); who.coat.draw();
    for (const q of [-1, 1]) { p.set({ uM: mul(B, m4.trs([q * 0.088, -0.35, 0], ang(q * Math.sin(o.step * Math.PI) * 25 * o.amp), 1)) }); who.leg.draw(); } o.top = mul(B, m4.trs([0.070, 0.735, -0.155], ang(11.5, 0, 3.7), 1)); p.set({ uM: o.top }); who.ribs.draw(); who.shaft.draw();
    if (figure) { p = use('outTex'); const k = 0.916, H = mul(B, m4.trs([0, GY + 0.918 * k, 0.018], ang(0, 180), k)); p.set({ ...u, tG: kit.lane, uKeep: 0.355 + bob, uM: H }); for (const q of figure) { const t = tx[q.tex]; if (!t || q.g.kind === 'glass') continue; p.set({ tA: t.a, tN: t.n, uNS: 0.8, uRg: 1.1, uMetal: 0 }); q.mesh.draw(0, q.g.base); } }
  };
  const cloth = (u, m) => { use('hCloth').set({ uOnly: 0, ...u, uM: m }); who.cloth.draw(); };
  // 自己頭上的傘：抬頭才看得到
  const mine = () => { const f = cam.fwd || [0, 0, 1], l = Math.hypot(f[0], f[2]) || 1, yaw = Math.atan2(-f[0], f[2]); return m4.trs([cam.eye[0] + f[0] / l * 0.10, cam.eye[1] + 0.35, cam.eye[2] + f[2] / l * 0.10], quat.mul(ang(0, 180 - yaw * DEG), ang(5, 0, 2)), 0.95); };

  /* ---------- 畫一次整條巷子（v：從哪裡看、要不要畫地面和自己） ---------- */
  const drawPack = (pk, x, v) => { const e = v.eye[0]; let a = -1, b = 0; for (const g of pk.list) { if (!seen(v.vp, g.lo, g.hi, x)) continue; const d = Math.max(g.lo[0] + x - e, e - g.hi[0] - x, 0), n = d < v.fine ? g.m : g.n; if (a >= 0 && g.at === b) b = g.at + n; else { if (a >= 0) pk.mesh.draw(a, b - a); a = g.at; b = g.at + n; } } if (a >= 0) pk.mesh.draw(a, b - a); };
  const scene = (kit, v) => {
    const { lane } = kit, u = { ...kit.U, ...v.u }, e = v.eye[0], A = { tG: lane, tP: tex.atlas, tK: tex.atlas, uFlp: 4 * S.flip }; let p;
    for (const x of S.mains) {
      const d = Math.max(x + M0 - e, e - x - M1, 0); if (d > 27 || !seen(v.vp, [M0, GY, ZB - 1.5], [M1, TOP + 1.8, ZW], x)) continue; const X = at(x), put = (m, k = X, o = {}) => { p.set({ uM: k, ...o }); m.draw(); }, off = (k, q = 12) => Math.abs(k + x - e) > q;
      p = use('out'); p.set({ ...u, ...A, uM: X }); drawPack(kit.mesh, x, v); if (v.ground) mesh.ground.draw();
      for (const k in own) { if (d > 0 && off(own[k].x, FAR[k] || 10)) continue; const f = k === 'lost'; if (f) p.set({ tK: tex.lost, uFlp: S.flip }); put(own[k].mesh, mul(X, MOVE[k]())); if (f) p.set({ tK: tex.atlas, uFlp: 4 * S.flip }); }
      p.set({ uFlp: S.flip }); put(mesh.vend, X, { tP: tex.vend, uOn: S.vend }); put(mesh.sign, X, { tP: tex.sign, uOn: 0.35 + 0.65 * S.shop }); p.set({ uOn: 1 }); if (!off(-2.6, 16)) put(mesh.notes, X, { tK: tex.notes });
      if (S.lit > 0.05) put(mesh.bulb, X, { uOn: S.lit }); p.set({ uOn: 1 }); if (!off(DX)) put(mesh.cord, mul(X, at(0, S.pull)));
      if (!off(PLATE[0], 14)) { const a = S.plate, k = mul(X, m4.trs([PLATE[0], PLATE[1], ZW - 0.012 - 0.11 * Math.abs(Math.sin(a / DEG))], ang(0, a), 1)); put(mesh.front, k, { tP: tex.front }); put(mesh.rear, k, { tP: tex.rear }); }
      if (!off(CAT[0], 14)) { put(mesh.cat.body, mul(X, m4.trs(CAT, ang(0, 14), [1, 1 + 0.008 * Math.sin(st.t * 1.9), 1]))); put(mesh.cat.head, mul(X, m4.trs([hub[0], hub[1] + 0.0015 * Math.sin(st.t * 1.9), hub[2]], head, 1))); }
      // 門：22 號、後門
      kit.leaf(x, { ...v.u, uFlp: S.flip }); const D = doorM(x), pt = use('outTex'); pt.set({ ...u, tG: lane }); const parts = (o, m) => { for (const q of o.parts) { const t = tx[q.tex]; if (t) { pt.set({ uM: m, tA: t.a, tN: t.n, uNS: 0.8, uRg: 1, uMetal: q.g.metal }); q.mesh.draw(); } } }; parts(nodes.door, D); parts(nodes.knob, mul(D, kelly));
      kit.glass(x, { ...v.u, uNear: x ? 0 : v.near }); p = use('hBack'); p.set({ ...u, tH: tx.hai, uM: D }); M.glass.draw();
      if (!off(-5.3, 17)) { p = use('hShop'); p.set({ ...u, uM: X, tP: tex.book, uFlp: S.flip, uSl: room.light, uSk: 0.62 * S.shop }); room.mesh.draw(); p.set({ uM: mul(X, at(-0.09 * O('jar'), -0.155 * O('jar') + 0.09 * Math.sin(3.14 * O('jar')), -0.02 * O('jar'))) }); mesh.jarlid.draw(); } else { p = use('out'); p.set({ ...u, ...A, uM: X, uOn: 0.5 * S.shop }); mesh.shopFar.draw(); }
      if (v.mir) { p = use('hMir'); p.set({ ...u, uM: X, tMv: MV ? MV.tex : tx.noise, uVm: mv.vp, uMc: v3.add(MIR.c, [x, 0, 0]), uMn: MIR.n, uMx: mv.x, uMy: mv.y, uMk2: x === mv.org ? mv.k : 0 }); mesh.mir.draw(); }
    }
    p = use('out'); p.set({ ...u, ...A }); for (const b of S.blanks) { if (Math.max(b.lo - e, e - b.hi) > 27 || !seen(v.vp, [b.lo - b.c, GY, ZB - 0.2], [b.hi - b.c, TOP, ZW], b.c)) continue; p.set({ uM: at(b.c), uCut: [b.lo, b.hi] }); drawPack(mesh.blank, b.c, v); if (v.ground) mesh.groundB.draw(); if (Math.abs(b.c - e) < 14) { p.set({ uM: phoneM(b.c) }); blankOwn.handset.draw(); } }
    if (v.self && S.me.on) person(kit, u, S.me); if (S.him.on && S.him.a > 0.02 && (v.self || !S.him.under)) person(kit, u, S.him);
    for (const f of S.food ? [S.food, ...S.foods] : S.foods) if (f.s > 0.01 && !v.self) { p = use('outTex'); p.set({ ...u, tG: lane, uM: m4.trs(f.p, f.q, f.s) }); for (const q of f.parts) { const t = tx[q.tex]; if (!t || q.g.kind === 'glass') continue; p.set({ tA: t.a, tN: t.n, uNS: 0.9, uRg: 1, uMetal: q.g.metal }); q.mesh.draw(0, q.g.base); } }
    if (v.sky) { use('hSky').set({ ...v.sky, tNo: tx.noise, uMist: u.uMist, uZen: u.uZen, uT: st.t }); G.quad(); }
  };

  /* ---------- 倒影：把巷子倒過來畫一次 ---------- */
  const trash = [], alloc = (o, w, h, mips) => { if (o && o.w === w && o.h === h) return o; if (o) trash.push(o); const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, mips ? Math.min(7, Math.floor(Math.log2(Math.max(w, h))) + 1) : 1, W.info.half ? gl.RGBA16F : gl.RGBA8, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); const fb = gl.createFramebuffer(), rb = gl.createRenderbuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); return { w, h, tex, fb, rb }; };
  let RF = null, MV = null; const mv = { vp: m4.trs([0, 0, 0], [0, 0, 0, 1], 1), x: [1, 0, 0], y: [0, 1, 0], k: 0, org: 0, n: 0 }; { mv.x = v3.norm(v3.cross([0, 1, 0], MIR.n)); mv.y = v3.cross(MIR.n, mv.x); }
  const FLIP = new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * GY, 0, 1]);
  const into = (t, f) => { gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, t.w, t.h); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); f(); };
  const skyRays = (y = 1) => { const f = cam.fwd || v3.mul(cam.back, -1), n = cam.tn || 0.5, a = W.aspect, s = cam.side || 0, l = cam.lift || 0, k = (v) => [v[0], v[1] * y, v[2]]; return { uF: k(v3.mad(v3.mad(f, cam.right, -s * n * a), cam.up, -l * n)), uX: k(v3.mul(cam.right, n * a)), uY: k(v3.mul(cam.up, n)) }; };
  const cloths = (u, self) => { gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); if (S.him.on && S.him.a > 0.02 && S.him.top && (self || !S.him.under)) { cloth(u, S.him.top); if (!self) { gl.disable(gl.BLEND); gl.colorMask(false, false, false, true); cloth({ ...u, uOnly: 1 }, S.him.top); gl.colorMask(true, true, true, true); gl.enable(gl.BLEND); } } if (self && S.me.on && S.me.top) cloth(u, S.me.top); };
  const mirror = (kit, common) => {
    for (const o of trash.splice(0)) { gl.deleteTexture(o.tex); gl.deleteFramebuffer(o.fb); gl.deleteRenderbuffer(o.rb); }   // 換過大小的，上一格還在用，這一格才刪
    const tn = cam.tn || 0.5, up = cam.up[1], f = (cam.fwd || [0, 0, 0])[1]; mv.n++;
    if (S.shine > 0.01 && f - Math.abs(up) * tn - Math.abs(cam.right[1]) * tn * W.aspect < 0) {
      const [w0, h0] = W.size, hi = W.info.Q > 1, k = S.mir > 0 ? (hi ? 1 : 0.85) : hi ? 0.5 : 0.42, vp = mul(cam.vp, FLIP), eye = [cam.eye[0], 2 * GY - cam.eye[1], cam.eye[2]], u = { tRf: tx.noise, uShine: 0 }; RF = alloc(RF, Math.max(32, Math.round(w0 * k)), Math.max(32, Math.round(h0 * k)), true);
      common(() => ({ uVP: vp, uEye: eye })); into(RF, () => { scene(kit, { vp, eye, u, near: S.nearR, self: true, fine: S.mir > 0 ? 9 : 4, sky: skyRays(-1) }); cloths({ ...kit.U, ...u }, true); gl.disable(gl.BLEND); gl.depthMask(true); }); common(); gl.bindTexture(gl.TEXTURE_2D, RF.tex); gl.generateMipmap(gl.TEXTURE_2D);
    }
    // 圓鏡：走近了才看得清楚
    const o = S.org(cam.eye[0]), c = v3.add(MIR.c, [o, 0, 0]), dir = v3.sub(c, cam.eye), l = v3.len(dir), q = m4.pt(cam.vp, c), on = l < 9 && q[3] > 0 && Math.abs(q[0]) < 1.2 && Math.abs(q[1]) < 1.2; mv.k = smooth(9, 6.5, l); mv.org = o;
    if (on && (l < 4 || mv.n % 3 === 0)) { const n = v3.norm(dir), r = v3.sub(n, v3.mul(MIR.n, 2 * v3.dot(n, MIR.n))), vp = mul(m4.persp(128, 1, 0.05, 40), m4.look(c, v3.add(c, r))), u = { tRf: tx.noise, uShine: 0 }; MV = alloc(MV, 384, 384, false); mv.vp = vp; common(() => ({ uVP: vp, uEye: c })); into(MV, () => { scene(kit, { vp, eye: c, u, near: 0, self: true, ground: true, fine: 5, sky: null }); cloths({ ...kit.U, ...u }, true); gl.disable(gl.BLEND); gl.depthMask(true); }); common(); }
  };

  S.hall = {
    X0: M0, X1: M1, own: (k) => (own[k] ??= new Shape()), pack,
    walls: (a, b) => [[a, BACK[0], GY, TOP], [BACK[0], BACK[1], BACK[3], TOP], [BACK[1], b, GY, TOP], [SHOPW[1], -1.285, GY, TOP], [SHOPW[0], SHOPW[1], GY, SHOPW[2]], [SHOPW[0], SHOPW[1], SHOPW[3], TOP], [SHOPD[1], SHOPW[0], GY, TOP], [SHOPD[0], SHOPD[1], SHOPD[3], TOP], [M0 + 1e-4, SHOPD[0], GY, TOP]],
    programs(prog, C, VS) { C = '#define HALL 1\n' + C; prog('hBack', VS, fsBack(C)); prog('hShop', VS, fsShop(C)); prog('hGlass', VS, fsGlass(C)); prog('hCloth', VS, fsCloth(C)); prog('hJar', VS, fsJar(C)); prog('hMir', VS, fsMir(C)); prog('hSky', VS_SKY, FS_SKY); prog('hExit', 'uniform mat4 uVP;uniform vec3 uC,uRight;uniform vec2 uSz;out vec2 vQ;void main(){vQ=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;gl_Position=uVP*vec4(uC+uRight*vQ.x*uSz.x+vec3(0.,vQ.y*uSz.y,0.),1.);}', FS_EXIT); },
    build(s, o) {
      const mk = (k) => (own[k] ??= new Shape()), one = (f) => { const q = new Shape(); f(q); return q.mesh(G); }; outside(s, mk, o); buildBack(s, mk, o.R, o.blade); textures(); const jar = {}; room = shopRoom(G, o.R, (k) => (jar[k] ??= new Shape())); mesh.jarlid = jar.jarlid.mesh(G); mesh.cat = catMeshes(G);
      const X = { shutter: 2.5, pot: 0.93, scallion: -0.9, crate: 5.98, mailid: MAIL[0], leaves: PLANT[0], net: NET[0], needle: DIALC[0], lost: -1.28, meter: METER[0], flapA: PARCEL[0], flapB: PARCEL[0], flap: 1.86, lid: STOOL[0] }; for (const k in own) own[k] = { mesh: own[k].mesh(G), x: X[k] ?? 0 };
      const b = new Shape(), bo = {}, w = {}; buildBlank(b, (k) => (bo[k] ??= new Shape())); mesh.blank = pack(G, b); for (const k in bo) blankOwn[k] = bo[k].mesh(G); buildWalker((k) => (w[k] ??= new Shape())); for (const k in w) who[k] = w[k].mesh(G);
      const ground = (a, c) => one((q) => q.quad([a, GY, ZW], [c, GY, ZW], [c, GY, ZB], [a, GY, ZB], [0, 1, 0], [[a, ZW], [c, ZW], [c, ZB], [a, ZB]], [1, 1, 1], 1)); mesh.ground = ground(M0, M1); mesh.groundB = ground(-UNIT / 2, UNIT / 2);
      mesh.front = one((q) => { face(q, -0.1025, 0.1025, -0.0575, 0.0575, -0.0015, 9); }); mesh.rear = one((q) => face(q, -0.1025, 0.1025, -0.0575, 0.0575, 0.0015, 9, { d: 1 }));
      mesh.sign = one((q) => face(q, -6.22, -4.58, 1.70, 2.04, ZW - 0.117, 13)); mesh.notes = one((q) => face(q, BOARD[0] + 0.03, BOARD[1] - 0.03, BOARD[2] + 0.03, BOARD[3] - 0.03, ZW - 0.032, 10)); mesh.vend = one((q) => face(q, ...DISPLAY, VEND[2] - 0.016, 13, { d: 1 })); mesh.shopFar = one((q) => { q.wall(SHOPW[0], SHOPW[1], SHOPW[2], SHOPW[3], ZW + 0.03, [0.86, 0.60, 0.36], 11); q.wall(SHOPD[0], SHOPD[1], -0.42, SHOPD[3], ZW + 0.03, [0.72, 0.50, 0.30], 11); });
      mesh.mir = one((q) => q.grid(36, 5, (u, v) => { const a = u * 6.28318, k = v * MIR.r, c = Math.cos(a), d = Math.sin(a), p = v3.mad(v3.mad(v3.mad(MIR.c, mv.x, c * k), mv.y, d * k), MIR.n, 0.05 * (1 - v * v) - 0.018); p.uv = [c * v, d * v]; return p; }, [1, 1, 1], 6));
      mesh.bulb = one((q) => blob(q, [LAMP[0], LAMP[1] + 0.035, LAMP[2]], [0.032, 0.036, 0.032], [1, 0.80, 0.52], 11)); mesh.cord = one((q) => { tube(q, (t) => [LAMP[0] - 0.13 - 0.23 * t, mix(LAMP[1] + 0.02, LAMP[1] - 0.05, Math.sin(t * 3.14)), LAMP[2]], 0.0025, [0.75, 0.70, 0.62], 6, 10); tube(q, (t) => [CORD[0], mix(CORD[1] + 0.05, LAMP[1] + 0.02, t), CORD[2]], 0.0025, [0.80, 0.75, 0.66], 6, 4); blob(q, CORD, [0.017, 0.040, 0.017], [0.86, 0.76, 0.58], 6); });
      const wp = (r, z) => G.mesh({ P: new Float32Array([r[0], r[2], z, r[1], r[2], z, r[1], r[3], z, r[0], r[3], z]), N: new Float32Array([0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1]), U: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), I: new Uint16Array([0, 1, 2, 0, 2, 3]) }); mesh.win = wp(SHOPW, ZW + 0.005); mesh.dgl = wp([SHOPD[0] + 0.09, SHOPD[1] - 0.09, -0.42, 1.05], -1.88); S.paintCard(22, { name: T.gadgets.plate.back[1] });
      W.load('figure').then((p) => { figure = p; }).catch(() => { /* 沒載到，倒影裡就只有大衣和傘 */ });
    },
    // 22 號離得很遠、或不在畫面裡的時候，玻璃裡的廚房就不用畫
    near: () => Math.max(S.near, S.nearR),
    uniforms(X) {
      layout(); const e = cam.eye, d = v3.len(v3.sub(e, [0.06, 0.3, ZW])), c = m4.pt(cam.vp, [0.06, 0.3, ZW]), a = [[-1.3, 0], [0.6, 0], [0.06, 1.1], [0.06, -1]].map((p) => m4.pt(cam.vp, [p[0], p[1], ZW])), k = smooth(11.5, 8.5, d); S.near = Math.abs(e[0] + 0.3) < 3.2 || a.some((p) => p[3] > 0 && Math.abs(p[0]) < 1.25) ? k : 0; S.nearR = c[3] > 0 ? k * smooth(1.7, 1.15, Math.abs(c[0])) * smooth(1.9, 1.2, Math.abs(c[1])) : 0;
      const cold = v3.mul([0.30, 0.55, 0.85], 0.30 * (1 - S.lit)), warm = v3.mul([1, 0.62, 0.30], 1.9 * S.lit), sh = v3.mul([1, 0.66, 0.36], 1.75 * S.shop), lb = v3.mul([1, 0.68, 0.38], 0.85 * S.lit), mk = Object.values(MARKS).flatMap(([x, z], i) => [x, z, 0.30, (S.away === i + 1 ? 0 : 0.10) * S.mark * (0.75 + 0.25 * Math.sin(st.t * 1.4 + i))]), more = [0, 1, 2].flatMap((i) => S.spots[i] || [0, 0, 0, 0]);
      const L = [...S.mains.map((x) => x + 3.6), ...S.blanks.filter((b) => b.c > b.lo - 0.3 && b.c < b.hi + 0.3).map((b) => b.c)].sort((p, q) => Math.abs(p - e[0]) - Math.abs(q - e[0])).slice(0, 4), lamps = new Float32Array(8); L.forEach((x, i) => lamps.set([x, S.lamps * (1 - 0.5 * S.dawn)], i * 2)); S.lampX = L;
      const ph = S.blanks.map((b) => b.c + PHONE[0]).sort((p, q) => Math.abs(p - e[0]) - Math.abs(q - e[0]))[0] ?? 99, h = S.hand, ex = S.exit, man = (o, r, k) => [o.x, o.z, r, k], dw = S.dawn, col = (p, q) => v3.mix(p, q, dw), s0 = X.street * (1 + st.flash * 5);
      return { uRs: new Float32Array([DX - 0.235, DX + 0.355, 0.006, 1.002, ...SHOPW, SHOPD[0] + 0.09, SHOPD[1] - 0.09, -0.42, 1.05]), uGs: new Float32Array([...v3.add(cold, warm), ...sh, ...v3.mul(sh, 0.75)]), uRo: DISPLAY, uZo: VEND[2] - 0.014, uGo: v3.mul([0.86, 0.96, 1.0], 2.1 * S.vend),
        uLb: new Float32Array([LAMP[0], LAMP[1] + 0.02, LAMP[2], 1, -2.62, 1.00, ZW - 0.185, 1, ph, 0.86, ZB + 0.20, 1, ...h.p, 0, ex.x, 0.75, -4.9, 0, RICE[0], RICE[1] - 0.02, RICE[2], 1]), uLbC: new Float32Array([...lb, 0.20, 0.125, 0.062, 0.115, 0.150, 0.165, ...v3.mul([1, 0.82, 0.62], h.a), ...v3.mul([1, 0.88, 0.72], ex.a * 7), 0.62, 0.40, 0.21]),
        uMk: new Float32Array([...mk, ...more]), uPud: PUD, uCard: S.card, tC: tex.card, uLit: S.lit, uOr: [M0 - S.ring.R.len / 2, M1 + S.ring.L.len / 2, S.mains[1], S.mains[2]], uStL: lamps, uStP: [0, 3.5, -5.4], uRp: new Float32Array(rips.flatMap((r) => { const t = st.t - r.t; return [r.x, r.z, t, t < 1.8 ? r.a * (1 - t / 1.8) : 0]; })), uMan: new Float32Array([...man(S.me, 0.24, S.me.on ? 0.40 : 0), ...man(S.him, 0.24, S.him.on && !S.him.under ? 0.45 * S.him.a : 0), ...(S.food ? [S.food.p[0], S.food.p[2], 0.12, 0] : [0, 0, 1, 0])]), uSha: [S.me.x, S.me.z, S.exit.x > S.me.x ? -6 : 6, S.sha],
        uMist: [...col([0.0125, 0.0185, 0.0265], [0.165, 0.185, 0.225]), S.fog], uSky: v3.mul(col([0.040, 0.062, 0.088], [0.340, 0.380, 0.470]), s0), uZen: col([0.020, 0.022, 0.030], [0.230, 0.250, 0.310]), uCut: [-1e4, 1e4], uFlp: 0, uMir: S.mir, uShine: S.shine, uOn: 1, uKeep: -9, uNear: 0, uX0: 0, uWipe: [-0.93, 0.60, 0.235, S.wipe], uVPr: cam.vp, tRf: RF ? RF.tex : tx.noise };
    },
    mirror,
    scene: (kit) => scene(kit, { vp: cam.vp, eye: cam.eye, u: { tRf: RF ? RF.tex : tx.noise, uShine: RF ? S.shine : 0 }, near: S.near, ground: true, mir: true, fine: 13, sky: skyRays() }),
    last(kit, set) {
      const e = cam.eye, far = (x, a, z = ZW) => smooth(2.2, 5, Math.hypot(e[0] - x, e[2] - z)) * a; set = { ...set, uRight: cam.right }; const haze = (o, n = 'haze') => { use(n).set({ ...set, ...o }); G.strip(4); }, rain = kit.X.rain, more = (W.info.Q > 1 ? 1500 : 950) * W.info.scale;
      for (const x of S.mains) { if (Math.max(x + M0 - e[0], e[0] - x - M1) > 27) continue; const f = Math.exp(-Math.max(0, Math.abs(e[0] - x) - 6) * S.fog * 0.7); if (Math.abs(x - 5 - e[0]) < 15) { const g = use('hGlass'); g.set({ ...set, uM: at(x) }); mesh.win.draw(); mesh.dgl.draw(); }
        kit.haze(set, x, f); let k = far(x + DX, f); if (k > 0.01) haze({ uC: [x + DX + 0.06, 0.5, -2.2], uSz: [1.2, 1.5], uCol: v3.mad(v3.mul([1, 0.62, 0.30], 0.026 * k * S.lit), [0.3, 0.55, 0.85], 0.004 * k * (1 - S.lit)) }); k = far(x - 5, S.shop * f); if (k > 0.01) haze({ uC: [x - 5.0, 0.35, -2.4], uSz: [2.0, 1.7], uCol: v3.mul([1, 0.66, 0.36], 0.020 * k) }); k = far(x + 1.86, S.vend * f, ZB); if (k > 0.01) haze({ uC: [x + 1.86, 0.1, VEND[2] + 0.25], uSz: [1.1, 1.35], uCol: v3.mul([0.72, 0.90, 1], 0.012 * k) });
        if (rain > 0.01 && Math.abs(x - e[0]) < 14) { use('drip').set({ ...set, uX0: x }); kit.quads(44); } }
      for (const x of S.lampX || []) { const k = Math.exp(-Math.max(0, Math.abs(x - e[0]) - 6) * S.fog * 0.6) * S.lamps; haze({ uC: [x, 3.45, -5.4], uSz: [1.0, 1.0], uCol: v3.mul([0.034, 0.048, 0.056], k) }); haze({ uC: [x, 1.9, -5.4], uSz: [1.7, 2.3], uCol: v3.mul([0.0095, 0.0135, 0.016], k * smooth(1.2, 4, Math.abs(x - e[0]) + Math.abs(e[2] + 5.4))) }); }
      if (rain > 0.01) { use('rain').set({ ...set }); kit.quads(Math.round(more)); use('splash').set(set); gl.bindVertexArray(null); gl.drawArrays(gl.POINTS, 0, 1100); }
      if (S.exit.a > 0.005) { const x = S.exit.x, d = Math.abs(x - e[0]), c = v3.mul([1, 0.84, 0.62], 0.75 * S.exit.a); haze({ uC: [x, GY + 3.6, -4.9], uRight: [0, 0, 1], uSz: [3.6, 3.6], uCol: v3.mul([1, 0.88, 0.72], 0.805 * S.exit.a) }, 'hExit'); haze({ uC: [x, 0.5, -4.9], uSz: [5.2, 4.2], uCol: v3.mul(c, 0.16 * smooth(0.6, 3, d)) }); }
      for (const f of S.food ? [S.food, ...S.foods] : S.foods) if (f.s > 0.01) for (const q of f.parts) if (q.g.kind === 'glass') { gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); use('hJar').set({ ...kit.U, uM: m4.trs(f.p, f.q, f.s) }); q.mesh.draw(); gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE); }
      if (S.food && S.glow > 0.01) { const c = v3.add(S.food.p, [0, 0.03, 0]); haze({ uC: c, uSz: [0.26, 0.26], uCol: v3.mul([1, 0.74, 0.46], 0.052 * S.glow) }); haze({ uC: c, uSz: [0.80, 0.75], uCol: v3.mul([1, 0.66, 0.38], 0.010 * S.glow) }); }   // 食材浮上來的那一點光
      const F = cam.fwd || [0, 0, 1]; if (S.umbrella > 0.01 && F[1] + (cam.tn || 0.5) > 0.42) { S.lid = mine(); cloths({ ...kit.U }, false); cloth(kit.U, S.lid); gl.depthMask(true); use('out').set({ ...kit.U, tG: kit.lane, tP: tex.atlas, tK: tex.atlas, uM: S.lid }); gl.disable(gl.BLEND); who.ribs.draw(); gl.enable(gl.BLEND); gl.depthMask(false); } else cloths({ ...kit.U }, false);
      gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE);
    },
  };
  // 貓：頭跟著你，偶爾慢慢眨眼；被摸的時候看向牠想帶你去的那扇門
  S.step = (dt) => { layout(); const g = S.gaze || [cam.eye[0] - S.org(cam.eye[0]), cam.eye[1], cam.eye[2]], d = v3.sub(g, hub), y = clamp(Math.atan2(-d[0], -d[2]) * DEG, -78, 78), x = clamp(Math.atan2(d[1], Math.hypot(d[0], d[2])) * DEG, -25, 28); head = quat.slerp(head, ang(x, y), reduced ? 1 : 1 - Math.exp(-dt * 2.4)); blink -= dt; if (blink < 0) blink = 3 + Math.random() * 4; };
  S.debug = () => ({ RF, MV, mv }); S.cat = hub; return S;
}
