// The remaining paths: his cut-off outline, Spanish with Reina-Valera, long chapters, Compare and tabs, help pages.
const { start, ok, finish } = require('./lib');
// Message 11 as he pasted it: curly quotes, and ChatGPT stopped in the middle.
const CUT = '{“title”:“Matthew 1:23 - Emmanuel: God With Us”,“blocks”:[{“type”:“heading”,“text”:“1. The Prophecy of Emmanuel”},{“type”:“text”,“text”:“Matthew presents the birth of Jesus as the fulfillment of Isaiah’s prophecy. The name Emmanuel means “God with us,” establishing from the beginning that Jesus is the promised presence of God among His people.”},{“type”:“verse”,“reference”:“Matthew 1:23”},{“type”:“verse”,“reference”:“Isaiah 7:14”},{“type”:“point”,“text”:“Matthew connects the birth of Jesus directly to the prophetic promise given through Isaiah.”},';
(async () => {
  let a = await start({ w: 390, h: 844, ls: { 'berea.seenIntro': '1', 'berea.name': 'Test' } }), { page } = a;
  // ---- the outline
  await page.tap('#bottomnav [data-view="journal"]'); await page.tap('#journalModeToggle [data-jmode="outline"]'); await page.tap('#outlineImportBtn');
  await page.fill('#outlineImportInput', 'Emmanuel'); await page.tap('#outlineBuildPromptBtn'); await page.fill('#outlineImportPaste', CUT); await page.tap('#outlineDoImportBtn'); await a.wait(600);
  const st = await page.locator('#outlineImportStatus').textContent(), body = await page.locator('#journalBody, #view-journal').first().innerText(); console.log('import says:', st, '|', await page.locator('#toast').textContent().catch(() => ''));
  ok(/Emmanuel/.test(body), 'cut-off outline imports', body.slice(0, 200)); await a.shot('outline-cut');
  await page.evaluate(() => document.querySelectorAll('.sheet-backdrop.show').forEach((x) => x.classList.remove('show')));
  // ---- the longest chapter
  await page.tap('#bottomnav [data-view="read"]'); await a.goto('Psalms', 119); let t0 = Date.now(); await a.strongs(); console.log('Psalm 119 with word tags:', Date.now() - t0, 'ms', await page.locator('#readBody .sword').count(), 'words');
  t0 = Date.now(); await a.word(97, 'thy law'); console.log('word sheet:', Date.now() - t0, 'ms'); ok(/God/.test(await a.text('#guideBody')), 'Psalm 119:97 "thy" is God', (await a.text('#guideBody')).slice(0, 200)); ok(Date.now() - t0 < 4000, 'opens quickly');
  // ---- every verse with this word, and traditional cross-references
  await page.locator('#guideBody button, #guideBody a', { hasText: /Every verse/ }).first().tap(); await page.waitForSelector('#wordSheetBackdrop.show', { timeout: 15000 }); await a.wait(400); const conc = await page.locator('#wordSheetBackdrop').innerText(); console.log('every verse:', conc.replace(/\n+/g, ' | ').slice(0, 220)); ok(/\d+ occurrence/.test(conc), 'every verse with this word opens'); await a.shot('every-verse'); await page.evaluate(() => document.querySelectorAll('.sheet-backdrop.show').forEach((x) => x.classList.remove('show')));
  await page.tap('#bottomnav [data-view="read"]'); await a.goto('John', 3); const plain = page.locator('#readBody .verse[data-verse="16"]'); if (await page.locator('#readBody .sword').count()) await page.tap('#strongsModeBtn'); await page.waitForFunction(() => !document.querySelector('#readBody .sword')); await plain.tap(); await page.waitForSelector('#vsStudy');
  await page.locator('.sheet-backdrop.show button', { hasText: /TSK/ }).first().tap(); await a.wait(700); const tsk = await page.locator('.sheet-backdrop.show').first().innerText(); ok(/\d+:\d+/.test(tsk), 'TSK opens', tsk.slice(0, 160));
  await page.evaluate(() => document.querySelectorAll('.sheet-backdrop.show').forEach((x) => x.classList.remove('show')));
  // ---- Study from Compare, and from a tab
  await page.tap('#bottomnav [data-view="compare"]'); await page.waitForSelector('#compareSpread .verse'); await page.locator('#compareSpread .verse').nth(2).tap(); await page.waitForSelector('#vsStudy'); await page.tap('#vsStudy'); await a.settled(); ok(/John 3:/.test(await page.locator('#guideTitle, #guideBackdrop .guide-title, #guideHead').first().innerText()), 'Study opens from Compare'); await page.tap('#guideClose').catch(() => page.evaluate(() => document.querySelector('#guideBackdrop').classList.remove('show')));
  await page.locator('#tabstrip .tabpill[data-tab] .tlabel').first().tap(); await page.waitForSelector('#tabSpread .verse'); await page.locator('#tabSpread .verse').first().tap(); await a.wait(300); if (await page.locator('#vsStudy').isVisible()) { await page.tap('#vsStudy'); await a.settled(); ok(true, 'Study opens from a tab'); } else ok(false, 'Study opens from a tab', 'no verse menu'); await a.shot('from-tab');
  await a.done();
  // ---- Spanish, Reina-Valera
  a = await start({ w: 390, h: 844, lang: 'es', ls: { 'berea.seenIntro': '1', 'berea.name': 'Test', 'berea.translation': 'RV1909' } }); page = a.page;
  const tr = await page.locator('#trBadge').first(); await tr.selectOption('RV1909'); await a.goto('Mateo', 3); await page.locator('#readBody .verse[data-verse="16"]').tap(); await page.waitForSelector('#vsStudy'); await page.tap('#vsStudy'); await a.settled();
  for (const tab of ['who', 'notes', 'parallels']) { await page.tap(`#guideBody [data-tab="${tab}"]`); await a.settled(); await a.wait(120); await a.shot('rv-' + tab); const x = await a.text('#guideBody'); console.log('RV', tab, '|', x.replace(/\n+/g, ' | ').slice(0, 420)); }
  // ---- help pages
  for (const lang of ['es', 'en']) { await page.evaluate((l) => localStorage.setItem('berea.uiLang', l), lang); await page.reload(); await page.waitForSelector('#readBody .verse', { state: 'attached' }); await page.tap('#menuBtn'); await page.waitForSelector('#packCards .trcard'); for (const id of ['h-guide', 'h-sources']) { const h = page.locator(`[data-help="${id}"]`); await h.scrollIntoViewIfNeeded(); await h.tap(); await a.wait(200); await a.shot(`help-${lang}-${id}`); const x = await h.evaluate((e) => e.parentElement.innerText); ok(x.length > 300, `help ${id} ${lang}`, x.slice(0, 100)); } }
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
