/* 配方巷大廳多出來的東西：後門、書店、布告欄、信箱、門牌、水窪、貓。
   牆、地、雨、22 號的門都是第二夜的（js/second/outside.js），這裡用 hall 掛進去。
   座標相同：公尺，地面 y=-1.02，牆面 z=-1.905。站在巷子裡看，+x 在左邊。 */
import { Shape } from '../second/outside.js';
import { v3, quat, m4, clamp, mix, smooth } from '../world.js';
import { T } from './story.js';

const ZW = -1.905, GY = -1.02, TOP = 4.3, DX = 4.84;                      // DX：後門是同一種門，往左搬這麼遠
const BACK = [-0.41 + DX, 0.53 + DX, GY, 1.18], SHOPW = [-5.62, -3.98, -0.30, 1.14], SHOPD = [-6.90, -6.02, GY, 1.14];
export const PUD = [2.05, -4.05, 0.62, 0.66], LAMP = [DX + 0.06, 1.42, -2.28], CORD = [DX - 0.30, 0.62, -2.30], CAT = [-0.40, -0.908, -2.12], PLATE = [0.7425, 0.7575], MAIL = [0.755, 0.40];
const BOARD = [-3.02, -2.22, 0.06, 0.98];
/* 點得到的地方（牆上的長方形） */
export const RECTS = { plate: [0.62, 0.87, 0.68, 0.84], mail: [0.60, 0.91, 0.22, 0.58], back: BACK, second: [-0.41, 0.53, GY, 1.18], board: BOARD, shop: [-7.0, -3.9, GY, 2.1] };
export const MARKS = { back: [4.9, -3.05], second: [0.06, -3.05], board: [-2.62, -3.0], shop: [-4.9, -3.05] };

/* ---------- 著色器 ---------- */
// 後門的玻璃：沒開燈的廚房，只有外面透進來的一點冷光；拉了燈繩就暖起來
const fsBack = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform sampler2D tH;uniform mat4 uM;uniform float uLit;
float blob(vec2 p,vec2 c,vec2 r){vec2 d=(p-c)/r;return smoothstep(1.15,.85,length(d));}
vec3 room(vec2 q){float g=exp(-dot((q-vec2(-.22,.78))*vec2(1.,.8),(q-vec2(-.22,.78))*vec2(1.,.8))*2.2);vec3 c=vec3(.012,.022,.036)+vec3(.085,.165,.250)*g;vec3 w=vec3(.10,.050,.020)+vec3(.95,.52,.22)*exp(-dot(q-vec2(.06,.66),q-vec2(.06,.66))*5.)+vec3(.30,.155,.062)*exp(-dot(q-vec2(.06,.2),q-vec2(.06,.2))*1.6);
 float d=max(max(blob(q,vec2(.06,.93),vec2(.20,.11)),blob(q,vec2(.34,.10),vec2(.19,.15))),max(smoothstep(.05,-.02,q.y)*.9,blob(q,vec2(-.20,.14),vec2(.07,.17))*.8));return mix(c,w,uLit)*mix(1.,.16,d);}
void main(){vec3 D0=normalize(vW-uEye),V=-D0;vec3 h=texture(tH,vU/.150).rgb;vec2 n=h.xy*2.-1.;float t=.95/max(abs(D0.z),.25);vec2 q=(vW+D0*t).xy-vec2(${DX.toFixed(2)},0.);float a=ign(gl_FragCoord.xy+uFr*2.7)*6.2832;vec3 c=vec3(0.);
 for(int i=0;i<5;i++){float an=a+float(i)*2.4;c+=room(q+vec2(-n.x,n.y)*.16+vec2(cos(an),sin(an))*.05*sqrt((float(i)+.5)/5.))*.2;}c*=mix(.75,1.2,h.b);
 vec3 N=normalize(mat3(uM)*vec3(n*.80,-1.)),L;vec3 st=street(vW,L);if(dot(N,V)<0.)N=-N;float F=.04+.96*pow(1.-max(dot(N,V),0.),5.);c=c*(1.-F)+uSky*F*2.+st*(ggx(N,V,L,.16,.05)*1.2+.012);o=vec4(c,coc(vW));}`;
// 書店裡面：一盞燈泡，暖的
const fsShop = (C) => C + `
in vec3 vW,vN;in vec2 vU;in vec4 vC;in float vS;out vec4 o;uniform sampler2D tP;uniform vec3 uSl;uniform float uSk;
void main(){vec3 N=normalize(vN),V=normalize(uEye-vW);if(!gl_FrontFacing)N=-N;int m=int(vS*255.+.5);vec3 alb=pow(vC.rgb,vec3(2.2));if(m==9)alb=pow(texture(tP,vU).rgb,vec3(2.2))*.9;
 if(m==3){vec3 g=texture(tNo,vU*vec2(9.,.55)).rgb;alb*=.6+.8*g.r;}if(m==12){float s=fract(vU.y*5.);alb*=.75+.5*step(.12,s)*step(s,.88);alb=mix(alb,vec3(.55,.38,.16),step(.70,s)*step(s,.76)*step(.4,fract(vU.x*3.7))*.8);}
 vec3 l=uSl-vW;float d2=dot(l,l);l*=inversesqrt(d2);vec3 k=vec3(1.,.66,.36)*uSk/(d2+.10);vec3 c=alb*(k*(max(dot(N,l),0.)*.85+.15)+vec3(.050,.030,.016)*uSk)*vC.a+k*ggx(N,V,l,.42,.04)*.6;if(m==11)c=alb*7.*uSk;o=vec4(c,coc(vW));}`;
// 櫥窗的玻璃：很乾淨，只看得到一點反光和雨珠
const fsGlass = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;
void main(){vec3 V=normalize(uEye-vW),L;vec3 c=vec3(0.);vec2 u=vW.xy*30.,g=floor(u);vec3 h=h3(g);vec2 d=fract(u)-.5-(h.xy-.5)*.5;float R=.05+.15*h.x,l=length(d);vec3 N=vec3(0.,0.,-1.);if(l<R&&h.z<.5){N=normalize(vec3(d/R*.8,-1.));c+=uGs[1]*.10*max(0.,-d.y/R);}
 vec3 st=street(vW,L);float F=.04+.96*pow(1.-max(dot(vec3(0.,0.,-1.),V),0.),5.);c+=uSky*F*2.5+st*ggx(N,V,L,.10,.05);o=vec4(c,0.);}`;

/* ---------- 形狀 ---------- */
const flat = (G, s) => s.mesh(G);
// 面向巷子的一張圖
const face = (s, x0, x1, y0, y1, z, m, c = [1, 1, 1]) => s.quad([x1, y0, z], [x0, y0, z], [x0, y1, z], [x1, y1, z], [0, 0, -1], [[0, 1], [1, 1], [1, 0], [0, 0]], c, m);
const blob = (s, c, r, col, m = 6, tilt = 0) => s.grid(20, 14, (u, v) => { const a = u * 6.28318, b = v * Math.PI, x = Math.cos(a) * Math.sin(b) * r[0], y = Math.cos(b) * r[1], z = Math.sin(a) * Math.sin(b) * r[2], k = Math.cos(tilt), q = Math.sin(tilt); const p = [c[0] + x, c[1] + y * k - z * q, c[2] + y * q + z * k]; p.uv = [u, v]; return p; }, col, m);
const tube = (s, f, r, col, m = 6, n = 24) => s.grid(8, n, (u, v) => { const t = clamp(v), p = f(t), d = v3.norm(v3.sub(f(t + 0.01), f(t - 0.01))), a = u * 6.28318, x = v3.norm(v3.cross(Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], d)), y = v3.cross(d, x), k = typeof r === 'function' ? r(t) : r; const o = v3.mad(v3.mad(p, x, Math.cos(a) * k), y, Math.sin(a) * k); o.uv = [u, v]; return o; }, col, m);

function outside(s, { X0, R, blade }) {
  const WOOD = [0.36, 0.29, 0.235], ROSE = [0.42, 0.30, 0.275], CON = [0.60, 0.59, 0.56], IRON = [0.24, 0.23, 0.22], F = 0.03;
  /* 後門：木框、門檻、壁燈 */
  for (const [a, b, l] of [[[-0.425, -0.905, ZW - 0.028], [-0.338, 1.185, -1.868], 1], [[0.458, -0.905, ZW - 0.028], [0.545, 1.185, -1.868], 1], [[-0.445, 1.103, ZW - 0.034], [0.565, 1.200, -1.868], 0], [[-0.41, -0.912, ZW - 0.012], [0.53, -0.884, -1.86], 0]]) s.box([a[0] + DX, a[1], a[2]], [b[0] + DX, b[1], b[2]], WOOD, 3, { long: l });
  s.box([DX - 0.56, GY, -2.26], [DX + 0.68, -0.908, ZW], CON, 2, { long: 0 });
  s.lathe(LAMP, [[0.030, 0.135], [0.036, 0.095], [0.070, 0.082], [0.175, 0.012], [0.182, 0], [0.172, 0.004], [0.062, 0.070], [0.001, 0.074]], [0.20, 0.33, 0.31], 8, 32);
  tube(s, (t) => { const a = t * 1.571; return [LAMP[0], LAMP[1] + 0.13 + Math.sin(a) * 0.13, mix(LAMP[2], ZW, 1 - Math.cos(a))]; }, 0.013, IRON, 8); s.box([LAMP[0] - 0.05, LAMP[1] + 0.21, ZW - 0.02], [LAMP[0] + 0.05, LAMP[1] + 0.31, ZW], IRON, 8);
  // 後門旁邊：一疊空籃子、掃把
  for (let k = 0; k < 3; k++) { const y = GY + k * 0.20, x = 5.98 + k * 0.012, c = [[0.62, 0.30, 0.20], [0.24, 0.42, 0.50], [0.62, 0.30, 0.20]][k]; for (let j = 0; j < 4; j++) { s.box([x - 0.27, y + j * 0.046, -2.36], [x + 0.27, y + j * 0.046 + 0.030, -2.342], c, 6); s.box([x - 0.27, y + j * 0.046, -2.36], [x - 0.252, y + j * 0.046 + 0.030, -1.98], c, 6); s.box([x + 0.252, y + j * 0.046, -2.36], [x + 0.27, y + j * 0.046 + 0.030, -1.98], c, 6); } s.box([x - 0.26, y, -2.35], [x + 0.26, y + 0.012, -1.99], c, 6); for (const q of [-0.255, 0.255]) s.box([x + q - 0.015, y, -2.364], [x + q + 0.015, y + 0.19, -2.334], c, 6); }
  /* 布告欄：木框、軟木板、小雨遮 */
  const [bx0, bx1, by0, by1] = BOARD; s.box([bx0, by0, ZW - 0.030], [bx1, by1, ZW], [0.50, 0.39, 0.28], 6); for (const [a, b, l] of [[[bx0 - F, by0 - F, ZW - 0.05], [bx0 + 0.01, by1 + F, ZW], 1], [[bx1 - 0.01, by0 - F, ZW - 0.05], [bx1 + F, by1 + F, ZW], 1], [[bx0 - F, by0 - F, ZW - 0.052], [bx1 + F, by0 + 0.01, ZW], 0], [[bx0 - F, by1 - 0.01, ZW - 0.052], [bx1 + F, by1 + F, ZW], 0], [[bx0 - 0.10, by1 + 0.07, ZW - 0.24], [bx1 + 0.10, by1 + 0.095, ZW], 0]]) s.box(a, b, WOOD, 3, { long: l });
  s.lathe([-2.62, by1 + 0.012, ZW - 0.185], [[0.012, 0.055], [0.020, 0.040], [0.052, 0.004], [0.050, 0], [0.001, 0.030]], IRON, 8, 18);
  /* 信箱 */
  const [mx, my] = MAIL; s.box([mx - 0.115, my - 0.14, ZW - 0.125], [mx + 0.115, my + 0.11, ZW], [0.58, 0.17, 0.135], 8); s.box([mx - 0.125, my + 0.105, ZW - 0.140], [mx + 0.125, my + 0.128, ZW], [0.50, 0.14, 0.115], 8); s.box([mx - 0.080, my + 0.048, ZW - 0.128], [mx + 0.080, my + 0.064, ZW - 0.120], [0.05, 0.04, 0.04], 8);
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
  for (const [x, z, k] of [[-3.62, -2.16, 1], [-7.22, -2.18, 1.15]]) { s.lathe([x, GY, z], [[0.001, 0.004], [0.095 * k, 0.004], [0.125 * k, 0.21], [0.138 * k, 0.215], [0.138 * k, 0.25], [0.120 * k, 0.25], [0.112 * k, 0.20], [0.001, 0.20]], [0.50, 0.42, 0.36], 6); for (let i = 0; i < 30; i++) { const a = i * 2.4, r = 0.015 + 0.07 * Math.sqrt(i / 30), q = 0.75 + 0.5 * R(); blade([x + Math.cos(a) * r, GY + 0.19, z + Math.sin(a) * r], (0.28 + 0.26 * R()) * k, 0.050, [Math.cos(a) * 0.5, Math.sin(a) * 0.4], [Math.cos(a) * 0.55, Math.sin(a) * 0.45], [0.34 * q, 0.50 * q, 0.28 * q], true, (R() - 0.5)); } }
  /* 遠處的路燈：兩頭各一支，巷子才看得出有多長 */
  for (const [x, z] of [[11.2, -3.0], [-11.6, -3.0]]) { s.lathe([x, GY, z], [[0.06, 0], [0.045, 3.3]], IRON, 8, 12); tube(s, (t) => [x, GY + 3.3 + Math.sin(t * 1.571) * 0.25, z - (1 - Math.cos(t * 1.571)) * 0.5], 0.03, IRON, 8, 12); s.box([x - 0.11, GY + 3.50, z - 0.85], [x + 0.11, GY + 3.56, z - 0.45], IRON, 8); s.box([x - 0.09, GY + 3.485, z - 0.83], [x + 0.09, GY + 3.50, z - 0.47], [0.86, 0.95, 1.0], 11); }
  // 二樓幾扇沒睡的窗
  for (const [x, w, c] of [[8.3, 0.8, [0.42, 0.30, 0.16]], [-8.6, 0.9, [0.17, 0.24, 0.32]], [2.5, 0.9, [0.14, 0.20, 0.27]], [-3.0, 0.8, [0.36, 0.25, 0.13]]]) { s.wall(x - w / 2, x + w / 2, 2.95, 3.75, ZW - 0.012, c, 11); for (const k of [-0.5, 0, 0.5]) s.box([x + k * w - 0.02, 2.93, ZW - 0.035], [x + k * w + 0.02, 3.77, ZW], [0.30, 0.31, 0.30], 8); s.box([x - w / 2 - 0.03, 2.90, ZW - 0.05], [x + w / 2 + 0.03, 2.95, ZW], CON, 2, { long: 0 }); s.box([x - w / 2 - 0.02, 3.75, ZW - 0.035], [x + w / 2 + 0.02, 3.79, ZW], [0.30, 0.31, 0.30], 8); }
}

function shopRoom(G, R) {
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
  for (const [x, c, h] of [[-4.24, [0.70, 0.48, 0.20], 0.17], [-4.10, [0.62, 0.26, 0.20], 0.13], [-4.36, [0.46, 0.50, 0.34], 0.12]]) { s.lathe([x, Y, -1.58], [[0.001, 0.001], [0.050, 0.001], [0.052, h - 0.02], [0.040, h], [0.001, h]], c, 6, 20); s.lathe([x, Y + h, -1.58], [[0.043, 0], [0.043, 0.022], [0.001, 0.023]], [0.44, 0.30, 0.20], 3, 20); }
  // 燈
  const L = [-4.86, 0.80, -1.28]; tube(s, (t) => [L[0], mix(L[1] + 0.05, y1, t), L[2]], 0.004, [0.1, 0.1, 0.1], 6, 4); s.lathe([L[0], L[1], L[2]], [[0.020, 0.13], [0.040, 0.11], [0.150, 0.03], [0.148, 0.026], [0.03, 0.10]], [0.60, 0.33, 0.30], 6, 28); blob(s, L, [0.032, 0.040, 0.032], [1, 0.78, 0.48], 11);
  return { mesh: flat(G, s), light: [L[0], L[1] - 0.03, L[2]] };
}

function catMeshes(G) {
  const FUR = [0.150, 0.135, 0.130], CREAM = [0.52, 0.47, 0.41], b = new Shape(), h = new Shape();
  b.lathe([0, 0, 0.02], [[0.001, 0.001], [0.082, 0.004], [0.094, 0.040], [0.088, 0.090], [0.070, 0.140], [0.052, 0.180], [0.042, 0.206], [0.001, 0.214]], FUR, 6, 26); blob(b, [0, 0.118, -0.034], [0.034, 0.050, 0.030], CREAM, 6, 0.15); for (const q of [-1, 1]) { tube(b, (t) => [q * mix(0.030, 0.026, t), mix(0.125, 0.010, t), mix(-0.032, -0.064, t)], (t) => mix(0.021, 0.015, t), FUR, 6, 12); blob(b, [q * 0.027, 0.011, -0.074], [0.017, 0.011, 0.022], CREAM); blob(b, [q * 0.066, 0.042, -0.004], [0.036, 0.046, 0.056], FUR); }
  tube(b, (t) => { const a = 0.6 + t * 2.9; return [Math.cos(a) * 0.108, 0.016 + 0.006 * Math.sin(t * 9), 0.018 - Math.sin(a) * 0.112 + 0.03 * t]; }, (t) => 0.017 * (1 - 0.35 * t ** 4), FUR, 6, 30);
  blob(h, [0, 0, 0], [0.056, 0.046, 0.048], FUR); blob(h, [0, -0.015, -0.036], [0.024, 0.017, 0.018], CREAM); blob(h, [0, -0.006, -0.053], [0.0058, 0.0042, 0.0045], [0.60, 0.34, 0.32]);
  for (const q of [-1, 1]) { h.grid(10, 1, (u, v) => { const a = u * 6.28318, k = 1 - v; const p = [q * (0.030 + 0.009 * v) + Math.cos(a) * 0.020 * k, 0.026 + 0.050 * v, 0.002 + Math.sin(a) * 0.011 * k]; p.uv = [u, v]; return p; }, FUR, 6); blob(h, [q * 0.0215, 0.003, -0.0412], [0.0098, 0.0078, 0.0062], [0.40, 0.33, 0.13], 11); blob(h, [q * 0.0217, 0.003, -0.0466], [0.0030, 0.0066, 0.0018], [0.02, 0.02, 0.02], 6); for (let i = 0; i < 3; i++) tube(h, (t) => [q * mix(0.014, 0.070, t), -0.014 + (i - 1) * 0.010 * t, -0.046 + 0.018 * t], 0.0006, [0.80, 0.78, 0.74], 6, 3); }
  return { body: flat(G, b), head: flat(G, h) };
}

/* ---------- 組起來 ---------- */
export function createStreet(W, { HAND, reduced }) {
  const { G, use, M, T: tx, nodes, cam, st } = W, { gl } = G;
  const S = { lit: 0, card: 0, mark: 1, plate: 0, open: 0, shop: 1, look: [0, 0], hall: null, away: 0 };
  const paint = (w, h, f, o) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return G.texImage(c, { wrap: false, ...o }); };
  const serif = '"Noto Serif TC",serif', sans = '"Noto Sans TC",sans-serif', at = (x, y = 0, z = 0) => m4.trs([x, y, z], [0, 0, 0, 1], 1); let tex = {}, mesh = {}, room = null, U = null;

  function textures() {
    const old = (x, w, h, n = 260) => { for (let i = 0; i < n; i++) { x.fillStyle = `rgba(${i % 3 ? '30,20,14' : '190,196,186'},${0.05 + (i * 37 % 10) / 90})`; x.fillRect((i * 7919) % w, (i * 104729) % h, 2 + i % 9, 1 + i % 4); } };
    const plate = (f) => paint(512, 288, (x, w, h) => { x.fillStyle = '#12544c'; x.fillRect(0, 0, w, h); x.strokeStyle = 'rgba(240,244,236,.92)'; x.lineWidth = 7; x.strokeRect(14, 14, w - 28, h - 28); x.fillStyle = '#eef1e8'; x.textAlign = 'center'; x.textBaseline = 'middle'; f(x, w, h); old(x, w, h); });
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

  const doorM = () => { const q = quat.euler(0, S.open, 0), h = [0, 0, -0.021]; return m4.trs(v3.add([-0.343 + DX, 0, -1.8], v3.sub(h, quat.rot(q, h))), q, 1); };
  const kelly = m4.trs([0.751, 0.045, -0.021], quat.euler(0, 180, 0), 1), hub = [CAT[0], CAT[1] + 0.236, CAT[2] - 0.012]; let blink = 3;
  let head = quat.id();

  S.hall = {
    walls: (a, b) => [[a, BACK[0], GY, TOP], [BACK[0], BACK[1], BACK[3], TOP], [BACK[1], b, GY, TOP], [SHOPW[1], -1.285, GY, TOP], [SHOPW[0], SHOPW[1], GY, SHOPW[2]], [SHOPW[0], SHOPW[1], SHOPW[3], TOP], [SHOPD[1], SHOPW[0], GY, TOP], [SHOPD[0], SHOPD[1], SHOPD[3], TOP], [-19.99, SHOPD[0], GY, TOP]],
    programs(prog, C, VS) { C = '#define HALL 1\n' + C; prog('hBack', VS, fsBack(C)); prog('hShop', VS, fsShop(C)); prog('hGlass', VS, fsGlass(C)); },
    build(s, o) {
      outside(s, o); textures(); room = shopRoom(G, o.R); mesh.cat = catMeshes(G); const one = (f) => { const q = new Shape(); f(q); return q.mesh(G); };
      mesh.front = one((q) => { face(q, -0.1025, 0.1025, -0.0575, 0.0575, -0.0015, 9); }); mesh.rear = one((q) => q.quad([-0.1025, -0.0575, 0.0015], [0.1025, -0.0575, 0.0015], [0.1025, 0.0575, 0.0015], [-0.1025, 0.0575, 0.0015], [0, 0, 1], [[0, 1], [1, 1], [1, 0], [0, 0]], [1, 1, 1], 9));
      mesh.sign = one((q) => face(q, -6.22, -4.58, 1.70, 2.04, ZW - 0.117, 13)); mesh.notes = one((q) => face(q, BOARD[0] + 0.03, BOARD[1] - 0.03, BOARD[2] + 0.03, BOARD[3] - 0.03, ZW - 0.032, 10));
      mesh.bulb = one((q) => blob(q, [LAMP[0], LAMP[1] + 0.035, LAMP[2]], [0.032, 0.036, 0.032], [1, 0.80, 0.52], 11)); mesh.cord = one((q) => { tube(q, (t) => [LAMP[0] - 0.13 - 0.23 * t, mix(LAMP[1] + 0.02, LAMP[1] - 0.05, Math.sin(t * 3.14)) , LAMP[2]], 0.0025, [0.75, 0.70, 0.62], 6, 10); tube(q, (t) => [CORD[0], mix(CORD[1] + 0.05, LAMP[1] + 0.02, t), CORD[2]], 0.0025, [0.80, 0.75, 0.66], 6, 4); blob(q, CORD, [0.017, 0.040, 0.017], [0.86, 0.76, 0.58], 6); });
      const wp = (r, z) => G.mesh({ P: new Float32Array([r[0], r[2], z, r[1], r[2], z, r[1], r[3], z, r[0], r[3], z]), N: new Float32Array([0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1]), U: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), I: new Uint16Array([0, 1, 2, 0, 2, 3]) }); mesh.win = wp(SHOPW, ZW + 0.005); mesh.dgl = wp([SHOPD[0] + 0.09, SHOPD[1] - 0.09, -0.42, 1.05], -1.88); S.paintCard(22, { name: T.gadgets.plate.back[1] });
    },
    // 22 號離畫面很遠的時候，玻璃裡的廚房就不用畫
    near: () => { const a = [[-1.3, 0], [0.6, 0], [0.06, 1.1], [0.06, -1]].map((p) => m4.pt(cam.vp, [p[0], p[1], ZW])); return Math.abs(cam.eye[0] + 0.3) < 3.2 || a.some((p) => p[3] > 0 && Math.abs(p[0]) < 1.25); },
    uniforms: () => { const cold = v3.mul([0.30, 0.55, 0.85], 0.30 * (1 - S.lit)), warm = v3.mul([1, 0.62, 0.30], 1.9 * S.lit), sh = v3.mul([1, 0.66, 0.36], 1.75 * S.shop), lb = v3.mul([1, 0.68, 0.38], 0.85 * S.lit), mk = Object.values(MARKS).flatMap(([x, z], i) => [x, z, 0.30, (S.away === i + 1 ? 0 : 0.10) * S.mark * (0.75 + 0.25 * Math.sin(st.t * 1.4 + i))]);
      return (U = { uRs: new Float32Array([DX - 0.235, DX + 0.355, 0.006, 1.002, ...SHOPW, SHOPD[0] + 0.09, SHOPD[1] - 0.09, -0.42, 1.05]), uGs: new Float32Array([...v3.add(cold, warm), ...sh, ...v3.mul(sh, 0.75)]), uLb: new Float32Array([LAMP[0], LAMP[1] + 0.02, LAMP[2], -2.62, 1.00, ZW - 0.185]), uLbC: new Float32Array([...lb, 0.20, 0.125, 0.062]), uMk: new Float32Array([...mk, 0, 0, 0, 0]), uPud: PUD, uCard: S.card, tC: tex.card, uLit: S.lit }); },
    draw({ U: u, parts, lane }) {
      const D = doorM(); parts(nodes.door, D); parts(nodes.knob, m4.mul(D, kelly));
      const p = use('out'), put = (m, k = at(0), o = {}) => { p.set({ uM: k, tP: tex.front, tK: tex.notes, ...o }); m.draw(); }; p.set({ ...u, tG: lane });
      put(mesh.sign, at(0), { tP: tex.sign }); put(mesh.notes); if (S.lit > 0.05) put(mesh.bulb); put(mesh.cord, m4.trs([0, S.pull || 0, 0], [0, 0, 0, 1], 1));
      const a = S.plate, k = m4.trs([PLATE[0], PLATE[1], ZW - 0.012 - 0.11 * Math.abs(Math.sin(a * Math.PI / 180))], quat.euler(0, a, 0), 1); put(mesh.front, k); put(mesh.rear, k, { tP: tex.rear });
      put(mesh.cat.body, m4.trs(CAT, quat.euler(0, 14, 0), [1, 1 + 0.008 * Math.sin(st.t * 1.9), 1])); put(mesh.cat.head, m4.trs([hub[0], hub[1] + 0.0015 * Math.sin(st.t * 1.9), hub[2]], head, 1));
      const q = use('hShop'); q.set({ ...u, uM: at(0), tP: tex.book, uSl: room.light, uSk: 0.62 * S.shop }); room.mesh.draw();
    },
    panes(u) { const D = doorM(), p = use('hBack'); p.set({ ...u, tH: tx.hai, uM: D }); M.glass.draw(); },
    last(set, haze) {
      const g = use('hGlass'); g.set({ ...set, uM: at(0) }); mesh.win.draw(); mesh.dgl.draw();
      const far = (x, a) => smooth(2.2, 5, Math.hypot(cam.eye[0] - x, cam.eye[2] - ZW)) * a; let k = far(DX, 1); if (k > 0.01) haze({ uC: [DX + 0.06, 0.5, -2.2], uSz: [1.2, 1.5], uCol: v3.mad(v3.mul([1, 0.62, 0.30], 0.026 * k * S.lit), [0.3, 0.55, 0.85], 0.004 * k * (1 - S.lit)) }); k = far(-5, S.shop); if (k > 0.01) haze({ uC: [-5.0, 0.35, -2.4], uSz: [2.0, 1.7], uCol: v3.mul([1, 0.66, 0.36], 0.020 * k) });
      for (const x of [11.2, -11.6]) { haze({ uC: [x, GY + 3.3, -3.65], uSz: [1.1, 1.1], uCol: [0.030, 0.043, 0.050] }); haze({ uC: [x, GY + 1.8, -3.6], uSz: [1.6, 2.0], uCol: [0.010, 0.015, 0.018] }); }
    },
  };
  // 貓：頭跟著你，偶爾慢慢眨眼；被摸的時候看向牠想帶你去的那扇門
  S.step = (dt) => { const g = S.gaze || cam.eye, d = v3.sub(g, hub), y = clamp(Math.atan2(-d[0], -d[2]) * 57.3, -78, 78), x = clamp(Math.atan2(d[1], Math.hypot(d[0], d[2])) * 57.3, -25, 28); head = quat.slerp(head, quat.euler(x, y, 0), reduced ? 1 : 1 - Math.exp(-dt * 2.4)); blink -= dt; if (blink < 0) blink = 3 + Math.random() * 4; };
  S.cat = hub; return S;
}
