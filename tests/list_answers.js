// Every answer the app gives to "who is this?", with how often and one example. Read it after changing the data.
//   node list_answers.js answers.json
const { start, net } = require('./lib'); net.hook = 'state, BOOKS, loadData, getTaggedChapter, loadWhoVerse, quoteWords, bookByName, describe, peopleAt';
(async () => {
  const a = await start({}); const all = {};
  const books = await a.page.evaluate(() => window.app.BOOKS.map((b) => [b.name, b.chapters]));
  for (const [name, n] of books) {
    const r = await a.page.evaluate(async ([name, n]) => {
      const A = window.app, seen = {}, book = A.bookByName(name);
      for (let ch = 1; ch <= n; ch++) { const tag = await A.getTaggedChapter(name, ch); if (!tag) continue;
        for (const vs of Object.keys(tag.verses)) { const v = await A.loadWhoVerse(name, ch, +vs); if (!v || !v.tokens) continue;
          v.tokens.forEach((tok, i) => { for (const m of A.peopleAt(v, i).men) for (const ref of m.refs) { const d = A.describe(v, ref, m), k = d.name + (d.person >= 0 ? '#' : ''); const s = seen[k] = seen[k] || [0, book.usfm + ' ' + ch + ':' + vs + ' ' + tok.text, ref[0] === 'n' ? v.who.table.np[parseInt(ref.slice(1), 36)] : ref]; s[0]++; } }); } }
      return seen; }, [name, n]);
    for (const k in r) { if (all[k]) all[k][0] += r[k][0]; else all[k] = r[k]; }
  }
  require('fs').writeFileSync(process.argv[2], JSON.stringify(all)); console.log(Object.keys(all).length); await a.done();
})();
