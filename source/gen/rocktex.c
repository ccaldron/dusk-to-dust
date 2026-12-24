// Tileable fractured basalt: R,G = slopes (0.5 centred), B = albedo, for cliffs, tube walls and boulders.
#include "common.h"
typedef struct{float f1,f2;int id;float dx,dy;}V;
static V voro(float x,float y,int per,uint32_t seed){ int xi=(int)floorf(x),yi=(int)floorf(y); V v={9,9,0,0,0}; for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){ int a=((xi+i)%per+per)%per,b=((yi+j)%per+per)%per; uint32_t h=hash2(a,b,seed); float px=xi+i+(h&1023)/1023.f*.9f+.05f,py=yi+j+((h>>10)&1023)/1023.f*.9f+.05f; float dx=x-px,dy=y-py,d=sqrtf(dx*dx+dy*dy); if(d<v.f1){v.f2=v.f1;v.f1=d;v.id=(int)h32(h^seed);v.dx=dx;v.dy=dy;} else if(d<v.f2)v.f2=d; } return v; }
int main(){ int N=1024; float*H=calloc(N*N,4),*A=calloc(N*N,4);
 #pragma omp parallel for
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){ float x=(float)i/N,y=(float)j/N; float h=0,a=0; float wx=.028f*fbmp(x*5,y*5,3,.5f,3,5),wy=.028f*fbmp(x*5+.5f,y*5,3,.5f,4,5);
   float am=.055f; int per=4; for(int o=0;o<5;o++){ V v=voro((x+wx)*per,(y+wy)*per*(o<2?2:1),o<2?per*1:per,40+o); 
       // note: anisotropic cells for the first two octaves read as flow layering
       float tx=((v.id&255)/255.f-.5f),ty=(((v.id>>8)&255)/255.f-.5f),b=((v.id>>16)&255)/255.f; float cr=sstep(0,.13f,v.f2-v.f1); h+=am*(b*.9f+tx*v.dx*1.6f+ty*v.dy*1.6f)*(.55f+.45f*cr)+am*.55f*(cr-1); a+=(b-.5f)*.11f+(cr-1)*.10f; am*=.46f; per*=2; }
   h+=.010f*fbmp(x*24,y*24,4,.55f,9,24); a+=.10f*fbmp(x*7,y*7,4,.55f,10,7)+.05f*gnoisep(x*180,y*180,11,180); H[j*N+i]=h; A[j*N+i]=a; }
 // vertical wrap for anisotropic octaves: blend the seam
 for(int i=0;i<N;i++) for(int j=0;j<64;j++){ float w=(64-j)/128.f; int k=N-1-j; float a=H[j*N+i],b=H[k*N+i]; H[j*N+i]=mixf(a,b,w); H[k*N+i]=mixf(b,a,w); a=A[j*N+i];b=A[k*N+i]; A[j*N+i]=mixf(a,b,w);A[k*N+i]=mixf(b,a,w);} 
 uint8_t*o=malloc(N*N*3); for(int j=0;j<N;j++)for(int i=0;i<N;i++){ float sx=(H[j*N+(i+1)%N]-H[j*N+(i+N-1)%N])*N*.5f, sy=(H[((j+1)%N)*N+i]-H[((j+N-1)%N)*N+i])*N*.5f; float k=.55f; o[(j*N+i)*3]=(uint8_t)clampf(127.5f+127.5f*sx*k/(1+fabsf(sx*k)),0,255); o[(j*N+i)*3+1]=(uint8_t)clampf(127.5f+127.5f*sy*k/(1+fabsf(sy*k)),0,255); o[(j*N+i)*3+2]=(uint8_t)clampf(255*(.5f+A[j*N+i]),0,255);} 
 FILE*f=fopen("/tmp/wall.ppm","wb"); fprintf(f,"P6 %d %d 255\n",N,N); fwrite(o,1,N*N*3,f); fclose(f); }
