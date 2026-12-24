// Offline generator for the Marius Hills stage.
// x = north (right when facing the sun), s = sunward / west. Heights in metres.
#include "common.h"

/* ---------- route ---------- */
#define NP 37
static const float CP[NP][2]={ // x, s
 {10,-46},{0,0},{-42,92},{-112,205},{-166,330},{-134,448},{-28,572},{84,690},{146,806},{112,918},{14,1012},{-34,1108},{22,1196},{70,1238},
 // ledge (filled from the wall solution)
 {30,0},{-40,0},{-110,0},{-180,0},{-250,0},{-316,0},
 // canyon floor, tube, trench
 {-352,1338},{-352,1384},{-326,1470},{-272,1556},{-238,1650},{-244,1728},{-252,1806},
 // west plain
 {-226,1916},{-150,2064},{-66,2190},{-48,2312},{-112,2436},{-172,2550},{-142,2664},{-46,2742},{52,2773},{90,2766}
};
#define I_LEDGE0 14
#define I_LEDGE1 19
#define I_FLOOR 20
#define I_TUBE0 21
#define I_TUBE1 25
#define I_EXIT 26
static float cp[NP][2];

/* ---------- canyon ---------- */
#define RW 92.0f
#define RD 68.0f
static float rilleC(float x){ return 1338+26*sinf(x/88+0.6f)+18*sinf(x/210-1.0f)+ (fabsf(x)>500? 60*sinf(x/700)*sstep(500,1400,fabsf(x)):0); }
static float wallZ(float u,float x,float s){ // u = distance from centre / half width; returns 0 at the rim, -RD on the floor
  if(u>1.25f) return 0;
  float uu=u+0.05f*gnoise(x*0.031f,s*0.031f,77)+0.02f*gnoise(x*0.11f,s*0.11f,78);
  float z;
  if(uu<0.22f) z=0;
  else if(uu<0.60f) z=(uu-0.22f)*RW*0.60f;
  else if(uu<0.98f) z=0.38f*RW*0.60f+(uu-0.60f)/0.38f*(RD-0.38f*RW*0.60f-2.0f);
  else z=RD-2.0f+2.0f*sstep(0.98f,1.16f,uu);
  if(uu>0.56f&&uu<1.0f){ // basalt flow layering on the cliff
    float st=9.0f, k=z/st+0.35f*gnoise(x*0.02f,s*0.02f,79), f=k-floorf(k); float lay=(sstep(0.30f,0.95f,f)-f); z+=lay*st*0.62f*sstep(0.56f,0.64f,uu)*(1-sstep(0.93f,1.0f,uu)); }
  return z-RD;
}
#define LX0 58.0f
#define LX1 (-326.0f)
static float ledgeDepth(float t){ return -0.6f-(RD-1.6f)*(t<0?0:(t>1?1:t)); }
static float solveU(float depth){ float a=0.22f,b=1.10f; // monotone nominal profile without noise
  for(int i=0;i<40;i++){ float m=(a+b)/2,z; if(m<0.60f) z=(m-0.22f)*RW*0.60f; else if(m<0.98f) z=0.38f*RW*0.60f+(m-0.60f)/0.38f*(RD-0.38f*RW*0.60f-2.0f); else z=RD-2+2*sstep(0.98f,1.16f,m); if(z-RD<depth) a=m; else b=m; } return (a+b)/2; }
static float ledgeS(float x){ float t=(LX0-x)/(LX0-LX1); float u=solveU(ledgeDepth(t)); return rilleC(x)-RW*u-1.5f; }

/* ---------- big landforms ---------- */
typedef struct{float x,s,R,h;}Dome;
static float bell(float d,float R,float h){ float u=d/R; if(u>=1) return 0; u=1-u*u; return h*u*u; }
static float massif(float x,float s,float cx,float cs,float R,float h,uint32_t seed){
  float dx=x-cx,ds=s-cs,d=sqrtf(dx*dx+ds*ds)/R; if(d>1.5f) return 0;
  float n=0.30f*gnoise(dx/R*2.3f,ds/R*2.3f,seed)+0.14f*gnoise(dx/R*5.1f,ds/R*5.1f,seed+1)+0.06f*gnoise(dx/R*11,ds/R*11,seed+2);
  float u=d*(1+n); if(u>=1) return 0; float v=1-u; v=v*v*(3-2*v); return h*powf(v,0.86f)*(1+0.12f*gnoise(dx/R*4,ds/R*4,seed+3)); }
static float macroBase(float x,float s){
  float h=3.2f*gnoise(x/520,s/520,11)+1.6f*gnoise(x/230,s/230,12)+0.75f*gnoise(x/96,s/96,13);
  float dx=x-40,ds=s+260; h+=bell(sqrtf(dx*dx+ds*ds),640,62)*(1+0.05f*gnoise(x/150,s/150,14));
  // wrinkle ridge that hides the daylight after the tube
  { float c=2010+45*sinf(x/260+0.4f)+16*gnoise(x/120,0.3f,15), d=s-c; float w=d<0?95:70; h+=11.5f*expf(-(d*d)/(w*w))*(1+0.2f*gnoise(x/80,s/80,16)); }
  h+=sstep(1450,2700,s)*5.5f;
  { float ax=x-92,as=s-2768; h+=bell(sqrtf(ax*ax*0.92f+as*as),250,41)*(1+0.05f*gnoise(x/60,s/60,17)); float d2=sqrtf(ax*ax+as*as); h=h; (void)d2; }
  // far country
  h+=massif(x,s,4700,1900,2700,930,201)+massif(x,s,5900,-1400,2300,640,211)+massif(x,s,-5600,1100,3100,1080,221)+massif(x,s,-4100,3900,1700,430,231)+massif(x,s,3300,4900,1500,330,241);
  h+=massif(x,s,-2100,-1500,1300,300,251)+massif(x,s,1900,-2300,1500,350,261)+massif(x,s,200,-4300,2600,620,271)+massif(x,s,-1900,2300,560,120,281)+massif(x,s,1750,1250,520,105,291);
  h+=bell(hypotf(x-1650,s-3500),900,70)+bell(hypotf(x+1750,s-4700),1100,95);
  h+=14*gnoise(x/1900,s/1900,18)*sstep(900,2600,fabsf(x));
  return h;
}

/* ---------- path tables ---------- */
#define MAXP 6000
static float PX[MAXP],PS[MAXP],PL[MAXP]; static int PN; static float PATHLEN; static float KP[NP];
static void buildPath(void){
  memcpy(cp,CP,sizeof cp);
  for(int i=I_LEDGE0;i<=I_LEDGE1;i++) cp[i][1]=ledgeS(cp[i][0]);
  PN=0; float len=0;
  for(int i=0;i<NP-1;i++){
    float *a=cp[i?i-1:0],*b=cp[i],*c=cp[i+1],*d=cp[i+2<NP?i+2:NP-1]; KP[i]=len;
    int n=(int)(hypotf(c[0]-b[0],c[1]-b[1])+0.5f); if(n<2)n=2;
    for(int k=0;k<n;k++){ float t=(float)k/n,t2=t*t,t3=t2*t; float p[2];
      for(int j=0;j<2;j++) p[j]=0.5f*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t2+(-a[j]+3*b[j]-3*c[j]+d[j])*t3);
      if(i>=I_LEDGE0&&i<I_LEDGE1) p[1]=ledgeS(p[0]);
      if(PN){len+=hypotf(p[0]-PX[PN-1],p[1]-PS[PN-1]);} PX[PN]=p[0];PS[PN]=p[1];PL[PN]=len;PN++; } }
  KP[NP-1]=len; PATHLEN=len;
}

/* ---------- hand placed craters: x, s, D, depth ratio, degradation ---------- */
typedef struct{float x,s,D,dr,g;}Cr;
static const Cr HAND[]={
 {-20,196,64,.10f,.55f},{-215,238,78,.13f,.35f},{-92,372,58,.15f,.25f},{-222,452,96,.12f,.45f},{-58,468,44,.12f,.4f},{-96,598,82,.15f,.2f},{44,600,62,.13f,.35f},{-6,704,70,.13f,.3f},
 {170,662,74,.12f,.5f},{66,806,66,.16f,.15f},{218,848,70,.13f,.4f},{28,918,58,.12f,.45f},{186,968,84,.12f,.5f},{-66,1010,104,.18f,.05f},{84,1052,60,.12f,.4f},{-104,1146,66,.12f,.45f},{96,1150,48,.12f,.4f},
 {-316,1880,74,.13f,.4f},{-140,1950,52,.12f,.45f},{-236,2040,82,.14f,.3f},{-52,2100,74,.12f,.4f},{-140,2190,66,.13f,.35f},{44,2230,70,.14f,.25f},{34,2330,84,.15f,.2f},{150,2350,64,.12f,.4f},{66,2436,72,.14f,.25f},{-124,2340,58,.13f,.3f},{-40,2470,70,.14f,.25f},{-238,2480,64,.12f,.4f},{-98,2580,56,.13f,.3f},{-252,2600,70,.13f,.35f},{-60,2660,44,.12f,.45f},{-192,2742,60,.12f,.4f},{262,2430,72,.13f,.3f},{110,2560,58,.12f,.4f},{278,2560,66,.12f,.4f},
 {-560,300,190,.13f,.5f},{520,420,230,.12f,.55f},{-430,820,170,.14f,.35f},{420,980,150,.13f,.4f},{620,1700,260,.13f,.45f},{-640,2150,300,.14f,.35f},{430,2100,180,.12f,.5f},{560,2900,320,.12f,.5f},{-420,2700,210,.13f,.4f},{-130,3060,150,.12f,.5f},{120,3320,190,.1f,.6f}};
#define NHAND (int)(sizeof(HAND)/sizeof(HAND[0]))

static void stamp(float*H,int W,int L,float x0,float s0,float step,Cr c,uint32_t seed){
  float R=c.D/2, ext=R*3.2f; int i0=(int)floorf((c.x-ext-x0)/step),i1=(int)ceilf((c.x+ext-x0)/step),j0=(int)floorf((c.s-ext-s0)/step),j1=(int)ceilf((c.s+ext-s0)/step);
  if(i1<0||j1<0||i0>=W||j0>=L) return; if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=W)i1=W-1;if(j1>=L)j1=L-1;
  float d=c.D*c.dr, hr=c.D*mixf(0.042f,0.018f,c.g)*c.dr/0.18f; float ox=(seed%997)*1.7f, oy=(seed%991)*2.3f;
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){ float dx=x0+i*step-c.x,ds=s0+j*step-c.s,r=sqrtf(dx*dx+ds*ds); if(r>ext)continue;
    float ir=r>1e-4f?1/r:0; float w=1+0.09f*gnoise(dx*ir*1.4f+ox,ds*ir*1.4f+oy,31); if(c.D>30) w+=0.035f*gnoise(dx*ir*4+ox,ds*ir*4+oy,32);
    float v=crater(r/(R*w),d,hr,c.g); if(c.D>24&&r<R*1.9f) v+=d*0.055f*gnoise(dx/(R*0.42f)+ox,ds/(R*0.42f)+oy,33)*(1-c.g*0.7f)*(1-sstep(R*1.1f,R*1.9f,r)); H[(size_t)j*W+i]+=v; }
}

/* nearest route point: distance + arclength, brute force on a coarse raster */
static float *RD_,*RL_; // for the 1 m grid
static int W1=2048,L1=4096; static float X1=-1024,S1=-512;
static void routeField(void){
  size_t n=(size_t)W1*L1; RD_=malloc(n*4);RL_=malloc(n*4); for(size_t i=0;i<n;i++){RD_[i]=1e9f;RL_[i]=0;}
  for(int k=0;k<PN;k++){ int ci=(int)(PX[k]-X1),cj=(int)(PS[k]-S1); for(int j=cj-60;j<=cj+60;j++){ if(j<0||j>=L1)continue; for(int i=ci-60;i<=ci+60;i++){ if(i<0||i>=W1)continue; int k2=k<PN-1?k+1:k; float ex=PX[k2]-PX[k],es=PS[k2]-PS[k],el=ex*ex+es*es+1e-9f,tt=clampf(((X1+i-PX[k])*ex+(S1+j-PS[k])*es)/el,0,1); float d=hypotf(X1+i-PX[k]-ex*tt,S1+j-PS[k]-es*tt); size_t q=(size_t)j*W1+i; if(d<RD_[q]){RD_[q]=d;RL_[q]=PL[k]+(PL[k2]-PL[k])*tt;} } } }
}
static float distPath(float x,float s){ float m=1e9f; for(int k=0;k<PN;k+=4){ float d=(PX[k]-x)*(PX[k]-x)+(PS[k]-s)*(PS[k]-s); if(d<m)m=d;} return sqrtf(m); }

/* ramps along the route: position (m along route), height, up length, down length */
typedef struct{float l,h,up,dn;}Ramp; static Ramp RAMPS[16]; static int NR;
static float at(int i,float f){ return KP[i]+(KP[i+1]-KP[i])*f; }

static void canyon(float*H,int W,int L,float x0,float s0,float step){
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<L;j++){ float s=s0+j*step; if(s<1338-420||s>1338+420) continue; for(int i=0;i<W;i++){ float x=x0+i*step; float u=fabsf(s-rilleC(x))/RW; if(u<1.25f) H[(size_t)j*W+i]+=wallZ(u,x,s); } }
}
/* ledge and trench carving; needs the plain height so it can blend at the ends */
static float TZ0,TZ1; // tube floor heights at mouth and exit
static float rimBase=0;
static float ledgeHeight(float x){ float t=(LX0-x)/(LX0-LX1); return rimBase+ledgeDepth(t); }
static void carve(float*H){
  for(int j=0;j<L1;j++){ float s=S1+j; if(s<1200||s>1420)continue; for(int i=0;i<W1;i++){ float x=X1+i; if(x<LX1-14||x>LX0+16)continue; size_t q=(size_t)j*W1+i;
      float xx=clampf(x,LX1,LX0), ls=ledgeS(xx), lh=ledgeHeight(xx); float t=(LX0-xx)/(LX0-LX1);
      float hw=mixf(4.6f,3.7f,sstep(0.15f,0.4f,t))+0.5f*gnoise(x*0.09f,3.3f,91); float d=s-ls; // d<0 : uphill (cliff side), d>0 : canyon side
      float hwi=hw+7.5f*(1-sstep(0.035f,0.105f,t)); // the turn onto the ledge gets extra room against the cliff
      float edge=sstep(LX0+16,LX0+2,x)*sstep(LX1-14,LX1-2,x);
      float bump=0.10f*gnoise(x*0.33f,s*0.33f,92)+0.05f*gnoise(x*0.8f,s*0.8f,93);
      float gone=sstep(-114,-107,x)*(1-sstep(-93,-86,x)); float hwo=hw-gone*(2.45f+0.5f*gnoise(x*0.35f,2.7f,94));
      float bench=lh+bump-0.85f*sstep(0.425f,0.433f,t)+0.22f*sstep(0.405f,0.424f,t)*(1-sstep(0.425f,0.430f,t))+0.85f*sstep(0.60f,0.90f,t);
      float lo,hi; if(d<-hwi){ hi=bench+(-d-hwi)*2.9f; lo=bench-(-d-hwi)*0.6f; } else if(d>hwo){ hi=bench+(d-hwo)*0.5f*(1-gone); lo=bench-(d-hwo)*(2.4f+gone*7.0f); } else { hi=lo=bench-0.02f*d; }
      float h=H[q]; float c=clampf(h,lo<hi?lo:hi,lo<hi?hi:lo);
      H[q]=mixf(h,c,edge); } }
  // exit trench
  float ax=cp[I_TUBE1][0],as=cp[I_TUBE1][1],bx=cp[I_EXIT][0],bs=cp[I_EXIT][1];
  float ze=0;{int n=0;for(int j=-8;j<=8;j++)for(int i=-8;i<=8;i++){ze+=H[(size_t)(int)(bs-S1+j)*W1+(int)(bx-X1+i)];n++;}ze/=n;} fprintf(stderr,"trench exit %.2f\n",ze);
  for(int j=(int)(as-S1);j<(int)(bs-S1)+60;j++)for(int i=0;i<W1;i++){ float x=X1+i,s=S1+j; if(fabsf(x-ax)>90)continue; float t=clampf((s-as)/(bs-as),0,1.8f); float cx=mixf(ax,bx,t); float tt=t<1?t*t*(1.65f-0.65f*t):1+0.55f*(t-1)+1.6f*(t-1)*(t-1); float fl=TZ1+(ze-0.15f-TZ1)*tt; float dd=fabsf(x-cx)+0.8f*gnoise(x*0.12f,s*0.12f,95); float wdt=8.5f; float c=fl+0.12f*gnoise(x*0.3f,s*0.3f,96)+(dd>wdt?(dd-wdt)*(0.95f+0.25f*gnoise(x*0.07f,s*0.07f,97)):0); size_t q=(size_t)j*W1+i; if(c<H[q]) H[q]=c; }
}

static void whoops(float*H){
  for(size_t q=0;q<(size_t)W1*L1;q++){ float d=RD_[q]; if(d>26)continue; float l=RL_[q],v=0;
    float x=X1+(q%W1),s=S1+(q/W1);
    for(int k=0;k<NR;k++){ Ramp r=RAMPS[k]; float a=l-r.l+0.8f*gnoise(x*0.13f,s*0.13f,120+k); if(a<-r.up||a>r.dn)continue; float p=a<0?1+a/r.up:1-a/r.dn; float sh=a<0?p*p*(1.6f-0.6f*p):p*p*(3-2*p); v=fmaxf(v,r.h*sh); }
    if(v>0) H[q]+=v*(1-sstep(9+3*gnoise(x*0.05f,s*0.05f,130),25,d)); }
}

static void save(const char*fn,const void*p,size_t n){FILE*f=fopen(fn,"wb");fwrite(p,1,n,f);fclose(f);}

/* rocks */
typedef struct{float x,s,D;uint8_t type,yaw,sink,fl;}Rock; static Rock*RK; static int NRK;
static void addRock(float x,float s,float D,Rng*r,int fl){ Rock k; k.x=x;k.s=s;k.D=D;k.type=rnd32(r)&7;k.yaw=rnd32(r)&255;k.sink=(uint8_t)(60+rnd(r)*90);k.fl=fl; RK[NRK++]=k; }

/* horizon tangent towards +s for a [L][W] grid */
static void horizonS(const float*H,int W,int L,float step,float*out,float maxd){
  #pragma omp parallel for
  for(int i=0;i<W;i++){ int*st=malloc(sizeof(int)*L); int n=0; for(int j=L-1;j>=0;j--){ float h=H[(size_t)j*W+i];
      while(n>1){ float a=(H[(size_t)st[n-1]*W+i]-h)/((st[n-1]-j)*step), b=(H[(size_t)st[n-2]*W+i]-h)/((st[n-2]-j)*step); if(b>=a) n--; else break; }
      out[(size_t)j*W+i]= n? (H[(size_t)st[n-1]*W+i]-h)/((st[n-1]-j)*step) : 0; st[n++]=j; } free(st);} (void)maxd; }

static uint8_t enc8(float v,float m){ float a=clampf(v/m,-1,1); float e=(a<0?-sqrtf(-a):sqrtf(a)); int q=(int)lroundf(127.5f+127.5f*e); return q<0?0:q>255?255:q; }

int main(int argc,char**argv){
  buildPath(); fprintf(stderr,"route %.0f m, %d pts\n",PATHLEN,PN);
  Rng r={12345};
  size_t n1=(size_t)W1*L1; float*H=malloc(n1*4);
  #pragma omp parallel for schedule(dynamic,32)
  for(int j=0;j<L1;j++)for(int i=0;i<W1;i++) H[(size_t)j*W1+i]=macroBase(X1+i,S1+j);
  routeField();
  // regional crater list shared by the 1 m and 8 m maps
  static Cr big[40000]; int nb=0;
  { float X=-8192,S=-6144,A=16384; float Dm=34; double cnt=0.055*pow(Dm,-1.95)*A*A; for(int k=0;k<(int)cnt&&nb<40000;k++){ Cr c; c.x=X+rnd(&r)*A;c.s=S+rnd(&r)*A;c.D=Dm*powf(1-rnd(&r)*0.9995f,-1/1.95f); if(c.D>1500)c.D=1500; c.g=powf(rnd(&r),0.55f); c.dr=mixf(0.19f,0.05f,c.g)*(0.8f+0.4f*rnd(&r)); if(c.D>400)c.dr*=0.8f;
      if(c.x>-1024-c.D&&c.x<1024+c.D&&c.s>-512-c.D&&c.s<3584+c.D){ if(distPath(c.x,c.s)<c.D*0.5f+ (c.D>60?c.D*0.9f:14)) continue; if(fabsf(c.s-rilleC(c.x))<RW+c.D*0.8f) continue; if(c.D>260) continue; if(hypotf(c.x-92,c.s-2768)<200+c.D*.6f) continue; }
      else if(fabsf(c.s-rilleC(c.x))<RW*1.2f&&c.D>60) continue;
      big[nb++]=c; } }
  for(int k=0;k<NHAND;k++) big[nb++]=HAND[k];
  fprintf(stderr,"regional craters %d\n",nb);
  for(int k=0;k<nb;k++) stamp(H,W1,L1,X1,S1,1,big[k],k*7919+13);
  // small unique craters
  { float Dm=3.2f; double cnt=0.045*pow(Dm,-1.9)*n1; int c0=0; for(int k=0;k<(int)cnt;k++){ Cr c; c.x=X1+rnd(&r)*W1;c.s=S1+rnd(&r)*L1;c.D=Dm*powf(1-rnd(&r)*0.988f,-1/1.9f); c.g=powf(rnd(&r),0.5f); c.dr=mixf(0.18f,0.045f,c.g)*(0.75f+0.5f*rnd(&r));
      int qi=(int)(c.x-X1),qj=(int)(c.s-S1); float d=RD_[(size_t)qj*W1+qi]; if(d<c.D*0.5f+2.5f){ if(c.D>6.5f) continue; c.dr*=0.55f; } if(fabsf(c.s-rilleC(c.x))<RW*1.15f&&c.D>5) continue; stamp(H,W1,L1,X1,S1,1,c,k*104729+7); c0++; } fprintf(stderr,"small craters %d\n",c0); }
  // roughness
  #pragma omp parallel for schedule(dynamic,32)
  for(int j=0;j<L1;j++)for(int i=0;i<W1;i++){ size_t q=(size_t)j*W1+i; float x=X1+i,s=S1+j; float rough=1-0.45f*(1-sstep(3,9,RD_[q])); H[q]+=rough*(0.17f*gnoise(x/21,s/21,41)+0.075f*gnoise(x/8.7f,s/8.7f,42)+0.035f*gnoise(x/3.9f,s/3.9f,43)); }
  // ramps
  { NR=0; float base=at(2,0.35f); for(int k=0;k<5;k++) RAMPS[NR++]=(Ramp){base+k*19.0f,0.62f+0.05f*k,7.0f,10.0f};
    RAMPS[NR++]=(Ramp){at(5,0.45f),1.35f,9,16}; RAMPS[NR++]=(Ramp){at(7,0.35f),1.55f,9.5f,18}; RAMPS[NR++]=(Ramp){at(11,0.15f),1.2f,8,15};
    RAMPS[NR++]=(Ramp){at(27,0.45f),1.25f,9,17}; RAMPS[NR++]=(Ramp){at(29,0.2f),1.7f,10,20}; RAMPS[NR++]=(Ramp){at(30,0.3f),1.5f,9.5f,18}; RAMPS[NR++]=(Ramp){at(31,0.35f),1.5f,9.5f,18}; RAMPS[NR++]=(Ramp){at(32,0.3f),1.3f,9.5f,17}; }
  whoops(H);
  // flatten pads: start, and depot on the knoll
  { float px=92,ps=2766; float z=0; int n=0; for(int j=-6;j<=6;j++)for(int i=-6;i<=6;i++){ z+=H[(size_t)(int)(ps-S1+j)*W1+(int)(px-X1+i)];n++;} z/=n; for(int j=-60;j<=60;j++)for(int i=-60;i<=60;i++){ float d=hypotf(i,j); float w=1-sstep(15,46,d); size_t q=(size_t)(int)(ps-S1+j)*W1+(int)(px-X1+i); H[q]=mixf(H[q],z+0.05f*gnoise(i*.3f,j*.3f,55),w*0.94f);} fprintf(stderr,"depot height %.1f\n",z); }
  rimBase=0; { float z=0; int n=0; for(int k=0;k<PN;k++) if(PL[k]>KP[13]-14&&PL[k]<KP[13]-2){ z+=H[(size_t)(int)(PS[k]-S1)*W1+(int)(PX[k]-X1)]; n++; } rimBase=z/n; } fprintf(stderr,"rim height %.2f\n",rimBase);
  canyon(H,W1,L1,X1,S1,1);
  // re-level so the ledge and floor sit relative to rimBase regardless of local undulation
  #pragma omp parallel for
  for(int j=1100;j<2100;j++)for(int i=0;i<W1;i++){ float x=X1+i,s=S1+j; float u=fabsf(s-rilleC(x))/RW; if(u<1.1f&&x>-460&&x<140){ size_t q=(size_t)j*W1+i; float w=(1-sstep(0.9f,1.1f,u))*sstep(-460,-400,x)*(1-sstep(90,140,x)); float want=rimBase+wallZ(u,x,s)+0.35f*gnoise(x/9,s/9,61)+0.16f*gnoise(x/3.3f,s/3.3f,62); H[q]=mixf(H[q],want,w);} }
  TZ0=rimBase-RD+0.3f; TZ1=rimBase-25.0f; carve(H);
  // rocks
  RK=malloc(sizeof(Rock)*400000); NRK=0;
  { double cnt=0.0021*n1; for(int k=0;k<(int)cnt;k++){ float x=X1+rnd(&r)*W1,s=S1+rnd(&r)*L1; float D=0.5f*powf(1-rnd(&r)*0.9985f,-1/2.7f); size_t q=(size_t)(int)(s-S1)*W1+(int)(x-X1); if(q>=n1)continue; float d=RD_[q]; if(D>0.5f&&d<2.6f+D*0.5f) continue; if(rnd(&r)>0.35f+0.65f*sstep(-0.2f,0.5f,gnoise(x/90,s/90,71))) continue; addRock(x,s,D,&r,0); } }
  { // boulder field around the fresh crater, plus blocks shed into the canyon
    for(int k=0;k<5200;k++){ float a=rnd(&r)*6.2831853f,rr=52*(0.78f+powf(rnd(&r),1.9f)*3.1f); float x=-66+cosf(a)*rr,s=1010+sinf(a)*rr; float D=0.5f*powf(1-rnd(&r)*0.9990f,-1/1.95f); if(D>9)D=9; float d=distPath(x,s); if(d<2.7f+D*0.56f) continue; addRock(x,s,D,&r,1);} 
    static const float BL[][3]={{-13,985,6.5f},{21,1032,7.5f},{-52,1080,5.5f},{38,1001,4.2f},{-21,1042,5.2f},{30,968,8.2f},{54,948,5.0f},{-14,1070,3.6f},{-48,1118,6.2f},{-14,1136,4.4f},{4,1160,5.8f},{92,905,4.6f},{134,928,5.6f},{70,972,3.4f},{-2,1002,2.6f},{34,1052,3.0f}};
    for(int k=0;k<16;k++){ float x=BL[k][0],s=BL[k][1],D=BL[k][2]; float d=distPath(x,s); if(d<2.9f+D*0.56f){ // push it off the route
          int b=0;float m=1e9f; for(int q=0;q<PN;q++){float e=hypotf(PX[q]-x,PS[q]-s); if(e<m){m=e;b=q;}} float nx=x-PX[b],ns=s-PS[b],l=hypotf(nx,ns)+1e-3f; x=PX[b]+nx/l*(3.2f+D*0.58f); s=PS[b]+ns/l*(3.2f+D*0.58f);} addRock(x,s,D,&r,2);} 
    for(int k=0;k<5200;k++){ float x=-470+rnd(&r)*640, u=(rnd(&r)*2-1); float s=rilleC(x)+u*RW*0.74f; float D=0.5f*powf(1-rnd(&r)*0.998f,-1/2.05f); if(D>5.5f)D=5.5f; float d=distPath(x,s); if(d<3.0f+D*0.56f) continue; if(x<LX0+6&&x>LX1-6&&fabsf(s-ledgeS(clampf(x,LX1,LX0)))<6.5f) continue; if(fabsf(x+352)<11&&s>1340) continue; addRock(x,s,D,&r,1);} 
    for(int k=0;k<900;k++){ float a=rnd(&r)*6.2831853f,rr=30+rnd(&r)*60; float x=-247+cosf(a)*rr*0.7f,s=1765+sinf(a)*rr; float D=0.5f*powf(1-rnd(&r)*0.995f,-1/2.1f); if(D>3.2f)D=3.2f; if(distPath(x,s)<3.4f+D*0.6f)continue; addRock(x,s,D,&r,1);} }
  fprintf(stderr,"rocks %d\n",NRK);
  float mn=1e9f,mx=-1e9f; for(size_t q=0;q<n1;q++){ if(H[q]<mn)mn=H[q]; if(H[q]>mx)mx=H[q]; } fprintf(stderr,"L1 range %.1f..%.1f\n",mn,mx);
  save("data/L1.f32",H,n1*4); save("data/rocks.bin",RK,sizeof(Rock)*NRK);
  // albedo / rock abundance at 2 m : R albedo, G pebble density
  { int w=1024,l=2048; uint8_t*A=malloc((size_t)w*l*2); 
    #pragma omp parallel for
    for(int j=0;j<l;j++)for(int i=0;i<w;i++){ float x=X1+i*2+1,s=S1+j*2+1; float a=0.5f+0.13f*fbm(x/310,s/310,4,0.55f,81)+0.05f*gnoise(x/17,s/17,85); float den=0.30f+0.22f*gnoise(x/70,s/70,86);
      for(int k=0;k<nb;k++){ const Cr*c=&big[k]; if(c->g>0.42f) continue; float dx=x-c->x,ds=s-c->s,R=c->D/2; float r2=dx*dx+ds*ds; if(r2>R*R*20) continue; float q=sqrtf(r2)/R; float f=(1-c->g/0.42f); float th=atan2f(ds,dx); float ray=0.6f+0.4f*gnoise(cosf(th)*5+k,sinf(th)*5,87); a+=0.20f*f*ray*(1-sstep(0.7f,4.2f,q)); den+=0.65f*f*(1-sstep(0.8f,3.0f,q)); }
      float u=fabsf(s-rilleC(x))/RW; if(u<1.12f){ den+=0.35f; a+=0.06f*gnoise(x/12,s/40,88)-0.05f; }
      A[((size_t)j*w+i)*2]=(uint8_t)(255*clampf(a,0,1)); A[((size_t)j*w+i)*2+1]=(uint8_t)(255*clampf(den,0,1)); }
    save("data/L1b.rg8",A,(size_t)w*l*2); free(A); }
  // 8 m map
  { int W=2049; float X=-8192,S=-6144; float*G=malloc((size_t)W*W*4);
    #pragma omp parallel for schedule(dynamic,16)
    for(int j=0;j<W;j++)for(int i=0;i<W;i++) G[(size_t)j*W+i]=macroBase(X+i*8,S+j*8);
    for(int k=0;k<nb;k++) if(big[k].D>=30) stamp(G,W,W,X,S,8,big[k],k*7919+13);
    canyon(G,W,W,X,S,8);
    float a=1e9f,b=-1e9f; for(size_t q=0;q<(size_t)W*W;q++){ if(G[q]<a)a=G[q]; if(G[q]>b)b=G[q]; } fprintf(stderr,"L2 range %.1f..%.1f\n",a,b);
    save("data/L2.f32",G,(size_t)W*W*4); }
  // route json
  { FILE*f=fopen("data/route.json","w"); fprintf(f,"{\"len\":%.1f,\"rim\":%.2f,\"tz0\":%.2f,\"tz1\":%.2f,\"lx0\":%.1f,\"lx1\":%.1f,\"rw\":%.1f,\"key\":[",PATHLEN,rimBase,TZ0,TZ1,LX0,LX1,RW); for(int i=0;i<NP;i++)fprintf(f,"%s[%.1f,%.1f,%.1f]",i?",":"",KP[i],cp[i][0],cp[i][1]);
    fprintf(f,"],\"ramps\":["); for(int i=0;i<NR;i++)fprintf(f,"%s[%.1f,%.2f]",i?",":"",RAMPS[i].l,RAMPS[i].h); fprintf(f,"],\"pts\":["); int first=1; for(int k=0;k<PN;k+=2){ int i=(int)(PX[k]-X1),j=(int)(PS[k]-S1); fprintf(f,"%s%.2f,%.2f,%.2f",first?"":",",PX[k],PS[k],H[(size_t)j*W1+i]); first=0;} fprintf(f,"]}"); fclose(f); }
  return 0;
}
