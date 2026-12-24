import { build } from 'esbuild'; import fs from 'fs';
const dev = process.argv.includes('--dev'); const common = { bundle: true, minify: !dev, target: 'es2022', format: 'iife', legalComments: 'none', define: { WORKER_URL: '"terrain-worker.js"' } };
const jobs = [{ entryPoints: ['src/terrain-worker.js'], outfile: 'public/terrain-worker.js' }];
if (fs.existsSync('src/main.js')) jobs.push({ entryPoints: ['src/main.js'], outfile: 'public/game.js' });
if (dev) jobs.push({ entryPoints: ['src/view.js'], outfile: 'public/view.js' });
for (const j of jobs) await build({ ...common, ...j }); console.log('built', jobs.map(j => j.outfile + ' ' + (fs.statSync(j.outfile).size / 1024 | 0) + 'KB').join(', '));
