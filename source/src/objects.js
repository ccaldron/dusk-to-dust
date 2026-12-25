import * as THREE from 'three';
import { U, mat, VS_HEAD, rawTex, upload } from './gfx.js';
import { loadBin } from './terrain-core.js';
export const OU = { uDet: { value: null }, uShade: { value: new THREE.Vector4(-1e3, 0, 0, .05) }, uShadeC: { value: new THREE.Vector3() }, uDust: { value: .35 }, uGround: { value: new THREE.Color(.016, .0152, .0142) }, uObjSun: { value: .27 }, uCrew: { value: new THREE.Vector4(0, .5, .85, .03) }, uEnv: { value: null }, uEnvOn: { value: 0 }, uEnvE: { value: 1 }, uFoot: { value: 0 }, uFrost: { value: 0 }, uTint: { value: 1 } };

export async function loadParts(url, onBytes, mid) {
  const raw = await loadBin(url, onBytes), dv = new DataView(raw.buffer, raw.byteOffset), jl = dv.getUint32(0, true), head = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + jl))), o = raw.byteOffset + 4 + jl, out = { extra: head.extra };
  const slice = (off, n, C) => new C(raw.buffer.slice(o + off, o + off + n * C.BYTES_PER_ELEMENT));
  for (const h of head.parts) {
    const g = new THREE.BufferGeometry(), at = {}; for (const [k, off, sz, ty] of h.attr) at[k] = slice(off, h.nv * sz, { u2: Uint16Array, i2: Int16Array, u1: Uint8Array, f4: Float32Array, i1: Int8Array }[ty]);
    const dec = (q) => { const p = new Float32Array(h.nv * 3); for (let i = 0; i < h.nv * 3; i++) p[i] = q[i] / 65535 * h.size[i % 3] + h.min[i % 3]; return p; };
    const nrm = (q) => { const n = new Int8Array(h.nv * 4); for (let i = 0; i < h.nv; i++) { let x = q[i * 2] / 32767, y = q[i * 2 + 1] / 32767, z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const a = (1 - Math.abs(y)) * (x >= 0 ? 1 : -1), b = (1 - Math.abs(x)) * (y >= 0 ? 1 : -1); x = a; y = b; } const l = 127 / Math.hypot(x, y, z); n[i * 4] = Math.round(x * l); n[i * 4 + 1] = Math.round(y * l); n[i * 4 + 2] = Math.round(z * l); } return n; };
    g.setAttribute('position', new THREE.BufferAttribute(dec(at.position), 3)); g.setAttribute('normal', new THREE.BufferAttribute(nrm(at.oct), 4, true));
    const uv = new Float32Array(h.nv * 2); for (let i = 0; i < uv.length; i++) uv[i] = at.uv[i] / 512; g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('col', new THREE.BufferAttribute(at.col, 4, true)); g.setAttribute('par', new THREE.BufferAttribute(at.par, 4, true));
    if (at.pos2) { g.setAttribute('pos2', new THREE.BufferAttribute(dec(at.pos2), 3)); g.setAttribute('nrm2', new THREE.BufferAttribute(nrm(at.oct2), 4, true)); }
    for (const k of ['wl', 'wm']) if (at[k]) g.setAttribute(k, new THREE.BufferAttribute(at[k], 4, true)); if (at.tuv) g.setAttribute('tuv', new THREE.BufferAttribute(at.tuv, 2, true)); if (at.wt) g.setAttribute('wt', new THREE.BufferAttribute(at.wt, 4, true));
    const m3 = mid && h.idx3; g.setIndex(new THREE.BufferAttribute(slice(m3 ? h.idx3 : h.idx, m3 ? h.ni3 : h.ni, h.i32 ? Uint32Array : Uint16Array), 1)); g.computeBoundingSphere(); let gs = null; if (h.idx2) { gs = new THREE.BufferGeometry(); for (const k in g.attributes) gs.setAttribute(k, g.attributes[k]); gs.setIndex(new THREE.BufferAttribute(slice(h.idx2, h.ni2, h.i32 ? Uint32Array : Uint16Array), 1)); gs.boundingSphere = g.boundingSphere; } g.userData.lite = gs; out[h.name] = { g, pivot: new THREE.Vector3(...h.pivot), h };
  }
  return out;
}
const VS = VS_HEAD + /* glsl */`in vec3 position; in vec4 normal; in vec2 uv; in vec4 col,par; out vec3 vP,vN,vO; out vec2 vUv; out vec4 vC; out vec2 vR; flat out float vD;
#ifdef INST
in mat4 iM;
#endif
#ifdef BONES
in vec4 wt; uniform mat4 uB[BONES];
#endif
#ifdef MORPH
in vec3 pos2; in vec4 nrm2; uniform float uMorph;
#endif
#ifdef WHIP
uniform vec3 uWhip;
#endif
#ifdef BAKE
in vec4 wl,wm; out vec4 vW,vM;
#endif
#ifdef TEXB
in vec2 tuv; out vec2 vT;
#endif
#ifdef SCORCH
in vec4 wt; out vec4 vW;
#endif
void main(){ vec3 p=position,n=normal.xyz;
#ifdef MORPH
 p=mix(p,pos2,uMorph); n=mix(n,nrm2.xyz,uMorph);
#endif

#ifdef BAKE
 vW=wl; vM=wm;
#endif
#ifdef TEXB
 vT=tuv;
#endif
#ifdef SCORCH
 vW=wt;
#endif
 vO=p; mat4 M=modelMatrix;
#ifdef INST
 M=M*iM;
#endif
#ifdef BONES
 mat4 B=uB[0]*wt.x+uB[1]*wt.y
 #if BONES>2
 +uB[2]*wt.z
 #endif
 #if BONES>3
 +uB[3]*wt.w
 #endif
 ; p=(B*vec4(p,1.)).xyz; n=mat3(B)*n;
#endif
#ifdef WHIP
 float b=p.y*p.y*.42; p.x+=uWhip.x*b+sin(uWhip.z*9.+p.z*14.)*.012*smoothstep(0.,.3,p.z); p.z+=uWhip.y*b;
#endif
 vec4 P=M*vec4(p,1.); vP=P.xyz; vN=normalize(mat3(M)*n); vUv=uv; vC=col; vR=par.xy; vD=floor(par.z*255.+.5); gl_Position=projectionMatrix*(viewMatrix*P); }`;
export const OBJ = /* glsl */`
in vec3 vP,vN,vO; in vec2 vUv; in vec4 vC; in vec2 vR; flat in float vD;
uniform sampler2DArray uDet; uniform vec4 uShade,uCrew; uniform vec3 uShadeC,uGround; 
#ifdef PANE
uniform float uWash;
#endif
uniform float uDust,uObjSun,uEnvOn,uFoot,uFrost,uTint,uEnvE; uniform samplerCube uEnv;
float sunOn(vec3 P){ float h=uShade.x+uShade.y*(P.x-uShadeC.x)+uShade.z*(P.z-uShadeC.z); return clamp((P.y-h)/uShade.w+.5,0.,1.); }
#ifdef PANO // a real sky to reflect
uniform sampler2D uPano;
vec3 pano(vec3 R,float l){ float el=asin(clamp(R.y,.0,1.)); vec3 e=textureLod(uPano,vec2(atan(R.x,-R.z)/6.2831853+.5,min(1.-sqrt(el/1.5707963),.9985)),l).rgb; e*=e; return .45*e/(1.006-e); }
vec3 envA(vec3 R,float rough){ return mix(uGround*1.25,pano(R,1.+rough*7.),smoothstep(-rough*.9-.02,rough*.9+.02,R.y)); }
#else
vec3 envA(vec3 R,float rough){ float h=smoothstep(-rough*.9-.02,rough*.9+.02,R.y+.015); float az=.5-.5*R.z/max(length(R.xz),.05); vec3 g=uGround*(1.5-1.0*az)*(1.-.45*smoothstep(0.,-.8,R.y)); vec3 s=uFill*1.4+uEarthCol*8.*pow(max(dot(R,uEarthDir),0.),mix(300.,3.,rough)); return mix(g,s,h); }
#endif
float ggx(float nh,float a){ float a2=a*a; float d=nh*nh*(a2-1.)+1.; return a2/(3.1416*d*d+1e-5); }
vec3 shadeObj(vec3 P,vec3 N,vec3 V,vec3 A,float rough,float metal,float ao,float self){
  float t=sunTan(-P.z)+dip(P.y); vec3 L=sunDir(t); float nl=dot(N,L); float v=self*sunOn(P); vec3 F0=mix(vec3(.04),A,metal); vec3 Dc=A*(1.-metal); vec3 c=vec3(0.); float a=max(rough*rough,.02); float nv=max(dot(N,V),.05);
  if(nl>0.&&v>0.){ vec3 H=normalize(L+V); float nh=max(dot(N,H),0.); vec3 F=F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.); float vis=.25/(mix(nl,1.,a*.5)*mix(nv,1.,a*.5)); c+=(Dc+min(F*ggx(nh,a)*vis*3.1416,vec3(30.)))*nl*v*uObjSun*uSunI*uSunC; }
  vec3 up=uGround*(.55-.55*N.y)+uFill*2.2*(.5+.5*N.y); vec3 cr=normalize(uCrew.xyz); c+=Dc*ao*(up+vec3(1.,.97,.92)*uCrew.w*max(dot(N,cr)*.8+.2,0.));
  vec3 ec=uEarthCol*2.4; float el=max(dot(N,uEarthDir),0.); c+=(Dc+F0*pow(max(dot(normalize(uEarthDir+V),N),0.),mix(200.,6.,rough))*2.)*ec*el*mix(ao,1.,.4);
  vec3 R=reflect(-V,N); vec3 Fr=F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-nv,5.); c+=Fr*envA(R,rough)*ao*(1.+.6*metal);
  if(uLamp.w>0.){ vec3 l=lampLight(P)*.45; vec3 ld=lampDir(P); c+=(Dc+F0*.3)*l*max(dot(N,ld),0.); }
  if(uFlash.w>0.){ vec3 l,f=flashLight(P,l); c+=(Dc+F0)*f*max(dot(N,l),0.)*.6; }
  for(int i=0;i<2;i++) if(uPtC[i].r>0.){ vec3 l,f=ptLight(i,P,l); float d=max(dot(N,l)*.92+.08,0.); vec3 h=normalize(l+V); c+=(Dc*.5+F0*min(ggx(max(dot(N,h),0.),max(a,.05)),6.)*.35)*f*d*mix(ao,1.,.5); }
  return c; }
#ifdef CAB
uniform vec3 uWc[6],uWn[5],uWx[5],uWy[5],uSL,uSC,uAm; uniform vec4 uWp[5]; 
float winMask(int i,vec3 P,vec3 R,float s){ float d=dot(R,uWn[i]); if(d<.02) return 0.; float t=dot(uWp[i].xyz-P,uWn[i])/d; if(t<0.) return 0.; vec3 q=P+R*t-uWp[i].xyz; vec2 a=abs(vec2(dot(q,uWx[i]),dot(q,uWy[i])))-.70; float e=s*t*3.5+.004; return smoothstep(e,-e,length(max(a,0.))+min(max(a.x,a.y),0.)-.30); }
#ifdef BAKE
in vec4 vW,vM;
#endif
vec3 shadeCab(vec3 P,vec3 N,vec3 V,vec3 A,float rough,float metal,float ao){ vec3 F0=mix(vec3(.04),A,metal),Dc=A*(1.-metal*.92),E=uAm*ao; float vis[5]; float a=max(rough*rough,.02),nv=max(dot(N,V),.05);
 #ifdef BAKE
 vec4 w=vW*vW*.6; vec2 m=vM.xy*vM.xy*.6; vec3 g=normalize(vN); if(!gl_FrontFacing) g=-g; 
 #define BK(i,f) { vec3 l=normalize(uWp[i].xyz-P); E+=uWc[i]*(f)*clamp(1.+1.1*(dot(N,l)-dot(g,l)),0.,2.4); vis[i]=smoothstep(.0012,.010,f); }
 BK(0,w.x) BK(1,w.y) BK(2,w.z) BK(3,w.w) BK(4,m.x) E+=uWc[5]*m.y;
 #else
 for(int i=0;i<5;i++){ vec3 L=uWp[i].xyz-P; float r2=dot(L,L); L*=inversesqrt(r2); float f=max(dot(N,L)*.85+.15,0.)*max(dot(L,uWn[i]),0.)*uWp[i].w/(3.1416*(r2+uWp[i].w*.3)); E+=uWc[i]*f*(.35+.65*ao); vis[i]=1.; } { vec3 L=vec3(P.x*.8,1.45,-.62)-P; float r2=dot(L,L); E+=uWc[5]*max(dot(N,L*inversesqrt(r2))*.8+.2,0.)*.055/(3.1416*(r2+.16))*(.3+.7*ao); }
 #endif
 vec3 c=Dc*E,R=reflect(-V,N),Fr=F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-nv,5.),e=(uAm*1.6+E*.8)*ao; if(rough<.66) for(int i=0;i<5;i++) e+=uWc[i]*winMask(i,P,R,.015+rough*rough*1.1)*vis[i]*(.4+.6*ao); c+=Fr*e;
 if(uSC.r>.0005){ float nl=dot(N,uSL); if(nl>0.){ float m=0.; for(int i=0;i<5;i++) m+=winMask(i,P,uSL,.0085)*vis[i]; if(m>0.){ vec3 H=normalize(uSL+V); float nh=max(dot(N,H),0.); c+=(Dc*.3183+(F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.))*min(ggx(nh,a)*.25,8.))*nl*m*uSC; } } }
 return c; }
#define shadeObj(P,N,V,A,r,m,ao,s) shadeCab(P,N,V,A,r,m,ao)
#endif
vec3 bump(vec3 N,vec2 s){ vec3 a=dFdx(vP),b=dFdy(vP); vec2 u=dFdx(vUv),v=dFdy(vUv); vec3 b2=cross(b,N),a2=cross(N,a); vec3 T=b2*u.x+a2*v.x,B=b2*u.y+a2*v.y; float i=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12)); return normalize(N-(T*s.x+B*s.y)*i); }
`;
const FS = OBJ + /* glsl */`
#ifdef SCORCH
in vec4 vW;
#endif
#ifdef FACE
uniform sampler2D uFace; uniform vec4 uFaceR; uniform float uGlow;
#endif
#ifdef TEXB
uniform sampler2D uTb; uniform vec3 uTg; in vec2 vT;
#endif
#ifdef SKIN
uniform sampler2D uSkA,uSkN; uniform mat4 modelMatrix;
#endif
void main(){ vec3 V=cameraPosition-vP; float dist=length(V); V/=dist; vec3 N=normalize(vN); 
 #ifdef TWO
 if(!gl_FrontFacing) N=-N;
 #endif
 vec3 A=vC.rgb*vC.rgb; float rough=vR.x,metal=vR.y,ao=vC.a; float dL=vD; vec2 dU=vUv; 
 #ifdef NOPK // the backpacks stayed on the ship
 if(vO.z>.165&&vO.y>-.06||vO.z>.150&&vO.y>.02&&abs(vO.x)<.25) discard;
 #endif
 #ifdef SCORCH
 if(vW.a>.5) A=vW.rgb*vW.rgb;
 #endif
 #ifdef TORSO
 if(vO.y<.10&&vO.z<.05||vO.z<-.30&&vO.y<.20) discard;
 #endif
 #ifdef SKIN
 if(vD>8.5){ // painted hull: one unwrapped picture for brightness, roughness, metal, relief and cut-outs
  float az=atan(vO.z,vO.x),bk=step(1.7453293,abs(az)); float m=mix(az,sign(az)*3.4906585-az,bk); vec2 su=vec2(.5-m/3.4906585,(2.8-vO.y)/10.2); vec4 q=texture(uSkN,su); if(q.b<.5) discard; vec4 p=texture(uSkA,su); vec2 e=q.xy*2.-1.,g=.35*e/(1.004-abs(e)); float ca=cos(az),sa=sin(az),cn=step(.36,vO.y)*step(vO.y,2.56);
  vec3 Tu=vec3(sa,0.,-ca)*(1.-2.*bk),Tv=mix(vec3(0.,-1.,0.),vec3(.544*ca,-.839,.544*sa),cn); N=normalize(N-mat3(modelMatrix)*(Tu*g.x+Tv*g.y)*(1.-smoothstep(8.,30.,dist)*.6)); A=vec3(1.,.988,.965)*p.r*p.r; rough=p.g; metal=p.b; dL=mix(2.,3.,cn); dU=vUv*mix(3.,2.2,cn); }
 #endif
 #ifdef GLASS // the glass over a dial: nothing but what it reflects
 { if(dot(N,V)<0.) N=-N; float nv=max(dot(N,V),0.); vec3 R=reflect(-V,N),e=uAm*.5; for(int i=0;i<5;i++) e+=uWc[i]*winMask(i,vP,R,.02); if(uSC.r>.0005){ for(int i=0;i<5;i++) e+=uSC*winMask(i,vP,uSL,.01)*(pow(max(dot(R,uSL),0.),700.)*24.); } oC=vec4(finish(e*(.045+.9*pow(1.-nv,5.)))-.02,1.); return; }
 #endif
 #ifdef PANE // window glass: soot that bakes on, fingerprints, and water later
 { float r=length(vUv),k=vC.r*vC.r; vec4 n=texture(uDet,vec3(vUv*.33+k*3.1,8.)),m=texture(uDet,vec3(vUv*vec2(1.1,.22)+k*5.7,8.)); float e=max(abs(vUv.x),abs(vUv.y)); float s=uDust*(smoothstep(.45,1.1,e)*(.55+.5*n.r)+smoothstep(.45,.85,m.g*.6+n.b*.5)*.45+.10*n.g); float a=clamp(s*.8,0.,.88); vec3 c=vec3(.020,.012,.007)*(1.+uAm*20.); int w=int(k*5.); vec3 L=uWc[w>4?4:w]; c+=L*vec3(.10,.065,.04); float nv=abs(dot(N,V)); vec3 R=reflect(-V,dot(N,V)<0.?-N:N); a+=.03+.25*pow(1.-nv,5.); c+=uAm*.3; a=clamp(a,0.,.92); if(uWash>.004){ vec2 s=vUv*vec2(.30,.24)+k*2.7; vec4 p=texture(uDet,vec3(s+vec2(.03*sin(uTime*1.7),uTime*.21),8.)),q=texture(uDet,vec3(s*2.9+vec2(p.r*.22,uTime*.52),8.)); float lv=uWash*2.35-.75+(p.g-.5)*1.1-vUv.y*.30*(1.-uWash); float w=smoothstep(-.05,.10,lv),edge=w*smoothstep(.42,.05,lv); vec4 z=texture(uDet,vec3(s*8.3+vec2(q.r*.10,uTime*.95),8.)); float fo=q.g*.42+p.r*.28+z.g*.38; float foam=clamp(smoothstep(.50,.92,fo+uWash*.10)*.75+edge*.45+smoothstep(.66,.80,z.b*.6+q.b*.45)*.35,0.,1.); float deepn=.42+.58*smoothstep(-1.2,1.1,vUv.y+p.b-.5); vec3 body=L*vec3(.045,.34,.33)*deepn*(.7+.7*q.r)+vec3(.001,.010,.011); vec3 wc=mix(body,L*vec3(.62,.80,.80)*(.6+.5*z.r),foam); float wa=w*(.55+.45*smoothstep(.2,.9,uWash)+.4*foam); float dr=smoothstep(.80,.88,texture(uDet,vec3(vUv*1.7+k,8.)).b*.7+q.b*.4)*(1.-w)*.5; wc+=dr*L*.6; wa=clamp(max(wa,dr),0.,1.); c=mix(c,wc,wa); a=mix(a,max(a,.985),wa); } oC=vec4(finish(c),a); return; }
 #endif
 #if defined(VISOR)&&defined(CAB)
 { if(dot(N,V)<0.) N=-N; float nv=max(dot(N,V),0.); vec3 R=reflect(-V,N); vec3 e=uAm*(1.2+.8*R.y); for(int i=0;i<5;i++) e+=uWc[i]*winMask(i,vP,R,.02); { vec3 q=vec3(0.,1.30,-.66)-vP; float t=q.z/min(R.z,-.02); vec2 p=vP.xy+R.xy*t; if(R.z<-.02){ float k=smoothstep(.26,.22,abs(p.y-1.24))*smoothstep(1.10,1.0,abs(p.x-.25)); e=mix(e,uAm*.8+uWc[5]*.030,k*.8); vec2 g=fract(vec2(p.x*17.,p.y*13.)); e+=k*uTint*vec3(.9,.8,.5)*step(.985,fract(sin(dot(floor(vec2(p.x*17.,p.y*13.)),vec2(12.99,78.23)))*43758.5))*step(length(g-.5),.3)*.02/max(uExp,1.); } } vec3 g=mix(vec3(.95,.60,.22),vec3(1.,.86,.62),pow(1.-nv,3.)); vec3 c=e*g*(.75+.6*pow(1.-nv,3.)); if(uSC.r>.0005){ float m=0.; for(int i=0;i<5;i++) m+=winMask(i,vP,uSL,.01); float s=max(dot(R,uSL),0.); c+=g*uSC*m*(pow(s,900.)*20.+pow(s,60.)*.25+.02*max(dot(N,uSL),0.)); } oC=vec4(finish(c),1.); return; }
 #elif defined(VISOR)
 { if(dot(N,V)<0.) N=-N; float nv=max(dot(N,V),0.); vec3 R=reflect(-V,N); vec3 e=envA(R,.03); if(uEnvOn>.5){ vec4 q=textureLod(uEnv,R,0.); vec3 x=q.rgb*q.rgb/uEnvE; e=uEnvOn>1.5?mix(e,x,q.a):x; } vec3 g=mix(vec3(.95,.60,.22),vec3(1.,.86,.62),pow(1.-nv,3.)); float t=sunTan(-vP.z)+dip(vP.y); vec3 L=sunDir(t); float v=sunOn(vP)*roverShade(vP,.004); float s=max(dot(R,L),0.); vec3 c=e*g*(.75+.6*pow(1.-nv,3.)); c+=g*uObjSun*uSunI*uSunC*v*(pow(s,900.)*60.+pow(s,60.)*.9+.05*max(dot(N,L),0.)); vec4 n=texture(uDet,vec3(vO.xy*4.,8.)); float du=clamp(uDust*(n.g*1.8-.55)+uDust*.25*smoothstep(.0,-.15,vO.y-.70),0.,.6); c=mix(c,SOIL*.10*(uObjSun*uSunI*v*max(dot(N,L),0.)+uGround*.6),du); if(uLamp.w>0.) c+=g*.02*lampLight(vP); oC=vec4(finish(c),1.); return; }
 #endif
 #ifdef FACE
 vec2 fu=vUv*uFaceR.xy+uFaceR.zw;
 #ifdef PATCH
 fu=vec2((atan(vO.y,vO.x)+.10)/.90,(vO.z+.106)/.046); if(fu.x<0.||fu.y<0.||fu.x>1.||fu.y>1.) discard;
 #endif
 vec3 f=texture(uFace,fu).rgb; vec3 E=f*f*smoothstep(.45,.9,max(f.r,f.g))*uGlow; A=f*f; rough=.5; metal=0.;
 vec3 c=shadeObj(vP,N,V,A,rough,metal,ao,roverShade(vP,.004))+E*vec3(.45,1.,.75); oC=vec4(finish(c),1.);
 #else
 vec4 d=texture(uDet,vec3(dU,dL)); 
 #ifdef SKIN
 if(vD>8.5&&dL<2.5) d=mix(vec4(.5),d,.28);
 #endif

 #ifdef TEXB
 vec3 tb=texture(uTb,vT).rgb; vec3 glow=tb*tb*smoothstep(.62,.95,max(tb.r,max(tb.g,tb.b)))*uTg; A=tb*tb; d.b=mix(d.b,.5,.5);
 #endif
 #ifdef MESHA
 float cov=d.a; cov=(cov-.5)/max(fwidth(cov),.0001)+.5; cov=mix(clamp(cov,0.,1.),.62,smoothstep(.10,.35,length(fwidth(vUv))*6.)); if(cov<.04) discard; 
 #else
 float cov=1.; rough=clamp(rough+(d.a-.5)*1.1,.06,1.);
 #endif
 float fade=(1.-smoothstep(4.,16.,dist)*.8)*(vD>3.5&&vD<4.5?.55:1.); N=bump(N,(d.xy-.5)*2.*fade); A*=clamp(.35+1.3*d.b,.0,1.6);
 if(vD>3.5&&vD<4.5&&dist<3.5){ vec4 w=texture(uDet,vec3(vUv*4.6,1.)); float k=1.-smoothstep(1.2,3.5,dist); N=bump(N,(w.xy-.5)*1.5*k); A*=mix(1.,.62+.76*w.b,k); }
 #ifdef STRIPE
 { float e=fwidth(vO.z)+1e-5; float m=smoothstep(-.205-e,-.205+e,vO.z)*(1.-smoothstep(-.175-e,-.175+e,vO.z)); A=mix(A,A*vec3(.72,.055,.055),m); }
 #endif
 vec4 n=texture(uDet,vec3(vO.xz*.9+vO.y*vec2(.61,.37),8.)); float low=1.-smoothstep(.1,1.5,vP.y-uFoot); float du=clamp(uDust*(.35+1.5*smoothstep(-.1,.85,N.y)+1.3*low)*(.35+1.5*n.r*n.g*2.)+ (1.-ao)*.25*uDust-.06,0.,.93);
 A=mix(A,SOIL*.105,du); rough=mix(rough,1.,du); metal*=1.-du; if(uFrost>0.){ float fr=uFrost*smoothstep(.25,.75,n.g*.7+n.b*.5); A=mix(A,vec3(.55,.6,.66),fr*.55); rough=mix(rough,.6,fr); }
 vec3 c=shadeObj(vP,N,V,A*uTint,rough,metal,ao,roverShade(vP+normalize(vN)*.014,.004));
 #ifdef GOLD
 { vec3 R=reflect(-V,N); float nv=max(dot(N,V),0.); c=envA(R,.05)*mix(vec3(.95,.60,.22),vec3(1.,.86,.62),pow(1.-nv,3.))+vec3(1.,.8,.5)*uObjSun*uSunC*pow(max(dot(R,sunDir(sunTan(-vP.z))),0.),700.)*40.; }
 #endif
 #ifdef HAZE
 { vec3 e=pano(normalize(vec3(-V.x,.012,-V.z)),3.); c=mix(c,e,1.-exp(-dist*3.2e-4)); if(vR.x>.99&&vC.r>.95) c+=vec3(1.,.55,.20)*1.4; }
 #endif
 #ifdef SCORCH
 if(vC.r<.09&&vR.x>.97) c*=.03;
 #endif
 #ifdef TEXB
 c+=glow;
 #endif
 #ifdef FLESH // light that goes in one side of a nose and comes out pink
 if(abs(vR.x-.46)<.008&&vR.y<.1){ float nl=dot(normalize(vN),sunDir(sunTan(-vP.z))),w=max((nl+.42)/1.42,0.)-max(nl,0.); c+=A*vec3(1.,.36,.17)*w*uObjSun*uSunI*uSunC*.34*roverShade(vP+normalize(vN)*.03,.012); }
 #endif
 oC=vec4(finish(c),cov);
 #endif
}`;
export function objMat(defs = {}, uniforms = {}, opts = {}) { return mat({ name: 'obj ' + Object.keys(defs).join('+'), vs: VS, fs: FS, defines: defs, uniforms: { ...OU, ...uniforms }, opts }); }
const D_VS = VS_HEAD + VS.slice(VS_HEAD.length).replace('gl_Position=projectionMatrix*(viewMatrix*P);', 'gl_Position=projectionMatrix*(viewMatrix*P);');
export function depthMat(defs = {}, uniforms = {}) { return mat({ name: 'depth ' + Object.keys(defs).join('+'), vs: D_VS, fs: 'void main(){ oC=vec4(1.); }', defines: defs, uniforms: { ...uniforms }, opts: { side: THREE.DoubleSide, colorWrite: false } }); }

export async function loadDetail(renderer, base) {
  const N = 512, L = 9, get = async f => { const r = await fetch(base + f), b = await createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); const c = document.createElement('canvas'); c.width = N; c.height = N * L; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, 0); return x.getImageData(0, 0, N, N * L).data; };
  const [rgb, a] = await Promise.all([get('detail_rgb.webp'), get('detail_a.webp')]); for (let i = 0; i < a.length; i += 4) rgb[i + 3] = a[i];
  const gl = renderer.getContext(), t = rawTex(renderer, { array: true, w: N, h: N, layers: L, ifmt: 'RGBA8', fmt: 'RGBA', type: 'UNSIGNED_BYTE', levels: 10, wrap: 'REPEAT', aniso: 4 });
  for (let l = 0; l < L; l++) upload(renderer, t, new Uint8Array(rgb.buffer, l * N * N * 4, N * N * 4), 0, l); renderer.state.bindTexture(gl.TEXTURE_2D_ARRAY, t.userData.gl); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); OU.uDet.value = t; return t;
}

// one tight sun-aligned shadow map that follows the crew and vehicle
export class SunShadow {
  constructor(renderer, size) {
    this.r = renderer; this.size = size; const dt = new THREE.DepthTexture(size, size, THREE.UnsignedIntType); dt.compareFunction = THREE.LessEqualCompare; dt.minFilter = dt.magFilter = THREE.LinearFilter; this.rt = new THREE.WebGLRenderTarget(size, size, { depthTexture: dt, depthBuffer: true, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); U.uShMap.value = dt; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 10); this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.items = [];
    this.bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  }
  add(src, material, always) { const m = new THREE.Mesh(src.geometry.userData.lite || src.userData.lite || src.geometry, material); m.matrixAutoUpdate = false; m.matrixWorldAutoUpdate = false; m.frustumCulled = false; this.scene.add(m); this.items.push([src, m, always]); return m; }
  // between renders the vehicle has moved but its shadow, seen from the vehicle, has not: carry the last map along
  carry(base) { U.uShMat.value.copy(this.m0).multiply(this.b0).multiply(this.bi.copy(base).invert()); U.uShOn.value = 1; }
  from(base) { (this.b0 = this.b0 || new THREE.Matrix4()).copy(base); this.bi = this.bi || new THREE.Matrix4(); }
  render(center, e, R = 2.3, D = 4) {
    const r = this.r, dir = new THREE.Vector3(0, Math.sin(e), -Math.cos(e)); const c = this.cam; c.left = c.bottom = -R; c.right = c.top = R; c.near = 0; c.far = D * 2; c.position.copy(center).addScaledVector(dir, D); c.up.set(0, 1, 0); c.lookAt(center); c.updateMatrixWorld(); c.updateProjectionMatrix();
    for (const [s, m, a] of this.items) { m.matrixWorld.copy(s.matrixWorld); let v = s.visible, p = s.parent; while (v && p) { v = p.visible; p = p.parent; } m.visible = !s.userData.noShadow && (a || v); }
    const xr = r.xr.enabled, tgt = r.getRenderTarget(); r.xr.enabled = false; r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, c); r.setRenderTarget(tgt); r.xr.enabled = xr;
    U.uShMat.value.copy(this.bias).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse); U.uShOn.value = 1; (this.m0 = this.m0 || new THREE.Matrix4()).copy(U.uShMat.value);
  }
}
