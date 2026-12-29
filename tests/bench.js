// The app in a phone-sized Chromium. The internet is played by files on disk: whatever GitHub has is
// fetched once and kept, and the sites a test machine can't reach are imitated below.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const S = process.env.BEREA_TEST || '/tmp/berea-test', APP = process.env.APP || path.resolve(__dirname, '..');
fs.mkdirSync(S, { recursive: true });
const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.js': 'text/javascript', '.woff2': 'font/woff2', '.png': 'image/png', '.css': 'text/css' };
const log = { asked: [], missing: [], errors: [] };
const net = { off: false, status: {}, delay: 0 };   // knobs a test can turn
// Fetched once, then read from disk. Returns null when the address doesn't exist.
function keep(url, file) {
  if (fs.existsSync(file)) return file;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  try { execFileSync('curl', ['-sSfL', '--retry', '4', '-o', file + '.part', url], { stdio: 'pipe' }); fs.renameSync(file + '.part', file); return file; } catch (e) { return null; }
}
const github = (p) => keep('https://raw.githubusercontent.com' + p, S + '/github' + decodeURIComponent(p));
function npm(name, version, inside) {
  const at = `${S}/npm/${name.replace(/\W+/g, '-')}-${version}`, short = name.split('/').pop();
  if (!fs.existsSync(at)) { const tgz = keep(`https://registry.npmjs.org/${name}/-/${short}-${version}.tgz`, at + '.tgz'); if (!tgz) return null; fs.mkdirSync(at); execFileSync('tar', ['-xzf', tgz, '-C', at]); }
  return `${at}/package/${inside}`;
}
const FONT = (d, f) => { const m = /^(.*)-([\d.]+)$/.exec(d); return npm('@fontsource-variable/' + m[1], m[2], 'files/' + f + '.woff2') || ''; };
const fontCss = [['Fraunces', 'fraunces-6.0.2', 'fraunces-latin-standard-normal'], ['Source Serif 4', 'source-serif-4-6.0.2', 'source-serif-4-latin-standard-normal'],
  ['Source Serif 4', 'source-serif-4-6.0.2', 'source-serif-4-latin-standard-italic', 'italic'], ['Source Serif 4', 'source-serif-4-6.0.2', 'source-serif-4-greek-standard-normal', 'normal', 'U+0370-03FF,U+1F00-1FFF'],
  ['Inter', 'inter-6.0.1', 'inter-latin-standard-normal']]
  .map(([n, d, f, st, r]) => `@font-face{font-family:'${n}';src:url(https://fonts.gstatic.com/${d}/${f}.woff2) format('woff2');font-weight:100 900;font-style:${st || 'normal'};${r ? 'unicode-range:' + r + ';' : ''}}`).join('\n');
let kjvBooks;
function bookList() {
  if (!kjvBooks) { const s = fs.readFileSync(APP + '/berea.html', 'utf8').match(/const BOOKS = \[([\s\S]*?)\n  \];/)[1]; kjvBooks = [...s.matchAll(/name: "([^"]+)".*?usfm: "(\w+)", file: "([^"]+)"/g)].map((m) => ({ name: m[1], usfm: m[2], file: m[3] })); }
  return kjvBooks;
}
const SCHOLARS = { 'matthew-henry': 'Matthew Henry Bible Commentary', 'jamieson-fausset-brown': 'Jamieson-Fausset-Brown Bible Commentary', 'adam-clarke': 'Adam Clarke Bible Commentary', 'john-gill': 'John Gill Bible Commentary', 'john-calvin': 'John Calvin Bible Commentary', 'keil-delitzsch': 'Keil-Delitzsch Bible Commentary' };
function scholar(id, usfm, ch) {
  // Shaped like the Free Use Bible API's documented reply. The wording is filler except for two real public-domain lines.
  if (id === 'keil-delitzsch' && bookList().findIndex((b) => b.usfm === usfm) >= 39) return null;
  const v = (n, ...t) => ({ type: 'verse', number: n, content: t });
  const filler = 'This paragraph stands in for the commentary text, so that its length and its references (compare Mark 1:10; John 1:32-34, and Isaiah 42:1) can be tested. ';
  const content = id === 'matthew-henry' ? [v(1, filler.repeat(4) + '\n' + filler.repeat(5)), v(7, filler.repeat(3)), v(13, 'Our Lord Jesus, from his childhood till now, when he was almost thirty years of age, had lain hid in Galilee. ' + filler.repeat(6) + '\n' + filler.repeat(6))]
    : id === 'john-gill' ? Array.from({ length: 17 }, (_, i) => v(i + 1, i === 15 ? 'And he saw the Spirit of God: that is, John saw. ' + filler : filler))
    : [v(2, filler), v(16, filler), v(17, filler)];
  return { numberOfVerses: 17, book: { id: usfm }, chapter: { number: +ch, introduction: id === 'john-gill' ? undefined : 'An introduction to the chapter. ' + filler.repeat(3), content } };
}
// The King James with Strong's numbers, laid out like bolls.life sends it. This free copy lacks the number
// on the last word of most verses. The real one has it.
function taggedKjv() {
  const out = S + '/tagged-kjv.json'; if (fs.existsSync(out)) return out;
  const names = 'Gen Exo Lev Num Deu Jos Jdg Rth 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Eze Dan Hos Joe Amo Oba Jon Mic Nah Hab Zep Hag Zec Mal Mat Mar Luk Jhn Act Rom 1Co 2Co Gal Eph Phl Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jo 2Jo 3Jo Jde Rev'.split(' '), rows = [];
  names.forEach((n, b) => {
    const f = github(`/kaiserlik/kjv/master/${n}.json`); if (!f) throw new Error('could not fetch the tagged text for ' + n);
    const t = fs.readFileSync(f, 'utf8');
    const seen = new Set();
    for (const m of t.matchAll(/"[^"|]+\|(\d+)\|(\d+)":\s*\{\s*"en":\s*"([\s\S]*?)",\s*"(?:bg|ch|sp)"/g)) {
      if (seen.has(m[1] + ':' + m[2])) continue; seen.add(m[1] + ':' + m[2]);
      const text = m[3].replace(/<\/?em>/g, '').replace(/\\"/g, '"').replace(/([,.;:?!)]*)((?:\[[HG]\d+\])+)/g, (_, p, nums) => nums.replace(/\[[HG]0*(\d+)\]/g, '<S>$1</S>') + p);
      rows.push({ pk: rows.length + 1, translation: 'KJV', book: b + 1, chapter: +m[1], verse: +m[2], text });
    }
  });
  fs.writeFileSync(out, JSON.stringify(rows)); return out;
}
function answer(url) {
  const u = new URL(url), p = decodeURIComponent(u.pathname), file = (f, type) => (fs.existsSync(f) ? { status: 200, body: fs.readFileSync(f), contentType: type || TYPES[path.extname(f)] || 'text/plain' } : { status: 404, body: 'Not found' });
  if (net.hook && u.hostname === 'berea.test' && /berea\.html|^\/$/.test(p)) { // lets a test call the app's own functions
    const h = fs.readFileSync(APP + '/berea.html', 'utf8'); return { status: 200, contentType: 'text/html; charset=utf-8', body: h.replace('\n  boot();\n', `\n  window.app = { ${net.hook} };\n  boot();\n`) };
  }
  if (u.hostname === 'berea.test') return file((net.app || APP) + (p === '/' ? '/berea.html' : p));
  if (u.hostname === 'fonts.googleapis.com') return { status: 200, body: fontCss, contentType: 'text/css' };
  if (u.hostname === 'fonts.gstatic.com') { const [, d, f] = p.split('/'); return file(FONT(d, f.replace('.woff2', ''))); }
  if (u.hostname === 'unpkg.com' && net.peer) return { status: 200, contentType: 'text/javascript', body: net.peer };
  if (u.hostname === 'unpkg.com') return file(npm('peerjs', '1.5.5', 'dist/peerjs.min.js') || '');
  let m;
  if (u.hostname === 'raw.githubusercontent.com') return file(github(u.pathname) || '');
  if (u.hostname === 'bolls.life' && /translations\/KJV\.json/.test(p)) return file(taggedKjv());
  if (u.hostname === 'bible-api.com' && (m = /^\/data\/(\w+)\/(\w+)\/(\d+)$/.exec(p))) {
    const b = bookList().find((x) => x.usfm === m[2]), j = JSON.parse(fs.readFileSync(github(`/aruljohn/Bible-kjv/master/${b.file}.json`))), c = j.chapters.find((x) => x.chapter == m[3]);
    return { status: 200, contentType: 'application/json', body: JSON.stringify({ verses: c.verses.map((v) => ({ book_id: b.usfm, chapter: +m[3], verse: +v.verse, text: (m[1] === 'kjv' ? '' : `(${m[1]}) `) + v.text })) }) };
  }
  if (u.hostname === 'bible.helloao.org') {
    if (/available_commentaries/.test(p)) return { status: 200, contentType: 'application/json', body: JSON.stringify({ commentaries: Object.entries(SCHOLARS).map(([id, name]) => ({ id, name, englishName: name, language: 'eng', licenseUrl: 'https://creativecommons.org/publicdomain/mark/1.0/' })).concat([{ id: 'tyndale', name: 'Tyndale Open Study Notes', englishName: 'Tyndale Open Study Notes', language: 'eng', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0/' }]) }) };
    if ((m = /^\/api\/c\/([\w-]+)\/(\w+)\/(\d+)\.json$/.exec(p))) { const r = scholar(m[1], m[2], m[3]); return r ? { status: 200, contentType: 'application/json', body: JSON.stringify(r) } : { status: 404, body: 'Not found' }; }
  }
  return null;
}
async function open(o = {}) {
  const profile = o.profile || fs.mkdtempSync(S + '/prof-');
  const ctx = await chromium.launchPersistentContext(profile, { viewport: { width: o.w || 440, height: o.h || 956 }, deviceScaleFactor: o.scale || 1, hasTouch: true, isMobile: true, serviceWorkers: 'block', reducedMotion: o.motion ? 'no-preference' : 'reduce' });
  await ctx.route('**/*', async (route) => {
    const url = route.request().url(); log.asked.push(url);
    if (net.off && !/berea\.test\/(berea\.html)?($|#|\?)/.test(url)) return route.abort('internetdisconnected');
    const forced = Object.entries(net.status).find(([k]) => url.includes(k));
    if (forced) return route.fulfill({ status: forced[1], body: 'x' });
    const r = answer(url);
    if (!r) { log.missing.push(url); return route.abort(); }
    if (r.status !== 200) log.missing.push(r.status + ' ' + url);
    if (net.delay) await new Promise((f) => setTimeout(f, net.delay));
    return route.fulfill({ status: r.status, body: r.body, contentType: r.contentType, headers: { 'access-control-allow-origin': '*' } });
  });
  const page = ctx.pages()[0] || await ctx.newPage();
  page.on('pageerror', (e) => log.errors.push('page error: ' + e.message + '\n' + (e.stack || '').split('\n').slice(1, 3).join('\n')));
  page.on('console', (m) => { if (m.type() === 'error') log.errors.push('console: ' + m.text()); if (process.env.VERBOSE) console.log('  [page]', m.type(), m.text()); });
  if (o.before) await o.before(page);
  await page.goto('https://berea.test/berea.html' + (o.hash || ''));
  return { ctx, page, profile };
}
module.exports = { open, log, net, S, APP };
