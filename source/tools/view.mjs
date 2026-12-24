// node tools/view.mjs out-prefix '{"x":..}' '{"..."}' : renders stills from the developer viewer
import { serve, launch } from './lib.mjs';
const [, , out, ...shots] = process.argv; const sv = await serve(), b = await launch(); const w = +(process.env.W || 1280), h = +(process.env.H || 720); const p = await b.newPage({ viewport: { width: w, height: h } });
const seen = new Map(); p.on('console', m => { const t = m.text(); if (/GPU stall|swiftshader|404/i.test(t)) return; const k = t.slice(0, 60); const n = (seen.get(k) || 0) + 1; seen.set(k, n); if (n <= 1) console.log('[page]', t.slice(0, 900)); }); p.on('pageerror', e => console.log('[err]', e.message));
await p.goto(`http://127.0.0.1:${sv.port}/view.html?w=${w}&h=${h}`); const t0 = Date.now();
while (!(await p.evaluate('window.V&&(V.ready||V.err)'))) { if (Date.now() - t0 > 120000) { console.log('timeout'); process.exit(1); } await new Promise(r => setTimeout(r, 200)); } const err = await p.evaluate('V.err'); if (err) { console.log(err); process.exit(1); } console.log('ready', Date.now() - t0, 'ms');
let i = 0; for (const s of shots) { const t = Date.now(), r = await p.evaluate(o => V.go(o), JSON.parse(s)); const d = await p.evaluate('V.renderer.domElement.toDataURL("image/jpeg",.92)'); (await import('fs')).writeFileSync(`${out}${i}.jpg`, Buffer.from(d.split(',')[1], 'base64')); console.log(i++, JSON.stringify(r), Date.now() - t, 'ms'); }
await b.close(); sv.s.close();
