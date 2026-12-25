import { loadBin, decodeHeights, decodeRocks, packSoil, mip, relief, Ground, Synth, L1, L2 } from './terrain-core.js';
export function startCore(post) {
  let syn = null, W0 = null; const queue = [], wins = [];
  const run = m => {
    if (m.t === 'tile') { const r = syn.tile(m.tx, m.ts); r.t = 'tile'; r.gen = m.gen; post(r, [r.mips[0].buffer, r.mips[1].buffer, r.mips[2].buffer, r.inst.buffer]); }
    else if (m.t === 'node') { const r = syn.node(m.k, m.ix, m.is); r.t = 'node'; r.gen = m.gen; post(r, [r.pos.buffer, r.ind.buffer]); }
    else if (m.t === 'crater') syn.g.dyn.push(m.c); else if (m.t === 'clear') syn.g.dyn.length = 0; else if (m.t === 'use') { const w = wins[m.i]; Object.assign(L1, w.L); syn = w.syn; }
  };
  const pause = () => new Promise(r => setTimeout(r, 0)), dens = (rd, w, h) => { const n = w * h, den = new Uint8Array(n * 2); for (let j = 0, k = 0; j < h; j++) { let u = 0, v = 0; for (let i = 0; i < w; i++, k++) { u = (u + rd[k]) & 255; v = (v + rd[k + n]) & 255; den[k * 2] = u; den[k * 2 + 1] = v; } } return den; };
  // a second fine map, made ready in pieces so the ground under the player keeps coming
  const second = async m => {
    const W = m.meta.W2, L = { w: W.w, h: W.h, x0: W.x0, s0: W.s0 }, inW = f => { const k = { ...L1 }; Object.assign(L1, L); try { return f(); } finally { Object.assign(L1, k); } }; const [r1, rd, rr] = await Promise.all(['site.bin', 'siteb.bin', 'rocks2.bin'].map(f => loadBin(m.base + f)));
    const l1 = decodeHeights(r1, W.w, W.h, W.unit, W.base), den = dens(rd, W.w / 2, W.h / 2), rocks = decodeRocks(rr, W.rocks, W.rx, W.x0, W.rs, W.s0), g0 = wins[0].syn.g; await pause(); const l2 = relief(g0.l2, l1, W), g = new Ground(l1, l2, g0.b, m.meta); g.dyn = g0.dyn.filter(c => c.s > W.s0 - 40); inW(() => g.hem()); await pause();
    const sy = inW(() => new Synth(g, den, rocks, [], m.occ || [])); await pause(); post({ t: 'win', L, l1: new Float32Array(l1), l2: new Float32Array(l2), den: new Uint8Array(den), rocks, dyn: g.dyn }); const pack = (p, w, h, n) => { const o = [p]; for (let i = 0; i < n; i++) { o.push(mip(o[i], w, h)); w >>= 1; h >>= 1; } return o; };
    const a = sy.packL2(); await pause(); const am = pack(a, 2048, 2048, 6); post({ t: 'win2', mips: am }, am.map(x => x.buffer)); await pause(); const b = inW(() => sy.packL1()); await pause(); const bm = pack(b, W.w, W.h, 6); post({ t: 'win1', mips: bm }, bm.map(x => x.buffer)); wins[1] = { L, syn: sy }; post({ t: 'winready' });
  };
  return async m => {
    if (m.t === 'second') { await second(m); return; } if (m.t !== 'init') { if (syn) run(m); else queue.push(m); return; }
    const { base, meta } = m, got = b => post({ t: 'bytes', n: b });
    const [r1, r2, ra, rb, rd, rr] = await Promise.all(['l1.bin', 'l2.bin', 'tileA.bin', 'tileB.bin', 'l1b.bin', 'rocks.bin'].map(f => loadBin(base + f, got)));
    const l1 = decodeHeights(r1, L1.w, L1.h, meta.L1.unit, meta.L1.base), l2 = decodeHeights(r2, L2.w, L2.h, meta.L2.unit, meta.L2.base);
    const a = decodeHeights(ra, 1024, 1024, 1, -32768), b = decodeHeights(rb, 1024, 1024, meta.tileB.unit, -32768 * meta.tileB.unit);
    const den = dens(rd, 1024, 2048);
    const rocks = decodeRocks(rr, meta.rocks), g = new Ground(l1, l2, b, meta); g.hem(); syn = new Synth(g, den, rocks, meta.route.pts, m.occ || []); wins[0] = { L: { ...L1 }, syn };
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
