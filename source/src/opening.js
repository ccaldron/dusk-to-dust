// How two grown men came to be racing the sun for a lawn chair: a few minutes of the four days before.
import * as THREE from 'three';
import { mat, VS_HEAD, U } from './gfx.js';
import { V, Qe, clamp, lerp, ss, damp, wrapA } from './mission.js';
const t1 = V(), m1 = new THREE.Matrix4();
export class Foil { // a spacecraft's skin coming down as confetti, one tumbling shred per instance
  constructor(scene, n = 90) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -.7, 0, 1, -1, .25, .8, 1, 0, -.9, .8, -.2], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const a = new Float32Array(n * 4), b = new Float32Array(n * 4), c = new Float32Array(n * 4); let s = 77; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) { const th = r() * 6.283, el = Math.asin(r() * 1.5 - .5), v = .8 + 6.2 * Math.pow(r(), 1.6); a.set([Math.cos(th) * Math.cos(el) * v, Math.sin(el) * v + 1.2, Math.sin(th) * Math.cos(el) * v, .02 + .085 * Math.pow(r(), 2)], i * 4); b.set([r() * 2 - 1, r() * 2 - 1, r() * 2 - 1, (r() * 2 - 1) * 7], i * 4); c.set([r(), r() * .5, 0, 0], i * 4); }
    g.setAttribute('a', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('b', new THREE.InstancedBufferAttribute(b, 4)); g.setAttribute('c', new THREE.InstancedBufferAttribute(c, 4)); g.instanceCount = n; this.u = { uO: { value: new THREE.Vector4(0, 0, 0, -1e4) }, uG: { value: 0 } };
    this.m = new THREE.Mesh(g, mat({ name: 'foil', uniforms: this.u, vs: VS_HEAD + 'in vec3 position; in vec4 a,b,c; uniform vec4 uO; uniform float uG; out vec3 vP,n; out vec2 k; void main(){ float t=uTime-uO.w-c.y*.15; if(t<0.){ gl_Position=vec4(2.); return; } float h=uO.y-uG; float tl=(a.y+sqrt(a.y*a.y+3.25*h))/1.625; float u=min(t,tl); vec3 P=uO.xyz+a.xyz*u; P.y-=.8125*u*u; vec3 x=normalize(b.xyz); float an=b.w*u+c.x*6.; vec3 p=position*a.w,q=normalize(vec3(.2,-.1,1.)); p=p*cos(an)+cross(x,p)*sin(an)+x*dot(x,p)*(1.-cos(an)); n=q*cos(an)+cross(x,q)*sin(an)+x*dot(x,q)*(1.-cos(an)); P+=p; P.y=max(P.y,uG+.01); vP=P; k=c.xy; gl_Position=projectionMatrix*(viewMatrix*vec4(P,1.)); }', fs: 'in vec3 vP,n; in vec2 k; void main(){ vec3 V=normalize(cameraPosition-vP),N=normalize(n); if(dot(N,V)<0.) N=-N; float t=sunTan(-vP.z)+dip(vP.y); vec3 L=sunDir(t); vec3 A=k.x<.55?vec3(.95,.60,.24):k.x<.82?vec3(.8,.81,.83):vec3(.05); float d=max(dot(N,L),0.),s=pow(max(dot(reflect(-L,N),V),0.),60.); float v=clamp(t/.0094+.5,0.,1.); oC=vec4(finish(A*(uSunI*v*(d*.12+s*2.4)+uEarthCol*3.+uFill*3.)),1.); }', opts: { side: THREE.DoubleSide } })); this.m.frustumCulled = false; this.m.matrixAutoUpdate = false; this.m.visible = false; scene.add(this.m);
  }
  go(p, ground) { this.u.uO.value.set(p.x, p.y, p.z, U.uTime.value); this.u.uG.value = ground; this.m.visible = true; }
}
// follow the old tracks at a given speed, without a driver
export function autopilot(m, dt, vmax, boost = 0) { const B = m.body, R = m.route, s = -B.p.z, pr = R.project(B.p.x, s, m.hint === undefined ? null : m.hint), v = Math.abs(B.speed), look = R.at(Math.min(R.len, pr.l + 5 + v * 1.3)); m.hint = pr.i; m.rl = pr.l; const d = wrapA(Math.atan2(look.x - B.p.x, look.s - s) - m.heading); B.steer = damp(B.steer, clamp(d * 2.4, -1, 1), 7, dt); B.thr = v < vmax ? 1 : 0; B.boost = v < vmax ? boost : 0; B.brake = v > vmax + .8 ? .5 : 0; B.power = 1; B.update(Math.min(dt, .05)); }

export const opening = {
  id: 'open', skip: true,
  set(m) {
    m.title = 'EGRESS'; m.board = []; const g = m.ground, lx = -15, ls = -46, y = g.h(lx, ls); m.foil = m.foil || new Foil(m.scene, m.kind === 'quest' ? 80 : 160); m.foil.m.visible = false; m.lmAt = V(lx, y, -ls);
    m.lmPose = (k, w = 0) => { const q = Qe(.10 * k + w * .05, .6, -.17 * k + w * .07), o = m.lander; o.position.set(lx, y - .08 - .27 * k, -ls); o.quaternion.copy(q); o.scale.setScalar(1); o.updateMatrix(); o.matrixWorld.copy(o.matrix); }; m.lmPose(0);
  },
  done(m) { m.lmPose(1); m.foil.m.visible = false; m.shot = null; m.expo = 0; U.uSun.value.y = .098; m.light.y = .098; },
  *go(m) {
    const S = m.S, R = m.route, g = m.ground, say = id => m.sound.say(id), day = e => Object.assign(m.light, { x: -1e8, y: Math.tan(e / 57.3), w: .11, go: undefined, wgo: undefined }); S.fadeTo = 1; m.visor.fade.value = 1; m.tip('skip', 7);
    // the plain at mid-morning, the lander, and the Earth over it
    const y0 = m.lmAt.y; yield* m.cutTo({ eye: [-27, 1.75, -17], look: [-13, -45], up: .16, drift: [.20, 0, -.05], exp: 3.1, focus: () => m.b.p, prep() { day(33); m.body.place(6, g.h(6, -34), -34, -2.2); m.palStand(-21.5, -40.5, 1.2); m.bo.face = { x: 0, s: -10 }; } }); yield .5; say('i01'); yield 1.2; m.palGo(-10.5, -36.4, 1.9, { x: -27, s: -16 }); yield () => !m.sound.busy; yield .35;
    // driving, the fast way
    { const L = R.meta.ramps[1][0], a = R.at(L + 9), n = 4.7, ex = a.x + a.ds * n, es = a.s - a.dx * n; yield* m.cutTo({ eye: [ex, 1.35, es], look: [R.at(L - 8).x, R.at(L - 8).s], up: -.02, drift: [0, 0, 0], exp: 3.1, focus: () => m.body.p, prep() { m.palOn(true); const b = R.at(L - 31); m.hint = null; m.body.place(b.x, g.h(b.x, b.s), b.s, b.yaw, 0, 0, 6); m.auto = [6.9, .8]; m.track = true; } }); } say('i02'); yield () => !m.sound.busy; yield .3;
    // the ride home
    yield* m.cutTo({ eye: [-3.6, 1.72, -37.2], look: [-14, -44.5], up: .20, drift: [-.10, 0, -.08], exp: 3.1, focus: () => m.b.p, prep() { m.auto = null; m.track = false; const a = R.at(20); m.body.place(a.x, g.h(a.x, a.s), a.s, a.yaw); day(27); m.palStand(-8.2, -38.6, -2.4); m.bo.face = 'me'; } }); say('i03'); yield .7; m.act('wave', 2.2); yield () => !m.sound.busy; yield .3;
    // the spare
    { const k = m.knoll, h = g.h(k.x - 6.4, k.s - 4.6); yield* m.cutTo({ eye: [k.x - 6.4, 1.72, k.s - 4.6], look: [k.x, k.s], up: .05, drift: [.13, 0, -.16], exp: 3.2, focus: () => t1.set(k.x, h + 1.4, -k.s), prep() { day(21); m.palOn(true); } }); } say('i04'); yield () => !m.sound.busy; say('i05'); yield () => !m.sound.busy; yield .4;
    // Christmas Eve
    yield* m.cutTo({ exp: 0, prep() { m.shot = null; Object.assign(m.light, { x: 20 - 262, y: .098, w: .11 }); m.stand(-5.2, -32.6, Math.atan2(-14.2 + 5.2, -45 + 32.6)); m.hold = true; m.palStand(-10.6, -38.2, .9); m.palGo(-7.6, -34.9, 1.1, { x: -5, s: -32 }); } }); say('i06'); yield 2.5; m.bo.jump = false; m.act('wave', 1.6); yield () => !m.sound.busy; yield .12;
    { const p = V(-13.6, m.lmAt.y + 5.3, 44.2); m.burstAt(p, 1); m.foil.go(p, m.lmAt.y); m.hit = 0; for (let i = 0; i < 130; i++) { const a = Math.random() * 6.283, v = 2 + Math.random() * 8; m.dust.put(p.x, p.y, p.z, Math.cos(a) * v, Math.random() * 5 - 1, Math.sin(a) * v, .03 + Math.random() * .12, .5, -.1, 5, .7); } for (let i = 0; i < 160; i++) { const a = Math.random() * 6.283, v = .6 + Math.random() * 2.6, r = 2 + Math.random() * 1.5; m.dust.put(-15 + Math.cos(a) * r, m.lmAt.y + .1, 46 + Math.sin(a) * r, Math.cos(a) * v, .2 + Math.random() * .9, Math.sin(a) * v, .05 + Math.random() * .12, .4, 0, 0, .7); } }
    m.bo.gaze = { x: -15, y: m.lmAt.y + 4, s: -46 }; m.bo.face = { x: -15, s: -46 }; m.bo.go = null; m.act('both', .1); yield 4.6; say('i07'); m.act('shrug', 2.4); yield 1.6; m.bo.gaze = null; m.bo.face = 'me'; yield 1.5; say('i08'); yield () => !m.sound.busy; yield .4; S.fadeTo = 1; yield 1.5;
  },
  tick(m, dt) { if (m.hit !== undefined && m.hit !== null) { m.hit += dt; const t = m.hit, k = 1 - Math.exp(-t * 1.5), w = Math.exp(-t * 1.1) * Math.sin(t * 5.2) * Math.min(1, t * 6); m.lmPose(k, w); if (t > 8) { m.lmPose(1); m.hit = null; } } },
};
