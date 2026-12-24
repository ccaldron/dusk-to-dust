// Shared helpers for the lunar terrain generator.
#pragma once
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
static inline float clampf(float x,float a,float b){return x<a?a:(x>b?b:x);}
static inline float sstep(float a,float b,float x){float t=clampf((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline uint32_t h32(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline uint32_t hash2(int x,int y,uint32_t s){return h32((uint32_t)x*0x9E3779B1u ^ h32((uint32_t)y*0x85EBCA77u ^ s));}
typedef struct {uint64_t s;} Rng;
static inline uint32_t rnd32(Rng*r){r->s=r->s*6364136223846793005ULL+1442695040888963407ULL;uint32_t x=((r->s>>18u)^r->s)>>27u;uint32_t rot=r->s>>59u;return (x>>rot)|(x<<((-rot)&31));}
static inline float rnd(Rng*r){return (rnd32(r)>>8)*(1.0f/16777216.0f);}
static inline float gradd(uint32_t h,float x,float y){float a=(h&1023)*(2*(float)M_PI/1024);return cosf(a)*x+sinf(a)*y;}
// gradient noise with optional wrap period (0 = none)
static inline float gnoisep(float x,float y,uint32_t seed,int per){
  int xi=(int)floorf(x),yi=(int)floorf(y);float fx=x-xi,fy=y-yi;
  int x0=xi,x1=xi+1,y0=yi,y1=yi+1;
  if(per){x0=((x0%per)+per)%per;x1=((x1%per)+per)%per;y0=((y0%per)+per)%per;y1=((y1%per)+per)%per;}
  float u=fx*fx*fx*(fx*(fx*6-15)+10),v=fy*fy*fy*(fy*(fy*6-15)+10);
  float a=gradd(hash2(x0,y0,seed),fx,fy),b=gradd(hash2(x1,y0,seed),fx-1,fy);
  float c=gradd(hash2(x0,y1,seed),fx,fy-1),d=gradd(hash2(x1,y1,seed),fx-1,fy-1);
  return 1.45f*mixf(mixf(a,b,u),mixf(c,d,u),v);
}
static inline float gnoise(float x,float y,uint32_t seed){return gnoisep(x,y,seed,0);}
static inline float fbm(float x,float y,int oct,float gain,uint32_t seed){float s=0,a=1;for(int i=0;i<oct;i++){s+=a*gnoise(x,y,seed+i*101);x=x*2.03f+17.3f;y=y*2.03f-9.1f;a*=gain;}return s;}
static inline float fbmp(float x,float y,int oct,float gain,uint32_t seed,int per){float s=0,a=1;for(int i=0;i<oct;i++){s+=a*gnoisep(x,y,seed+i*101,per);x*=2;y*=2;per*=2;a*=gain;}return s;}
// crater cross-section. r = distance / radius. depth d, rim height hr, g = degradation 0 fresh .. 1 old
static inline float crater(float r,float d,float hr,float g){
  if(r>3.2f) return 0;
  float fresh, old;
  if(r<1){ float rr=r*r; fresh=-d+(d+hr)*rr*(0.62f+0.38f*rr); }
  else { float q=1/(r*r*r); fresh=hr*q; }
  old=-d*expf(-r*r*1.9f)+hr*0.9f*expf(-(r-1.12f)*(r-1.12f)*4.2f);
  float v=mixf(fresh,old,g);
  return v*(1-sstep(2.2f,3.2f,r));
}
