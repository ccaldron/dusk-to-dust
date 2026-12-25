// The second fine map: three miles of ground west of the knoll, for the low flight out to the stray supply lander.
// Same landforms, same regional craters, same first kilometre of ground as the race. Everything past that is new.
#define main moon_main
#include "moon.c"
#undef main
#define PADX (-40.0f)
#define PADS 7060.0f
static float taper(float x){ return 1-sstep(265,385,fabsf(x)); }
static float cone(float x,float s,float cx,float cs,float R,float h,uint32_t sd){ // a Marius Hill: steep-sided little volcano with a dimple on top
  float dx=x-cx,ds=s-cs,d=sqrtf(dx*dx+ds*ds)/R; if(d>1.45f) return 0; d*=1+0.16f*gnoise(dx/R*1.9f+7,ds/R*1.9f,sd)+0.07f*gnoise(dx/R*5,ds/R*5,sd+1); if(d>=1) return 0; float u=1-d; float v=h*powf(u*u*(3-2*u),0.80f); v-=h*0.16f*expf(-d*d*60); return v*(1+0.045f*gnoise(dx/46,ds/46,sd+2)+0.020f*gnoise(dx/19,ds/19,sd+3)+0.008f*gnoise(dx/8,ds/8,sd+4)); }
static float rille2(float x){ return 5560+58*sinf(x/118+0.6f)+24*sinf(x/47); }
static float extra(float x,float s){
  float k=fmaxf(taper(x),.0011f),h=0; if(fabsf(x)>482) return 0;
  { float c=3925+38*sinf(x/150+0.8f)+14*gnoise(x/80,1.3f,301),d=s-c,w=d<0?105:62; h+=23*expf(-(d*d)/(w*w))*(1+0.22f*gnoise(x/70,s/70,302)); }
  h+=cone(x,s,-172,4470,172,56,310)+cone(x,s,205,4640,182,70,320)+cone(x,s,-150,4935,150,50,330)+cone(x,s,255,5075,125,38,340)+cone(x,s,-38,5240,116,33,350);
  { float u=fabsf(s-rille2(x))/62; if(u<1.35f){ u+=0.05f*gnoise(x/26,s/26,303); float z=u<0.2f?0:u<1?(u-0.2f)/0.8f:1; z=z*z*(3-2*z); h-=29*(1-z)*(1-sstep(330,480,fabsf(x)))/fmaxf(k,.001f); } }
  { float c=5930+22*sinf(x/170),d=s-c,w=d<0?80:48; h+=13*expf(-(d*d)/(w*w))*(1+0.2f*gnoise(x/60,s/60,304)); }
  return h*k; }
int main(void){
  static float P1[1]; (void)P1; buildPath(); Rng r={12345}; int ow=2048; float *O=malloc((size_t)ow*4096*4); { FILE*f=fopen("data/L1.f32","rb"); if(fread(O,4,(size_t)ow*4096,f)!=(size_t)ow*4096) return 1; fclose(f); }
  static Cr big[40000]; int nb=0; // the very same regional craters
  { float X=-8192,S=-6144,A=16384; float Dm=34; double cnt=0.055*pow(Dm,-1.95)*A*A; for(int k=0;k<(int)cnt&&nb<40000;k++){ Cr c; c.x=X+rnd(&r)*A;c.s=S+rnd(&r)*A;c.D=Dm*powf(1-rnd(&r)*0.9995f,-1/1.95f); if(c.D>1500)c.D=1500; c.g=powf(rnd(&r),0.55f); c.dr=mixf(0.19f,0.05f,c.g)*(0.8f+0.4f*rnd(&r)); if(c.D>400)c.dr*=0.8f;
      if(c.x>-1024-c.D&&c.x<1024+c.D&&c.s>-512-c.D&&c.s<3584+c.D){ if(distPath(c.x,c.s)<c.D*0.5f+ (c.D>60?c.D*0.9f:14)) continue; if(fabsf(c.s-rilleC(c.x))<RW+c.D*0.8f) continue; if(c.D>260) continue; if(hypotf(c.x-92,c.s-2768)<200+c.D*.6f) continue; }
      else if(fabsf(c.s-rilleC(c.x))<RW*1.2f&&c.D>60) continue;
      big[nb++]=c; } }
  for(int k=0;k<NHAND;k++) big[nb++]=HAND[k];
  W1=1024;L1=4864;X1=-512;S1=2560; size_t n1=(size_t)W1*L1; float*H=malloc(n1*4);
  #pragma omp parallel for schedule(dynamic,32)
  for(int j=0;j<L1;j++)for(int i=0;i<W1;i++) H[(size_t)j*W1+i]=macroBase(X1+i,S1+j)+extra(X1+i,S1+j);
  int kept=0; for(int k=0;k<nb;k++){ Cr c=big[k]; if(hypotf(c.x-PADX,c.s-PADS)<c.D*1.1f+60) { if(c.s>3700&&fabsf(c.x)<700) continue; } stamp(H,W1,L1,X1,S1,1,c,k*7919+13); kept++; }
  { static const Cr NEW[]={{126,6480,176,.17f,.02f},{-196,6275,92,.17f,.08f},{-60,4150,74,.16f,.12f},{150,4240,58,.15f,.2f},{-250,5330,110,.14f,.3f},{30,6120,66,.16f,.1f},{-128,6660,58,.17f,.05f},{215,6830,120,.14f,.25f},{-170,3640,96,.14f,.25f},{170,3560,70,.15f,.15f}}; for(int k=0;k<10;k++){ stamp(H,W1,L1,X1,S1,1,NEW[k],k*7919+901); big[nb++]=NEW[k]; } }
  Rng q={77123}; { float Dm=3.2f; double cnt=0.045*pow(Dm,-1.9)*n1; for(int k=0;k<(int)cnt;k++){ Cr c; c.x=X1+rnd(&q)*W1;c.s=S1+rnd(&q)*L1;c.D=Dm*powf(1-rnd(&q)*0.988f,-1/1.9f); c.g=powf(rnd(&q),0.5f); c.dr=mixf(0.18f,0.045f,c.g)*(0.75f+0.5f*rnd(&q)); if(hypotf(c.x-PADX,c.s-PADS)<c.D+34) { if(c.D>5) continue; c.dr*=.5f; } stamp(H,W1,L1,X1,S1,1,c,k*104729+7); } }
  #pragma omp parallel for schedule(dynamic,32)
  for(int j=0;j<L1;j++)for(int i=0;i<W1;i++){ float x=X1+i,s=S1+j; H[(size_t)j*W1+i]+=0.17f*gnoise(x/21,s/21,41)+0.075f*gnoise(x/8.7f,s/8.7f,42)+0.035f*gnoise(x/3.9f,s/3.9f,43); }
  { float z=0; int n=0; for(int j=-10;j<=10;j++)for(int i=-10;i<=10;i++){ z+=H[(size_t)(int)(PADS-S1+j)*W1+(int)(PADX-X1+i)];n++;} z/=n; for(int j=-150;j<=150;j++)for(int i=-150;i<=150;i++){ float d=hypotf(i,j),w=1-sstep(48,140,d); size_t o=(size_t)(int)(PADS-S1+j)*W1+(int)(PADX-X1+i); H[o]=mixf(H[o],z+0.10f*gnoise(i*.09f,j*.09f,55)+0.05f*gnoise(i*.3f,j*.3f,56),w*0.93f);} fprintf(stderr,"pad height %.1f\n",z); }
  // the ground he already knows, unchanged, easing into the new
  for(int j=0;j<L1;j++){ float s=S1+j; if(s>3583) break; float w=sstep(3420,3578,s); for(int i=0;i<W1;i++){ float a=O[(size_t)(int)(s+512)*ow+(int)(X1+i+1024)]; size_t o=(size_t)j*W1+i; H[o]=mixf(a,H[o],w); } }
  // rocks: the old ones up to the join, then new
  RK=malloc(sizeof(Rock)*400000); NRK=0; { FILE*f=fopen("data/rocks.bin","rb"); Rock k; int m=0; while(fread(&k,sizeof k,1,f)==1){ if(k.s>S1+2&&k.s<3500&&fabsf(k.x)<508) { RK[NRK++]=k; m++; } } fclose(f); fprintf(stderr,"kept %d rocks\n",m); }
  #define OKR(x,s,D) (fabsf(x)<506&&(s)>3500&&(s)<S1+L1-4&&(hypotf((x)-PADX,(s)-PADS)>30+(D)*14))
  { double cnt=0.0021*W1*(S1+L1-3500); for(int k=0;k<(int)cnt;k++){ float x=X1+rnd(&q)*W1,s=3500+rnd(&q)*(S1+L1-3500),D=0.5f*powf(1-rnd(&q)*0.9985f,-1/2.7f); if(rnd(&q)>0.35f+0.65f*sstep(-0.2f,0.5f,gnoise(x/90,s/90,71))) continue; if(OKR(x,s,D)) addRock(x,s,D,&q,0); } }
  { static const float F[][4]={{126,6480,88,1500},{-196,6275,46,420},{-60,4150,37,260},{-128,6660,29,220},{30,6120,33,200}}; for(int c=0;c<5;c++) for(int k=0;k<(int)F[c][3];k++){ float a=rnd(&q)*6.2831853f,rr=F[c][2]*(0.78f+powf(rnd(&q),1.9f)*2.7f),x=F[c][0]+cosf(a)*rr,s=F[c][1]+sinf(a)*rr,D=0.5f*powf(1-rnd(&q)*0.9990f,-1/1.95f); if(D>8)D=8; if(OKR(x,s,D)) addRock(x,s,D,&q,1); } }
  for(int k=0;k<900;k++){ float x=-380+rnd(&q)*760,u=rnd(&q)*2-1,s=rille2(x)+u*50; float D=0.5f*powf(1-rnd(&q)*0.998f,-1/2.05f); if(D>5)D=5; if(OKR(x,s,D)) addRock(x,s,D,&q,1); }
  static const float CN[][3]={{-172,4470,172},{205,4640,182},{-150,4935,150},{255,5075,125},{-38,5240,116}}; for(int c=0;c<5;c++) for(int k=0;k<150;k++){ float a=rnd(&q)*6.2831853f,rr=CN[c][2]*(.12f+rnd(&q)*.95f),x=CN[c][0]+cosf(a)*rr,s=CN[c][1]+sinf(a)*rr,D=0.5f*powf(1-rnd(&q)*0.997f,-1/2.1f); if(D>4)D=4; if(OKR(x,s,D)) addRock(x,s,D,&q,1); }
  fprintf(stderr,"rocks %d\n",NRK); float mn=1e9f,mx=-1e9f; for(size_t o=0;o<n1;o++){ mn=fminf(mn,H[o]); mx=fmaxf(mx,H[o]); } fprintf(stderr,"range %.1f..%.1f\n",mn,mx);
  save("data/S1.f32",H,n1*4); save("data/rocks2.bin",RK,sizeof(Rock)*NRK);
  { int w=W1/2,l=L1/2; uint8_t*A=malloc((size_t)w*l*2); FILE*f=fopen("data/L1b.rg8","rb"); uint8_t*B=malloc(4194304); if(fread(B,1,4194304,f)!=4194304) return 1; fclose(f);
    #pragma omp parallel for schedule(dynamic,16)
    for(int j=0;j<l;j++)for(int i=0;i<w;i++){ float x=X1+i*2+1,s=S1+j*2+1; float a=0.5f+0.13f*fbm(x/310,s/310,4,0.55f,81)+0.05f*gnoise(x/17,s/17,85); float den=0.30f+0.22f*gnoise(x/70,s/70,86);
      for(int k=0;k<nb;k++){ const Cr*c=&big[k]; if(c->g>0.42f) continue; float dx=x-c->x,ds=s-c->s,R=c->D/2; float r2=dx*dx+ds*ds; if(r2>R*R*20) continue; float qq=sqrtf(r2)/R; float f=(1-c->g/0.42f); float th=atan2f(ds,dx); float ray=0.6f+0.4f*gnoise(cosf(th)*5+k,sinf(th)*5,87); a+=0.20f*f*ray*(1-sstep(0.7f,4.2f,qq)); den+=0.65f*f*(1-sstep(0.8f,3.0f,qq)); }
      float tp=taper(x); { float u=fabsf(s-rille2(x))/62; if(u<1.1f){ den+=0.3f*tp; a-=0.05f*tp; } } for(int c=0;c<5;c++){ float d=hypotf(x-CN[c][0],s-CN[c][1])/CN[c][2]; if(d<1){ den+=0.22f*(1-d); a-=0.10f*(1-sstep(.3f,1,d)); } } { float d=hypotf(x-PADX,s-PADS); den*=sstep(8,60,d)*.8f+.2f; }
      if(s<3583){ float ww=sstep(3420,3578,s); size_t o=((size_t)(int)((s+512)/2)*1024+(int)((x+1024)/2))*2; a=mixf(B[o]/255.f,a,ww); den=mixf(B[o+1]/255.f,den,ww); }
      A[((size_t)j*w+i)*2]=(uint8_t)(255*clampf(a,0,1)); A[((size_t)j*w+i)*2+1]=(uint8_t)(255*clampf(den,0,1)); }
    save("data/S1b.rg8",A,(size_t)w*l*2); }
  return 0; }
