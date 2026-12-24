#include "common.h"
int main(int c,char**v){ int W=2048,L=4096; float*H=malloc((size_t)W*L*4); FILE*f=fopen("data/L1.f32","rb"); fread(H,4,(size_t)W*L,f); fclose(f); float te=tanf(atof(v[1])*M_PI/180);
 float*Z=malloc((size_t)W*L*4);
 #pragma omp parallel for
 for(int i=0;i<W;i++){ int*st=malloc(sizeof(int)*L); int n=0; for(int j=L-1;j>=0;j--){ float h=H[(size_t)j*W+i]; while(n>1){ float a=(H[(size_t)st[n-1]*W+i]-h)/(st[n-1]-j),b=(H[(size_t)st[n-2]*W+i]-h)/(st[n-2]-j); if(b>=a)n--; else break;} Z[(size_t)j*W+i]=n?(H[(size_t)st[n-1]*W+i]-h)/(st[n-1]-j):0; st[n++]=j;} free(st);} 
 uint8_t*o=malloc((size_t)W*L*3); float s=te/sqrtf(1+te*te),co=1/sqrtf(1+te*te);
 for(int j=0;j<L;j++)for(int i=0;i<W;i++){ size_t q=(size_t)j*W+i; int a=i?i-1:0,b=i<W-1?i+1:i,d=j?j-1:0,e=j<L-1?j+1:j; float gx=(H[(size_t)j*W+b]-H[(size_t)j*W+a])/(b-a),gs=(H[(size_t)e*W+i]-H[(size_t)d*W+i])/(e-d); float n=1/sqrtf(1+gx*gx+gs*gs); float m0=(s-gs*co)*n; if(m0<0)m0=0; float V=sstep(Z[q]-0.0047f,Z[q]+0.0047f,te); float L0=m0/(m0+n)*V; float g=powf(L0*2.2f+0.012f,0.55f)*255; if(g>255)g=255; size_t t=((size_t)(L-1-j)*W+i)*3; o[t]=o[t+1]=o[t+2]=g; }
 f=fopen("/tmp/prev.ppm","wb"); fprintf(f,"P6 %d %d 255\n",W,L); fwrite(o,1,(size_t)W*L*3,f); fclose(f); }
