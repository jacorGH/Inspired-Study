const { start, ok, finish, net, log } = require('./lib');
(async () => {
  const a = await start({ scale: 2, ls: { 'berea.seenIntro': '1' } }); const { page } = a;
  // ---- topics
  await page.tap('#bottomnav [data-view="search"]'); await page.tap('#searchModeToggle [data-mode="topics"]'); await page.fill('#topicSearchInput', 'pharisees'); await page.waitForSelector('#searchResults [data-article]'); await a.wait(250);
  console.log('topics:', (await a.text('#searchResults')).split('\n').filter(Boolean).slice(0, 12).join(' | ')); await a.shot('topics');
  await page.locator('#searchResults [data-article]').first().tap(); await a.settled(); await a.wait(100); ok(/Pharisees/.test(await a.text('#guideTitle')), 'article opens', await a.text('#guideTitle')); await a.shot('article');
  const art = await a.text('#guideBody'); ok(art.length > 1500, 'article text', art.length); const refs = await page.locator('#guideBody .bref').count(), links = await page.locator('#guideBody .aref').count(); console.log('article refs', refs, 'links to other articles', links);
  if (links) { const n = await page.locator('#guideBody .aref').first().innerText(); await page.locator('#guideBody .aref').first().tap(); await page.waitForFunction((x) => document.querySelector('#guideTitle').textContent !== x, 'Pharisees'); await a.settled(); console.log('link', n, '->', await a.text('#guideTitle')); await page.tap('#guideBack'); ok(/Pharisees/.test(await a.text('#guideTitle')), 'back to article'); }
  await page.locator('#guideBody .bref').first().tap(); await a.settled(); await page.locator('#guideBody [data-read]').tap(); await page.waitForSelector('#backToResults'); ok(/Pharisees/.test(await a.text('#backToResults')), 'way back to the article'); await page.tap('#backToResults'); await a.settled();
  ok(await page.locator('#view-search.active').count() === 1 && /Pharisees/.test(await a.text('#guideTitle')), 'back on Search with the article open'); await page.tap('#guideClose'); ok((await page.inputValue('#topicSearchInput')) === 'pharisees', 'search box kept');
  await page.fill('#topicSearchInput', 'zzzz'); await page.waitForSelector('#searchResults .hint'); console.log('nothing found:', await a.text('#searchResults'));
  // ---- packs
  await page.tap('#menuBtn'); await page.waitForSelector('#packCards [data-pack]'); await page.locator('#packCards').scrollIntoViewIfNeeded(); await a.wait(100); await a.shot('library');
  const release = require('fs').readFileSync(require('./bench').APP + '/berea.html', 'utf8').match(/const APP_VERSION = "([\d.]+)"/)[1];
  ok((await page.locator('#appVersion').innerText()).includes('Berea ' + release), 'version shown');
  const line = (id) => page.locator('#packline-' + id).innerText(), idle = (id) => page.waitForFunction((x) => { const b = document.querySelector('#packCards [data-pack]'); return (!b || !b.disabled) && !/One moment/.test(document.querySelector('#packline-' + x).textContent); }, id, { timeout: 180000 });
  let t = Date.now(); await page.tap('#packCards [data-pack="core"]'); await idle('core'); await a.wait(300); console.log('core:', await line('core'), ((Date.now() - t) / 1000).toFixed(1) + 's'); ok(/Saved on your phone/.test(await line('core')), 'core saved');
  // GitHub says slow down partway
  net.status['StudyNotes/v2026-12-17/eng/json/05'] = 429; await page.tap('#packCards [data-pack="notes"]'); await idle('notes'); await a.wait(300); console.log('notes, throttled:', await line('notes'), '| toast:', await a.text('#toast'), '| button:', await a.text('#packCards [data-pack="notes"]')); ok(/slow down/.test(await line('notes')) && /Continue/.test(await a.text('#packCards [data-pack="notes"]')), 'throttling explained, Continue offered'); await a.shot('library-busy');
  delete net.status['StudyNotes/v2026-12-17/eng/json/05']; const asked = log.asked.length; t = Date.now(); await page.tap('#packCards [data-pack="notes"]'); await idle('notes'); await a.wait(400); console.log('notes, continued:', await line('notes'), 'new requests', log.asked.length - asked, ((Date.now() - t) / 1000).toFixed(1) + 's'); ok(/Saved on your phone/.test(await line('notes')), 'notes saved'); ok(log.asked.length - asked < 262, 'did not start over', log.asked.length - asked);
  t = Date.now(); await page.tap('#packCards [data-pack="articles"]'); await idle('articles'); await a.wait(400); console.log('articles:', await line('articles'), ((Date.now() - t) / 1000).toFixed(1) + 's'); ok(/Saved on your phone/.test(await line('articles')), 'articles saved');
  // ---- all of it with no connection
  net.off = true; await page.reload(); await page.waitForSelector('#readBody .verse');
  await a.goto('Romans', 8); await page.locator('#readBody .verse[data-verse="28"]').tap(); await page.tap('#vsStudy'); await a.settled();
  for (const tab of ['notes', 'who', 'parallels', 'book']) { await page.tap(`#guideBody [data-tab="${tab}"]`); await a.settled(); ok(!(await page.locator('#guideBody [data-problem]').count()), `offline: ${tab}`); }
  await page.evaluate(() => Object.defineProperty(navigator, 'onLine', { configurable: true, get: () => false }));
  await page.tap('#guideBody [data-tab="scholars"]'); await a.settled(); console.log('offline scholars:', (await page.locator('#guideBody [data-problem]').allInnerTexts()).join(' / ')); ok(/offline|saved/.test((await page.locator('#guideBody [data-problem]').allInnerTexts()).join()), 'offline scholars says why'); await a.shot('offline-scholars');
  net.off = false; await page.evaluate(() => { delete navigator.onLine; }); await page.locator('#guideBody [data-retry]').tap(); await a.settled(); ok(!(await page.locator('#guideBody [data-problem]').count()), 'Try again works once back online');
  await page.tap('#guideClose');
  // ---- remove
  page.once('dialog', (d) => { console.log('asks:', d.message()); d.accept(); }); await page.tap('#menuBtn'); await page.waitForSelector('#packRemoveBtn'); await page.locator('#packRemoveBtn').scrollIntoViewIfNeeded(); await page.tap('#packRemoveBtn'); await page.waitForSelector('#packCards [data-pack="core"]'); ok(/About/.test(await line('core')), 'removed', await line('core'));
  // ---- data folder forgotten
  net.status['berea.test/data/'] = 404; await page.reload(); await page.waitForSelector('#readBody .verse'); await a.goto('Matthew', 3); await a.strongs(); await a.word(16, 'he saw'); const said = await page.locator('#guideBody [data-problem]').allInnerTexts(); console.log('no data folder:', said); ok(said.length === 1 && /folder named data/.test(said[0]), 'missing data folder explained once'); ok(/G1492/.test(await a.text('#guideBody')), 'Strong\u2019s still works without it'); await a.shot('no-data');
  delete net.status['berea.test/data/']; await page.locator('#guideBody [data-retry]').tap(); await a.settled(); ok(/Jesus/.test(await a.text('#guideBody .who-name')), 'recovers with Try again');
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
