// The lava tube. One set of cross-sections is used for everything: the mesh, the floor the wheels feel, the walls that stop the
// frame, and the opening cut into the canyon side. What the headlights show is what is there.
import * as THREE from 'three';
import { mat, VS_HEAD } from './gfx.js';
import { GROUND } from './terrain.js';
const h1 = (i, j, k = 0) => { let n = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(k, 1274126177); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967295; };
function vn(x, y, k = 0) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return ((h1(i, j, k) * (1 - u) + h1(i + 1, j, k) * u) * (1 - v) + (h1(i, j + 1, k) * (1 - u) + h1(i + 1, j + 1, k) * u) * v) * 2 - 1; }
const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;
const NF = 34, NW = 40, FF = NF + 1, WW = NW + 1; // cells across the floor, and up one wall, over the roof and down the other
export class Tube {
  constructor(route, ground, meta) {
    const r = this.r = route, g = this.g = ground; this.l0 = r.K[21] - 27; this.l1 = r.K[25] + .6; this.lE = this.l1 + 1.7; this.z0 = meta.route.tz0; this.z1 = meta.route.tz1; this.len = this.l1 - this.l0; this.sky = this.l0 + this.len * .66; this.al = this.l0 + this.len * .47;
    this.sk = r.at(this.sky);
    // the stretch of route points that can matter here
    this.ia = 0; while (r.l[this.ia] < this.l0 - 14) this.ia++; this.ib = this.ia; while (this.ib < r.n - 2 && r.l[this.ib] < this.lE + 14) this.ib++; this.hint = this.ia;
    // cross-sections: close together at both openings, further apart between them
    const R = []; for (let l = this.l0; l < this.l1 - .45; l += l < this.l0 + 27 ? .8 : l > this.l1 - 13 ? .85 : 1.72) R.push(l); this.nw = R.length; R.push(this.l1, this.l1 + .55, this.l1 + 1.1, this.lE); const n = R.length; this.L = Float64Array.from(R);
    this.look = new Uint16Array(Math.ceil(this.lE - this.l0) + 2); for (let q = 0, i = 0; q < this.look.length; q++) { while (i < n - 2 && this.L[i + 1] <= this.l0 + q) i++; this.look[q] = i; }
    this.wl = new Float32Array(n); this.wr = new Float32Array(n); for (let i = 0; i < n; i++) { const l = R[i], w = this.half(l) * 1.02; this.wr[i] = w; this.wl[i] = w + 5.2 * this.alcove(l); }
    // the floor starts at the height of the canyon floor outside and ends at the height of the trench beyond, so neither end has a step
    const F = this.F = new Float32Array(n * FF), A = r.at(this.l0), E = r.at(this.lE), a0 = [], a1 = [], a2 = []; const nAt = (i, j) => { const u = j / NF * 2 - 1; return u < 0 ? u * this.wl[i] : u * this.wr[i]; };
    for (let j = 0; j < FF; j++) { const p = nAt(0, j), q = nAt(n - 1, j); a0.push(g.base(A.x + A.ds * p, A.s - A.dx * p) - this.shape(this.l0, p)); a1.push(g.small(A.x + A.ds * p, A.s - A.dx * p)); a2.push(g.h(E.x + E.ds * q, E.s - E.dx * q) - this.shape(this.lE, q)); }
    for (let i = 0; i < n; i++) for (let j = 0; j < FF; j++) { const l = R[i], d = l - this.l0; F[i * FF + j] = this.shape(l, nAt(i, j)) + a0[j] * (1 - ss(0, 12, d)) + a1[j] * (1 - ss(0, 2.4, d)) + a2[j] * ss(this.l1 - 9, this.lE, l); }
    // walls and roof, as (across, height) pairs
    const Wn = this.Wn = new Float32Array(this.nw * WW + WW), Wy = this.Wy = new Float32Array(Wn.length);
    for (let i = 0; i <= this.nw; i++) { const l = R[i], w = this.half(l), h = this.height(l), y0 = this.axis(l), al = this.alcove(l), eR = F[i * FF + NF], eL = F[i * FF];
      for (let k = 0; k < WW; k++) { const a = k / NW * Math.PI, c = Math.cos(a), s = Math.sin(a), o = i * WW + k; if (k === 0) { Wn[o] = this.wr[i]; Wy[o] = eR; continue; } if (k === NW) { Wn[o] = -this.wl[i]; Wy[o] = eL; continue; }
        const f = Math.pow(s, .82); let x = Math.sign(c) * Math.pow(Math.abs(c), .72) * w * 1.03, y = y0 + .9 + f * h; const e = .55 * vn(l * .16, a * 2.2, 5) + .30 * vn(l * .5, a * 5.5, 6) + .13 * vn(l * 1.6, a * 15, 7), shelf = .34 * Math.sin((y - y0) * 2.1 + vn(l * .05, 0, 8) * 2) * (1 - f), d = (e + shelf) * ss(0, .3, s);
        x += c * d; y += s * d * .8 + (s < .3 ? ((c > 0 ? eR : eL) - y0 - .9) * (1 - s / .3) : 0); if (c < 0) x -= al * 5.2 * ss(.72, .3, s); Wn[o] = x; Wy[o] = y; } }
    // where the walls stop the frame: the closest rock between bumper and helmet height, and how much rock there is above the floor there
    this.sR = new Float32Array(n); this.sL = new Float32Array(n); this.cR = new Float32Array(n); this.cL = new Float32Array(n);
    for (let i = 0; i < n; i++) { const m = Math.min(i, this.nw), B = r.at(R[i]); let a = 99, b = 99; for (let k = 0; k < WW; k++) { const x = Wn[m * WW + k], y = Wy[m * WW + k]; if (x > 0) { if (y > F[i * FF + NF] + .15 && y < F[i * FF + NF] + 2.1) a = Math.min(a, x); } else if (y > F[i * FF] + .15 && y < F[i * FF] + 2.1) b = Math.min(b, -x); } this.sR[i] = Math.min(a, this.wr[i]); this.sL[i] = Math.min(b, this.wl[i]); const H = x => g.h(B.x + B.ds * x, B.s - B.dx * x); this.cR[i] = R[i] > this.l1 ? 0 : H(this.wr[i] + .5) - F[i * FF + NF]; this.cL[i] = R[i] > this.l1 ? 0 : H(-this.wl[i] - .5) - F[i * FF]; }
  }
  half(l) { return 8.6 + 1.7 * Math.sin(l * .043 + 1) + 1.1 * Math.sin(l * .11) + 5.2 * Math.exp(-(((l - this.sky) / 15) ** 2)); }
  height(l) { return 8.4 + 1.6 * Math.sin(l * .037 + 2) + 6 * Math.exp(-(((l - this.sky) / 16) ** 2)); }
  axis(l) { const t = (l - this.l0) / this.len, u = t < 0 ? 0 : t > 1 ? 1 : t; return this.z0 + (this.z1 - this.z0) * (.35 * u + .65 * u * u * (3 - 2 * u)); }
  alcove(l) { return ss(6.4, 3.6, Math.abs(l - this.al)); }
  // floor before it is fitted to the ground at each end: banked sides, a fall of rubble under the skylight, two long swells too gentle to throw you
  shape(l, n) { const a = Math.min(1, Math.abs(n) / this.half(l)), b = n < 0 ? 1 - .92 * this.alcove(l) : 1; return this.axis(l) + (.42 * a * a * a + .30 * ss(.72, 1, a)) * b + .05 * vn(l * .42, n * .42, 3) + 1.4 * Math.exp(-(((l - this.sky) / 9) ** 2) - (((n - 7.6) / 2.8) ** 2)) + .55 * Math.exp(-(((l - this.l0 - this.len * .30) / 10) ** 2)) + .65 * Math.exp(-(((l - this.l0 - this.len * .82) / 11) ** 2)); }
  ring(l) { const n = this.L.length; let i = this.look[clamp(Math.floor(l - this.l0), 0, this.look.length - 1)]; while (i < n - 2 && this.L[i + 1] <= l) i++; return i; }
  mixAt(A, l) { const i = this.ring(l), t = clamp((l - this.L[i]) / (this.L[i + 1] - this.L[i]), 0, 1); return A[i] + (A[i + 1] - A[i]) * t; }
  floorAt(l, n) { const i = this.ring(l), t = clamp((l - this.L[i]) / (this.L[i + 1] - this.L[i]), 0, 1), F = this.F; const at = k => { const u = (clamp(n / (n < 0 ? this.wl[k] : this.wr[k]), -1, 1) + 1) * .5 * NF, j = Math.min(NF - 1, u | 0), o = k * FF + j; return F[o] + (F[o + 1] - F[o]) * (u - j); }; const a = at(i); return a + (at(i + 1) - a) * t; }
  // underside of the roof over a point; below the floor once past the foot of a wall
  roofRing(i, n) { const o = Math.min(i, this.nw) * WW, X = this.Wn, Y = this.Wy; let y = 1e9; for (let k = o; k < o + NW; k++) { const a = X[k], b = X[k + 1]; if (n > a !== n > b) y = Math.min(y, Y[k] + (Y[k + 1] - Y[k]) * (n - a) / (b - a)); } if (y < 1e8) return y; return n > 0 ? Y[o] - (n - X[o]) * 4 : Y[o + NW] - (X[o + NW] - n) * 4; }
  roofAt(l, n) { const i = this.ring(l), t = clamp((l - this.L[i]) / (this.L[i + 1] - this.L[i]), 0, 1); return lerp(this.roofRing(i, n), this.roofRing(i + 1, n), t); }
  // nearest point on the centre line, found from the last one; searches the whole tunnel again if that was somewhere else
  loc(x, s) {
    const R = this.r, find = (a, b) => { let m = 1e18, k = a; for (let i = a; i <= b; i++) { const d = (R.x[i] - x) ** 2 + (R.s[i] - s) ** 2; if (d < m) { m = d; k = i; } } return k; }; const a = Math.max(this.ia, this.hint - 4), b = Math.min(this.ib, this.hint + 4); let k = find(a, b); if (k === a && a > this.ia || k === b && b < this.ib) k = find(this.ia, this.ib); this.hint = k;
    const ex = R.x[k + 1] - R.x[k], es = R.s[k + 1] - R.s[k], L = Math.hypot(ex, es) || 1, t = ((x - R.x[k]) * ex + (s - R.s[k]) * es) / (L * L); P.l = R.l[k] + clamp(t, -1, 1.5) * L; P.n = ((x - R.x[k]) * es - (s - R.s[k]) * ex) / L; P.dx = ex / L; P.ds = es / L; return P;
  }
  // height to stand on at (x, s) for something at height y, where h is the open ground there
  under(x, s, y, h) {
    const p = this.loc(x, s); if (p.l < this.l0 || p.l > this.lE) return h; const a = Math.abs(p.n) - this.mixAt(p.n < 0 ? this.wl : this.wr, p.l); if (a > 2.4) return h; const f = this.floorAt(p.l, p.n);
    if (a > 0) return h - f > 1.1 && y < h - .3 ? f : h; // past the foot of the wall: still the tunnel if there is rock overhead
    if (p.l > this.l1 - .3 || y === undefined || y < h - 1.5) return f; return h < this.roofAt(p.l, p.n) ? f : h; // open sky over the cut
  }
  inside(x, s, y) { if (s < 1335 || s > 1745 || x < -400 || x > -190) return false; const p = this.loc(x, s); return p.l > this.l0 && p.l < this.l1 && Math.abs(p.n) < this.mixAt(p.n < 0 ? this.wl : this.wr, p.l) + 1 && y < this.g.h(x, s) - 2.5; }
  // the wall beside (x, s): how far past it the point is, and the way back in
  wall(x, s, y) { if (s < 1345 || s > 1735 || x < -400 || x > -190) return null; const p = this.loc(x, s); if (p.l < this.l0 + .5 || p.l > this.l1) return null; const L = p.n < 0, pen = Math.abs(p.n) - this.mixAt(L ? this.sL : this.sR, p.l); if (pen <= 0 || pen > 3 || this.mixAt(L ? this.cL : this.cR, p.l) < .9 || y > this.floorAt(p.l, p.n) + 9) return null; const k = L ? 1 : -1; W.pen = pen; W.x = p.ds * k; W.s = -p.dx * k; return W; }
  // stones that stood on the ground that has been opened up, at either end or round the skylight
  gone(x, s, y) { if (s < 1335 || s > 1745 || x < -400 || x > -190) return false; if (Math.hypot(x - this.sk.x, s - this.sk.s) < 7.6) return true; const p = this.loc(x, s); if (p.l < this.l0 - .2 || p.l > this.lE) return false; const w = this.mixAt(p.n < 0 ? this.wl : this.wr, p.l); return Math.abs(p.n) < w + .3 && y < this.roofAt(p.l, clamp(p.n, -w, w)) + .5; }
  build(assets, terrain) {
    const r = this.r, P = [], T = [], idx = []; const put = (l, n, y, cover) => { const a = r.at(l), x = a.x + a.ds * n, s = a.s - a.dx * n; P.push(x, y, -s); T.push(cover || 0, l - this.l0, y - this.axis(l), n); }; const quad = (a, b, c, d) => idx.push(a, b, c, b, d, c);
    // floor, tucked under the ground a little way past each end
    { const n = this.L.length, X = [[this.l0 - 1.1, 0], ...[...this.L].map((l, i) => [l, i]), [this.lE + .9, n - 1]]; X.forEach(([l, i], q) => { for (let j = 0; j < FF; j++) { const u = j / NF * 2 - 1, x = u < 0 ? u * this.wl[i] : u * this.wr[i]; if (q === 0 || q === X.length - 1) { const a = r.at(l); put(l, x, this.g.h(a.x + a.ds * x, a.s - a.dx * x) - .16, 9); } else put(l, x, this.F[i * FF + j], 9); } }); for (let q = 0; q < X.length - 1; q++) for (let j = 0; j < NF; j++) { const a = q * FF + j; quad(a, a + FF, a + 1, a + FF + 1); } }
    // walls and roof; near the mouth every point knows how much rock is over it, and what would stand in the open is not drawn
    { const b = P.length / 3; for (let i = 0; i <= this.nw; i++) for (let k = 0; k < WW; k++) { const o = i * WW + k, l = this.L[i]; put(l, this.Wn[o], this.Wy[o], l < this.l0 + 34 ? undefined : 9); } for (let i = 0; i < this.nw; i++) for (let k = 0; k < NW; k++) { const a = b + i * WW + k; quad(a, a + WW, a + 1, a + WW + 1); } }
    // skylight: a shaft from the roof to the plain
    const sk = this.sk, base = P.length / 3, NS = 48, rows = 12, SR = a => 5.1 + .55 * Math.sin(a * 2 + 1.1) + .35 * Math.sin(a * 5 + .4); { for (let q = 0; q < rows; q++) for (let j = 0; j < NS; j++) { const a = j / NS * 6.2832, t = q / (rows - 1), n0 = vn(Math.cos(a) * 2.2 + 9, Math.sin(a) * 2.2 + q * .55, 11), R = SR(a) + (q ? .55 * n0 : 0) + .5 * t, x = sk.x + Math.cos(a) * R, s = sk.s + Math.sin(a) * R; const p = this.loc(x, s), y0 = this.roofAt(p.l, p.n) - .35, y1 = this.g.h(x, s) + .03; P.push(x, lerp(y0, y1, t), -s); T.push(9, this.sky - this.l0, lerp(y0, y1, t) - this.axis(this.sky), 100 + (y1 - lerp(y0, y1, t))); } for (let q = 0; q < rows - 1; q++) for (let j = 0; j < NS; j++) { const a = base + q * NS + j, b = base + q * NS + (j + 1) % NS; quad(a, b, a + NS, b + NS); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('info', new THREE.Float32BufferAttribute(T, 4)); g.setIndex(idx); g.computeVertexNormals();
    { // every part has to face the driver
      const nr = g.attributes.normal, a = g.index.array, mid = r.at(this.l0 + this.len * .5), flip = (from, to) => { for (let i = from; i < to; i += 3) { const t = a[i]; a[i] = a[i + 1]; a[i + 1] = t; } }; const nFloor = (this.L.length + 1) * NF * 6, nWall = nFloor + this.nw * NW * 6; const fv = 40 * FF + 17, wv = (this.L.length + 2) * FF + (this.nw >> 1) * WW + (NW >> 1), sv = base + 5 * NS;
      if (nr.getY(fv) < 0) flip(0, nFloor); if (nr.getY(wv) > 0) flip(nFloor, nWall); if (nr.getX(sv) * (sk.x - P[sv * 3]) + nr.getZ(sv) * (-sk.s - P[sv * 3 + 2]) < 0) flip(nWall, a.length); g.computeVertexNormals(); }
    g.computeBoundingSphere(); const o0 = r.at(this.l0), o1 = r.at(this.lE), edge = this.mouth(terrain);
    this.mat = mat({ name: 'tube', defines: { NEAR: 1 }, uniforms: { ...terrain.near, uWall: { value: assets.wall }, uEnds: { value: new THREE.Vector4(this.len, this.sky - this.l0, edge - this.l0, 0) }, uIn: { value: new THREE.Vector4(o0.x, o0.s, o0.dx, o0.ds) }, uOut: { value: new THREE.Vector4(o1.x, o1.s, o1.dx, o1.ds) }, uIn2: { value: this.axis(this.l0) }, uSky: { value: new THREE.Vector4(sk.x, -sk.s, 0, 0) }, uCut: terrain.uCut, uCutR: terrain.uCutR }, vs: VS_HEAD + 'in vec3 position,normal; in vec4 info; out vec3 vP,vN; out vec4 vT; void main(){ vP=position; vN=normal; vT=info; gl_Position=projectionMatrix*(viewMatrix*vec4(position,1.)); }',
      fs: GROUND + /* glsl */`in vec3 vP,vN; in vec4 vT; uniform sampler2D uWall,uCut; uniform vec4 uEnds,uIn,uOut,uSky,uCutR; uniform float uIn2;
      void main(){
        vec3 N0=normalize(vN); if(vT.x<1.){ float up=textureLod(uCut,(vec2(vP.x,-vP.z)-uCutR.xy)*uCutR.zw,0.).y+uIn2; if(up-vP.y<mix(-.10,.01,smoothstep(-.25,-.65,N0.y))) discard; } // walls end where the ground outside does
        bool shaft=vT.w>50.; vec2 sq=vP.xz-uSky.xy; float sr=length(sq); if(!shaft&&vT.z>5.&&sr<8.){ float a=atan(-sq.y,sq.x); if(sr<5.1+.55*sin(a*2.+1.1)+.35*sin(a*5.+.4)) discard; }
        vec3 V=cameraPosition-vP; float dist=length(V); V/=dist; vec3 N=N0; vec3 w=abs(N); w=w*w*w; w/=w.x+w.y+w.z; vec4 a=texture(uWall,vP.zy*.16),b=texture(uWall,vP.xz*.16),c=texture(uWall,vP.xy*.16); vec4 a2=texture(uWall,vP.zy*.045+.2),b2=texture(uWall,vP.xz*.045+.2),c2=texture(uWall,vP.xy*.045+.2);
        vec2 e1=(a.xy-.5)*.95+(a2.xy-.5)*1.25,e2=(b.xy-.5)*.95+(b2.xy-.5)*1.25,e3=(c.xy-.5)*.95+(c2.xy-.5)*1.25; float up=smoothstep(.55,.9,N0.y); float k=1.-.68*up; N=normalize(N-k*(vec3(0.,e1.y,e1.x)*w.x+vec3(e2.x,0.,e2.y)*w.y+vec3(e3.x,e3.y,0.)*w.z));
        float al=(a.z*a2.z*w.x+b.z*b2.z*w.y+c.z*c2.z*w.z); vec4 s=texture(uSoil,vP.xz*.21); N=normalize(N-up*vec3((s.x-.5)*1.1,0.,(s.y-.5)*-1.1)); vec3 A=mix(vec3(.124,.115,.107)*(.3+2.6*al),SOIL*.100*(.7+.6*s.w),up*.85);
        // sky seen from here: all of it in the open cut, then less and less; a little at the far end and under the skylight
        float inn=vT.y,q=max(inn-10.,0.)*.115,e=max(uEnds.x-inn,0.)*.13,z=(inn-uEnds.y)*.13; float sky=min(1.,1./(1.+q*q)+1./(1.+e*e)+.30/(1.+z*z)); 
        // earthlight comes in low from behind and reaches some way past the brow
        float ev=smoothstep(1.3,-1.3,(inn-uEnds.z)*.646+vT.z-uEnds.w)*.46; if(shaft){ sky=max(sky,.8/(1.+.02*(vT.w-100.)*(vT.w-100.))); vec2 h=normalize(uEarthDir.xz); float pe=dot(sq,h); float ch=-pe+sqrt(max(0.,36.-dot(sq,sq)+pe*pe)); ev=smoothstep(.5,-.5,vT.w-100.-ch*.63)*.6; }
        vec3 C=A*uFill*2.*sky+A*uEarthCol*lunar(N,uEarthDir,V)*8.*ev;
        if(uLamp.w>0.){ vec3 l=lampLight(vP),ld=lampDir(vP); vec3 r=uLamp.xyz-vP; l*=1.+.0075*min(dot(r,r),1000.)*smoothstep(4.,24.,inn); float nl=max(dot(N,ld),0.); vec3 H=normalize(ld+V); C+=l*(A*nl*1.1+vec3(.05)*pow(max(dot(N,H),0.),40.)*nl*(1.-up)); C+=A*vec3(1.,.93,.8)*uLamp.w*.0042/(1.+.010*dist*dist)*(.6+.4*dot(N,V)); }
        if(uFlash.w>0.){ vec3 l,f=flashLight(vP,l); C+=A*f*max(dot(N,l),0.); }
        // dust from outside lies over the lava for the first few metres, so there is no line where one ground ends and the other begins
        float du=up*max(smoothstep(15.,3.,inn+(al*a2.w-.25)*9.+abs(vT.w)*.25),smoothstep(8.,1.2,uEnds.x+1.7-inn+(al*a2.w-.25)*7.+abs(vT.w)*.15)); if(du>.004){ vec2 xs=vec2(vP.x,-vP.z); G g; g.p=vec2(-N0.x,N0.z)/max(N0.y,.4); g.m=g.p; g.rough=0.; g.H=-.2; g.alb=.62+.76*texture(uAlb,(xs-uMapR.xy)*uMapR.zw).r; float q0=g.p.y; slot(g,xs+vec2(3.1,1.7),.0671,.62*(1.-smoothstep(44.,130.,dist)),q0); slot(g,xs,.41667,1.-smoothstep(9.,27.,dist),q0);
          vec2 xo=inn<50.?xs-uIn.zw*(max(dot(xs-uIn.xy,uIn.zw),0.)+.8):xs+uOut.zw*(max(dot(uOut.xy-xs,uOut.zw),0.)+.8); float Ho=max(decH(texture(uMap,(xo-uMapR.xy)*uMapR.zw).z),0.); g.H=max(g.H,Ho); float ao=sky/(1.+2.2*max(g.H-.02,0.)); g.H=.02+(1./max(ao,.02)-1.)/2.2; C=mix(C,shadeGround(g,vP,V,dist,roverShade(vP,.02)),du); }
        oC=vec4(finish(C),1.); }` });
    this.mat.uniforms.uEnds.value.w = this.roofAt(edge, 0) - this.axis(edge);
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.matrixAutoUpdate = false; this.mesh.renderOrder = 8;
    // the far end, and the top of the skylight
    const e = r.at(this.l1 - 1.5), H = terrain.uHole.value, cy = this.height(this.l1) * .42; H[2].set(e.x, this.z1, -e.s, 3.0); H[3].set(cy, 0, e.dx, -e.ds); terrain.uRim.value = this.rim(this.z1 + cy); H[4].set(sk.x, 0, -sk.s, 6.9);
    return this.mesh;
  }
  // outline of the far end, as distance from a point in the middle of it at each angle
  rim(cy) {
    const N = 128, D = new Uint16Array(N), o = this.nw * WW, X = [...this.Wn.slice(o, o + WW)], Y = [...this.Wy.slice(o, o + WW)]; X.push(X[0]); Y.push(Y[0]); for (let i = 0; i < N; i++) { const a = (i + .5) / N * 6.283185, c = Math.cos(a), s = Math.sin(a); let m = 30; for (let k = 0; k < X.length - 1; k++) { const ax = X[k], ay = Y[k] - cy, bx = X[k + 1] - ax, by = Y[k + 1] - Y[k], q = c * by - s * bx; if (Math.abs(q) < 1e-6) continue; const d = (ax * by - ay * bx) / q, u = (ax * s - ay * c) / q; if (d > 0 && u >= -1e-4 && u <= 1.0001) m = Math.min(m, d); } D[i] = THREE.DataUtils.toHalfFloat(m - .03); }
    const t = new THREE.DataTexture(D, N, 1, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = false; t.needsUpdate = true; return t;
  }
  // The mouth: a map, over the first 34 m, of how far the canyon side is inside the tunnel (above zero: opened up) and how high it stands. Returns where the roof begins.
  mouth(terrain) {
    const A = this.r.at(this.l0), B = this.r.at(this.l0 + 34), m = 14, x0 = Math.min(A.x, B.x) - m, s0 = Math.min(A.s, B.s) - m, st = .25, w = Math.ceil((Math.max(A.x, B.x) + m - x0) / st), h = Math.ceil((Math.max(A.s, B.s) + m - s0) / st), D = new Uint16Array(w * h * 2), half = THREE.DataUtils.toHalfFloat; const y0 = this.axis(this.l0), X = this.Wn, Y = this.Wy;
    const away = (i, n, y) => { const o = Math.min(i, this.nw) * WW; let d = 1e9, c = 0; for (let k = o; k < o + NW; k++) { const ax = X[k], ay = Y[k], bx = X[k + 1] - ax, by = Y[k + 1] - ay, t = clamp(((n - ax) * bx + (y - ay) * by) / (bx * bx + by * by || 1), 0, 1); d = Math.min(d, Math.hypot(n - ax - bx * t, y - ay - by * t)); if (n > ax !== n > ax + bx && y < ay + by * (n - ax) / bx) c++; } return c & 1 ? d : -d; };
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = x0 + (i + .5) * st, s = s0 + (j + .5) * st, p = this.loc(x, s), l = p.l, n = p.n, y = this.g.h(x, s), o = (j * w + i) * 2; let d = -8; if (l > this.l0 - 3 && l < this.l0 + 33 && Math.abs(n) < 13) { const q = Math.max(l, this.l0), k = this.ring(q), t = clamp((q - this.L[k]) / (this.L[k + 1] - this.L[k]), 0, 1), W = this.mixAt(n < 0 ? this.wl : this.wr, q); d = Math.min(lerp(away(k, n, y), away(k + 1, n, y), t) - .10 - .10 * (1 + vn(l * 1.1, n * 1.1 + y, 21)), (l - this.l0) * 5, (y - this.floorAt(q, n) + .03) * 6, (W - Math.abs(n)) * 2); } D[o] = half(clamp(d, -8, 8)); D[o + 1] = half(clamp(y - y0, -60, 60)); }
    const t = new THREE.DataTexture(D, w, h, THREE.RGFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; terrain.uCut.value = t; terrain.uHole && terrain.uHole.value[5].set(y0, 0, 0, 0); terrain.uCutR.value.set(x0, s0, 1 / (w * st), 1 / (h * st));
    let l = this.l0 + 2; for (; l < this.l0 + 33; l += .25) { const a = this.r.at(l); if (this.g.h(a.x, a.s) > this.roofAt(l, 0)) break; } return l;
  }
}
const P = { l: 0, n: 0, dx: 0, ds: 0 }, W = { pen: 0, x: 0, s: 0 };
