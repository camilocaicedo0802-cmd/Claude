// uso: node render.js <pagina.html> <salida.mp4> <duración> [params.json]
// La página define window.setup(params) (async) y window.renderAt(t). Cada cuadro se captura y va a ffmpeg.
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');
const ROOT = __dirname, [, , page_, out, durS, pj] = process.argv, FPS = 30, W = 1080, H = 1920;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
(async () => {
  await new Promise(ok => srv.listen(0, ok)); const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error') console.error('PAGE', m.text()); });
  page.on('pageerror', e => console.error('PAGEERR', e.message));
  await page.goto(`http://127.0.0.1:${port}/${page_}`);
  await page.waitForFunction(() => window.setup);
  const params = pj ? JSON.parse(fs.readFileSync(pj, 'utf8')) : {};
  await page.evaluate(p => window.setup(p), params);
  const n = Math.round(parseFloat(durS) * FPS);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS), '-i', '-', '-frames:v', String(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out]);
  const t0 = Date.now();
  for (let k = 0; k < n; k++) {
    await page.evaluate(t => window.renderAt(t), k / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(ok => ff.stdin.once('drain', ok));
  }
  ff.stdin.end(); await new Promise(ok => ff.on('close', ok));
  console.log('ok', out, n, 'cuadros', ((Date.now() - t0) / n).toFixed(0), 'ms/cuadro');
  await browser.close(); srv.close();
})();
