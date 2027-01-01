// The King James and Strong's save themselves on a phone that has nothing.   node t_autosave.js
const { start, ok, finish, net } = require('./lib');
const saved = (page) => page.evaluate(() => new Promise((r) => { const q = indexedDB.open('berea'); q.onsuccess = () => { const g = q.result.transaction('meta').objectStore('meta').getAll(); g.onsuccess = () => { r(g.result.filter((m) => m.downloaded || m.built).map((m) => m.id).sort()); q.result.close(); }; }; }));
const ALL = ['KJV', 'concordance', 'strongs-greek', 'strongs-hebrew', 'tagged-KJV'];
const done = async (a) => { for (let i = 0; i < 400; i++) { if ((await saved(a.page)).join() === ALL.join()) return true; await a.wait(500); } return false; };
(async () => {
  for (const [w, h] of [[390, 844], [667, 331]]) {
    net.delay = 20;
    let a = await start({ w, h, fresh: true, autoSave: true }), page = a.page, at = `${w}x${h} `;
    await page.waitForSelector('#saveBar:not([hidden])', { timeout: 20000 });
    ok(/Saving to your phone/.test(await a.text('#saveText')), at + 'a bar says what is happening');
    const box = await page.locator('#saveBar').boundingBox(); ok(box.height <= 40 && box.y + box.height <= h, at + 'the bar is small and on screen', box);
    await a.shot('saving-' + w);
    await page.tap('#bottomnav [data-view="journal"]'); await page.waitForSelector('#journalBody > *'); ok(await page.locator('#journalBody > *').first().isVisible(), at + 'the app still works while saving');
    ok(await done(a), at + 'everything saved with nothing tapped', await saved(page));
    await page.waitForSelector('#saveBar', { state: 'hidden' });
    await page.tap('#menuBtn'); await page.waitForSelector('.trcard:has([data-tr="KJV"])');
    ok(/full offline/.test(await a.text('.trcard:has([data-tr="KJV"]) .trcard-status')), at + 'the library shows it');
    net.delay = 0;
    if (w === 390) {
      // Opening again saves nothing twice; with no signal the words still work.
      await page.reload(); await a.wait(4000);
      ok(await page.locator('#saveBar').isHidden(), at + 'nothing is saved twice');
      net.off = true; await page.tap('#bottomnav [data-view="read"]'); await page.waitForSelector('#readBody .verse'); await a.strongs();
      ok((await page.locator('#readBody .sword').count()) > 0, at + 'Strong\'s works with no signal'); net.off = false;
    }
    await a.done();
  }
  // A site that is down: the rest still saves, and it is tried again next time.
  net.status['bolls.life'] = 503;
  const a = await start({ fresh: true, autoSave: true }), page = a.page;
  await page.waitForFunction(() => /Not everything saved/.test(document.querySelector('#toast').textContent), null, { timeout: 120000 });
  ok((await saved(page)).join() === 'KJV,strongs-greek,strongs-hebrew', 'the others still save', await saved(page));
  delete net.status['bolls.life']; await page.reload();
  ok(await done(a), 'the rest arrives on the next open', await saved(page));
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
