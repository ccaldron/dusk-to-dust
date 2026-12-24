// The way west: arclength lookups along the generated route.
export class Route {
  constructor(r) {
    const p = r.pts, n = p.length / 3; this.n = n; this.x = new Float32Array(n); this.s = new Float32Array(n); this.y = new Float32Array(n); this.l = new Float32Array(n); this.key = r.key; this.meta = r;
    for (let i = 0; i < n; i++) { this.x[i] = p[i * 3]; this.s[i] = p[i * 3 + 1]; this.y[i] = p[i * 3 + 2]; this.l[i] = i ? this.l[i - 1] + Math.hypot(this.x[i] - this.x[i - 1], this.s[i] - this.s[i - 1]) : 0; } this.len = this.l[n - 1]; this.i = 0;
    this.K = r.key.map(k => this.project(k[1], k[2], null).l); // arclength of every control point
  }
  // nearest point; hint = index to search near (null = everywhere)
  project(x, s, hint) {
    let a = 0, b = this.n - 1; if (hint !== null && hint !== undefined) { a = Math.max(0, hint - 40); b = Math.min(this.n - 1, hint + 60); }
    let m = 1e18, k = a; for (let i = a; i <= b; i++) { const d = (this.x[i] - x) ** 2 + (this.s[i] - s) ** 2; if (d < m) { m = d; k = i; } }
    const j = k < this.n - 1 ? k : k - 1, ex = this.x[j + 1] - this.x[j], es = this.s[j + 1] - this.s[j], el = ex * ex + es * es || 1, t = Math.max(-1, Math.min(1.5, ((x - this.x[j]) * ex + (s - this.s[j]) * es) / el)), L = Math.sqrt(el);
    return { i: k, l: this.l[j] + t * L, d: Math.sqrt(m), n: ((x - this.x[j]) * es - (s - this.s[j]) * ex) / L, dx: ex / L, ds: es / L };
  }
  at(l) { l = Math.max(0, Math.min(this.len - .01, l)); let a = 0, b = this.n - 1; while (b - a > 1) { const m = (a + b) >> 1; if (this.l[m] <= l) a = m; else b = m; } const t = (l - this.l[a]) / (this.l[b] - this.l[a] || 1), dx = this.x[b] - this.x[a], ds = this.s[b] - this.s[a], L = Math.hypot(dx, ds) || 1; return { x: this.x[a] + dx * t, s: this.s[a] + ds * t, y: this.y[a] + (this.y[b] - this.y[a]) * t, yaw: Math.atan2(dx, ds), dx: dx / L, ds: ds / L, i: a }; }
}
