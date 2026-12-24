import * as THREE from 'three';
import { U, mat, VS_HEAD, sunHeight } from './gfx.js';
export class Sky {
  constructor(scene, assets) {
    this.g = new THREE.Group(); scene.add(this.g); const g = this.g; this.night = { value: 0 }; this.frac = { value: 1 }; this.e = { value: .09 }; this.dust = { value: .25 };
    // Milky Way + zodiacal light
    const dome = new THREE.Mesh(new THREE.SphereGeometry(16000, 40, 20), mat({ name: 'milkyway', uniforms: { uT: { value: assets.milkyway }, uE: this.e, uF: this.frac }, vs: VS_HEAD + 'in vec3 position; out vec3 d; void main(){ d=position; gl_Position=projectionMatrix*(viewMatrix*(modelMatrix*vec4(position,1.))); }',
      fs: `in vec3 d; uniform sampler2D uT; uniform float uE,uF; void main(){ vec3 n=normalize(d); float a=atan(n.z,n.x)/6.2831853; a=a<0.?a+1.:a; vec2 uv=vec2(a,.5-asin(clamp(n.y,-1.,1.))/3.14159265); vec3 c=textureLod(uT,vec2(uv.x,uv.y),0.).rgb; c*=c; vec3 L=sunDir(uE); float th=acos(clamp(dot(n,L),-1.,1.)); vec3 ax=vec3(-.2419,.9703,0.); float off=length(n-L-ax*dot(n-L,ax)); float z=exp(-th/.16)*.0060+exp(-th/.55-off*off*9.)*.0016+exp(-th/.045)*.020; float st=.75+.25*sin(atan(n.x-L.x,n.y-L.y)*9.+sin(atan(n.x-L.x,n.y-L.y)*4.)*2.); z*=st*step(.0,th)*(1.-uF); c=c*.00125+vec3(1.,.95,.86)*z*.55; oC=vec4(finish(c),1.); }`, opts: { side: THREE.BackSide, depthWrite: false } }));
    dome.renderOrder = 90; dome.frustumCulled = false; g.add(dome); this.dome = dome;
    // stars
    const raw = new DataView(assets.stars), n = raw.byteLength / 8, pos = new Float32Array(n * 3), col = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) pos[i * 3 + k] = raw.getInt16(i * 8 + k * 2, true) / 32000 * 15500; const q = raw.getUint16(i * 8 + 6, true), m = (q & 255) / 20 - 5, bv = ((q >> 8) & 127) / 50 - .4; const t = Math.max(-.4, Math.min(2, bv)); const r = t < .4 ? .68 + .8 * t : 1, b = t < .4 ? 1 : Math.max(.35, 1 - (t - .4) * .5), gg = t < .4 ? .8 + .5 * t : Math.max(.62, 1 - (t - .4) * .26); const f = Math.pow(10, -.4 * m * .78) * .030; col.set([r * f, gg * f, b * f, Math.min(6.5, 2.1 + Math.max(0, 2.6 - m) * .62)], i * 4); }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); sg.setAttribute('c', new THREE.BufferAttribute(col, 4)); this.px = { value: 1 };
    const stars = new THREE.Points(sg, mat({ name: 'stars', uniforms: { uPx: this.px }, vs: VS_HEAD + 'in vec3 position; in vec4 c; uniform float uPx; out vec3 k; void main(){ k=c.rgb; gl_Position=projectionMatrix*(viewMatrix*(modelMatrix*vec4(position,1.))); gl_PointSize=c.a*uPx; }', fs: 'in vec3 k; void main(){ vec2 p=gl_PointCoord*2.-1.; float r=dot(p,p); if(r>1.) discard; oC=vec4(finish(k*exp(-r*3.2))*vec3(1.),1.); }', opts: { depthWrite: false, transparent: true, blending: THREE.AdditiveBlending } }));
    stars.frustumCulled = false; stars.renderOrder = -9; g.add(stars); this.stars = stars;
    // Earth, pre-rendered for the site and date
    const ed = U.uEarthDir.value, er = new THREE.Vector3().crossVectors(ed, new THREE.Vector3(0, 1, 0)).normalize(), eu = new THREE.Vector3().crossVectors(er, ed); const sz = 15000 * Math.tan(THREE.MathUtils.degToRad(4.3) / 2);
    const earth = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat({ name: 'earth', uniforms: { uT: { value: assets.earth }, uN: this.night }, vs: VS_HEAD + 'in vec3 position; in vec2 uv; out vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*(viewMatrix*(modelMatrix*vec4(position,1.))); }', fs: 'in vec2 v; uniform sampler2D uT; uniform float uN; void main(){ vec4 t=texture(uT,v); oC=vec4(t.rgb*mix(.92,1.12,uN),t.a); }', opts: { transparent: true, depthWrite: false } }));
    earth.position.copy(ed).multiplyScalar(15000); earth.scale.setScalar(sz); earth.matrixAutoUpdate = false; earth.matrix.makeBasis(er.multiplyScalar(sz), eu.multiplyScalar(sz), ed.clone().negate().multiplyScalar(sz)).setPosition(earth.position); earth.renderOrder = -8; earth.frustumCulled = false; g.add(earth); this.earth = earth;
    // sun disc: depth tested so ridges cut it; glare: not depth tested, driven by how much of the disc is visible
    const bb = VS_HEAD + 'in vec3 position; out vec2 v; void main(){ v=position.xy; gl_Position=projectionMatrix*(viewMatrix*(modelMatrix*vec4(position,1.))); }';
    this.disc = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat({ name: 'sun', vs: bb, fs: 'in vec2 v; void main(){ float r=length(v)*2.; float a=smoothstep(1.03,.94,r); float g=exp(-max(r-1.,0.)*5.)*.75; oC=vec4(vec3(1.,.985,.95)*(a+g*(1.-a)),1.)*step(r,2.); }', opts: { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending } }));
    this.disc.renderOrder = -7; this.disc.frustumCulled = false; g.add(this.disc);
    this.glare = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat({ name: 'glare', uniforms: { uF: this.frac, uD: this.dust }, vs: bb, fs: `in vec2 v; uniform float uF,uD; float h1(float x){ return fract(sin(x*127.1)*43758.5453); }
      void main(){ float r=length(v); if(r>1.) discard; float a=atan(v.y,v.x); float g=1.5*exp(-r*30.)+.42*exp(-r*9.5)+.10*exp(-r*3.4); float s=0.; for(int i=0;i<3;i++){ float f=float(i)*37.+61.; float x=a*f/6.2831853; float k=floor(x); float u=fract(x)-.5; s+=smoothstep(.5,.0,abs(u))*step(.72,h1(k+f))*h1(k*1.7+f); } g+=s*.10*exp(-r*5.)*(1.+uD); float ring=exp(-pow((r-.52)/.018,2.))*.010+exp(-pow((r-.40)/.05,2.))*.008; g=(g+ring)*(1.-smoothstep(.75,1.,r)); vec3 c=vec3(1.,.955,.88)*g*uF; oC=vec4(c+(ign(gl_FragCoord.xy)-.5)/255.,1.); }`, opts: { transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending } }));
    this.glare.renderOrder = 900; this.glare.frustumCulled = false; g.add(this.glare);
  }
  // e: sun height at the player (rad); frac: how much of the disc clears the horizon
  update(cam, e, frac, night) {
    this.g.position.copy(cam); this.e.value = e; this.frac.value = frac; this.night.value = night; const v = U.uExp.value > 24; this.dome.visible = v; this.stars.visible = U.uExp.value > 16;
    const D = 15000, dir = new THREE.Vector3(0, Math.sin(e), -Math.cos(e)); const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir.clone().negate());
    this.disc.position.copy(dir).multiplyScalar(D); this.disc.quaternion.copy(q); this.disc.scale.setScalar(D * Math.tan(.0060) * 2); this.disc.visible = e > -.012;
    this.glare.position.copy(dir).multiplyScalar(D); this.glare.quaternion.copy(q); this.glare.scale.setScalar(D * .72); this.glare.visible = frac > .002;
  }
}
