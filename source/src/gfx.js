// Shared lighting model. One hard sun whose height depends on where you stand relative to the night line,
// lunar (Lommel-Seeliger + opposition surge) reflectance, earthlight, headlights, impact flashes.
import * as THREE from 'three';
export const U = {
  uSun: { value: new THREE.Vector4(-260, 0.098, 1 / 135, 0.11) }, // night line (s), max sun height (rad), 1/scale, night floor
  uSunI: { value: 1 }, uSunC: { value: new THREE.Color(1, 1, 1) }, uExp: { value: 13 }, uDip: { value: 2.2e-5 },
  uEarthDir: { value: new THREE.Vector3(-0.13528, 0.54258, 0.82904).normalize() }, uEarthCol: { value: new THREE.Color(0.0023, 0.0029, 0.0039) },
  uFill: { value: new THREE.Color(0.0011, 0.00105, 0.00105) },
  uLamp: { value: new THREE.Vector4(0, 0, 0, 0) }, uLampDir: { value: new THREE.Vector3(0, 0, -1) },
  uFlash: { value: new THREE.Vector4(0, 0, 0, 0) }, uShMat: { value: new THREE.Matrix4() }, uShMap: { value: null }, uShOn: { value: 0 },
  uPt: { value: [new THREE.Vector4(0, -1e4, 0, .05), new THREE.Vector4(0, -1e4, 0, .05)] }, uPtC: { value: [new THREE.Color(0, 0, 0), new THREE.Color(0, 0, 0)] }, // two bare lamps: whatever glows in your hand, and the light left on at camp
  uTime: { value: 0 }, uSunVis: { value: new THREE.Vector3(0, 0.07, -1) },
};
export const SUNDIR = (e, v = new THREE.Vector3()) => v.set(0, Math.sin(e), -Math.cos(e));
export const dipOf = y => { y = Math.max(0, y - 3); return Math.sqrt(y / (1 + y * .0022) * U.uDip.value); };
export function sunHeight(s) { const u = U.uSun.value, g = (s - u.x) * u.z; return g > 0 ? u.y * (1 - Math.exp(-g)) : -u.w * (1 - Math.exp(g * u.y / u.w)); }

export const COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow;
uniform vec3 cameraPosition; uniform vec4 uSun; uniform float uSunI,uExp,uDip,uTime,uShOn; uniform vec3 uEarthDir,uEarthCol,uFill,uLampDir,uSunC; uniform vec4 uLamp,uFlash,uPt[2]; uniform vec3 uPtC[2]; uniform mat4 uShMat; uniform sampler2DShadow uShMap;
#define PA 0.6
#define HA 0.35
const vec3 SOIL=vec3(1.0,.952,.885);
float sunTan(float s){ float g=(s-uSun.x)*uSun.z; return g>0.?uSun.y*(1.-exp(-g)):-uSun.w*(1.-exp(g*uSun.y/uSun.w)); }
float dip(float y){ y=max(y-3.,0.); return sqrt(y/(1.+y*.0022)*uDip); }
vec3 sunDir(float t){ return normalize(vec3(0.,t,-1.)); }
float phase(float c){ float t=sqrt(max(0.,.5-.5*c)); return .42+.95*exp2(-4.2*t)+.85*exp2(-27.*t); }
float lunar(vec3 N,vec3 L,vec3 V){ float a=dot(N,L); if(a<=0.) return 0.; float b=max(dot(N,V),.04); return a/(a+b)*phase(dot(L,V)); }
float roverShade(vec3 P,float soft){ if(uShOn<.5) return 1.; vec3 c=(uShMat*vec4(P,1.)).xyz; if(c.x<.01||c.y<.01||c.x>.99||c.y>.99||c.z<0.) return 1.; float z=min(c.z-.004,.9995),r=.0011+soft*max(0.,c.z-.5); float a=0.; 
  a+=textureLod(uShMap,vec3(c.xy+r*vec2(-.94,-.4),z),0.); a+=textureLod(uShMap,vec3(c.xy+r*vec2(.95,-.77),z),0.); a+=textureLod(uShMap,vec3(c.xy+r*vec2(-.09,.93),z),0.); a+=textureLod(uShMap,vec3(c.xy+r*vec2(.34,.29),z),0.); if(r<.0021) return a*.25; a+=textureLod(uShMap,vec3(c.xy+r*vec2(-.62,.38),z),0.); a+=textureLod(uShMap,vec3(c.xy+r*vec2(.56,.86),z),0.); a+=textureLod(uShMap,vec3(c.xy+r*vec2(-.31,-.95),z),0.); a+=textureLod(uShMap,vec3(c.xy+r*vec2(.30,-.33),z),0.); a+=textureLod(uShMap,vec3(c.xy+r*vec2(-.99,.55),z),0.); return a*.1111; }
vec3 lampLight(vec3 P){ vec3 L=uLamp.xyz-P; float d2=dot(L,L); L*=inversesqrt(d2); float c=dot(-L,uLampDir); float sp=smoothstep(.70,.96,c); sp=sp*sp*(.28+.72*smoothstep(.90,.992,c)); return vec3(1.,.93,.80)*(uLamp.w*sp/(d2+3.)); }
vec3 lampDir(vec3 P){ return normalize(uLamp.xyz-P); }
vec3 flashLight(vec3 P,out vec3 L){ L=uFlash.xyz-P; float d2=dot(L,L); L*=inversesqrt(d2); return vec3(1.,.97,.9)*(uFlash.w/(d2+40.)); }
vec3 ptLight(int i,vec3 P,out vec3 L){ L=uPt[i].xyz-P; float d2=dot(L,L); L*=inversesqrt(d2); return uPtC[i]/(d2+uPt[i].w); }
vec2 decS(vec2 e){ e=e*2.-1.; return PA*e/(1.0005-abs(e)); }
float decH(float t){ return HA*t/(1.0005-t)-.2; }
`;
const FRAG = `float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
vec3 finish(vec3 c){ if(uExp<0.) return sqrt(clamp(c*-uExp,0.,1.)); c*=uExp; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); return sqrt(clamp(c,0.,1.))+(ign(gl_FragCoord.xy)-.5)/255.; }
`;
export function mat(o) {
  const uniforms = Object.assign({}, U, o.uniforms || {});
  const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms, vertexShader: COMMON + o.vs, fragmentShader: COMMON + FRAG + 'out vec4 oC;\n' + o.fs, defines: o.defines || {}, ...(o.opts || {}) });
  m.name = o.name || 'mat'; return m;
}
export const VS_HEAD = /* glsl */`uniform mat4 projectionMatrix,viewMatrix,modelMatrix; `;

/* raw GL texture creation, handed to three as external textures */
export function rawTex(renderer, { array = false, w, h, layers = 1, ifmt, fmt, type, mips = null, levels, aniso = 0, wrap = 'CLAMP_TO_EDGE', mag = 'LINEAR', min = null }) {
  const gl = renderer.getContext(), st = renderer.state, T = array ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, t = gl.createTexture();
  st.activeTexture(gl.TEXTURE0); st.bindTexture(T, t);
  const L = levels || (mips ? mips.length : 1);
  if (array) gl.texStorage3D(T, L, gl[ifmt], w, h, layers); else gl.texStorage2D(T, L, gl[ifmt], w, h);
  gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, gl[mag]); gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, gl[min || (L > 1 ? 'LINEAR_MIPMAP_LINEAR' : mag)]);
  gl.texParameteri(T, gl.TEXTURE_WRAP_S, gl[wrap]); gl.texParameteri(T, gl.TEXTURE_WRAP_T, gl[wrap]); gl.texParameteri(T, gl.TEXTURE_MAX_LEVEL, L - 1);
  const ax = gl.getExtension('EXT_texture_filter_anisotropic'); if (ax && aniso) gl.texParameterf(T, ax.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(aniso, gl.getParameter(ax.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  const tex = new THREE.ExternalTexture(t); if (array) tex.isDataArrayTexture = true;
  tex.userData = { T, gl: t, w, h, fmt: gl[fmt], type: gl[type], array };
  if (mips) mips.forEach((m, i) => upload(renderer, tex, m, i));
  return tex;
}
export function upload(renderer, tex, data, level = 0, layer = 0, w, h, y = 0) {
  const gl = renderer.getContext(), st = renderer.state, u = tex.userData; st.activeTexture(gl.TEXTURE0); st.bindTexture(u.T, u.gl);
  st.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); st.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); st.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  w = w || Math.max(1, u.w >> level); h = h || Math.max(1, u.h >> level);
  if (u.array) gl.texSubImage3D(u.T, level, 0, y, layer, w, h, 1, u.fmt, u.type, data); else gl.texSubImage2D(u.T, level, 0, y, w, h, u.fmt, u.type, data);
}
