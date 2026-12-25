import * as THREE from 'three';
import { U, mat, VS_HEAD, rawTex, upload } from './gfx.js';
import { Ground, L1, L2, TILE, TN } from './terrain-core.js';
import { startCore } from './terrain-worker.js';

const LAYERS = 36;
// ground shading shared by terrain, wheel tracks and the canyon walls
export const GROUND = /* glsl */`
uniform sampler2DArray uL0; uniform sampler2D uMap,uSoil,uAlb; uniform vec4 uMapR; uniform float uQ;
struct G{ vec2 p,m; float H; float alb; float rough; };
void slot(inout G g,vec2 xs,float sc,float w,float q0){ vec4 t=texture(uSoil,xs*sc); vec2 e=t.xy*2.-1.; vec2 d=.5*e/(1.004-abs(e)); float h=HA*t.z/(1.004-t.z)-.2; g.H=max(g.H,q0+mix(-.35,h,w)); g.p+=d*w; g.alb*=1.+(t.w-.5)*.55*w; }
G ground(vec3 P,float dist,int layer,vec2 uvt){
  vec2 xs=vec2(P.x,-P.z); G g; vec3 m=texture(uMap,(xs-uMapR.xy)*uMapR.zw).xyz; g.p=decS(m.xy); g.H=decH(m.z);
  #ifdef NEAR
  if(layer>=0){ float w=1.-smoothstep(52.,70.,dist); if(w>0.){ vec3 a=textureGrad(uL0,vec3((uvt*256.+4.)/264.,float(layer)),dFdx(uvt)*.97,dFdy(uvt)*.97).xyz; g.p=mix(g.p,decS(a.xy),w); g.H=mix(g.H,decH(a.z),w); } }
  g.alb=.62+.76*texture(uAlb,(xs-uMapR.xy)*uMapR.zw).r;
  #else
  g.alb=1.;
  #endif
  float q0=g.p.y; g.rough=0.; g.m=g.p; float st=1.-smoothstep(.75,1.7,length(g.p));
  bool n0=dist<32.; float wx=n0?1.-smoothstep(9.,27.,dist):smoothstep(40.,78.,dist)*(1.-smoothstep(420.,900.,dist));
  bool n1=dist<150.; float wy=n1?.62*(1.-smoothstep(44.,130.,dist)):.7*smoothstep(240.,520.,dist)*(1.-smoothstep(5000.,9000.,dist));
  slot(g,n1?xs+vec2(3.1,1.7):xs,n1?.0671:.00181,wy*st,q0);
  slot(g,xs,n0?.41667:.01099,(n0?wx:wx*.7)*st,q0);
  g.rough=1.-max(wx,wy*.8);
  return g;
}
vec3 shadeGround(G g,vec3 P,vec3 V,float dist,float extraShade){
  float s=-P.z; vec3 N=normalize(vec3(-g.p.x,1.,g.p.y)); float t=sunTan(s)+dip(P.y); float soft=.0047+.02*g.rough*smoothstep(20.,200.,dist);
  float v=clamp((t-g.H)/(2.*soft)+.5,0.,1.)*extraShade; vec3 A=SOIL*(.118*g.alb);
  vec3 L=sunDir(t); vec3 c=vec3(0.);
  if(v>0.) c+=A*(uSunI*v*lunar(N,L,V)*(1.-.12*g.rough));
  float ao=1./(1.+2.2*max(g.H-.02,0.));
  c+=A*uEarthCol*(lunar(N,uEarthDir,V)*8.*ao*smoothstep(-.1,.3,dot(normalize(vec3(-g.m.x,1.,g.m.y)),uEarthDir)))+A*uFill*(ao*(.7+.3*N.y)*3.);
  if(uLamp.w>0.){ vec3 l=lampLight(P); c+=A*l*lunar(N,lampDir(P),V)*1.5; }
  if(uFlash.w>0.){ vec3 l,f=flashLight(P,l); c+=A*f*lunar(N,l,V); }
  if(uPtC[0].r>0.){ vec3 l,f=ptLight(0,P,l); c+=A*f*lunar(N,l,V); } if(uPtC[1].r>0.){ vec3 l,f=ptLight(1,P,l); c+=A*f*lunar(N,l,V); }
  return c;
}
`;
const VS = VS_HEAD + /* glsl */`
in vec3 position; out vec3 vP; flat out int vL; out vec2 vUv; uniform highp usampler2D uIdx; uniform vec2 uOrg;
void main(){ vec3 o=modelMatrix[3].xyz; vec3 P=position+o; vP=P; vec2 t=vec2(o.x,-o.z)-uOrg; ivec2 c=ivec2(floor((t+.01)/64.)); vL=-1;
#ifdef NEAR
 vL=int(texelFetch(uIdx,c,0).r)-1;
#endif
 vUv=(vec2(P.x,-P.z)-uOrg)/64.-vec2(c); gl_Position=projectionMatrix*(viewMatrix*vec4(P,1.)); }`;
const FS = GROUND + /* glsl */`
in vec3 vP; flat in int vL; in vec2 vUv;
#ifdef CANYON
uniform sampler2D uWall,uCut,uRim; uniform vec4 uHole[6],uCutR;
#endif
void main(){
  vec3 V=cameraPosition-vP; float dist=length(V); V/=dist;
  #ifdef CANYON
  { vec4 a=uHole[2],b=uHole[3]; vec3 d=vP-a.xyz; float u=d.x*b.z+d.z*b.w; vec2 c=vec2(d.z*b.z-d.x*b.w,d.y-b.x); if(abs(u)<a.w&&d.y>.30&&dot(c,c)<200.&&length(c)<textureLod(uRim,vec2(atan(c.y,c.x)*.1591549,.5),0.).x) discard; }
  float brow=0.; { vec2 u=(vec2(vP.x,-vP.z)-uCutR.xy)*uCutR.zw; if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){ vec2 d=textureLod(uCut,u,0.).xy; if(d.x>0.||d.x>-2.5&&vP.y<d.y+uHole[5].x-.2) discard; brow=smoothstep(-.75,-.12,d.x); } } // the tunnel mouth, with bare rock along its edge
  if(length(vP.xz-uHole[4].xz)<uHole[4].w) discard;
  #endif
  G g=ground(vP,dist,vL,vUv);
  #ifdef CANYON
  float st=length(g.p); float w=max(smoothstep(.62,1.05,st),brow); 
  if(w>0.){ vec4 a=textureGrad(uWall,vec2(vP.x,vP.y)*.085,dFdx(vP.xy)*.085,dFdy(vP.xy)*.085); vec4 b=textureGrad(uWall,vec2(vP.x,vP.y)*.021+.3,dFdx(vP.xy)*.021,dFdy(vP.xy)*.021); vec2 e=(a.xy-.5)*1.9+(b.xy-.5)*1.7; g.p+=e*w*vec2(1.,-1.)*max(1.,st*.8); g.alb=mix(g.alb,(.55+.8*a.z)*(.7+.6*b.z),w); g.H=mix(g.H,g.H-.02,w); }
  #endif
  vec3 c=shadeGround(g,vP,V,dist,dist<90.?roverShade(vP,.02):1.);
  oC=vec4(finish(c),1.); }`;

export class Terrain {
  constructor(renderer, scene, q) {
    this.r = renderer; this.scene = scene; this.q = q; this.nodes = new Map(); this.tiles = new Map(); this.free = [...Array(LAYERS).keys()]; this.flight = 0; this.want = []; this.group = new THREE.Group(); this.group.matrixAutoUpdate = false; scene.add(this.group); this.gen = 0; this.onTile = null; this.onDrop = null; this.frame = 0; this.bytes = 0;
    this.show = []; this.sel = new THREE.Vector3(1e9, 0, 0); this.ready = false;
  }
  start(base, meta, occ = []) {
    this.meta = meta; const r = this.r;
    this.uL0 = { value: rawTex(r, { array: true, w: TN, h: TN, layers: LAYERS, ifmt: 'RGB10_A2', fmt: 'RGBA', type: 'UNSIGNED_INT_2_10_10_10_REV', levels: 3, aniso: this.q.aniso }) };
    this.uIdx = { value: rawTex(r, { w: 32, h: 80, ifmt: 'R8UI', fmt: 'RED_INTEGER', type: 'UNSIGNED_BYTE', mips: [new Uint8Array(2560)], mag: 'NEAREST' }) }; this.idx = new Uint8Array(2560); this.win = 0; this.wins = [];
    this.uSoil = { value: null }; this.uMap1 = { value: null }; this.uMap2 = { value: null }; this.uAlb = { value: null };
    return new Promise((ok, bad) => {
      this.ok = ok; this.bad = bad; const on = m => { try { this.msg(m); } catch (e) { bad(e); } };
      let w = null; try { if (typeof WORKER_URL !== 'undefined' && !this.q.inline) w = new Worker(new URL(WORKER_URL, document.baseURI)); } catch (e) { w = null; }
      const init = { t: 'init', base, meta, occ };
      if (w) { let alive = false; w.onmessage = e => { alive = true; on(e.data); }; w.onerror = () => { if (alive) return; const h = startCore(on); this.post = m => h(m).catch(bad); this.post(init); }; this.post = m => w.postMessage(m); this.post(init); }
      else { const h = startCore(on); this.post = m => setTimeout(() => h(m).catch(bad), 0); this.post(init); }
    });
  }
  msg(m) {
    const r = this.r;
    if (m.t === 'bytes') { this.bytes += m.n; this.onBytes && this.onBytes(this.bytes); }
    else if (m.t === 'error') this.bad(new Error(m.message));
    else if (m.t === 'heights') { this.ground = new Ground(m.l1, m.l2, m.b, this.meta); this.rocks = m.rocks; this.uAlb.value = rawTex(r, { w: 1024, h: 2048, ifmt: 'RG8', fmt: 'RG', type: 'UNSIGNED_BYTE', mips: [m.den] }); this.makeMats(); }
    else if (m.t === 'soil') this.uSoil.value = rawTex(r, { w: 1024, h: 1024, ifmt: 'RGBA8', fmt: 'RGBA', type: 'UNSIGNED_BYTE', mips: m.mips, wrap: 'REPEAT', aniso: this.q.aniso });
    else if (m.t === 'L2') this.uMap2.value = rawTex(r, { w: 2048, h: 2048, ifmt: 'RGB10_A2', fmt: 'RGBA', type: 'UNSIGNED_INT_2_10_10_10_REV', mips: m.mips, aniso: 4 });
    else if (m.t === 'L1') this.uMap1.value = rawTex(r, { w: 2048, h: 4096, ifmt: 'RGB10_A2', fmt: 'RGBA', type: 'UNSIGNED_INT_2_10_10_10_REV', mips: m.mips, aniso: this.q.aniso });
    else if (m.t === 'win') { this.wins[1] = { L: m.L, l1: m.l1, l2: m.l2, dyn: m.dyn, rocks: m.rocks, alb: rawTex(r, { w: m.L.w / 2, h: m.L.h / 2, ifmt: 'RG8', fmt: 'RG', type: 'UNSIGNED_BYTE', mips: [m.den] }) }; }
    else if (m.t === 'win2') this.wins[1].m2 = rawTex(r, { w: 2048, h: 2048, ifmt: 'RGB10_A2', fmt: 'RGBA', type: 'UNSIGNED_INT_2_10_10_10_REV', mips: m.mips, aniso: 4 });
    else if (m.t === 'win1') { const w = this.wins[1], mx = r.getContext().getParameter(r.getContext().MAX_TEXTURE_SIZE); let { w: a, h: b } = w.L, l = m.mips; while (Math.max(a, b) > mx) { l = l.slice(1); a >>= 1; b >>= 1; } w.m1 = rawTex(r, { w: a, h: b, ifmt: 'RGB10_A2', fmt: 'RGBA', type: 'UNSIGNED_INT_2_10_10_10_REV', mips: l, aniso: this.q.aniso }); }
    else if (m.t === 'winready') { this.wins[1].ok = true; this.winOk && this.winOk(); }
    else if (m.t === 'ready') { const g = this.ground; this.wins[0] = { L: { ...L1 }, l1: g.l1, l2: g.l2, dyn: g.dyn, rocks: this.rocks, alb: this.uAlb.value, m1: this.uMap1.value, m2: this.uMap2.value, ok: true }; this.ready = true; this.ok(this); }
    else if (m.t === 'node') { if (m.gen !== this.gen) return; this.flight--; this.addNode(m); }
    else if (m.t === 'tile') { if (m.gen !== this.gen) return; this.flight--; this.addTile(m); }
  }
  makeMats() {
    const q = { value: this.q.level }; const common = { uL0: this.uL0, uSoil: this.uSoil, uAlb: this.uAlb, uIdx: this.uIdx, uQ: q, uOrg: this.uOrg = { value: new THREE.Vector2(L1.x0, L1.s0) } };
    const near = { ...common, uMap: this.uMap1, uMapR: { value: new THREE.Vector4(L1.x0 - .5, L1.s0 - .5, 1 / L1.w, 1 / L1.h) } }, far = { ...common, uMap: this.uMap2, uMapR: { value: new THREE.Vector4(L2.x0 - 4, L2.s0 - 4, 1 / (2048 * 8), 1 / (2048 * 8)) } };
    this.near = near; this.uWall = { value: null }; this.uCut = { value: null }; this.uRim = { value: null }; this.uCutR = { value: new THREE.Vector4(1e6, 1e6, 1, 1) }; this.uCutY = { value: 0 }; this.uHole = { value: [0, 0, 0, 0, 0, 0].map(() => new THREE.Vector4(0, -1e4, 0, 0)) };
    this.mNear = mat({ name: 'ground', vs: VS, fs: FS, defines: { NEAR: 1 }, uniforms: near }); this.mFar = mat({ name: 'groundFar', vs: VS, fs: FS, uniforms: far });
    this.mCanyon = mat({ name: 'canyon', vs: VS, fs: FS, defines: { NEAR: 1, CANYON: 1 }, uniforms: { ...near, uWall: this.uWall, uHole: this.uHole, uCut: this.uCut, uCutR: this.uCutR, uRim: this.uRim } });
  }
  // the country west of the strobe: fetched and worked out once, in the background
  second(base, occ) { return this.w2 || (this.w2 = new Promise(ok => { this.winOk = ok; this.post({ t: 'second', base, meta: this.meta, occ }); })); }
  use(i) {
    const w = this.wins[i], g = this.ground; Object.assign(L1, w.L); g.l1 = w.l1; g.l2 = w.l2; g.dyn = w.dyn; this.rocks = w.rocks; this.uAlb.value = w.alb; this.uMap1.value = w.m1; this.uMap2.value = w.m2; this.uOrg.value.set(L1.x0, L1.s0); this.near.uMapR.value.set(L1.x0 - .5, L1.s0 - .5, 1 / L1.w, 1 / L1.h); this.win = i; this.gen++;
    for (const [k, t] of [...this.tiles]) if (t.layer >= 0) this.dropTile(k, t); this.tiles.clear(); this.idx.fill(0); upload(this.r, this.uIdx.value, this.idx, 0); for (const n of this.nodes.values()) { this.group.remove(n.mesh); n.mesh.geometry.dispose(); } this.nodes.clear(); this.show = []; this.want = []; this.wantT = []; this.pending && this.pending.clear(); this.flight = 0; this.sel.set(1e9, 0, 0); this.dirty = true; this.post({ t: 'use', i });
  }
  key(k, x, s) { return k * 4194304 + x * 2048 + s; }
  addNode(m) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(m.pos, 3)); g.setIndex(new THREE.BufferAttribute(m.ind, 1));
    const size = 16 * 2 ** m.k, X = L2.x0 + m.ix * size, S = L2.s0 + m.is * size, inL1 = X >= L1.x0 && X + size <= L1.x0 + L1.w && S >= L1.s0 && S + size <= L1.s0 + L1.h;
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(size / 2, (m.mn + m.mx) / 2, -size / 2), Math.hypot(size * .7072, (m.mx - m.mn) / 2 + 1));
    const canyon = inL1 && m.k <= 4 && X < 160 && X + size > -480 && S + size > 1210 && S < 1480 || inL1 && m.k <= 4 && X < -150 && X + size > -340 && S + size > 1700 && S < 1830 || inL1 && m.k <= 4 && this.skyAt && X < this.skyAt.x + 8 && X + size > this.skyAt.x - 8 && S < this.skyAt.s + 8 && S + size > this.skyAt.s - 8;
    const mesh = new THREE.Mesh(g, canyon ? this.mCanyon : inL1 ? this.mNear : this.mFar); mesh.position.set(X, 0, -S); mesh.matrixAutoUpdate = false; mesh.updateMatrix(); mesh.matrixWorld.copy(mesh.matrix); mesh.matrixWorldAutoUpdate = false; mesh.visible = false; mesh.renderOrder = 10 + m.k; this.group.add(mesh);
    const key = this.key(m.k, m.ix, m.is), old = this.nodes.get(key); if (old && old.mesh) { this.group.remove(old.mesh); old.mesh.geometry.dispose(); }
    this.nodes.set(key, { mesh, k: m.k, ix: m.ix, is: m.is, mn: m.mn, mx: m.mx, X, S, size, used: this.frame, vis: old ? old.vis : false }); if (old && old.vis) mesh.visible = true; this.dirty = true;
  }
  need(k, ix, is, d) { const key = this.key(k, ix, is); if (this.nodes.has(key)) return; if (this.pending.has(key)) return; this.want.push({ k, ix, is, d, key }); }
  // choose which nodes to draw from p; Q is detail (node drawn when farther than size * Q)
  select(p, Q) {
    this.want.length = 0; const sel = []; const lim = this.q.minK || 0; const s = -p.z;
    const visit = (k, ix, is) => {
      const size = 16 * 2 ** k, X = L2.x0 + ix * size, S = L2.s0 + is * size, dx = Math.max(X - p.x, 0, p.x - X - size), ds = Math.max(S - s, 0, s - S - size);
      const n = this.nodes.get(this.key(k, ix, is)); if (!n) { this.need(k, ix, is, 0); return false; }
      const dy = Math.max(n.mn - p.y, 0, p.y - n.mx), d = Math.hypot(dx, dy, ds); n.used = this.frame;
      const inL1 = X >= L1.x0 && X + size <= L1.x0 + L1.w && S >= L1.s0 && S + size <= L1.s0 + L1.h;
      if (k > lim && (k > 5 || inL1) && d < size * Q) {
        let all = true; for (let a = 0; a < 4; a++) { const cx = ix * 2 + (a & 1), cs = is * 2 + (a >> 1); if (!this.nodes.has(this.key(k - 1, cx, cs))) { all = false; this.need(k - 1, cx, cs, d + size * .01); } }
        if (all) { for (let a = 0; a < 4; a++) visit(k - 1, ix * 2 + (a & 1), is * 2 + (a >> 1)); return true; }
      }
      sel.push(n); return true;
    };
    visit(10, 0, 0); return sel;
  }
  update(p, vel) {
    this.frame++; if (!this.ground) return; if (!this.pending) this.pending = new Set();
    if (this.dirty || (this.frame & 7) === 0 || p.distanceToSquared(this.sel) > 4) {
      this.dirty = false; this.sel.copy(p); const sel = this.select(p, this.q.lod); for (const n of this.show) n.vis = false; for (const n of sel) n.vis = true; for (const n of this.show) if (!n.vis) n.mesh.visible = false; for (const n of sel) n.mesh.visible = true; this.show = sel; this.want.sort((a, b) => a.d - b.d);
      this.tilesFor(p, vel); if (this.nodes.size > 620) this.evict();
    }
    while (this.flight < (this.q.flight || 5) && (this.wantT && this.wantT.length || this.want.length)) {
      if (this.wantT && this.wantT.length) { const t = this.wantT.shift(); if (this.tiles.has(t.key)) continue; this.tiles.set(t.key, { layer: -1, tx: t.tx, ts: t.ts, used: this.frame }); this.flight++; this.post({ t: 'tile', tx: t.tx, ts: t.ts, gen: this.gen }); }
      else { const n = this.want.shift(); if (this.nodes.has(n.key) || this.pending.has(n.key)) continue; this.pending.add(n.key); this.flight++; this.post({ t: 'node', k: n.k, ix: n.ix, is: n.is, gen: this.gen }); setTimeout(() => this.pending.delete(n.key), 4000); }
    }
  }
  tilesFor(p, vel) {
    const s = -p.z, R = 84, l = []; const lead = vel ? 5 : 0, px = p.x + (vel ? vel.x * lead : 0), ps = s + (vel ? -vel.z * lead : 0);
    const add = (x, y, r) => { for (let ts = Math.floor((y - r - L1.s0) / TILE); ts <= Math.floor((y + r - L1.s0) / TILE); ts++) for (let tx = Math.floor((x - r - L1.x0) / TILE); tx <= Math.floor((x + r - L1.x0) / TILE); tx++) { if (tx < 0 || ts < 0 || tx >= L1.w / TILE || ts >= L1.h / TILE - 1) continue; const X = L1.x0 + tx * TILE, S = L1.s0 + ts * TILE, d = Math.hypot(Math.max(X - x, 0, x - X - TILE), Math.max(S - y, 0, y - S - TILE)); if (d > r) continue; const key = ts * 32 + tx, t = this.tiles.get(key); if (t) t.used = this.frame; else l.push({ tx, ts, key, d }); } };
    add(p.x, s, R); if (vel) add(px, ps, 60); l.sort((a, b) => a.d - b.d); this.wantT = l;
  }
  addTile(m) {
    const key = m.ts * 32 + m.tx; let t = this.tiles.get(key); if (!t) return;
    if (t.layer < 0) { if (!this.free.length) { let o = null, ok = null; for (const [k, q] of this.tiles) if (q.layer >= 0 && (!o || q.used < o.used)) { o = q; ok = k; } this.dropTile(ok, o); } t.layer = this.free.pop(); }
    m.mips.forEach((d, i) => upload(this.r, this.uL0.value, d, i, t.layer)); this.idx[key] = t.layer + 1; upload(this.r, this.uIdx.value, this.idx, 0); t.inst = this.keep ? this.keep(m.inst) : m.inst; t.small = null; this.onTile && this.onTile(key, t.inst);
  }
  dropTile(key, t) { this.idx[key] = 0; this.free.push(t.layer); this.tiles.delete(key); this.onDrop && this.onDrop(key); }
  evict() { const a = [...this.nodes.entries()].filter(e => !e[1].vis && e[1].k < 9).sort((x, y) => x[1].used - y[1].used); for (let i = 0; i < 140 && i < a.length; i++) { const n = a[i][1]; this.group.remove(n.mesh); n.mesh.geometry.dispose(); this.nodes.delete(a[i][0]); } }
  // blast a new crater into the world and rebuild what it touches
  crater(x, s, D, dr = .17, g = .05) {
    const c = { x, s, D, dr, g }; this.ground.dyn.push(c); this.post({ t: 'crater', c }); const R = D * 1.65;
    for (const [key, t] of this.tiles) { const X = L1.x0 + t.tx * TILE, S = L1.s0 + t.ts * TILE; if (t.layer < 0 || x + R < X || x - R > X + TILE || s + R < S || s - R - 40 > S + TILE) continue; this.flight++; this.post({ t: 'tile', tx: t.tx, ts: t.ts, gen: this.gen }); }
    for (const [key, n] of this.nodes) { if (n.k > 4 || x + R < n.X || x - R > n.X + n.size || s + R < n.S || s - R > n.S + n.size) continue; if (n.vis || n.k <= 2) { this.flight++; this.post({ t: 'node', k: n.k, ix: n.ix, is: n.is, gen: this.gen }); } else { this.group.remove(n.mesh); n.mesh.geometry.dispose(); this.nodes.delete(key); } }
  }
  settled() { return this.ready && this.flight <= 0 && !this.want.length && !(this.wantT && this.wantT.length); }
}
