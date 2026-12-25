import { loadBin, decodeHeights, decodeRocks, packSoil, mip, Ground, Synth, L1, L2 } from './terrain-core.js';
export function startCore(post) {
  let syn = null; const queue = [];
  const run = m => {
    if (m.t === 'tile') { const r = syn.tile(m.tx, m.ts); r.t = 'tile'; r.gen = m.gen; post(r, [r.mips[0].buffer, r.mips[1].buffer, r.mips[2].buffer, r.inst.buffer]); }
    else if (m.t === 'node') { const r = syn.node(m.k, m.ix, m.is); r.t = 'node'; r.gen = m.gen; post(r, [r.pos.buffer, r.ind.buffer]); }
    else if (m.t === 'crater') syn.g.dyn.push(m.c); else if (m.t === 'clear') syn.g.dyn.length = 0;
  };
  return async m => {
    if (m.t !== 'init') { if (syn) run(m); else queue.push(m); return; }
    const { base, meta } = m, got = b => post({ t: 'bytes', n: b });
    const [r1, r2, ra, rb, rd, rr] = await Promise.all(['l1.bin', 'l2.bin', 'tileA.bin', 'tileB.bin', 'l1b.bin', 'rocks.bin'].map(f => loadBin(base + f, got)));
    const l1 = decodeHeights(r1, L1.w, L1.h, meta.L1.unit, meta.L1.base), l2 = decodeHeights(r2, L2.w, L2.h, meta.L2.unit, meta.L2.base);
    const a = decodeHeights(ra, 1024, 1024, 1, -32768), b = decodeHeights(rb, 1024, 1024, meta.tileB.unit, -32768 * meta.tileB.unit);
    const n = 1024 * 2048, den = new Uint8Array(n * 2); for (let j = 0, k = 0; j < 2048; j++) { let u = 0, v = 0; for (let i = 0; i < 1024; i++, k++) { u = (u + rd[k]) & 255; v = (v + rd[k + n]) & 255; den[k * 2] = u; den[k * 2 + 1] = v; } }
    const rocks = decodeRocks(rr, meta.rocks), g = new Ground(l1, l2, b, meta); g.hem(); syn = new Synth(g, den, rocks, meta.route.pts, m.occ || []);
    post({ t: 'heights', l1: new Float32Array(l1), l2: new Float32Array(l2), b: new Float32Array(b), den: new Uint8Array(den), rocks });
    const soil = packSoil(a, meta.tileA.unit); post({ t: 'soil', mips: soil }, soil.map(x => x.buffer));
    while (queue.length) run(queue.shift());
    const p2 = syn.packL2(), l2m = [p2]; let w = 2048; while (w > 32) { l2m.push(mip(l2m[l2m.length - 1], w, w)); w >>= 1; } post({ t: 'L2', mips: l2m }, l2m.map(x => x.buffer));
    while (queue.length) run(queue.shift());
    const p1 = syn.packL1(), l1m = [p1]; let x = 2048, y = 4096; for (let i = 0; i < 6; i++) { l1m.push(mip(l1m[i], x, y)); x >>= 1; y >>= 1; } post({ t: 'L1', mips: l1m }, l1m.map(x => x.buffer));
    while (queue.length) run(queue.shift());
    post({ t: 'ready' });
  };
}
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) { const h = startCore((m, t) => self.postMessage(m, t || [])); self.onmessage = e => { h(e.data).catch(err => self.postMessage({ t: 'error', message: String(err && err.message || err) })); }; }
