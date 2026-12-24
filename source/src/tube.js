// The lava tube: floor function for physics, mesh, skylight, alcove, and the ground cut-outs at both mouths.
import * as THREE from 'three';
import { mat, VS_HEAD } from './gfx.js';
import { GROUND } from './terrain.js';
const h1 = (i, j, k = 0) => { let n = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(k, 1274126177); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967295; };
function vn(x, y, k = 0) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return ((h1(i, j, k) * (1 - u) + h1(i + 1, j, k) * u) * (1 - v) + (h1(i, j + 1, k) * (1 - u) + h1(i + 1, j + 1, k) * u) * v) * 2 - 1; }
const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export class Tube {
  constructor(route, ground, meta) {
    this.r = route; this.g = ground; this.l0 = route.K[21] - 27; this.l1 = route.K[25] + .6; this.z0 = meta.route.tz0; this.z1 = meta.route.tz1; this.len = this.l1 - this.l0; this.sky = this.l0 + this.len * .66; this.al = this.l0 + this.len * .47; this.hint = null;
  }
  half(l) { return 8.6 + 1.7 * Math.sin(l * .043 + 1) + 1.1 * Math.sin(l * .11) + 5.2 * Math.exp(-(((l - this.sky) / 15) ** 2)); }
  height(l) { return 8.4 + 1.6 * Math.sin(l * .037 + 2) + 6 * Math.exp(-(((l - this.sky) / 16) ** 2)); }
  axis(l) { const t = (l - this.l0) / this.len, u = t < 0 ? 0 : t > 1 ? 1 : t; return this.z0 + (this.z1 - this.z0) * (.35 * u + .65 * u * u * (3 - 2 * u)); }
  floorAt(l, n) { const w = this.half(l), a = Math.abs(n) / w; const m = Math.exp(-(((l - this.sky) / 9) ** 2)); let y = this.axis(l) + .9 * a * a * a + .10 * vn(l * .55, n * .55, 3) + .05 * vn(l * 1.7, n * 1.7, 4) + .55 * ss(.62, .95, a); y += m * 1.5 * Math.exp(-(((n - 5.5) / 3) ** 2)); const ramp = .75 * Math.exp(-(((l - this.l0 - this.len * .30) / 3.6) ** 2)) + .95 * Math.exp(-(((l - this.l0 - this.len * .82) / 4) ** 2)); return y + ramp * (1 - ss(4, 7, Math.abs(n))); }
  // physics: is (x, s) over the tube, and if so how high is its floor
  floor(x, s) { if (s < 1345 || s > 1735 || x < -400 || x > -190) return null; const p = this.r.project(x, s, this.hint); this.hint = p.i; if (p.l < this.l0 || p.l > this.l1 + 1.5) return null; const w = this.half(p.l); if (Math.abs(p.n) > w * 1.12 && !(Math.abs(p.l - this.al) < 7 && p.n < 0 && p.n > -w - 8)) return null; return this.floorAt(p.l, p.n); }
  build(assets, terrain) {
    const NL = 250, NA = 72, P = [], N = NA, idx = []; const r = this.r, q = { x: 0, s: 0 }; const pt = (l, n, y) => { const a = r.at(l); return [a.x + a.ds * n, y, -(a.s - a.dx * n)]; };
    for (let i = 0; i <= NL; i++) {
      const l = this.l0 + this.len * i / NL, w = this.half(l), h = this.height(l), y0 = this.axis(l);
      for (let j = 0; j < N; j++) {
        const a = j / N * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); // a = 0 right wall, +90 roof
        let n, y; if (s < 0) { n = c * w * 1.02; y = this.floorAt(l, n); } else {
          const f = Math.pow(Math.abs(s), .82); n = Math.sign(c) * Math.pow(Math.abs(c), .72) * w * 1.03; y = y0 + .9 + f * h; const e = .55 * vn(l * .16, a * 2.2, 5) + .30 * vn(l * .5, a * 5.5, 6) + .13 * vn(l * 1.6, a * 15, 7); const shelf = .34 * Math.sin((y - y0) * 2.1 + vn(l * .05, 0, 8) * 2) * (1 - f); const o = (e + shelf) * ss(0, .3, s); n += c * o; y += s * o * .8 + (s < .3 ? (this.floorAt(l, n) - y0 - .9) * (1 - s / .3) : 0);
          if (c < 0) { const al = ss(6.4, 3.6, Math.abs(l - this.al)) * ss(.72, .3, s); n -= al * 5.2; } }
        const p = pt(l, n, y); const top = this.g.h(p[0], -p[2]); if (i < NL * .14 && p[1] > top - .02) p[1] = top - .02 - .0; P.push(...p);
      }
    }
    const hole = []; const SK = this.sky; for (let i = 0; i < NL; i++) for (let j = 0; j < N; j++) { const a = i * N + j, b = i * N + (j + 1) % N, c = a + N, d = b + N; const l = this.l0 + this.len * (i + .5) / NL, an = (j + .5) / N * Math.PI * 2; const dl = (l - SK) / 4.6, dn = (an - Math.PI / 2) / .30; if (dl * dl + dn * dn < 1 + .3 * vn(l, an * 4, 9)) { hole.push(a); continue; } idx.push(a, b, c, b, d, c); }
    // lips at both mouths, so the cut ends meet the ground without a gap
    for (const i of [0, NL]) { const b0 = P.length / 3, l = this.l0 + this.len * i / NL, A = r.at(l); for (let j = 0; j < N; j++) { const k = (i * N + j) * 3, a = j / N * Math.PI * 2, c = Math.cos(a), sn = Math.sin(a); if (sn < 0) P.push(P[k], P[k + 1] - 3.2, P[k + 2]); else P.push(P[k] + A.ds * c * 2.6, P[k + 1] + sn * 2.2 - (1 - sn) * 1.2, P[k + 2] + A.dx * c * 2.6); } for (let j = 0; j < N; j++) { const a = i * N + j, b = i * N + (j + 1) % N, c = b0 + j, d = b0 + (j + 1) % N; idx.push(a, b, c, b, d, c, a, c, b, b, c, d); } }
    // skylight shaft up to the plain
    const sk = r.at(SK), base = P.length / 3, NS = 40, rows = 9, yT = this.axis(SK) + this.height(SK) - .2, surf = this.g.h(sk.x, sk.s); for (let k = 0; k < rows; k++) for (let j = 0; j < NS; j++) { const a = j / NS * 6.2832, t = k / (rows - 1), R = 5.0 + .9 * vn(a * 2.2, k * .7, 11) + 1.4 * t * t; P.push(sk.x + Math.cos(a) * R, yT - 1.6 + (surf - yT + 1.7) * t, -(sk.s + Math.sin(a) * R)); }
    for (let k = 0; k < rows - 1; k++) for (let j = 0; j < NS; j++) { const a = base + k * NS + j, b = base + k * NS + (j + 1) % NS, c = a + NS, d = b + NS; idx.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
    // make sure faces look inward
    { const p0 = pt(this.l0 + this.len * .5, 0, this.axis(this.l0 + this.len * .5) + 4), k = Math.floor(NL * .5) * N + Math.floor(N * .25); const nr = g.attributes.normal, d = (p0[0] - P[k * 3]) * nr.getX(k) + (p0[1] - P[k * 3 + 1]) * nr.getY(k) + (p0[2] - P[k * 3 + 2]) * nr.getZ(k); if (d < 0) { const a = g.index.array; for (let i = 0; i < a.length; i += 3) { const t = a[i]; a[i] = a[i + 1]; a[i + 1] = t; } g.computeVertexNormals(); } }
    this.mat = mat({ name: 'tube', uniforms: { uWall: { value: assets.wall }, uSoil: terrain.uSoil }, vs: VS_HEAD + 'in vec3 position,normal; out vec3 vP,vN; void main(){ vP=position; vN=normal; gl_Position=projectionMatrix*(viewMatrix*vec4(position,1.)); }',
      fs: `in vec3 vP,vN; uniform sampler2D uWall,uSoil; void main(){ vec3 V=cameraPosition-vP; float dist=length(V); V/=dist; vec3 N=normalize(vN); vec3 w=abs(N); w=w*w*w; w/=w.x+w.y+w.z; vec4 a=texture(uWall,vP.zy*.16),b=texture(uWall,vP.xz*.16),c=texture(uWall,vP.xy*.16); vec4 a2=texture(uWall,vP.zy*.045+.2),b2=texture(uWall,vP.xz*.045+.2),c2=texture(uWall,vP.xy*.045+.2);
        vec2 e1=(a.xy-.5)*1.3+(a2.xy-.5)*1.5,e2=(b.xy-.5)*1.3+(b2.xy-.5)*1.5,e3=(c.xy-.5)*1.3+(c2.xy-.5)*1.5; float up=smoothstep(.55,.9,N.y); float k=1.-.55*up; N=normalize(N-k*(vec3(0.,e1.y,e1.x)*w.x+vec3(e2.x,0.,e2.y)*w.y+vec3(e3.x,e3.y,0.)*w.z));
        float al=(a.z*a2.z*w.x+b.z*b2.z*w.y+c.z*c2.z*w.z); vec4 s=texture(uSoil,vP.xz*.21); N=normalize(N-up*vec3((s.x-.5)*1.1,0.,(s.y-.5)*-1.1)); vec3 A=mix(vec3(.135,.118,.104)*(.3+2.6*al),SOIL*.092*(.7+.6*s.w),up*.85);
        vec3 C=A*uFill*1.2+A*uEarthCol*.5*max(dot(N,uEarthDir),0.)*smoothstep(-30.,0.,vP.z+${(1366).toFixed(1)}); if(uLamp.w>0.){ vec3 l=lampLight(vP),ld=lampDir(vP); float nl=max(dot(N,ld),0.); vec3 H=normalize(ld+V); C+=l*(A*nl*.95+vec3(.05)*pow(max(dot(N,H),0.),40.)*nl*(1.-up)); C+=A*vec3(1.,.93,.8)*uLamp.w*.0030/(1.+.012*dist*dist)*(.6+.4*dot(N,V)); } if(uFlash.w>0.){ vec3 l,f=flashLight(vP,l); C+=A*f*max(dot(N,l),0.); }
        C*=roverShade(vP,.02)*.0+1.; oC=vec4(finish(C),1.); }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.matrixAutoUpdate = false; this.mesh.renderOrder = 8;
    // cut-outs: canyon mouth and trench wall
    const m = r.at(this.l0 + 12), e = r.at(this.l1 - 1.5), H = terrain.uHole.value; H[0].set(m.x, this.axis(this.l0 + 12), -m.s, 12.1); H[1].set(this.half(this.l0 + 12) * .985, this.height(this.l0 + 12) * 1.0 + .6, m.dx, -m.ds); H[2].set(e.x, this.z1, -e.s, 3.0); H[3].set(this.half(this.l1) * .97, this.height(this.l1) + .5, e.dx, -e.ds); H[4].set(sk.x, 0, -sk.s, 5.7);
    return this.mesh;
  }
}
