// 很快的預覽：畫出每一點的深度、法線、是哪個東西。g++ -O3 -march=native -fopenmp -shared -fPIC ras.cpp -o ras.so
#include <cmath>
#include <algorithm>
#include <vector>
extern "C" void ras(const float*P,const float*N,const int*F,const int*id,int nf,int W,int H,float*Z,float*NN,int*I){for(int i=0;i<W*H;i++){Z[i]=1e9;I[i]=-1;}
 for(int t=0;t<nf;t++){const float*a=P+3*F[3*t],*b=P+3*F[3*t+1],*c=P+3*F[3*t+2];double A=(double)(b[0]-a[0])*(c[1]-a[1])-(double)(b[1]-a[1])*(c[0]-a[0]);if(std::fabs(A)<1e-12)continue;int x0=std::max(0,(int)std::ceil(std::min({a[0],b[0],c[0]})-.5f)),x1=std::min(W-1,(int)std::floor(std::max({a[0],b[0],c[0]})-.5f)),y0=std::max(0,(int)std::ceil(std::min({a[1],b[1],c[1]})-.5f)),y1=std::min(H-1,(int)std::floor(std::max({a[1],b[1],c[1]})-.5f));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){double px=x+.5,py=y+.5,u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/A,v=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/A,w=1-u-v;if(u<0||v<0||w<0)continue;float z=u*a[2]+v*b[2]+w*c[2];int k=y*W+x;if(z<Z[k]){Z[k]=z;I[k]=id[t];for(int q=0;q<3;q++)NN[3*k+q]=u*N[3*F[3*t]+q]+v*N[3*F[3*t+1]+q]+w*N[3*F[3*t+2]+q];}}}}
