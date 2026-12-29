const { start, ok, finish, net } = require('./lib');
(async () => {
  const W = +(process.argv[2] || 440), H = +(process.argv[3] || 956);
  const a = await start({ scale: 2, w: W, h: H, ls: { 'berea.seenIntro': '1' } }); const { page } = a, tag = `${W}x${H}`;
  const box = (sel) => page.evaluate((s) => { const r = document.querySelector(s).getBoundingClientRect(); return { top: r.top, bottom: r.bottom, h: r.height, left: r.left, w: r.width }; }, sel);
  await a.goto('John', 4); await a.goto('John', 3);
  // the 16px slot above the pinned title
  await page.evaluate(() => { document.querySelector('#content').scrollTop = 400; }); await a.wait(80);
  const c = await box('#content'), hd = await box('.read-head');
  ok(Math.abs(c.top - hd.top) < 1, 'no gap above the pinned title', { content: c.top, head: hd.top });
  // highlight without losing your place
  await page.locator('#readBody .verse[data-verse="16"]').scrollIntoViewIfNeeded(); await a.wait(50);
  const before = await page.evaluate(() => document.querySelector('#content').scrollTop);
  await page.locator('#readBody .verse[data-verse="16"]').tap(); await page.waitForSelector('#vsSwatches button'); await page.locator('#vsSwatches button').nth(1).tap(); await page.waitForSelector('#readBody .verse.hl-yellow'); await a.wait(80);
  const after = await page.evaluate(() => document.querySelector('#content').scrollTop); ok(Math.abs(before - after) < 3, 'highlighting keeps your place', [before, after]);
  // notes pane
  await page.tap('#notesModeBtn'); await page.waitForSelector('#notesBody .pnote'); await a.wait(200); await a.shot(`pane-${tag}`);
  const p = await box('#notesPane'), strip = await box('#tabstrip'); ok(p.h > 90 && p.bottom <= strip.top + 1, 'pane sits above the tabs', p);
  const now = async () => page.evaluate(() => { const b = document.querySelector('#notesBody').getBoundingClientRect(); const n = [...document.querySelectorAll('.pnote.now')]; return { top: document.querySelector('#readBody .verse') && [...document.querySelectorAll('#readBody .verse')].find((v) => v.getBoundingClientRect().bottom > document.querySelector('.read-head').getBoundingClientRect().bottom + 6).dataset.verse, now: n.map((x) => x.querySelector('.snote-ref').textContent), seen: n.some((x) => { const r = x.getBoundingClientRect(); return r.bottom > b.top && r.top < b.bottom; }) }; });
  for (const v of [1, 8, 16, 30]) {
    await page.evaluate((n) => { const e = document.querySelector(`#readBody .verse[data-verse="${n}"]`), h = document.querySelector('.read-head').getBoundingClientRect().bottom; document.querySelector('#content').scrollTop += e.getBoundingClientRect().top - h - 8; }, v);
    await a.wait(150); const s = await now(); console.log('  top verse', s.top, 'notes', s.now.join(' '), 'in view', s.seen); if (s.now.length) ok(s.seen, `note for verse ${v} is in view`);
  }
  // tap the note's own verse, and a link inside a note
  await page.locator('#notesBody .snote-ref').first().scrollIntoViewIfNeeded(); await page.locator('#notesBody .snote-ref').first().tap(); await a.wait(200); ok((await now()).top === '1', 'tapping a note goes to its verse', await now());
  const links = await page.locator('#notesBody .bref').count(); ok(links > 5, 'notes have tappable references', links);
  await page.locator('#notesBody .bref').first().scrollIntoViewIfNeeded(); const label = await page.locator('#notesBody .bref').first().innerText(); await page.locator('#notesBody .bref').first().tap(); await a.settled(); console.log('  link', label, '->', await a.text('#guideTitle'), '| back bar:', await a.text('#guideBack')); await page.tap('#guideClose');
  // drag taller
  if (W < H) {
    const bar = await box('#notesBar'), h0 = (await box('#notesPane')).h; await page.mouse.move(bar.left + 60, bar.top + 15); await page.mouse.down(); await page.mouse.move(bar.left + 60, bar.top - 120, { steps: 5 }); await page.mouse.up();
    const h1 = (await box('#notesPane')).h; ok(h1 > h0 + 90, 'dragging makes it taller', [h0, h1]); await page.reload(); await page.waitForSelector('#notesBody .pnote'); ok(Math.abs((await box('#notesPane')).h - h1) < 6, 'height is remembered', [(await box('#notesPane')).h, h1]);
  }
  await page.tap('#bottomnav [data-view="search"]'); ok(await page.locator('#notesPane').isHidden(), 'pane only with the text'); await page.tap('#bottomnav [data-view="read"]'); ok(await page.locator('#notesPane').isVisible(), 'and back');
  await a.goto('2 Thessalonians', 3); await page.waitForSelector('#notesBody .pnote'); await a.wait(150); await a.shot(`pane-long-${tag}`);
  const t = await box('#readChapterTitle'), n = await box('#notesModeBtn'); ok(n.left + n.w <= W && t.h < 62, 'long title fits beside the buttons', { title: t, btn: n });
  const tall = await page.evaluate(() => {
    const el = document.querySelector('#readChapterTitle'), was = el.textContent, bad = [];
    const s = [...document.scripts].map((x) => x.textContent).find((x) => x.includes('const BOOKS = [')), list = [...s.match(/const BOOKS = \[([\s\S]*?)\n  \];/)[1].matchAll(/name: "([^"]+)", nameEs: "([^"]+)".*?chapters: (\d+)/g)];
    for (const m of list) for (const n of [m[1], m[2]]) { const x = `${n} ${m[3]}`; el.textContent = x; el.classList.toggle('long', x.length > 12); const r = document.createRange(); r.selectNodeContents(el); const lines = new Set([...r.getClientRects()].map((q) => Math.round(q.top))).size; if (lines > 2 || el.scrollWidth > el.clientWidth + 1) bad.push(x + ':' + lines); }
    el.textContent = was; return bad;
  });
  ok(!tall.length, 'every book title fits in two lines, both languages', tall);
  await page.tap('#notesClose'); ok(await page.locator('#notesPane').isHidden(), 'close');
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
