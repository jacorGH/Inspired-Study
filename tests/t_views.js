// Every other view, to see that nothing outside the study pages broke.
const { start, ok, finish } = require('./lib');
(async () => {
  const lang = process.argv[2] || 'en', a = await start({ scale: 1.5, lang, ls: { 'berea.seenIntro': '1', 'berea.name': 'Test' } }); const { page } = a;
  const snap = async (n) => { await a.wait(200); await a.shot(`view-${lang}-${n}`); };
  await snap('read');
  await page.tap('#bottomnav [data-view="compare"]'); await page.waitForSelector('#compareSpread .verse'); await snap('compare');
  await page.tap('#bottomnav [data-view="search"]'); await page.fill('#searchInput', 'mercy'); await page.tap('#searchGo'); await page.waitForSelector('#searchResults .result'); await snap('search');
  await page.tap('#bottomnav [data-view="study"]'); await snap('study');
  for (const m of ['prayer', 'plan', 'memory', 'outline']) { await page.tap('#bottomnav [data-view="journal"]'); await page.tap(`#journalModeToggle [data-jmode="${m}"]`); await snap('journal-' + m); }
  await page.tap('#menuBtn'); await page.waitForSelector('#packCards .trcard'); await snap('library1');
  for (let i = 2; i < 6; i++) { await page.evaluate(() => { document.querySelector('#content').scrollTop += 690; }); await snap('library' + i); }
  await page.evaluate(() => { const c = document.querySelector('#content'); c.scrollTop = c.scrollHeight; }); await snap('library-end');
  const wide = await page.evaluate(() => [...document.querySelectorAll('.view.active *')].filter((e) => e.getBoundingClientRect().right > innerWidth + 1).length); ok(!wide, 'nothing hangs off the side', wide);
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
