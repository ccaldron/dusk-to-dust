// Ballistic dust: every grain flies a true lunar parabola, computed in the vertex shader from its launch state.
import * as THREE from 'three';
import { U, mat, VS_HEAD } from './gfx.js';
const G = 1.625;
export class Dust {
  constructor(scene, n) {
    this.n = n; this.i = 0; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const mk = () => { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); a.setUsage(THREE.DynamicDrawUsage); return a; };
    this.a = mk(); this.b = mk(); this.c = mk(); for (let i = 0; i < n; i++) this.a.array[i * 4 + 3] = -1e4; g.setAttribute('a', this.a); g.setAttribute('b', this.b); g.setAttribute('c', this.c); g.instanceCount = n;
    this.m = new THREE.Mesh(g, mat({ name: 'dust', vs: VS_HEAD + /* glsl */`in vec3 position; in vec4 a,b,c; out vec2 v; out vec4 k; out vec3 w; void main(){ float t=uTime-a.w; float life=c.y; if(t<0.||t>life){ gl_Position=vec4(2.,2.,2.,1.); return; } vec3 P=a.xyz+b.xyz*t; P.y-=.8125*t*t; vec3 vel=b.xyz-vec3(0.,1.625*t,0.); float r=b.w*(1.+c.w*t); vec3 V=cameraPosition-P; float d=length(V); V/=d; r=max(r,d*.00085); vec3 q=vel-V*dot(vel,V); float s=length(q); vec3 X=s>.05?q/s:normalize(cross(V,vec3(0.,1.,.01))); vec3 Y=cross(V,X); float st=1.+min(s*.035/max(r,.004),5.); P+=X*position.x*r*st+Y*position.y*r; v=position.xy; w=P; float f=smoothstep(0.,.05,t)*smoothstep(life,life*.82,t)*c.z/(1.+c.w*t*1.3)/st*1.15; k=vec4(c.x,f,d,0.); f*=smoothstep(.25,1.1,d); k.y=f; gl_Position=projectionMatrix*(viewMatrix*vec4(P,1.)); }`,
      fs: /* glsl */`in vec2 v; in vec4 k; in vec3 w; void main(){ float r=dot(v,v); float a=k.y*exp(-r*3.)*(1.-r); if(a<.004) discard; vec3 V=normalize(cameraPosition-w); float t=sunTan(-w.z)+dip(w.y); vec3 L=sunDir(t); float lit=clamp((t-k.x)/.0094+.5,0.,1.); float cs=dot(-V,L); float ph=.30+1.5*pow(max(cs,0.),7.)+.35*max(-cs,0.); vec3 A=SOIL*.42; vec3 c=A*(uSunI*lit*ph*.20)+A*uEarthCol*2.2+A*uFill*3.; if(uLamp.w>0.) c+=A*lampLight(w)*.8; if(uFlash.w>0.){ vec3 l; c+=A*flashLight(w,l)*.6; } for(int i=0;i<2;i++) if(uPtC[i].r>0.){ vec3 l; c+=A*ptLight(i,w,l)*.5; } oC=vec4(finish(c),a); }`, opts: { transparent: true, depthWrite: false } }));
    this.m.frustumCulled = false; this.m.renderOrder = 200; this.m.matrixAutoUpdate = false; scene.add(this.m); this.lo = 1e9; this.hi = -1;
  }
  // H: horizon tangent at the launch spot (is it sunlit), drop: height it can fall
  put(x, y, z, vx, vy, vz, r, alpha, H, drop = 0, grow = .5) {
    const i = this.i, o = i * 4; this.i = (i + 1) % this.n; const life = Math.min(14, (vy + Math.sqrt(Math.max(0, vy * vy + 2 * G * Math.max(0, drop)))) / G + .02); this.a.array.set([x, y, z, U.uTime.value], o); this.b.array.set([vx, vy, vz, r], o); this.c.array.set([H, life, alpha, grow], o); this.lo = Math.min(this.lo, i); this.hi = Math.max(this.hi, i);
  }
  flush() { if (this.hi < 0) return; const w = this.lo === 0 && this.hi === this.n - 1; for (const a of [this.a, this.b, this.c]) { a.clearUpdateRanges(); if (!w) a.addUpdateRange(this.lo * 4, (this.hi - this.lo + 1) * 4); a.needsUpdate = true; } this.lo = 1e9; this.hi = -1; }
  clear() { for (let i = 0; i < this.n; i++) this.a.array[i * 4 + 3] = -1e4; this.lo = 0; this.hi = this.n - 1; }
}
// rocks thrown by impacts
export class Debris {
  constructor(scene, rockMesh, mat0, n = 40) { this.n = n; this.i = 0; this.l = Array.from({ length: n }, () => ({ t: 1e9 })); const g = new THREE.InstancedBufferGeometry(); g.index = rockMesh.index; for (const k of ['position', 'normal']) g.setAttribute(k, rockMesh.attributes[k]); this.a0 = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.a1 = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('a0', this.a0); g.setAttribute('a1', this.a1); g.instanceCount = 0; this.m = new THREE.Mesh(g, mat0); this.m.frustumCulled = false; this.m.matrixAutoUpdate = false; scene.add(this.m); this.land = null; }
  throw(p, v, D) { const r = this.l[this.i]; this.i = (this.i + 1) % this.n; r.p = p.clone(); r.v = v.clone(); r.D = D; r.t = 0; r.w = Math.random() * 3 - 1.5; r.y = Math.random() * 255; r.k = Math.random() * 255; r.rest = false; }
  update(dt, h) { let c = 0; for (const r of this.l) { if (r.t > 26) continue; r.t += dt; if (!r.rest) { r.v.y -= G * dt; r.p.addScaledVector(r.v, dt); r.y += r.w * 40 * dt; const g = h(r.p.x, -r.p.z, r.p.y); if (r.p.y < g && r.v.y < 0) { r.p.y = g; if (Math.abs(r.v.y) < .8) { r.rest = true; } else { this.land && this.land(r); r.v.y *= -.28; r.v.x *= .45; r.v.z *= .45; r.w *= .5; } } } const o = c++ * 4; this.a0.array.set([r.p.x, r.p.y - r.D * .12, r.p.z, r.D], o); this.a1.array.set([((r.y % 256) + 256) % 256, r.k, 0, -.1], o); } this.m.geometry.instanceCount = c; this.m.visible = c > 0; if (c) this.a0.needsUpdate = this.a1.needsUpdate = true; }
}
