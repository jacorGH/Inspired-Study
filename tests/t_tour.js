// Walk through every page of the study sheet and photograph it.
const { start, ok, finish } = require('./lib');
(async () => {
  const lang = process.argv[2] || 'en', w = +(process.argv[3] || 440), h = +(process.argv[4] || 956), tag = `${lang}-${w}`;
  const a = await start({ scale: 2, w, h, lang }); const { page } = a, es = lang === 'es';
  await a.goto(es ? 'Mateo' : 'Matthew', 3);
  await page.locator('#readBody .verse[data-verse="16"]').tap(); await page.waitForSelector('#vsStudy');
  await a.wait(150); await a.shot(`tour-${tag}-0menu`);
  ok(!/^16/.test(await a.text('#vsText')), 'verse menu text has no number stuck to it', await a.text('#vsText'));
  await page.tap('#vsStudy'); await a.settled();
  for (const tab of ['notes', 'who', 'scholars', 'parallels', 'book']) {
    await page.tap(`#guideBody [data-tab="${tab}"]`); await a.settled(); await a.wait(100);
    await a.shot(`tour-${tag}-${tab}`);
    const txt = await a.text('#guideBody'); ok(txt.length > 200, tab + ' has content', txt.length);
    if (process.env.TEXT) console.log('=====', tab, '\n' + txt.slice(0, 2600));
  }
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
