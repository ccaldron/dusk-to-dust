// Two-man rover in one-sixth gravity: rigid body, four sprung wheels, regolith friction. Fixed 240 Hz steps.
import * as THREE from 'three';
import { lowerS, rockTop, L1 } from './terrain-core.js';
export const GM = 1.625; const V = () => new THREE.Vector3(); const R = .409, A = [[-.915, -1.15], [.915, -1.15], [-.915, 1.15], [.915, 1.15]], AY = .75, L0 = .40, LMIN = .12, LMAX = .44, CM = .74;
const HULL = [[-1.03, -1.5], [1.03, -1.5], [-1.03, 1.5], [1.03, 1.5]]; const t1 = V(), t2 = V(), t3 = V(), t4 = V(), up = V(), fw = V(), rt = V(), n = V(), F = V(), T = V(), c = V(), vc = V(), q1 = new THREE.Quaternion();
export class RoverBody {
  constructor(height, rocks, wall) {
    this.height = height; this.rocks = rocks; this.wall = wall || null; this.hitWall = 0; this.nose = 0; this.held = 0; this.calm = 0; this.p = V(); this.q = new THREE.Quaternion(); this.v = V(); this.w = V(); this.m = 700; this.I = new THREE.Vector3(610, 780, 330); this.wh = A.map(() => ({ L: .34, pl: .34, lastL: .34, on: false, n: 0, spin: 0, om: 0, slip: 0, x: 0, z: 0, y: 0 }));
    this.thr = 0; this.steer = 0; this.brake = 0; this.boost = 0; this.power = 1; this.pull = 0; this.air = 0; this.hit = 0; this.near = []; this.blocks = []; this.nt = 0; this.ground = 1; this.hitObj = 0; this.locked = false; this.a = V(); this.lastV = V();
  }
  place(x, y, s, yaw, pitch = 0, roll = 0, v = 0) { this.q.setFromEuler(new THREE.Euler(pitch, -yaw, roll, 'YXZ')); this.p.set(0, CM + .02, 0).applyQuaternion(this.q).add(t1.set(x, y, -s)); this.v.set(Math.sin(yaw) * v, 0, -Math.cos(yaw) * v); this.w.set(0, 0, 0); this.thr = this.brake = this.steer = 0; for (const w of this.wh) { w.L = w.pl = w.lastL = .34; w.om = v / R; } this.scan(); }
  // stones close enough to touch: near in plan, and on the same ground (not on the plain over the tunnel's roof)
  scan() { const x = this.p.x, s = -this.p.z, top = this.p.y + 1.9, K = this.rocks; this.near.length = 0; this.blocks.length = 0; if (!K) return; for (const l of K.lists(x, s)) for (const r of l) { const d = Math.hypot(r.x - x, r.s - s); if (d > 7 + r.D || r.y > top) continue; if (r.D < .72) this.near.push(r); else this.blocks.push(r); } }
  h(x, z) { let y = this.height(x, -z, this.p.y); for (const r of this.near) { const dx = x - r.x, dz = -z - r.s, k = r.D * .5, d2 = (dx * dx + dz * dz) / (k * k); if (d2 < 1) { const g = r.y + rockTop(r.D, r.k) * .92 * Math.sqrt(1 - d2); if (g > y) y = g; } } return y; }
  matrix(m) { return m.makeRotationFromQuaternion(this.q).setPosition(t1.set(0, -CM, 0).applyQuaternion(this.q).add(this.p)); }
  step(dt) {
    const { p, q, v, w } = this; up.set(0, 1, 0).applyQuaternion(q); fw.set(0, 0, -1).applyQuaternion(q); rt.set(1, 0, 0).applyQuaternion(q);
    F.set(0, -this.m * GM, 0); T.set(0, 0, 0); const sp = v.dot(fw), asp = Math.abs(sp); let on = 0, load = 0; const mu = .86; const smax = .40 - .27 * Math.min(1, asp / 8.5), st = -this.steer * smax;
    const vtop = (5.3 + 3.4 * this.boost) * this.power, P = (2700 + 2200 * this.boost) * this.power; let Fd = 0; if (this.thr > 0) Fd = Math.min(1000, P / Math.max(.8, asp)) * this.thr * Math.max(0, Math.min(1, (vtop - sp) * 1.4)); else if (this.thr < 0) Fd = -Math.min(600, 700 / Math.max(.8, asp)) * -this.thr * Math.max(0, Math.min(1, (1.9 + sp) * 1.4)); Fd *= .25 * (Fd * this.nose > 0 ? 1 - Math.min(.92, Math.abs(this.nose)) : 1); this.nose *= Math.exp(-dt * 7);
    for (let i = 0; i < 4; i++) {
      const W = this.wh[i], ax = A[i][0], az = A[i][1]; t1.set(ax, AY - CM, az).applyQuaternion(q); const px = p.x + t1.x, py = p.y + t1.y, pz = p.z + t1.z; const f = i < 2 ? st : -st; const cs = Math.cos(f), sn = Math.sin(f); t2.copy(fw).multiplyScalar(cs).addScaledVector(rt, -sn); // wheel heading
      // tallest contact under the rim, searched along the heading
      const cx = px - up.x * W.L, cz = pz - up.z * W.L; const hl = Math.hypot(t2.x, t2.z) || 1, hx = t2.x / hl, hz = t2.z / hl; let g = -1e9, gd = 0; for (let k = -2; k <= 2; k++) { const d = k * .145, y = this.h(cx + hx * d, cz + hz * d) + Math.sqrt(R * R - d * d); if (y > g) { g = y; gd = d; } }
      const uy = Math.max(.25, up.y); let L = (py - g) / uy; W.pl = W.L; const free = Math.min(LMAX, W.L + 2.2 * dt); W.on = L < LMAX; if (!W.on) { W.L = free; W.n = 0; } else { W.L = Math.max(LMIN, L); }
      W.x = cx; W.z = cz; W.y = py - up.y * W.L;
      if (W.on) {
        on++; const comp = L0 - L, vL = (L - W.lastL) / dt; W.lastL = L; let N = 5000 * comp + (comp > .16 ? 26000 * (comp - .16) : 0) - (vL < 0 ? 620 : 900) * Math.max(-4, Math.min(4, vL)); N = Math.max(0, Math.min(5200, N)); W.n = N; load += N; if (comp > .20 && vL < -1) this.hit = Math.max(this.hit, -vL);
        const e = .22, gx = (this.height(cx + e, -cz, p.y) - this.height(cx - e, -cz, p.y)) / (2 * e), gz = (this.height(cx, -(cz + e), p.y) - this.height(cx, -(cz - e), p.y)) / (2 * e); n.set(-gx, 1, -gz).normalize(); if (n.y < .55) n.set(-gx * .4, 1, -gz * .4).normalize();
        c.set(cx + hx * gd - p.x, g - Math.sqrt(R * R - gd * gd) - p.y, cz + hz * gd - p.z); vc.copy(w).cross(c).add(v); t3.copy(t2).addScaledVector(n, -t2.dot(n)).normalize(); t4.crossVectors(t3, n); const vf = vc.dot(t3), vs = vc.dot(t4); let fx = Fd * (1 + (this.pull ? (ax < 0 ? -.25 : .25) * this.pull : 0)); const cap = mu * N; const rr = .10 + .012 * asp; fx -= Math.max(-1, Math.min(1, vf * 3)) * rr * N; if (this.brake > 0 || this.locked) fx -= Math.max(-1, Math.min(1, vf * 4)) * (this.locked ? 1 : this.brake) * .78 * N;
        fx = Math.max(-cap, Math.min(cap, fx)); let fs = -vs * 175 / dt * .045; const lim = Math.sqrt(Math.max(.02, 1 - (fx / (cap + 1)) ** 2)) * cap * .95; const raw = Math.abs(fs); fs = Math.max(-lim, Math.min(lim, fs)); W.slip = Math.min(1, Math.max(0, (raw - lim) / (lim + 60)) * .5 + Math.abs(Fd) / 260 * .35);
        t1.copy(n).multiplyScalar(N).addScaledVector(t3, fx).addScaledVector(t4, fs); F.add(t1); T.add(vc.crossVectors(c, t1)); W.om += (vf / R + W.slip * 2.4 * Math.sign(Fd || vf) - W.om) * Math.min(1, dt * 14);
      } else { W.lastL = LMAX; W.om += (Fd * .02 - W.om * .15) * dt; W.slip = 0; if (Fd) W.om += Fd * .05 * dt; }
      W.spin += W.om * dt; if (!Number.isFinite(W.lastL)) W.lastL = W.L;
    }
    // airborne: spinning the wheels up tips the nose up, braking drops it, like a dirt bike
    if (on === 0) { this.air += dt; T.addScaledVector(rt, this.thr * 46 - this.brake * 60); T.addScaledVector(rt, -w.dot(rt) * 130); T.addScaledVector(fw, -w.dot(fw) * 170);
      // a quiet hand on the frame: it leans toward the slope it is about to land on
      const X = p.x + v.x * .5, S = -p.z - v.z * .5, gx = (this.height(X + 1, S, p.y) - this.height(X - 1, S, p.y)) / 2, gz = -(this.height(X, S + 1, p.y) - this.height(X, S - 1, p.y)) / 2; t2.set(-gx * .7, 1, -gz * .7).normalize(); if (t2.y < .75) t2.set(0, 1, 0); t1.crossVectors(up, t2); T.addScaledVector(t1, 230); } else this.air = 0; this.ground = on;
    if (on > 0) { if (up.y < .93 && up.y > .2) { t1.crossVectors(up, t2.set(0, 1, 0)); T.addScaledVector(fw, t1.dot(fw) * 420 * Math.min(1, (.93 - up.y) * 5)); } T.addScaledVector(fw, -w.dot(fw) * 170); T.addScaledVector(rt, -w.dot(rt) * 120); T.addScaledVector(up, -w.dot(up) * 260); }
    // boulders push the frame out
    for (const r of this.blocks) { const rx = r.x - p.x, rz = -r.s - p.z, lz = -(rx * fw.x + rz * fw.z), lx = rx * rt.x + rz * rt.z; const kz = Math.max(-1.25, Math.min(1.25, lz)), dx = lx, dz = lz - kz, d = Math.hypot(dx, dz), rad = r.D * .47 + .92; if (d >= rad || p.y - CM > r.y + rockTop(r.D, r.k) + .1) continue; const nx = -(rt.x * dx - fw.x * dz) / (d || 1), nz = -(rt.z * dx - fw.z * dz) / (d || 1); const pen = rad - d, vn = v.x * nx + v.z * nz; const fN = Math.min(26000, 32000 * pen - 2600 * Math.min(0, vn)); F.x += nx * fN; F.z += nz * fN; t1.set(-fw.x * kz * 1 - nx * .9, .05, -fw.z * kz - nz * .9); t2.set(nx * fN, 0, nz * fN); T.add(t3.crossVectors(t1, t2).multiplyScalar(.35)); if (vn < -1.1) { this.hitObj = Math.max(this.hitObj, -vn); this.hitRock = r; } }
    // tunnel walls stop the bumpers and turn the frame along the rock; they push level, so they never roll it over
    if (this.wall) for (const a of HULL) { t1.set(a[0], .4 - CM, a[1]).applyQuaternion(q); const k = this.wall(p.x + t1.x, -(p.z + t1.z), p.y); if (!k) continue; const nx = k.x, nz = -k.s; t1.y = 0; vc.copy(w).cross(t1).add(v); const vn = vc.x * nx + vc.z * nz, vt = vc.x * -nz + vc.z * nx; const face = -(nx * fw.x + nz * fw.z), hold = face * Math.min(1, k.pen * 14); if (Math.abs(hold) > Math.abs(this.nose)) this.nose = hold; let fN = Math.min(16000, 24000 * k.pen - 2600 * Math.min(0, vn)); if (vn > 0) fN *= .3; const ft = -Math.max(-1, Math.min(1, vt)) * .10 * fN; t2.set(nx * fN - nz * ft, 0, nz * fN + nx * ft); F.add(t2); T.add(t3.crossVectors(t1, t2).multiplyScalar(.55)); this.held = .9; if (vn < -.8) this.hitWall = Math.max(this.hitWall, -vn); }
    // in the tunnel, and for a moment after touching its walls, she leans back upright instead of going over
    if (this.held > 0 || this.calm > 0) { const k = Math.max(this.calm * .5, Math.min(1, this.held * 2)); this.held = Math.max(0, this.held - dt); if (up.y < .97) { t1.crossVectors(up, t2.set(0, 1, 0)); T.addScaledVector(t1, 1600 * k * Math.min(1, (.97 - up.y) * 6)); } T.addScaledVector(rt, -w.dot(rt) * 420 * k); T.addScaledVector(fw, -w.dot(fw) * 420 * k); }
    // scraping the belly or a roll bar
    for (const a of [[-.5, .34, -1.45], [.5, .34, -1.45], [-.5, .34, 1.4], [.5, .34, 1.4], [0, .36, 0], [-.6, 1.7, .1], [.6, 1.7, .1], [-.42, 2.0, -1.3]]) { t1.set(a[0], a[1] - CM, a[2]).applyQuaternion(q); const y = this.h(p.x + t1.x, p.z + t1.z), pen = y - (p.y + t1.y); if (pen <= 0) continue; vc.copy(w).cross(t1).add(v); const fN = Math.min(9000, 14000 * pen - 1500 * Math.min(0, vc.y)); t2.set(-vc.x * 220, fN, -vc.z * 220); const k = Math.hypot(t2.x, t2.z), m = .6 * fN; if (k > m) { t2.x *= m / k; t2.z *= m / k; } F.add(t2); T.add(t3.crossVectors(t1, t2)); if (vc.y < -1.2) this.hit = Math.max(this.hit, -vc.y); }
    v.addScaledVector(F, dt / this.m); q1.copy(q).invert(); t1.copy(T).applyQuaternion(q1); t2.copy(w).applyQuaternion(q1); t3.set(this.I.x * t2.x, this.I.y * t2.y, this.I.z * t2.z); t4.crossVectors(t2, t3); t2.x += (t1.x - t4.x) / this.I.x * dt; t2.y += (t1.y - t4.y) / this.I.y * dt; t2.z += (t1.z - t4.z) / this.I.z * dt; const wl = t2.length(); if (wl > 3.2) t2.multiplyScalar(3.2 / wl); w.copy(t2).applyQuaternion(q);
    p.addScaledVector(v, dt); q1.set(w.x * dt * .5, w.y * dt * .5, w.z * dt * .5, 0).multiply(q); q.x += q1.x; q.y += q1.y; q.z += q1.z; q.w += q1.w; q.normalize();
  }
  update(dt) { if (!(dt > 1e-4)) return; const N = Math.max(1, Math.min(14, Math.round(dt * 240))), h = dt / N; this.nt -= dt; if (this.nt <= 0) { this.nt = .12; this.scan(); } this.lastV.copy(this.v); for (let i = 0; i < N; i++) this.step(h); this.a.subVectors(this.v, this.lastV).divideScalar(Math.max(dt, 1e-4)); }
  get speed() { return this.v.dot(fw.set(0, 0, -1).applyQuaternion(this.q)); }
  get tilt() { return up.set(0, 1, 0).applyQuaternion(this.q).y; }
}
// rocks near a point, from the big list and from the loaded tiles
export class RockIndex {
  constructor(terrain) { this.t = terrain; this.extra = []; this.rebuild(); }
  rebuild() { const terrain = this.t; this.cell = new Map(); this.big = new Map(); const R = terrain.rocks, g = terrain.ground; for (let i = 0; i < R.n; i++) { const k = this.key(R.x[i], R.s[i]); if (!this.big.has(k)) this.big.set(k, []); this.big.get(k).push(i); } this.R = R; this.g = g; }
  key(x, s) { return (Math.floor(x / 8) + 512) * 4096 + Math.floor(s / 8) + 512; }
  lists(x, s) { const o = [], a = []; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const k = this.key(x + i * 8, s + j * 8); let c = this.cell.get(k); if (!c) { c = (this.big.get(k) || []).map(n => { const R = this.R; return { x: R.x[n], s: R.s[n], D: R.D[n], k: R.k[n], y: this.g.h(R.x[n], R.s[n]) }; }); if (this.cell.size > 400) this.cell.clear(); this.cell.set(k, c); } if (c.length) o.push(c); }
    for (const t of this.t.tiles.values()) { if (!t.inst) continue; const X = L1.x0 + t.tx * 64, S = L1.s0 + t.ts * 64; if (x < X - 6 || x > X + 70 || s < S - 6 || s > S + 70) continue; if (!t.small) { t.small = []; const q = t.inst; for (let i = 0; i < q.length; i += 10) if (q[i + 3] > .17 && q[i + 3] <= .56) t.small.push({ x: q[i], y: q[i + 1], s: q[i + 2], D: q[i + 3], k: q[i + 6] }); } a.length = 0; o.push(t.small); }
    if (this.extra.length) o.push(this.extra); return o; }
}
