import * as THREE from 'three';
import { objMat, depthMat } from './objects.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), _x = V(), _y = V(), _z = V(), _t = V();
// rotation whose -Z axis is d, with up hint u
export function basis(m, d, u, o) { _z.copy(d).negate().normalize(); _x.crossVectors(u, _z).normalize(); _y.crossVectors(_z, _x); return m.makeBasis(_x, _y, _z).setPosition(o); }
export class Arm {
  constructor(parts, body, side, mats, shadow, player) {
    this.side = side; const X = parts.extra; this.S = V(...X.shoulder); this.u = X.upper; this.f = X.fore; this.B = [new THREE.Matrix4(), new THREE.Matrix4()]; const ub = { uB: { value: this.B } }, df = mats.defs || {}, un = mats.unis || {}, m = objMat(player ? { BONES: 2, STRIPE: 1, ...df } : { BONES: 2, ...df }, { ...ub, ...un });
    this.g = new THREE.Group(); this.g.scale.x = side; body.add(this.g); const add = (g, mt, p = this.g) => { const q = new THREE.Mesh(g, mt); q.frustumCulled = false; q.renderOrder = 0; p.add(q); return q; };
    this.sleeve = add(parts.arm.g, m);  if (side < 0 && mats.flag) this.patch = add(parts.armpatch.g, objMat({ BONES: 2, FACE: 1, PATCH: 1, ...df }, { ...ub, ...un, uFace: { value: mats.flag }, uFaceR: { value: new THREE.Vector4(1, 1, 0, 0) }, uGlow: { value: 0 } }));
    this.hand = new THREE.Group(); this.hand.matrixAutoUpdate = false; this.g.add(this.hand); this.wrist = new THREE.Group(); this.wrist.matrixAutoUpdate = false; this.g.add(this.wrist); this.morph = { value: 0 }; const gm = objMat({ MORPH: 1, ...df }, { uMorph: this.morph, ...un }); this.glove = add(parts.glove.g, gm, this.hand); this.cuff = add(parts.cuff.g, mats.solid, this.wrist);
    if (shadow) { shadow.add(this.sleeve, depthMat({ BONES: 2 }, ub)); shadow.add(this.glove, depthMat({ MORPH: 1 }, { uMorph: this.morph })); shadow.add(this.cuff, mats.depth); }
    this.w = V(.22, .1, -.35); this.q = new THREE.Quaternion(); this.pole = V(.55, -1, .25); this.solve();
  }
  // target wrist pose in body space
  set(p, q, grip) { this.w.copy(p); this.w.x *= this.side; if (q) { this.q.copy(q); if (this.side < 0) { this.q.y *= -1; this.q.z *= -1; } } if (grip !== undefined) this.morph.value = grip; this.solve(); }
  solve() {
    const S = this.S, W = this.w, d = _t.subVectors(W, S); let L = d.length(); const k = Math.max(1, L / ((this.u + this.f) * .995)), u = this.u * k, f = this.f * k; L = Math.max(L, .16); d.normalize();
    const c = Math.max(-1, Math.min(1, (u * u + L * L - f * f) / (2 * u * L))), h = u * Math.sqrt(1 - c * c); const pole = V().copy(this.pole).addScaledVector(d, -this.pole.dot(d)).normalize(); const E = V().copy(S).addScaledVector(d, u * c).addScaledVector(pole, h);
    const up = V().crossVectors(d, pole).normalize().cross(d).negate(); const a = V().subVectors(E, S), b = V().subVectors(W, E); const s = new THREE.Matrix4().makeScale(1, 1, k), t = new THREE.Matrix4().makeTranslation(0, 0, this.u);
    basis(this.B[0], a, up, S).multiply(s); basis(this.B[1], b, up, E).multiply(s).multiply(t); this.hand.matrix.makeRotationFromQuaternion(this.q).setPosition(W); this.hand.matrixWorldNeedsUpdate = true; this.E = E;
    // the gauntlet is cloth: it lies along the forearm and only leans with the hand
    const back = V(0, 0, 1).applyQuaternion(this.q), rq = new THREE.Quaternion().setFromUnitVectors(back, b.clone().negate().normalize()); rq.slerp(new THREE.Quaternion(), .14); this.wrist.matrix.makeRotationFromQuaternion(rq.multiply(this.q)).setPosition(W); this.wrist.matrixWorldNeedsUpdate = true;
  }
}
export class Astronaut {
  constructor(parts, o) {
    this.g = new THREE.Group(); this.g.position.set(o.x, .90, .06); const m = o.mats, add = (g, mt, p = this.g) => { const q = new THREE.Mesh(g, mt); q.frustumCulled = false; p.add(q); return q; };
    this.body = add(parts.body.g, m.solid); this.collar = add(parts.collar.g, m.solid); if (o.player) { this.collar.visible = false; this.cap = add(parts.cap.g, m.cap || m.solid); } this.R = new Arm(parts, this.g, 1, m, o.shadow, o.player); this.L = new Arm(parts, this.g, -1, m, o.shadow, o.player);
    this.head = new THREE.Group(); this.hc = V(...parts.extra.hc); this.head.position.copy(this.hc); this.g.add(this.head); this.helmet = add(parts.helmet.g, m.two, this.head); this.helmet.position.copy(this.hc).negate(); this.visor = add(parts.visor.g, m.visor, this.head); this.visor.position.copy(this.helmet.position);
    if (o.shadow) { o.shadow.add(this.body, m.depth); o.shadow.add(this.collar, m.depth, true); o.shadow.add(this.helmet, m.depth, true); o.shadow.add(this.visor, m.depth, true); }
    if (o.player) { this.head.visible = false; const lite = this.body.geometry.userData.lite; this.trimNeck(); this.body.geometry.userData.lite = lite; this.check = add(parts.check.g, m.solid, this.L.wrist); if (m.check) this.page = add(parts.checkface.g, m.check, this.L.wrist); }
  }
}
Astronaut.prototype.trimNeck = function (mesh = this.body) { // the wearer never sees the collar from inside the helmet
  const g = mesh.geometry, p = g.attributes.position, i = g.index.array, o = []; for (let k = 0; k < i.length; k += 3) { let c = 0; for (let j = 0; j < 3; j++) { const v = i[k + j]; if (p.getY(v) > .492 && Math.hypot(p.getX(v), p.getZ(v) + .006) < .182) c++; } if (c < 3) o.push(i[k], i[k + 1], i[k + 2]); } const n = new THREE.BufferGeometry(); for (const k in g.attributes) n.setAttribute(k, g.attributes[k]); n.setIndex(new THREE.BufferAttribute(new Uint16Array(o), 1)); n.boundingSphere = g.boundingSphere; n.userData.lite = g.userData.lite; mesh.geometry = n; };
export function flagTexture() { // US flag, drawn stripe by stripe
  const c = document.createElement('canvas'); c.width = 190 * 2; c.height = 200; const x = c.getContext('2d'); for (let i = 0; i < 13; i++) { x.fillStyle = i & 1 ? '#cfcac0' : '#8c1c26'; x.fillRect(0, i * 200 / 13, 380, 200 / 13 + 1); } x.fillStyle = '#1d2a55'; x.fillRect(0, 0, 152, 200 * 7 / 13); x.fillStyle = '#d8d4ca';
  for (let r = 0; r < 9; r++) for (let k = 0; k < (r & 1 ? 5 : 6); k++) { const X = (r & 1 ? 25.3 : 12.6) + k * 25.3, Y = 10.8 * (r + 1); x.beginPath(); for (let j = 0; j < 10; j++) { const a = j * Math.PI / 5 - Math.PI / 2, R = j & 1 ? 1.9 : 4.6; x[j ? 'lineTo' : 'moveTo'](X + R * Math.cos(a), Y + R * Math.sin(a)); } x.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return t;
}
