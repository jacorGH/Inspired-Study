// Ready-made tabs, the list of notes, and the picture on the menu page.  node t_extras.js
const { start, ok, finish } = require('./lib');
(async () => {
  for (const [w, h] of [[390, 844], [375, 667], [667, 331]]) {
    const a = await start({ w, h }), page = a.page, at = `${w}x${h} `;
    await page.tap('#menuBtn'); await page.waitForSelector('#coverArt'); await a.wait(200);
    ok(await page.evaluate(() => document.querySelector('#coverArt').naturalWidth > 0), at + 'the picture loads');
    await a.shot('menu-' + w);
    await page.tap('#bottomnav [data-view="read"]'); await page.tap('#tabAddBtn'); await page.waitForSelector('#tabSheetBackdrop.show');
    ok((await page.locator('#tabSheetActions [data-ready]').count()) === 14, at + 'fourteen ready-made tabs');
    const fit = await page.evaluate(() => { const r = document.querySelector('#tabSheetBackdrop .sheet').getBoundingClientRect(), c = document.querySelector('#tabSheetClose').getBoundingClientRect(); return { top: Math.round(r.top), close: Math.round(c.bottom), h: innerHeight }; });
    ok(fit.top >= 0 && fit.close <= fit.h, at + 'the sheet and its Close button fit', fit);
    await a.shot('newtab-' + w);
    await page.tap('#tabSheetClose');
    if (w === 390) {
      // Every set must really load, with words on both sides.
      const n = 14;
      for (let i = 0; i < n; i++) {
        await page.tap('#tabAddBtn'); await page.locator(`#tabSheetActions [data-ready="${i}"]`).tap();
        await page.waitForFunction(() => document.querySelector('#view-tab.active') && !document.querySelector('#tabSpread .page-loading'), null, { timeout: 20000 }).catch(() => {});
        const got = await page.evaluate(() => [document.querySelector('#tabViewHead h1').textContent, [...document.querySelectorAll('#tabSpread .page')].map((p) => [p.querySelector('.page-title-link').textContent, p.querySelectorAll('.verse').length, p.querySelector('.verseflow').textContent.replace(/\s+/g, ' ').trim()])]);
        console.log('\n## ' + got[0]); got[1].forEach((p) => console.log('  ' + p[0] + ': ' + p[2].slice(0, 150)));
        ok(got[1].length >= 2 && got[1].every((p) => p[1] > 0), got[0] + ' shows every passage', got[1].map((p) => [p[0], p[1]]));
      }
      const count = await page.locator('.tabpill[data-tab]').count();
      await page.tap('#tabAddBtn'); await page.locator('#tabSheetActions [data-ready="0"]').tap(); await a.wait(400);
      ok((await page.locator('.tabpill[data-tab]').count()) === count, 'choosing one you already have opens it, no copy');
      await a.shot('tab-open');
    }
    // ---- notes
    await page.tap('#bottomnav [data-view="journal"]'); await page.tap('#journalModeToggle [data-jmode="notes"]'); await a.wait(400);
    if (w !== 390) { ok(/Nothing here yet|No note/.test(await a.text('#journalBody')) || (await page.locator('.note-row').count()) > 0, at + 'notes page shows'); }
    else ok(/Nothing here yet/.test(await a.text('#journalBody')), 'empty to begin with', await a.text('#journalBody'));
    const toggle = await page.evaluate(() => [...document.querySelectorAll('#journalModeToggle button')].map((b) => [b.textContent, b.scrollWidth <= b.clientWidth + 1, Math.round(b.getBoundingClientRect().right) <= innerWidth]));
    ok(toggle.every((b) => b[1] && b[2]), at + 'five Journal buttons fit', toggle);
    await page.evaluate(() => new Promise((res) => { const q = indexedDB.open('berea'); q.onsuccess = () => { const db = q.result, tx = db.transaction(['notes', 'highlights'], 'readwrite'); tx.objectStore('notes').put({ ref: 'Romans|8|28', text: 'God works it <b>together</b>', updatedAt: Date.now() }); tx.objectStore('notes').put({ ref: 'Genesis|1|1', text: 'the beginning', updatedAt: Date.now() }); tx.objectStore('highlights').put({ ref: 'John|3|16', color: 'green' }); tx.oncomplete = () => { db.close(); res(); }; }; }));
    await page.tap('#journalModeToggle [data-jmode="prayer"]'); await page.tap('#journalModeToggle [data-jmode="notes"]'); await page.waitForSelector('.note-row');
    const rows = await page.locator('.note-row strong').allInnerTexts(); ok(rows.join('|') === 'Genesis 1:1|John 3:16|Romans 8:28', at + 'listed in Bible order', rows);
    ok((await page.locator('.note-row b').count()) === 0, at + 'a note is shown as typed, not run as code');
    await page.fill('#myNotesFind', 'TOGETHER'); ok((await page.locator('.note-row').count()) === 1, at + 'search finds by words');
    await page.fill('#myNotesFind', 'john'); ok((await page.locator('.note-row strong').innerText()) === 'John 3:16', at + 'and by reference');
    await page.fill('#myNotesFind', ''); await a.shot('notes-' + w);
    await page.locator('.note-row', { hasText: 'Romans' }).tap(); await page.waitForSelector('#backToResults');
    ok(/Romans 8/.test(await a.text('#readChapterTitle')), at + 'tapping goes to the verse', await a.text('#readChapterTitle'));
    await page.tap('#backToResults'); await page.waitForSelector('#view-journal.active .note-row'); ok(true, at + 'and back to the list');
    if (w === 390) {
      await page.evaluate(() => localStorage.setItem('berea.uiLang', 'es')); await page.reload(); await page.waitForSelector('#readBody .verse');
      await page.tap('#tabAddBtn'); await page.waitForSelector('#tabSheetBackdrop.show'); const es = await a.text('#tabSheetActions'); ok(/Nacido de una virgen/.test(es) && /Isaías 7:14/.test(es) && /Este capítulo/.test(es), 'Spanish sheet', es.slice(0, 200)); await page.tap('#tabSheetClose');
      await page.tap('#bottomnav [data-view="journal"]'); await page.tap('#journalModeToggle [data-jmode="notes"]'); await page.waitForSelector('.note-row'); ok(/Notas/.test(await a.text('#journalModeToggle')) && /Resaltado/.test(await a.text('#journalBody')), 'Spanish notes');
      await a.shot('notes-es');
    }
    await a.done();
  }
  finish();
})().catch((e) => { console.log(e); process.exit(1); });
