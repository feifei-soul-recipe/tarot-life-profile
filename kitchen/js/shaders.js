/* 所有著色器。單位是公尺，檯面高度 y=0。畫面的 alpha 存「失焦程度」，給景深使用。 */
const disk = (n) => Array.from({ length: n }, (_, i) => { const r = Math.sqrt((i + 0.5) / n), a = i * 2.39996323; return `vec2(${(Math.cos(a) * r).toFixed(5)},${(Math.sin(a) * r).toFixed(5)})`; }).join(',');

export const VS = `
in vec3 aP;in vec3 aN;in vec2 aU;in vec4 aC;in float aS;in vec2 aL;in vec4 iP;in vec4 iQ;
uniform mat4 uM,uVP;uniform vec3 uPc;
#ifdef LIQ
uniform vec4 uTip;uniform float uTop;
#endif
out vec3 vW,vN;out vec2 vU,vL;out vec4 vC;out float vS;
vec3 qr(vec4 q,vec3 v){vec3 t=2.*cross(q.xyz,v);return v+q.w*t+cross(q.xyz,t);}
void main(){vec3 p=aP,n=aN;
#ifdef LIQ
// 罐子歪了，裡面的蜂蜜和麻油還是平的。uTip：往哪裡歪多少、剩下幾成、罐口多高
if(uTop>0.){float h=p.y/uTop;p.y*=uTip.z;p.y=clamp(p.y+dot(p.xz,uTip.xy)*h,p.y*.12,uTip.w);}
#endif
#ifdef INST
p=qr(iQ,(p-uPc)*iP.w)+iP.xyz;n=qr(iQ,n);
#endif
vec4 w=uM*vec4(p,1.);vW=w.xyz;vN=mat3(uM)*n;vU=aU;vC=aC;vS=aS;vL=vec2(aL.x,1.-aL.y);gl_Position=uVP*w;}`;
export const VS_SHADOW = `
in vec3 aP;in vec4 iP;in vec4 iQ;uniform mat4 uM,uVP;uniform vec3 uPc;
vec3 qr(vec4 q,vec3 v){vec3 t=2.*cross(q.xyz,v);return v+q.w*t+cross(q.xyz,t);}
void main(){vec3 p=aP;
#ifdef INST
p=qr(iQ,(p-uPc)*iP.w)+iP.xyz;
#endif
gl_Position=uVP*uM*vec4(p,1.);}`;
export const FS_NONE = 'void main(){}';
export const VS_FULL = 'out vec2 vU;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vU=p*.5+.5;gl_Position=vec4(p,0.,1.);}';

/* 光：一盞燈（可搖晃、柔影）、門窗外的冷光、爐火，加上烘焙的環境反射 */
const LIT = `
uniform vec3 uEye,uLP,uLO,uLC,uLX,uTW,uSh[9],uFP,uFC;uniform float uEL,uEW,uFocus,uAp,uT,uLods,uFr;uniform mat4 uSM;uniform vec3 uSR;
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
 /* 先看正中間：碗邊這種細細的東西，只靠周圍幾點會漏看，影子裡就會冒出亮點 */
 float d0=lz(textureLod(tSD,q*.5+.5,0.).r);if(d0<ZR(q)-bs-.0008){b=d0;m=1.;}
 for(int i=0;i<NB;i++){vec2 u=q+R*DB[i]*.034*k;float d=lz(textureLod(tSD,u*.5+.5,0.).r);if(d<ZR(u)-bs-.0008){b+=d;m+=1.;}}
 if(m<.5)return 1.;b/=m;float w=clamp(.088*(z-b)/b,.0013,.040)*k,v=0.,g=uSR.y/(uSR.y-uSR.x);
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

/* 一般材質：木、陶、鐵、食材；LM=烘焙光照，LIQ=蜂蜜與麻油，GLASS=玻璃罐 */
export const FS_OBJ = LIT + `
in vec3 vW,vN;in vec2 vU,vL;in vec4 vC;in float vS;out vec4 o;
uniform sampler2D tA,tN;uniform float uMetal,uGlow,uNS,uRg,uAmb;uniform vec3 uGain;uniform vec3 uCol,uAdd;uniform vec4 uOcc[8];uniform int uOccN;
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
 vec3 alb=texture(tA,vU).rgb*pow(vC.rgb*2.,vec3(2.2))*uGain;vec3 nr=texture(tN,vU).rgb;
 vec3 p1=dFdx(vW),p2=dFdy(vW);vec2 t1=dFdx(vU),t2=dFdy(vU);vec3 c2=cross(p2,N0),c1=cross(N0,p1),T=c2*t1.x+c1*t2.x,B=c2*t1.y+c1*t2.y;float im=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));
 vec2 m=(nr.xy*2.-1.)*uNS;vec3 N=normalize(T*im*m.x+B*im*m.y+N0*sqrt(max(.05,1.-dot(m,m))));
 float ao=vC.a,sss=vS,nv=max(dot(N,V),.02),r=clamp(nr.b*uRg,.05,1.);vec3 dn=fwidth(N);r=min(1.,sqrt(r*r+min(.14,.32*dot(dn,dn))));
 vec3 L;vec3 lc=lamp(vW,L);float nl=dot(N,L),sh=nl>-.45?shadow(vW,N0,max(dot(N0,L),0.)):1.;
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
 c+=spec(vW,N,V,L,F0,r)*sh+env(vW,reflect(-V,N),r)*iblF(F0,r,nv)*so*mix(1.,.86,r);
 c+=uGlow*alb*uLC*vec3(1.,.93,.80)+uAdd*alb;
 o=vec4(c,coc(vW));
#endif
}`;

/* 湯面：油珠、泡泡、漣漪、浮沫 */
export const FS_SOUP = LIT + `
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform sampler2D tNo;uniform vec3 uC,uBroth,uSwirl;uniform float uR,uBoil,uFoam,uOil,uMix,uShade,uDeep,uShd;uniform vec2 uSpin;uniform vec4 uRip[6];
vec2 h2(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xx+a.yz)*a.zy);}
// uSpin：x 是整鍋轉了多少，y 是現在轉得多快（中間比外圈快一點，才會捲出漩渦）
void main(){vec2 p0=vW.xz-uC.xz;float rr=length(p0)/uR,tw=uSpin.x+uSpin.y*(1.-rr)*(1.-rr);vec2 cs=vec2(cos(tw),sin(tw)),p=vec2(cs.x*p0.x+cs.y*p0.y,cs.x*p0.y-cs.y*p0.x);vec3 V=normalize(uEye-vW);vec2 n=vec2(0.),nr=vec2(0.);
 vec3 n1=texture(tNo,p*3.1+uT*vec2(.011,.017)).rgb-.5,n2=texture(tNo,p*7.3-uT*vec2(.021,.013)).rgb-.5;n+=(n1.xy*.055+n2.xy*.035)*(1.+uBoil*4.5);
 for(int i=0;i<6;i++){vec2 d=p0-uRip[i].xy;float l=length(d)+1e-4,t=uRip[i].z,w=exp(-pow((l-t*.10)/.012,2.))*exp(-t*2.4)*uRip[i].w;nr+=d/l*sin((l-t*.10)*420.)*w*.42;}
 // 油珠：小小的圓，聚在一起又散開
 float oil=0.;vec2 on=vec2(0.);for(int k=0;k<2;k++){float s=k==0?34.:62.;vec2 q=(p+n1.xy*.010+float(k)*.7)*s+vec2(uT*.02,uT*.013);vec2 c=floor(q);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=c+vec2(x,y),h=h2(g+float(k)*17.);vec2 d=q-(g+.5+(h-.5)*.62);float R=(.12+.34*h.x*h.y)*step(h.y,uOil),l=length(d);float e=1.-smoothstep(R-.05,R,l);oil=max(oil,e*.9);on+=d/(l+1e-3)*exp(-pow((l-R)/.05,2.))*step(.02,R)*.34;}}
 // 滾：泡泡鼓起、破掉
 float bub=0.,rim=0.;vec2 bn=vec2(0.);for(int k=0;k<2;k++){float s=k==0?26.:52.;vec2 q=p*s+float(k)*3.3;vec2 c=floor(q);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=c+vec2(x,y),h=h2(g+floor(uT*(.9+uBoil)+h2(g).x*7.)*1.7);float f=fract(uT*(.9+uBoil)+h2(g).x*7.);vec2 d=q-(g+.5+(h-.5)*.7);float on2=step(h.x,uBoil*.95+.03),R=(.14+.34*h.y)*sqrt(f)*on2,l=length(d);if(l<R){bn+=d/R*.95;bub=max(bub,.6);}rim=max(rim,exp(-pow((l-R)/.045,2.))*on2*step(.03,R));}}
 float fo=smoothstep(.42,.66,texture(tNo,p*5.2+uT*.006).b+texture(tNo,p*14.).b*.25-.12+uFoam*.55-(1.-smoothstep(.70,1.,rr))*.34*(1.-uFoam));fo=clamp(max(fo*step(.001,uFoam+.0001),smoothstep(.965,1.,rr)*.35),0.,1.);
 vec3 fc=texture(tNo,p*31.).rgb;n+=on*.5*(1.-fo)+bn*(1.-fo*.5)+(fc.xy-.5)*fo*.9;n=vec2(cs.x*n.x-cs.y*n.y,cs.y*n.x+cs.x*n.y)+nr;
 vec3 Ng=normalize(vN);vec3 N=normalize(Ng+vec3(n.x,0.,n.y));vec3 L;vec3 lc=lamp(vW,L);float nl=max(dot(N,L),0.),sh=mix(1.,shadow(vW,Ng,max(dot(Ng,L),0.)),uShd),nv=max(dot(N,V),.02);
 float ar=textureLod(tNo,vec2(atan(p.y,p.x)/6.2831853+rr*.30,rr*1.15),1.2).r-.5;float sw=smoothstep(-.10,.16,mix(texture(tNo,p*2.6+n1.xy*.35+vec2(uT*.012,0.)).r-.5,ar,smoothstep(.05,.75,abs(uSpin.y)))+uMix*.36-.18);vec3 alb=mix(uBroth,uSwirl,sw*step(.001,uMix));
 float dp=smoothstep(1.,.45,rr);alb*=mix(vec3(1.06),alb/(max(alb.r,max(alb.g,alb.b))+.02),uDeep*(.45+.75*dp)*(1.-oil*.4));alb*=.92+.22*(n2.z+n1.z);alb=mix(alb,alb*vec3(1.22,1.06,.66)+vec3(.05,.030,.0),oil*.75);alb*=1.-.30*clamp(length(on),0.,1.);alb=mix(alb,mix(vec3(.86,.80,.68),alb,.28)*(.72+.5*fc.r),fo*.92);alb+=rim*.05;
 float wall=mix(1.,.62,smoothstep(.55,1.,rr))*uShade;vec3 c=alb*(lc*nl*mix(sh,1.,.12)+irr(N)*wall);
 c+=spec(vW,N,V,L,vec3(.022),mix(.07,.6,fo))*sh*.9+env(vW,reflect(-V,N),mix(.05,.7,fo))*iblF(vec3(.022),mix(.08,.7,fo),nv)*mix(1.,.6,smoothstep(.8,1.,rr))*uShade;
 o=vec4(c,coc(vW));}`;

export const VS_SOUP = `
in vec3 aP;uniform mat4 uVP;uniform vec3 uC;uniform float uR,uT,uBoil,uDome;uniform sampler2D tNo;out vec3 vW,vN;out vec2 vU;
void main(){vec2 d=aP.xz;float r=dot(d,d),n=textureLod(tNo,d*.35+uT*vec2(.05,.03),0.).r-.5,n2=textureLod(tNo,d*.9-uT*vec2(.11,.17),0.).g-.5;
 float k=(1.-r*r)*uBoil,e=.02;vec2 g=vec2(textureLod(tNo,(d+vec2(e,0.))*.35+uT*vec2(.05,.03),0.).r-.5-n,textureLod(tNo,(d+vec2(0.,e))*.35+uT*vec2(.05,.03),0.).r-.5-n)*.012*k/e-2.*d*uDome;
 vW=uC+vec3(d.x*uR,uDome*(1.-r)+(n*.012+n2*.007)*k,d.y*uR);vN=normalize(vec3(-g.x/uR,1.,-g.y/uR));vU=d;gl_Position=uVP*vec4(vW,1.);}`;

/* 湯滾出來：泡沫沿著鍋口翻過去，一道一道往下流 */
export const VS_FOAM = `
in vec3 aP;uniform mat4 uVP;uniform vec3 uC;uniform float uT,uOver,uPuff;uniform sampler2D tNo;out vec3 vW,vN;out vec2 vU;
vec2 path(float s){vec2 a=vec2(.104,.0985),b=vec2(.1205,.1110),c=vec2(.1292,.1068),d=vec2(.1284,.036),e=vec2(.1205,.0105);
 return s<.0207?mix(a,b,s/.0207):s<.0306?mix(b,c,(s-.0207)/.0099):s<.1021?mix(c,d,(s-.0306)/.0715):mix(d,e,min(1.,(s-.1021)/.0262));}
out float vH;
float h1(float n){return fract(sin(n*91.17+3.1)*43758.5453);}
/* 一道道往下流的湯：每一道的位置、寬度、長度、開始的時間都不同，尖端是圓的 */
float front(float u,float s){float S=.0245+.0075*uOver+(textureLod(tNo,vec2(u*5.,.3),3.).b-.5)*.016*uOver;S*=smoothstep(0.,.18,uOver);
 for(int i=0;i<13;i++){float k=float(i),a=(k+.5+(h1(k)-.5)*.8)/13.+sin(s*70.+k*2.)*.0024,d=abs(fract(u-a+.5)-.5)*.81,w=mix(.0065,.0185,h1(k+20.)),p=smoothstep(h1(k+40.)*.62,h1(k+40.)*.62+.36,uOver),q=1.-d*d/(w*w);if(q>0.)S=max(S,.022+p*(.018+.082*h1(k+60.))*sqrt(q));}return S;}
vec3 pos(float u,float v,out float th){float an=u*6.2831853,s=v*.128;vec2 q=path(s),q2=path(s+.0006),t=normalize(q2-q+vec2(1e-6)),n=vec2(-t.y,t.x);vec2 c=vec2(cos(an),sin(an));
 float S=front(u,s);vec3 b=textureLod(tNo,vec2(u*7.,s*8.-uT*.10),4.2).rgb-.5,k=textureLod(tNo,vec2(u*17.,s*21.-uT*.16),4.).rgb-.5;float e=clamp((S-s)/.0095,0.,1.),lip=1.-smoothstep(.026,.050,s);
 float h=(mix(.0030,.0056,lip)+(.0030+.0065*lip)*b.r+.0030*k.g*lip+.0022*exp(-pow((S-s-.007)/.005,2.))*(1.-lip))*sqrt(e*(2.-e))*uPuff-.0013*(1.-e);
 th=h;q+=n*(S>s?h:-.0065);return uC+vec3(c.x*q.x,q.y,c.y*q.x);}
void main(){float x;vW=pos(aP.x,aP.y,vH);vec3 a=pos(aP.x+.0025,aP.y,x)-vW,b=pos(aP.x,aP.y+.012,x)-vW;vN=normalize(cross(b,a));vU=aP.xy;gl_Position=uVP*vec4(vW,1.);}`;
export const FS_FOAM = LIT + `
in vec3 vW,vN;in vec2 vU;in float vH;out vec4 o;uniform sampler2D tNo;uniform vec3 uBroth;uniform float uAmt;
vec2 h2(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xx+a.yz)*a.zy);}
vec3 cell(vec2 p){vec2 c=floor(p),bd=vec2(0.);float best=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=c+vec2(x,y),d=g+.5+(h2(g)-.5)*.85-p;float l=dot(d,d);if(l<best){best=l;bd=d;}}return vec3(-bd*1.7,smoothstep(.62,.25,sqrt(best)));}
void main(){if(uAmt<.01)discard;vec3 V=normalize(uEye-vW),N0=normalize(vN);if(dot(N0,V)<0.)N0=-N0;float an=vU.x*6.2831853;vec3 Tg=vec3(-sin(an),0.,cos(an)),Up=normalize(cross(Tg,N0));if(Up.y<0.)Up=-Up;
 vec2 u=vec2(vU.x*300.,vU.y*49.-uT*.8);vec3 k=cell(u),k2=cell(u*2.1+7.);float big=step(.55,h2(floor(u*.5)).x);vec3 N=normalize(N0+(Tg*(k.x*.55+k2.x*.45)+Up*(k.y*.55+k2.y*.45))*(.16+.42*smoothstep(.0022,.0062,vH)));
 vec3 L;vec3 lc=lamp(vW,L);float nl=dot(N,L),sh=shadow(vW,N0,max(dot(N0,L),0.));
 float wh=smoothstep(.0022,.0062,vH);vec3 alb=mix(uBroth*1.12,mix(vec3(.92,.88,.79),uBroth,.16),.25+.75*wh)*(.80+.13*k.z+.13*k2.z);vec3 df=max(vec3(0.),(nl+vec3(.5,.42,.32))/(1.+vec3(.5,.42,.32)));
 vec3 c=alb*(lc*df*(.25+.75*sh)+irr(N)*1.1)+spec(vW,N,V,L,vec3(.035),.24)*sh+env(vW,reflect(-V,N),.25)*iblF(vec3(.035),.25,max(dot(N,V),.03))*.8;o=vec4(c,coc(vW));}`;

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
in vec3 vW,vN;in vec2 vU;out vec4 o;uniform sampler2D tCity,tNo;uniform float uRain,uFlash,uWet;uniform vec3 uBack;
vec3 h3(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xxy+a.yzz)*a.zyx);}
vec3 drops(vec2 u){vec2 acc=vec2(0.);float m=0.;
 for(int k=0;k<2;k++){float s=k==0?34.:58.;vec2 q=u*s+float(k)*5.7;vec2 c=floor(q);vec3 h=h3(c);float life=fract(h.z+uT*.035*(.5+h.x)),R=(.10+.26*h.x)*smoothstep(0.,.12,life)*(1.-smoothstep(.82,1.,life))*step(h.y,.62)*uWet;vec2 d=fract(q)-.5-(h.xy-.5)*.45;d.y*=.86;float l=length(d);if(l<R){acc+=d/R*.9;m=1.;}}
 for(int k=0;k<2;k++){float s=k==0?11.:17.;vec2 q=u*vec2(s,s*.24);q.x+=float(k)*3.1;float cx=floor(q.x);float hh=h3(vec2(cx,float(k)+7.)).x;q.y+=uT*(.10+.16*hh)*uRain+hh*9.;vec2 c=vec2(cx,floor(q.y));vec3 h=h3(c);vec2 f=fract(q);float t=f.y;float wob=sin(q.y*9.+h.x*6.)*.08;float x=f.x-.5-(h.y-.5)*.5-wob;vec2 d=vec2(x,(t-.24)*3.4);float R=.15*(.6+.5*h.z)*step(h.x,.55)*uWet,l=length(d*vec2(1.,.72));if(l<R){acc+=d/R;m=1.;}float tr=smoothstep(.055,.02,abs(x))*smoothstep(.24,.30,t)*smoothstep(1.,.45,t)*step(.01,R);acc.x+=x/.055*tr*.55;m=max(m,tr*.55);}
 return vec3(acc,m);}
void main(){vec2 u=vU;vec3 d=drops(u);vec2 cu=vec2((u.x+1.235)/.60,1.-(u.y-.24)/.84);vec2 off=vec2(d.x,-d.y)*.20*step(.01,d.z);
 vec3 soft=texture(tCity,cu*.92+.04).rgb*.55+texture(tCity,cu*.92+.04+vec2(.012,.02)).rgb*.45,ref=texture(tCity,cu+off).rgb;vec3 c=mix(soft*.62+vec3(.010,.016,.024),ref*1.5,d.z);
 c*=uBack*(1.+uFlash*2.);vec3 V=normalize(uEye-vW),N=normalize(vec3(d.xy*.5*d.z,1.));vec3 L;vec3 lc=lamp(vW,L);c+=env(vW,reflect(-V,N),.10)*.05+lc*pow(max(dot(reflect(-V,N),L),0.),60.)*.4;o=vec4(c,coc(vW));}`;

/* 蒸氣、塵埃、爐火、倒下的細流 */
export const VS_BILL = `
uniform mat4 uVP;uniform vec3 uEye,uC,uRight;uniform vec2 uSz;out vec2 vU;out vec3 vW;void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);vU=q;vW=uC+uRight*(q.x-.5)*uSz.x+vec3(0.,1.,0.)*q.y*uSz.y;gl_Position=uVP*vec4(vW,1.);}`;
export const FS_STEAM = LIT + `
in vec2 vU;in vec3 vW;out vec4 o;uniform sampler2D tNo;uniform float uA,uSeed,uSpeed;
void main(){vec2 u=vU;float t=uT*uSpeed+uSeed;float bend=(textureLod(tNo,vec2(uSeed*.37,u.y*.20-t*.045),2.).r-.5)*u.y*.9;float x=(u.x-.5-bend)*2.;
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
uniform mat4 uVP;uniform vec3 uEye,uA0,uA1;uniform float uT,uW,uCut0,uCut1;out vec2 vU;out vec3 vW,vN;void main(){float k=float(gl_VertexID>>1)/40.;float s=float(gl_VertexID&1)*2.-1.;float t=mix(uCut0,uCut1,k);vec3 p=vec3(mix(uA0.x,uA1.x,1.-pow(1.-t,2.6)),mix(uA0.y,uA1.y,t*t*.75+t*.25),mix(uA0.z,uA1.z,1.-pow(1.-t,2.6)));p.xz+=vec2(sin(t*9.-uT*5.),cos(t*7.-uT*4.))*.0011*t;float w=uW*mix(1.25,.62,smoothstep(0.,.45,t))*(1.+.10*sin(t*26.-uT*17.))*(1.+1.4*smoothstep(.965,1.,t));vec3 V=normalize(uEye-p),T=normalize(vec3(.0001,-1.,0.)),S=normalize(cross(T,V));vN=S;vU=vec2(s,t);vW=p+S*s*w;gl_Position=uVP*vec4(vW,1.);}`;
export const FS_STREAM = LIT + `
in vec2 vU;in vec3 vW,vN;out vec4 o;uniform vec3 uCol;uniform float uSolid;void main(){vec3 V=normalize(uEye-vW);float x=vU.x;vec3 N=normalize(vN*x+V*sqrt(max(.02,1.-x*x)));vec3 L;vec3 lc=lamp(vW,L);float nv=max(dot(N,V),.05);vec3 tr=pow(uCol,vec3(mix(1.6,.55,nv)));
 vec3 c=mix(env(vW,refract(-V,N,.75),.5)*tr*1.4+tr*lc*.42,uCol*(lc*max(dot(N,L)*.7+.3,0.)+irr(N)),uSolid);c+=spec(vW,N,V,L,vec3(.04),.08)+env(vW,reflect(-V,N),.08)*iblF(vec3(.04),.1,nv);o=vec4(c,coc(vW));}`;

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
void main(){vec2 u=vU;if(uFlip>.5)u.x=1.-u.x;vec4 d=texture(tD,u);vec3 c=mix(texture(t,u).rgb,d.rgb,d.a);c+=texture(tB,u).rgb*uBloom;
 vec2 q=(vU-.5)*vec2(min(1.,uRes.x/uRes.y*1.25),1.);c*=mix(1.,smoothstep(.98,.18,length(q)*1.18),uVig);c*=uExp;
 float l=dot(c,vec3(.2126,.7152,.0722));vec3 k=tm(c);float kl=dot(k,vec3(.2126,.7152,.0722));k=mix(k,mix(vec3(kl),k,.86)+(vec3(1.)-k)*0.,smoothstep(.5,2.4,l));
 k=pow(k,vec3(1./2.2));k=mix(k,k*k*(3.-2.*k),.16);k+=vec3(-.006,.002,.012)*(1.-smoothstep(0.,.35,kl))*(1.+uCold)*step(.0005,uExp);
 float g=h(gl_FragCoord.xy+fract(uTime)*vec2(311.7,173.3))-.5;k+=g*uGrain*(1.-.55*kl);o=vec4(k,1.);}`;
