// Runs the terrain core in node to check timing and sanity.
import fs from 'fs'; import zlib from 'zlib';
globalThis.fetch = async u => { const b = fs.readFileSync(u); return { ok: true, body: new Response(b).body }; };
const { startCore } = await import('../src/terrain-worker.js');
const meta = JSON.parse(fs.readFileSync('public/data/meta.json')); const t0 = performance.now(); const log = (...a) => console.log(((performance.now() - t0) | 0) + 'ms', ...a);
const got = {}; const h = startCore((m) => { got[m.t] = m; if (m.t !== 'bytes') log(m.t, m.mips ? m.mips.length : '', m.inst ? 'rocks ' + m.inst.length / 9 : '', m.pos ? `v ${m.pos.length / 3} t ${m.ind.length / 3}` : ''); });
await h({ t: 'init', base: 'public/data/', meta });
for (const [a, b] of [[16, 8], [15, 9], [15, 24], [13, 27], [12, 36]]) { const t = performance.now(); await h({ t: 'tile', tx: a, ts: b }); console.log('  tile', a, b, (performance.now() - t).toFixed(1) + 'ms'); }
for (const [k, x, s] of [[0, 0, 0], [1, 0, 0], [2, 0, 0], [3, 0, 0], [4, 0, 0], [5, 0, 0], [6, 0, 0], [8, 0, 0], [0, -100, 1250], [2, -100, 1250]]) { const z = 16 * 2 ** k; const t = performance.now(); await h({ t: 'node', k, ix: Math.floor((x + 8192) / z), is: Math.floor((s + 6144) / z) }); console.log('  node', k, (performance.now() - t).toFixed(1) + 'ms'); }
