const { start, ok, finish } = require('./lib');
(async () => {
  const a = await start({ scale: 2 }); const { page } = a;
  await a.goto('Matthew', 3); await a.strongs();
  const v16 = await a.text('#readBody .verse[data-verse="16"]'); console.log('v16 as shown:', v16);
  ok(!/ [,.;:?!]/.test(v16), 'no space before punctuation', v16);
  await a.word(16, 'he saw');
  await a.shot('word-he-saw'); const said = await a.text('#guideBody'); console.log(said); ok(/^\s*he\s*\n\s*Jesus\b/i.test(said) || /\bhe\s+Jesus\b/.test(said.replace(/\n+/g, ' ').slice(0, 400)), '"he saw" is Jesus', said.slice(0, 200));
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
