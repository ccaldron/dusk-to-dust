// On foot. A man in a suit weighs sixty pounds here but still has three hundred pounds of him to stop, so nobody walks: they lope.
import * as THREE from 'three';
import { objMat, depthMat } from './objects.js';
import { basis } from './crew.js';
import { mat, VS_HEAD } from './gfx.js';
import { GROUND } from './terrain.js';
import { rockTop } from './terrain-core.js';
const GM = 1.625, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), M4 = () => new THREE.Matrix4(), clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const t1 = V(), t2 = V(), t3 = V(), t4 = V(), t5 = V(), m1 = M4(), m2 = M4(), q1 = new THREE.Quaternion(), UP = V(0, 1, 0), FWD = V(0, 0, -1);
export const HIP = .948; // hips above the soles
export class Legs { // standing torso, two skinned legs and boots, worn by an Astronaut in place of the seated half
  constructor(parts, man, mats, shadow, player) {
    const X = parts.extra; this.man = man; this.u = X.thigh; this.f = X.shin; this.an = X.ankle; const g = this.g = new THREE.Group(); man.g.add(g); g.visible = false; const add = (geo, m, p = g) => { const q = new THREE.Mesh(geo, m); q.frustumCulled = false; p.add(q); return q; };
    this.torso = add(parts.stand.g, mats.solid); if (player) man.trimNeck(this.torso); shadow && shadow.add(this.torso, mats.depth);
    this.L = [-1, 1].map(side => { const B = [M4(), M4()], ub = { uB: { value: B } }, s = new THREE.Group(); s.scale.x = side; g.add(s); const leg = add(parts.leg.g, objMat({ BONES: 2 }, ub), s), boot = add(parts.boot.g, mats.solid, s); boot.matrixAutoUpdate = false; if (shadow) { shadow.add(leg, depthMat({ BONES: 2 }, ub)); shadow.add(boot, mats.depth); } return { side, B, leg, boot, S: V(...X.hip) }; });
  }
  stand(on) { this.g.visible = on; this.man.body.visible = !on; }
  // ankle target and boot angles in the wearer's own frame
  set(i, x, y, z, pitch, yaw = 0) {
    const l = this.L[i], S = l.S, A = t1.set(x * l.side, y, z), d = t2.subVectors(A, S); let L = d.length(); const mx = (this.u + this.f) * .998; if (L > mx) { d.multiplyScalar(mx / L); A.copy(S).add(d); L = mx; } L = Math.max(L, .3); d.normalize(); const u = this.u, f = this.f, c = clamp((u * u + L * L - f * f) / (2 * u * L), -1, 1), h = u * Math.sqrt(1 - c * c), pole = t3.set(.10, .15, -1).addScaledVector(d, -t3.dot(d)).normalize(), E = t4.copy(S).addScaledVector(d, u * c).addScaledVector(pole, h);
    basis(l.B[0], V().subVectors(E, S), FWD, S); basis(l.B[1], V().subVectors(A, E), FWD, E).multiply(m1.makeTranslation(0, 0, this.u)); l.boot.matrix.makeRotationFromEuler(new THREE.Euler(pitch, yaw * l.side, 0, 'YXZ')); t5.set(0, -this.an, 0).applyMatrix4(l.boot.matrix); l.boot.matrix.setPosition(A.x + t5.x, A.y + t5.y, A.z + t5.z); l.boot.matrixWorldNeedsUpdate = true;
  }
}
export class Walker {
  constructor(o) { Object.assign(this, o); this.p = V(); this.v = V(); this.vy = 0; this.yaw = 0; this.air = false; this.ph = 0; this.hop = 0; this.dip = 0; this.y = 0; this.airT = 0; this.feet = [0, 1].map(() => ({ down: true, x: 0, s: 0 })); this.lean = 0; this.sp = 0; this.dir = V(0, 0, -1); this.solids = this.solids || []; this.top = 2.5; this.slope = 0; this.grade = V(); this.load = 0; this.onStep = this.onStep || null; this.slide = 0; this.stuckT = 0; }
  place(x, s, yaw) { this.yaw = yaw; this.v.set(0, 0, 0); this.vy = 0; this.air = false; this.p.set(x, 0, -s); this.p.y = this.y = this.floor(x, s, 1e4); this.hop = this.dip = 0; this.airT = 0; return this; }
  floor(x, s, y) { let h = this.height(x, s, y); this.under = null; const L = this.rocks ? this.rocks.lists(x, s) : []; for (const l of L) for (const r of l) { if (r.D < .22 || r.soft) continue; const d2 = ((x - r.x) ** 2 + (s - r.s) ** 2) / (r.D * r.D * .25); if (d2 >= 1) continue; const g = r.y + rockTop(r.D, r.k) * .92 * Math.sqrt(1 - d2); if (g > h && g < y + .42) { h = g; this.under = r; } } return h; }
  // wx, wz: wanted velocity over the ground
  step(dt, wx, wz, jump, jv = 1.80) {
    const p = this.p, v = this.v, s = -p.z; this.landed = 0; this.pushed = null;
    { const e = .55, h = this.height; this.grade.set((h(p.x + e, s, p.y) - h(p.x - e, s, p.y)) / (2 * e), 0, -(h(p.x, s + e, p.y) - h(p.x, s - e, p.y)) / (2 * e)); this.slope = Math.hypot(this.grade.x, this.grade.z); }
    const G = this.grade, sl = this.slope, wl = Math.hypot(wx, wz); if (wl > .01 && sl > .05) { const up = (wx * G.x + wz * G.z) / (wl * 1); const k = up > 0 ? 1 / (1 + 2.1 * up + 4 * Math.max(0, up - .35)) : 1 / (1 + .5 * -up); wx *= k; wz *= k; }
    if (!this.air) {
      const ax = wx - v.x, az = wz - v.z, a = Math.hypot(ax, az), lim = (wl > .05 ? 3.0 : 3.6) / (1 + this.load * .5) * dt; const k = this.pull ? 0 : a > lim ? lim / a : 1; v.x += ax * k; v.z += az * k;
      if (this.pull) { const q = 1 - Math.exp(-dt * 5); v.x += (this.pull.x + (wl > .1 ? wx * .15 : 0) - v.x) * q; v.z += (this.pull.z + (wl > .1 ? wz * .15 : 0) - v.z) * q; } const loose = this.pull ? 0 : clamp((sl - .60) / .25, 0, 1) * (this.rope ? .22 : 1); this.slide = damp(this.slide, loose, 4, dt); if (loose > 0) { v.x -= G.x / sl * GM * .75 * loose * dt * 1.6; v.z -= G.z / sl * GM * .75 * loose * dt * 1.6; }
      if (jump) { this.vy = jv / (1 + this.load * .45); this.air = true; this.airT = 0; this.y0 = p.y; this.jumped = true; }
    } else { const c = .9 * dt; v.x += clamp(wx - v.x, -c, c); v.z += clamp(wz - v.z, -c, c); this.vy -= GM * dt; this.airT += dt; }
    p.x += v.x * dt; p.z += v.z * dt; this.collide(dt);
    const g = this.floor(p.x, -p.z, p.y); if (this.air) { p.y += this.vy * dt; if (p.y <= g && this.vy <= 0) { this.landed = -this.vy; this.air = false; p.y = g; this.dip = Math.min(.20, .05 + this.landed * .085); this.dipT = 0; this.vy = 0; this.jumped = false; this.lastAir = this.airT; this.airT = 0; const k = .55; v.x *= k; v.z *= k; } }
    else { const drop = p.y - g; if (drop > .22 + .30 * this.sp * dt * 60 * .05 && drop > .3) { this.air = true; this.vy = 0; this.airT = 0; } else p.y = g; }
    this.y = this.air ? p.y : Math.abs(p.y - this.y) > 1.2 ? p.y : damp(this.y, p.y, 13, dt); if (this.air) this.y = p.y; this.sp = Math.hypot(v.x, v.z); if (this.sp > .05) this.dir.set(v.x / this.sp, 0, v.z / this.sp);
  }
  collide() {
    const p = this.p, s = -p.z, out = (x, s0, r) => { const dx = p.x - x, dz = p.z + s0, d = Math.hypot(dx, dz); if (d >= r || d < 1e-4) return false; const nx = dx / d, nz = dz / d; p.x = x + nx * r; p.z = -s0 + nz * r; const vn = this.v.x * nx + this.v.z * nz; if (vn < 0) { this.v.x -= vn * nx; this.v.z -= vn * nz; } return true; };
    if (this.rocks) for (const l of this.rocks.lists(p.x, s)) for (const r of l) { if (r.D < .5 || r.soft) continue; const top = r.y + rockTop(r.D, r.k); if (top < p.y + .42 && r.k !== 0) continue; if (r.k === 0 && r.walk) continue; if (out(r.x, r.s, r.D * (r.k === 0 ? .5 : .44) + .26)) this.pushed = r; }
    for (const c of this.solids) { if (c.off && c.off()) continue; if (p.y > c.y + c.h) continue; if (out(c.x, c.s, c.r + .26)) this.pushed = c; }
  }
  // legs, bounce and lean for this instant. M: where the wearer's hips go, P (out): matrix for the group his body hangs in
  gait(dt, legs, off, yaw = this.yaw, soft = 1) {
    const v = this.sp, turn = Math.abs(yaw - (this.lyaw === undefined ? yaw : this.lyaw)) / Math.max(dt, 1e-3); this.lyaw = yaw; const ve = Math.max(v, Math.min(.35, turn * .16)); const L = .8 + 1.35 * ve, d = Math.min(.64, .72 / L), mv = ss(.04, .3, ve); if (!this.air && ve > .04) this.ph += ve * dt / L; if (ve < .05) { const f = this.ph * 2, n = Math.round(f); this.ph += (n - f) * .5 * Math.min(1, dt * 3); }
    const p2 = (this.ph * 2) % 1, c = Math.min(1, 2 * d), T = L / Math.max(.3, ve) / 2, tf = Math.max(0, (1 - c) * T), hop = p2 > c && c < 1 ? .5 * GM * ((p2 - c) * T) * (tf - (p2 - c) * T) : -.028 * Math.sin(Math.PI * Math.min(1, p2 / Math.max(.1, c))); this.hop = damp(this.hop, this.air ? 0 : hop * mv, 26, dt);
    if (this.dip) { this.dipT += dt; const u = this.dipT; this.dipY = -this.dip * Math.sin(Math.min(1, u / .75) * Math.PI) * Math.exp(-u * 1.2); if (u > .75) { this.dip = 0; this.dipY = 0; } } else this.dipY = 0;
    const stoop = this.stoop || 0, hip = HIP - .012 - .030 * mv + this.dipY - stoop * .30 - .05 * this.slide; this.lean = damp(this.lean, clamp(.055 * v + (this.air ? .03 : 0) + stoop * .55 + .10 * this.load, 0, .8), 5, dt); this.eyeY = this.y + this.hop * soft + this.dipY * soft + (HIP - .02) - stoop * .28;
    const Y = this.y + this.hop + hip, cs = Math.cos(yaw), sn = Math.sin(yaw); // heading (sin, -cos)
    const P = this.M = this.M || M4(), sway = .012 * Math.sin(this.ph * 6.2832) * mv; P.makeRotationFromEuler(new THREE.Euler(-this.lean * (off.noLean ? .25 : 1), -yaw, sway * (off.noLean ? 0 : 1), 'YXZ')).setPosition(this.p.x, Y, this.p.z); m2.copy(P).invert(); this.hips = this.hips || V(); this.hips.set(this.p.x, Y, this.p.z); P.multiply(m1.makeTranslation(-off.x, -off.y, -off.z));
    if (!legs) return;
    // feet
    const dl = this.dir.x * sn - this.dir.z * cs, dx = this.dir.x * cs + this.dir.z * sn; // travel in body axes: forward, right
    for (let i = 0; i < 2; i++) {
      const sd = i ? 1 : -1, F = this.feet[i]; let ph = (this.ph + (i ? 0 : .5)) % 1; if (ph < 0) ph += 1; let k, lift = 0, pit = 0, down = false; if (ph < d) { const u = ph / d; k = (.5 - u) * d * L; down = true; pit = u > .75 ? -(u - .75) * 1.6 : u < .15 ? .18 * (1 - u / .15) : 0; } else { const u = (ph - d) / (1 - d), e = u * u * (3 - 2 * u); k = (-.5 + e) * d * L; lift = (.07 + .10 * Math.min(1, v / 1.6)) * Math.sin(Math.PI * Math.pow(u, .72)); pit = lerp(-.62, .20, ss(.05, .85, u)); }
      k *= mv; lift *= mv; pit *= mv; if (this.air) { const u = ss(0, .4, this.airT); k = lerp(k, i ? .10 : -.12, u); lift = 0; pit = lerp(pit, -.35, u); down = false; }
      const fx = sd * (.118 + .02 * (1 - mv)) + dx * k, fz = dl * k + (i ? .02 : -.02) * (1 - mv), X = this.p.x + cs * fx + sn * fz, S = -this.p.z - sn * fx + cs * fz; let gy; if (this.air) gy = Y - HIP + .10 + (i ? .05 : 0); else { gy = this.floor(X, S, this.p.y + .1); if (Math.abs(gy - this.p.y) > .45) gy = this.p.y + clamp(gy - this.p.y, -.45, .45); }
      t1.set(X, gy + lift + legs.an, -S).applyMatrix4(m2); legs.set(i, t1.x, t1.y, t1.z, pit * .8 + this.lean * .8, .10); F.x = X; F.s = S; F.y = gy;
      if (down && !F.down && !this.air) { this.onStep && this.onStep(i, X, S, yaw + .10 * sd, v); } F.down = down || (this.air ? false : F.down && ph < d);
    }
  }
}
// Boot prints: ribs of the overshoe pressed a centimetre into the soil. One instanced quad each, shaded as ground.
export class Prints {
  constructor(scene, terrain, n = 700) {
    this.n = n; this.i = 0; this.t = terrain; const g = new THREE.InstancedBufferGeometry(); const P = [], I = []; for (let j = 0; j <= 4; j++) for (let i = 0; i <= 2; i++) P.push((i - 1) * .098, 0, (j / 2 - 1) * .185); for (let j = 0; j < 4; j++) for (let i = 0; i < 2; i++) { const a = j * 3 + i; I.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); this.a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.a.setUsage(THREE.DynamicDrawUsage); this.b.setUsage(THREE.DynamicDrawUsage); g.setAttribute('a', this.a); g.setAttribute('b', this.b); g.instanceCount = 0; this.c = 0;
    this.m = new THREE.Mesh(g, mat({ name: 'prints', uniforms: { ...terrain.near }, defines: { NEAR: 1 }, vs: VS_HEAD + 'in vec3 position; in vec4 a,b; out vec3 vP; out vec3 vU; flat out vec2 vR; void main(){ float c=cos(a.w),s=sin(a.w); vec3 p=position; vec2 q=vec2(c*p.x-s*p.z,s*p.x+c*p.z); vP=a.xyz+vec3(q.x,b.x*q.x+b.y*q.y+.013,q.y); vU=vec3(p.x*b.z,p.z,b.w); vR=vec2(c,s); gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.)); gl_Position.z-=.0004*gl_Position.w/max(1.,.05*gl_Position.w); }',
      fs: GROUND + /* glsl */`in vec3 vP; in vec3 vU; flat in vec2 vR; float sole(vec2 p){ float w=.050+.010*smoothstep(-.02,-.09,p.y)-.007*(1.-smoothstep(.0,.05,abs(p.y-.03))); float y=clamp(p.y,-.115,.105); vec2 q=vec2(p.x-.004*sign(p.y+.02),p.y-y); return length(vec2(abs(q.x)-min(abs(q.x),w*.55),q.y))-w*.52-.0; }
      void main(){ vec2 p=vU.xy; float d=sole(p); float e=.0016+fwidth(d); float in_=smoothstep(e,-e,d); float V0=length(cameraPosition-vP); if(V0>75.) discard; vec3 V=(cameraPosition-vP)/V0; float ridge=smoothstep(.026,.004,d)*smoothstep(-.002,.006,d); float a=max(in_*.96,ridge*.55)*(1.-smoothstep(45.,75.,V0)); if(a<.01) discard; G g=ground(vP,max(V0,1.),-1,vec2(0.)); float near=1.-smoothstep(5.,14.,V0); float y=p.y*68.; float tr=abs(fract(y)-.5)*2.; float rib=(smoothstep(.25,.45,tr)-smoothstep(.75,.95,tr))*sign(fract(y)-.5); vec2 gd=vec2(dFdx(d),dFdy(d)); vec3 Px=dFdx(vP),Py=dFdy(vP); float det=Px.x*Py.z-Px.z*Py.x; vec2 gw=vec2(gd.x*Py.z-gd.y*Px.z,gd.y*Px.x-gd.x*Py.x)/(abs(det)>1e-9?det:1e-9); gw=clamp(gw,-1.5,1.5); float wall=smoothstep(-.012,-.002,d)*in_; float s2=rib*.55*near*in_*(1.-wall); vec2 fw=vec2(-vR.y,vR.x);
        vec2 sl=gw*(wall*1.1-ridge*.45)+fw*s2; g.p+=vec2(sl.x,-sl.y); g.H=max(g.H,(in_>.5?.10*wall:0.)+g.p.y-.02); g.alb*=mix(1.,.66+.14*rib*near,in_); vec3 c=shadeGround(g,vP,V,V0,roverShade(vP,.02)); oC=vec4(finish(c),a); }`, opts: { transparent: true, depthWrite: false, side: THREE.DoubleSide } })); this.m.frustumCulled = false; this.m.matrixAutoUpdate = false; this.m.renderOrder = 29; this.m.visible = false; scene.add(this.m);
  }
  add(x, s, yaw, left, h) { const o = this.i * 4, e = .10, y = h(x, s); this.a.array.set([x, y, -s, yaw], o); this.b.array.set([(h(x + e, s) - h(x - e, s)) / (2 * e), -(h(x, s + e) - h(x, s - e)) / (2 * e), left ? -1 : 1, 1], o); this.i = (this.i + 1) % this.n; this.c = Math.min(this.n, this.c + 1); this.m.geometry.instanceCount = this.c; this.a.needsUpdate = this.b.needsUpdate = true; this.m.visible = true; }
  clear() { this.c = this.i = 0; this.m.geometry.instanceCount = 0; this.m.visible = false; }
}
