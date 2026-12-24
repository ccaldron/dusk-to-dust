import * as THREE from 'three';
import { U } from './gfx.js';
import { objMat, depthMat, loadParts, OU } from './objects.js';
const M4 = () => new THREE.Matrix4();
export class Rover {
  constructor(parts, tex, shadow) {
    this.p = parts; const X = this.x = parts.extra; this.g = new THREE.Group(); this.g.matrixAutoUpdate = false; const g = this.g; this.glow = { value: 0 };
    const m = this.m = { solid: objMat(), two: objMat({ TWO: 1 }, {}, { side: THREE.DoubleSide }), inst: objMat({ INST: 1 }), mesh: objMat({ INST: 1, MESHA: 1, TWO: 1 }, {}, { side: THREE.DoubleSide, alphaToCoverage: true }), dish: objMat({ MESHA: 1, TWO: 1 }, {}, { side: THREE.DoubleSide, alphaToCoverage: true }), whip: objMat({ WHIP: 1, TWO: 1 }, { uWhip: { value: new THREE.Vector3() } }, { side: THREE.DoubleSide }),
      panel: objMat({ FACE: 1 }, { uFace: { value: tex.panel }, uFaceR: { value: new THREE.Vector4(1, 1, 0, 0) }, uGlow: this.glow }) };
    const face = (i) => objMat({ FACE: 1 }, { uFace: { value: tex.faces }, uFaceR: { value: new THREE.Vector4(1 / 3, 1, i / 3, 0) }, uGlow: this.glow });
    const add = (geo, mt, par = g) => { const q = new THREE.Mesh(geo, mt); q.frustumCulled = false; q.renderOrder = 1; par.add(q); return q; };
    // the exporter scales uv by a detail repeat; undo it for the panel, whose uv is 0..1
    const pu = parts.panel.g.attributes.uv; { let mx = 0; for (let i = 0; i < pu.count; i++) mx = Math.max(mx, pu.getX(i)); for (let i = 0; i < pu.count; i++) pu.setXY(i, pu.getX(i) / mx, pu.getY(i) / mx); }
    this.chassis = add(parts.chassis.g, m.two); this.panel = add(parts.panel.g, m.panel);
    this.handle = add(parts.handle.g, m.solid); this.handle.position.set(...X.handle); this.hga = new THREE.Group(); this.hga.position.set(...X.hga); g.add(this.hga); add(parts.hga.g, m.solid, this.hga); this.dish = add(parts.hgamesh.g, m.dish, this.hga); this.flag = add(parts.flag.g, m.whip); this.flag.position.set(...X.flag);
    const cr = this.cr = M4().set(...X.r[0], 0, ...X.r[1], 0, ...X.r[2], 0, 0, 0, 0, 1), dr = M4().set(...X.duskr[0], 0, ...X.duskr[1], 0, ...X.duskr[2], 0, 0, 0, 0, 1); const qc = new THREE.Quaternion().setFromRotationMatrix(cr), qd = new THREE.Quaternion().setFromRotationMatrix(dr);
    const disc = (r) => { const c = new THREE.CircleGeometry(r, 36), n = c.attributes.position.count; const nn = new Int8Array(n * 4), col = new Uint8Array(n * 4).fill(255), par = new Uint8Array(n * 4); for (let i = 0; i < n; i++) nn[i * 4 + 2] = 127; c.setAttribute('normal', new THREE.BufferAttribute(nn, 4, true)); c.setAttribute('col', new THREE.BufferAttribute(col, 4, true)); c.setAttribute('par', new THREE.BufferAttribute(par, 4, true)); return c; };
    const at = (o, p, q, off = 0) => { o.position.set(p[0], p[1], p[2]).add(new THREE.Vector3(0, 0, off).applyQuaternion(q)); o.quaternion.copy(q); };
    this.card = add(disc(.055), face(0)); at(this.card, X.dial.head, qc, -.0022); this.qc = qc; this.qd = qd;
    this.duskFace = add(disc(.0435), face(1)); at(this.duskFace, X.dusk, qd, .0016); this.att = add(disc(.034), face(2)); this.att.position.set(...X.att); this.att.rotation.y = -Math.PI / 2;
    this.need = {}; for (const k of ['speed', 'amph', 'volt', 'batt', 'motor']) { const d = X.dial[k], n = add(parts.needle.g, m.solid); at(n, d, qc); n.scale.setScalar(d[3] / .056); this.need[k] = n; } { const n = add(parts.needle.g, m.solid); at(n, X.dusk, qd, .004); n.scale.setScalar(.95); this.need.dusk = n; }
    { const n = add(parts.needle.g, m.solid); at(n, X.dial.head, qc, -.001); n.scale.set(.6, .45, .6); this.lubber = n; }
    // drum counters
    const c = this.cv = document.createElement('canvas'); c.width = 256; c.height = 240; this.cx = c.getContext('2d'); this.ct = new THREE.CanvasTexture(c); this.ct.colorSpace = THREE.NoColorSpace; this.ct.generateMipmaps = true; this.ct.anisotropy = 4; const dm = objMat({ FACE: 1 }, { uFace: { value: this.ct }, uFaceR: { value: new THREE.Vector4(1, 1, 0, 0) }, uGlow: this.glow });
    X.drum.forEach((p, i) => { const q = new THREE.PlaneGeometry(.074, .0205), n = 4, nn = new Int8Array(16); for (let k = 0; k < 4; k++) nn[k * 4 + 2] = 127; q.setAttribute('normal', new THREE.BufferAttribute(nn, 4, true)); q.setAttribute('col', new THREE.BufferAttribute(new Uint8Array(16).fill(255), 4, true)); q.setAttribute('par', new THREE.BufferAttribute(new Uint8Array(16), 4, true)); const u = q.attributes.uv; for (let k = 0; k < 4; k++) u.setY(k, (2 - i + u.getY(k)) / 3); const o = add(q, dm); at(o, p, qc); }); this.drums([0, 0, 0]);
    // wheels and running gear are instanced
    const inst = (geo, mt, n) => { const i = new THREE.InstancedBufferGeometry(); i.index = geo.index; for (const k in geo.attributes) i.setAttribute(k, geo.attributes[k]); const a = new THREE.InstancedBufferAttribute(new Float32Array(16 * n), 16); a.setUsage(THREE.DynamicDrawUsage); i.setAttribute('iM', a); i.instanceCount = n; if (geo.userData.lite) { const l = new THREE.InstancedBufferGeometry(); l.index = geo.userData.lite.index; for (const k in geo.attributes) l.setAttribute(k, geo.attributes[k]); l.setAttribute('iM', a); l.instanceCount = n; i.userData.lite = l; } const q = add(i, mt); q.userData.a = a; return q; };
    this.wheel = inst(parts.wheel.g, m.inst, 4); this.wmesh = inst(parts.wheelmesh.g, m.mesh, 4); this.wmesh.renderOrder = 60; this.dish.renderOrder = 61; this.motor = inst(parts.motor.g, m.inst, 4); this.fender = inst(parts.fender.g, m.inst, 3); this.fenderx = inst(parts.fenderx.g, m.inst, 1); this.arm = inst(parts.arm.g, m.inst, 4);
    this.w = [0, 1, 2, 3].map(i => ({ y: .409, spin: 0, steer: 0, x: (i & 1 ? 1 : -1) * X.wheel[0], z: (i < 2 ? -1 : 1) * X.wheel[2] }));
    if (shadow) { const d = depthMat(), di = depthMat({ INST: 1 }); shadow.add(this.chassis, d); shadow.add(this.handle, d); shadow.add(this.hga.children[0], d); for (const q of [this.wheel, this.fender, this.fenderx]) shadow.add(q, di); shadow.add(this.flag, depthMat({ WHIP: 1 }, { uWhip: m.whip.uniforms.uWhip })); }
    this.val = { speed: 0, amph: 96, volt: 74, batt: 96, motor: 230, dusk: 260 }; this.lost = [false, false, false, false]; this.pose();
  }
  drums(v) { const t = [String(Math.round(v[0]) % 360).padStart(3, '0'), (v[1] / 1000).toFixed(1).padStart(4, '0'), (v[2] / 1000).toFixed(2).padStart(4, '0')], k = t.join(); if (k === this.dk) return; this.dk = k; const c = this.cx; c.fillStyle = '#0b0b0c'; c.fillRect(0, 0, 256, 240); c.font = 'bold 66px "DejaVu Sans Mono", "Roboto Mono", monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; t.forEach((s, r) => { [...s].forEach((ch, i) => { const x = 128 + (i - (s.length - 1) / 2) * 52; if (ch !== '.') { c.fillStyle = '#17181a'; c.fillRect(x - 23, r * 80 + 6, 46, 68); } c.fillStyle = '#f0eee2'; c.fillText(ch, x, r * 80 + 42); }); }); this.ct.needsUpdate = true; }
  pose() {
    const X = this.x, t = M4(), r = M4(), s = M4(), o = M4(); let f = 0;
    this.w.forEach((w, i) => { const L = w.x < 0; t.makeTranslation(w.x, w.y, w.z).multiply(r.makeRotationY(w.steer)); if (L) t.multiply(r.makeRotationY(Math.PI)); const put = (q, k, m) => m.toArray(q.userData.a.array, k * 16);
      put(this.motor, i, t); if (this.lost[i]) s.copy(t).scale(new THREE.Vector3(1e-4, 1e-4, 1e-4)); else s.copy(t); if (i === 3) put(this.fenderx, 0, s); else put(this.fender, f++, s); s.copy(t).multiply(r.makeRotationX(w.spin * (L ? -1 : 1) * -1)); put(this.wheel, i, s); put(this.wmesh, i, s);
      const a = Math.atan2(w.y - .409 - .051, .44) + .0; o.makeTranslation((L ? -1 : 1) * X.arm[0], X.arm[1], w.z); if (L) o.multiply(r.makeRotationY(Math.PI)); o.multiply(r.makeRotationZ(a)); put(this.arm, i, o); });
    for (const q of [this.wheel, this.wmesh, this.motor, this.fender, this.fenderx, this.arm]) q.userData.a.needsUpdate = true;
    const V = this.val, N = this.need, set = (k, v, lo, hi, a = 135) => { const u = Math.max(0, Math.min(1.03, (v - lo) / (hi - lo))); N[k].quaternion.copy(k === 'dusk' ? this.qd : this.qc).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -(u * 2 - 1) * a * Math.PI / 180)); };
    set('speed', V.speed, 0, 20); set('amph', V.amph, 0, 120); set('volt', V.volt, 0, 100); set('batt', V.batt, 0, 180); set('motor', V.motor, 200, 500); set('dusk', V.dusk, 0, 400, 130);
    this.card.quaternion.copy(this.qc).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), (V.head || 0)));
  }
}
