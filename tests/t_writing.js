// The big writing boxes and "Check grammar".  node t_writing.js
const { start, ok, finish } = require('./lib');
(async () => {
  for (const [w, h] of [[390, 844], [375, 667], [667, 331]]) {
    const a = await start({ w, h }), page = a.page, at = `${w}x${h} `;
    const sent = []; let mode = 'ok', consent = false; const asked = [];
    page.on('dialog', (d) => { asked.push(d.message()); consent ? d.accept() : d.dismiss(); });
    // A stand-in for LanguageTool, answering in its documented shape.
    await page.route('https://api.languagetool.org/**', (r) => {
      const text = new URLSearchParams(r.request().postData()).get('text'); sent.push(text);
      if (mode === 'off') return r.abort();
      if (mode === 'busy') return r.fulfill({ status: 429, headers: { 'access-control-allow-origin': '*' }, body: 'slow down' });
      const matches = [];
      for (const [bad, good] of [['teh', 'the'], ['are family', 'our family'], [' ,', ',']]) { const i = text.indexOf(bad); if (i >= 0) matches.push({ offset: i, length: bad.length, message: 'Possible mistake', replacements: [{ value: good }] }); }
      return r.fulfill({ status: 200, headers: { 'access-control-allow-origin': '*' }, contentType: 'application/json', body: JSON.stringify({ matches }) });
    });
    const fits = async (sel) => page.evaluate((s) => { const r = document.querySelector(s).getBoundingClientRect(); return { h: Math.round(r.height), w: Math.round(r.width), left: r.left >= 0, right: r.right <= innerWidth + 1 }; }, sel);
    await page.tap('#bottomnav [data-view="journal"]'); await page.tap('#journalModeToggle [data-jmode="prayer"]'); await page.waitForSelector('#prayerAddInput'); await a.wait(700);
    let box = await fits('#prayerAddInput');
    ok(box.h >= 100 && box.w >= w - 60 && box.right, at + 'the prayer box is big and full width', box);
    const attrs = await page.evaluate(() => { const b = document.querySelector('#prayerAddInput'); return [b.tagName, b.spellcheck, b.getAttribute('autocorrect'), parseFloat(getComputedStyle(b).fontSize)]; });
    ok(attrs[0] === 'TEXTAREA' && attrs[1] && attrs[2] === 'on' && attrs[3] >= 16, at + 'spell check on, type big enough not to zoom', attrs);
    const long = 'Lord be with teh household , and keep are family safe.\nAnother line.\nAnother line.\nAnother line.\nAnother line.';
    await page.fill('#prayerAddInput', long);
    const grown = (await fits('#prayerAddInput')).h; ok(grown > box.h, at + 'it grows with the words', [box.h, grown]);
    const btn = page.locator('#prayerAddForm .write-tools button');
    ok((await btn.boundingBox()).height >= 44, at + 'the button is big enough to tap');
    await btn.tap(); await a.wait(300); ok(sent.length === 0 && asked.length === 1, at + 'saying no sends nothing', sent);
    consent = true; await btn.tap(); await page.waitForSelector('.grammar-item');
    ok(sent.length === 1 && (await page.locator('#prayerAddForm .grammar-item').count()) === 3, at + 'three suggestions');
    ok((await page.locator('.grammar a[href="https://languagetool.org"]').count()) === 1, at + 'the checker is credited');
    await a.shot('grammar-' + w);
    for (let i = 0; i < 3; i++) await page.locator('#prayerAddForm .grammar-fix button').first().tap();
    const fixed = await page.inputValue('#prayerAddInput');
    ok(fixed.startsWith('Lord be with the household, and keep our family safe.'), at + 'each fix lands in the right place', fixed);
    // A half-written request survives the page redrawing, with the fixes.
    await page.tap('#journalModeToggle [data-jmode="plan"]'); await page.tap('#journalModeToggle [data-jmode="prayer"]'); await page.waitForSelector('#prayerAddInput'); await a.wait(700);
    ok((await page.inputValue('#prayerAddInput')) === fixed, at + 'draft kept');
    await page.locator('#prayerAddForm button[type=submit]').tap(); await page.waitForSelector('.prayer-row');
    ok((await page.inputValue('#prayerAddInput')) === '' && asked.length === 2, at + 'added; asked only until agreed', asked.length);
    // Rewording a saved request
    await page.locator('.prayer-row').first().tap(); await page.waitForSelector('#prayerSheetBackdrop.show');
    await page.fill('#prayerSheetRequest', 'A reworded request <b>x</b>'); await page.fill('#prayerSheetDetail', 'Some detail.'); await a.shot('prayer-sheet-' + w);
    await page.locator('#prayerSheetClose').tap(); await page.waitForFunction(() => /reworded/.test(document.querySelector('.prayer-row .trcard-name').textContent));
    ok((await page.locator('.prayer-row b').count()) === 0, at + 'reworded, and shown as typed');
    await page.locator('.prayer-row').first().tap(); await page.fill('#prayerSheetRequest', '   '); await page.locator('#prayerMarkPrayed').tap(); await a.wait(400);
    ok(/reworded/.test(await page.locator('.prayer-row .trcard-name').first().innerText()), at + 'emptying it keeps the old words');
    // Offline and busy
    await page.fill('#prayerAddInput', 'teh');
    mode = 'off'; await btn.tap(); await page.waitForFunction(() => /connection/.test(document.querySelector('#prayerAddForm .grammar').textContent)); ok((await page.inputValue('#prayerAddInput')) === 'teh', at + 'offline says so, text kept');
    mode = 'busy'; await btn.tap(); await page.waitForFunction(() => /busy/.test(document.querySelector('#prayerAddForm .grammar').textContent)); ok(true, at + 'busy says so');
    mode = 'ok';
    // Outline: the big box instead of a pop-up
    await page.tap('#journalModeToggle [data-jmode="outline"]'); page.removeAllListeners('dialog'); page.once('dialog', (d) => d.accept('Test outline'));
    await page.tap('#outlineNewBtn'); await page.waitForSelector('#outlineAddEndBtn');
    await page.tap('#outlineAddEndBtn'); await page.tap('#outlineInsertBackdrop [data-instype="question"]'); await page.waitForSelector('#writerBackdrop.show');
    const save = await page.locator('#writerSave').boundingBox(); box = await fits('#writerInput');
    ok(box.h >= 100 && box.right, at + 'writing box for a question', box);
    await page.fill('#writerInput', 'What is teh point?'); await page.locator('#writerBackdrop .write-tools button').tap().catch(() => {});
    page.on('dialog', (d) => d.accept());
    await page.waitForSelector('#writerBackdrop .grammar-fix button'); await a.shot('writer-' + w);
    await page.locator('#writerBackdrop .grammar-fix button').tap(); await page.locator('#writerSave').tap();
    await page.waitForFunction(() => /What is the point\?/.test(document.querySelector('#journalBody').textContent)); ok(true, at + 'saved into the outline');
    await page.locator('[data-add-answer]').tap(); await page.waitForSelector('#writerBackdrop.show');
    await page.fill('#writerInput', 'One.\nTwo.'); await page.locator('#writerCancel').tap(); await a.wait(200);
    ok((await page.locator('[data-add-answer]').count()) === 1, at + 'Cancel saves nothing');
    // Verse note
    await page.tap('#bottomnav [data-view="read"]'); await page.waitForSelector('#readBody .verse'); await page.locator('#readBody .verse').first().tap();
    await page.waitForSelector('#verseSheetBackdrop.show');
    await page.fill('#vsNoteInput', 'teh start'); await page.locator('#verseSheetBackdrop .write-tools button').tap();
    await page.waitForSelector('#verseSheetBackdrop .grammar-fix button'); await a.shot('verse-note-' + w);
    await page.locator('#verseSheetBackdrop .grammar-fix button').tap(); ok((await page.inputValue('#vsNoteInput')) === 'the start', at + 'verse note fixed');
    await a.done();
  }
  await finish();
})();
