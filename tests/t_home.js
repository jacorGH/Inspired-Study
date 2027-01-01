// The short web address (index.html) must open Berea, keep what an older page there saved,
// keep a study link working, and open with no signal.   node t_home.js
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const { answer, S, APP } = require('./bench');
let fails = 0, passes = 0;
const ok = (c, what, extra) => { if (c) { passes++; if (process.env.LOUD) console.log('  ok   ' + what); } else { fails++; console.log('  FAIL ' + what + (extra !== undefined ? '  -> ' + JSON.stringify(extra).slice(0, 300) : '')); } };
const OLD = (process.env.OLD || S + '/old-app') + '/berea.html';
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const site = fs.mkdtempSync(S + '/home-'), BASE = '/Inspired-Study';
for (const f of ['berea.html', 'sw.js', 'manifest.webmanifest', 'icon.png', 'vendor', 'art', 'data']) fs.cpSync(path.join(APP, f), path.join(site, f), { recursive: true });
const front = (from) => fs.copyFileSync(from, site + '/index.html');
let server, port = 0; const sockets = new Set();
const serve = () => new Promise((done) => {
  server = http.createServer((req, res) => {
    let p = decodeURIComponent(req.url.split('?')[0]).replace(BASE, ''); if (p === '/') p = '/index.html';
    const f = path.join(site, p);
    if (!p.startsWith('/') || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); return res.end('no'); }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'text/plain', 'cache-control': 'no-cache' }); res.end(fs.readFileSync(f));
  });
  server.on('connection', (s) => { sockets.add(s); s.on('close', () => sockets.delete(s)); });
  server.listen(port, '127.0.0.1', () => { port = server.address().port; done(); });
});
const cut = () => new Promise((done) => { sockets.forEach((s) => s.destroy()); server.close(done); });

(async () => {
  await serve();
  const profile = fs.mkdtempSync(S + '/homep-');
  const ctx = await chromium.launchPersistentContext(profile, { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, reducedMotion: 'reduce' });
  let internet = true; const errors = [];
  await ctx.addInitScript(() => { window.BEREA_NO_AUTOSAVE = true; });
  await ctx.route((u) => u.hostname !== '127.0.0.1', async (route) => {
    const r = internet && answer(route.request().url());
    if (!r) return route.abort('internetdisconnected');
    return route.fulfill({ status: r.status, body: r.body, contentType: r.contentType, headers: { 'access-control-allow-origin': '*' } });
  });
  const root = () => `http://127.0.0.1:${port}${BASE}/`;
  const open = async (tail = '') => { const page = await ctx.newPage(); page.on('pageerror', (e) => errors.push(e.message)); page.on('dialog', (d) => d.accept()); await page.goto(root() + tail); return page; };

  const had = fs.existsSync(OLD);
  if (had) {
    // The page that was really at this address: write a note and a prayer in it.
    front(OLD);
    const page = await open(); await page.waitForSelector('#readBody .verse');
    await page.locator('#readBody .verse').first().tap(); await page.waitForSelector('#vsSwatches button'); await page.waitForTimeout(500); await page.fill('#vsNoteInput', 'written in the old page'); await page.locator('#vsSwatches button').nth(2).tap(); await page.waitForTimeout(600);
    await page.tap('#bottomnav [data-view="journal"]'); await page.waitForSelector('#prayerAddInput'); await page.waitForTimeout(500);
    await page.fill('#prayerAddInput', 'an old request'); await page.locator('#prayerAddForm button').tap(); await page.waitForSelector('.prayer-row');
    await page.close();
  } else console.log('no old page in ' + OLD + ': the carry-over check is skipped');

  front(path.join(APP, 'index.html'));
  let page = await open(); await page.waitForURL(/berea\.html$/); await page.waitForSelector('#readBody .verse');
  ok(true, 'the short address opens Berea');
  if (had) {
    await page.locator('#readBody .verse').first().tap();
    await page.waitForFunction(() => document.querySelector('#vsNoteInput').value === 'written in the old page').catch(() => {});
    ok((await page.inputValue('#vsNoteInput')) === 'written in the old page', 'the old note is there');
    await page.tap('#vsClose');
    await page.tap('#bottomnav [data-view="journal"]'); await page.tap('#journalModeToggle [data-jmode="prayer"]'); await page.waitForSelector('.prayer-row');
    ok(/an old request/.test(await page.locator('.prayer-row').first().innerText()), 'the old prayer is there');
  }
  await page.waitForFunction(() => !!navigator.serviceWorker.controller); await page.waitForTimeout(1500);
  await page.close();

  page = await ctx.newPage(); const seen = []; page.on('framenavigated', (f) => seen.push(f.url()));
  await page.goto(root() + '?x=1#study=ABC123'); await page.waitForURL(/berea\.html/);
  ok(seen.some((u) => /berea\.html\?x=1#study=ABC123$/.test(u)), 'a study link keeps its code', seen);
  await page.close();

  internet = false; await cut();
  page = await open(); await page.waitForSelector('#readBody .verse', { timeout: 15000 }).catch(() => {});
  ok(/berea\.html$/.test(page.url()) && (await page.locator('#readBody .verse').count()) > 0, 'the short address opens with no signal', page.url());

  ok(!errors.length, 'no page errors', errors);
  await ctx.close();
  fs.rmSync(profile, { recursive: true, force: true }); fs.rmSync(site, { recursive: true, force: true });
  console.log(`${passes} passed, ${fails} failed`); process.exit(fails ? 1 : 0);
})().catch((e) => { console.log(e); process.exit(1); });
