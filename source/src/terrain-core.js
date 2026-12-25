// Terrain maths shared by the worker (tile + mesh synthesis) and the main thread (physics).
// x = north, s = sunward (west). World space is (x, y, z = -s).
export const L1 = { w: 2048, h: 4096, x0: -1024, s0: -512 }; // the fine map in use: the race, or (for the flight) the country west of it
export const L2 = { w: 2049, h: 2049, x0: -8192, s0: -6144, step: 8 };
export const TILE = 64, TN = 264, TB = 4; // metres, texels (25 cm), border texels
const BN = 1024;

export async function loadBin(url, onBytes) {
  const r = await fetch(url);
  if (!r.ok) throw new Error('Could not load ' + url + ' (' + r.status + ')');
  let body = r.body;
  if (onBytes) body = body.pipeThrough(new TransformStream({ transform(c, k) { onBytes(c.byteLength); k.enqueue(c); } }));
  return new Uint8Array(await new Response(body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}
export function decodeHeights(raw, w, h, unit, base) {
  const n = w * h, out = new Float32Array(n), prev = new Int32Array(w), cur = new Int32Array(w);
  let k = 0;
  for (let j = 0; j < h; j++) {
    for (let i = 0; i < w; i++, k++) {
      const z = raw[k] | (raw[k + n] << 8), r = (z >>> 1) ^ -(z & 1);
      const p = j === 0 ? (i ? cur[i - 1] : 0) : (i ? cur[i - 1] + prev[i] - prev[i - 1] : prev[0]);
      const v = (p + r) & 0xffff; cur[i] = v; out[k] = v * unit + base;
    }
    prev.set(cur);
  }
  return out;
}
export function craterShape(r, d, hr, g) {
  if (r > 3.2) return 0;
  let fresh;
  if (r < 1) { const rr = r * r; fresh = -d + (d + hr) * rr * (0.62 + 0.38 * rr); } else fresh = hr / (r * r * r);
  const old = -d * Math.exp(-r * r * 1.9) + hr * 0.9 * Math.exp(-(r - 1.12) * (r - 1.12) * 4.2);
  let t = (r - 2.2) / 1; t = t < 0 ? 0 : t > 1 ? 1 : t;
  return (fresh + (old - fresh) * g) * (1 - t * t * (3 - 2 * t));
}
function cr(t) { const t2 = t * t, t3 = t2 * t; return [-.5 * t3 + t2 - .5 * t, 1.5 * t3 - 2.5 * t2 + 1, -1.5 * t3 + 2 * t2 + .5 * t, .5 * t3 - .5 * t2]; }

export class Ground {
  constructor(l1, l2, b, meta) { this.l1 = l1; this.l2 = l2; this.b = b; this.meta = meta; this.dyn = []; }
  // the fine map gives way to the coarse one over its last hundred metres, so there is no step where they meet
  hem() { const { w, h, x0, s0 } = L1, xh = w / 2, s1 = s0 + h, H = this.l1, e = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }; for (let j = 0; j < h; j++) { const s = s0 + j, k = Math.max(e(s1 - 120, s1 - 6, s), e(s0 + 120, s0 + 6, s)); for (let i = 0; i < w; i++) { if (k === 0 && i === 122) i = w - 122; const x = x0 + i, q = Math.max(k, e(xh - 120, xh - 6, Math.abs(x))); if (q > 0) { const o = j * w + i; H[o] += (this.far(x, s) - H[o]) * q; } } } }
  base(x, s) { // bicubic 1 m map
    const u = x - L1.x0, v = s - L1.s0; let i = Math.floor(u), j = Math.floor(v);
    if (i < 1 || j < 1 || i > L1.w - 3 || j > L1.h - 3) return this.far(x, s);
    const a = cr(u - i), b = cr(v - j), H = this.l1; let r = 0;
    for (let q = 0; q < 4; q++) { const o = (j - 1 + q) * L1.w + i - 1; r += b[q] * (a[0] * H[o] + a[1] * H[o + 1] + a[2] * H[o + 2] + a[3] * H[o + 3]); }
    return r;
  }
  far(x, s) {
    let u = (x - L2.x0) / 8, v = (s - L2.s0) / 8; u = Math.min(2047.99, Math.max(0, u)); v = Math.min(2047.99, Math.max(0, v));
    const i = u | 0, j = v | 0, f = u - i, g = v - j, H = this.l2, o = j * L2.w + i;
    return (H[o] * (1 - f) + H[o + 1] * f) * (1 - g) + (H[o + L2.w] * (1 - f) + H[o + L2.w + 1] * f) * g;
  }
  small(x, s) { // 25 cm bumps, 256 m wrap
    const u = x * 4, v = s * 4; const i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, B = this.b;
    const a = i & 1023, c = (i + 1) & 1023, d = (j & 1023) << 10, e = ((j + 1) & 1023) << 10;
    return (B[d + a] * (1 - f) + B[d + c] * f) * (1 - g) + (B[e + a] * (1 - f) + B[e + c] * f) * g;
  }
  craters(x, s) { let v = 0; for (const c of this.dyn) { const dx = x - c.x, ds = s - c.s, R = c.D / 2, q = dx * dx + ds * ds; if (q < R * R * 10.2) v += craterShape(Math.sqrt(q) / R, c.D * c.dr, c.D * 0.042 * c.dr / 0.18, c.g); } return v; }
  h(x, s) { const v = this.base(x, s) + this.small(x, s); return this.dyn.length ? v + this.craters(x, s) : v; }
}

/* ---- packing: RGB10A2 = slope x, slope s, horizon tangent ---- */
const PA = 0.6, HA = 0.35;
export function pack(p, q, H) {
  const a = p / (Math.abs(p) + PA), b = q / (Math.abs(q) + PA); let h = H + 0.2; h = h < 0 ? 0 : h / (h + HA);
  return ((a * 511.5 + 512) | 0) | (((b * 511.5 + 512) | 0) << 10) | (((h * 1023 + .5) | 0) << 20) | (3 << 30);
}
// horizon mips average in "is it lit" space so distant shadows keep their share of the ground
const SIG = new Float32Array(1024), INV = new Uint16Array(4097);
(() => { const T0 = 0.05, W = 0.03; for (let i = 0; i < 1024; i++) { const t = i / 1023, h = t >= 1 ? 1e3 : HA * t / (1 - t) - 0.2; SIG[i] = 1 / (1 + Math.exp((h - T0) / W)); }
  let k = 1023; for (let i = 0; i <= 4096; i++) { const v = i / 4096; while (k > 0 && SIG[k] < v) k--; INV[i] = k; } })();
export function mip(src, w, h) {
  const W = w >> 1, HH = h >> 1, o = new Uint32Array(W * HH);
  for (let j = 0; j < HH; j++) for (let i = 0; i < W; i++) {
    const k = (j * 2) * w + i * 2, a = src[k], b = src[k + 1], c = src[k + w], d = src[k + w + 1];
    const r = ((a & 1023) + (b & 1023) + (c & 1023) + (d & 1023) + 2) >> 2;
    const g = (((a >>> 10) & 1023) + ((b >>> 10) & 1023) + ((c >>> 10) & 1023) + ((d >>> 10) & 1023) + 2) >> 2;
    const s = (SIG[(a >>> 20) & 1023] + SIG[(b >>> 20) & 1023] + SIG[(c >>> 20) & 1023] + SIG[(d >>> 20) & 1023]) * .25;
    o[j * W + i] = r | (g << 10) | (INV[(s * 4096 + .5) | 0] << 20) | (3 << 30);
  }
  return o;
}

/* ---- rocks ---- */
export function decodeRocks(raw, n, rx = 31, x0 = -1024, rs = 15.9, s0 = -512) {
  const dv = new DataView(raw.buffer), R = { n, x: new Float32Array(n), s: new Float32Array(n), D: new Float32Array(n), t: new Uint8Array(n), y: new Uint8Array(n), k: new Uint8Array(n) };
  for (let i = 0; i < n; i++) { R.x[i] = dv.getUint16(i * 2, true) / rx + x0; R.s[i] = dv.getUint16(n * 2 + i * 2, true) / rs + s0; R.D[i] = 0.4 * Math.pow(2, raw[n * 4 + i] / 36); R.t[i] = raw[n * 5 + i]; R.y[i] = raw[n * 6 + i]; R.k[i] = raw[n * 7 + i]; }
  return R;
}
export function lowerS(R, s) { let a = 0, b = R.n; while (a < b) { const m = (a + b) >> 1; if (R.s[m] < s) a = m + 1; else b = m; } return a; }
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// deterministic small rocks for a tile; density map is 2 m, value 0..1
export function scatter(tx, ts, den, routeDist) {
  const X = L1.x0 + tx * TILE, S = L1.s0 + ts * TILE, r = rng((X / TILE + 16) * 7349 + (S / TILE + 8) * 91193 + 17), out = [], dw = L1.w / 2, dh = L1.h / 2;
  for (let k = 0; k < 760; k++) {
    const x = X + r() * TILE, s = S + r() * TILE, u = r(), keep = r(), t = (r() * 6) | 0, y = (r() * 256) | 0, sk = (r() * 255) | 0;
    const D = 0.13 * Math.pow(1 - u * 0.985, -1 / 2.9);
    const di = Math.min(dw - 1, Math.max(0, ((x - L1.x0) / 2) | 0)), dj = Math.min(dh - 1, Math.max(0, ((s - L1.s0) / 2) | 0));
    const d = den[(dj * dw + di) * 2 + 1] / 255; if (keep > d * d * 1.5 + 0.03) continue;
    if (D > 0.2 && routeDist && routeDist(x, s) < 1.5) continue;
    out.push({ x, s, D: Math.min(D, 0.55), t, y, k: sk });
  }
  return out;
}
// visible height of a rock above the ground
export const rockTop = (D, k) => D * (0.60 - 0.20 * (k / 255));

/* ---- right-triangulated irregular mesh for a (2^k+1) grid ---- */
export class Rtin {
  constructor(n) {
    this.n = n; const t = n - 1; this.t = t; this.nt = t * t * 2 - 2; this.np = this.nt - t * t; this.idx = new Uint32Array(n * n); this.co = new Uint16Array(this.nt * 4); this.err = new Float32Array(n * n);
    for (let i = 0; i < this.nt; i++) {
      let id = i + 2, ax = 0, ay = 0, bx = 0, by = 0, cx = 0, cy = 0; if (id & 1) bx = by = cx = t; else ax = ay = cy = t;
      while ((id >>= 1) > 1) { const mx = (ax + bx) >> 1, my = (ay + by) >> 1; if (id & 1) { bx = ax; by = ay; ax = cx; ay = cy; } else { ax = bx; ay = by; bx = cx; by = cy; } cx = mx; cy = my; }
      this.co.set([ax, ay, bx, by], i * 4);
    }
  }
  build(T, maxErr) {
    const { n, nt, np, co, err, idx, t } = this; err.fill(0);
    for (let i = nt - 1; i >= 0; i--) {
      const k = i * 4, ax = co[k], ay = co[k + 1], bx = co[k + 2], by = co[k + 3], mx = (ax + bx) >> 1, my = (ay + by) >> 1, cx = mx + my - ay, cy = my + ax - mx;
      const m = my * n + mx; let e = Math.max(err[m], Math.abs((T[ay * n + ax] + T[by * n + bx]) / 2 - T[m]));
      if (i < np) e = Math.max(e, err[((ay + cy) >> 1) * n + ((ax + cx) >> 1)], err[((by + cy) >> 1) * n + ((bx + cx) >> 1)]);
      err[m] = e;
    }
    idx.fill(0); let nv = 0; const tri = [], vx = [], vy = [];
    const V = (x, y) => { const q = y * n + x; if (!idx[q]) { vx.push(x); vy.push(y); idx[q] = ++nv; } return idx[q] - 1; };
    const rec = (ax, ay, bx, by, cx, cy) => { const mx = (ax + bx) >> 1, my = (ay + by) >> 1;
      if (Math.abs(ax - cx) + Math.abs(ay - cy) > 1 && err[my * n + mx] > maxErr) { rec(cx, cy, ax, ay, mx, my); rec(bx, by, cx, cy, mx, my); } else tri.push(V(ax, ay), V(bx, by), V(cx, cy)); };
    rec(0, 0, t, t, t, 0); rec(t, t, 0, 0, 0, t);
    return { vx, vy, tri };
  }
}

/* ---- synthesiser: everything heavy, runs in the worker ---- */
export class Synth {
  constructor(g, den, rocks, route, occ = []) { this.occ = occ; this.g = g; this.den = den; this.rocks = rocks; this.rt = new Rtin(65); this.route = route; this.T = new Float32Array(65 * 65); this.stack = new Int32Array(8192);
    this.big = new Float32Array(g.l1); const R = rocks; for (let i = 0; i < R.n; i++) if (R.D[i] > 1.3) this.stampRock(this.big, L1.w, L1.h, L1.x0, L1.s0, 1, R.x[i], R.s[i], R.D[i], R.k[i], g.l1);
    for (const o of occ) this.stampOcc(this.big, L1.w, L1.h, L1.x0, L1.s0, 1, o, g.l1);
    const m = new Map(); for (let i = 0; i < route.length; i += 3) { const k = (Math.floor(route[i] / 32) + 512) * 4096 + Math.floor(route[i + 1] / 32) + 512; for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) { const q = k + a * 4096 + b; if (!m.has(q)) m.set(q, []); m.get(q).push(route[i], route[i + 1]); } }
    this.rd = (x, s) => { const l = m.get((Math.floor(x / 32) + 512) * 4096 + Math.floor(s / 32) + 512); if (!l) return 99; let d = 1e9; for (let i = 0; i < l.length; i += 2) { const q = (l[i] - x) ** 2 + (l[i + 1] - s) ** 2; if (q < d) d = q; } return Math.sqrt(d); };
  }
  stampRock(A, w, h, x0, s0, st, x, s, D, k, G) {
    const R = D / 2, top = rockTop(D, k), e = R + st * .5; const i0 = Math.max(0, Math.ceil((x - e - x0) / st)), i1 = Math.min(w - 1, Math.floor((x + e - x0) / st)), j0 = Math.max(0, Math.ceil((s - e - s0) / st)), j1 = Math.min(h - 1, Math.floor((s + e - s0) / st));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dx = x0 + i * st - x, ds = s0 + j * st - s, r = Math.max(0, Math.sqrt(dx * dx + ds * ds) - st * .35) / R; if (r >= 1) continue; const v = G[j * w + i] + top * Math.pow(1 - r * r, .45); if (v > A[j * w + i]) A[j * w + i] = v; }
  }
  stampOcc(A, w, h, x0, s0, st, o, G) { const [x, s, R, top] = o; const i0 = Math.max(0, Math.ceil((x - R - x0) / st)), i1 = Math.min(w - 1, Math.floor((x + R - x0) / st)), j0 = Math.max(0, Math.ceil((s - R - s0) / st)), j1 = Math.min(h - 1, Math.floor((s + R - s0) / st)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { if (Math.hypot(x0 + i * st - x, s0 + j * st - s) > R) continue; const v = G[j * w + i] + top; if (v > A[j * w + i]) A[j * w + i] = v; } }
  // whole 1 m map: slopes + horizon
  packL1() {
    const { w, h } = L1, H = this.g.l1, O = this.big, out = new Uint32Array(w * h), st = new Int32Array(h + 1200), ps = new Float32Array(h + 1200), zs = new Float32Array(h + 1200);
    const nf = 820; // far samples beyond the map, 8 m apart
    for (let i = 0; i < w; i++) {
      let n = 0, c = 0; const x = L1.x0 + i;
      const push = (p, z) => { while (n > 1) { const a = (zs[st[n - 1]] - z) / (ps[st[n - 1]] - p), b = (zs[st[n - 2]] - z) / (ps[st[n - 2]] - p); if (b >= a) n--; else break; } ps[c] = p; zs[c] = z; st[n++] = c++; };
      for (let k = nf; k >= 1; k--) { const s = L1.s0 + h - 1 + k * 8; if (s > 10200) continue; push(h - 1 + k * 8, this.g.far(x, s)); }
      for (let j = h - 1; j >= 0; j--) {
        const o = j * w + i, z = H[o]; let k = n - 1, m = -1; if (k >= 0) { m = (zs[st[k]] - z) / (ps[st[k]] - j); while (k > 0) { const b = (zs[st[k - 1]] - z) / (ps[st[k - 1]] - j); if (b > m) { m = b; k--; } else break; } }
        const px = i === 0 ? H[o + 1] - z : i === w - 1 ? z - H[o - 1] : (H[o + 1] - H[o - 1]) * .5, pq = j === 0 ? H[o + w] - z : j === h - 1 ? z - H[o - w] : (H[o + w] - H[o - w]) * .5;
        out[o] = pack(px, pq, m); push(j, O[o]);
      }
    }
    return out;
  }
  packL2() {
    const w = 2048, H = this.g.l2, W = L2.w, out = new Uint32Array(w * w), st = new Int32Array(2100);
    for (let i = 0; i < w; i++) { let n = 0; for (let j = w - 1; j >= 0; j--) { const o = j * W + i, z = H[o]; while (n > 1) { const a = (H[st[n - 1] * W + i] - z) / (st[n - 1] - j), b = (H[st[n - 2] * W + i] - z) / (st[n - 2] - j); if (b >= a) n--; else break; }
      const m = n ? (H[st[n - 1] * W + i] - z) / ((st[n - 1] - j) * 8) : 0; st[n++] = j; const a = i ? i - 1 : 0, d = j ? j - 1 : 0; out[j * w + i] = pack((H[j * W + i + 1] - H[j * W + a]) / ((i + 1 - a) * 8), (H[(j + 1) * W + i] - H[d * W + i]) / ((j + 1 - d) * 8), Math.max(m, -.19)); } }
    return out;
  }
  tile(tx, ts) {
    const g = this.g, X = L1.x0 + tx * TILE, S = L1.s0 + ts * TILE, W = TN + 2, E = 256, L = TN + 2 + E; // one texel apron, 64 m sunward extension
    const x0 = X - (TB + .5) * .25, s0 = S - (TB + .5) * .25, G = new Float32Array(W * L);
    // separable Catmull-Rom from the 1 m grid (ratio is exactly 4)
    const cx = new Int32Array(W), wx = []; for (let i = 0; i < W; i++) { const u = x0 + i * .25 - L1.x0, f = Math.floor(u); cx[i] = f; wx.push(cr(u - f)); }
    const cs = new Int32Array(L), ws = []; for (let j = 0; j < L; j++) { const u = s0 + j * .25 - L1.s0, f = Math.floor(u); cs[j] = f; ws.push(cr(u - f)); }
    const H = g.l1, w = L1.w, cl = (v, m) => v < 0 ? 0 : v > m ? m : v, rowA = cs[0] - 1, rowN = cs[L - 1] + 2 - rowA + 1, tmp = new Float32Array(W * rowN);
    for (let r = 0; r < rowN; r++) { const o = cl(rowA + r, L1.h - 1) * w; for (let i = 0; i < W; i++) { const c = cx[i], a = wx[i]; tmp[r * W + i] = a[0] * H[o + cl(c - 1, w - 1)] + a[1] * H[o + cl(c, w - 1)] + a[2] * H[o + cl(c + 1, w - 1)] + a[3] * H[o + cl(c + 2, w - 1)]; } }
    const B = g.b; const bi = Math.round((x0 - .125) * 4), bj = Math.round((s0 - .125) * 4);
    for (let j = 0; j < L; j++) { const r = (cs[j] - 1 - rowA) * W, a = ws[j], bo = ((bj + j) & 1023) << 10, bo2 = ((bj + j + 1) & 1023) << 10; for (let i = 0; i < W; i++) { const p = (bi + i) & 1023, q = (bi + i + 1) & 1023; G[j * W + i] = a[0] * tmp[r + i] + a[1] * tmp[r + W + i] + a[2] * tmp[r + 2 * W + i] + a[3] * tmp[r + 3 * W + i] + .25 * (B[bo + p] + B[bo + q] + B[bo2 + p] + B[bo2 + q]); } }
    if (g.dyn.length) for (const c of g.dyn) { const R = c.D * 1.6; if (c.x + R < x0 || c.x - R > x0 + W * .25 || c.s + R < s0 || c.s - R > s0 + L * .25) continue; for (let j = 0; j < L; j++) for (let i = 0; i < W; i++) { const dx = x0 + i * .25 - c.x, ds = s0 + j * .25 - c.s, q = Math.sqrt(dx * dx + ds * ds); if (q < R) G[j * W + i] += craterShape(q / (c.D / 2), c.D * c.dr, c.D * .042 * c.dr / .18, c.g); } }
    // rocks: big list + scattered ones, here and in the sunward neighbour
    const own = [], R = this.rocks; let k = lowerS(R, s0 - 8); const O = new Float32Array(G);
    for (; k < R.n && R.s[k] < s0 + L * .25 + 6; k++) { const x = R.x[k], s = R.s[k]; if (x < x0 - 6 || x > x0 + W * .25 + 6) continue; this.stampRock(O, W, L, x0, s0, .25, x, s, R.D[k], R.k[k], G); if (x >= X && x < X + TILE && s >= S && s < S + TILE) own.push({ x, s, D: R.D[k], t: R.t[k], y: R.y[k], k: R.k[k] }); }
    for (const dt of [0, 1]) for (const q of scatter(tx, ts + dt, this.den, this.rd)) { if (q.D > .22) this.stampRock(O, W, L, x0, s0, .25, q.x, q.s, q.D, q.k, G); if (!dt) own.push(q); }
    for (const o of this.occ) if (o[0] + o[2] > x0 && o[0] - o[2] < x0 + W * .25 && o[1] + o[2] > s0 && o[1] - o[2] < s0 + L * .25) this.stampOcc(O, W, L, x0, s0, .25, o, G);
    // horizon scan per column, seeded with the 1 m map for 420 m and the 8 m map beyond
    const N = TN, out = new Uint32Array(N * N), st = this.stack, ps = new Float32Array(8192), zs = new Float32Array(8192); const sEnd = s0 + (L - 1) * .25; let n0 = 0, c0 = 0, last = -1e9; const s2 = new Int32Array(1200);
    let n = 0, c = 0; const push = (p, z) => { while (n > 1) { const a = (zs[st[n - 1]] - z) / (ps[st[n - 1]] - p), b = (zs[st[n - 2]] - z) / (ps[st[n - 2]] - p); if (b >= a) n--; else break; } ps[c] = p; zs[c] = z; st[n++] = c++; };
    for (let i = 1; i <= N; i++) {
      const xi = Math.round(x0 + i * .25 - L1.x0);
      if (xi !== last) { last = xi; n = 0; c = 0; const x = x0 + i * .25; const sA = Math.ceil(sEnd - L1.s0 + 1), sB = Math.min(L1.h - 1, sA + 420); for (let q = 640; q >= 1; q--) { const s = L1.s0 + sB + q * 8; if (s < 10200) push(s - s0, g.far(x, s)); } const xc = cl(xi, w - 1); for (let q = sB; q >= sA; q--) push(q + L1.s0 - s0, this.big[q * w + xc]); n0 = n; c0 = c; for (let q = 0; q < n; q++) s2[q] = st[q]; }
      else { n = n0; c = c0; for (let q = 0; q < n; q++) st[q] = s2[q]; }
      for (let j = L - 1; j >= 1; j--) {
        const p = j * .25, o = j * W + i;
        if (j <= N) { const z = G[o]; let k = n - 1, m = (zs[st[k]] - z) / (ps[st[k]] - p); while (k > 0) { const b = (zs[st[k - 1]] - z) / (ps[st[k - 1]] - p); if (b > m) { m = b; k--; } else break; } out[(j - 1) * N + i - 1] = pack((G[o + 1] - G[o - 1]) * 2, (G[o + W] - G[o - W]) * 2, m); }
        push(p, O[o]);
      }
    }
    // rock instances: x, y, s, D, type, yaw, sink, horizon at foot, horizon at top
    const inst = new Float32Array(own.length * 10);
    own.forEach((q, a) => { const top = rockTop(q.D, q.k), y = g.h(q.x, q.s), sA = q.s + q.D * .62; let hb = -1, ht = -1; const z0 = y + .02, z1 = y + top;
      for (let t = .25; t < 420; t = t < 40 ? t + .25 : t + 1 + t * .01) { const s = sA + t; let z; if (s < sEnd - .3) { const i = Math.round((q.x - x0) * 4), j = Math.round((s - s0) * 4); if (i < 0 || i >= W || j < 0 || j >= L) break; z = O[j * W + i]; } else { const j = Math.round(s - L1.s0); if (j >= L1.h) break; z = this.big[j * w + cl(Math.round(q.x - L1.x0), w - 1)]; } const d = t + q.D * .62; hb = Math.max(hb, (z - z0) / d); ht = Math.max(ht, (z - z1) / d); }
      inst.set([q.x, y, q.s, q.D, q.t, q.y, q.k, hb, ht, g.h(q.x, q.s + .5) - g.h(q.x, q.s - .5)], a * 10); });
    const m1 = mip(out, N, N), m2 = mip(m1, N / 2, N / 2);
    return { tx, ts, mips: [out, m1, m2], inst };
  }
  node(k, ix, is) { // quadtree node: size 16 * 2^k, 64 cells across
    const st = .25 * 2 ** k, size = 16 * 2 ** k, X = L2.x0 + ix * size, S = L2.s0 + is * size, T = this.T, g = this.g; let mn = 1e9, mx = -1e9;
    for (let j = 0, q = 0; j < 65; j++) for (let i = 0; i < 65; i++, q++) {
      let x = X + i * st, s = S + j * st, z;
      if (k >= 5) z = g.far(x, s); else if (k >= 2) { const a = Math.min(L1.w - 1, Math.max(0, x - L1.x0)), b = Math.min(L1.h - 1, Math.max(0, s - L1.s0)); z = g.l1[b * L1.w + a] + (k < 4 ? g.small(x, s) : 0) + (g.dyn.length ? g.craters(x, s) : 0); } else z = g.h(x, s);
      T[q] = z; if (z < mn) mn = z; if (z > mx) mx = z;
    }
    const e = [.007, .013, .028, .07, .17, .5, 1.2, 2.6, 5, 9, 16][k], M = this.rt.build(T, e), nv = M.vx.length; const n = 64;
    // skirt along the four edges
    const edge = []; for (let v = 0; v < nv; v++) if (M.vx[v] === 0 || M.vy[v] === 0 || M.vx[v] === n || M.vy[v] === n) edge.push(v);
    const pos = new Float32Array((nv + edge.length * 2) * 3); for (let v = 0; v < nv; v++) { pos[v * 3] = M.vx[v] * st; pos[v * 3 + 1] = T[M.vy[v] * 65 + M.vx[v]]; pos[v * 3 + 2] = -M.vy[v] * st; }
    const ind = []; for (let t = 0; t < M.tri.length; t += 3) ind.push(M.tri[t], M.tri[t + 2], M.tri[t + 1]);
    const drop = st * 1.2 + .15; let vv = nv; const side = (f, key) => { const l = edge.filter(f).sort((a, b) => key(a) - key(b)); let pA = -1, pB = -1; for (const v of l) { const b = vv++; pos[b * 3] = pos[v * 3]; pos[b * 3 + 1] = pos[v * 3 + 1] - drop; pos[b * 3 + 2] = pos[v * 3 + 2]; if (pA >= 0) ind.push(pA, pB, v, v, pB, b, pA, v, pB, v, b, pB); pA = v; pB = b; } };
    side(v => M.vy[v] === 0, v => M.vx[v]); side(v => M.vy[v] === n, v => M.vx[v]); side(v => M.vx[v] === 0, v => M.vy[v]); side(v => M.vx[v] === n, v => M.vy[v]);
    return { k, ix, is, pos: pos.subarray(0, vv * 3).slice(), ind: new Uint16Array(ind), mn, mx };
  }
}
// soil tile: slopes, horizon and a cavity-based albedo, RGBA8 with lit-space mips
export function packSoil(h, unit) {
  const N = 1024, st = 2.4 / N, u = unit / st, out = new Uint8Array(N * N * 4), stk = new Int32Array(N * 2 + 4), at = (i, j) => h[((j & 1023) << 10) + (i & 1023)];
  for (let i = 0; i < N; i++) { let n = 0; for (let j = N * 2 - 1; j >= 0; j--) { const z = at(i, j); while (n > 1) { const a = (at(i, stk[n - 1]) - z) / (stk[n - 1] - j), b = (at(i, stk[n - 2]) - z) / (stk[n - 2] - j); if (b >= a) n--; else break; }
    if (j < N) { const m = n ? (at(i, stk[n - 1]) - z) / (stk[n - 1] - j) * u : 0, p = (at(i + 1, j) - at(i - 1, j)) * .5 * u, q = (at(i, j + 1) - at(i, j - 1)) * .5 * u; const o = (j * N + i) * 4; out[o] = 127.5 + 127.5 * p / (Math.abs(p) + .5); out[o + 1] = 127.5 + 127.5 * q / (Math.abs(q) + .5); const H = Math.max(0, m + .2); out[o + 2] = 255 * H / (H + HA);
      const cav = (z * 4 - at(i + 5, j) - at(i - 5, j) - at(i, j + 5) - at(i, j - 5)) * unit; const rnd = ((i * 73856093 ^ j * 19349663) >>> 0) % 997 / 997; out[o + 3] = Math.max(0, Math.min(255, 128 + cav * 9000 + (rnd - .5) * 34 + (rnd > .996 ? 70 : 0))); }
    stk[n++] = j; } }
  const lv = [out]; let a = out, n = N; while (n > 4) { const m = n >> 1, b = new Uint8Array(m * m * 4); for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const o = (j * 2 * n + i * 2) * 4, q = [o, o + 4, o + n * 4, o + n * 4 + 4], t = (j * m + i) * 4; for (const c of [0, 1, 3]) b[t + c] = (a[q[0] + c] + a[q[1] + c] + a[q[2] + c] + a[q[3] + c] + 2) >> 2; let s = 0; for (const e of q) s += SIG[a[e + 2] * 4]; b[t + 2] = INV[(s * 1024 + .5) | 0] >> 2; } lv.push(b); a = b; n = m; }
  return lv;
}

// the 8 m map, brought up to date with what a second fine map says about the same ground
export function relief(l2, l1, W) {
  const o = new Float32Array(l2), e = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, xh = W.w / 2, xc = W.x0 + xh, s1 = W.s0 + W.h;
  for (let s = Math.ceil((W.s0 + 8) / 8) * 8; s < s1 - 8; s += 8) for (let x = Math.ceil((W.x0 + 8) / 8) * 8; x < W.x0 + W.w - 8; x += 8) { const k = Math.max(e(s1 - 120, s1 - 6, s), e(W.s0 + 120, W.s0 + 6, s), e(xh - 120, xh - 6, Math.abs(x - xc))); if (k >= 1) continue; let v = 0; for (let j = -3; j <= 3; j += 2) for (let i = -3; i <= 3; i += 2) v += l1[(s + j - W.s0) * W.w + x + i - W.x0]; const q = (s - L2.s0) / 8 * L2.w + (x - L2.x0) / 8; o[q] = o[q] * k + v / 16 * (1 - k); } return o; }
