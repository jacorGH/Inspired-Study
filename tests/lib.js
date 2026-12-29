// Shared steps for the browser tests.
const { open, log, net, S } = require('./bench'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const SHOTS = S + '/shots'; fs.mkdirSync(SHOTS, { recursive: true });
let fails = 0, passes = 0;
const ok = (cond, what, extra) => { if (cond) { passes++; if (process.env.LOUD) console.log('  ok   ' + what); } else { fails++; console.log('  FAIL ' + what + (extra !== undefined ? '  -> ' + JSON.stringify(extra).slice(0, 400) : '')); } };
// A phone that already downloaded everything. Made once, then copied for each test.
const copyProfile = () => { if (!fs.existsSync(S + '/seeded')) execFileSync(process.execPath, [path.join(__dirname, 'seed.js')], { stdio: 'inherit' }); const d = fs.mkdtempSync(S + '/run-'); fs.cpSync(S + '/seeded', d, { recursive: true }); return d; };
async function start(o = {}) {
  const profile = o.profile || (o.fresh ? undefined : copyProfile());
  const r = await open(Object.assign({}, o, { profile }));
  if (o.lang) await r.page.evaluate((l) => localStorage.setItem('berea.uiLang', l), o.lang);
  if (o.ls) await r.page.evaluate((l) => Object.entries(l).forEach(([k, v]) => localStorage.setItem(k, v)), o.ls);
  if (o.lang || o.ls) await r.page.reload();
  await r.page.waitForSelector('#readBody .verse, #studyBody .hint', { state: 'attached' });
  const page = r.page;
  const h = Object.assign(r, {
    shot: (name) => page.screenshot({ path: `${SHOTS}/${name}.png` }),
    text: (sel) => page.locator(sel).first().innerText(),
    goto: async (book, ch) => {           // through the real picker
      await page.tap('#refBtn'); await page.locator('#pickerBody .book-btn', { hasText: new RegExp('^' + book + '$') }).first().tap();
      await page.locator('#pickerBody .chapter-btn', { hasText: new RegExp('^' + ch + '$') }).first().tap();
      await page.waitForFunction(([b, c]) => (document.querySelector('#readBody').dataset.place === undefined || document.querySelector('#readBody').dataset.place) && document.querySelector('#readChapterTitle').textContent === `${b} ${c}` && document.querySelector('#readBody .verse'), [book, ch]);
    },
    strongs: async () => { await page.tap('#strongsModeBtn'); await page.waitForSelector('#readBody .sword'); },
    word: async (verse, word, nth = 0) => {
      const w = page.locator(`#readBody .verse[data-verse="${verse}"] .sword`).filter({ hasText: new RegExp('^\\s*' + word + '\\s*$') }).nth(nth);
      await w.scrollIntoViewIfNeeded(); await w.tap(); await h.settled();
    },
    settled: () => page.waitForFunction(() => document.querySelector('#guideBackdrop').classList.contains('show') && document.querySelector('#guideBody').children.length && !document.querySelector('#guideBody [data-pending]'), null, { timeout: 20000 }),
    wait: (ms) => page.waitForTimeout(ms),
    done: async () => { await r.ctx.close(); fs.rmSync(r.profile, { recursive: true, force: true }); },
  });
  return h;
}
const finish = () => {
  const miss = [...new Set(log.missing)], errs = log.errors.filter((e) => !/Failed to load resource/.test(e));
  if (miss.length) console.log('not answered:', miss.slice(0, 12));
  if (errs.length) { console.log('PAGE ERRORS:', errs.slice(0, 8)); fails++; }
  console.log(`${passes} passed, ${fails} failed`); process.exitCode = fails ? 1 : 0;
};
module.exports = { start, ok, finish, log, net, S, SHOTS };
