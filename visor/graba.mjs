// Graba el visor a MP4, cuadro por cuadro (no pierde ninguno aunque tu computadora sea lenta).
// node graba.mjs <carpeta_escena> <salida.mp4> [--titulo "The *Synchro*"] [--dato "..."] [--firma "..."] [--formato 16x9] [--seg 6] [--fps 60] [--inv 1] [--escala 1.2] [--still 2.5]
import { createRequire } from 'module'; import { spawn } from 'child_process'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url), { chromium } = require('playwright'); const A = process.argv.slice(2), [dir, out] = A, o = {}; for (let i = 2; i < A.length; i += 2) o[A[i].slice(2)] = A[i + 1];
const aqui = path.dirname(fileURLToPath(import.meta.url)), M = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json', '.woff2': 'font/woff2' }, raiz = { v: aqui, e: path.resolve(dir) };
const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]).split('/').filter(Boolean), f = path.join(raiz[u[0]] || aqui, ...u.slice(1)); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': M[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1'); await new Promise(r => s.once('listening', r));
const fmt = { '16x9': [1600, 900], '1x1': [1080, 1080], '4x5': [1080, 1350] }[o.formato || '16x9'], esc = +(o.escala || 1.2), fps = +(o.fps || 60), seg = +(o.seg || 6);
const p = new URLSearchParams({ dir: '/e', graba: 1, seg, dpr: esc, ...Object.fromEntries(['titulo', 'dato', 'firma', 'formato', 'inv'].filter(k => o[k]).map(k => [k, o[k]])) });
const b = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}), g = await (await b.newContext({ viewport: { width: fmt[0], height: fmt[1] }, deviceScaleFactor: esc })).newPage(); g.on('pageerror', e => console.log('ERROR', e.message));
await g.goto(`http://127.0.0.1:${s.address().port}/v/visor.html?${p}`); await g.waitForFunction(() => window.READY === true || document.body.textContent.startsWith('No pude'), null, { timeout: 60000 });
if (!await g.evaluate(() => window.READY === true)) { console.log(await g.evaluate(() => document.body.textContent), '\nRevisa que la carpeta tenga capas.json y que ya corriste visor/niveles.py con esa carpeta.'); await b.close(); s.close(); process.exit(1); }
const foto = async (t, x = {}) => { await g.evaluate(t => draw(t), t); return g.screenshot({ type: 'jpeg', quality: 94, ...x }); };
if (o.still) await foto(+o.still, { path: out }); else {
  const n = Math.round(seg * fps), ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', fps, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) if (!ff.stdin.write(await foto(i / fps))) await new Promise(r => ff.stdin.once('drain', r)); ff.stdin.end(); await new Promise(r => ff.on('close', r)); }
console.log('listo', out); await b.close(); s.close();
