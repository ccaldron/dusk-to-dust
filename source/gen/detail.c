// Tileable regolith detail: B = 32 m tile @ 1024 (small craters), A = 2.4 m tile @ 1024 (soil, clods, pits)
#include "common.h"
static void stampW(float*H,int N,float step,float cx,float cy,float D,float dr,float g,uint32_t seed){ // wrapped crater
  float R=D/2,ext=R*3.0f; int e=(int)ceilf(ext/step); int ci=(int)floorf(cx/step),cj=(int)floorf(cy/step); float d=D*dr,hr=D*mixf(0.042f,0.018f,g)*dr/0.18f; float ox=(seed%997)*1.7f,oy=(seed%991)*2.3f;
  for(int j=-e;j<=e+1;j++)for(int i=-e;i<=e+1;i++){ float dx=(ci+i)*step-cx,dy=(cj+j)*step-cy,r=sqrtf(dx*dx+dy*dy); if(r>ext)continue; float ir=r>1e-6f?1/r:0; float w=1+0.12f*gnoise(dx*ir*1.4f+ox,dy*ir*1.4f+oy,31); int a=((ci+i)%N+N)%N,b=((cj+j)%N+N)%N; H[(size_t)b*N+a]+=crater(r/(R*w),d,hr,g); } }
static void clodW(float*H,int N,float step,float cx,float cy,float r0,float hh,uint32_t seed){ // lumpy granule, max-blended
  int e=(int)ceilf(r0*1.5f/step)+1; int ci=(int)floorf(cx/step),cj=(int)floorf(cy/step); float ox=(seed%997)*1.7f,oy=(seed%991)*2.3f; float el=0.65f+0.35f*((seed>>8)&255)/255.0f,an=((seed>>16)&255)*0.0245f,ca=cosf(an),sa=sinf(an); float base=H[(size_t)(((cj%N)+N)%N)*N+((ci%N)+N)%N];
  for(int j=-e;j<=e;j++)for(int i=-e;i<=e;i++){ float dx=(ci+i)*step-cx,dy=(cj+j)*step-cy; float u=(dx*ca+dy*sa),v=(-dx*sa+dy*ca)/el; float r=sqrtf(u*u+v*v)/r0; float k=r*(1+0.28f*gnoise(u/r0*1.3f+ox,v/r0*1.3f+oy,51)); if(k>=1)continue; float h=hh*powf(1-k*k,0.42f)*(1+0.25f*gnoise(u/r0*2.2f+ox,v/r0*2.2f+oy,52)); int a=((ci+i)%N+N)%N,b=((cj+j)%N+N)%N; float*q=&H[(size_t)b*N+a]; float t=base*0.6f+*q*0.4f+h; if(t>*q)*q=t; } }
static void blurW(float*H,int N,float k){ float*T=malloc((size_t)N*N*4); for(int j=0;j<N;j++)for(int i=0;i<N;i++){ int a=(i+1)%N,b=(i+N-1)%N,c=(j+1)%N,d=(j+N-1)%N; T[(size_t)j*N+i]=H[(size_t)j*N+i]*(1-k)+k*0.25f*(H[(size_t)j*N+a]+H[(size_t)j*N+b]+H[(size_t)c*N+i]+H[(size_t)d*N+i]); } memcpy(H,T,(size_t)N*N*4); free(T); }
static void out(const char*fn,float*H,int N,float unit){ double m=0; for(int i=0;i<N*N;i++)m+=H[i]; m/=N*N; int16_t*o=malloc((size_t)N*N*2); float mn=9,mx=-9; double sl=0; for(int j=0;j<N;j++)for(int i=0;i<N;i++){ float v=H[j*N+i]-m; if(v<mn)mn=v;if(v>mx)mx=v; o[j*N+i]=(int16_t)lroundf(v/unit);} FILE*f=fopen(fn,"wb"); fwrite(o,2,(size_t)N*N,f); fclose(f); fprintf(stderr,"%s %.4f..%.4f\n",fn,mn,mx); (void)sl; free(o);} 
int main(){ int N=1024; Rng r={777}; float*B=malloc(N*N*4),*A=malloc(N*N*4);
  { float step=256.0f/N; // 25 cm lattice, 256 m tile: unique-looking small craters and lumps
    #pragma omp parallel for
    for(int j=0;j<N;j++)for(int i=0;i<N;i++){ float x=i*step,y=j*step; B[j*N+i]=0.030f*fbmp(x/4.0f,y/4.0f,4,0.52f,11,64); }
    double cnt=0.046*pow(0.8,-1.85)*65536; for(int k=0;k<(int)cnt;k++){ float D=0.8f*powf(1-rnd(&r)*0.968f,-1/1.85f); float g=powf(rnd(&r),0.45f); float dr=mixf(0.16f,0.04f,g)*(0.75f+0.5f*rnd(&r)); stampW(B,N,step,rnd(&r)*256,rnd(&r)*256,D,dr,g,k*7919+3); }
    out("data/tileB.i16",B,N,0.0001f); }
  { float step=2.4f/N;
    #pragma omp parallel for
    for(int j=0;j<N;j++)for(int i=0;i<N;i++){ float x=i*step/2.4f,y=j*step/2.4f; float w=fbmp(x*6,y*6,3,0.5f,21,6)*0.05f; float v=0.0034f*fbmp(x*8+w,y*8+w,4,0.52f,12,8); float rid=1-fabsf(gnoisep(x*48,y*48,13,48)); float rid2=1-fabsf(gnoisep(x*110,y*110,14,110)); v+=0.0007f*rid*rid+0.00035f*rid2*rid2; A[j*N+i]=v; }
    for(int k=0;k<820;k++){ float D=0.014f*powf(1-rnd(&r)*0.996f,-1/2.0f); float g=powf(rnd(&r),0.6f); stampW(A,N,step,rnd(&r)*2.4f,rnd(&r)*2.4f,D,mixf(0.17f,0.045f,g)*(0.8f+0.4f*rnd(&r)),g,k*6113+5); }
    // clods cluster, so the soil has rough and smooth patches
    for(int k=0;k<6500;k++){ float x=rnd(&r)*2.4f,y=rnd(&r)*2.4f; float den=0.5f+0.9f*fbmp(x/2.4f*5,y/2.4f*5,2,0.5f,15,5); if(rnd(&r)>den) continue; float R=0.0036f*powf(1-rnd(&r)*0.998f,-1/2.75f); if(R>0.026f)R=0.026f; clodW(A,N,step,x,y,R,R*(0.26f+0.42f*rnd(&r)),rnd32(&r)); }
    blurW(A,N,0.35f);
    for(int k=0;k<3000;k++){ float x=rnd(&r)*2.4f,y=rnd(&r)*2.4f; float R=0.0026f*powf(1-rnd(&r)*0.97f,-1/2.6f); clodW(A,N,step,x,y,R,R*0.55f,rnd32(&r)); }
    out("data/tileA.i16",A,N,0.00002f); }
}
