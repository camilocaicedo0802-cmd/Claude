// uso: node preview.js <mod> <out_dir> scene:dur:t1,t2,... [scene:dur:...]
const http = require('http'), fs = require('fs'), path = require('path'); const { chromium } = require('playwright');
const ROOT = __dirname, [, , mod, outd, ...specs] = process.argv;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.ttf': 'font/ttf', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
(async () => {
  await new Promise(ok => srv.listen(0, ok)); const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  fs.mkdirSync(outd, { recursive: true });
  for (const s of specs) {
    const [scene, dur, ts] = s.split(':'); const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    page.on('pageerror', e => console.error('PAGEERR', scene, e.message)); page.on('console', m => { if (m.type() === 'error') console.error('PAGE', scene, m.text()); });
    await page.goto(`http://127.0.0.1:${port}/scene.html`); await page.waitForFunction(() => window.setup);
    await page.evaluate(p => window.setup(p), { mod, scene, dur: parseFloat(dur) });
    for (const t of ts.split(',')) { await page.evaluate(t => window.renderAt(t), parseFloat(t)); await page.screenshot({ path: `${outd}/${scene}_${t}.jpg`, type: 'jpeg', quality: 85 }); }
    await page.close();
  }
  await browser.close(); srv.close(); console.log('ok');
})();
