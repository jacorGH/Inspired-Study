const { start, ok, finish } = require('./lib');
(async () => {
  const a = await start({ scale: 2, w: +(process.argv[2] || 440), h: +(process.argv[3] || 956) }); const { page } = a, W = process.argv[2] || 440;
  const title = () => a.text('#guideTitle'), top = () => page.evaluate(() => document.querySelector('#content').scrollTop);
  await a.goto('Matthew', 3); await a.strongs();
  // word -> person -> back
  await a.word(16, 'he saw'); const place = await top();
  await page.locator('#guideBody .bref', { hasText: 'Mark 1:10' }).tap(); await a.settled();
  ok(await title() === 'Mark 1:10', 'passage page', await title()); await a.wait(80); await a.shot(`flow-${W}-passage`);
  ok(/Back|\u2039/.test(await a.text('#guideBack')) && /he saw/.test(await a.text('#guideBack')), 'back bar names the word', await a.text('#guideBack'));
  ok(/heavens opened/.test(await a.text('#guideBody')), 'passage text shown');
  // read in context and back
  await page.locator('#guideBody [data-read]').tap(); await page.waitForFunction(() => document.querySelector('#readChapterTitle').textContent === 'Mark 1' && document.querySelector('#readBody .verse.flash'));
  await a.wait(150);
  const seen = await page.evaluate(() => { const r = document.querySelector('#readBody .verse[data-verse="10"]').getBoundingClientRect(), h = document.querySelector('.read-head').getBoundingClientRect(), n = document.querySelector('#tabstrip').getBoundingClientRect(); return { verseTop: r.top, headBottom: h.bottom, stripTop: n.top }; });
  ok(seen.verseTop >= seen.headBottom - 1 && seen.verseTop < seen.stripTop, 'the verse is on screen, below the title', seen);
  await a.shot(`flow-${W}-context`);
  ok(/Back to .*he saw/.test(await a.text('#backToResults')), 'chip names the way back', await a.text('#backToResults'));
  await page.evaluate(() => { document.querySelector('#content').scrollTop = 0; }); await page.tap('#backToResults'); await a.settled(); await a.wait(200);
  ok(await title() === 'he saw Matthew 3:16' && await a.text('#readChapterTitle') === 'Matthew 3', 'back at the word, over Matthew 3', [await title(), await a.text('#readChapterTitle')]);
  ok(Math.abs(await top() - place) < 3, 'and at the same spot', [await top(), place]);
  ok(!(await page.locator('#backToResults').count()), 'chip is gone once used');
  // person page
  await page.locator('#guideBody .who-name').first().tap(); await a.settled(); await a.wait(80);
  ok(await title() === 'Jesus', 'person page', await title()); await a.shot(`flow-${W}-person`);
  const person = await a.text('#guideBody'); if (process.env.TEXT) console.log(person.slice(0, 300));
  await page.tap('#guideBack'); ok(await title() === 'he saw Matthew 3:16', 'back from person', await title());
  // side by side
  await page.locator('#guideBody .bref', { hasText: 'John 1:32' }).tap(); await a.settled();
  await page.locator('#guideBody [data-pair]').tap(); await page.waitForFunction(() => document.querySelectorAll('#tabSpread .verse').length >= 4);
  ok((await page.locator('#tabSpread .page').count()) === 2, 'two pages side by side'); await a.wait(100); await a.shot(`flow-${W}-pair`);
  const tabs = await page.locator('.tabpill[data-tab]').count();
  await page.tap('#bottomnav [data-view="read"]'); await page.waitForSelector('#readBody .sword'); await a.wait(200);
  ok(Math.abs(await top() - place) < 3, 'Read remembers the place after a tab', [await top(), place]);
  await a.word(16, 'he saw'); await page.locator('#guideBody .bref', { hasText: 'John 1:32' }).tap(); await a.settled(); await page.locator('#guideBody [data-pair]').tap(); await a.wait(300);
  ok(await page.locator('.tabpill[data-tab]').count() === tabs, 'the same pair again reuses its tab');
  // follow a person
  await page.tap('#bottomnav [data-view="read"]'); await page.waitForSelector('#readBody .sword'); await a.wait(250); await a.word(16, 'he saw');
  await page.locator('#guideBody [data-follow]').tap(); await page.waitForSelector('#traceChip'); await a.wait(150);
  const chip = await a.text('#traceChip'), lit = await page.locator('#readBody .trace').count(); console.log('trace chip:', chip.replace(/\n/g, ' | '), '| lit', lit);
  ok(new RegExp('Jesus: ' + lit + ' places').test(chip), 'count matches what is lit'); await a.shot(`flow-${W}-trace`);
  await page.tap('#strongsModeBtn'); await a.wait(200); ok(await page.locator('#readBody .trace').count() === lit, 'still lit with Strong\u2019s off');
  await a.goto('Matthew', 4); await page.waitForSelector('#readBody .trace'); console.log('next chapter:', (await a.text('#traceChip')).replace(/\n/g, ' | '));
  await page.locator('#traceChip button').tap(); await page.waitForFunction(() => !document.querySelector('.trace') && !document.querySelector('#traceChip')); ok(true, 'Stop clears it');
  // stepping
  await a.goto('Malachi', 4); await page.locator('#readBody .verse[data-verse="6"]').tap(); await page.tap('#vsStudy'); await a.settled();
  await page.tap('#guideNext'); await a.settled(); await page.waitForFunction(() => /Matthew 1:1/.test(document.querySelector('#guideTitle').textContent)); ok(true, 'Malachi 4:6 steps to Matthew 1:1');
  await page.tap('#guidePrev'); await page.waitForFunction(() => /Malachi 4:6/.test(document.querySelector('#guideTitle').textContent)); ok(true, 'and back');
  await page.tap('#guideClose'); ok(!(await page.locator('#guideBackdrop.show').count()), 'close');
  await a.goto('Genesis', 1); await page.locator('#readBody .verse[data-verse="1"]').tap(); await page.tap('#vsStudy'); await a.settled(); await page.tap('#guidePrev'); await a.wait(200); ok(await title() === 'Genesis 1:1', 'nothing before Genesis 1:1');
  await page.tap('#guideClose');
  // book page
  await a.goto('Philippians', 2); await page.tap('#bookInfoBtn'); await a.settled(); await a.wait(80); ok(await title() === 'Philippians', 'book page', await title()); await a.shot(`flow-${W}-book`);
  if (process.env.TEXT) console.log((await a.text('#guideBody')).slice(0, 1500));
  await page.keyboard.press('Escape'); ok(!(await page.locator('#guideBackdrop.show').count()), 'Escape closes');
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
