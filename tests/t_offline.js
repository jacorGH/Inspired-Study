// Opening with no signal, and updating. Uses a real web server on this machine and switches it off,
// so sw.js is doing the work for real.   node t_offline.js
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const { answer, S, APP } = require('./bench');
const SHOTS = S + '/shots'; fs.mkdirSync(SHOTS, { recursive: true });
let fails = 0, passes = 0;
const ok = (c, what, extra) => { if (c) { passes++; if (process.env.LOUD) console.log('  ok   ' + what); } else { fails++; console.log('  FAIL ' + what + (extra !== undefined ? '  -> ' + JSON.stringify(extra).slice(0, 300) : '')); } };

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const site = fs.mkdtempSync(S + '/site-'), BASE = '/berea';     // in a folder, like GitHub Pages
for (const f of ['berea.html', 'index.html', 'sw.js', 'manifest.webmanifest', 'vendor', 'art', 'data']) fs.cpSync(path.join(APP, f), path.join(site, f), { recursive: true });
fs.writeFileSync(site + '/icon.png', Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64'));
let server, slow = 0, port = 0; const sockets = new Set();
const serve = () => new Promise((done) => {
  server = http.createServer((req, res) => {
    const p = decodeURIComponent(req.url.split('?')[0]).replace(BASE, ''), f = path.join(site, p);
    if (!p.startsWith('/') || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); return res.end('no'); }
    setTimeout(() => { res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'text/plain', 'cache-control': 'max-age=600' }); res.end(fs.readFileSync(f)); }, p === '/berea.html' ? slow : 0);
  });
  server.on('connection', (s) => { sockets.add(s); s.on('close', () => sockets.delete(s)); });
  server.listen(port, '127.0.0.1', () => { port = server.address().port; done(); });
});
const cut = () => new Promise((done) => { sockets.forEach((s) => s.destroy()); server.close(done); });
const release = (v) => {                       // what pushing a new version does to the files
  for (const [f, name] of [['berea.html', 'APP_VERSION'], ['sw.js', 'VERSION']]) {
    const at = path.join(site, f), before = fs.readFileSync(at, 'utf8'), after = before.replace(new RegExp(`const ${name} = "[\\d.]+";`), `const ${name} = "${v}";`);
    if (after === before && !before.includes(`const ${name} = "${v}";`)) throw new Error('no version line in ' + f);
    fs.writeFileSync(at, after);
  }
};

(async () => {
  await serve();
  const profile = fs.mkdtempSync(S + '/off-');
  const ctx = await chromium.launchPersistentContext(profile, { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, reducedMotion: 'reduce' });
  let internet = true; const errors = [];
  await ctx.addInitScript(() => { window.BEREA_NO_AUTOSAVE = true; });
  // Bible text and the other outside sites, played from disk, or cut off with the rest.
  await ctx.route((u) => u.hostname !== '127.0.0.1', async (route) => {
    const r = internet && answer(route.request().url());
    if (!r) return route.abort('internetdisconnected');
    return route.fulfill({ status: r.status, body: r.body, contentType: r.contentType, headers: { 'access-control-allow-origin': '*' } });
  });
  const url = () => `http://127.0.0.1:${port}${BASE}/berea.html`;
  const open = async () => { const page = await ctx.newPage(); page.on('pageerror', (e) => errors.push(e.message)); page.on('dialog', (d) => d.accept()); await page.goto(url()); return page; };
  const version = (page) => page.evaluate(() => (document.documentElement.innerHTML.match(/const APP_VERSION = "([\d.]+)"/) || [])[1]);
  const caches_ = (page) => page.evaluate(async () => (await caches.keys()).sort());
  const bar = (page) => page.locator('#updateBar').isVisible();
  // Asks again and again from here: the browser's own waiting doesn't wait for an answer that comes later.
  const until = async (page, fn, arg) => { for (let i = 0; i < 100; i++) { if (await page.evaluate(fn, arg)) return true; await page.waitForTimeout(200); } return false; };
  const settled = (page, v) => until(page, async (v) => (await caches.keys()).filter((k) => k.startsWith('berea-app-')).join() === 'berea-app-' + v && !!navigator.serviceWorker.controller, v);

  let page = await open();
  await page.evaluate(async () => { await (await caches.open('another-app-on-the-same-site')).put('x', new Response('keep me')); });
  await page.waitForSelector('#readBody .verse');
  const first = await version(page);
  await settled(page, first);
  const verse = await page.locator('#readBody .verse').first().innerText();
  ok(/^\d+(\.\d+)+$/.test(first), 'the page says its version', first);
  ok((await caches_(page)).includes('berea-app-' + first), 'the offline copy is made on the first visit', await caches_(page));
  ok(!(await bar(page)), 'no update bar on a first visit');
  await page.close();

  // ---- no signal at all
  internet = false; await cut();
  page = await open();
  await page.waitForSelector('#readBody .verse', { timeout: 15000 }).catch(() => {});
  ok((await page.locator('#readBody .verse').count()) > 0 && (await page.locator('#readBody .verse').first().innerText()) === verse, 'opens with no signal and shows the chapter it had');
  ok(await page.evaluate(() => typeof window.Peer === 'function'), 'PeerJS loads with no signal');
  const fonts = await page.evaluate(async () => { await document.fonts.ready; return [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family.replace(/"/g, '')); });
  ok(['Fraunces', 'Source Serif 4', 'Inter'].every((f) => fonts.includes(f)), 'all three typefaces load with no signal', fonts);
  await page.screenshot({ path: SHOTS + '/offline-read.png' });
  await page.close();

  // ---- a new version while the app is closed: it is simply there, no bar
  internet = true; await serve();
  release('9.1');
  page = await open();
  ok((await version(page)) === '9.1', 'with signal the newest page comes straight away', await version(page));
  await settled(page, '9.1');
  ok((await caches_(page)).join() === 'another-app-on-the-same-site,berea-app-9.1', 'the saved copy moves on, and another app on the site is left alone', await caches_(page));
  await page.waitForTimeout(800);
  ok(!(await bar(page)), 'no bar when the page on screen is already the new one');

  // ---- a new version while the app stays open: offer it
  release('9.2');
  await page.evaluate(async () => (await navigator.serviceWorker.getRegistration()).update());
  await page.locator('#updateBar').waitFor({ state: 'visible', timeout: 20000 }).catch(() => {});
  ok(await bar(page), 'an open app says a newer Berea is ready');
  const sizes = await page.evaluate(() => ['#updateNow', '#updateLater'].map((s) => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }));
  ok(sizes.every(([w, h]) => w >= 44 && h >= 44), 'both buttons are big enough to tap', sizes);
  await page.screenshot({ path: SHOTS + '/update-ready.png' });
  await Promise.all([page.waitForEvent('load'), page.tap('#updateNow')]);
  await page.waitForSelector('#readBody .verse');
  ok((await version(page)) === '9.2', 'Update restarts on the new version', await version(page));
  ok(!(await bar(page)), 'and the bar is gone');
  await page.close();

  // ---- a signal too weak to answer: the saved copy opens instead of a blank screen
  slow = 30000;
  const began = Date.now();
  page = await ctx.newPage(); page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url(), { timeout: 20000 }).catch(() => {});
  await page.waitForSelector('#readBody .verse', { timeout: 15000 }).catch(() => {});
  const took = (Date.now() - began) / 1000;
  ok((await page.locator('#readBody .verse').count()) > 0 && took < 12, 'a stalled connection gives up after a few seconds', took);
  slow = 0;

  ok(!errors.length, 'no page errors', errors);
  await ctx.close(); await cut().catch(() => {});
  fs.rmSync(profile, { recursive: true, force: true }); fs.rmSync(site, { recursive: true, force: true });
  console.log(`${passes} passed, ${fails} failed`); process.exitCode = fails ? 1 : 0;
  process.exit(process.exitCode);
})().catch((e) => { console.log(e); process.exit(1); });
