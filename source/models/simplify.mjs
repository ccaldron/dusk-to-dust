import { MeshoptSimplifier as S } from '../node_modules/meshoptimizer/index.js'; import fs from 'fs';
const [, , d, ratio, err, lock] = process.argv; await S.ready; const f = n => { const b = fs.readFileSync(d + n); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
const p = new Float32Array(f('/p')), i = new Uint32Array(f('/i')); const target = Math.floor(i.length * +ratio / 3) * 3; let o, e; const scale = S.getScale(p, 3);
if (fs.existsSync(d + '/a')) { const a = new Float32Array(f('/a')); [o, e] = S.simplifyWithAttributes(i, p, 3, a, 4, [.35, .35, .35, .5].map(x => x * +err * 4 / 1), null, target, +err, ['ErrorAbsolute']); }
else [o, e] = S.simplify(i, p, 3, target, +err, lock === '1' ? ['LockBorder'] : []);
fs.writeFileSync(d + '/o', Buffer.from(o.buffer, o.byteOffset, o.byteLength)); console.log('  simplify', i.length / 3, '->', o.length / 3, 'err', e.toFixed(5), 'scale', scale.toFixed(2));
