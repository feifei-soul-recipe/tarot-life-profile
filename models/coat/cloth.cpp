// 布料模擬：小步的 XPBD。三角形照紙樣記得自己原本的形狀（直紗、橫紗、斜紗各有軟硬），摺邊有彎曲的硬度，
// 會撞到身體（距離場）、會撞到自己。g++ -O3 -march=native -fopenmp -shared -fPIC cloth.cpp -o cloth.so
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstring>
#include <cstdint>
#include <omp.h>
typedef float R;
struct V{R x,y,z;V(R a=0,R b=0,R c=0):x(a),y(b),z(c){}V operator+(V o)const{return V(x+o.x,y+o.y,z+o.z);}V operator-(V o)const{return V(x-o.x,y-o.y,z-o.z);}V operator*(R k)const{return V(x*k,y*k,z*k);}void operator+=(V o){x+=o.x;y+=o.y;z+=o.z;}};
static inline R dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline R len(V a){return std::sqrt(dot(a,a));}
static inline R cl(R x,R a,R b){return x<a?a:x>b?b:x;}
// 點到三角形最近的地方
static V ptri(V p,V a,V b,V c){V ab=b-a,ac=c-a,ap=p-a;R d1=dot(ab,ap),d2=dot(ac,ap);if(d1<=0&&d2<=0)return a;V bp=p-b;R d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return b;R vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return a+ab*(d1/(d1-d3));V cp=p-c;R d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return c;R vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return a+ac*(d2/(d2-d6));R va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0)return b+(c-b)*((d4-d3)/((d4-d3)+(d5-d6)));R q=1/(va+vb+vc);return a+ab*(vb*q)+ac*(vc*q);}
extern "C" {
// 身體的距離場：外面是正的。band 以外的都當成 ±band。用繞數判斷裡外，互相穿過去的地方也對
void sdf(const float*vp,int nv,const int*f,int nf,const float*o,const int*d,float h,float band,float*out){
 const V*P=(const V*)vp;int nx=d[0],ny=d[1],nz=d[2];size_t N=(size_t)nx*ny*nz;for(size_t i=0;i<N;i++)out[i]=band*band;std::vector<int8_t> win(N,0);std::vector<std::vector<std::pair<float,int>>> col((size_t)nx*ny);
 for(int t=0;t<nf;t++){V a=P[f[3*t]],b=P[f[3*t+1]],c=P[f[3*t+2]];V lo(std::min({a.x,b.x,c.x}),std::min({a.y,b.y,c.y}),std::min({a.z,b.z,c.z})),hi(std::max({a.x,b.x,c.x}),std::max({a.y,b.y,c.y}),std::max({a.z,b.z,c.z}));
  int x0=std::max(0,(int)std::ceil((lo.x-band-o[0])/h)),x1=std::min(nx-1,(int)std::floor((hi.x+band-o[0])/h)),y0=std::max(0,(int)std::ceil((lo.y-band-o[1])/h)),y1=std::min(ny-1,(int)std::floor((hi.y+band-o[1])/h)),z0=std::max(0,(int)std::ceil((lo.z-band-o[2])/h)),z1=std::min(nz-1,(int)std::floor((hi.z+band-o[2])/h));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){V p(o[0]+x*h,o[1]+y*h,o[2]+z*h),q=p-ptri(p,a,b,c);float e=dot(q,q);float&u=out[((size_t)y*nx+x)*nz+z];if(e<u)u=e;}
  // 沿著 z 穿過這個三角形的格線
  double ar=(double)(b.x-a.x)*(c.y-a.y)-(double)(b.y-a.y)*(c.x-a.x);if(std::fabs(ar)<1e-14)continue;int s=ar>0?1:-1;
  for(int y=std::max(0,(int)std::ceil((lo.y-o[1])/h));y<=std::min(ny-1,(int)std::floor((hi.y-o[1])/h));y++)for(int x=std::max(0,(int)std::ceil((lo.x-o[0])/h));x<=std::min(nx-1,(int)std::floor((hi.x-o[0])/h));x++){double px=o[0]+x*h+1.7e-6,py=o[1]+y*h+2.3e-6;double u=((b.x-px)*(c.y-py)-(b.y-py)*(c.x-px))/ar,v=((c.x-px)*(a.y-py)-(c.y-py)*(a.x-px))/ar,w=1-u-v;if(u<0||v<0||w<0)continue;col[(size_t)y*nx+x].push_back({(float)(u*a.z+v*b.z+w*c.z),s});}}
 for(size_t k=0;k<col.size();k++){auto&c=col[k];if(c.empty())continue;std::sort(c.begin(),c.end());int w=0;size_t j=0;for(int z=0;z<nz;z++){float pz=o[2]+z*h;while(j<c.size()&&c[j].first<pz){w+=c[j].second;j++;}win[k*nz+z]=w!=0;}}
 for(size_t i=0;i<N;i++){float e=std::sqrt(out[i]);out[i]=win[i]?-e:e;}
}
struct Par{float g,damp,mu,thick,rself,muself,vmax,plast;int selfon,threads;};
static inline float tri(const float*s,const int*d,const float*o,float ih,V p){float x=cl((p.x-o[0])*ih,0,d[0]-1.001f),y=cl((p.y-o[1])*ih,0,d[1]-1.001f),z=cl((p.z-o[2])*ih,0,d[2]-1.001f);int i=(int)x,j=(int)y,k=(int)z;x-=i;y-=j;z-=k;size_t a=((size_t)j*d[0]+i)*d[2]+k,b=a+d[2],c=a+(size_t)d[0]*d[2],e=c+d[2];float p0=s[a]*(1-z)+s[a+1]*z,p1=s[b]*(1-z)+s[b+1]*z,p2=s[c]*(1-z)+s[c+1]*z,p3=s[e]*(1-z)+s[e+1]*z;return (p0*(1-x)+p1*x)*(1-y)+(p2*(1-x)+p3*x)*y;}
// 上色：同一色的限制互不相鄰，可以一起算
static void colour(int n,int m,int k,const int*id,std::vector<int>&ord,std::vector<int>&off){std::vector<uint64_t> used(n,0);std::vector<int> c(m);int mx=0;for(int i=0;i<m;i++){uint64_t u=0;for(int j=0;j<k;j++)u|=used[id[i*k+j]];int q=0;while(q<63&&(u>>q&1))q++;c[i]=q;mx=std::max(mx,q);for(int j=0;j<k;j++)used[id[i*k+j]]|=1ull<<q;}off.assign(mx+2,0);for(int i=0;i<m;i++)off[c[i]+1]++;for(int i=0;i<=mx;i++)off[i+1]+=off[i];ord.resize(m);std::vector<int> at(off);for(int i=0;i<m;i++)ord[at[c[i]]++]=i;}
// x：位置；v：速度；w：質量的倒數；T：三角形，D：紙樣上的反矩陣（4），A：面積，K：直紗、橫紗、斜紗的硬度；B：摺邊（對角兩點、共用的兩點），th：原本的角度，kb：彎曲硬度
// L：拉住兩點（扣子、腰帶）：長度、硬度、kind（0 兩點之間剛好這麼遠，1 不能更遠，2 不能更近）；S：一串距離場，s0 到 s1 是這次從第幾張走到第幾張
int run(int n,float*xp,float*vp,const float*w,int nt,const int*T,const float*D,const float*A,const float*K,int nb,const int*B,float*th,const float*kb,int nl,const int*Lk,const float*Ll,const float*Lkk,const int*Lt,const float*pinw,const float*pinp,int ns,const float*S,const int*d,const float*o,float hs,float s0,float s1,int steps,float h,const Par*pa){
 V*x=(V*)xp,*v=(V*)vp;const V*pp=(const V*)pinp;std::vector<V> p(n),dx(n);std::vector<float> cnt(n);omp_set_num_threads(pa->threads);std::vector<int> to,tf,bo,bf;colour(n,nt,3,T,to,tf);colour(n,nb,4,B,bo,bf);size_t vol=(size_t)d[0]*d[1]*d[2];float ih=1/hs,h2=h*h;
 // 走兩步以內就到的鄰居，不算撞到自己
 std::vector<std::vector<int>> nb1(n);for(int t=0;t<nt;t++)for(int j=0;j<3;j++){int a=T[3*t+j],b=T[3*t+(j+1)%3];nb1[a].push_back(b);nb1[b].push_back(a);}std::vector<std::vector<int>> near(n);
#pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<n;i++){std::vector<int> s(nb1[i]);for(int a:nb1[i])for(int b:nb1[a])s.push_back(b);std::sort(s.begin(),s.end());s.erase(std::unique(s.begin(),s.end()),s.end());near[i].swap(s);}
 float rs=pa->rself,ci=1/rs;const int HN=1<<17;std::vector<int> head(HN+1),item(n);std::vector<int> key(n);std::vector<std::vector<int>> cand(n);int bad=0;
 for(int st=0;st<steps;st++){
  float s=s0+(s1-s0)*(st+1.f)/steps;int si=(int)std::min((float)(ns-2>0?ns-2:0),std::floor(s));float sf=ns>1?cl(s-si,0,1):0;const float*Sa=S+vol*si,*Sb=ns>1?Sa+vol:Sa;
#pragma omp parallel for schedule(static)
  for(int i=0;i<n;i++){if(w[i]==0){p[i]=x[i];continue;}v[i].y-=pa->g*h;v[i]=v[i]*(1-pa->damp*h);float q=len(v[i]);if(q>pa->vmax)v[i]=v[i]*(pa->vmax/q);p[i]=x[i]+v[i]*h;}
  for(size_t c=0;c+1<tf.size();c++){
#pragma omp parallel for schedule(static)
   for(int q=tf[c];q<tf[c+1];q++){int t=to[q],a=T[3*t],b=T[3*t+1],e=T[3*t+2];const float*m=D+4*t;float wa=w[a],wb=w[b],we=w[e];
    for(int k=0;k<2;k++){V d1=p[b]-p[a],d2=p[e]-p[a];V fu=d1*m[k]+d2*m[2+k];float l=len(fu);if(l<1e-9f)continue;V u=fu*(1/l);float g1=m[k],g2=m[2+k],g0=-(g1+g2),den=wa*g0*g0+wb*g1*g1+we*g2*g2+1/(K[3*t+k]*A[t]*h2),la=-(l-1)/den;p[a]+=u*(la*wa*g0);p[b]+=u*(la*wb*g1);p[e]+=u*(la*we*g2);}
    V d1=p[b]-p[a],d2=p[e]-p[a];V fu=d1*m[0]+d2*m[2],fv=d1*m[1]+d2*m[3];float C=dot(fu,fv);V g1=fv*m[0]+fu*m[1],g2=fv*m[2]+fu*m[3],g0=(g1+g2)*-1.f;float den=wa*dot(g0,g0)+wb*dot(g1,g1)+we*dot(g2,g2)+1/(K[3*t+2]*A[t]*h2),la=-C/den;p[a]+=g0*(la*wa);p[b]+=g1*(la*wb);p[e]+=g2*(la*we);}}
  for(size_t c=0;c+1<bf.size();c++){
#pragma omp parallel for schedule(static)
   for(int q=bf[c];q<bf[c+1];q++){int t=bo[q];const int*i=B+4*t;V a=p[i[0]],b=p[i[1]],c3=p[i[2]],c4=p[i[3]],e=c4-c3,n1=cross(a-c3,a-c4),n2=cross(b-c4,b-c3);float el=len(e),l1=dot(n1,n1),l2=dot(n2,n2);if(el<1e-7f||l1<1e-14f||l2<1e-14f)continue;V N1=n1*(1/std::sqrt(l1)),N2=n2*(1/std::sqrt(l2)),eh=e*(1/el);
    float an=std::atan2(dot(cross(N1,N2),eh),dot(N1,N2)),C=an-th[t];if(C>3.14159f)C-=6.28318f;if(C<-3.14159f)C+=6.28318f;V u1=n1*(-el/l1),u2=n2*(-el/l2),u3=n1*(-dot(a-c4,eh)/l1)+n2*(-dot(b-c4,eh)/l2),u4=n1*(dot(a-c3,eh)/l1)+n2*(dot(b-c3,eh)/l2);
    float den=w[i[0]]*dot(u1,u1)+w[i[1]]*dot(u2,u2)+w[i[2]]*dot(u3,u3)+w[i[3]]*dot(u4,u4)+1/(kb[t]*h2),la=cl(-C/den,-1e9f,1e9f);
    p[i[0]]+=u1*(la*w[i[0]]);p[i[1]]+=u2*(la*w[i[1]]);p[i[2]]+=u3*(la*w[i[2]]);p[i[3]]+=u4*(la*w[i[3]]);
    if(pa->plast>0&&std::fabs(C)>.45f)th[t]+=C*pa->plast*h;}}
  for(int l=0;l<nl;l++){int a=Lk[2*l],b=Lk[2*l+1];V q=p[b]-p[a];float z=len(q),C=z-Ll[l];if(z<1e-9f||(Lt[l]==1&&C<0)||(Lt[l]==2&&C>0))continue;float la=-C/(w[a]+w[b]+1/(Lkk[l]*h2)+1e-20f);q=q*(1/z);p[a]+=q*(-la*w[a]);p[b]+=q*(la*w[b]);}
  // 撞到自己
  if(pa->selfon){
   if(st%8==0){ // 每八步重新找一次可能會撞的
    float R2=rs*1.6f,cg=1/R2;std::fill(head.begin(),head.end(),0);auto H=[&](int a,int b,int c){return (int)(((uint32_t)a*73856093u^(uint32_t)b*19349663u^(uint32_t)c*83492791u)&(HN-1));};
    for(int i=0;i<n;i++){key[i]=H((int)std::floor(p[i].x*cg),(int)std::floor(p[i].y*cg),(int)std::floor(p[i].z*cg));head[key[i]+1]++;}for(int i=0;i<HN;i++)head[i+1]+=head[i];std::vector<int> at(head.begin(),head.end()-1);for(int i=0;i<n;i++)item[at[key[i]]++]=i;
#pragma omp parallel for schedule(dynamic,512)
    for(int i=0;i<n;i++){auto&c=cand[i];c.clear();int a=(int)std::floor(p[i].x*cg),b=(int)std::floor(p[i].y*cg),e=(int)std::floor(p[i].z*cg);int seen[27],m=0;for(int X=-1;X<2;X++)for(int Y=-1;Y<2;Y++)for(int Z=-1;Z<2;Z++){int k=H(a+X,b+Y,e+Z);bool dup=false;for(int q=0;q<m;q++)if(seen[q]==k)dup=true;if(dup)continue;seen[m++]=k;for(int q=head[k];q<head[k+1];q++){int j=item[q];if(j==i)continue;V r=p[i]-p[j];if(dot(r,r)>R2*R2||std::binary_search(near[i].begin(),near[i].end(),j))continue;c.push_back(j);}}}
   }
#pragma omp parallel for schedule(dynamic,512)
   for(int i=0;i<n;i++){V s(0,0,0);int m=0;for(int j:cand[i]){V r=p[i]-p[j];float l2=dot(r,r);if(l2>=rs*rs||l2<1e-14f)continue;float l=std::sqrt(l2),wi=w[i]/(w[i]+w[j]+1e-20f);r=r*(1/l);s+=r*((rs-l)*wi);V dm=(p[i]-x[i])-(p[j]-x[j]);dm=dm-r*dot(dm,r);s+=dm*(-pa->muself*wi);m++;}dx[i]=s;cnt[i]=(float)m;}
#pragma omp parallel for schedule(static)
   for(int i=0;i<n;i++)if(cnt[i]>0)p[i]+=dx[i]*(1.f/std::max(1.f,cnt[i]*.6f));}
  // 撞到身體；pinw：釘住（領口）
#pragma omp parallel for schedule(static) reduction(+:bad)
  for(int i=0;i<n;i++){if(w[i]==0)continue;if(pinw[i]>0)p[i]+=(pp[i]-p[i])*std::min(1.f,pinw[i]*h);
   auto F=[&](V q){return tri(Sa,d,o,ih,q)*(1-sf)+tri(Sb,d,o,ih,q)*sf;};float f=F(p[i]);if(f<pa->thick){float e=hs*.5f;V g(F(V(p[i].x+e,p[i].y,p[i].z))-F(V(p[i].x-e,p[i].y,p[i].z)),F(V(p[i].x,p[i].y+e,p[i].z))-F(V(p[i].x,p[i].y-e,p[i].z)),F(V(p[i].x,p[i].y,p[i].z+e))-F(V(p[i].x,p[i].y,p[i].z-e)));float gl=len(g);if(gl>1e-7f){g=g*(1/gl);float c=std::min(pa->thick-f,.004f);p[i]+=g*c;V t=p[i]-x[i];t=t-g*dot(t,g);float tl=len(t),m=pa->mu*c;if(tl>1e-9f)p[i]+=t*(-std::min(1.f,m/tl));}}
   if(!(p[i].x==p[i].x)){bad++;p[i]=x[i];}v[i]=(p[i]-x[i])*(1/h);x[i]=p[i];}
 }return bad;}
}
