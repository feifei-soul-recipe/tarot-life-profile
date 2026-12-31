/* 門外的巷子：下著雨的夜裡，一扇亮著燈的門。
   門和窗的玻璃裡，是真的廚房（先把屋裡畫成一張小圖，再隔著壓花玻璃看它）；地上的倒影也是。
   座標和 world.js 相同：公尺，檯面 y=0。從巷子往屋裡看，+x 在左邊。 */
import { LIT, VS } from '../shaders.js';
import { v3, quat, m4, clamp, mix, smooth } from '../world.js';
import { createProps } from '../lane/props.js';

export const ZW = -1.905, GY = -1.02, TOP = 4.3, ZB = -7.9;                 // 牆面、巷子的地面、牆頂；ZB：對面那排房子的牆（只有配方巷大廳看得到）
const HOLE = [-0.41, 0.53, GY, 1.18], WIN = [-1.285, -0.585, 0.185, 1.135], SHUT = [1.42, 3.7, GY, 1.32];   // 門洞、窗洞、鐵捲門
const GLASS = [-0.235, 0.355, 0.006, 1.002], LEAF = [-0.343, 0.463], PANE = [-1.235, -0.635, 0.24, 1.08];
const EAVE = { x0: -1.62, x1: 1.24, y0: 1.66, y1: 1.47, z: -2.66, pitch: 0.076 };                            // 鐵皮雨遮

/* ---------- 著色器 ----------
   HALL：配方巷大廳（js/lane/）才會打開的段落：對面的房子、會重複出現的巷子、真的倒影。第二夜不會用到 */
const COMMON = LIT + `
const float ZW=${ZW.toFixed(3)},GY=${GY.toFixed(2)};
uniform sampler2D tTI,tNo;uniform vec4 uRa,uRb,uGap;uniform vec3 uGa,uGb,uStP,uStC,uSky;uniform float uRain,uOpen,uWet;uniform mat4 uVPx;
#ifdef HALL
const float ZB=${ZB.toFixed(3)},TOP=${TOP.toFixed(2)};
uniform vec4 uOr,uRs[3],uMk[7],uPud,uMist,uRo,uRp[6],uMan[3],uLb[7],uSha;uniform vec3 uGs[3],uLbC[7],uGo;uniform vec2 uCut,uStL[4];uniform float uZo,uCard,uMir,uShine,uFlp;uniform sampler2D tC,tRf;uniform mat4 uVPr;
// 巷子會繞回來，同一段會重複出現。gO：這一點屬於哪一段；LOC：換成那一段自己的座標
float gO=0.;float org(float x){return x>uOr.y?uOr.z:x<uOr.x?uOr.w:0.;}
#define LOC(p) ((p)-vec3(gO,0.,0.))
// 迷惘那一圈，字左右相反。一張大圖橫的分成 uFlp 格，每一格自己翻
// 巷口的光（uLb[4]）：在 x 的那一面立著，越高越淡，靠牆也淡一點
vec3 dawnAt(vec3 Q){float y=max(Q.y-GY,0.),z=(Q.z-uLb[4].z)/3.1;return uLbC[4]*.115*exp(-y*.46)*(1.-.55*min(z*z,1.));}
uniform sampler2D tEv,tSh;uniform vec4 uSe;                        // uSe：這一段從哪裡開始、多寬（倒數）、用上半張還是下半張圖
// 四周的樣子：巷子先畫成一張全景（tEv），沿著反射的方向碰到哪面牆，就看圖上的那裡
vec3 around(vec3 P,vec3 R,float r){vec3 a=max(abs(R),1e-3),b=vec3(9.-P.x*sign(R.x),R.y>0.?8.-P.y:P.y-GY,R.z>0.?ZW-P.z:P.z-ZB);vec3 t=max(b,.05)/a,d=normalize(P+R*min(t.x,min(t.y,t.z))-vec3(0.,.35,-4.9));float v=clamp(acos(clamp(d.y,-1.,1.))*.31831,.03,.97);vec3 c=textureLod(tEv,vec2(atan(d.z,d.x)*.15915+.5,(v+uSe.z)*.5),r*5.2).rgb;return c*c*6.;}
// 東西靠著牆、站在地上，縫裡會暗下去（tSh 的三個顏色：地面、我們這面牆、對面的牆）
float touch(vec3 P,int k){float u=(P.x-uSe.x)*uSe.y,v=k==0?(P.z-ZB)/(ZW-ZB):(P.y-GY)/(TOP-GY);return texture(tSh,vec2(clamp(u,.001,.999),(clamp(v,.004,.996)+uSe.z)*.5))[k];}
vec2 tu(vec2 u){float a=u.x*uFlp,b=floor(a);return uFlp>0.?vec2((b+1.-a+b)/uFlp,u.y):u;}
#else
#define LOC(p) (p)
#define tu(u) (u)
#endif
#ifdef COAT
// 大衣：每一點都記著從哪一邊看得到外面（gV），被皺褶、手臂、圍巾擋住的那一邊，燈就照不進去。nd：呢料的毛會把光往暗的那一面帶過去一點，明暗交界是軟的
in vec3 vB;uniform float uFace;vec4 gV=vec4(0.,0.,0.,1.);float vis(vec3 l){return clamp((gV.w+dot(gV.xyz,l)-.5)*1.6+.5,0.,1.);}float nd(float d){return pow(clamp((d+.08)/1.08,0.,1.),1.60);}
#else
#define vis(l) 1.
#define nd(d) max(d,0.)
#endif
vec3 h3(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xxy+a.yzz)*a.zyx);}
vec3 edge(vec3 a,vec3 b){float c=clamp(dot(a,b),-.9999,.9999);return cross(a,b)*(acos(c)*inversesqrt(1.-c*c));}
// 一塊長方形的光（門上的玻璃、窗），照在 P 上有幾成
float rect(vec3 P,vec3 N,vec4 r){float d=ZW-P.z;if(d<.003)return 0.;vec3 a=normalize(vec3(r.x-P.x,r.z-P.y,d)),b=normalize(vec3(r.y-P.x,r.z-P.y,d)),c=normalize(vec3(r.y-P.x,r.w-P.y,d)),e=normalize(vec3(r.x-P.x,r.w-P.y,d));return max(0.,dot(edge(a,b)+edge(b,c)+edge(c,e)+edge(e,a),N))*.15915;}
float inbox(vec2 p,vec4 r,float s){vec2 a=smoothstep(vec2(-s),vec2(s),p-r.xz)*smoothstep(vec2(-s),vec2(s),r.yw-p);return a.x*a.y;}
// 路燈：被雨遮擋住的地方是暗的
vec3 street(vec3 P,out vec3 L){
#ifdef HALL
 vec3 c=vec3(0.),A=vec3(0.,1e-5,0.);float w=length(fwidth(P));for(int i=0;i<4;i++){float k=uStL[i].y;if(k<.002)continue;vec3 d=vec3(uStL[i].x-gO,uStP.yz)-P;float d2=dot(d,d);if(d2>190.)continue;float t=(1.56-P.y)/max(d.y,.05),s=1.;if(t>0.&&t<1.){vec2 q=P.xz+d.xz*t;s=1.-inbox(q,vec4(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},${EAVE.z.toFixed(2)},ZW+.1),.10+.10*t);}
  if(d2<1.){float h=.031-d.y,r=length(d.xz);s*=mix(step(h,.109-.68*(max(r,.06)-.081))*(h<-.004?smoothstep(.0045,.0015,w):1.)*mix(.10,1.,smoothstep(.238,.222,r)),1.,smoothstep(.15,1.,d2));}      // 燈罩擋住往上的光：罩子外面、瓷礙子、鋼索照不到自己這盞；罩口的鐵絲遠看只剩一顆一顆的亮點，收掉
  vec3 q=uStC*(k*s/d2);c+=q;A+=d*(inversesqrt(d2)*q.g);}L=normalize(A);return c;
#else
 vec3 d=uStP-P;float d2=dot(d,d);L=d*inversesqrt(d2);float t=(1.56-P.y)/max(d.y,.05);float s=1.;if(t>0.&&t<1.){vec2 q=P.xz+d.xz*t;s=1.-inbox(q,vec4(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},${EAVE.z.toFixed(2)},ZW+.1),.10+.10*t);}return uStC*s/d2;
#endif
}
#ifdef COAT
/* 大衣的路燈一盞一盞算。street() 把前後幾盞平均成一個方向，人走到兩盞中間時就變成正上方打下來的光，布只要稍微朝下就全黑，遠看像髒掉一塊一塊。
   路燈在巷子正中間，幾乎都從人的正前方或正後方來，照在布上看不出垂下來的波浪，所以每一盞都往旁邊轉 34 度再照（拍片的人也把主燈放在側面）。
   raw：沒有被擋的光，暗面用它補一點（濕地和雨霧彈回來的）；on：照到布上的；rim：照到毛邊的；L：平均的方向，算反光用 */
void lamps(vec3 P,vec3 N,out vec3 raw,out vec3 on,out vec3 rim,out vec3 L){raw=on=rim=vec3(0.);L=vec3(0.,1e-5,0.);
 for(int i=0;i<4;i++){float k=uStL[i].y;if(k<.002)continue;vec3 d=vec3(uStL[i].x-gO,uStP.yz)-P;float d2=dot(d,d);if(d2>190.)continue;float t=(1.56-P.y)/max(d.y,.05),s=1.42;if(t>0.&&t<1.){vec2 q=P.xz+d.xz*t;s*=1.-inbox(q,vec4(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},${EAVE.z.toFixed(2)},ZW+.1),.10+.10*t);}
  vec3 q=uStC*(k*s/d2),l=d*inversesqrt(d2);l.xz=mat2(.829,-.559,.559,.829)*l.xz;float v=vis(l),n=dot(N,l);raw+=q;on+=q*v*nd(n);rim+=q*v*(.18+.82*nd(n+.45));L+=l*(q.g*v*max(n,.02));}
 L=normalize(L);}
#endif
// 門打開以後，燈光從門縫照出來
vec3 beam(vec3 P,out vec3 L){vec3 c=lamp(P,L);if(P.z>ZW||uOpen<.001)return vec3(0.);float t=(-1.87-P.z)/(uLP.z-P.z);vec2 q=mix(P.xy,uLP.xy,t);return c*inbox(q,uGap,.012+.03*t);}
float ggx(vec3 N,vec3 V,vec3 L,float r,float f0){float a=max(r*r,.002);vec3 H=normalize(L+V);float nl=max(dot(N,L),0.),nv=max(dot(N,V),.03),nh=max(dot(N,H),0.),vh=max(dot(V,H),0.),k=(r+1.)*(r+1.)*.125;float F=f0+(1.-f0)*pow(1.-vh,5.);return F*D(nh,a*a)/((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.)*nl;}
vec2 scr(vec3 Q){vec4 c=uVPx*vec4(Q,1.);return c.xy/max(c.w,.05)*.5+.5;}
vec3 inside(vec2 u,float l){return textureLod(tTI,clamp(u,.004,.996),l).rgb;}
#ifdef HALL
// 對面販賣機亮著的那一塊
float rectB(vec3 P,vec3 N,vec4 r){float d=P.z-uZo;if(d<.003)return 0.;vec3 a=normalize(vec3(r.x-P.x,r.z-P.y,-d)),b=normalize(vec3(r.y-P.x,r.z-P.y,-d)),c=normalize(vec3(r.y-P.x,r.w-P.y,-d)),e=normalize(vec3(r.x-P.x,r.w-P.y,-d));return max(0.,-dot(edge(a,b)+edge(b,c)+edge(c,e)+edge(e,a),N))*.15915;}
#endif
// 屋裡的光照在 P 上：門、窗、門縫
vec3 to(vec3 P,vec4 R,float z){return normalize(vec3(clamp(P.xy,R.xz,R.yw),z)-P);}
vec3 warm(vec3 P,vec3 N,vec3 V,float r,float f0,float ao,out vec3 sp){vec3 e=uGa*rect(P,N,uRa)*vis(to(P,uRa,ZW))+uGb*rect(P,N,uRb)*vis(to(P,uRb,ZW)),L;vec3 b=beam(P,L);b*=vis(L);sp=b*ggx(N,V,L,r,f0);
 for(int i=0;i<2;i++){vec4 R=i==0?uRa:uRb;vec3 rf=reflect(-V,N);float d=ZW-P.z;vec2 q=rf.z>.02?P.xy+rf.xy*d/rf.z:P.xy+rf.xy*9.;vec3 T=vec3(clamp(q,R.xz,R.yw),ZW)-P;float t2=dot(T,T);T*=inversesqrt(t2);float w=(R.y-R.x)*(R.w-R.z)*max(T.z,0.)/(t2+.05);float rr=clamp(r+.30/sqrt(t2+.2),.05,1.);sp+=(i==0?uGa:uGb)*w*ggx(N,V,T,rr,f0)*step(.003,d);}

#ifdef HALL
 for(int i=0;i<3;i++){vec4 R=uRs[i];if(abs(P.x-(R.x+R.y)*.5)>5.5)continue;float d=ZW-P.z,cl=smoothstep(.10,.55,d);e+=uGs[i]*rect(P,N,R)*cl*vis(to(P,R,ZW));vec3 rf=reflect(-V,N);vec2 q=rf.z>.02?P.xy+rf.xy*d/rf.z:P.xy+rf.xy*9.;vec3 T=vec3(clamp(q,R.xz,R.yw),ZW)-P;float t2=dot(T,T);T*=inversesqrt(t2);float w=(R.y-R.x)*(R.w-R.z)*max(T.z,0.)/(t2+.05);sp+=uGs[i]*w*ggx(N,V,T,clamp(r+.30/sqrt(t2+.2),.05,1.),f0)*cl;}
 if(abs(P.x-(uRo.x+uRo.y)*.5)<6.){float d=P.z-uZo;e+=uGo*rectB(P,N,uRo)*vis(to(P,uRo,uZo));vec3 rf=reflect(-V,N);vec2 q=rf.z<-.02?P.xy-rf.xy*d/rf.z:P.xy+rf.xy*9.;vec3 T=vec3(clamp(q,uRo.xz,uRo.yw),uZo)-P;float t2=dot(T,T);T*=inversesqrt(t2);float w=(uRo.y-uRo.x)*(uRo.w-uRo.z)*max(-T.z,0.)/(t2+.05);sp+=uGo*w*ggx(N,V,T,clamp(r+.30/sqrt(t2+.2),.05,1.),f0)*step(.003,d);}
 // 小燈：0、1、5 釘在牆上（後門、布告欄、米行），中間三盞會動（電話亭、手邊的光、巷口）。w=1 是有燈罩的，只照下面。6 是書店的燈箱，一整條的，布篷底下照不到
 for(int i=0;i<7;i++){vec3 l=uLb[i].xyz-P;if(i>1&&i<5)l.x-=gO;if(i==6)l.x-=clamp(l.x,-.74,.74);float d2=dot(l,l);if(d2>(i!=4?34.:520.)||uLbC[i].g<.0005)continue;l*=inversesqrt(d2);vec3 k=uLbC[i]*mix(1.,smoothstep(.10,.70,l.y),uLb[i].w)/max(d2,.05);if(i==6){float d=ZW-P.z;k*=d<.64?smoothstep(-.07,-.035,P.y-1.60+.44*d):smoothstep(-.10,.25,P.y-1.33+(d-.62)*1.1);}k*=vis(l);e+=k*nd(dot(N,l));sp+=k*ggx(N,V,l,max(r,.12),f0);}
#endif
 sp*=ao;return e*ao+b*nd(dot(N,L));}
`;

export const COVER = [3.12, -3.34];                                                   // 大廳的人孔蓋在哪裡（x、z）
export const FS_OUT = COMMON + `
in vec3 vW,vN;in vec2 vU,vL;in vec4 vC;in float vS;out vec4 o;uniform sampler2D tG,tP,tK;
#ifdef FINE
in vec3 vO;
#endif
#ifdef HALL
uniform float uOn;
#endif
#ifdef TEX
uniform sampler2D tA,tN;uniform float uNS,uRg,uMetal;
#ifdef HALL
uniform float uKeep;
#endif
uniform float uBk,uOff;                                                              // uBk：明暗也烘在貼圖裡，頂點記著哪裡是金屬；2 是會透光的葉子；3 是印好的東西（lane/ink.js）：透明度真的是透明度，會亮的記在頂點上。uOff：剛載好的時候，一點一點出現
#endif
#ifdef HALL
uniform sampler2D tD;
float cap(vec2 p,vec2 a,float w){p=abs(p)-a;return length(max(p,0.))-w;}
// 人孔蓋的高低：外框、溝、一圈邊、一塊一塊的防滑紋、兩個提孔、中間一滴水
float lidH(vec2 p){float l=length(p);vec2 q=p/.047,c=floor(q),f=(fract(q)-.5)*.047;if(mod(c.x+c.y,2.)>.5)f=f.yx;float a=smoothstep(.0,-.0035,cap(f,vec2(.0125,.0035),.0045)),b=smoothstep(.0,.004,l-.092)*smoothstep(.0,-.004,l-.283),k=smoothstep(.0,.004,cap(vec2(abs(p.x)-.200,p.y),vec2(.012,.0),.017));
 a*=b*k;a=max(a,smoothstep(.0045,.0015,abs(l-.0885)));a=max(a,smoothstep(.0100,.0055,abs(l-.2995)));vec2 d=vec2(p.x,-.010-p.y);d.x*=1.+smoothstep(.0,-.052,d.y)*2.2;a=max(a,smoothstep(.0365,.0315,length(d*vec2(1.,d.y<0.?.62:1.))));
 float g=smoothstep(.0045,.0015,abs(l-.3185));a=mix(a*.62+.34,.62,smoothstep(.318,.3215,l));a*=1.-g;float s=cap(vec2(abs(p.x)-.200,p.y),vec2(.011,.0),.0065);return a*smoothstep(-.002,.002,s);}
#endif
// 雨打在積水上：一圈一圈
vec2 rings(vec2 p,float s,float sd){vec2 q=p*s,c=floor(q),a=vec2(0.);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=c+vec2(x,y);vec3 h=h3(g+sd);float T=uT*(.85+.5*h.z)+h.x*9.,n=floor(T),t=T-n;vec3 k=h3(g+n*7.13+sd);if(k.z>uRain)continue;vec2 d=(q-g-.2-.6*k.xy);float l=length(d)+1e-4,w=(l-t*1.05);a+=d/l*sin(w*34.)*exp(-w*w*70.)*(1.-t)*(1.-t);}return a;}
void main(){

#ifdef HALL
 if(vW.x<uCut.x||vW.x>uCut.y)discard;gO=org(vW.x);
#endif
 vec3 V=normalize(uEye-vW),N=normalize(vN),P=LOC(vW);
#ifdef HALL
 // 正面看面的方向，不看點的順序：倒影是翻過來畫的，順序會相反
 vec3 Ng=cross(dFdx(vW),dFdy(vW));if(dot(Ng,V)<0.)Ng=-Ng;if(dot(N,Ng)<0.)N=-N;vec3 N0=N;
#else
 if(!gl_FrontFacing)N=-N;
#endif
 // 很細的東西，邊緣的取樣點會落在外面，頂點的顏色和明暗會被推算成很大的負數，畫面上就閃一塊白：先夾在 0 到 1
 vec4 C=clamp(vC,0.,1.);float ao=C.a,r=.6,f0=.04,tr=0.,mt=0.,rf=1.,dw=0.;vec3 alb=pow(C.rgb,vec3(2.2)),em=vec3(0.);int m=int(vS*255.+.5);float px=length(fwidth(P));
#ifdef TEX
 if(uOff>0.&&uBk<2.5&&ign(gl_FragCoord.xy)<uOff)discard;vec2 uv=vU;float A=1.,gw=0.;
#ifdef HALL
 if(vW.y<uKeep)discard;                                                             // 人影只借用頭：脖子以下是大衣
#endif
#ifdef HALL
 if(uBk>2.5&&uFlp>.5)uv.x=2.*vL.x-uv.x;                                              // 字反過來：每一張圖從自己的正中間翻
#endif
 vec4 ta=texture(tA,uv);alb=ta.rgb*pow(C.rgb*2.,vec3(2.2))*.62;mt=uMetal;
#ifdef COAT
 /* 呢料：貼圖攤開就是紙樣，所以 uv 乘上貼圖的寬就是公尺。人字紋一條 1.15 公分，裡面的斜紋三毫米一道；遠了就看不見，慢慢收掉。w 是呢料（1）還是扣子（0），翻到裡面是深色的裡布。
    裡外看面的順序，不看法線：走路的時候布會扭，兩片交界的地方法線會偏很多。地上的倒影是翻過來畫的，順序相反，所以要靠 uFace */
 vec3 nr=texture(tN,uv).rgb;float w=smoothstep(.60,.80,nr.b),in_=gl_FrontFacing==(uFace>0.)?0.:1.,weave=0.;gV=vec4(vB,C.a);alb=ta.rgb*vec3(1.30,1.12,0.97);ao=ta.a*(.30+.70*ta.a);
 {vec2 q=uv*COAT;float s=q.x/.0115,k=floor(s),h=mod(k,2.)*2.-1.,t=abs(fract((q.y+h*q.x)/.0031)-.5)*2.,f=smoothstep(.0017,.0006,px),g=smoothstep(.0060,.0022,px);vec3 a=texture(tNo,q*6.3).rgb,b=texture(tNo,q.yx*31.+.3).rgb,d=texture(tNo,q*1.1+.7).rgb;
  weave=(t-.5)*f;alb*=mix(1.,(1.+.34*weave+.045*h*g)*(1.+.12*(a.g-.5)*g+.42*(b.r-.5)*f)*(1.+.05*(d.b-.5)),w);alb=mix(alb,vec3(dot(alb,vec3(.33)))*1.25,.30*w*smoothstep(.60,.78,b.g)*f);}
 if(in_>.5){if(vS>.8)discard;                                                       // 背後還有一層布的地方，背面不畫：走路時兩層會互相穿過去
  alb=vec3(.0105,.0100,.0125);ao*=.55;w=0.;nr.b=.45;}
#endif
 if(uBk>2.5){A=ta.a*(1.-uOff);if(A<.02)discard;alb=ta.rgb*pow(C.rgb,vec3(2.2))*.80;gw=step(.75,vS);mt=gw>.5?0.:min(1.,vS*2.125);if(dot(vN,V)<0.&&mt+gw<.01)alb=mix(vec3(.50,.46,.38),alb,.14);}      // 紙的背面：只透過來一點點
 
#ifndef COAT
 else if(uBk>.5){ao*=ta.a;alb*=1.6;mt=vS;if(uBk>1.5)tr=.42;}
 vec3 nr=texture(tN,uv).rgb;
#endif
 vec3 p1=dFdx(P),p2=dFdy(P);vec2 t1=dFdx(uv),t2=dFdy(uv);vec3 c2=cross(p2,N),c1=cross(N,p1),T=c2*t1.x+c1*t2.x,B=c2*t1.y+c1*t2.y;float im=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));vec2 mm=(nr.xy*2.-1.)*uNS;
#ifdef FINE
 // 靠近看：烘好的貼圖放大就糊了，補一層零點幾毫米的紋路（顏色、粗糙、凹凸）。照東西自己的座標貼，東西動了也跟著走；離遠了就不算
 float fk=uBk>.5&&uBk<1.5?smoothstep(.0021,.0007,px):0.;
 if(fk>0.){vec3 a=abs(cross(dFdx(vO),dFdy(vO)));vec2 q=a.x>a.y&&a.x>a.z?vO.zy:a.y>a.z?vO.xz:vO.xy;float l=log2(max(px,1e-6))-.5;vec3 d=textureLod(tNo,q*19.,l+12.25).rgb*.55+textureLod(tNo,q.yx*5.3+.37,l+10.41).brg*.45-.5;alb*=1.+fk*mix(.24,.13,mt)*(d.r*.4+d.b);nr.b=clamp(nr.b+fk*.15*d.g,.0,1.);mm+=(textureLod(tG,q*4.3,l+11.69).rg*2.-1.)*fk*mix(.13,.045,mt);}
#endif
 N=normalize(T*im*mm.x+B*im*mm.y+N*sqrt(max(.05,1.-dot(mm,mm))));r=clamp(nr.b*uRg*.80,.10,1.);f0=mix(.04,.5,mt);
#ifdef HALL
 {vec3 dn=fwidth(N);float d2=dot(dn,dn);r=min(1.,sqrt(r*r+min(.20,.40*d2)));dw=min(.7,.6*sqrt(d2));}      // 很細的邊，遠看只剩一兩個點：反光攤開一點，才不會閃成一條白線、一串珠子
#endif
#else
 if(m==0){ // 二丁掛：小口磚，一塊一塊顏色、角度都差一點
  float w=.227,h=.060,row=floor(vU.y/h);vec2 q=vec2(vU.x/w+.5*mod(row,2.),vU.y/h),id=vec2(floor(q.x),row),f=(fract(q)-.5)*vec2(w,h);vec3 k=h3(id+3.7),k2=h3(floor(vU*vec2(.9,1.3))+9.);vec2 e=vec2(w,h)*.5-.0042-abs(f);float d=min(e.x,e.y),g=smoothstep(-.0010-px*.5,.0014+px*.5,d);
  vec3 a=mix(vec3(.150,.098,.066),vec3(.215,.165,.118),k.x);a=mix(a,vec3(.120,.115,.088),step(.80,k.y)*.8);a*=.80+.34*k.z;vec3 no=texture(tNo,vU*1.7).rgb,n2=texture(tNo,vU*7.1).rgb;a*=.70+.62*no.r;a=mix(a,a*vec3(.50,.56,.50),smoothstep(.50,.74,no.g+.20*(1.-smoothstep(GY,GY+.9,P.y))));
  float bev=smoothstep(.0035,.0,d)*g;vec2 bn=e.x<e.y?vec2(sign(f.x),0.):vec2(0.,sign(f.y));vec2 tl=(k.xy-.5)*.085+(n2.xy-.5)*.22+bn*bev*.75;N=normalize(vec3(-tl.x,-tl.y,-1.)*vec3(-1.,-1.,1.));alb=mix(vec3(.052,.050,.046)*(.7+.6*n2.b),a,g);r=mix(.85,.20+.26*k.z+.20*n2.r,g);ao*=mix(.62,1.,g);rf=g;
  // 雨水順著牆往下流的痕跡（雨遮下面比較乾）
  float dry=inbox(P.xy,vec4(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},-9.,1.62),.10);
#ifdef HALL
  if(N0.z>0.){N.z=-N.z;dry=0.;}
#endif
  r=mix(r*mix(1.,.62,uWet),r,dry);alb*=mix(.72,1.,dry);ao*=mix(1.,.55+.45*smoothstep(0.,.5,1.62-P.y),dry)*(.55+.45*smoothstep(0.,.30,P.y-GY));}
 else if(m==2){ // 水泥、抿石子：台階、窗台、牆上的橫梁
  vec3 no=texture(tNo,vU*.9).rgb,n2=texture(tNo,vU*5.3).rgb;alb*=.62+.55*no.r+.35*(n2.g-.5);N=normalize(N+(n2.rgb-.5)*.20);r=.50+.25*n2.b-.24*uWet*step(.5,N.y);f0=.035;}
 else if(m==3){ // 木頭：順著長邊的紋路
  vec3 g=texture(tNo,vU*vec2(9.,.55)).rgb,g2=texture(tNo,vU*vec2(26.,1.2)).rgb;alb*=.55+.75*g.r*(.55+.9*g2.g);N=normalize(N+vec3((g2.r-.5)*.30,0.,0.));r=.42+.30*g2.b;}
 else if(m==4||m==5){ // 鐵皮雨遮、鐵捲門
  vec3 no=texture(tNo,vU*1.1).rgb,n2=texture(tNo,vU*vec2(.8,6.)).rgb;float ru=smoothstep(.56,.72,no.r*.62+n2.g*.45);if(m==5){float s=vU.y/.078,q=fract(s)-.5;N=normalize(vec3(0.,sin(q*6.2832)*.55,-1.));ao*=.45+.55*smoothstep(.02,.16,.5-abs(q));}alb=mix(alb*(.62+.60*no.g),vec3(.105,.048,.022),ru*.75);r=mix(.34+.18*n2.r,.75,ru);f0=mix(.22,.04,ru);tr=m==4?.05:0.;}
 else if(m==6){vec3 no=texture(tNo,vU*2.3).rgb;alb*=.70+.55*no.r;N=normalize(N+(texture(tNo,vU*11.).rgb-.5)*.10);r=.62;}
 else if(m==7){float v=min(1.,abs(vU.x-.5)*2.);          // 葉子。葉尖比一個像素還細，不設上限會冒出一點一點很亮的綠光
  alb*=.70+.45*texture(tNo,vU*vec2(3.,.6)).r;r=.30;f0=.045;tr=.55;ao*=mix(.75,1.,v);}
 else if(m==8){r=.35;f0=.05;alb*=.75+.5*texture(tNo,vU*1.7).g;}
 else if(m==9){vec4 t=texture(tP,tu(vU));alb=pow(t.rgb,vec3(2.2))*.80;r=.26;f0=.05;}
 else if(m==10){vec4 t=texture(tK,tu(vU));alb=pow(t.rgb,vec3(2.2))*vec3(1.02,.98,.92);if(t.a<.5)discard;r=.90;f0=.02;tr=.10;}
#ifdef HALL
 else if(m==14){ // 馬賽克磚：五公分見方，一塊一塊深淺不同，縫裡卡著灰
  vec2 q=vU/.052,id=floor(q),f=(fract(q)-.5)*.052;vec3 k=h3(id+1.3),no=texture(tNo,vU*.33).rgb,n2=texture(tNo,vU*4.7).rgb;vec2 e=.026-.0021-abs(f);float d=min(e.x,e.y),g=mix(smoothstep(-.0008-px*.5,.0010+px*.5,d),.86,smoothstep(.010,.028,px));
  alb*=(.74+.40*k.x)*(.72+.46*no.r);alb=mix(alb,alb*vec3(.60,.63,.56),smoothstep(.52,.84,no.g+.24*(1.-smoothstep(GY,GY+1.1,P.y))));alb*=mix(1.,.66+.5*texture(tNo,vec2(vU.x*1.9,vU.y*.10)).b,.8);alb=mix(alb*vec3(.62,.60,.56),alb,g);N=normalize(N+vec3((k.xy-.5)*.07,0.));r=mix(.80,.20+.22*k.z+.22*n2.r,g);ao*=mix(.84,1.,g)*(.62+.38*smoothstep(0.,.35,P.y-GY));rf=g;}
 else if(m==15){ // 水溝蓋：鑄鐵的，六十公分一片。有厚度：往格子裡看得到側面，再下面是流過去的水
  vec3 D=-V,k=h3(vec2(floor(vU.y/.576),7.)),no=texture(tNo,vU*2.7).rgb,n2=texture(tNo,vU*13.).rgb;vec2 fw=vec2(fwidth(vU.x),fwidth(vU.y));float b=abs(vU.x),jt=abs(fract(vU.y/.576+.5)-.5)*.576,lod=max(smoothstep(.007,.019,fw.y),smoothstep(.05,.14,fw.x)),H=.032,ht=length(D.xz),sl=max(-D.y,.03)/max(ht,1e-4);
  vec2 hs=vec2(b<.064?.058:.029,.0095)-.0085,q0=vec2(vU.x-(b<.064?0.:sign(vU.x)*.099),(fract(vU.y/.036)-.5)*.036),dr=D.xz/max(ht,1e-4),w=abs(q0)-hs;float d=length(max(w,0.))+min(max(w.x,w.y),0.)-.0085;
  // 格子裡：順著看過去的方向走到側面為止，走得到多深就是多深
  float h=0.;for(int i=0;i<7;i++){vec2 a=abs(q0+dr*h)-hs;h-=length(max(a,0.))+min(max(a.x,a.y),0.)-.0085;}h=max(h,0.);float y=h*sl;vec2 e=q0+dr*h,g=max(abs(e)-hs,0.);g=g.x+g.y>1e-5?normalize(g)*sign(e):vec2(0.,sign(e.y));
  vec3 Ni,ai=alb*(.42+.5*no.r);float oi,ri=.42,fi=.16;if(y<H){Ni=normalize(vec3(-g.x,.10,-g.y));oi=mix(.62,.10,sqrt(y/H));}
  else{vec2 u=vU+dr*.19/sl;vec3 a=texture(tNo,u*vec2(1.1,.5)+vec2(0.,uT*.035)).rgb,c2=texture(tNo,u*vec2(3.7,1.6)+vec2(.3,uT*.06)).rgb;Ni=normalize(vec3((a.x+c2.x-1.)*.42,1.,(a.y+c2.y-1.)*.42));ai=vec3(.010,.011,.011);oi=.20;ri=.09;fi=.04;}
  // 上面：一根一根是圓的，走久了磨得發亮，角落生鏽
  float t=clamp((.018-abs(q0.y))/.0085,0.,1.),bev=smoothstep(.0032,.0,d);vec2 o2=g*bev*.75;vec3 Nt=vec3(-o2.x,1.,-sign(q0.y)*t*t*.34*step(b,.128)-o2.y);float ru=smoothstep(.50,.74,no.g*.62+n2.b*.42),gap=smoothstep(.0016,.0006,abs(b-.1345))+smoothstep(.0020,.0010,jt)*step(b,.1345),out1=smoothstep(.1455,.1500,b);
  Nt.x+=sign(vU.x)*out1*.5;Nt.xz+=(k.xy-.5)*.07+(n2.xy-.5)*.16;vec3 at=mix(alb*(.62+.60*no.r),vec3(.115,.050,.022),ru*.62);float ot=1.-.90*clamp(gap,0.,1.),rt=mix(.20+.22*n2.r,.62,ru),ft=mix(.30,.05,ru);
  float tp=smoothstep(-.55,.55,d/max(max(fw.x*abs(g.x),fw.y*abs(g.y)),2e-4));tp=b>.128?1.:tp;N=normalize(mix(Ni,normalize(Nt),tp));alb=mix(ai,at,tp);r=mix(ri,rt,tp);f0=mix(fi,ft,tp);float oo=mix(oi,ot,tp);
  // 遠的時候一格一格看不清楚：用平均的深淺，才不會閃成虛線
  float hv=b>.128?0.:.36;N=normalize(mix(N,vec3((k.x-.5)*.05,1.,(k.y-.5)*.05),lod));alb=mix(alb,at*(1.-hv*.9),lod);r=mix(r,.52,lod);f0=mix(f0,.20-hv*.42,lod);ao*=mix(oo,1.-hv*1.05,lod);vec3 dn=fwidth(N);r=min(1.,sqrt(r*r+min(.16,.30*dot(dn,dn))));}
 else if(m==13)alb=pow(texture(tP,tu(vU)).rgb*C.rgb,vec3(2.2))*.7;                               // 販賣機亮著的櫥窗：圖自己會發光
 else if(m==16){r=vL.x;mt=1.-vL.y;f0=mix(.04,.5,mt);}                                  // 不用貼圖的東西：顏色、粗糙、金屬都記在頂點上
 else if(m==18){ // 印在麻布上的字：只有墨留在線頭上，其他地方看到的是袋子
  vec4 t=texture(tK,tu(vU));vec2 q=vU*vec2(420.,538.)*6.2832,fw=fwidth(q);float k=clamp((t.r-t.g-.03)*7.,0.,1.),we=.5+.5*cos(q.x)*cos(q.y)*(1.-smoothstep(1.,2.6,max(fw.x,fw.y)));if(k<.30+.34*we)discard;alb=t.rgb*vec3(1.1,.95,.90);r=.88;f0=.02;}
 else if(m==17){float s=abs(fract(vU.y/.0036)-.5)*2.;s=mix(s,.5,smoothstep(.0012,.0032,px));ao*=.35+.65*smoothstep(1.,.62,s);r=.30;mt=1.;f0=.5;}      // 一節一節的鎧裝線
 {vec3 dn=fwidth(N);float d2=dot(dn,dn);if(m==16||m==17){r=min(1.,sqrt(r*r+min(.20,.40*d2)));dw=min(.7,.6*sqrt(d2));}}      // 傘骨、鐵絲：同上
 if(m==5&&N0.z>0.)N.z=-N.z;
 if(m==0||m==14)ao*=touch(P,N0.z>0.?2:1);if(m==10||m==11||m==13)rf=0.;
#endif
#endif
 vec3 c;
#ifndef TEX
#ifdef HALL
 if(m==1){ // 濕的水泥地
  // 水泥地：一塊一塊灌的，中間有伸縮縫；靠對面那一長條挖開來埋過管線，補的是柏油。磨久了露出小石子（tD），縫裡、補過的地方低一點，水先積在那裡
  vec2 gp=vU;vec3 a=texture(tG,gp/1.55).rgb,b=texture(tG,gp.yx/.47+.31).rgb,no=texture(tNo,gp*.10+.2).rgb,g1=texture(tNo,gp*4.7).rgb,d=texture(tD,gp/.62).rgb;float lo=a.b*.62+b.b*.10+no.r*.34,dist=length(uEye-vW),far=smoothstep(2.,7.,dist),nr=smoothstep(.0075,.0012,px),mi=1.-uMir;
  float cov=inbox(P.xz,vec4(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},${EAVE.z.toFixed(2)},ZW+.1),.05)*mi;
  vec2 wb=(no.xy-.5)*.012+(g1.xy-.5)*.009,tb=abs(P.xz+wb*1.6-vec2(-.70,-6.62))-vec2(6.30,.30),sl=P.xz/vec2(2.667,3.)+vec2(.5,.633);float td=max(tb.x,tb.y),tc=smoothstep(.004+px*.5,-.004-px*.5,td)*mi,fq=min(1.,.010/(px+.006));
  float jd=min(abs(fract(sl.x+wb.x*.4)-.5)*2.667,abs(fract(sl.y+wb.y*.4)-.5)*3.),jn=max(smoothstep(.0055+px*.6,.0025,jd)*(1.-tc),smoothstep(.007+px*.6,.0015,abs(td))*.8)*fq*mi;lo-=.05*tc+.14*jn;
  float pk=length((P.xz-uPud.xy)/uPud.zw+(no.xy-.5)*.9);lo-=.46*smoothstep(1.15,.80,pk);
  // 水面是平的，地面是粗的：水邊會露出一顆一顆的石子
  float wd=mix(.0085,.0375,smoothstep(.0012,.0075,px)),lq=lo+(d.b-.41)*.17*nr,pud=max(smoothstep(.5275+wd,.5275-wd,lq)*(1.-.75*cov),uMir),dm=smoothstep(.76,.54,lo)*(1.-cov),dry=cov*(1.-pud);
  vec2 q0=d.xy*2.-1.,n=(q0*mix(.62,.34,dm)+(a.xy*2.-1.)*.15)*(1.-.35*far)*(1.-pud)+(a.xy*2.-1.)*pud*(1.-pud)*1.1;
  // 人孔蓋：鑄鐵的，一格一格防滑，中間一滴水
  vec2 mp=P.xz-vec2(${COVER.join(',')});float ml=length(mp),mo=0.;vec3 mv=vec3(0.);if(ml<.42&&uMir<.5){float ep=.0012+px*.35;vec2 mq=mp+(g1.xy-.5)*.0009;float h0=lidH(mq);vec2 mg=vec2(lidH(mq+vec2(ep,0.)),lidH(mq+vec2(0.,ep)))-h0;mo=smoothstep(.372+px*.5,.370-px*.5,ml);
   float we=smoothstep(.34,.10,h0+(d.b-.41)*.5)*smoothstep(.62,.45,no.g*.4+g1.b*.6);mv=vec3(h0,we,smoothstep(.46,.72,g1.g*.6+d.b*.5));n=mix(n,(-mg*.0052/ep+q0*.30)*(1.-we),mo);pud=mix(pud*smoothstep(.36,.40,ml),we,mo);}
  vec2 rg=(rings(gp,5.2,0.)*.55+rings(gp,8.7,31.)*.32)*(1.-cov)*(1.-.55*far);n+=rg*mix(.05,.20,pud);
  n*=1.-.92*uMir;for(int i=0;i<6;i++)if(uRp[i].w>.001){vec2 q=vW.xz-uRp[i].xy;float l=length(q)+1e-4,w=l-uRp[i].z*.62;n+=q/l*sin(w*30.)*exp(-w*w*42.)*uRp[i].w*mix(.35,1.,pud)*.16;}   // 腳踩下去的漣漪
  float pd=mix(pud,.45,.55*far),peb=smoothstep(.50,.78,d.b)*nr;vec3 sk=h3(floor(sl)+3.);
  alb=vec3(.071,.067,.060)*(.86+.28*sk.x)*(.62+.76*no.g)*(.80+.40*g1.r)*mix(vec3(1.),(.52+1.0*g1.b)*mix(vec3(1.),vec3(1.10,.98,.82),g1.g),peb)*mix(1.,.45+.55*smoothstep(.02,.30,d.b),nr);
  alb=mix(alb,vec3(.031,.031,.033)*(.62+.76*g1.g)*(.70+1.9*peb*g1.b),tc);alb*=mix(1.,.76,dm)*(1.+.42*dry)*(1.-.62*jn);alb=mix(alb,vec3(.032,.031,.029)*(.65+.70*no.g),pd);
  r=mix(mix(.40+.14*b.b,.25,dm),.055,pud);r=min(.9,r+.10*(1.-nr)*(1.-pud));r=mix(r,.68,dry*.8);f0=mix(.030,.034,pud);ao=mix(1.,.72+.28*smoothstep(.10,.45,d.b),nr*(1.-pud));
  if(mo>0.){float iw=(1.-mv.y);alb=mix(alb,mix(mix(vec3(.047,.049,.051),vec3(.080,.037,.018),mv.z*(.85-.65*smoothstep(.5,.9,mv.x)))*(.55+.45*mv.x),vec3(.018,.018,.018),mv.y),mo);r=mix(r,mix(mix(.30,.62,mv.z),.06,mv.y),mo);f0=mix(f0,mix(mix(.17,.05,mv.z),.036,mv.y),mo);ao*=mix(1.,mix(.30,1.,smoothstep(.0,.42,mv.x)),mo);}ao*=1.-.55*smoothstep(.012,.0,abs(ml-.374))*mi;
  // 幾片濕掉的落葉貼在地上，邊緣捲起來一點
  {vec2 q=gp/1.13+vec2(.27,.61),id=floor(q);vec3 k=h3(id+17.),k2=h3(id+41.);if(k.z<.24&&uMir<.5){vec2 f0_=(fract(q)-.18-.64*k.xy)*1.13;float an=k2.x*6.2832,sz=.024+.020*k2.y,sn=sin(an),cs=cos(an);vec2 f=mat2(cs,-sn,sn,cs)*f0_/sz;f.y+=(.10+.16*k2.z)*f.x*f.x-.05;float w=.44*pow(max(1.-f.x*f.x,0.),.72)*(1.+.28*f.x),e=(abs(f.x)<1.?min(w-abs(f.y),1.):-length(vec2(abs(f.x)-1.,f.y)))*sz,lf=smoothstep(-px*.5,.0005+px*.5,e);
   float st=smoothstep(.0011+px*.5,.0003,abs(f.y)*sz)*step(f.x,-.9)*smoothstep(-1.42,-1.36,f.x);if(e>-.03||st>0.){float vn=abs(fract(f.x*3.4-abs(f.y)*2.6)-.5)*2.,ve=smoothstep(.80,1.,vn)*step(0.,e),mid=smoothstep(.0022,.0004,abs(f.y)*sz),ed=smoothstep(.007,.0,e),sp=smoothstep(.60,.72,g1.r*.7+d.b*.45);
    vec3 lc=mix(vec3(.135,.052,.014),vec3(.130,.094,.018),k2.z)*(.62+.76*g1.b);lc=mix(lc,vec3(.040,.020,.010),max(sp*.75,ed*.55));lc=mix(lc,lc*1.45+.006,max(ve*.45,mid*.8));lf=max(lf,st);
    vec2 ln=vec2(cos(f.x*3.4*6.2832)*.10,sign(f.y)*(.30*ed*1.6-.20*mid)+f.y*.30);ln=mat2(cs,sn,-sn,cs)*ln;float sh=smoothstep(-.013,.001,e)*(1.-lf);alb=mix(alb*(1.-.45*sh),lc,lf);ao*=1.-.40*sh;r=mix(r,.24+.20*sp,lf);f0=mix(f0,.04,lf);n=mix(n,ln+rg*.06+q0*.10,lf);pud*=1.-lf;}}}
  N=normalize(vec3(n.x,1.,n.y));
  vec3 sp;ao*=.55+.45*smoothstep(0.,.45,ZW-P.z);
  ao*=(.60+.40*smoothstep(0.,.45,P.z-ZB))*touch(P,0);for(int i=0;i<3;i++)ao*=1.-uMan[i].w*exp(-dot(vW.xz-uMan[i].xy,vW.xz-uMan[i].xy)/(uMan[i].z*uMan[i].z));     // 腳邊的影子
  vec3 e=warm(P,N,V,max(r,.16),.02,ao,sp);vec3 L;vec3 st=street(P,L);
  // 光在背後的時候，自己的影子長長地鋪在前面：人的身體，和一把傘
  if(uSha.w>.001){float s=(vW.x-uSha.x)*sign(uSha.z),l=abs(uSha.z),k=clamp(s/l,0.,1.),z=abs(vW.z-uSha.y),w=mix(.13,.30,k),b=smoothstep(w+.04+.14*k,w-.05,z)*smoothstep(-.05,.10,s)*smoothstep(l*.88,l*.80,s),h=length(vec2((s-l*.90)/(l*.12),z/.74));b=max(b,smoothstep(1.20,.80,h));e*=1.-b*uSha.w;sp*=1.-b*uSha.w;}

  c=alb*(uSky*2.*ao+st*max(L.y,0.)+e*1.0)+st*ggx(normalize(vec3(N.x*.5,1.,N.z*.5)),V,L,max(r,.26),f0)*(1.-uMir);
  // 倒影：整條巷子倒過來真的畫過一次（tRf），這裡照著水面的起伏去看它
  {vec3 h=normalize(vec3(V.x,0.,V.z)+1e-4),re=vec3(0.);float ws=0.,sr=mix(mix(.066,.0050,pud),.0008,uMir),lod=mix(mix(4.3,1.15,pud),0.,uMir),j=(ign(gl_FragCoord.xy+uFr*3.1)-.5)*(1.-.6*pud);
  for(int i=0;i<6;i++){float k=(float(i)-2.5+j)/2.5,w=exp(-k*k*1.4);vec3 Nn=normalize(N+h*k*sr*2.2),R=reflect(-V,Nn);R.y=abs(R.y)+.01;float t=clamp(R.z>0.?(ZW-P.z)/max(R.z,.08):(ZB-P.z)/min(R.z,-.08),.25,7.);vec3 Q=vW+R*t;vec4 q=uVPr*vec4(Q.x,2.*GY-Q.y,Q.z,1.);vec2 u=q.xy/max(q.w,.05)*.5+.5;float F=f0+(1.-f0)*pow(1.-max(dot(V,Nn),0.),5.);re+=textureLod(tRf,clamp(u,.003,.997),lod).rgb*mix(F*mix(1.5,2.1,pud),.80,uMir)*w;ws+=w;}
  c=c*mix(1.,.30,uMir)+(re/ws*mix(ao,1.,uMir)+sp*.30*(1.-uMir))*uShine;
  // 巷口的光映在濕地上：一長條
  if(uLbC[4].g>.0005){vec3 Nn=normalize(vec3(N.x*.35,1.,N.z*.35)),R=reflect(-V,Nn);float t=(uLb[4].x-vW.x)/(abs(R.x)<.02?.02*sign(R.x+1e-5):R.x);if(t>0.&&t<40.){vec3 Q=vW+vec3(R.x,abs(R.y),R.z)*t;float F=f0+(1.-f0)*pow(1.-max(dot(V,Nn),0.),4.);c+=dawnAt(Q)*F*mix(.75,1.15,pud)*uShine;}}}
  // 水窪裡映出來的牌：跟著漣漪晃
  if(uCard>.001){vec2 q=(P.xz-uPud.xy+n*.030+vec2(sin(uT*1.3+P.z*17.),cos(uT*1.1+P.x*15.))*.0045)/vec2(.50,.86);q=vec2(-q.x,q.y)+.5;if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec3 k=pow(texture(tC,vec2(q.x,1.-q.y)).rgb,vec3(2.2));vec2 e2=smoothstep(vec2(0.),vec2(.05,.03),q)*smoothstep(vec2(0.),vec2(.05,.03),1.-q);c=mix(c,k*.62,e2.x*e2.y*uCard*pud*.92*uShine);}}
  // 可以走過去的地方：地上一圈很淡的光
  for(int i=0;i<7;i++)if(uMk[i].w>.001){float l=length(P.xz-uMk[i].xy+n*.05),w=uMk[i].z;c+=vec3(1.,.70,.42)*uMk[i].w*(exp(-pow((l-w)*26.,2.))+.10*smoothstep(w,0.,l));}
#else
 if(m==1){ // 濕的水泥地
  vec2 gp=P.xz;
  vec3 a=texture(tG,gp/1.55).rgb,b=texture(tG,gp.yx/.47+.31).rgb,no=texture(tNo,gp*.10+.2).rgb;float lo=a.b*.62+b.b*.10+no.r*.34;float cov=inbox(P.xz,vec4(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},${EAVE.z.toFixed(2)},ZW+.1),.05),pud=smoothstep(.565,.49,lo)*(1.-.75*cov);
  float dist=length(uEye-vW),far=smoothstep(2.,7.,dist);vec2 n=((a.xy*2.-1.)*.42+(b.xy*2.-1.)*.30)*(1.-pud)*(1.-.45*far);vec2 rg=(rings(gp,5.2,0.)*.55+rings(gp,8.7,31.)*.32)*(1.-cov)*(1.-.55*far);n+=rg*mix(.05,.20,pud);
  N=normalize(vec3(n.x,1.,n.y));
  alb=mix(vec3(.078,.072,.064),vec3(.030,.029,.027),pud)*(.65+.70*no.g);r=mix(.30+.22*b.b,.045,pud);
  f0=mix(.030,.034,pud);vec3 sp;ao=.55+.45*smoothstep(0.,.45,ZW-P.z);
  vec3 e=warm(P,N,V,max(r,.16),.02,ao,sp);vec3 L;vec3 st=street(P,L);

  c=alb*(uSky*2.*ao+st*max(L.y,0.)+e*1.0)+st*ggx(N,V,L,max(r,.10),f0)*1.6;
  // 倒影：沿著視線的方向上下拉長，像濕地上看到的燈
  vec3 h=normalize(vec3(V.x,0.,V.z)),re=vec3(0.);float ws=0.,sr=mix(.115,.020,pud),j=ign(gl_FragCoord.xy+uFr*3.1)-.5;
  for(int i=0;i<7;i++){float k=(float(i)-3.+j)/3.,w=exp(-k*k*1.4);vec3 Nn=normalize(N+h*k*sr*2.2),R=reflect(-V,Nn);R.z=max(R.z,.04);R.y=abs(R.y);vec3 Q=P+R*((ZW-P.z)/R.z);float up=1.-smoothstep(1.38,1.62,Q.y)*step(${EAVE.x0.toFixed(2)},Q.x)*step(Q.x,${EAVE.x1.toFixed(2)});vec2 u=scr(Q);float lod=mix(3.4,1.3,pud);vec3 q=inside(u,lod);
   float dr=inbox(Q.xy,vec4(${LEAF[0]},${LEAF[1]},-.905,1.105),.012),gl=inbox(Q.xy,vec4(${GLASS.join(',')}),.012),gp=inbox(Q.xy,uGap,.015)*step(.001,uOpen);vec3 shut=mix(vec3(.010,.007,.004),q*vec3(.80,.78,.72)+uGa*.10,gl);q=mix(q,mix(shut,q,gp),dr);q=mix(q,q*.4,(1.-dr)*step(Q.y,1.15)*0.);
   float F=f0+(1.-f0)*pow(1.-max(dot(V,Nn),0.),5.);re+=q*up*F*w;ws+=w;}
  c+=re/ws*mix(1.5,2.1,pud)*ao+sp*.35;
#endif
 }
 else
#endif
#ifdef COAT
 /* 呢料的光：皺褶裡的暗會帶一點布自己的顏色（光在裡面彈了好幾次）；毛站在邊緣，逆光的時候一圈細細的亮；沒有塑膠一樣的反光 */
 {vec3 sp,L,am=uSky*(.55+.45*N.y)+around(P,N,1.)*.42,a3=min(alb*1.5,.9),ab=ao/(1.-a3*(1.-ao)),e=warm(P,N,V,r,f0,ao,sp)*1.40,raw,on,rim;lamps(P,N,raw,on,rim,L);float nv=max(dot(N,V),0.),fz=pow(1.-max(nv,abs(dot(normalize(vN),V))),3.)*w;   // 接縫的斜面不算邊緣：不然縫線會變成一條亮線
  
  c=alb*(am*ab+on+raw*.09*ab*(.75+.25*N.y)+e)+(sp+on*ggx(N,V,L,r,f0)/max(dot(N,L),.25)*ao)*mix(.9,.28,w)+mix(alb,vec3(.42,.44,.46),.22)*fz*(am*ab*1.3+rim+e*1.00)*.85;
  if(w<.5&&in_<.5)c+=around(P,reflect(-V,N),r)*(.04+.96*pow(1.-nv,5.))*ao;}
#else
 {vec3 sp,L;vec3 e=warm(P,N,V,r,f0,ao,sp);vec3 st=street(P,L);float nl=dot(N,L);vec3 sc=mix(vec3(1.),min(alb*1.7,1.),mt),da=alb*(1.-mt*mix(.92,.62,smoothstep(.18,.42,r)));c=da*(uSky*(.55+.45*N.y)*ao+st*max(nl,0.)+e)+(sp+st*ggx(N,V,L,r,f0)*ao)*sc;
#ifdef HALL
  if(rf>0.&&r<.72){float nv=min(1.,max(dot(N,V),0.)+dw),q=pow(1.-nv,5.);vec3 f3=mix(vec3(.04),alb,mt);f3+=(max(vec3(1.-r),f3)-f3)*q;c+=around(P,reflect(-V,N),r)*f3*ao*rf*smoothstep(.72,.45,r);}
#endif
#if defined(HALL)&&defined(TEX)
  if(uBk>.5){c+=da*around(P,N,1.)*ao*.42;if(tr>0.)c+=alb*tr*around(P,-N,1.)*ao*1.5;}      // 四周的光：旁邊亮著的窗、招牌，也會染到東西上；葉子還會從背後透過來
#endif
  if(tr>0.){vec3 s2;c+=alb*tr*(warm(P,-N,V,1.,0.,ao,s2)+st*max(-nl,0.))*1.3;}
  // 牆上那一圈：台階和濕地反射回去的暖光
  vec2 dd=(P.xy-vec2(.06,-.55))*vec2(1.,.72);c+=alb*uGa*.050*exp(-dot(dd,dd)*1.6)*ao*max(0.,-N.z)+alb*uGa*.09*exp(-dot(dd,dd)*2.)*ao*max(0.,-N.y);}
#endif

#ifdef HALL
 float fg=exp(-max(0.,length(vW-uEye)-5.5)*uMist.w);c=mix(uMist.rgb,c,fg);if(uLbC[4].g>.0005)c+=dawnAt(vW)*.55*exp(-abs(vW.x-uLb[4].x)*.80);   // 離光越近，霧越亮
#ifndef TEX
 if(m==11){c=vec3(0.);em=alb*2.4*mix(.20,1.,fg)*uOn;}else if(m==13){em=pow(texture(tP,tu(vU)).rgb*C.rgb,vec3(2.2))*.42*mix(.20,1.,fg)*uOn;}if((vW.x-uLb[4].x)*(uEye.x-uLb[4].x)<0.)em*=1.-min(uLbC[4].g*.16,.96);   // 光的後面，燈看不見了
#endif
#endif
 o=vec4(clamp(c+em,0.,64.),coc(vW));
#if defined(HALL)&&defined(TEX)
 if(uBk>2.5){em=alb*gw*.525*mix(.20,1.,fg)*uOn;if((vW.x-uLb[4].x)*(uEye.x-uLb[4].x)<0.)em*=1.-min(uLbC[4].g*.16,.96);o=vec4(clamp(c*(1.-.5*gw)+em,0.,64.)*A,A);}      // 顏色先乘上透明度；失焦多少留著底下那一層的
#endif
}`;

/* 從外面看壓花玻璃：屋裡的人和燈，被一朵一朵的花打散 */
const FS_PANE = COMMON + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform sampler2D tH;uniform mat4 uM;uniform float uKnock;
#ifdef HALL
uniform float uNear;
#endif
void main(){vec3 D0=normalize(vW-uEye),V=-D0;
#ifdef HALL
 gO=org(vW.x);
#endif
 vec2 p=vU;vec3 h=texture(tH,p/.150).rgb;vec2 n=h.xy*2.-1.;float near=1.-smoothstep(.5,3.4,length(vW-uEye));
 vec3 X=uM[0].xyz,Y=uM[1].xyz;float t=1.28/max(abs(D0.z),.25);vec3 W0=LOC(vW),Q=W0+D0*t;float a=ign(gl_FragCoord.xy+uFr*2.7)*6.2832;vec3 c=vec3(0.);
 for(int i=0;i<5;i++){float k=float(i),an=a+k*2.4;vec2 j=vec2(cos(an),sin(an))*sqrt((k+.5)/5.)*.030;vec2 f=n*.085+j;c+=inside(scr(Q+X*f.x+Y*f.y),1.7)*.165;f=n*.62+j*1.6;c+=inside(scr(Q+X*f.x+Y*f.y),2.9)*.035;}
 c=c*mix(.80,1.12,h.b)*vec3(1.05,.98,.88)*1.45+inside(scr(W0+D0*t*.7),5.5)*.12;
#ifdef HALL
 c=mix(uGa*(.10+.13*smoothstep(-.1,.75,vU.y))*mix(.80,1.12,h.b),c,uNear);
#endif
 {vec3 q=W0+D0*((uLP.z-W0.z)/max(D0.z,.25));vec2 g=(q.xy-uLP.xy)*vec2(1.,.8);c+=uLC*(.055*exp(-dot(g,g)*2.6)+.020)*mix(.7,1.2,h.b);}
 // 玻璃的外側：路燈在花紋上的小亮點、一點霧
 vec3 N=normalize(mat3(uM)*vec3(n*.80,-1.)),L;vec3 st=street(W0,L);if(dot(N,V)<0.)N=-N;float F=.04+.96*pow(1.-max(dot(N,V),0.),5.);c=c*(1.-F)+uSky*F*2.+st*(ggx(N,V,L,.16,.05)*1.2+.012);
 o=vec4(c,coc(vW));}`;

/* 窗：清玻璃，裡面起了一層霧，外面掛著雨珠 */
const FS_WIN = COMMON + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform float uFall;
#ifdef HALL
uniform vec4 uWipe;uniform float uNear;
#endif
vec3 drops(vec2 u){vec2 acc=vec2(0.);float m=0.;
 for(int k=0;k<2;k++){float s=k==0?34.:58.;vec2 q=u*s+float(k)*5.7;vec2 c=floor(q);vec3 h=h3(c);float life=fract(h.z+uT*.035*(.5+h.x)),R=(.10+.26*h.x)*smoothstep(0.,.12,life)*(1.-smoothstep(.82,1.,life))*step(h.y,.62);vec2 d=fract(q)-.5-(h.xy-.5)*.45;d.y*=.86;float l=length(d);if(l<R){acc+=d/R*.9;m=1.;}}
 for(int k=0;k<2;k++){float s=k==0?11.:17.;vec2 q=u*vec2(s,s*.24);q.x+=float(k)*3.1;float cx=floor(q.x);float hh=h3(vec2(cx,float(k)+7.)).x;q.y+=uFall*(.10+.16*hh)+hh*9.;vec2 c=vec2(cx,floor(q.y));vec3 h=h3(c);vec2 f=fract(q);float t=f.y,wob=sin(q.y*9.+h.x*6.)*.08,x=f.x-.5-(h.y-.5)*.5-wob;vec2 d=vec2(x,(t-.24)*3.4);float R=.15*(.6+.5*h.z)*step(h.x,.55),l=length(d*vec2(1.,.72));if(l<R){acc+=d/R;m=1.;}float tr=smoothstep(.055,.02,abs(x))*smoothstep(.24,.30,t)*smoothstep(1.,.45,t)*step(.01,R);acc.x+=x/.055*tr*.55;m=max(m,tr*.55);}
 return vec3(acc,m);}
void main(){vec3 D0=normalize(vW-uEye),V=-D0;
#ifdef HALL
 gO=org(vW.x);
#endif
 vec3 W0=LOC(vW);vec3 d=drops(vU);float t=1.1/max(D0.z,.25);vec3 Q=W0+D0*t;vec2 u=scr(Q),k=scr(Q+vec3(-d.x,-d.y,0.)*.55);float fog=.35+.65*smoothstep(1.05,.35,vU.y);
#ifdef HALL
 // 用手擦開的地方
 float wp=uWipe.w*(1.-smoothstep(uWipe.z*.70,uWipe.z,length((vU-uWipe.xy)*vec2(1.,.8)+(texture(tNo,vU*3.).rg-.5)*.07)));fog*=1.-wp;d*=1.-wp;
#endif
 vec3 bg=vec3(0.);float a=ign(gl_FragCoord.xy+uFr*2.7)*6.2832;for(int i=0;i<4;i++){float an=a+float(i)*2.4;bg+=inside(scr(Q+vec3(cos(an),sin(an),0.)*.030*sqrt((float(i)+.5)/4.)),mix(1.2,2.6,fog))*.25;}bg=mix(bg,inside(u,5.)*.95+uGb*.05,fog*.42);
#ifdef HALL
 bg=mix(uGb*(.20+.10*smoothstep(.3,1.,vU.y)),bg,uNear);
#endif
 vec3 c=mix(bg*.86,
#ifdef HALL
 mix(bg,inside(k,1.6),uNear)
#else
 inside(k,1.6)
#endif
 *1.15,d.z);vec3 N=normalize(vec3(-d.xy*.6*d.z,-1.)),L;vec3 st=street(W0,L);float F=.04+.96*pow(1.-max(dot(N,V),0.),5.);c=c*(1.-F)+uSky*F*2.+st*ggx(N,V,L,.12,.05)*1.4;o=vec4(c,coc(vW));}`;

/* 雨絲、屋簷的水滴、地上濺起來的水花 */
const VS_RAIN = `
uniform mat4 uVP;uniform vec3 uEye,uLP;uniform float uT,uRain;uniform vec2 uRes;uniform vec4 uRa;uniform vec3 uGa,uStC;out vec2 vQ;out vec3 vL;
#ifdef AROUND
uniform vec4 uOr;uniform vec2 uStL[4];uniform vec3 uStP;uniform float uX0;float org(float x){return x>uOr.y?uOr.z:x<uOr.x?uOr.w:0.;}
#endif
vec3 h3(float n){vec3 p=fract(vec3(n)*vec3(.1031,.1030,.0973)+vec3(.13,.71,.37));p+=dot(p,p.yzx+33.33);return fract((p.xxy+p.yzz)*p.zyx);}
const vec2 K[6]=vec2[6](vec2(-1.,0.),vec2(1.,0.),vec2(1.,1.),vec2(-1.,0.),vec2(1.,1.),vec2(-1.,1.));
void main(){int id=gl_VertexID/6;vec2 k=K[gl_VertexID%6];vec3 h=h3(float(id)+1.);vec3 a,b;float w,al;vQ=k;
#ifdef DRIP
 float n=float(id),P=.95+1.6*h.x,t=fract(uT/P+h.y)*P-(P-.80);float x=${EAVE.x0.toFixed(3)}+(floor(h.z*37.)+.75)*${EAVE.pitch.toFixed(3)};float y0=${(EAVE.y1 - 0.006).toFixed(3)};
 if(t<0.){float s=smoothstep(-.7,0.,t);a=vec3(x,y0,${EAVE.z.toFixed(3)});b=a-vec3(0.,.004+.010*s,0.);w=.0022+.0026*s;al=.55+.45*s;}
 else{float y=y0-.012-4.9*t*t,v=9.8*t;a=vec3(x,y,${EAVE.z.toFixed(3)});b=a-vec3(0.,.012+v*.011,0.);w=.0026;al=y<${GY.toFixed(2)}?0.:1.;}
#elif defined(AROUND)
 // 大廳的雨四面八方都在下：位置跟著巷子，人走過去，雨就從旁邊過去。頭上有傘，近的地方不下
 const float S=17.;float x=mod(h.z*S-uEye.x,S)-S*.5+uEye.x,z=mix(${(ZB + 0.12).toFixed(3)},${(ZW - 0.12).toFixed(3)},h.x),sp=6.2+1.9*h.y,H=4.6,y=fract(h3(float(id)+77.).x-uT*sp/H)*H+${GY.toFixed(2)},xl=x-org(x);a=vec3(x+y*.035,y,z);b=a+vec3(.035,1.,0.)*(.085+.05*h.y);w=.0011;
 float cov=step(${EAVE.x0.toFixed(2)},xl)*step(xl,${EAVE.x1.toFixed(2)})*step(${EAVE.z.toFixed(2)},z);al=(1.-cov)*step(h3(float(id)+177.).y,uRain)*.55*smoothstep(.55,.80,length(vec2(x,z)-uEye.xz));
#else
 float zn=min(uEye.z+.25,-2.1),z=mix(${(ZW - 0.12).toFixed(3)},zn,pow(h.x,.8)),sp=6.2+1.9*h.y,H=4.6,x=(h.z*2.-1.)*(1.5+.62*abs(z-uEye.z))+uEye.x,y=fract(h3(float(id)+77.).x-uT*sp/H)*H+${GY.toFixed(2)};a=vec3(x+y*.035,y,z);b=a+vec3(.035,1.,0.)*(.085+.05*h.y);w=.0011;
 float cov=step(${EAVE.x0.toFixed(2)},x)*step(x,${EAVE.x1.toFixed(2)})*step(${EAVE.z.toFixed(2)},z);al=(1.-cov)*step(h3(float(id)+177.).y,uRain)*.55;
#endif

#if defined(AROUND) && defined(DRIP)
 a.x+=uX0;b.x+=uX0;
#endif
 vec4 A=uVP*vec4(a,1.),B=uVP*vec4(b,1.);vec2 d=normalize((B.xy/B.w-A.xy/A.w)*uRes+vec2(1e-4,1e-4)),s=vec2(-d.y,d.x);vec4 c=k.y<.5?A:B;float pw=w*uVP[1][1]*uRes.y*.5/max(c.w,.05)*length(vec3(uVP[0][1],uVP[1][1],uVP[2][1]))/max(uVP[1][1],.01),mw=max(pw,.75);al*=min(1.,pw/mw+.18);

#ifdef AROUND
 float l0=0.;for(int i=0;i<4;i++){vec3 q=vec3(uStL[i].x,uStP.yz)-a;l0+=uStL[i].y/(dot(q,q)+.4);}a.x-=org(a.x);
#endif
 vec3 g=vec3(clamp(a.xy,uRa.xz,uRa.yw),${ZW.toFixed(3)})-a;float g2=dot(g,g),fw=max(0.,dot(normalize(a-uEye),normalize(g)));vL=(uGa*(.30+1.5*pow(fw,6.))/(g2*3.+.35)*.55+uStC*.0105)*al;
#ifdef AROUND
 vL+=uStC*min(l0,1.6)*.045*al;
#endif
 vL*=mix(.16,1.,smoothstep(.6,2.6,A.w));                                                     // 離眼睛太近的雨不要亮成一條白線
#ifdef DRIP
 vL=vL*2.6;
#endif
 gl_Position=c+vec4(s*k.x*mw/uRes*2.*c.w,0.,0.);if(al<=0.||A.w<.06||B.w<.06)gl_Position=vec4(2.,2.,2.,1.);}`;
const FS_RAIN = 'in vec2 vQ;in vec3 vL;out vec4 o;void main(){float a=max(0.,1.-vQ.x*vQ.x)*smoothstep(0.,.25,vQ.y)*smoothstep(1.,.45,vQ.y);o=vec4(vL*a,0.);}';
const VS_SPLASH = `
uniform mat4 uVP;uniform vec3 uEye;uniform float uT,uRain,uPx;uniform vec4 uRa;uniform vec3 uGa,uStC;out vec3 vL;
#ifdef AROUND
uniform vec4 uOr;float org(float x){return x>uOr.y?uOr.z:x<uOr.x?uOr.w:0.;}
#endif
vec3 h3(float n){vec3 p=fract(vec3(n)*vec3(.1031,.1030,.0973)+vec3(.13,.71,.37));p+=dot(p,p.yzx+33.33);return fract((p.xxy+p.yzz)*p.zyx);}
void main(){float g=floor(float(gl_VertexID)/4.),i=mod(float(gl_VertexID),4.);vec3 h=h3(g+11.);float P=.55+.5*h.x,T=uT/P+h.y*7.,n=floor(T),t=(T-n)*P;vec3 k=h3(g*3.1+n*1.7),e=h3(g*5.3+n+i*13.);bool line=g<70.;
#ifdef AROUND
 const float S=9.;float sx=mod(k.x*S-uEye.x,S)-S*.5+uEye.x;vec3 c=line&&abs(uEye.x)<9.?vec3(mix(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},k.x),${GY.toFixed(2)},${EAVE.z.toFixed(2)}):vec3(sx,${GY.toFixed(2)},mix(${(ZB + 0.15).toFixed(2)},${(EAVE.z - 0.1).toFixed(2)},k.y));
#else
 vec3 c=line?vec3(mix(${EAVE.x0.toFixed(2)},${EAVE.x1.toFixed(2)},k.x),${GY.toFixed(2)},${EAVE.z.toFixed(2)}):vec3((k.x*2.-1.)*2.4,${GY.toFixed(2)},mix(${(EAVE.z - 0.1).toFixed(2)},min(uEye.z+.6,-3.2),k.y));
#endif
 float an=e.x*6.283,v=.25+.35*e.y,up=.75+.7*e.z;vec3 p=c+vec3(cos(an)*v*t,up*t-4.9*t*t,sin(an)*v*t);float al=step(${GY.toFixed(2)},p.y)*step(k.z,uRain);vec4 q=uVP*vec4(p,1.);gl_Position=al>0.?q:vec4(2.,2.,2.,1.);gl_PointSize=clamp(uPx*.0034/q.w,1.,5.);

#ifdef AROUND
 p.x-=org(p.x);
#endif
 vec3 d=vec3(clamp(p.xy,uRa.xz,uRa.yw),${ZW.toFixed(3)})-p;float fw=max(0.,dot(normalize(p-uEye),normalize(d)));vL=(uGa*(.25+1.4*pow(fw,5.))/(dot(d,d)*2.5+.4)*.8+uStC*.012)*al;}`;
const FS_SPLASH = 'in vec3 vL;out vec4 o;void main(){vec2 p=gl_PointCoord*2.-1.;float a=max(0.,1.-dot(p,p));o=vec4(vL*a,0.);}';
/* 門口的一團水氣：讓光有厚度 */
const VS_HAZE = 'uniform mat4 uVP;uniform vec3 uC,uRight;uniform vec2 uSz;out vec2 vQ;void main(){vQ=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;gl_Position=uVP*vec4(uC+uRight*vQ.x*uSz.x+vec3(0.,vQ.y*uSz.y,0.),1.);}';
const FS_HAZE = 'in vec2 vQ;out vec4 o;uniform vec3 uCol;uniform sampler2D tNo;uniform float uT;void main(){float r=dot(vQ,vQ);float n=texture(tNo,vQ*.22+vec2(uT*.008,uT*.021)).r*.6+texture(tNo,vQ*.45-vec2(uT*.013,uT*.03)).g*.4;o=vec4(uCol*max(0.,exp(-r*3.2)-.041)*(.45+1.1*n),0.);}';

/* ---------- 形狀 ---------- */
export class Shape {
  constructor() { this.P = []; this.N = []; this.U = []; this.C = []; this.S = []; this.I = []; this.L = []; }      // l：接下來的點都帶著這兩個數字（lane/ink.js 用來記一張圖的正中間在哪裡）
  vert(p, n, u, c, m, ao = 1) { this.P.push(...p); this.N.push(...n); this.U.push(...u); this.C.push(Math.round(c[0] * 255), Math.round(c[1] * 255), Math.round(c[2] * 255), Math.round(clamp(ao) * 255)); this.S.push(m); if (this.l) this.L.push(...this.l); return this.P.length / 3 - 1; }
  quad(a, b, c, d, n, us, col, m, ao = [1, 1, 1, 1]) { const i = [a, b, c, d].map((p, k) => this.vert(p, n, us[k], col, m, ao[k])); this.I.push(i[0], i[1], i[2], i[0], i[2], i[3]); }
  // 牆上的一塊（面向巷子）
  wall(x0, x1, y0, y1, z, col, m) { this.quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], [0, 0, -1], [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], col, m); }
  box(a, b, col, m, { long = 1, ao = 1 } = {}) {           // long：木紋順著哪個方向
    const f = [[0, 1, 2], [1, 2, 0], [2, 0, 1]];
    for (const [k, u, v] of f) for (const s of [0, 1]) { const n = [0, 0, 0]; n[k] = s ? 1 : -1; const at = (i, j) => { const p = [0, 0, 0]; p[k] = s ? b[k] : a[k]; p[u] = i ? b[u] : a[u]; p[v] = j ? b[v] : a[v]; return p; }, uv = (p) => { const o = [0, 1, 2].filter((q) => q !== long); return [p[o[0]] + p[o[1]], p[long]]; }, ps = [at(0, 0), at(1, 0), at(1, 1), at(0, 1)]; this.quad(...ps, n, ps.map(uv), col, m, [ao, ao, ao, ao]); }
  }
  grid(nu, nv, f, col, m) { const i0 = this.P.length / 3, e = 1e-3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, p = f(u, v), a = v3.sub(f(u + e, v), f(u - e, v)), b = v3.sub(f(u, v + e), f(u, v - e)), n = v3.norm(v3.cross(a, b)); this.vert(p, n, p.uv || [u, v], typeof col === 'function' ? col(u, v) : col, m, p.ao ?? 1); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = i0 + j * (nu + 1) + i; this.I.push(a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1); } }
  lathe(c, prof, col, m, n = 28) { this.grid(n, prof.length - 1, (u, v) => { const t = clamp(v) * (prof.length - 1), i = Math.min(prof.length - 2, Math.floor(t)), k = t - i, r = mix(prof[i][0], prof[i + 1][0], k), y = mix(prof[i][1], prof[i + 1][1], k), a = u * Math.PI * 2; const p = [c[0] + Math.cos(a) * r, c[1] + y, c[2] + Math.sin(a) * r]; p.uv = [u * 0.6, y]; return p; }, col, m); }
  mesh(G) { return G.mesh({ P: new Float32Array(this.P), N: new Float32Array(this.N), U: new Float32Array(this.U), C: new Uint8Array(this.C), S: new Uint8Array(this.S), L: this.L.length ? new Uint16Array(this.L) : null, I: this.P.length / 3 > 65535 ? new Uint32Array(this.I) : new Uint16Array(this.I) }); }
}
export const rnd = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };

function build(G, hall) {
  let s = new Shape(); const W0 = [1, 1, 1], CON = [0.60, 0.59, 0.56], WOOD = [0.36, 0.29, 0.235];
  // 牆：門洞、窗洞、鐵捲門以外的地方
  const X0 = hall ? hall.X0 : -7, X1 = hall ? hall.X1 : 7, own = (k) => (hall ? hall.own(k) : s), [dx0, dx1, , dy1] = HOLE, [wx0, wx1, wy0, wy1] = WIN, [sx0, sx1, , sy1] = SHUT;
  for (const [a, b, c, d] of [[X0, wx0, GY, TOP], [wx0, wx1, GY, wy0], [wx0, wx1, wy1, TOP], [wx1, dx0, GY, TOP], [dx0, dx1, dy1, TOP], [dx1, sx0, GY, TOP], [sx0, sx1, sy1, TOP], ...(hall ? hall.walls(sx1, X1) : [[sx1, X1, GY, TOP]])].filter((r) => !hall || r[0] !== X0).flatMap((r) => (hall ? hall.holes(r) : [r]))) s.wall(a, b, c, d, ZW, W0, 0);
  // 地
  if (!hall) s.quad([X0, GY, ZW], [X1, GY, ZW], [X1, GY, -10], [X0, GY, -10], [0, 1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]], W0, 1);
  // 鐵捲門（往裡面縮一點）。框、底桿、落水管、花盆是模型（front）
  own('shutter').wall(sx0, sx1, GY, sy1, ZW + 0.022, [0.50, 0.54, 0.55], 5);
  // 二樓的樓板線、台階、窗台
  s.box([X0, 2.28, ZW - 0.07], [X1, 2.50, ZW], CON, 2, { long: 0 });
  // 台階、門框、窗框、雨遮：先用簡單的頂著，模型（door22）載好就換掉
  const all = s; s = new Shape(); s.box([-0.56, GY, -2.30], [0.68, -0.908, ZW], CON, 2, { long: 0 }); s.box([-0.41, -0.912, ZW - 0.012], [0.53, -0.884, -1.86], WOOD, 3, { long: 0 });
  s.box([-1.34, 0.135, ZW - 0.085], [-0.53, 0.187, ZW + 0.03], CON, 2, { long: 0 });
  // 門框、窗框的外側
  for (const [a, b, l] of [[[-0.425, -0.905, ZW - 0.028], [-0.338, 1.185, -1.868], 1], [[0.458, -0.905, ZW - 0.028], [0.545, 1.185, -1.868], 1], [[-0.445, 1.103, ZW - 0.034], [0.565, 1.200, -1.868], 0], [[-1.300, 0.185, ZW - 0.018], [-1.232, 1.150, -1.862], 1], [[-0.638, 0.185, ZW - 0.018], [-0.570, 1.150, -1.862], 1], [[-1.315, 1.078, ZW - 0.022], [-0.555, 1.152, -1.862], 0], [[-1.24, 0.185, ZW - 0.014], [-0.63, 0.243, -1.862], 0]]) s.box(a, b, WOOD, 3, { long: l });
  // 鐵皮雨遮：波浪板，加兩支角鐵
  const { x0, x1, y0, y1, z, pitch } = EAVE, nw = Math.round((x1 - x0) / pitch);
  s.grid(nw * 8, 2, (u, v) => { const x = mix(x1, x0, u), p = [x, mix(y0, y1, v) + 0.0105 * Math.cos((x - x0) / pitch * Math.PI * 2), mix(ZW, z, v)]; p.uv = [x, v * 0.75]; return p; }, [0.34, 0.44, 0.40], 4);
  s.box([x0, y1 - 0.055, z + 0.018], [x1, y1 - 0.017, z + 0.030], [0.30, 0.27, 0.25], 8); for (const x of [x0 + 0.30, x1 - 0.30]) { s.box([x - 0.012, y0 - 0.055, z + 0.02], [x + 0.012, y0 - 0.030, ZW], [0.30, 0.27, 0.25], 8); s.grid(1, 1, (u, v) => { const p = [x + (u - 0.5) * 0.022, mix(y0 - 0.55, y0 - 0.05, v), mix(ZW - 0.012, z + 0.10, v)]; p.uv = [u, v]; return p; }, [0.30, 0.27, 0.25], 8); }
  const stand = s.mesh(G); s = all;
  // 電線
  for (const [ya, yb, sag, zz] of [[2.72, 2.95, 0.34, -2.35], [2.86, 2.70, 0.22, -2.20]]) s.grid(30, 5, (u, v) => { const x = mix(4.6, -4.6, u), a = v * Math.PI * 2, y = mix(ya, yb, u) - sag * (1 - (u * 2 - 1) ** 2); const p = [x, y + Math.cos(a) * 0.008, zz + Math.sin(a) * 0.008]; p.uv = [u * 9, v]; return p; }, [0.10, 0.10, 0.10], 8);
  // 門牌、貼在門板上的紙條（跟著門動，另外畫）
  if (!hall) s.quad([0.845, 0.70, ZW - 0.012], [0.640, 0.70, ZW - 0.012], [0.640, 0.815, ZW - 0.012], [0.845, 0.815, ZW - 0.012], [0, 0, -1], [[0, 1], [1, 1], [1, 0], [0, 0]], W0, 9); if (!hall) s.box([0.640, 0.70, ZW - 0.0115], [0.845, 0.815, ZW], [0.30, 0.34, 0.33], 8);
  hall?.build(s, { X0, X1, R: rnd(77) });
  return { mesh: hall ? hall.pack(G, s) : s.mesh(G), stand };
}

/* ---------- 組起來 ---------- */
export async function createOutside(W, { base = './assets/', plate = 'plate22', slip = 'slip0', hall = null } = {}) {
  const { G, st, nodes, prog, use, plug, T, M, cam } = W, { gl } = G;
  const D = hall ? { HALL: 1 } : {}, wide = hall ? { AROUND: 1 } : {}; prog('out', VS, FS_OUT, D); prog('outTex', VS, FS_OUT, { TEX: 1, ...D, ...(hall ? { FINE: 1 } : {}) }); prog('outPane', VS, FS_PANE, D); prog('outWin', VS, FS_WIN, D); prog('rain', VS_RAIN, FS_RAIN, wide); prog('drip', VS_RAIN, FS_RAIN, { DRIP: 1, ...wide }); prog('splash', VS_SPLASH, FS_SPLASH, wide); hall?.programs(prog, COMMON, VS); prog('haze', VS_HAZE, FS_HAZE);
  const lane = G.texImage(await G.loadImage(base + 't/lane_n.jpg')), { mesh, stand } = build(G, hall), props = hall ? null : createProps(W, { move: {}, seen: () => true });
  // 門牌、門上的紙條：印好的圖（models/signs.py）。大廳的門牌會翻面，另外畫（lane/ink.js）
  const [tSign, tSlip] = await Promise.all([hall ? null : `${plate}.webp`, `${slip}.webp`].map((f) => f && G.loadImage(base + 't/' + f).then((i) => G.texImage(i, { wrap: false }))));
  // 紙條貼在門板上：玻璃下面，眼睛往下一點就看得到
  const noteMesh = G.mesh({ P: new Float32Array([0.545, -0.255, -0.0235, 0.265, -0.250, -0.0235, 0.267, -0.078, -0.0245, 0.547, -0.083, -0.0245]), N: new Float32Array([0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1]), U: new Float32Array([0, 1, 1, 1, 1, 0, 0, 0]), C: new Uint8Array(16).fill(255), S: new Uint8Array(4).fill(10), I: new Uint16Array([0, 1, 2, 0, 2, 3]) });
  props?.add('main', 'door22', 99); props?.add('main', 'front', 99);
  const knob = nodes.knob, door = nodes.door, DOOR = [...door.pos];
  const X = { on: true, rain: 1, open: 0, glow: 1, street: 1, haze: 1, wet: 1, back: 7.5 };                 // open：門開了幾度；back：隔著玻璃看，屋裡的牆亮多少倍
  // 屋裡的小圖：一半大小、有好幾層模糊
  let TI = null; const levels = 7;
  const target = () => {
    const [w0, h0] = W.size, w = Math.max(64, Math.round(w0 * 0.5)), h = Math.max(64, Math.round(h0 * 0.5)); if (TI && TI.w === w && TI.h === h) return TI; if (TI) { gl.deleteTexture(TI.tex); gl.deleteFramebuffer(TI.fb); gl.deleteRenderbuffer(TI.rb); }
    const tex = gl.createTexture(), half = W.info.half; gl.bindTexture(gl.TEXTURE_2D, tex); gl.texStorage2D(gl.TEXTURE_2D, Math.min(levels, Math.floor(Math.log2(Math.max(w, h))) + 1), half ? gl.RGBA16F : gl.RGBA8, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    const fb = gl.createFramebuffer(), rb = gl.createRenderbuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); return (TI = { w, h, tex, fb, rb });
  };
  let U = {};
  const setup = () => {
    const op = clamp(X.open / 88), a = X.open * Math.PI / 180, gx = LEAF[0] + (LEAF[1] - LEAF[0]) * Math.max(0, Math.cos(a)) + 0.02, lit = W.lampNow * X.glow;
    // 關著的時候只有玻璃亮；打開以後，整個門洞都亮
    U = { tTI: TI.tex, tNo: T.noise, uVPx: cam.vp, uRa: op > 0 ? [mix(GLASS[0], LEAF[0], op), mix(GLASS[1], LEAF[1], op), mix(GLASS[2], -0.90, op), mix(GLASS[3], 1.10, op)] : GLASS, uRb: PANE, uGa: v3.mul([1.0, 0.62, 0.30], 2.3 * lit * (1 - 0.30 * op)), uGb: v3.mul([1.0, 0.60, 0.28], 0.75 * lit), uGap: [Math.min(gx, LEAF[1] - 0.001), LEAF[1], -0.90, 1.10], uOpen: op, uStP: [3.6, 3.5, -5.4], uStC: v3.mul([0.46, 0.72, 0.88], 6.2 * X.street * (1 + st.flash * 3)), uSky: v3.mul([0.040, 0.062, 0.088], X.street * (1 + st.flash * 6)), uRain: X.rain, uWet: X.wet, ...hall?.uniforms(X) };
  };
  const quads = (n) => { gl.bindVertexArray(null); gl.drawArrays(gl.TRIANGLES, 0, n * 6); };
  const at = (x, m) => (x ? m4.mul(m4.trs([x, 0, 0], [0, 0, 0, 1], 1), m) : m);
  const leaf = (x = 0, o = {}) => {                                          // 門板、門把：用外面的光來照
    const p = use('outTex'); p.set({ ...U, ...o, tG: lane, tP: tSign || tSlip, tK: tSlip }); const parts = (o, mat) => { for (const q of o.parts) { const t = T[q.tex]; if (t) { p.set({ uM: mat, tA: t.a, tN: t.n, uNS: 0.8, uRg: 1, uMetal: q.g.metal }); q.mesh.draw(); } } }, D = at(x, door.world());
    parts(door, D); parts(knob, m4.mul(D, m4.trs([0.751, 0.045 + X.turnY, -0.021], quat.mul(quat.euler(0, 180, 0), quat.axis([0, 0, 1], X.turn)), 1)));
    const n = use('out'); n.set({ ...U, ...o, uM: D, tG: lane, tP: tSign || tSlip, tK: tSlip }); noteMesh.draw();
  };
  X.turn = 0; X.turnY = 0;
  const glass = (x = 0, o = {}) => {
    let p = use('outPane'); p.set({ ...U, ...o, tH: T.hai, uM: at(x, door.world()) }); M.glass.draw();
    p = use('outWin'); p.set({ ...U, ...o, uM: m4.trs([x, 0, -1.872], [0, 0, 0, 1], 1), uFall: st.fall }); M.win.draw();
  };
  const haze = (set, x = 0, k = 1) => {
    const hz = k * X.haze * smooth(2.2, 5.0, v3.len(v3.sub(cam.eye, [x + 0.06, 0.4, ZW]))) * (1 - clamp(X.open / 60)); if (hz < 0.01) return; const p = use('haze'); p.set({ ...set, uRight: cam.right, uC: [x + 0.06, 0.40, -2.15], uSz: [1.35, 1.75], uCol: v3.mul(U.uGa, 0.012 * hz) }); G.strip(4); p.set({ uC: [x - 0.93, 0.62, -2.1], uSz: [0.8, 0.9], uCol: v3.mul(U.uGb, 0.012 * hz) }); G.strip(4);
  };
  // 屋裡先畫成一張小圖，給玻璃用
  const room = (solids, common) => {
    const keep = [door.on, nodes.grille.on]; door.on = false; nodes.grille.on = false;
    gl.bindFramebuffer(gl.FRAMEBUFFER, TI.fb); gl.viewport(0, 0, TI.w, TI.h); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); common((c) => ({ uEL: c.uEL * X.back })); W.view = [TI.w, TI.h]; solids(); W.view = null; common(); [door.on, nodes.grille.on] = keep;
    gl.bindTexture(gl.TEXTURE_2D, TI.tex); gl.generateMipmap(gl.TEXTURE_2D);
  };
  const kit = hall && { get U() { return U; }, X, mesh, stand, lane, tSign, tSlip, leaf, glass, haze, quads }, near = () => !hall || hall.near() > 0;
  const extras = {
    before(solids, common) { if (!X.on) return; target(); setup(); if (near()) room(solids, common); hall?.mirror(kit, common); },
    shut: () => X.on && (X.open === 0 || !near()),                            // 門關著，玻璃裡的廚房已經畫在小圖上，就不用再畫一遍
    first() { if (!X.on) return; if (hall) return hall.scene(kit); const p = use('out'); p.set({ ...U, uM: m4.trs([0, 0, 0], [0, 0, 0, 1], 1), tG: lane, tP: tSign, tK: tSlip }); mesh.draw(); if (!props.ready('door22')) stand.draw(); props.draw('main', U, { eye: cam.eye, vp: cam.vp }, 0, lane); leaf(); },
    panes() { if (!hall) glass(); },
    last() {
      if (!X.on) return; gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE); const [w, h] = W.size, set = { ...U, uRes: [w, h], uPx: h }; if (hall) return hall.last(kit, set);
      haze(set); if (X.rain > 0.01) { use('rain').set(set); quads(760); use('drip').set(set); quads(44); use('splash').set(set); gl.bindVertexArray(null); gl.drawArrays(gl.POINTS, 0, 760); }
    },
  };
  Object.assign(plug, extras);
  // 從外面看的時候，門板和門把由這裡畫；進屋以後還給 world.js
  X.set = (on) => { X.on = on; door.skip = knob.skip = on ? true : undefined; Object.assign(plug, on ? extras : { before: null, first: null, panes: null, last: null, shut: null }); };
  X.set(true); X.door = (a) => { X.open = a; W.openDoor(a); }; X.DOOR = DOOR;
  return X;
}
