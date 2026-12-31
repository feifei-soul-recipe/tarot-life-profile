/* 配方巷大廳的街景：後門、書店、布告欄、信箱、門牌、水窪、貓，加上對面那排房子（back.js）。
   牆、地、雨、22 號的門都是第二夜的（js/second/outside.js），這裡用 hall 掛進去。
   巷子會繞回來：有門的那一段（十六公尺）左右各重複一次，中間接空的巷子。玩家離哪一段近，那一段就是原點。
   座標：公尺，地面 y=-1.02，我們這一側的牆 z=-1.905，對面 z=-7.9。面向 22 號站著，+x 在左邊。 */
import { Shape, FS_OUT } from '../second/outside.js';
import { v3, quat, m4, clamp, mix, smooth } from '../world.js';
import { T } from './story.js';
import { ZW, ZB, GY, TOP, M0, M1, UNIT, face, blob, tube, rod } from './shape.js';
import { paintSigns } from './signs.js';
import { createInk, pins } from './ink.js';
import { createProps } from './props.js';
import { walker, HIP } from './gait.js';
import { buildBack, buildBlank, upper, UPS, HIGH, HOLES, NOOKS, VEND, DISPLAY, DIALC, METER, LOST, NET, PARCEL, STOOL, SACK, MIR, PHONE, RICE } from './back.js';

const BASE = './assets/', DX = 4.84, MAIN = M1 - M0;                                           // DX：後門是同一種門，往左搬這麼遠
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
// 書店裡面：書架、書、罐子的光和影子都先算好在貼圖裡，這裡只加一點跟著眼睛動的亮。透明度放的是有多光滑
const fsRoom = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;${FOGGED}uniform sampler2D tA;uniform vec3 uSl;uniform float uSk;
void main(){gO=org(vW.x);vec4 a=texture(tA,vU);vec3 N=normalize(vN),V=normalize(uEye-vW),l=uSl-LOC(vW);if(dot(N,V)<0.)N=-N;float d2=dot(l,l);l*=inversesqrt(d2);vec3 c=a.rgb*uSk*ROOM+vec3(1.,.66,.36)*uSk*.55/(d2+.10)*ggx(N,V,l,mix(.62,.14,a.a),.04)*a.a*a.a;o=vec4(fogged(c),coc(vW));}`.replace('ROOM', '1.15');
/* 亮著的窗裡面的房間（models/rooms.py）：光和影子都算好了，透明度放的是有多亮。整間都是隔著玻璃看到的，所以順便算視線穿過玻璃的哪裡：
   雨珠、霧氣、玻璃上的反光都畫在那裡。uWin：窗洞下緣正中間、朝哪一邊；uSz：半寬、高；uIn：房間載好了多少，還沒好之前是拉起來的窗簾；uDew：玻璃上的霧氣 */
const fsNook = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;${FOGGED}uniform sampler2D tA;uniform vec4 uWin;uniform vec2 uSz;uniform vec3 uGl,uCr;uniform float uIn,uDew,uFine;
void main(){vec3 D=vW-uEye,W=uEye+D*((uWin.z-uEye.z)/D.z);vec2 w=W.xy,q=w-uWin.xy;if(w.x<uCut.x||w.x>uCut.y)discard;gO=org(vW.x);vec3 V=-normalize(D),N=vec3(0.,0.,uWin.w),L,P=vec3(LOC(vec3(w.x,0.,0.)).x,w.y,uWin.z);
 vec4 a=texture(tA,vU);vec3 c=a.rgb*(1.+a.a*8.)*uGl;float f=.5+.5*sin(q.x*46.+sin(q.x*17.)*1.7);vec3 k=uCr*(.34+.66*f*f)*mix(.72,1.12,clamp(q.y/uSz.y,0.,1.));c=mix(k,c,uIn);
 float n=texture(tNo,q*.9).r,e=smoothstep(.30,-.02,q.y+(n-.5)*.22-.06*sin(q.x*5.+n*6.))*uDew;c=mix(c,uCr*.62,e*.78);
 float px=length(fwidth(q)),z=0.;vec3 b=vec3(0.);if(uFine>.5)for(int i=0;i<2;i++){float s=i==0?24.:57.;vec2 u=q*s+float(i)*7.3+uWin.xy,g=floor(u);vec3 h=h3(g+float(i)*31.);vec2 d=fract(u)-.5-(h.xy-.5)*.55;d.x+=.05*sin(d.y*9.+h.x*20.);d.y*=d.y>0.?.80:1.12;float R=(i==0?.05+.15*h.x*h.x:.06+.12*h.y),l=length(d)/R,r=px*s/R;if(h.z>(i==0?.34:.46)||r>1.4)continue;float m=smoothstep(1.+r*.5,1.-r*.5,l);if(m<=0.)continue;
  vec2 v=d/R;vec3 t=uCr*mix(.10,1.05,smoothstep(.55,-.85,v.y))*mix(.35,1.,sqrt(max(0.,1.-min(dot(v,v),1.))))+uSky*2.*smoothstep(.34,.10,length(v-vec2(-.32,.42)));b=mix(b,t,m);z=mix(z,.80,m);N=normalize(vec3(v*.75*m,N.z));}
 c=mix(c,b,z);vec3 st=street(P,L);float F=.04+.96*pow(1.-max(dot(vec3(0.,0.,uWin.w),V),0.),5.);c=c*(1.-F*.8)+mix(uMist.rgb,uSky,.45)*F*1.3+st*ggx(N,V,L,.10,.05)*.8;o=vec4(mix(uMist.rgb,c,exp(-max(0.,length(W-uEye)-5.5)*uMist.w)),coc(W));}`;
// 翻開的手冊（字會換）和燈泡
const fsShop = (C) => C + `
in vec3 vW,vN;in vec2 vU;in vec4 vC;in float vS;out vec4 o;${FOGGED}uniform sampler2D tP;uniform vec3 uSl;uniform float uSk;
void main(){gO=org(vW.x);vec3 N=normalize(vN),V=normalize(uEye-vW),Ng=cross(dFdx(vW),dFdy(vW));if(dot(Ng,V)<0.)Ng=-Ng;if(dot(N,Ng)<0.)N=-N;int m=int(vS*255.+.5);vec4 C=clamp(vC,0.,1.);vec3 alb=pow(C.rgb,vec3(2.2));if(m==9)alb=pow(texture(tP,tu(vU)).rgb,vec3(2.2))*.9;
 vec3 l=uSl-LOC(vW);float d2=dot(l,l);l*=inversesqrt(d2);vec3 k=vec3(1.,.66,.36)*uSk/(d2+.10);vec3 c=alb*(k*(max(dot(N,l),0.)*.85+.15)+vec3(.050,.030,.016)*uSk)*C.a+k*ggx(N,V,l,.42,.04)*.6;if(m==11)c=alb*7.*uSk;o=vec4(fogged(c),coc(vW));}`;
// 櫥窗的玻璃：很乾淨，只有一點反光和雨珠。雨珠裡看到的是顛倒的店裡：下半亮、上半暗，邊邊一圈黑，左上角一點路燈
const fsGlass = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;
void main(){gO=org(vW.x);vec3 W0=LOC(vW),V=normalize(uEye-vW),L;vec3 c=vec3(0.),N=vec3(0.,0.,-1.);float al=0.,px=length(fwidth(W0.xy));
 for(int k=0;k<2;k++){float s=k==0?26.:61.;vec2 u=W0.xy*s+float(k)*7.3,g=floor(u);vec3 h=h3(g+float(k)*31.);vec2 d=fract(u)-.5-(h.xy-.5)*.55;d.x+=.05*sin(d.y*9.+h.x*20.);d.y*=d.y>0.?.80:1.12;float R=(k==0?.05+.17*h.x*h.x:.06+.13*h.y),l=length(d)/R,e=px*s/R;if(h.z>(k==0?.42:.55)||e>1.4)continue;float m=smoothstep(1.+e*.5,1.-e*.5,l);if(m<=0.)continue;
  vec2 q=d/R;float z=sqrt(max(0.,1.-min(dot(q,q),1.)));vec3 in_=uGs[1]*mix(.010,.085,smoothstep(.55,-.85,q.y))*mix(.25,1.,z);in_+=(uGs[1]*.10+uSky*3.)*smoothstep(.34,.10,length(q-vec2(-.32,.42)));c=mix(c,in_,m);al=mix(al,.62+.25*(1.-z),m);N=normalize(vec3(q*.75*m,-1.));}
 vec3 st=street(W0,L);float F=.04+.96*pow(1.-max(dot(vec3(0.,0.,-1.),V),0.),5.);c+=mix(uMist.rgb,uSky,.35)*F*1.4+st*ggx(N,V,L,.10,.05);float fg=exp(-max(0.,length(vW-uEye)-5.5)*uMist.w);o=vec4(c*fg,al*fg);}`;
// 天空：雲的底下有一點城市的光。霧的顏色跟它接得起來
const FS_SKY = `
in vec2 vU;out vec4 o;uniform vec3 uF,uX,uY,uZen;uniform sampler2D tNo;uniform vec4 uMist;uniform float uT;
void main(){vec3 d=normalize(uF+uX*(vU.x*2.-1.)+uY*(vU.y*2.-1.));float h=max(d.y,0.);vec2 q=d.xz/(h+.22);float n=texture(tNo,q*.055+uT*.0016).r*.62+texture(tNo,q*.14-uT*.0022).g*.38;o=vec4(mix(uMist.rgb,uMist.rgb*.55+uZen*(.25+1.5*n*n),smoothstep(0.,.45,h)),1.);}`;
const VS_SKY = 'out vec2 vU;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vU=p*.5+.5;gl_Position=vec4(p,.999999,1.);}';
// 透明的傘布：雨珠（貼圖）、一圈白邊，隔著它還看得到後面；反光是巷子的樣子
const fsCloth = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform float uOnly,uOff;uniform mat4 uM;uniform sampler2D tDr;
void main(){if(uOnly>.5){o=vec4(0.,0.,0.,coc(vW));return;}gO=org(vW.x);vec3 P=LOC(vW),V=normalize(uEye-vW),N=normalize(vN),L;if(dot(N,V)<0.)N=-N;float rr=vU.y,an=vU.x*6.28318,t=fract(vU.x*8.),wr=sin(t*3.14159);vec3 X=normalize(uM[0].xyz),Z=normalize(uM[2].xyz);
 vec3 dr=texture(tDr,vec2(cos(an),sin(an))*rr*1.244).rgb;vec2 n=(dr.xy*2.-1.)*step(uRain,2.);n+=vec2(cos(an+1.57),sin(an+1.57))*(texture(tNo,vec2(vU.x*8.+floor(vU.x*8.)*.37,rr*.22)).r-.5)*.16*rr;vec3 M=normalize(N+(X*n.x+Z*n.y)*.85);
 vec3 st=street(P,L);if(uLbC[4].g>.0005){vec3 q=uLb[4].xyz-vW;st+=uLbC[4]*.5/max(dot(q,q),.05);}float nv=max(dot(M,V),0.),F=.05+.95*pow(1.-nv,4.5),w=dr.b,rim=smoothstep(.955,.985,rr),seam=smoothstep(.030,.012,min(t,1.-t));
 vec3 R=reflect(-V,M),k=around(P,R,.10)*F*1.5+uSky*(.30+1.2*F),tr=refract(-V,-M,.75);k+=st*(.020+.10*pow(max(dot(-V,L),0.),6.))+st*(ggx(M,V,L,.16,.05)+ggx(-M,V,L,.22,.05))*.55;k+=(st*.62*pow(max(dot(normalize(-V+M*.5),L),0.),7.)+uSky*1.6)*w*.55;
 float a=.045+.30*F+.10*w;a=mix(a,.60,rim);a=max(a,seam*.22);k+=(st*.20+uSky)*rim+(st*.05+uSky*.5)*seam;o=vec4(k,a)*(1.-uOff);}`;
/* 走路的人（怎麼走在 gait.js）：腿從髖、膝、踝、腳尖彎；骨盆、上半身、頭各轉各的，中間慢慢帶過去；大衣的下襬跟著腿擺，垂著的那隻手從肩膀和手肘擺。
   原點在兩腳中間的地上，臉朝 +z。uWk：腿是（腳掌要扳平多少, 0, 0, 1）；身體是（下襬扭多少, 肩膀擺多少, 手肘彎多少, 手臂往外開多少；圍巾和頭髮是 -1）。uTw：骨盆、上半身、頭，各比下面那一節多轉多少（弧度） */
const VS_MAN = `
in vec3 aP;in vec3 aN;in vec2 aU;in vec4 aC;in float aS;in vec2 aL;uniform mat4 uM,uVP;uniform vec4 uLeg,uWk;uniform vec3 uTw[3];out vec3 vW,vN;out vec2 vU,vL;out vec4 vC;out float vS;
#ifdef COAT
out vec3 vB;                                                                          // 從哪一邊看得到外面：烘好存在頂點的顏色裡
#endif
void bend(inout vec3 p,inout vec3 n,vec2 c,float a){float s=sin(a),k=cos(a);vec2 q=p.yz-c;p.yz=c+vec2(q.x*k-q.y*s,q.x*s+q.y*k);n.yz=vec2(n.y*k-n.z*s,n.y*s+n.z*k);}
void lean(inout vec3 p,inout vec3 n,vec2 c,float a){float s=sin(a),k=cos(a);vec2 q=p.xy-c;p.xy=c+vec2(q.x*k-q.y*s,q.x*s+q.y*k);n.xy=vec2(n.x*k-n.y*s,n.x*s+n.y*k);}
void turn(inout vec3 p,inout vec3 n,vec3 c,vec3 r){float a=length(r);if(a<1e-5)return;vec3 k=r/a;float s=sin(a),t=1.-cos(a);p-=c;p+=cross(k,p)*s+cross(k,cross(k,p))*t+c;n+=cross(k,n)*s+cross(k,cross(k,n))*t;}
// 大衣的下襬像門簾：從腰掛下來，被腿頂到的那一片整片盪出去，布的長度不變。a 是右後、右前、左後、左前各盪開多少；q 是還沒動之前的位置
void swing(inout vec3 p,inout vec3 n,vec4 a,vec3 q){float d=.90-q.y;if(d<=0.||aL.x>.01)return;float t=min(d/.18,1.),h=.18*t*t*t*(1.-.5*t)+max(d-.18,0.),x=abs(q.x);vec3 r=clamp(vec3((q.x+.040)/.085,(.09-q.z)/.18,(x-.14)/.12),0.,1.),m=r*r*(3.-2.*r),g=6.*r*(1.-r)/vec3(.085,.18,.12);
 float k=mix(a.z,a.x,m.x),f=mix(a.w,a.y,m.x),e=1.-.5*m.z,o=f*(1.-m.y)-k*m.y,w=sin(o*e),c=cos(o*e),fx=h*c*(((a.y-a.w)*(1.-m.y)-(a.x-a.z)*m.y)*g.x*e-o*.5*g.z*sign(q.x)),fz=1.+h*c*(f+k)*g.y*e;
 p.z+=w*h;p.y+=(1.-c)*h;p.x*=1.-.9*(1.-c)*min(h/.3,1.);n.yz=vec2(n.y*c+n.z*w,n.z*c-n.y*w);n=normalize(vec3(n.x*fz-n.z*fx,n.y*fz,n.z));}
void main(){vec3 p=aP,n=aN;
 if(uWk.w>.5){float th=.16*smoothstep(.36,.45,p.y);p.x*=1.-th;p.z=mix(p.z,-.016,th);bend(p,n,vec2(.055,.112),uLeg.w*smoothstep(.098,.128,p.z)*smoothstep(.09,.05,p.y));lean(p,n,vec2(0.,.088),-uWk.x*smoothstep(.150,.085,aP.y));
  bend(p,n,vec2(.088,-.012),uLeg.z*smoothstep(.150,.085,aP.y));bend(p,n,vec2(.462,-.004),uLeg.y*smoothstep(.535,.390,aP.y));bend(p,n,vec2(.880,.0),uLeg.x);}
 else{float w=clamp((.93-p.y)/.56,0.,1.),c=smoothstep(.95,1.28,p.y);w*=w;p.z-=uWk.x*p.x*w;p.x+=uWk.x*p.z*w;swing(p,n,uLeg,aP);bend(p,n,vec2(1.075,-.012),uWk.z*smoothstep(1.125,1.02,aP.y)*aL.x);bend(p,n,vec2(1.330,-.030),uWk.y*aL.x);lean(p,n,vec2(.165,1.330),max(uWk.w,0.)*aL.x);
#ifdef COAT
  c=max(c,max(smoothstep(0.,.5,aL.x),aL.y));vB=mat3(uM)*((aC.rgb*255.-128.)/127.);     // 大衣自己記著哪裡是袖子
#else
  if(uWk.w>-.5)c=max(max(c,smoothstep(0.,.5,aL.x)),max(smoothstep(.165,.180,-aP.x)*smoothstep(.97,1.01,aP.y),smoothstep(.172,.180,aP.z)*step(.9,aP.y)));     // 兩隻手都跟著肩膀走
#endif
  turn(p,n,vec3(0.,1.45,.03),uTw[2]*smoothstep(1.42,1.50,aP.y));turn(p,n,vec3(0.,1.,0.),uTw[1]*c);turn(p,n,vec3(0.,.88,0.),uTw[0]*smoothstep(.50,.88,aP.y));}
 vec4 w=uM*vec4(p,1.);vW=w.xyz;vN=mat3(uM)*n;vU=aU;vC=aC;vS=aS;vL=vec2(0.);gl_Position=uVP*w;}`;
// 毛：同一個形狀往外疊很多層，每一層只留下還夠長的那幾根。aS 是毛長（1 = 兩公分），aL 是毛順著哪個方向倒
const VS_FUR = `
in vec3 aP;in vec3 aN;in vec2 aU;in vec4 aC;in float aS;in vec2 aL;uniform mat4 uM,uVP;uniform float uLay;out vec3 vW,vN,vG;out vec2 vU;out vec4 vC;out float vH,vS;
vec3 oct(vec2 e){e=e*2.-1.;vec3 v=vec3(e,1.-abs(e.x)-abs(e.y));if(v.z<0.)v.xy=(1.-abs(v.yx))*vec2(v.x<0.?-1.:1.,v.y<0.?-1.:1.);return normalize(v);}
void main(){float h=float(gl_InstanceID)/max(uLay-1.,1.),l=aS*.020;vec3 g=oct(aL),p=aP+(aN*(h*.80-.28*h*h)+g*(h*.42+h*h*.50))*l;vec4 w=uM*vec4(p,1.);vW=w.xyz;vN=mat3(uM)*aN;vG=mat3(uM)*(aN*(.80-.56*h)+g*(.42+h));vU=aU;vC=aC;vH=h;vS=aS;gl_Position=uVP*w;}`;
const fsFur = (C) => C + `
in vec3 vW,vN,vG;in vec2 vU;in vec4 vC;in float vH,vS;out vec4 o;${FOGGED}uniform sampler2D tFu;uniform float uLay;
void main(){gO=org(vW.x);vec4 C=clamp(vC,0.,1.);float lS=clamp(vS,0.,1.);vec3 P=LOC(vW),V=normalize(uEye-vW),N=normalize(vN),L;if(dot(N,V)<0.)N=-N;vec3 f=texture(tFu,vU).rgb;float sk=smoothstep(.10,.03,lS),nv=max(dot(N,V),0.);
 if(vH>0.&&(lS<.012||f.r*(.80+.45*f.b)<vH*(.98+.17*vH)-.06*(1.-nv)))discard;
 vec3 T=normalize(vG),alb=pow(C.rgb*2.,vec3(2.2))*mix(.62+.76*f.g,1.,sk);float d=mix(.34+.66*vH*(1.-.22*vH*vH),1.,sk),ao=C.a*d;alb=mix(alb,alb*alb*.8+alb*.35,(1.-vH)*.5*(1.-sk));vec3 sp;
 vec3 e=warm(P,N,V,.62,.04,ao,sp),st=street(P,L);float nl=dot(N,L),w=max((nl+.35)/1.35,0.);vec3 H=normalize(L+V);float th=dot(T,H),ks=sqrt(max(0.,1.-th*th)),rim=pow(1.-nv,3.)*(1.-sk);
 vec3 c=alb*(uSky*(.60+.40*N.y)*ao*2.6+st*w*ao*1.2+e*1.3)+sp*mix(.45,.7,sk)+st*(pow(ks,38.)*.050+pow(ks,9.)*.022)*smoothstep(-.2,.4,nl)*ao;c+=uSky*(pow(max(0.,dot(T,normalize(cross(cross(T,V),T)))),2.)*.0+.045*pow(ks,3.))*ao*vH;c+=(uSky*.80+st*.09+e*.16)*rim*vH*(.30+alb*2.);o=vec4(fogged(c),coc(vW));}`;
// 眼睛：虹膜往裡凹、夜裡瞳孔放得很大，外面一層亮亮的水
const fsEye = (C) => C + `
in vec3 vW,vN;in vec2 vL;in vec4 vC;out vec4 o;${FOGGED}uniform float uPu;uniform vec3 uFw;
void main(){gO=org(vW.x);vec3 P=LOC(vW),V=normalize(uEye-vW),N=normalize(vN),L;if(dot(N,V)<0.)N=-N;vec2 q=(vec2(vL.x,1.-vL.y)-.5)*2.*1.8;vec3 X=normalize(cross(vec3(0.,1.,0.),uFw)),Y=cross(uFw,X),R=refract(-V,N,.76);float k=.30*smoothstep(1.,.2,length(q));q+=vec2(dot(R,X),-dot(R,Y))*k*vec2(1.,-1.)*.5;
 float r=length(q),a=atan(q.y,q.x),pu=length(q*vec2(1./uPu,.92)),ir=1.-smoothstep(1.02,1.10,r),n=texture(tNo,vec2(a*.9,r*.16)).r,n2=texture(tNo,vec2(a*2.6,.3+r*.05)).g;
 vec3 am=pow(vC.rgb,vec3(1.)),c0=mix(vec3(.42,.50,.10),vec3(.80,.44,.08),smoothstep(.35,.95,r))*(.45+1.05*n)*(.70+.6*n2);c0*=1.-.65*smoothstep(.80,1.05,r);c0=mix(vec3(.012,.010,.010),c0,smoothstep(.62,.68,pu)*ir);c0=mix(vec3(.10,.07,.06),c0,ir);
 vec3 sp,e=warm(P,N,V,.10,.05,vC.a,sp),st=street(P,L);vec3 c=c0*(uSky*4.2+st*max(dot(N,L)*.6+.4,0.)*1.6+e*1.8+.050)*mix(.35,1.,vC.a);float sh=smoothstep(.62,.30,pu)*pow(max(dot(uFw,V),0.),24.);c+=vec3(.10,.34,.20)*sh*.03;
 float F=.03+.97*pow(1.-max(dot(N,V),0.),5.);vec3 g=around(P,reflect(-V,N),.12);c+=(g*(F+.02)+st*ggx(N,V,L,.10,.06)*1.2)*vC.a+sp;o=vec4(fogged(c),coc(vW));}`;
// 瓶子的玻璃：只有邊緣和一點亮光
const fsJar = (C) => C + `
in vec3 vW,vN;in vec2 vU;out vec4 o;
void main(){gO=org(vW.x);vec3 V=normalize(uEye-vW),N=normalize(vN);if(dot(N,V)<0.)N=-N;float F=.04+.96*pow(1.-max(dot(N,V),0.),3.5);vec3 h=uLb[3].xyz-vW;float d2=dot(h,h);h*=inversesqrt(d2);vec3 k=uLbC[3]/max(d2,.05),P=LOC(vW),L,st=street(P,L);o=vec4(k*(ggx(N,V,h,.16,.05)+F*.10)+uSky*F*2.+around(P,reflect(-V,N),.06)*F*1.4+st*ggx(N,V,L,.10,.05),.05+.42*F);}`;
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

function outside(s, own, { R }) {
  const WOOD = [0.36, 0.29, 0.235], ROSE = [0.42, 0.30, 0.275], CON = [0.60, 0.59, 0.56], IRON = [0.24, 0.23, 0.22];
  /* 後門：木框、門檻。壁燈、籃子、布告欄、信箱、水管、碟子是另外的模型（ours） */
  for (const [a, b, l] of [[[-0.425, -0.905, ZW - 0.028], [-0.338, 1.185, -1.868], 1], [[0.458, -0.905, ZW - 0.028], [0.545, 1.185, -1.868], 1], [[-0.445, 1.103, ZW - 0.034], [0.565, 1.200, -1.868], 0], [[-0.41, -0.912, ZW - 0.012], [0.53, -0.884, -1.86], 0]]) s.box([a[0] + DX, a[1], a[2]], [b[0] + DX, b[1], b[2]], WOOD, 3, { long: l });
  s.box([DX - 0.56, GY, -2.26], [DX + 0.68, -0.908, ZW], CON, 2, { long: 0 });
  /* 鐵捲門後面黑黑的一小塊空間 */
  { const z1 = ZW + 0.62, K = [0.16, 0.14, 0.12]; s.quad([1.42, GY, z1], [3.70, GY, z1], [3.70, 1.32, z1], [1.42, 1.32, z1], [0, 0, -1], [[0, 0], [1, 0], [1, 1], [0, 1]], K, 6); s.quad([1.42, GY + 0.002, ZW], [3.70, GY + 0.002, ZW], [3.70, GY + 0.002, z1], [1.42, GY + 0.002, z1], [0, 1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]], K, 6); for (const x of [1.42, 3.70]) s.quad([x, GY, ZW], [x, GY, z1], [x, 1.32, z1], [x, 1.32, ZW], [x < 2 ? 1 : -1, 0, 0], [[0, 0], [1, 0], [1, 1], [0, 1]], K, 6); }
  for (const w of UPS.main) if (w[2] < 0) upper(s, w);      // 二樓關了燈的窗
}

/* 書店的門面和裡面是模型（shopf、shopr）。載好以前，先用幾塊木板把門面擋起來 */
function shopStand(s) {
  const ROSE = [0.42, 0.30, 0.275], [w0, w1, wy0, wy1] = SHOPW, [d0, d1, , dy1] = SHOPD, zf = ZW - 0.055, b = (x0, x1, y0, y1, z, l = 0, z1 = ZW + 0.02) => s.box([x0, y0, z], [x1, y1, z1], ROSE, 3, { long: l });
  b(w0, w1, GY, wy0, zf); for (const x of [d0 - 0.11, d1, w1]) b(x, x + (x === d1 ? w0 - d1 : 0.11), GY, wy1, zf - 0.012, 1); b(d0 - 0.13, w1 + 0.13, wy1, wy1 + 0.13, zf - 0.02); b(w0, w1, 0.83, 0.862, ZW - 0.02); b((w0 + w1) / 2 - 0.018, (w0 + w1) / 2 + 0.018, wy0, wy1, ZW - 0.02, 1);
  for (const [x0, x1, y0, y1, l] of [[d0, d0 + 0.09, GY, dy1, 1], [d1 - 0.09, d1, GY, dy1, 1], [d0, d1, GY, -0.42, 0], [d0, d1, 1.05, dy1, 0]]) b(x0, x1, y0, y1, -1.90, l, -1.86);
}
// 會換字的那兩頁（翻開的手冊），還有燈泡
function shopRoom(G) {
  const s = new Shape(), bk = [-4.86, -0.25, -1.60], tilt = 0.95, up = [0, Math.sin(tilt), Math.cos(tilt)], nn = [0, Math.cos(tilt), -Math.sin(tilt)], H = 0.46, Wd = 0.34, L = [-4.86, 0.80, -1.28];
  for (const q of [1, -1]) s.grid(18, 6, (u, v) => { const a = u * Wd, lift = 0.026 * Math.sin(Math.min(1, u * 1.15) * 3.14159) ** 0.8 + 0.005 + 0.004 * u * u * Math.sin(v * 3.1 + q); const p = v3.mad(v3.mad([bk[0] + q * a, bk[1], bk[2]], up, v * H), nn, lift); p.uv = [0.5 - q * u * 0.5, 1 - v]; return p; }, [1, 1, 1], 9);
  blob(s, [L[0], L[1] + 0.012, L[2]], [0.028, 0.040, 0.028], [1, 0.78, 0.48], 11);
  return { mesh: s.mesh(G), light: [L[0], L[1] - 0.03, L[2]] };
}

/* ---------- 組起來 ---------- */
const at = (x, y = 0, z = 0) => m4.trs([x, y, z], [0, 0, 0, 1], 1), mul = m4.mul, ang = (x = 0, y = 0, z = 0) => quat.euler(x, y, z), mod = (a, b) => ((a % b) + b) % b, DEG = 180 / Math.PI;
// 繞著一個點轉：c 是軸的位置，q 是轉多少，off 是再搬開多少
const turn = (c, q, off = [0, 0, 0]) => mul(m4.trs(v3.add(c, off), q, 1), at(-c[0], -c[1], -c[2]));
// 小東西離多遠還要畫
const FAR = { shutter: 30, crate: 22, leaves: 16, pot: 16, scallion: 15 };

export function createStreet(W, { HAND, reduced }) {
  const { G, use, M, T: tx, nodes, cam, st } = W, { gl } = G;
  /* 整條街現在的樣子，main.js、things.js、loop.js 改這裡的數字：
     ring：兩頭空的巷子多長（L 是 +x 那一頭）；flip：字左右相反；mir：地面變成鏡子；o：東西打開多少；jig：被碰到的時間；him：前面那個撐傘的人；me：自己（只在倒影裡看得到）。兩個人只要說站在哪裡（x、z）、朝哪裡（yaw），腳自己會走（w，在 gait.js）；look 是頭比身體多轉多少，a 是看得多清楚 */
  const S = { lit: 0, card: 0, mark: 1, plate: 0, open: 0, shop: 1, away: 0, pull: 0, ring: { L: { len: UNIT, ph: 0 }, R: { len: UNIT, ph: 0 } }, flip: 0, mir: 0, shine: 1, wipe: 0, fog: 0.10, dawn: 0, lamps: 1, vend: 1, o: { shutter: 0, pot: 0, scallion: 0, crate: 0, mail: 0, leaves: 0, tomato: 0, needle: 0, lost: 0, meter: 0, parcel: 0, vend: 0, lid: 0, phone: 0, jar: 0 }, jig: {}, me: { on: true, x: 0, z: -6, yaw: 0, look: 0, w: walker() }, him: { on: false, x: 0, z: -5, yaw: 0, a: 0, under: false, w: walker() }, exit: { x: 0, a: 0 }, sha: 0, glow: 0, hand: { p: [0, 0, 0], a: 0 }, food: null, foods: [], spots: [], umbrella: 1, hall: null, mains: [], blanks: [], near: 0 };
  const paint = (w, h, f, o) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return G.texImage(c, { wrap: false, ...o }); };
  const serif = '"Noto Serif TC",serif', sans = '"Noto Sans TC",sans-serif'; let tex = {}, mesh = {}, own = {}, room = null, man = null, kitty = null;

  function textures() {
    tex = paintSigns(G, { HAND }); const dot = (c) => paint(2, 2, (x) => { x.fillStyle = c; x.fillRect(0, 0, 2, 2); }); tex.none = dot('#141a20'); tex.full = dot('#fff'); tex.flat = dot('#808069'); tex.vend = tex.book = tex.none;
    // 巷子的全景（給會反光的東西照）、東西靠牆靠地的陰影、地上的小石子、販賣機的櫥窗、翻開的手冊：沒載到就用平的
    for (const [k, f, o] of [['env', 'lane_env.webp', { wrap: true }], ['touch', 'lane_touch.webp', {}], ['grit', 'lane_grit.jpg', { wrap: true }], ['vend', 'vendface.webp', {}], ['book', 'book.webp', {}]]) G.loadImage(BASE + 't/' + f).then((i) => { tex[k] = G.texImage(i, { wrap: false, ...o }); }).catch(() => {});
  }
  // 水裡的牌
  S.paintCard = (n, c) => { const t = paint(480, 840, (x, w, h) => { x.fillStyle = '#efe0c0'; x.fillRect(0, 0, w, h); x.strokeStyle = '#8f5a4f'; x.lineWidth = 7; x.strokeRect(24, 24, w - 48, h - 48); x.lineWidth = 2; x.strokeRect(38, 38, w - 76, h - 76); x.fillStyle = '#6a3a33'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `600 190px ${serif}`; x.fillText(String(n), w / 2, 330); x.lineWidth = 7; x.beginPath(); x.arc(w / 2, 325, 158, -0.55, 5.0); x.stroke(); x.font = `600 82px ${serif}`; x.fillText(c.name, w / 2, 640); }); if (tex.card) gl.deleteTexture(tex.card); tex.card = t; };
  // 心情販賣機掉出來的那一罐：罐身的圖選到了才畫，蓋子和底是乾淨的鋁
  S.can = async (i, hot, line) => { const [parts] = await Promise.all([W.load('can'), document.fonts?.load(`400 92px ${HAND}`, line).catch(() => {}), document.fonts?.load('700 200px "Noto Serif TC"', line).catch(() => {})]), k = tex.can(i, hot, line, S.flip > 0.5), o = tx.can; tx.can = k; if (o) { gl.deleteTexture(o.a); gl.deleteTexture(o.n); } if (!tx.alu) tx.alu = tex.alu(); return parts.map((q) => ({ ...q, tex: q.g.name === 'metal' ? 'alu' : 'can', g: { ...q.g, metal: q.g.name === 'metal' ? 1 : 0.30 } })); };
  // 按下去，每一顆按鈕都閃一下
  S.blink = async () => { if (tex.vend === tex.none) return; const c = document.createElement('canvas'); c.width = 113; c.height = 24; const x = c.getContext('2d'), put = (col) => { x.fillStyle = col; x.fillRect(0, 0, c.width, c.height); gl.bindTexture(gl.TEXTURE_2D, tex.vend); for (const e of [0, 2048 - c.width]) gl.texSubImage2D(gl.TEXTURE_2D, 0, e, 819, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D); }; for (const [col, t] of reduced ? [['#4a1f1a', 1.2], ['#c23b2a', 0]] : [['#ffc9a8', 0.13], ['#4a1f1a', 0.13], ['#ffc9a8', 0.13], ['#4a1f1a', 0.9], ['#c23b2a', 0]]) { put(col); if (t) await new Promise((r) => setTimeout(r, t * 1000)); } };
  /* ---------- 會動的東西：打開多少（o）、被碰到之後晃幾下（jig） ---------- */
  const O = (k) => S.o[k] || 0, J = (k, f = 11, d = 2.2) => { const t = st.t - (S.jig[k] ?? -99); return t < 4 ? Math.exp(-d * t) * Math.sin(t * f) : 0; };
  const MOVE = {
    shutter: () => at(0, 0.46 * O('shutter') + 0.012 * J('shutter', 26, 5)), pot: () => { const k = O('pot'); return mul(at(-0.10 * k, 0, -0.25 * k), turn([0.93, GY, -2.16], quat.mul(ang(5 * Math.sin(3.1416 * k) + 2 * J('pot', 9, 3)), ang(0, 38 * k)))); }, scallion: () => turn([-0.915, GY + 0.045, -2.092], ang(19 * O('scallion') + 2 * Math.abs(J('scallion')))), crate: () => turn([5.98, GY + 0.40, -1.98], ang(30 * O('crate') + 2 * J('crate'))), mailid: () => turn([MAIL[0], MAIL[1] + 0.106, ZW], ang(66 * O('mail') + 6 * J('mail'))), leavesL: () => turn([PLANT[0] - 0.012, GY + 0.20, PLANT[2]], ang(0, 0, 27 * O('leaves') + 5 * J('leaves'))), leavesR: () => turn([PLANT[0] + 0.012, GY + 0.20, PLANT[2]], ang(0, 0, -29 * O('leaves') + 5 * J('leaves', 9))),
    tomatoL: () => turn([4.300, 0.2, -7.731], ang(0, 74 * O('tomato') + 7 * J('tomato'))), tomatoR: () => turn([4.640, 0.2, -7.731], ang(0, -74 * O('tomato') - 7 * J('tomato', 9))),
    net: () => m4.trs(NET, ang(0, 0, 9 * J('net', 6, 1)), 1), needle: () => m4.trs(DIALC, ang(0, 0, -62 * O('needle') - 14 * J('needle', 15, 3)), 1), lost: () => m4.trs([(LOST[0] + LOST[1]) / 2, LOST[3], ZB + 0.006], ang(-74 * O('lost') - 5 * Math.abs(J('lost'))), 1), meter: () => m4.trs([METER[0] + 0.005, METER[1] + 0.005, ZB + 0.137], ang(0, -112 * O('meter') - 3 * Math.abs(J('meter')), 0), 1),
    flapA: () => m4.trs([PARCEL[0], PARCEL[1] + 0.25, PARCEL[2] + 0.15], ang(118 * O('parcel') + 1.5), 1), flapB: () => m4.trs([PARCEL[0], PARCEL[1] + 0.249, PARCEL[2] - 0.15], ang(-112 * O('parcel') - 1), 1), flap: () => m4.trs([(VEND[0] + VEND[1]) / 2, -0.602, VEND[2] - 0.014], ang(66 * O('vend')), 1), lid: () => { const k = O('lid'), z = smooth(0.10, 0.75, k), y = 0.0955 * (1 - smooth(0.45, 1, k)) + 0.045 * Math.sin(3.1416 * Math.min(1, k)); return m4.trs([STOOL[0] - 0.045 + 0.010 * z, GY + 0.462 + y, STOOL[2] + 0.0945 * z], ang(0, 40 * k, 0), 1); },
  };
  // 話筒：先往外拿，再歪過來。線的一頭在話機底下，一頭跟著話筒走
  const phoneM = (x) => { const k = O('phone'), q = k * k; return m4.trs([x + PHONE[0] - 0.135 - 0.05 * q + 0.004 * J('ring', 60, 0.3), 0.245 + 0.05 * q, ZB + 0.125 + 0.20 * k], ang(0, -18 * q, -34 * q), 1); };
  const line = { b: [9, 9, 9], mesh: null }, cable = () => {
    const m = phoneM(0), b = m4.pt(m, [0, -0.150, 0.0356]).slice(0, 3); if (line.mesh && v3.len(v3.sub(b, line.b)) < 0.003) return line.mesh; line.b = b; line.mesh?.free();
    const a = [PHONE[0] - 0.165, -0.158, ZB + 0.082], d = v3.norm(v3.add(v3.sub(m4.pt(m, [0, -1, 0.15]).slice(0, 3), m4.pt(m, [0, 0, 0]).slice(0, 3)), [0.28, -0.25, 0.10])), bez = (h) => { const p = v3.mad(a, [-0.30, -1, 0.10], h), q = v3.mad(b, d, h); return (t) => { const s = 1 - t; return [0, 1, 2].map((i) => s * s * s * a[i] + 3 * s * s * t * p[i] + 3 * s * t * t * q[i] + t * t * t * b[i]); }; }, long = (f) => { let l = 0; for (let i = 0; i < 24; i++) l += v3.len(v3.sub(f((i + 1) / 24), f(i / 24))); return l; };
    let lo = 0, hi = 1.2; for (let i = 0; i < 14; i++) { const h = (lo + hi) / 2; if (long(bez(h)) < 0.62) lo = h; else hi = h; } const f = bez(lo), s = new Shape(); s.grid(8, 44, (u, v) => { const t = clamp(v), p = f(t), n = v3.norm(v3.sub(f(Math.min(1, t + 0.01)), f(Math.max(0, t - 0.01)))), x = v3.norm(v3.cross([0.2, 0.1, 1], n)), y = v3.cross(n, x), g = u * 6.28318, o = v3.mad(v3.mad(p, x, Math.cos(g) * 0.0046), y, Math.sin(g) * 0.0046); o.uv = [u, t * 0.62]; return o; }, [0.70, 0.71, 0.71], 17); return (line.mesh = s.mesh(G));
  };
  const doorM = (x) => { const q = ang(0, S.open), h = [0, 0, -0.021]; return m4.trs(v3.add([-0.343 + DX + x, 0, -1.8], v3.sub(h, quat.rot(q, h))), q, 1); };
  const kelly = m4.trs([0.751, 0.045, -0.021], ang(0, 180), 1), hub = [CAT[0], CAT[1] + 0.262, CAT[2] - 0.030]; let blink = 3, head = quat.id(), pupil = 0.56;
  /* ---------- 巷子怎麼排 ---------- */
  const layout = () => {
    const { L, R } = S.ring; S.mains = [0, MAIN + L.len, -(MAIN + R.len)]; S.blanks = []; for (const [g, a, d] of [[L, M1, 1], [R, M0, -1]]) for (let k = 0; k < 9; k++) { const c = a + d * (UNIT / 2 + UNIT * k - g.ph), n = d * (c - a) - UNIT / 2; if (n >= g.len) break; const x0 = a + d * Math.max(0, n), x1 = a + d * Math.min(g.len, n + UNIT); if (Math.abs(x1 - x0) > 0.01) S.blanks.push({ c, lo: Math.min(x0, x1), hi: Math.max(x0, x1) }); }
  };
  S.org = (x) => (x > M1 + S.ring.L.len / 2 ? S.mains[1] : x < M0 - S.ring.R.len / 2 ? S.mains[2] : 0);
  // 所有「在巷子裡某個地方」的東西一起搬
  const rips = [0, 1, 2, 3, 4, 5].map(() => ({ x: 0, z: 0, t: -9, a: 0 })), left = (r) => r.a * Math.max(0, 1 - (st.t - r.t) / 1.8);
  S.splash = (x, z, a = 1) => { const r = rips.reduce((p, q) => (left(q) < left(p) ? q : p)); if (left(r) < a * 0.5) Object.assign(r, { x, z, t: st.t, a }); };          // 一次六圈，用掉快要散掉的那一圈
  S.shift = (d) => { for (const r of rips) r.x += d; S.him.x += d; S.him.w.shift(d); S.me.w.shift(d); S.exit.x += d; S.hand.p = [S.hand.p[0] + d, S.hand.p[1], S.hand.p[2]]; if (S.food) S.food.p[0] += d; S.moved?.(d); };
  // 走過空巷的一半，就換成以下一段為原點；回傳座標要搬多少
  S.wrap = (x, fresh = () => ({ len: UNIT, ph: 0 })) => { const { L, R } = S.ring; let d = 0; if (x > M1 + L.len / 2) { d = -(MAIN + L.len); S.ring = { L: fresh(1), R: { len: L.len, ph: mod(-(L.ph + L.len), UNIT) } }; } else if (x < M0 - R.len / 2) { d = MAIN + R.len; S.ring = { R: fresh(-1), L: { len: R.len, ph: mod(-(R.ph + R.len), UNIT) } }; } if (d) { layout(); S.shift(d); } return d; };
  layout();
  const props = createProps(W, { move: { ...Object.fromEntries(Object.keys(MOVE).map((k) => [k, (x) => mul(at(x), MOVE[k]())])), handset: phoneM, booth: (x) => at(x + PHONE[0], 0, ZB) }, seen });
  /* ---------- 人和傘 ---------- */
  // 繞著一點轉：r 是轉軸，長度是轉多少（弧度）。跟 VS_MAN 的 turn 一樣，傘要知道手在哪裡
  const spin = (p, c, r) => { const a = v3.len(r); if (a < 1e-5) return p; const k = v3.mul(r, 1 / a), q = v3.sub(p, c), u = v3.cross(k, q); return v3.add(c, v3.add(q, v3.add(v3.mul(u, Math.sin(a)), v3.mul(v3.cross(k, u), 1 - Math.cos(a))))); };
  // 垂著的那隻手勾著袋子的地方，照 VS_MAN 動手臂的順序算一遍，就知道手走到哪裡
  const GRIP = [0.2321, 0.7427, 0.0558], hinge = (p, i, j, c, a) => { const x = p[i] - c[0], y = p[j] - c[1], s = Math.sin(a), k = Math.cos(a), q = p.slice(); q[i] = c[0] + x * k - y * s; q[j] = c[1] + x * s + y * k; return q; };
  const HELD = [-0.124, 1.185, 0.24];                                          // 握著傘柄的那隻手
  const person = (kit, u, o, v) => {
    const g = o.w; if (!man) return; g.load = man.bag ? 1 : 0; if (!g.live) g.move(0, o, st.t); const slim = v.self || v3.len(v3.sub(v.eye, [o.x, v.eye[1], o.z])) > 4, { root: r, chest: c, head: h } = g, M = m4.trs([r.x, GY + r.y - HIP, r.z], ang(0, -r.yaw * DEG), 1), off = 1 - clamp(o.a ?? 1);
    const tw = [[r.pitch, 0, r.list], [c.pitch - r.pitch, r.yaw - c.yaw, c.roll - r.list], [h.pitch - c.pitch, c.yaw - h.yaw, h.roll - c.roll]];
    const base = { ...u, tG: kit.lane, uBk: 1, uNS: 1, uMetal: 0, uTw: new Float32Array(tw.flat()), uOff: off }; let p = use('hCoat'); p.set({ ...base, uNS: 1.9, uFace: v.self && !v.ground ? -1 : 1 }); const part = (n, m, w, l = [0, 0, 0, 0]) => { const q = man[n], k = tx[q.tex]; if (k) { p.set({ uM: m, uWk: w, uLeg: l, tA: k.a, tN: k.n, uRg: n === 'man' || n === 'leg' ? 1.25 : 1.1 }); if (slim && q.mesh.far) q.mesh.draw(...q.mesh.far); else q.mesh.draw(0, q.g.base); } };
    const hem = -0.6 * (r.yaw - o.yaw) + 0.006 * Math.sin(st.t * 1.1); const worn = [M, [hem, ...g.arm], g.flare()]; part('coat', ...worn); p = use('hMan'); p.set(base); part('man', ...worn); for (const n of ['scarf', 'hair', 'hat', 'face']) if (man[n]) part(n, M, [0, 0, 0, -1]);
    g.feet.forEach((f, i) => part('leg', mul(m4.trs([f.h[0], GY + f.h[1], f.h[2]], quat.mul(ang(0, -f.yaw * DEG), ang(0, 0, f.roll * DEG)), 1), m4.trs([0, -HIP, 0], [0, 0, 0, 1], i ? [-1, 1, 1] : 1)), [i ? -f.roll : f.roll, 0, 0, 1], f.a));
    if (man.bag) {
      let q = hinge(GRIP, 1, 2, [1.075, -0.012], g.arm[1]); q = hinge(q, 1, 2, [1.330, -0.030], g.arm[0]); q = hinge(q, 0, 1, [0.165, 1.330], Math.max(g.arm[2], 0)); const at = m4.pt(M, spin(spin(q, [0, 1, 0], tw[1]), [0, 0.88, 0], tw[0])).slice(0, 3), m = m4.trs(at, quat.mul(ang(0, -c.yaw * DEG), ang(g.bag.a * DEG, 0, 3)), 1); part('bag', m, [0, 0, 0, -1]); part('greens', m, [0, 0, 0, -1]);
    }
    // 傘：手到哪裡就到哪裡，傘面自己慢半拍
    const at0 = m4.pt(M, spin(spin(HELD, [0, 1, 0], tw[1]), [0, 0.88, 0], tw[0])).slice(0, 3), e = g.umb; o.top = mul(m4.trs(at0, quat.mul(ang(0, -mix(o.yaw, c.yaw, 0.5) * DEG), ang(e.pitch, 0, e.roll)), 1), m4.trs([0.054, 0.570, -0.085], quat.mul(ang(0, 180), ang(11.5, 0, 3.7)), 1)); if (off < 0.5) bones(kit, u, o.top);
  };
  const bones = (kit, u, m) => { if (man) { const p = use('out'); p.set({ ...u, tG: kit.lane, tP: tex.none, tK: tex.none, uM: m }); man.frame.mesh.draw(); } };
  const cloth = (u, m, off = 0) => { if (man) { use('hCloth').set({ uOnly: 0, ...u, uM: m, tDr: man.drops, uOff: off }); man.cloth.mesh.draw(); } };
  // 自己頭上的傘：抬頭才看得到
  const mine = () => { const f = cam.fwd || [0, 0, 1], l = Math.hypot(f[0], f[2]) || 1, yaw = Math.atan2(-f[0], f[2]); return m4.trs([cam.eye[0] + (f[0] * 0.06 - f[2] * 0.18) / l, cam.eye[1] + 0.35, cam.eye[2] + (f[2] * 0.06 + f[0] * 0.18) / l], quat.mul(ang(0, 180 - yaw * DEG), ang(5, 0, 2)), 0.95); };   // 傘柄在右手邊，不擋住前面
  /* 貓：身體會呼吸，頭跟著你轉，眼睛會眨。離得越近，毛疊越多層 */
  const cat = (u, v, x) => {
    if (!kitty) return; const X = at(x), br = Math.sin(st.t * 1.9), B = mul(X, m4.trs(CAT, ang(0, 14), [1 + 0.006 * br, 1 + 0.006 * br, 1 + 0.009 * br])), H = mul(X, m4.trs([hub[0], hub[1] + 0.0016 * br, hub[2]], head, 1)), d = v3.len(v3.sub(v.eye, [hub[0] + x, hub[1], hub[2]])), n = v.self ? 4 : d < 1.1 ? 20 : d < 2.2 ? 13 : d < 4.5 ? 8 : 4;
    let p = use('hFur'); p.set({ ...u, tFu: kitty.fur }); const fur = (k, m, l) => { const q = kitty[k].mesh, [a, b] = q.far && (v.self || d > 2.2) ? q.far : [0, q.count]; p.set({ uM: m, uLay: l }); gl.bindVertexArray(q.vao); gl.drawElementsInstanced(gl.TRIANGLES, b, q.type, a * q.bpe, l); }; fur('cat_body', B, n); fur('cat_head', H, n);
    if (v.self && d > 2) return; const c = Math.max(blink < 0.16 ? Math.sin((0.16 - blink) / 0.16 * 3.14159) : 0, S.doze || 0), E = kitty.info.eye;      // 眼皮也有毛，閉起來中間剩一道縫
    for (const s of [-1, 1]) for (const q of [quat.mul(ang(0, 0, 8 * s), ang(23 - 65 * c)), quat.mul(ang(0, 0, 9 * s), quat.mul(ang(-30 + 14 * c), ang(0, 0, 180)))]) fur('cat_lid', mul(H, m4.trs([E[0] * s, E[1], E[2]], q, 1 + 0.075 * c)), Math.min(n, 12));
    p = use('hEye'); p.set({ ...u, uM: H, uPu: pupil, uFw: v3.norm([H[8] * -1, H[9] * -1, H[10] * -1]) }); kitty.cat_eye.mesh.draw();
    p = use('out'); p.set({ ...u, uM: H, uFlp: 0 }); kitty.cat_whisker.mesh.draw();
  };
  /* 印好的東西：邊緣是半透明的，疊在已經畫好的東西上面 */
  let printed = {}; const ink = (u, lane, f) => {
    const p = use('outTex'), n = performance.now(); p.set({ ...u, tG: lane, uBk: 3, uNS: 1, uRg: 1.25, uMetal: 0, uFlp: S.flip }); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -2);
    f((k, m, on = 1) => { p.set({ uM: m, uOn: on }); for (const q of printed[k]) { const t = tx[q.n]; if (t) { p.set({ tA: t.a, tN: t.n, uOff: clamp(1 - (n - t.t) / 700) }); q.mesh.draw(); } } });
    p.set({ uBk: 0, uOff: 0, uOn: 1 }); gl.disable(gl.POLYGON_OFFSET_FILL); gl.disable(gl.BLEND);
  };
  const press = (i, get) => Promise.all([get(`ink${i}_a.webp`, { srgb: true, wrap: false }), get(`ink${i}_n.jpg`, { wrap: false })]).then(([a, k]) => { tx['ink' + i] = { a, n: k, t: performance.now() }; }).catch(() => {});
  /* 亮著的窗：裡面的房間。每一間的光差多少、窗簾的顏色、玻璃上有多少霧氣。t 那一間只有電視的光，一下亮一下暗，慢慢換 */
  const NOOK = { k: [1, [0.42, 0.29, 0.16], 0.55], l: [1, [0.46, 0.30, 0.13], 0.12], b: [1, [0.17, 0.22, 0.26], 0.10], t: [1, [0.05, 0.075, 0.12], 0.06], d: [1, [0.36, 0.22, 0.09], 0.10] }; let rooms = null;
  const tv = () => { if (reduced) return [0.95, 1, 1.05]; const t = st.t / 1.7, k = Math.floor(t), h = (i) => { const s = Math.sin(i * 12.9898) * 43758.5453; return s - Math.floor(s); }, c = (i) => { const q = 0.62 + 0.60 * h(i), w = h(i + 0.5); return [q * mix(0.86, 1.18, w), q, q * mix(1.10, 0.86, w)]; }; return v3.mix(c(k), c(k + 1), smooth(0.80, 1, t - k)); };
  const nooks = (u, v, x, where) => {
    let p = null; for (const { k, p: [a, b, z], w, h, d } of NOOKS[where]) {
      if ((v.eye[2] - z) * d < 0.05 || !seen(v.vp, [a - w, b, z - 0.05], [a + w, b + h, z + 0.05], x)) continue; const q = rooms?.[k], s = q ? clamp((performance.now() - rooms.since) / 700) : 0, [g, c, e] = NOOK[k], far = Math.hypot(a + x - v.eye[0], b + h / 2 - v.eye[1], z - v.eye[2]), G0 = k === 't' ? tv() : [g, g, g];
      p ??= use('hNook'); p.set({ ...u, uM: m4.trs([a + x, b, z], [0, d > 0 ? 0 : 1, 0, d > 0 ? 1 : 0], 1), uWin: [a + x, b, z, d], uSz: [w, h], uGl: G0, uCr: k === 't' ? c.map((n, i) => n * G0[i]) : c, uIn: s, uDew: e, uFine: v.self || far > 9 ? 0 : 1, tA: q ? tx.rooms.a : tex.none });
      if (!q) { p.set({ uM: m4.trs([a + x, b + h / 2, z - 0.045 * d], [0, d > 0 ? 0 : 1, 0, d > 0 ? 1 : 0], [w, h / 2, 1]) }); mesh.blind.draw(); } else if (q.far && (v.self || far > 7)) q.draw(...q.far); else q.draw(0, q.near);
    }
  };
  /* ---------- 畫一次整條巷子（v：從哪裡看、要不要畫地面和自己） ---------- */
  const drawPack = (pk, x, v) => { const e = v.eye[0]; let a = -1, b = 0; for (const g of pk.list) { if (!seen(v.vp, g.lo, g.hi, x)) continue; const d = Math.max(g.lo[0] + x - e, e - g.hi[0] - x, 0), n = d < v.fine ? g.m : g.n; if (a >= 0 && g.at === b) b = g.at + n; else { if (a >= 0) pk.mesh.draw(a, b - a); a = g.at; b = g.at + n; } } if (a >= 0) pk.mesh.draw(a, b - a); };
  const scene = (kit, v) => {
    const { lane } = kit, u = { ...kit.U, ...v.u }, e = v.eye[0], A = { tG: lane, tP: tex.none, tK: tex.none, uFlp: S.flip }; let p;
    for (const x of S.mains) {
      const d = Math.max(x + M0 - e, e - x - M1, 0); if (d > 27 || !seen(v.vp, [M0, GY, ZB - 1.5], [M1, TOP + 1.8, ZW], x)) continue; const X = at(x), put = (m, k = X, o = {}) => { p.set({ uM: k, ...o }); m.draw(); }, off = (k, q = 12) => Math.abs(k + x - e) > q;
      p = use('out'); p.set({ ...u, ...A, uM: X }); drawPack(kit.mesh, x, v); if (!props.ready('door22') && !off(0, 16)) kit.stand.draw(); if (v.ground) mesh.ground.draw();
      for (const k in own) { if (d > 0 && off(own[k].x, FAR[k] || 10)) continue; put(own[k].mesh, mul(X, MOVE[k]())); }
      { const m = props.get('vendlit'); if (m) put(m, X, { tP: tex.vend, uOn: 2.2 * S.vend }); } { const m = props.get('sacklab'); if (m && tx.ink3 && !off(SACK[0], 14)) put(m, X, { tK: tx.ink3.a, uFlp: 4 * S.flip }); } p.set({ tP: tex.none, uFlp: S.flip, uOn: 1 });
      if (S.lit > 0.05) put(mesh.bulb, X, { uOn: S.lit }); p.set({ uOn: 1 }); if (!off(DX)) put(mesh.cord, mul(X, at(0, S.pull)));
      if (!off(CAT[0], 12)) cat(u, v, x); props.draw('main', u, v, x, lane);
      // 有字的東西：門牌會翻面，尋人啟事掀得起來，電表的銘牌跟著箱門
      ink(u, lane, (put) => { put('main', X); put('sign', X, 0.35 + 0.65 * S.shop); if (!off(PLATE[0], 14)) put('plate', mul(X, m4.trs([PLATE[0], PLATE[1], ZW - 0.012 - 0.11 * Math.abs(Math.sin(S.plate / DEG))], ang(0, S.plate), 1))); if (!off(METER[0], 16)) put('meter', mul(X, MOVE.meter())); if (!off(-1.28, 20)) { put('lost', mul(X, MOVE.lost())); put('tape', X); } });
      // 門：22 號、後門
      kit.leaf(x, { ...v.u, uFlp: S.flip }); const D = doorM(x), pt = use('outTex'); pt.set({ ...u, tG: lane }); const parts = (o, m) => { for (const q of o.parts) { const t = tx[q.tex]; if (t) { pt.set({ uM: m, tA: t.a, tN: t.n, uNS: 0.8, uRg: 1, uMetal: q.g.metal }); q.mesh.draw(); } } }; parts(nodes.door, D); parts(nodes.knob, mul(D, kelly));
      kit.glass(x, { ...v.u, uNear: x ? 0 : v.near }); p = use('hBack'); p.set({ ...u, tH: tx.hai, uM: D }); M.glass.draw();
      if (d < 27 && !props.ready('shopf')) { p = use('out'); p.set({ ...u, ...A, uM: X }); mesh.shopStand.draw(); }
      if (mesh.shopr && !off(-5.3, 17)) { p = use('hShop'); p.set({ ...u, uM: X, tP: tex.book, uFlp: S.flip, uSl: room.light, uSk: 0.62 * S.shop }); room.mesh.draw(); p = use('hRoom'); p.set({ ...u, uM: X, tA: tx.shopr.a, uSl: room.light, uSk: S.shop }); mesh.shopr.draw(); const a = O('jar'); p.set({ uM: mul(X, at(-0.09 * a, -0.155 * a + 0.09 * Math.sin(3.14 * a), -0.02 * a)) }); mesh.jarlid.draw(); } else { p = use('out'); p.set({ ...u, ...A, uM: X, uOn: 0.5 * S.shop }); mesh.shopFar.draw(); }
      nooks(u, v, x, 'main');
      if (v.mir) { p = use('hMir'); p.set({ ...u, uM: X, tMv: MV ? MV.tex : tx.noise, uVm: mv.vp, uMc: v3.add(MIR.c, [x, 0, 0]), uMn: MIR.n, uMx: mv.x, uMy: mv.y, uMk2: x === mv.org ? mv.k : 0 }); mesh.mir.draw(); }
    }
    p = use('out'); p.set({ ...u, ...A }); for (const b of S.blanks) { if (Math.max(b.lo - e, e - b.hi) > 27 || !seen(v.vp, [b.lo - b.c, GY, ZB - 0.2], [b.hi - b.c, TOP, ZW], b.c)) continue; p.set({ uM: at(b.c), uCut: [b.lo, b.hi], uSe: [-UNIT / 2, 1 / UNIT, 1, 0] }); drawPack(mesh.blank, b.c, v); if (v.ground) mesh.groundB.draw(); if (Math.abs(b.c - e) < 14) { p.set({ uM: at(b.c) }); cable().draw(); } }
    for (const b of S.blanks) if (Math.max(b.lo - e, e - b.hi) < 20) { const g = { ...u, uCut: [b.lo, b.hi], uSe: [-UNIT / 2, 1 / UNIT, 1, 0] }; nooks(g, v, b.c, 'gap'); props.draw('gap', g, v, b.c, lane); ink(g, lane, (put) => put('gap', at(b.c))); }
    if (v.self && S.me.on) person(kit, u, S.me, v); if (S.him.on && S.him.a > 0.02 && (v.self || !S.him.under)) person(kit, u, S.him, v);
    for (const f of S.food ? [S.food, ...S.foods] : S.foods) if (f.s > 0.01 && !v.self) { p = use('outTex'); p.set({ ...u, tG: lane, uM: m4.trs(f.p, f.q, f.s) }); for (const q of f.parts) { const t = tx[q.tex]; if (!t || q.g.kind === 'glass') continue; p.set({ tA: t.a, tN: t.n, uNS: q.tex === 'board' ? 0.16 : q.tex === 'glaze' ? 0.6 : 0.9, uRg: 1, uMetal: q.g.metal }); q.mesh.draw(q.from || 0, q.g.base); } }   // 裝米的木箱借砧板的木紋，凹凸要很淺，不然會看到一道一道刀痕
    if (v.sky) { use('hSky').set({ ...v.sky, tNo: tx.noise, uMist: u.uMist, uZen: u.uZen, uT: st.t }); G.quad(); }
  };
  /* ---------- 倒影：把巷子倒過來畫一次 ---------- */
  const trash = [], alloc = (o, w, h, mips) => { if (o && o.w === w && o.h === h) return o; if (o) trash.push(o); const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, mips ? Math.min(7, Math.floor(Math.log2(Math.max(w, h))) + 1) : 1, W.info.half ? gl.RGBA16F : gl.RGBA8, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); const fb = gl.createFramebuffer(), rb = gl.createRenderbuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); return { w, h, tex, fb, rb }; };
  let RF = null, MV = null; const mv = { vp: m4.trs([0, 0, 0], [0, 0, 0, 1], 1), x: [1, 0, 0], y: [0, 1, 0], k: 0, org: 0, n: 0 }; { mv.x = v3.norm(v3.cross([0, 1, 0], MIR.n)); mv.y = v3.cross(MIR.n, mv.x); }
  const FLIP = new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * GY, 0, 1]);
  const into = (t, f) => { gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, t.w, t.h); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); f(); };
  const skyRays = (y = 1) => { const f = cam.fwd || v3.mul(cam.back, -1), n = cam.tn || 0.5, a = W.aspect, s = cam.side || 0, l = cam.lift || 0, k = (v) => [v[0], v[1] * y, v[2]]; return { uF: k(v3.mad(v3.mad(f, cam.right, -s * n * a), cam.up, -l * n)), uX: k(v3.mul(cam.right, n * a)), uY: k(v3.mul(cam.up, n)) }; };
  const cloths = (u, self) => { gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); if (S.him.on && S.him.a > 0.02 && S.him.top && (self || !S.him.under)) { cloth(u, S.him.top, 1 - clamp(S.him.a)); if (!self && S.him.a > 0.5) { gl.disable(gl.BLEND); gl.colorMask(false, false, false, true); cloth({ ...u, uOnly: 1 }, S.him.top); gl.colorMask(true, true, true, true); gl.enable(gl.BLEND); } } if (self && S.me.on && S.me.top) cloth(u, S.me.top); };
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

  // 廚房隔著花玻璃看，燈影十幾格重算一次就夠；看不到廚房的時候不算
  let cold = true; W.plug.calm = () => { if (S.hall.near() <= 0) return (cold = true); if (cold || st.frame % 12 === 0) return (cold = false); return true; };
  const queue = [];                                                            // 等一下才載的
  // 一次載三樣，載完一樣再拿下一樣。全到齊了 full 就是 true
  S.more = () => W.helper.then(() => Promise.all([0, 1, 2].map(async () => { while (queue.length) await queue.shift()().catch(() => {}); }))).then(() => { S.full = true; });
  S.hall = {
    X0: M0, X1: M1, own: (k) => (own[k] ??= new Shape()), pack,
    // 牆碰到亮著的窗，就切成洞外面的幾塊
    holes: (r) => HOLES.reduce((l, h) => l.flatMap(([a, b, c, d]) => { const x0 = Math.max(a, h[0]), x1 = Math.min(b, h[1]), y0 = Math.max(c, h[2]), y1 = Math.min(d, h[3]); return x0 >= x1 || y0 >= y1 ? [[a, b, c, d]] : [[a, x0, c, d], [x1, b, c, d], [x0, x1, c, y0], [x0, x1, y1, d]].filter(([p, q, e, f]) => q - p > 1e-6 && f - e > 1e-6); }), [r]),
    walls: (a, b) => [[a, BACK[0], GY, TOP], [BACK[0], BACK[1], BACK[3], TOP], [BACK[1], b, GY, TOP], [SHOPW[1], -1.285, GY, TOP], [SHOPW[0], SHOPW[1], GY, SHOPW[2]], [SHOPW[0], SHOPW[1], SHOPW[3], TOP], [SHOPD[1], SHOPW[0], GY, TOP], [SHOPD[0], SHOPD[1], SHOPD[3], TOP], [M0 + 1e-4, SHOPD[0], GY, TOP]],
    programs(prog, C, VS) { C = '#define HALL 1\n' + C; prog('hBack', VS, fsBack(C)); prog('hShop', VS, fsShop(C)); prog('hRoom', VS, fsRoom(C)); prog('hNook', VS, fsNook(C)); prog('hGlass', VS, fsGlass(C)); prog('hCloth', VS, fsCloth(C)); prog('hJar', VS, fsJar(C)); prog('hFur', VS_FUR, fsFur(C)); prog('hMan', VS_MAN, FS_OUT, { TEX: 1, HALL: 1 }); prog('hCoat', VS_MAN, FS_OUT, { TEX: 1, HALL: 1, COAT: '1.7010' }); prog('hEye', VS, fsEye(C)); prog('hMir', VS, fsMir(C)); prog('hSky', VS_SKY, FS_SKY); prog('hExit', 'uniform mat4 uVP;uniform vec3 uC,uRight;uniform vec2 uSz;out vec2 vQ;void main(){vQ=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;gl_Position=uVP*vec4(uC+uRight*vQ.x*uSz.x+vec3(0.,vQ.y*uSz.y,0.),1.);}', FS_EXIT); },
    build(s, o) {
      const mk = (k) => (own[k] ??= new Shape()), one = (f) => { const q = new Shape(); f(q); return q.mesh(G); }; outside(s, mk, o); buildBack(s, o.R); pins(s, BOARD); printed = createInk(G, { BOARD, PLATE }); textures(); room = shopRoom(G); mesh.shopStand = one(shopStand);
      const X = { shutter: 2.5, pot: 0.93, scallion: -0.9, crate: 5.98, mailid: MAIL[0], leaves: PLANT[0], net: NET[0], needle: DIALC[0], flapA: PARCEL[0], flapB: PARCEL[0], flap: 1.86, lid: STOOL[0] }; for (const k in own) own[k] = { mesh: own[k].mesh(G), x: X[k] ?? 0 };
      const b = new Shape(); buildBlank(b); mesh.blank = pack(G, b);
      const ground = (a, c) => one((q) => q.quad([a, GY, ZW], [c, GY, ZW], [c, GY, ZB], [a, GY, ZB], [0, 1, 0], [[a, ZW], [c, ZW], [c, ZB], [a, ZB]], [1, 1, 1], 1)); mesh.ground = ground(M0, M1); mesh.groundB = ground(-UNIT / 2, UNIT / 2);
      mesh.vpane = one((q) => face(q, DISPLAY[0] + 0.016, DISPLAY[1] - 0.016, DISPLAY[2] + 0.016, DISPLAY[3] - 0.016, VEND[2] - 0.009, 6, { d: 1 })); mesh.shopFar = one((q) => { q.wall(SHOPW[0], SHOPW[1], SHOPW[2], SHOPW[3], ZW + 0.03, [0.86, 0.60, 0.36], 11); q.wall(SHOPD[0], SHOPD[1], -0.42, SHOPD[3], ZW + 0.03, [0.72, 0.50, 0.30], 11); });
      mesh.mir = one((q) => q.grid(36, 5, (u, v) => { const a = u * 6.28318, k = v * MIR.r, c = Math.cos(a), d = Math.sin(a), p = v3.mad(v3.mad(v3.mad(MIR.c, mv.x, c * k), mv.y, d * k), MIR.n, 0.05 * (1 - v * v) - 0.018); p.uv = [c * v, d * v]; return p; }, [1, 1, 1], 6));
      mesh.bulb = one((q) => blob(q, [LAMP[0], LAMP[1] + 0.035, LAMP[2]], [0.032, 0.036, 0.032], [1, 0.80, 0.52], 11)); mesh.cord = one((q) => { tube(q, (t) => [LAMP[0] - 0.13 - 0.23 * t, mix(LAMP[1] + 0.02, LAMP[1] - 0.05, Math.sin(t * 3.14)), LAMP[2]], 0.0025, [0.75, 0.70, 0.62], 6, 10); tube(q, (t) => [CORD[0], mix(CORD[1] + 0.05, LAMP[1] + 0.02, t), CORD[2]], 0.0025, [0.80, 0.75, 0.66], 6, 4); blob(q, CORD, [0.017, 0.040, 0.017], [0.86, 0.76, 0.58], 6); });
      mesh.blind = one((q) => face(q, -1, 1, -1, 1, 0, 6, { d: 1 }));
      const wp = (r, z) => G.mesh({ P: new Float32Array([r[0], r[2], z, r[1], r[2], z, r[1], r[3], z, r[0], r[3], z]), N: new Float32Array([0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1]), U: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), I: new Uint16Array([0, 1, 2, 0, 2, 3]) }); mesh.win = wp(SHOPW, ZW + 0.005); mesh.dgl = wp([SHOPD[0] + 0.09, SHOPD[1] - 0.09, -0.42, 1.05], -1.88); S.paintCard(22, { name: T.gadgets.plate.back[1] });
      // 先載一走進來就看得到的這一側；其他的排隊，等可以走進巷子以後再來（more），先看得到的先來
      const quiet = () => { /* 沒載到，就少這一樣 */ }; props.add('main', 'door22', 30); props.add('main', 'front', 26); props.add('main', 'ours', 22); press(0, W.image); press(1, W.image);
      queue.push(() => props.add('main', 'plants', 20), () => props.add('main', 'shopf', 26), () => W.load('shopr').then((parts) => { for (const q of parts) mesh[q.g.name] = q.mesh; }).catch(quiet),
        () => Promise.all([W.load('man'), W.load('coat'), W.load('umbrella'), W.sheet('drops_n.jpg'), W.load('bag').catch(() => [])]).then(([a, a2, b, k, e]) => { man = Object.fromEntries([...a, ...a2, ...b, ...e].map((o) => [o.g.name, o])); man.drops = k; }).catch(quiet),
        () => props.add('main', 'vend', 24), () => props.add('main', 'shop', 20), () => press(2, W.sheet), () => press(3, W.sheet), () => props.add('main', 'facade', 22), () => props.add('main', 'win', 20), () => props.add('main', 'high', 34, HIGH.main).then(() => props.add('gap', 'high', 34, HIGH.gap)),
        () => W.load('rooms').then((parts) => { rooms = { since: performance.now() }; for (const q of parts) { rooms[q.g.name.slice(3)] = q.mesh; q.mesh.near = q.g.base; } }).catch(quiet),
        () => Promise.all([W.load('cat'), W.sheet('fur.webp')]).then(([q, k]) => { kitty = Object.fromEntries(q.map((o) => [o.g.name, o])); kitty.fur = k; kitty.info = { eye: [0.0195, 0.0030, -0.0290] }; }).catch(quiet),
        () => props.add('main', 'bike', 20), () => props.add('main', 'rice', 22), () => props.add('gap', 'phone', 18), () => props.add('gap', 'handset', 18), () => props.add('gap', 'gap', 22), () => props.add('main', 'gas', 14, { gasA: [[-8.12, GY, -7.66]], gasB: [[-7.76, GY, -7.68, 25]] }).then(() => props.add('gap', 'gas', 14, { gasA: [[-4.72, GY, -7.67]], gasB: [[-4.36, GY, -7.66, -30]] })));
    },
    // 22 號離得很遠、或不在畫面裡的時候，玻璃裡的廚房就不用畫
    near: () => Math.max(S.near, S.nearR),
    uniforms(X) {
      layout(); const e = cam.eye, d = v3.len(v3.sub(e, [0.06, 0.3, ZW])), c = m4.pt(cam.vp, [0.06, 0.3, ZW]), a = [[-1.3, 0], [0.6, 0], [0.06, 1.1], [0.06, -1]].map((p) => m4.pt(cam.vp, [p[0], p[1], ZW])), k = smooth(11.5, 8.5, d); S.near = Math.abs(e[0] + 0.3) < 3.2 || a.some((p) => p[3] > 0 && Math.abs(p[0]) < 1.25) ? k : 0; S.nearR = c[3] > 0 ? k * smooth(1.7, 1.15, Math.abs(c[0])) * smooth(1.9, 1.2, Math.abs(c[1])) : 0;
      const cold = v3.mul([0.30, 0.55, 0.85], 0.30 * (1 - S.lit)), warm = v3.mul([1, 0.62, 0.30], 1.9 * S.lit), sh = v3.mul([1, 0.66, 0.36], 1.75 * S.shop), lb = v3.mul([1, 0.68, 0.38], 0.85 * S.lit), mk = Object.values(MARKS).flatMap(([x, z], i) => [x, z, 0.30, (S.away === i + 1 ? 0 : 0.10) * S.mark * (0.75 + 0.25 * Math.sin(st.t * 1.4 + i))]), more = [0, 1, 2].flatMap((i) => S.spots[i] || [0, 0, 0, 0]);
      const L = [...S.mains.map((x) => x + 3.6), ...S.blanks.filter((b) => b.c > b.lo - 0.3 && b.c < b.hi + 0.3).map((b) => b.c)].sort((p, q) => Math.abs(p - e[0]) - Math.abs(q - e[0])).slice(0, 4), lamps = new Float32Array(8); L.forEach((x, i) => lamps.set([x, S.lamps * (1 - 0.5 * S.dawn)], i * 2)); S.lampX = L;
      const ph = S.blanks.map((b) => b.c + PHONE[0]).sort((p, q) => Math.abs(p - e[0]) - Math.abs(q - e[0]))[0] ?? 99, h = S.hand, ex = S.exit, man = (o, r, k) => [o.x, o.z, r, k], dw = S.dawn, col = (p, q) => v3.mix(p, q, dw), s0 = X.street * (1 + st.flash * 5);
      return { uRs: new Float32Array([DX - 0.235, DX + 0.355, 0.006, 1.002, ...SHOPW, SHOPD[0] + 0.09, SHOPD[1] - 0.09, -0.42, 1.05]), uGs: new Float32Array([...v3.add(cold, warm), ...sh, ...v3.mul(sh, 0.75)]), uRo: DISPLAY, uZo: VEND[2] - 0.014, uGo: v3.mul([0.86, 0.96, 1.0], 2.1 * S.vend),
        uLb: new Float32Array([LAMP[0], LAMP[1] + 0.02, LAMP[2], 1, -2.62, 1.00, ZW - 0.185, 1, ph, 0.86, ZB + 0.20, 1, ...h.p, 0, ex.x, 0.75, -4.9, 0, RICE[0], RICE[1] - 0.02, RICE[2], 1, -5.4, 1.89, ZW - 0.40, 0]), uLbC: new Float32Array([...lb, 0.20, 0.125, 0.062, 0.115, 0.150, 0.165, ...v3.mul([1, 0.82, 0.62], h.a), ...v3.mul([1, 0.88, 0.72], ex.a * 7), 0.62, 0.40, 0.21, ...v3.mul([1, 0.80, 0.55], 0.05 + 0.10 * S.shop)]),
        uMk: new Float32Array([...mk, ...more]), uPud: PUD, uCard: S.card, tC: tex.card, uLit: S.lit, uOr: [M0 - S.ring.R.len / 2, M1 + S.ring.L.len / 2, S.mains[1], S.mains[2]], uStL: lamps, uStP: [0, 3.5, -5.4], uRp: new Float32Array(rips.flatMap((r) => { const t = st.t - r.t; return [r.x, r.z, t, t < 1.8 ? r.a * (1 - t / 1.8) : 0]; })), uMan: new Float32Array([...man(S.me, 0.24, S.me.on ? 0.40 : 0), ...man(S.him, 0.24, S.him.on && !S.him.under ? 0.45 * S.him.a : 0), 0.93 - 0.10 * O('pot') + S.org(e[0]), -2.16 - 0.25 * O('pot'), 0.15, 0.55 * smooth(0, 0.4, O('pot'))]), uSha: [S.me.x, S.me.z, S.exit.x > S.me.x ? -6 : 6, S.sha],
        uMist: [...col([0.0125, 0.0185, 0.0265], [0.165, 0.185, 0.225]), S.fog], uSky: v3.mul(col([0.040, 0.062, 0.088], [0.340, 0.380, 0.470]), s0), uZen: col([0.020, 0.022, 0.030], [0.230, 0.250, 0.310]), uCut: [-1e4, 1e4], uSe: [M0, 1 / MAIN, 0, 0], uBk: 0, tEv: tex.env || tex.none, tSh: tex.touch || tex.full, tD: tex.grit || tex.flat, uFlp: 0, uMir: S.mir, uShine: S.shine, uOn: 1, uKeep: -9, uNear: 0, uX0: 0, uWipe: [-0.93, 0.60, 0.235, S.wipe], uVPr: cam.vp, tRf: RF ? RF.tex : tx.noise };
    },
    mirror,
    scene: (kit) => scene(kit, { vp: cam.vp, eye: cam.eye, u: { tRf: RF ? RF.tex : tx.noise, uShine: RF ? S.shine : 0 }, near: S.near, ground: true, mir: true, fine: 13, sky: skyRays() }),
    last(kit, set) {
      const e = cam.eye, far = (x, a, z = ZW) => smooth(2.2, 5, Math.hypot(e[0] - x, e[2] - z)) * a; set = { ...set, uRight: cam.right }; const haze = (o, n = 'haze') => { use(n).set({ ...set, ...o }); G.strip(4); }, rain = kit.X.rain, more = (W.info.Q > 1 ? 1500 : 950) * W.info.scale;
      for (const x of S.mains) { if (Math.max(x + M0 - e[0], e[0] - x - M1) > 27) continue; const f = Math.exp(-Math.max(0, Math.abs(e[0] - x) - 6) * S.fog * 0.7); if (Math.abs(x - 5 - e[0]) < 15) { const g = use('hGlass'); g.set({ ...set, uM: at(x) }); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); mesh.win.draw(); mesh.dgl.draw(); gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE); }
        kit.haze(set, x, f); let k = far(x + DX, f); if (k > 0.01) haze({ uC: [x + DX + 0.06, 0.5, -2.2], uSz: [1.2, 1.5], uCol: v3.mad(v3.mul([1, 0.62, 0.30], 0.026 * k * S.lit), [0.3, 0.55, 0.85], 0.004 * k * (1 - S.lit)) }); k = far(x - 5, S.shop * f); if (k > 0.01) haze({ uC: [x - 5.0, 0.35, -2.4], uSz: [2.0, 1.7], uCol: v3.mul([1, 0.66, 0.36], 0.020 * k) }); k = far(x + 1.86, S.vend * f, ZB); if (k > 0.01) haze({ uC: [x + 1.86, 0.1, VEND[2] + 0.25], uSz: [1.1, 1.35], uCol: v3.mul([0.72, 0.90, 1], 0.012 * k) });
        if (rain > 0.01 && Math.abs(x - e[0]) < 14) { use('drip').set({ ...set, uX0: x }); kit.quads(44); } }
      for (const x of S.lampX || []) { const k = Math.exp(-Math.max(0, Math.abs(x - e[0]) - 6) * S.fog * 0.6) * S.lamps; haze({ uC: [x, 3.45, -5.4], uSz: [1.0, 1.0], uCol: v3.mul([0.034, 0.048, 0.056], k) }); haze({ uC: [x, 1.9, -5.4], uSz: [1.7, 2.3], uCol: v3.mul([0.0095, 0.0135, 0.016], k * smooth(1.2, 4, Math.abs(x - e[0]) + Math.abs(e[2] + 5.4))) }); }
      if (rain > 0.01) { use('rain').set({ ...set }); kit.quads(Math.round(more)); use('splash').set(set); gl.bindVertexArray(null); gl.drawArrays(gl.POINTS, 0, 1100); }
      if (S.exit.a > 0.005) { const x = S.exit.x, d = Math.abs(x - e[0]), c = v3.mul([1, 0.84, 0.62], 0.75 * S.exit.a); haze({ uC: [x, GY + 3.6, -4.9], uRight: [0, 0, 1], uSz: [3.6, 3.6], uCol: v3.mul([1, 0.88, 0.72], 0.805 * S.exit.a) }, 'hExit'); haze({ uC: [x, 0.5, -4.9], uSz: [5.2, 4.2], uCol: v3.mul(c, 0.16 * smooth(0.6, 3, d)) }); }
      // 販賣機的玻璃平平的，手上那盞小燈會正好反在中間那一罐的字上，所以調弱
      { const gv = { vp: cam.vp, eye: e }; gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); for (const x of S.mains) { if (Math.max(x + M0 - e[0], e[0] - x - M1) > 12) continue; props.glass('main', kit.U, gv, x); if (props.get('vendlit') && Math.abs(x + 1.86 - e[0]) < 10) { use('hJar').set({ ...kit.U, uLbC: kit.U.uLbC.map((c, i) => (i > 8 && i < 12 ? c * 0.15 : c)), uM: at(x) }); mesh.vpane.draw(); } } gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE); }
      for (const f of S.food ? [S.food, ...S.foods] : S.foods) if (f.s > 0.01) for (const q of f.parts) if (q.g.kind === 'glass') { gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); use('hJar').set({ ...kit.U, uM: m4.trs(f.p, f.q, f.s) }); q.mesh.draw(); gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE); }
      if (S.food && S.glow > 0.01) { const c = v3.add(S.food.p, [0, 0.03, 0]); haze({ uC: c, uSz: [0.26, 0.26], uCol: v3.mul([1, 0.74, 0.46], 0.052 * S.glow) }); haze({ uC: c, uSz: [0.80, 0.75], uCol: v3.mul([1, 0.66, 0.38], 0.010 * S.glow) }); }   // 食材浮上來的那一點光
      const F = cam.fwd || [0, 0, 1]; if (S.umbrella > 0.01 && F[1] + (cam.tn || 0.5) > 0.42) { S.lid = mine(); cloths({ ...kit.U }, false); cloth(kit.U, S.lid); gl.depthMask(true); gl.disable(gl.BLEND); bones(kit, kit.U, S.lid); gl.enable(gl.BLEND); gl.depthMask(false); } else cloths({ ...kit.U }, false);
      gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE);
    },
  };
  // 貓：頭跟著你，偶爾慢慢眨眼；被摸的時候看向牠想帶你去的那扇門
  S.step = (dt) => { layout(); if (S.him.on) { S.him.w.move(dt, S.him, st.t); if (!S.him.under && S.him.a > 0.5) for (const f of S.him.w.fell) S.splash(f.x, f.z, 0.55 * Math.min(1, f.k)); } const g = S.gaze || [cam.eye[0] - S.org(cam.eye[0]), cam.eye[1], cam.eye[2]], d = v3.sub(g, hub), y = clamp(Math.atan2(-d[0], -d[2]) * DEG, -78, 78), x = clamp(Math.atan2(d[1], Math.hypot(d[0], d[2])) * DEG, -25, 28); head = quat.slerp(head, ang(x, y), reduced ? 1 : 1 - Math.exp(-dt * 2.4)); blink -= dt; if (blink < 0) blink = 3 + Math.random() * 4; };
  S.debug = () => ({ RF, MV, mv }); S.cat = hub; return S;
}
