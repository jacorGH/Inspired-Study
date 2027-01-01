// Updating from the last release with work in it. Put that release's berea.html in the folder OLD names.
const { start, ok, finish, net, log, S } = require('./lib'), fs = require('fs');
const OLD = process.env.OLD || S + '/old-app';
if (!fs.existsSync(OLD + '/berea.html')) { console.log('skipped: no older berea.html in ' + OLD); process.exit(0); }
(async () => {
  const profile = fs.mkdtempSync(S + '/old-'); net.app = OLD;
  let a = await start({ profile }); let page = a.page;
  await page.tap('#menuBtn'); await page.waitForSelector('[data-tr="WEB"]'); await page.tap('#trcards [data-tr="WEB"]'); await page.waitForFunction(() => /Retry|Re-download/.test(document.querySelector('[data-tr="WEB"]')?.textContent || ''), null, { timeout: 60000 });
  console.log('old WEB card:', await page.locator('.trcard:has([data-tr="WEB"]) .trcard-status').innerText());
  await page.tap('#bottomnav [data-view="read"]'); await page.selectOption('#trBadge', 'WEB'); await a.goto('Matthew', 3); console.log('old WEB text:', (await a.text('#readBody .verse[data-verse="13"]')).slice(0, 70));
  await page.selectOption('#trBadge', 'KJV'); await a.goto('John', 3); await page.waitForFunction(() => /begotten/.test(document.querySelector('#readBody').innerText));
  await page.locator('#readBody .verse[data-verse="16"]').tap(); await page.waitForSelector('#vsSwatches button'); await a.wait(500); await page.fill('#vsNoteInput', 'my own note'); await page.locator('#vsSwatches button').nth(2).tap(); await page.waitForSelector('.verse.hl-green');
  await page.locator('#readBody .verse[data-verse="16"]').tap(); await page.tap('#vsMemorize'); await a.wait(300);
  const raw = await page.evaluate(() => new Promise((r) => { const q = indexedDB.open('berea'); q.onsuccess = () => { const g = q.result.transaction('memoryVerses').objectStore('memoryVerses').getAll(); g.onsuccess = () => { r([q.result.version, g.result[0].text.slice(0, 40)]); q.result.close(); }; }; })); console.log('old database version and memory verse:', raw);
  await a.ctx.close();
  delete net.app; log.errors.length = 0; log.missing.length = 0;                                                       // now the update
  a = await start({ profile }); page = a.page; await a.goto('John', 3);
  ok(await page.locator('.verse.hl-green[data-verse="16"] .notemark').count() === 1, 'highlight and note survive');
  await page.locator('#readBody .verse[data-verse="16"]').tap(); await a.wait(200); ok(await page.inputValue('#vsNoteInput') === 'my own note', 'note text'); await page.tap('#vsClose');
  ok(await page.locator('.tabpill[data-tab]').count() === 2, 'tabs survive');
  await page.tap('#menuBtn'); await page.waitForSelector('.trcard:has([data-tr="WEB"])'); const card = await page.locator('.trcard:has([data-tr="WEB"]) .trcard-status').innerText(); console.log('new WEB card:', card); ok(/Not downloaded yet/.test(card), 'old WEB cleared');
  await page.tap('#trcards [data-tr="WEB"]'); await page.waitForFunction(() => /Retry|Re-download/.test(document.querySelector('[data-tr="WEB"]')?.textContent || ''), null, { timeout: 60000 }); ok(/full offline/.test(await page.locator('.trcard:has([data-tr="WEB"]) .trcard-status').innerText()), 'all 66 books now');
  await page.tap('#bottomnav [data-view="read"]'); await page.selectOption('#trBadge', 'WEB'); await a.goto('Matthew', 3); const w = await a.text('#readBody .verse[data-verse="13"]'); console.log('new WEB text:', w.slice(0, 70)); ok(/Jesus came from Galilee/.test(w), 'WEB says Jesus');
  await page.tap('#bottomnav [data-view="journal"]'); await page.tap('#journalModeToggle [data-jmode="memory"]'); await page.tap('#memStartBtn'); await page.tap('#memRevealBtn'); const mv = await a.text('#memPracticeText'); console.log('memory verse now:', mv.slice(0, 50)); ok(/^For God/.test(mv.trim()), 'number gone from memory verse');
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
