// Small live environment map for the gold visor. On a PC it sees the whole scene; on a headset only the rover and crew are
// drawn, over an analytic Moon, one face every few frames, so it costs next to nothing.
import * as THREE from 'three';
import { U } from './gfx.js';
import { OU } from './objects.js';
export class LiveEnv {
  constructor(renderer, scene, size, only) { this.r = renderer; this.s = scene; this.only = only; this.rt = new THREE.WebGLCubeRenderTarget(size, { generateMipmaps: false, minFilter: THREE.LinearFilter, depthBuffer: true }); this.rt.texture.colorSpace = THREE.NoColorSpace; this.f = 0; this.n = 0; this.cams = []; const d = [[1, 0, 0, 0, 1, 0], [-1, 0, 0, 0, 1, 0], [0, 1, 0, 0, 0, -1], [0, -1, 0, 0, 0, 1], [0, 0, 1, 0, 1, 0], [0, 0, -1, 0, 1, 0]]; for (const q of d) { const c = new THREE.PerspectiveCamera(-90, 1, .12, 20000); c.up.set(q[3], q[4], q[5]); c.dir = new THREE.Vector3(q[0], q[1], q[2]); this.cams.push(c); } OU.uEnv.value = this.rt.texture; }
  // hide: objects never to draw; pos: visor centre
  step(pos, hide, all) {
    const r = this.r, S = this.s, xr = r.xr.enabled, tg = r.getRenderTarget(), list = this.only ? [...hide, ...S.children.filter(c => !this.only.includes(c))] : hide, v = list.map(h => h.visible), ex = U.uExp.value, al = r.getClearAlpha(); list.forEach(h => { h.visible = false; });
    r.xr.enabled = false; if (this.only) r.setClearAlpha(0); const auto = S.matrixWorldAutoUpdate; S.matrixWorldAutoUpdate = false; OU.uEnvOn.value = 0; const E = Math.max(1.4, ex * .3); U.uExp.value = -E; OU.uEnvE.value = E;
    for (let k = 0; k < (all ? 6 : 1); k++) { const c = this.cams[this.f]; c.position.copy(pos); c.lookAt(pos.x + c.dir.x, pos.y + c.dir.y, pos.z + c.dir.z); c.updateMatrixWorld(); r.setRenderTarget(this.rt, this.f); r.clear(); r.render(S, c); this.f = (this.f + 1) % 6; if (this.f === 0) this.n++; }
    r.setRenderTarget(tg); r.xr.enabled = xr; r.setClearAlpha(al); S.matrixWorldAutoUpdate = auto; U.uExp.value = ex; OU.uEnvOn.value = this.n > 0 ? (this.only ? 2 : 1) : 0; list.forEach((h, i) => { h.visible = v[i]; }); }
}
