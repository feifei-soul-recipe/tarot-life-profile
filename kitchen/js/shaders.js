/* 所有著色器。單位是公尺，檯面高度 y=0。畫面的 alpha 存「失焦程度」，給景深使用。 */
const disk = (n) => Array.from({ length: n }, (_, i) => { const r = Math.sqrt((i + 0.5) / n), a = i * 2.39996323; return `vec2(${(Math.cos(a) * r).toFixed(5)},${(Math.sin(a) * r).toFixed(5)})`; }).join(',');

// 罐子歪了，裡面的東西還是平的。uTip：往哪裡歪多少、剩下幾成、罐口多高；uNeck：瓶肩從哪個高度開始縮、縮完的高度、縮之前和縮之後的半徑
const TIP = `#ifndef INST
uniform vec4 uTip,uNeck;uniform float uTop;
void tip(inout vec3 p,inout vec3 n){if(uTop<=0.)return;float h=p.y/uTop;p.y*=uTip.z;p.y=clamp(p.y+dot(p.xz,uTip.xy)*h,p.y*.12,uTip.w);n.xz-=uTip.xy*h*n.y;float l=length(p.xz),m=mix(uNeck.z,uNeck.w,smoothstep(uNeck.x,uNeck.y,p.y));if(l>m)p.xz*=m/l;}
#endif`;
export const VS = `
in vec3 aP;in vec3 aN;in vec2 aU;in vec4 aC;in float aS;in vec2 aL;in vec4 iP;in vec4 iQ;
uniform mat4 uM,uVP;uniform vec3 uPc;
${TIP}
out vec3 vW,vN;out vec2 vU,vL;out vec4 vC;out float vS;
#ifdef FINE
out vec3 vO;
#endif
vec3 qr(vec4 q,vec3 v){vec3 t=2.*cross(q.xyz,v);return v+q.w*t+cross(q.xyz,t);}
void main(){vec3 p=aP,n=aN;
#ifndef INST
tip(p,n);
#endif
#ifdef INST
p=qr(iQ,(p-uPc)*iP.w)+iP.xyz;n=qr(iQ,n);
#endif
vec4 w=uM*vec4(p,1.);vW=w.xyz;vN=mat3(uM)*n;vU=aU;vC=aC;vS=aS;vL=vec2(aL.x,1.-aL.y);gl_Position=uVP*w;
#ifdef FINE
vO=p;
#endif
}`;
export const VS_SHADOW = `
in vec3 aP;in vec4 iP;in vec4 iQ;uniform mat4 uM,uVP;uniform vec3 uPc;
${TIP}
vec3 qr(vec4 q,vec3 v){vec3 t=2.*cross(q.xyz,v);return v+q.w*t+cross(q.xyz,t);}
void main(){vec3 p=aP;
#ifndef INST
vec3 n=vec3(0.);tip(p,n);
#endif
#ifdef INST
p=qr(iQ,(p-uPc)*iP.w)+iP.xyz;
#endif
gl_Position=uVP*uM*vec4(p,1.);}`;
export const FS_NONE = 'void main(){}';
export const VS_FULL = 'out vec2 vU;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vU=p*.5+.5;gl_Position=vec4(p,0.,1.);}';

/* 光：一盞燈（可搖晃、柔影）、門窗外的冷光、爐火，加上烘焙的環境反射 */
export const LIT = `
uniform vec3 uEye,uLP,uLO,uLC,uLX,uTW,uSh[9],uFP,uFC;uniform float uEL,uEW,uFocus,uAp,uT,uLods,uFr;uniform mat4 uSM;uniform vec3 uSR;uniform float uSB;
uniform sampler2D tEL,tEW,tSD;uniform sampler2DShadow tSC;
const vec3 BMIN=vec3(-2.05,-.9,-1.75),BMAX=vec3(2.05,1.77,1.45),PROBE=vec3(0.,.19,.05);
const vec2 DB[NB]=vec2[NB](DISK_B);const vec2 DF[NF]=vec2[NF](DISK_F);
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float coc(vec3 p){float z=length(p-uEye);return clamp((z-uFocus)/z*uAp,-1.,1.);}
vec3 envAt(sampler2D t,vec3 d,float l){return textureLod(t,vec2(atan(d.x,-d.z)*.15915494+.5,acos(clamp(d.y,-1.,1.))*.31830989),l).rgb;}
vec3 env(vec3 p,vec3 d,float r){vec3 k=1./(d+vec3(1e-5));vec3 m=max((BMAX-p)*k,(BMIN-p)*k);float t=min(min(m.x,m.y),m.z);vec3 q=normalize(p+d*t-PROBE);float l=r*uLods;return envAt(tEL,q,l)*uEL+envAt(tEW,q,l)*uEW*uTW;}
vec3 irr(vec3 n){return max(vec3(0.),uSh[0]+uSh[1]*n.y+uSh[2]*n.z+uSh[3]*n.x+uSh[4]*(n.x*n.y)+uSh[5]*(n.y*n.z)+uSh[6]*(3.*n.z*n.z-1.)+uSh[7]*(n.x*n.z)+uSh[8]*(n.x*n.x-n.y*n.y));}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
float lz(float d){return uSR.x*uSR.y/(uSR.y-d*(uSR.y-uSR.x));}
/* 柔影：燈罩口是一個發光的圓，離得越遠的影子越模糊；比較深度時把受光面的斜度算進去 */
float shadow(vec3 p,vec3 n,float nl){
 vec4 c=uSM*vec4(p+n*.0014,1.);if(c.w<.05)return 1.;vec2 q=c.xy/c.w;if(max(abs(q.x),abs(q.y))>.985)return 1.;
 float z=c.w,T=uSR.z,k=1./(z*T);vec3 nc=(uSM*vec4(n,0.)).xyw,Nl=vec3(nc.xy*T,nc.z);float pn=dot(Nl,vec3(q*z*T,z));
 float a=ign(gl_FragCoord.xy+5.588238*uFr)*6.2831853,bs=.0012+.0019*min(4.,sqrt(max(0.,1.-nl*nl))/max(nl,.15));mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a));float b=0.,m=0.;
 #define ZR(u) clamp(pn/min(-1e-3,dot(Nl,vec3((u)*T,1.))),z-.08,z+.08)
 /* 近照：柔度的算法跟下面一樣，只換掉「比遠近」的方法。先往燈口的每個地方拉線，在高高低低的位置找擋光的東西有多高，再拿「一半高」當分界去數有幾成被擋住；不靠面的斜度去猜，很陡的布才不會一格亮一格暗。四個方向對稱地看，網點會互相抵掉 */
 if(T<1.){if(nl<.001)return 1.;float v=0.,l=float(NF)*2.39996323,g=uSR.y/(uSR.y-uSR.x),e=.0005+.0011*min(4.,sqrt(1.-nl*nl)/max(nl,.15));mat2 Q=R*mat2(cos(l),sin(l),-sin(l),cos(l));
  #define NZ(u) lz(textureLod(tSD,(u)*.5+.5,0.).r)
  #define NC(u) textureLod(tSC,vec3((u)*.5+.5,r),0.)
  for(int i=0;i<NB;i++)for(int j=0;j<2;j++){float h=.003*exp2(4.4*fract((float(i)+.5)/float(NB)+float(j)*.5));vec2 t=R*DB[(i*4+j)%NB]*.088*k*h/(z-h),o=vec2(-t.y,t.x);vec4 x=z-vec4(NZ(q+t),NZ(q-t),NZ(q+o),NZ(q-o)),c=step(h+e,x);b+=dot(x,c);m+=dot(c,vec4(1.));}
  if(m<.5)return 1.;b/=m;float w=clamp(.088*b/(z-b),.0013,.040)*k,r=g*(1.-uSR.x/(z-max(b*.5,e)));
  for(int i=0;i<NF;i++){vec2 d=DF[i]*w,t=R*d*.70710678,o=Q*d*sqrt(.5+.5/dot(DF[i],DF[i]));v+=NC(q+t)+NC(q-t)+NC(q+o)+NC(q-o);}return mix(1.,v/float(NF*4),smoothstep(0.,.12,nl)*min(1.,m/float(NB)));}
 /* 先看正中間：碗邊這種細細的東西，只靠周圍幾點會漏看，影子裡就會冒出亮點 */
 float d0=lz(textureLod(tSD,q*.5+.5,0.).r);if(d0<ZR(q)-bs-.0008){b=d0;m=1.;}
 for(int i=0;i<NB;i++){vec2 u=q+R*DB[i]*.034*k;float d=lz(textureLod(tSD,u*.5+.5,0.).r);if(d<ZR(u)-bs-.0008-uSB*.034*length(DB[i])){b+=d;m+=1.;}}
 /* uSB：有皺的布（桌布）用。影子越糊，容許的誤差越大，不然一小片布猜錯斜度，柔影裡就會冒出一塊一塊的黑 */
 if(m<.5)return 1.;b/=m;float w=clamp(.088*(z-b)/b,.0013,.040)*k,v=0.,g=uSR.y/(uSR.y-uSR.x);bs+=uSB*(w/k-.0013);
 for(int i=0;i<NF;i++){vec2 u=q+R*DF[i]*w;v+=textureLod(tSC,vec3(u*.5+.5,g*(1.-uSR.x/(ZR(u)-bs))),0.);}return v/float(NF);}
/* 三成是燈泡直射（被燈罩切出邊緣），七成是搪瓷內壁的反光 */
vec3 lamp(vec3 p,out vec3 L){L=uLP-p;float d2=dot(L,L);L*=inversesqrt(d2);float c=dot(-L,uLX);return uLC*(.30*smoothstep(.24,.55,c)+.70*max(c,0.))/max(d2,.03);}
/* 光滑表面上看得到的燈罩倒影 */
vec3 disc(vec3 p,vec3 R,float r){float dn=dot(R,uLX);if(dn>-.03)return vec3(0.);float t=dot(uLO-p,uLX)/dn;if(t<0.)return vec3(0.);float d=length(p+R*t-uLO)/.163,b=clamp(r*r*t*3.4/.163,.02,3.);
 return uLC*(26.*smoothstep(1.+b,1.-min(b,1.),d)/(1.+b*b*.9)+170.*exp(-d*d/(.03+b*b*.6))/(1.+b*b*22.));}
float D(float nh,float a2){float t=nh*nh*(a2-1.)+1.;return a2/(3.14159*t*t);}
vec3 fres(vec3 F0,float c){return F0+(1.-F0)*pow(1.-c,5.);}
vec3 spec(vec3 p,vec3 N,vec3 V,vec3 L,vec3 F0,float r){float a=max(r*r,.0025),aw=min(1.,a+.085);vec3 H=normalize(L+V);float nl=max(dot(N,L),0.),nv=max(dot(N,V),1e-3),nh=max(dot(N,H),0.),vh=max(dot(V,H),0.),k=(r+1.)*(r+1.)*.125;
 vec3 F=fres(F0,vh);float g=1./((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.);vec3 L2;vec3 wide=lamp(p,L2)*F*D(nh,aw*aw)*g*nl*3.14159;float s=smoothstep(.22,.42,r);return s<1.?mix(disc(p,reflect(-V,N),r)*fres(F0,nv)*smoothstep(0.,.1,nl),wide,s):wide;}
vec3 iblF(vec3 F0,float r,float nv){vec4 c=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a=min(c.x*c.x,exp2(-9.28*nv))*c.x+c.y;vec2 k=vec2(-1.04,1.04)*a+c.zw;return F0*k.x+k.y;}
`;
export const shadowDefs = (nb, nf) => ({ NB: nb, NF: nf, DISK_B: disk(nb), DISK_F: disk(nf) });

/* 貼著門的金屬（門把、鑰匙）：環境的倒影是從屋子中間拍的，往門那邊照只剩一塊灰。這裡直接算倒影會落在門上的哪裡：鎖片、木頭，還是玻璃 */
const BACK = `
uniform vec4 uBk;uniform vec3 uBp,uPane;uniform float uBe;
vec3 mirror(vec3 p,vec3 d,float r){if(uBe<=0.)return env(p,d,r);
 float c=dot(d,uBk.xyz),a=.06+.35*r;vec3 e=env(p,normalize(d+uBk.xyz*max(.04-c,0.)),r);if(c>a)return e;
 float t=min(max(dot(p,uBk.xyz)-uBk.w,0.)/max(-c,.06),.30),s=.003+t*r*.8;vec3 w=p+d*t,q=w-uBp,L;vec2 u=vec2(dot(q,vec3(uBk.z,0.,-uBk.x)),q.y);
 vec3 l=lamp(w,L),E=l*max(dot(uBk.xyz,L),0.),b=vec3(.114,.056,.024)*(E+irr(uBk.xyz)*.45);
 b=mix(b,vec3(.50,.27,.085)*(E*.55+env(w,d-2.*c*uBk.xyz,.6)),(1.-smoothstep(.0235-s,.0235+s,abs(u.x)))*(1.-smoothstep(.095-s,.095+s,abs(u.y))));
 b=mix(b,uPane,(1.-smoothstep(-.053-s,-.053+s,u.x))*smoothstep(-.009-s,-.009+s,u.y));
 return mix(e,b*t/(t+.010),uBe*smoothstep(a,-a,c));}`;

/* 一般材質：木、陶、鐵、食材；LM=烘焙光照，LIQ=蜂蜜與麻油，GLASS=玻璃罐 */
export const FS_OBJ = LIT + BACK + `
in vec3 vW,vN;in vec2 vU,vL;in vec4 vC;in float vS;out vec4 o;
uniform sampler2D tA,tN;uniform float uMetal,uGlow,uNS,uRg,uAmb,uTh;uniform vec3 uGain;uniform vec3 uCol,uAdd;uniform vec4 uOcc[12];uniform int uOccN;
#ifdef LM
uniform sampler2D tLL,tLW;uniform vec2 uLS;
#endif
void main(){
 vec3 V=normalize(uEye-vW),N0=normalize(vN);if(!gl_FrontFacing)N0=-N0;
#ifdef GLASS
 vec3 N=N0;float nv=abs(dot(N,V)),f=.04+.96*pow(1.-nv,4.);vec3 L;vec3 lc=lamp(vW,L);vec3 R=reflect(-V,N);
 vec3 c=env(vW,R,.04)*f*1.15+spec(vW,N,V,L,vec3(.05),.06);float edge=pow(1.-nv,2.2);
 o=vec4(c+vec3(.62,.70,.66)*irr(N)*edge*.16,clamp(edge*.42+f*.5,0.,.8));
#else
 vec4 C=clamp(vC,0.,1.);vec3 alb=texture(tA,vU).rgb*pow(C.rgb*2.,vec3(2.2))*uGain;vec3 nr=texture(tN,vU).rgb;
 vec3 p1=dFdx(vW),p2=dFdy(vW);vec2 t1=dFdx(vU),t2=dFdy(vU);vec3 c2=cross(p2,N0),c1=cross(N0,p1),T=c2*t1.x+c1*t2.x,B=c2*t1.y+c1*t2.y;float im=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));
 vec2 m=(nr.xy*2.-1.)*uNS;vec3 N=normalize(T*im*m.x+B*im*m.y+N0*sqrt(max(.05,1.-dot(m,m))));
 float ao=C.a,sss=clamp(vS,0.,1.),nv=max(dot(N,V),.02),r=clamp(nr.b*uRg,.05,1.);vec3 dn=fwidth(N);r=min(1.,sqrt(r*r+min(.14,.32*dot(dn,dn))));
 vec3 L;vec3 lc=lamp(vW,L);float nl=dot(N,L),n0=dot(N0,L),sh=1.;
 // 會透光的圓東西（蘿蔔）：背光面的光是從另一邊穿過來的，影子要看進光的那一面，不然會在交界線上斷掉。uTh：穿過去大約多厚
 float thru=uTh>0.?1.-smoothstep(.06,.24,n0):0.;if(thru<1.&&nl>-.45)sh=shadow(vW,N0,max(n0,0.));if(sss>.001&&uSR.z>=1.)sh=mix(1.,sh,smoothstep(0.,.06,n0));if(thru>0.)sh=mix(sh,shadow(vW+L*(.004+uTh*max(-n0,0.)),L,1.),thru);
 vec3 F0=mix(vec3(.04),alb,uMetal);
 // 透光的食材：光會滲進暗部，顏色跟著食材走
 vec3 ct=pow(alb/(max(alb.r,max(alb.g,alb.b))+1e-3),vec3(1.4)),wr=mix(vec3(lum(ct)),ct,.8)*sss*.52,df=max(vec3(0.),(nl+wr)/(1.+wr))/(1.+wr*.6);df*=mix(vec3(sh),vec3(sh)+(1.-vec3(sh))*ct*.22*sss,step(.001,sss));
 vec3 gi;float so=ao;
#ifdef LM
 vec3 a=texture(tLL,vL).rgb,b=texture(tLW,vL).rgb;gi=a*a*uLS.x*uEL+b*b*uLS.y*uEW*uTW;so=clamp(lum(gi)/(.012*uEL+.0045*uEW),0.,1.);
#else
 gi=irr(N)*ao*uAmb;
#endif
 float oc=1.;for(int i=0;i<uOccN;i++){vec3 q=uOcc[i].xyz-vW;float d2=dot(q,q);float rr=uOcc[i].w;oc*=1.-.92*clamp(max(0.,dot(N0,q)*inversesqrt(d2)+.10)*rr*rr/d2,0.,1.);}
#ifndef LM
 oc=mix(1.,oc,.0);
#endif
 gi*=oc;so*=oc;
 vec3 fd=uFP-vW;float f2=dot(fd,fd);vec3 fl=uFC*max(dot(N,fd)*inversesqrt(f2),0.)/(f2+.004)*(1.-smoothstep(.070,.125,vW.y));
#ifdef LIQ
 float th=mix(1.7,.55,nv);vec3 tr=pow(uCol,vec3(th*1.45)),bk=refract(-V,N,.72);vec3 c=env(vW,bk,.55)*tr*1.5+tr*lc*(sh*.20+.80*pow(max(dot(-V,L)*.5+.5,0.),3.)*(.35+.65*sh))*.55+uCol*uCol*(gi*.55+lc*df*.16);
#else
 vec3 c=alb*(1.-uMetal)*(lc*df+gi+fl);
 float bt=pow(clamp(dot(V,-normalize(L+N*.35)),0.,1.),3.)*sss;c+=alb*alb*lc*bt*.55*(.3+.7*sh);
#endif
 c+=spec(vW,N,V,L,F0,r)*sh+mirror(vW,reflect(-V,N),r)*iblF(F0,r,nv)*so*mix(1.,.86,r);
 c+=uGlow*alb*uLC*vec3(1.,.93,.80)+uAdd*alb;
 o=vec4(clamp(c,0.,64.),coc(vW));
#endif
}`;

/* 頭髮：一根一根的細帶子。光打在上面會沿著髮絲拉出一條亮帶；燈在後面的時候，邊緣的髮絲會透光 */
export const FS_HAIR = LIT + `
in vec3 vW,vN;in vec2 vU,vL;in vec4 vC;in float vS;out vec4 o;uniform float uAmb;uniform vec3 uCen;
void main(){
 vec3 V=normalize(uEye-vW),T=normalize(vN),B=normalize(cross(T,V)),F=cross(B,T),Nf=normalize(F*sqrt(max(.05,1.-vU.x*vU.x*.85))+B*vU.x*.9),No=normalize(vW-uCen);
 vec3 L;vec3 lc=lamp(vW,L);float ao=vC.a,tone=vC.r*2.,sh=vC.b;
 float tv=dot(T,V);vec3 Lp=normalize(L-T*dot(T,L)),Vp=normalize(V-T*tv);float ph=dot(Lp,Vp);
 vec3 T1=normalize(T+Nf*.10),T2=normalize(T-Nf*.16);float a1=dot(T1,L),b1=dot(T1,V),a2=dot(T2,L),b2=dot(T2,V),a0=dot(T,L);
 float c1=sqrt(max(0.,1.-a1*a1))*sqrt(max(0.,1.-b1*b1))-a1*b1,c2=sqrt(max(0.,1.-a2*a2))*sqrt(max(0.,1.-b2*b2))-a2*b2,c0=sqrt(max(0.,1.-a0*a0))*sqrt(max(0.,1.-tv*tv))-a0*tv;
 float rim=pow(1.-clamp(abs(dot(No,V)),0.,1.),3.),deep=smoothstep(.15,.75,ao);vec3 col=vec3(.0130,.0106,.0090)*tone,tint=vec3(.42,.345,.275);
 vec3 c=lc*sh*(vec3(.018)*tone*pow(max(c1,0.),60.)*(.35+.65*max(ph,0.))+tint*.010*tone*pow(max(c2,0.),16.)*(.4+.6*max(ph,0.))+tint*.19*tone*pow(max(c0,0.),9.)*pow(max(-ph,0.),2.5)*deep+col*sqrt(max(0.,1.-a0*a0))*(.30+.70*clamp(dot(No,L)*.7+.3,0.,1.)));
 c+=lc*(.25+.75*sh)*tint*.055*tone*rim*deep*clamp(.65-.6*dot(V,L),0.,1.);
 vec3 Na=normalize(No*.7+F*.5);c+=irr(Na)*col*ao*(uAmb*4.+.33)+env(vW,reflect(-V,Na),.6)*.022*ao*pow(max(1.-abs(tv),0.),.5);
 o=vec4(c*vC.g,coc(vW));}`;

/* 湯面：油珠、泡泡、漣漪、浮沫 */
export const FS_SOUP = LIT + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform sampler2D tNo;uniform vec3 uC,uBroth,uSwirl;uniform float uR,uBoil,uBub,uFoam,uOil,uMix,uWind,uShade,uDeep,uShd;uniform vec2 uSpin;uniform vec4 uRip[6];
vec2 h2(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xx+a.yz)*a.zy);}
// uSpin：x 是整鍋轉了多少，y 是現在轉得多快（中間比外圈快一點，才會捲出漩渦）
void main(){vec2 p0=vW.xz-uC.xz;float px=length(fwidth(p0))*.55,rr=length(p0)/uR,tw=uSpin.x+uSpin.y*(1.-rr)*(1.-rr);vec2 cs=vec2(cos(tw),sin(tw)),p=vec2(cs.x*p0.x+cs.y*p0.y,cs.x*p0.y-cs.y*p0.x);vec3 V=normalize(uEye-vW);vec2 n=vec2(0.),nr=vec2(0.);
 vec3 n1=texture(tNo,p*3.1+uT*vec2(.011,.017)).rgb-.5,n2=texture(tNo,p*7.3-uT*vec2(.021,.013)).rgb-.5;n+=(n1.xy*.055+n2.xy*.035)*(1.+uBoil*4.5);
 for(int i=0;i<6;i++){vec2 d=p0-uRip[i].xy;float l=length(d)+1e-4,t=uRip[i].z,w=exp(-pow((l-t*.10)/.012,2.))*exp(-t*2.4)*uRip[i].w;nr+=d/l*sin((l-t*.10)*420.)*w*.42;}
 // 油珠：小小的圓，聚在一起又散開
 float oil=0.;vec2 on=vec2(0.);for(int k=0;k<2;k++){float s=k==0?34.:62.;vec2 q=(p+n1.xy*.010+float(k)*.7)*s+vec2(uT*.02,uT*.013);vec2 c=floor(q);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=c+vec2(x,y),h=h2(g+float(k)*17.);vec2 d=q-(g+.5+(h-.5)*.62);float R=(.12+.34*h.x*h.y)*smoothstep(-.05,.05,uOil-h.y),l=length(d);float e=1.-smoothstep(R-.05,R,l);oil=max(oil,e*.9);on+=d/(l+1e-3)*exp(-pow((l-R)/.05,2.))*step(.02,R)*.34;}}
 // 滾：泡泡鼓起、破掉
 float bub=0.,rim=0.;vec2 bn=vec2(0.);for(int k=0;k<2;k++){float s=k==0?26.:52.;vec2 q=p*s+float(k)*3.3;vec2 c=floor(q);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=c+vec2(x,y),h=h2(g+floor(uBub+h2(g).x*7.)*1.7);float f=fract(uBub+h2(g).x*7.);vec2 d=q-(g+.5+(h-.5)*.7);float on2=step(h.x,uBoil*.95+.03),R=(.14+.34*h.y)*sqrt(f)*on2,l=length(d);float in1=on2*smoothstep(R+px*s,R-px*s,l);bn+=d/max(R,.01)*.95*in1;bub=max(bub,.6*in1);rim=max(rim,exp(-pow((l-R)/.045,2.))*on2*step(.03,R));}}
 float fo=smoothstep(.42,.66,texture(tNo,p*5.2+uT*.006).b+texture(tNo,p*14.).b*.25-.12+uFoam*.55-(1.-smoothstep(.70,1.,rr))*.34*(1.-uFoam));fo=clamp(max(fo*step(.001,uFoam+.0001),smoothstep(.965,1.,rr)*.35),0.,1.);
 vec3 fc=texture(tNo,p*31.).rgb;n+=on*.5*(1.-fo)+bn*(1.-fo*.5)+(fc.xy-.5)*fo*.9;n=vec2(cs.x*n.x-cs.y*n.y,cs.y*n.x+cs.x*n.y)+nr;
 vec3 Ng=normalize(vN);vec3 N=normalize(Ng+vec3(n.x,0.,n.y));vec3 L;vec3 lc=lamp(vW,L);float nl=max(dot(N,L),0.),sh=mix(1.,shadow(vW,Ng,max(dot(Ng,L),0.)),uShd),nv=max(dot(N,V),.02);
 // 攪拌時拉出來的顏色：一絲一絲繞著漩渦，越攪越細。uMix 是門檻（world.js 的 cut），uWind 是繞了多緊
 float lr=min(-log(max(rr,.05)),2.2);vec2 sv=vec2((atan(p0.y,p0.x)-uSpin.x)/6.2831853-uWind*lr*.32,-lr*.42);float sw=smoothstep(uMix-.09,uMix+.09,textureLod(tNo,sv,2.6).r*.72+textureLod(tNo,sv*2.+vec2(.37,.11),3.).g*.28)*smoothstep(.02,.16,rr)*.8;vec3 alb=mix(uBroth,uSwirl,sw);
 float dp=smoothstep(1.,.45,rr);alb*=mix(vec3(1.06),alb/(max(alb.r,max(alb.g,alb.b))+.02),uDeep*(.45+.75*dp)*(1.-oil*.4));alb*=.92+.22*(n2.z+n1.z);alb=mix(alb,alb*vec3(1.22,1.06,.66)+vec3(.05,.030,.0),oil*.75);alb*=1.-.30*clamp(length(on),0.,1.);alb=mix(alb,mix(vec3(.86,.80,.68),alb,.28)*(.72+.5*fc.r),fo*.92);alb+=rim*.05;
 float wall=mix(1.,.62,smoothstep(.55,1.,rr))*uShade;vec3 c=alb*(lc*nl*mix(sh,1.,.12)+irr(N)*wall);
 // 看得越平，倒影越糊：門上的玻璃映在湯面上是一片柔柔的亮，不是一條直線把湯切成兩個顏色
 c+=spec(vW,N,V,L,vec3(.022),mix(.07,.6,fo))*sh*.9+env(vW,reflect(-V,N),mix(.05+.45*(1.-smoothstep(.32,.72,nv)),.7,fo))*iblF(vec3(.022),mix(.08,.7,fo),nv)*mix(1.,.6,smoothstep(.8,1.,rr))*uShade;
 o=vec4(c,coc(vW));}`;

export const VS_SOUP = `
in vec3 aP;uniform mat4 uVP;uniform vec3 uC;uniform float uR,uT,uBoil,uDome;uniform sampler2D tNo;out vec3 vW,vN;out vec2 vU;
// 取樣要跟格子一樣粗（LOD 3），不然中央那圈格子會變成一根一根的放射線
float hv(vec2 d){return textureLod(tNo,d*.35+uT*vec2(.05,.03),3.).r-.5;}
void main(){vec2 d=aP.xz;float r=dot(d,d),n=hv(d),n2=textureLod(tNo,d*.9-uT*vec2(.11,.17),4.).g-.5;
 float k=(1.-r*r)*uBoil,e=.06;vec2 g=vec2(hv(d+vec2(e,0.))-n,hv(d+vec2(0.,e))-n)*.030*k/e-2.*d*uDome;
 vW=uC+vec3(d.x*uR,uDome*(1.-r)+(n*.012+n2*.007)*k,d.y*uR);vN=normalize(vec3(-g.x/uR,1.,-g.y/uR));vU=d;gl_Position=uVP*vec4(vW,1.);}`;

/* 湯滾出來：沿著鍋口翻過去，一道一道往下流。
   thick(u, s) 是湯在鍋壁上的厚度（公尺）：u 繞鍋子一圈，s 從鍋口裡面沿著鍋壁往外、往下走（K 是鍋壁真正的形狀）。
   厚度小於 0 就藏在鍋壁裡，所以邊緣是圓的、尖端會墜成一滴；uPuff 變小，就整片慢慢變薄、收掉 */
const FOAM = `
uniform float uOver,uPuff;uniform sampler2D tNo;
float h1(float n){return fract(sin(n*91.17+3.1)*43758.5453);}
float sx(float a,float b,float k){float h=clamp(.5+.5*(a-b)/k,0.,1.);return mix(b,a,h)+k*h*(1.-h);}
float thick(float u,float s){
 float go=smoothstep(.01,.20,uOver),rt=1.-smoothstep(0.,.95,uPuff),dn=smoothstep(.20,.90,rt),S=mix(.0205,.0325+.0040*uOver,go);
 vec3 n=textureLod(tNo,vec2(u*4.,s*2.-uT*.012),3.).rgb-.5,m=textureLod(tNo,vec2(u*11.,s*6.-uT*.04),3.).rgb-.5;
 // 放手以後（rt 0 → 1）：泡沫先塌，那一圈再翻回鍋口裡、沿著內壁退下去
 float c0=mix(.019,.002,dn),E=mix(S+n.r*.014*go,.011,dn),b=s<c0?(c0-s)/mix(.019,.012,dn):(s-c0)/(E-c0),H=max(0.,.0028+.0026*go+.0070*n.g+.0034*m.r)*max(uPuff,.95)*mix(1.,.34,smoothstep(0.,.55,rt)),h=H*(1.-b*b)-.0060*(1.-go)-.0034*smoothstep(.62,1.,rt),c=floor(u*13.-.5);
 // 一道一道：放手以後繼續往下流，尾巴越拉越細，流到鍋底就沒了
 for(float i=-1.;i<3.;i++){float k=mod(c+i,13.),a=(c+i+.5+(h1(k)-.5)*.8)/13.,t=h1(k+40.)*.58,p=smoothstep(t,t+.42,uOver),w=mix(.0042,.0092,h1(k+20.))*(1.-.45*rt),L=.026+p*(.016+.080*h1(k+60.))+rt*rt*(.060+.050*h1(k+80.));
  float r=w*(.84+.34*exp(-pow((L-w-s)/(w*1.5),2.))+.8*exp(-max(0.,s-.026)/.006)*(1.-rt))*mix(1.,smoothstep(-.085,.004,s-L),smoothstep(0.,.6,rt))+.0001,x=(u-a)*.80+.0020*sin(s*62.+k*2.)+.0009*sin(s*151.+k*5.),d=s>L-r?length(vec2(x,s-L+r)):abs(x);
  h=sx(h,max(min(r,w*1.15)*.60*mix(.45,1.,p)*(1.-d*d/(r*r)),-.0060)-.0070*(1.-smoothstep(0.,.10,p))-.0060*(1.-smoothstep(.014,.027,s))-.0030*smoothstep(.70,1.,rt),.0014);}
 return max(h,-.0030);}`;
export const VS_FOAM = 'uniform float uT;' + FOAM + `
in vec3 aP;uniform mat4 uVP;uniform vec3 uC;out vec3 vW,vN,vT;out vec2 vU;
const vec2 K[15]=vec2[15](vec2(.1187,.0879),vec2(.1174,.0996),vec2(.1225,.1080),vec2(.1272,.1010),vec2(.1271,.0923),vec2(.1263,.0837),vec2(.1260,.0750),vec2(.1261,.0663),vec2(.1264,.0576),vec2(.1265,.0489),vec2(.1265,.0402),vec2(.1259,.0316),vec2(.1246,.0230),vec2(.1219,.0148),vec2(.1170,.0077));
const float Q[15]=float[15](0.,.0118,.0216,.0300,.0387,.0473,.0560,.0647,.0734,.0821,.0908,.0995,.1082,.1168,.1254);
vec2 path(float s){int i=0;for(int k=1;k<14;k++)if(s>Q[k])i=k;return mix(K[i],K[i+1],clamp((s-Q[i])/(Q[i+1]-Q[i]),0.,1.));}
void main(){float u=aP.x,s=aP.y*.1254,an=u*6.2831853;vec2 c=vec2(cos(an),sin(an)),t=normalize(path(s+.0024)-path(s-.0024)),n=vec2(-t.y,t.x),q=path(s)+n*thick(u,s);
 vW=uC+vec3(c.x*q.x,q.y,c.y*q.x);vN=vec3(c.x*n.x,n.y,c.y*n.x);vT=vec3(c.x*t.x,t.y,c.y*t.x);vU=vec2(u,s);gl_Position=uVP*vec4(vW,1.);}`;
export const FS_FOAM = LIT + FOAM + `
in vec3 vW,vN,vT;in vec2 vU;out vec4 o;uniform vec3 uBroth;
vec2 h2(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xx+a.yz)*a.zy);}
vec3 cell(vec2 p){vec2 c=floor(p),bd=vec2(0.);float best=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=c+vec2(x,y),d=g+.5+(h2(g)-.5)*.85-p;float l=dot(d,d);if(l<best){best=l;bd=d;}}return vec3(-bd*1.7,smoothstep(.62,.25,sqrt(best)));}
void main(){float u=vU.x,s=vU.y,e=.0006,h=thick(u,s),an=u*6.2831853;if(h<.0002)discard;vec3 V=normalize(uEye-vW),n0=normalize(vN),Ts=normalize(vT),Tg=vec3(-sin(an),0.,cos(an)),N=normalize(n0-Tg*((thick(u+e/.80,s)-h)/e)-Ts*((thick(u,s+e)-h)/e));
 // 鍋口那一圈是細細的泡沫，往下流的只剩湯
 float f=smoothstep(.056,.026,s)*smoothstep(.0008,.0030,h);vec2 p=vec2(u*300.,s*383.-uT*.5);vec3 k=cell(p),k2=cell(p*2.1+7.);N=normalize(N+(Tg*(k.x*.55+k2.x*.45)+Ts*(k.y*.55+k2.y*.45))*(.05+.32*f));N=normalize(N+V*max(0.,.03-dot(N,V)));
 vec3 L;vec3 lc=lamp(vW,L);float sh=shadow(vW,n0,max(dot(n0,L),0.)),ro=mix(.10,.32,f);vec3 wr=vec3(.5,.42,.32),df=max(vec3(0.),(dot(N,L)+wr)/(1.+wr));
 vec3 alb=mix(mix(uBroth*vec3(1.04,.97,.86),vec3(.92,.87,.77),.10),mix(vec3(.92,.87,.77),uBroth,.32),f*(.35+.33*k.z+.32*k2.z))*mix(.70,1.,smoothstep(0.,.0026,h));
 vec3 c=alb*(lc*df*(.25+.75*sh)+irr(N)*1.1)+spec(vW,N,V,L,vec3(.03),ro)*sh+env(vW,reflect(-V,N),ro)*iblF(vec3(.03),ro,max(dot(N,V),.03));o=vec4(c,coc(vW));}`;

/* 門：海棠花壓花玻璃。光從外面透進來，影子站在後面 */
export const FS_DOOR = LIT + `
in vec3 vW,vN;in vec2 vU;in vec4 vC;out vec4 o;uniform sampler2D tH,tM,tNo;uniform vec3 uBack,uGlowPos;uniform vec4 uMan;uniform float uDist,uManA,uRain,uFlash;uniform vec4 uFog;uniform mat4 uM;
void main(){vec3 V=normalize(uEye-vW);vec2 p=vU;vec3 h=texture(tH,p/.150).rgb;vec2 n=(h.xy*2.-1.);vec3 N=normalize(mat3(uM)*vec3(n*.85,1.));
 vec2 q=p+n*.030,f=p+n*.62;float dr=texture(tNo,vec2(q.x*2.2,q.y*.35+uT*.35)).r*texture(tNo,vec2(q.x*5.,q.y*.6+uT*.62)).g;
 vec2 gd=(f-uGlowPos.xy)*vec2(1.,.78);float g=exp(-dot(gd,gd)*uGlowPos.z),amb=.055+.10*smoothstep(-.3,1.4,f.y)+.17*exp(-dot(p-uGlowPos.xy,p-uGlowPos.xy)*4.2);
 vec3 back=uBack*(amb*vec3(.86,.96,1.10)+1.18*g*vec3(1.12,1.,.84))*(1.-.16*uRain+dr*.75*uRain)*(1.+uFlash);
 vec2 m=((q-uMan.xy)/uMan.z-vec2(-.375,-.05))/vec2(.75,1.);vec3 k=texture(tM,vec2(m.x,1.-m.y)).rgb;float in_=step(0.,m.x)*step(m.x,1.)*smoothstep(-.6,.0,m.y)*step(m.y,1.);if(m.y<0.)k=texture(tM,vec2(m.x,.995)).rgb;
 float s=uDist<.5?mix(k.r,k.g,uDist*2.):mix(k.g,k.b,uDist*2.-1.);back*=mix(1.,.085,clamp(s*in_*uManA,0.,1.));
 float fg=uFog.w*exp(-dot((p-uFog.xy)*vec2(1.,1.25),(p-uFog.xy)*vec2(1.,1.25))/(uFog.z*uFog.z))*(.72+.5*texture(tNo,p*3.).r);vec3 c=mix(back*mix(.72,1.06,h.b),uBack*vec3(.30,.31,.31),clamp(fg,0.,.85));vec3 L;vec3 lc=lamp(vW,L);vec3 R=reflect(-V,N);c+=env(vW,R,.12)*.055+lc*(pow(max(dot(R,L),0.),70.)*.55+max(dot(N,L),0.)*.018);o=vec4(c,coc(vW));}`;

/* 小窗：雨水沿玻璃滑下，水珠裡是顛倒的街燈 */
export const FS_WINDOW = LIT + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform sampler2D tCity,tNo;uniform float uFall,uFlash,uWet;uniform vec3 uBack;
vec3 h3(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xxy+a.yzz)*a.zyx);}
vec3 drops(vec2 u){vec2 acc=vec2(0.);float m=0.;
 for(int k=0;k<2;k++){float s=k==0?34.:58.;vec2 q=u*s+float(k)*5.7;vec2 c=floor(q);vec3 h=h3(c);float life=fract(h.z+uT*.035*(.5+h.x)),R=(.10+.26*h.x)*smoothstep(0.,.12,life)*(1.-smoothstep(.82,1.,life))*step(h.y,.62)*uWet;vec2 d=fract(q)-.5-(h.xy-.5)*.45;d.y*=.86;float l=length(d);if(l<R){acc+=d/R*.9;m=1.;}}
 for(int k=0;k<2;k++){float s=k==0?11.:17.;vec2 q=u*vec2(s,s*.24);q.x+=float(k)*3.1;float cx=floor(q.x);float hh=h3(vec2(cx,float(k)+7.)).x;q.y+=uFall*(.10+.16*hh)+hh*9.;vec2 c=vec2(cx,floor(q.y));vec3 h=h3(c);vec2 f=fract(q);float t=f.y;float wob=sin(q.y*9.+h.x*6.)*.08;float x=f.x-.5-(h.y-.5)*.5-wob;vec2 d=vec2(x,(t-.24)*3.4);float R=.15*(.6+.5*h.z)*step(h.x,.55)*uWet,l=length(d*vec2(1.,.72));if(l<R){acc+=d/R;m=1.;}float tr=smoothstep(.055,.02,abs(x))*smoothstep(.24,.30,t)*smoothstep(1.,.45,t)*step(.01,R);acc.x+=x/.055*tr*.55;m=max(m,tr*.55);}
 return vec3(acc,m);}
void main(){vec2 u=vU;vec3 d=drops(u);vec2 cu=vec2((u.x+1.235)/.60,1.-(u.y-.24)/.84);vec2 off=vec2(d.x,-d.y)*.20*step(.01,d.z);
 vec3 soft=texture(tCity,cu*.92+.04).rgb*.55+texture(tCity,cu*.92+.04+vec2(.012,.02)).rgb*.45,ref=texture(tCity,cu+off).rgb;vec3 c=mix(soft*.62+vec3(.010,.016,.024),ref*1.5,d.z);
 c*=uBack*(1.+uFlash*2.);vec3 V=normalize(uEye-vW),N=normalize(vec3(d.xy*.5*d.z,1.));vec3 L;vec3 lc=lamp(vW,L);c+=env(vW,reflect(-V,N),.10)*.05+lc*pow(max(dot(reflect(-V,N),L),0.),60.)*.4;o=vec4(c,coc(vW));}`;

/* 蒸氣、塵埃、爐火、倒下的細流 */
export const VS_BILL = `
uniform mat4 uVP;uniform vec3 uEye,uC,uRight;uniform vec2 uSz;out vec2 vU;out vec3 vW;void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);vU=q;vW=uC+uRight*(q.x-.5)*uSz.x+vec3(0.,1.,0.)*q.y*uSz.y;gl_Position=uVP*vec4(vW,1.);}`;
export const FS_STEAM = LIT + `
in vec2 vU;in vec3 vW;out vec4 o;uniform sampler2D tNo;uniform float uA,uSeed,uRun;
void main(){vec2 u=vU;float t=uRun+uSeed;float bend=(textureLod(tNo,vec2(uSeed*.37,u.y*.20-t*.045),2.).r-.5)*u.y*.9;float x=(u.x-.5-bend)*2.;
 vec2 q=vec2(x*.16/(.60+u.y*.8),u.y*.26);vec2 w=textureLod(tNo,q*.7+vec2(uSeed,-t*.040),3.).rg-.5;float n=textureLod(tNo,q*1.2+w*.13+vec2(uSeed*.7,-t*.075),2.2).r,n2=textureLod(tNo,q*2.6+w*.20+vec2(-uSeed,-t*.13),2.6).b;
 float d=smoothstep(.44,.80,n*.74+n2*.32);float wd=mix(.34,.95,smoothstep(0.,.8,u.y));d*=exp(-pow(x/wd,2.)*2.4)*smoothstep(0.,.12,u.y)*pow(1.-u.y,1.3);
 vec3 L;vec3 lc=lamp(vW,L);vec3 V=normalize(uEye-vW);float ph=.45+1.5*pow(max(dot(-V,L)*.5+.5,0.),4.);float nr=smoothstep(.10,.45,length(uEye-vW)),a=clamp(d*uA*nr,0.,1.);o=vec4((lc*ph*.42+irr(vec3(0.,1.,0.))*.9+vec3(.004,.006,.009)*uEW)*a,a*.5);}`;
export const VS_DUST = `
uniform mat4 uVP;uniform float uT,uPx;uniform vec3 uEye;out float vA;out vec3 vW;out float vR;
float h(float n){return fract(sin(n*127.1)*43758.5453);}
void main(){float i=float(gl_VertexID);vec3 b=vec3(h(i)*2.2-1.1,h(i+.37)*1.0-.02,h(i+.71)*1.5-.95);float s=.25+h(i+.9);b+=vec3(sin(uT*.11*s+i)*.07,sin(uT*.07*s+i*1.7)*.06+fract(uT*.006*s+h(i+.2))*.10,cos(uT*.09*s+i*.6)*.07);vW=b;vA=.35+.65*h(i+.55);vR=h(i+.13);gl_Position=uVP*vec4(b,1.);gl_PointSize=clamp(uPx*(.0011+.0016*vR)/gl_Position.w,1.4,14.);}`;
export const FS_DUST = LIT + `
in float vA,vR;in vec3 vW;out vec4 o;uniform float uA;void main(){vec2 p=gl_PointCoord*2.-1.;float d=smoothstep(1.,.2,length(p));vec3 L;vec3 lc=lamp(vW,L);float tw=.5+.5*sin(uT*(.6+vR)+vR*40.);o=vec4(lc*d*vA*(.25+.75*tw)*uA*.16,0.);}`;
/* 瓦斯火：一根一根從鍋底下往外舔，貼著鍋子的弧度 */
export const VS_FLAME = `
uniform mat4 uVP;uniform vec3 uEye,uC,uUp;uniform vec2 uSz;out vec2 vU;out vec3 vW;void main(){vec2 q=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));vec3 S=normalize(cross(uUp,uEye-uC));vU=q;vW=uC+S*(q.x-.5)*uSz.x+uUp*q.y*uSz.y+vec3(0.,1.,0.)*q.y*q.y*uSz.y*.12;gl_Position=uVP*vec4(vW,1.);}`;
export const FS_FLAME = `
in vec2 vU;in vec3 vW;out vec4 o;uniform float uA,uSeed,uT;uniform sampler2D tNo;void main(){vec2 u=vU;float n=texture(tNo,vec2(uSeed*.31+u.x*.12,u.y*.22-uT*.9)).r-.5;float x=(u.x-.5)*2.+n*.55*u.y;float w=.60*pow(1.-u.y,.62)*smoothstep(-.12,.16,u.y);float d=smoothstep(w,w*.25,abs(x));float core=smoothstep(w*.62,w*.1,abs(x))*smoothstep(.62,.05,u.y);
 vec3 c=mix(vec3(.05,.22,1.25),vec3(.55,.95,1.5),core)*d+vec3(1.4,.50,.10)*d*smoothstep(.45,1.,u.y)*.55;o=vec4(c*uA*1.6,0.);}`;
export const VS_STREAM = `
uniform mat4 uVP;uniform vec3 uEye,uA0,uA1;uniform float uT,uW,uCut0,uCut1,uLip;out vec2 vU;out vec3 vW,vN;void main(){float k=float(gl_VertexID>>1)/40.;k=mix(k,k*k*(2.-k),uLip);float s=float(gl_VertexID&1)*2.-1.;float t=mix(uCut0,uCut1,k);vec3 p=vec3(mix(uA0.x,uA1.x,1.-pow(1.-t,2.6)),mix(uA0.y,uA1.y,t*t*.75+t*.25),mix(uA0.z,uA1.z,1.-pow(1.-t,2.6)));p.xz+=vec2(sin(t*9.-uT*5.),cos(t*7.-uT*4.))*.0011*t;float w=uW*mix(1.25,.62,smoothstep(0.,.45,t))*(1.+.10*sin(t*26.-uT*17.))*(1.+1.4*smoothstep(.965,1.,t))*(uCut0>.002?sqrt(clamp(k*7.,0.,1.)):1.)*(uCut1<.998?sqrt(clamp((1.-k)*9.,0.,1.)):1.)*(1.+uLip*.20*(1.-smoothstep(0.,.13,t)));vec3 V=normalize(uEye-p),D=uA1-uA0,h=D*2.6*pow(1.-t,1.6),T=normalize(vec3(mix(0.,h.x,uLip)+.0001,mix(-1.,D.y*(1.5*t+.25),uLip),mix(0.,h.z,uLip))),S=normalize(cross(T,V));vN=S;vU=vec2(s,t);vW=p+S*s*w;gl_Position=uVP*vec4(vW,1.);}`;
export const FS_STREAM = LIT + `
in vec2 vU;in vec3 vW,vN;out vec4 o;uniform vec3 uCol;uniform float uSolid,uTint,uLip;void main(){vec3 V=normalize(uEye-vW);float x=vU.x;vec3 N=normalize(vN*x+V*sqrt(max(.02,1.-x*x)));N=normalize(mix(N,vec3(0.,1.,0.),uLip*(1.-smoothstep(.01,.17,vU.y))));vec3 L;vec3 lc=lamp(vW,L);float nv=max(dot(N,V),.05);vec3 tr=pow(uCol,vec3(mix(1.6,.55,nv)))*(1.-uSolid);if(uTint>.5){o=vec4(tr,1.);return;}
 vec3 c=tr*lc*.2+uCol*(lc*max(dot(N,L)*.7+.3,0.)+irr(N))*uSolid;c+=spec(vW,N,V,L,vec3(.04),.08)+env(vW,reflect(-V,N),.08)*iblF(vec3(.04),.1,nv);o=vec4(c,coc(vW));}`;

/* 後製：縮圖、景深、光暈、合成 */
export const FS_DOWN = 'in vec2 vU;out vec4 o;uniform sampler2D t;uniform vec2 uPx;uniform float uTh;void main(){vec4 a=texture(t,vU+uPx*vec2(-.5,-.5)),b=texture(t,vU+uPx*vec2(.5,-.5)),c=texture(t,vU+uPx*vec2(-.5,.5)),d=texture(t,vU+uPx*vec2(.5,.5));vec4 s=(a+b+c+d)*.25;if(uTh>0.){float l=max(s.r,max(s.g,s.b));s.rgb*=smoothstep(uTh*.35,uTh,l);s.rgb=min(s.rgb,vec3(24.));}o=s;}';
export const FS_UP = 'in vec2 vU;out vec4 o;uniform sampler2D t;uniform vec2 uPx;uniform float uG;void main(){vec3 s=texture(t,vU+uPx*vec2(-1.,0.)).rgb+texture(t,vU+uPx*vec2(1.,0.)).rgb+texture(t,vU+uPx*vec2(0.,1.)).rgb+texture(t,vU+uPx*vec2(0.,-1.)).rgb;s*=2.;s+=texture(t,vU+uPx*vec2(-1.,1.)).rgb+texture(t,vU+uPx*vec2(1.,1.)).rgb+texture(t,vU+uPx*vec2(1.,-1.)).rgb+texture(t,vU+uPx*vec2(-1.,-1.)).rgb;o=vec4((s+texture(t,vU).rgb*4.)/16.*uG,1.);}';
export const FS_DOF = `
in vec2 vU;out vec4 o;uniform sampler2D t;uniform vec2 uPx;uniform float uR;
void main(){vec4 c=texture(t,vU);float r0=abs(c.a)*uR;bool near=c.a<-.04;vec3 s=min(c.rgb,vec3(30.)),n=vec3(0.);float w=near?.02:1.,nw=near?1.:0.,na=near?1.:0.;s*=w;if(near)n=min(c.rgb,vec3(30.));
 float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 for(int i=0;i<TAPS;i++){float r=sqrt((float(i)+.5)/float(TAPS))*uR,a=float(i)*2.39996323+j*6.2831853;vec4 k=texture(t,vU+vec2(cos(a),sin(a))*r*uPx);vec3 q=min(k.rgb,vec3(30.));float rk=abs(k.a)*uR;
  if(k.a<-.04){float m=smoothstep(r-1.2,r+1.2,rk);n+=q*m;nw+=m;na+=m*min(9.,uR*uR/max(rk*rk,1.));}
  else{if(k.a>c.a&&!near)rk=min(rk,r0*1.5+.5);float m=smoothstep(r-1.2,r+1.2,rk)+(near?.05:0.);s+=q*m;w+=m;}}
 float al=clamp(na/float(TAPS+1)*1.08,0.,1.);vec3 bg=s/w;o=vec4(nw>0.?mix(bg,n/nw,al):bg,max(al,smoothstep(.25,1.3,near?0.:r0)));}`;
export const FS_SOFT = 'in vec2 vU;out vec4 o;uniform sampler2D t;uniform vec2 uPx;void main(){vec2 d=uPx*.75;o=(texture(t,vU+vec2(-d.x,-d.y))+texture(t,vU+vec2(d.x,-d.y))+texture(t,vU+vec2(-d.x,d.y))+texture(t,vU+d))*.25;}';
export const FS_FINAL = `
in vec2 vU;out vec4 o;uniform sampler2D t,tD,tB;uniform vec2 uRes;uniform float uExp,uFlip,uTime,uVig,uBloom,uCold,uGrain;
vec3 tm(vec3 x){x*=.62;vec3 a=x*(2.51*x+.03),b=x*(2.43*x+.59)+.14;return clamp(a/b,0.,1.);}
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec2 u=vU;if(uFlip>.5)u.x=1.-u.x;vec4 d=texture(tD,u);vec3 c=mix(texture(t,u).rgb,d.rgb,d.a);c=max(c+texture(tB,u).rgb*uBloom,0.);
 vec2 q=(vU-.5)*vec2(min(1.,uRes.x/uRes.y*1.25),1.);c*=mix(1.,smoothstep(.98,.18,length(q)*1.18),uVig);c*=uExp;
 float l=dot(c,vec3(.2126,.7152,.0722));vec3 k=tm(c);float kl=dot(k,vec3(.2126,.7152,.0722));k=mix(k,mix(vec3(kl),k,.86)+(vec3(1.)-k)*0.,smoothstep(.5,2.4,l));
 k=pow(k,vec3(1./2.2));k=mix(k,k*k*(3.-2.*k),.16);k+=vec3(-.006,.002,.012)*(1.-smoothstep(0.,.35,kl))*(1.+uCold)*step(.0005,uExp);
 float g=h(gl_FragCoord.xy+fract(uTime)*vec2(311.7,173.3))-.5;k+=g*uGrain*(1.-.55*kl);o=vec4(k,1.);}`;
