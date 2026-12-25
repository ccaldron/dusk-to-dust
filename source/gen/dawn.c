// The sky over the Pacific a few minutes after sunrise: spherical atmosphere, trade-wind cumulus, high cirrus. gcc -O3 -march=native -ffast-math -fopenmp
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x,y,z; } v3; static inline v3 V(float x,float y,float z){ v3 r={x,y,z}; return r; } static inline v3 add(v3 a,v3 b){ return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 mul(v3 a,float k){ return V(a.x*k,a.y*k,a.z*k);} static inline float dot(v3 a,v3 b){ return a.x*b.x+a.y*b.y+a.z*b.z;} static inline float len(v3 a){ return sqrtf(dot(a,a)); }
#define RE 6371000.f
#define RA 6451000.f
#define N3 128
static float *P3,*W3; static unsigned rs=1; static float rnd(){ rs=rs*1664525u+1013904223u; return (rs>>8)/16777216.f; }
static float h3(int x,int y,int z,int s){ unsigned n=x*374761393u+y*668265263u+z*1274126177u+s*2654435761u; n=(n^(n>>13))*1274126177u; return ((n^(n>>16))&0xffffff)/16777216.f; }
static float vnoise(float x,float y,float z,int per,int s){ int i=floorf(x),j=floorf(y),k=floorf(z); float f=x-i,g=y-j,h=z-k; f=f*f*f*(f*(f*6-15)+10); g=g*g*g*(g*(g*6-15)+10); h=h*h*h*(h*(h*6-15)+10); float r=0; for(int c=0;c<8;c++){ int a=((i+(c&1))%per+per)%per,b=((j+((c>>1)&1))%per+per)%per,d=((k+(c>>2))%per+per)%per; r+=h3(a,b,d,s)*((c&1)?f:1-f)*(((c>>1)&1)?g:1-g)*((c>>2)?h:1-h); } return r; }
static float worley(float x,float y,float z,int per,int s){ int i=floorf(x),j=floorf(y),k=floorf(z); float m=9; for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){ int X=((i+a)%per+per)%per,Y=((j+b)%per+per)%per,Z=((k+c)%per+per)%per; float dx=i+a+h3(X,Y,Z,s)-x,dy=j+b+h3(X,Y,Z,s+1)-y,dz=k+c+h3(X,Y,Z,s+2)-z,d=dx*dx+dy*dy+dz*dz; if(d<m)m=d; } return 1-fminf(1,sqrtf(m)); }
static float tex(const float*T,float x,float y,float z){ x-=floorf(x);y-=floorf(y);z-=floorf(z); x*=N3;y*=N3;z*=N3; int i=x,j=y,k=z; float f=x-i,g=y-j,h=z-k; i&=127;j&=127;k&=127; int a=(i+1)&127,b=(j+1)&127,c=(k+1)&127;
#define T_(A,B,C) T[((C)*N3+(B))*N3+(A)]
 return ((T_(i,j,k)*(1-f)+T_(a,j,k)*f)*(1-g)+(T_(i,b,k)*(1-f)+T_(a,b,k)*f)*g)*(1-h)+((T_(i,j,c)*(1-f)+T_(a,j,c)*f)*(1-g)+(T_(i,b,c)*(1-f)+T_(a,b,c)*f)*g)*h; }
static const float bR[3]={5.8e-6f,13.5e-6f,33.1e-6f}, bM=9.0e-6f, oz[3]={.65e-6f,1.88e-6f,.085e-6f}; static v3 SUN;
static void od(v3 p,v3 d,int n,float*r,float*m,float*o){ float b=dot(p,d),c=dot(p,p)-RA*RA,t=-b+sqrtf(fmaxf(0,b*b-c)); *r=*m=*o=0; float q=t/n; for(int i=0;i<n;i++){ v3 s=add(p,mul(d,(i+.5f)*q)); float h=len(s)-RE; if(h<-400){ *r=1e9; return; } h=fmaxf(h,0); *r+=expf(-h/8000)*q; *m+=expf(-h/1200)*q; *o+=fmaxf(0,1-fabsf(h-25000)/15000)*q; } }
static void trans(v3 p,v3 d,float*T){ float r,m,o; od(p,d,40,&r,&m,&o); for(int c=0;c<3;c++) T[c]=expf(-(bR[c]*r+bM*1.1f*m+oz[c]*o)); }
static float hg(float c,float g){ return (1-g*g)/(4*M_PI*powf(1+g*g-2*g*c,1.5f)); }
// sky radiance along d up to distance tmax; returns transmittance in Tr
static void sky(v3 p,v3 d,float tmax,float*L,float*Tr,int n){ float b=dot(p,d),c=dot(p,p)-RA*RA,t=-b+sqrtf(fmaxf(0,b*b-c)); if(t>tmax)t=tmax; float mu=dot(d,SUN),pR=3/(16*M_PI)*(1+mu*mu),pM=.75f*hg(mu,.76f)+.25f*hg(mu,.4f); float r=0,m=0,o=0; L[0]=L[1]=L[2]=0; float prev=0; for(int i=0;i<n;i++){ float u=(i+1.f)/n; float e=t*u*u; float q=e-prev; v3 s=add(p,mul(d,prev+q*.5f)); prev=e; float h=fmaxf(0,len(s)-RE),dr=expf(-h/8000)*q,dm=expf(-h/1200)*q,dz=fmaxf(0,1-fabsf(h-25000)/15000)*q; r+=dr*.5f; m+=dm*.5f; o+=dz*.5f; float T[3]; trans(s,SUN,T); 
  // a little multiple scattering: skylight that fills the shadow side
  for(int k=0;k<3;k++){ float A=expf(-(bR[k]*r+bM*1.1f*m+oz[k]*o)); float ms=.030f*(bR[k]*4.2e4f)*expf(-bR[k]*9000)*(.35f+T[0]*.65f); L[k]+=A*(T[k]*(bR[k]*dr*pR+bM*dm*pM)+ms*(bR[k]*dr+bM*dm)*.42f); } r+=dr*.5f; m+=dm*.5f; o+=dz*.5f; } for(int k=0;k<3;k++){ L[k]*=20; Tr[k]=expf(-(bR[k]*r+bM*1.1f*m+oz[k]*o)); } }
#define CB 620.f
#define CT 2500.f
static float dens(v3 p,float h,int fine){ float z=(h-CB)/(CT-CB); if(z<0||z>1) return 0; float cov=tex(P3,p.x/26000+.13f,.37f,p.z/26000+.71f)*.62f+tex(P3,p.x/8200+.5f,.61f,p.z/8200+.2f)*.38f; cov=(cov-.505f)*4.8f; if(cov<=0) return 0; if(cov>1)cov=1; float top=.22f+.78f*cov*(.55f+.45f*tex(P3,p.x/5200,.11f,p.z/5200)); float g=fminf(1,z/.05f)*fmaxf(0,1-powf(z/top,1.6f)); if(g<=0) return 0; float b=tex(P3,p.x/3300,h/3300,p.z/3300)*.45f+tex(W3,p.x/2600,h/2600,p.z/2600)*.55f; float d=b*g*(.55f+.75f*cov)-.30f; if(d<=0) return 0; if(fine){ float e=tex(W3,p.x/620,h/620,p.z/620)*.65f+tex(W3,p.x/210,h/210,p.z/210)*.35f; d-=(1-e)*.17f*(1-fminf(1,d*3)); } return fmaxf(0,d)*.115f; }
int main(int argc,char**argv){
  int W=atoi(argv[1]),H=atoi(argv[2]); float se=atof(argv[3])*M_PI/180; SUN=V(0,sinf(se),-cosf(se)); P3=malloc(N3*N3*N3*4); W3=malloc(N3*N3*N3*4);
  #pragma omp parallel for
  for(int k=0;k<N3;k++)for(int j=0;j<N3;j++)for(int i=0;i<N3;i++){ float x=i/(float)N3,y=j/(float)N3,z=k/(float)N3,a=0,q=1,s=0; for(int o=0,f=4;o<5;o++,f*=2,q*=.52f){ a+=q*vnoise(x*f,y*f,z*f,f,o); s+=q; } P3[(k*N3+j)*N3+i]=a/s; W3[(k*N3+j)*N3+i]=worley(x*4,y*4,z*4,4,31)*.6f+worley(x*9,y*9,z*9,9,41)*.27f+worley(x*20,y*20,z*20,20,51)*.13f; }
  float*O=malloc(W*H*16); v3 cam=V(0,RE+3,0); float amb[3],tr[3]; sky(add(cam,V(0,1500,0)),V(.3f,.95f,.1f),1e9,amb,tr,24);
  #pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ unsigned sd=i*7919u+j*104729u; float q=(j+.5f)/H,el=(1-q)*(1-q)*(float)M_PI/2,az=((i+.5f)/W-.5f)*2*M_PI; v3 d=V(sinf(az)*cosf(el),sinf(el),-cosf(az)*cosf(el)); float L[3],T[3]; sky(cam,d,1e9,L,T,40);
    float mu=dot(d,SUN);
    // cirrus, nine kilometres up
    { float b=dot(cam,d),c=dot(cam,cam)-(RE+9200)*(RE+9200),t=-b+sqrtf(b*b-c); v3 p=add(cam,mul(d,t)); float x=p.x/1000,z=p.z/1000; float wx=x+4*tex(P3,x/60,z/60,.3f),wz=z*.32f+2*tex(P3,x/40,z/40,.7f); float c0=tex(P3,wx/38,.2f,wz/38)*.55f+tex(P3,wx/13,.5f,wz/13)*.28f+tex(P3,wx/4.6f,.8f,wz/4.6f)*.17f; float cv=tex(P3,x/170+.3f,.9f,z/170+.6f); float a=fmaxf(0,fminf(1,(c0*.75f+cv*.55f-.66f)*3.4f)); a=a*a*(3-2*a)*.62f; a*=fminf(1,150/(t/1000)*1.1f); float S[3],A[3],Tr[3]; trans(p,SUN,S); sky(cam,d,t,A,Tr,20); float ph=.7f*hg(mu,.62f)+.3f*hg(mu,-.1f); for(int k=0;k<3;k++) L[k]=L[k]*(1-a)+a*(A[k]+Tr[k]*20*(S[k]*(ph*.55f+.045f)+amb[k]*.018f)); }
    if(el<1.5705f){ float b=dot(cam,d),c0=dot(cam,cam)-(RE+CB)*(RE+CB),c1=dot(cam,cam)-(RE+CT)*(RE+CT),t0=-b+sqrtf(b*b-c0),t1=-b+sqrtf(b*b-c1); if(t0<140000){ int n=el<.14f?150:96; float sp=(t1-t0)/n; float Tc=1,C[3]={0,0,0},dw=0,ws=0; float jit=h3(i,j,7,3); for(int s=0;s<n&&Tc>.01f;s++){ float t=t0+(s+jit)*sp; v3 p=add(cam,mul(d,t)); float h=len(p)-RE; float D=dens(p,h,t<60000); if(D<=0) continue; float tau=0,lt=0; for(int l=0;l<7;l++){ float st=40*powf(1.75f,l); lt+=st; v3 lp=add(p,mul(SUN,lt)); tau+=dens(lp,len(lp)-RE,l<3)*st; } float S[3]; trans(p,SUN,S); float dT=expf(-D*sp); float ph=0,e=1,f=1; for(int o=0;o<4;o++){ ph+=f*expf(-tau*e)*(.72f*hg(mu,.72f*e)+.28f*hg(mu,-.22f*e)); e*=.36f; f*=.62f; } float hz=(h-CB)/(CT-CB); float pow_=1-expf(-D*260); for(int k=0;k<3;k++){ float src=20*(S[k]*ph*(.55f+.45f*pow_)*1.15f+amb[k]*.040f*(.45f+.75f*hz)); C[k]+=Tc*(1-dT)*src; } dw+=Tc*(1-dT)*t; ws+=Tc*(1-dT); Tc*=dT; } if(ws>.001f){ float A[3],Tr[3]; sky(cam,d,dw/ws,A,Tr,16); for(int k=0;k<3;k++) L[k]=L[k]*Tc+A[k]*(1-Tc)+Tr[k]*C[k]; } } }
    float*o=O+(j*W+i)*4; o[0]=L[0];o[1]=L[1];o[2]=L[2];o[3]=1; }
  float S[3]; trans(cam,SUN,S); fprintf(stderr,"sun at sea level %.3f %.3f %.3f  ambient %.4f %.4f %.4f\n",S[0],S[1],S[2],amb[0],amb[1],amb[2]); FILE*f=fopen(argv[4],"wb"); fwrite(O,16,W*H,f); fclose(f); return 0; }
