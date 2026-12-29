const { start, ok, finish, net } = require('./lib');
net.hook = 'state, BOOKS, loadWhoVerse, peopleAt, whoAnswerHtml, cleanWord, meaningHtml, getTaggedVerse, getTaggedChapter, drawWhoTab, drawWordPage, drawVersePage, drawPersonPage, drawBookPage, drawArticlePage, drawPassagePage, tokensHtml, traceChapter, loadData, bookByName, guide, readersHtml, describe, readRef';
(async () => {
  const a = await start({ ls: { 'berea.seenIntro': '1' } }); const { page } = a, N = +(process.argv[2] || 60);
  for (const lang of ['en', 'es']) {
    const r = await page.evaluate(async ([lang, N]) => {
      const A = window.app; A.state.uiLang = lang; let seed = lang === 'en' ? 7 : 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
      const bad = [], out = { verses: 0, words: 0, answered: 0, unsure: 0, meanings: 0, two: 0, samples: [] }, BAD = /undefined|null|NaN|\[object|\{|\}|>\s*<\/button>|<div class="who-name"><\/div>|“”|«»|\||class="who-(?:say|name)"[^>]*>(?:\s|[,.;:?!]|and |y )/;
      for (let k = 0; k < N; k++) {
        const book = A.BOOKS[Math.floor(rnd() * 66)], ch = 1 + Math.floor(rnd() * book.chapters), tag = await A.getTaggedChapter(book.name, ch); if (!tag) { bad.push('no tagged ' + book.name + ch); continue; }
        for (const vs of Object.keys(tag.verses)) {
          const v = await A.loadWhoVerse(book.name, ch, +vs); out.verses++;
          if (!v.tokens) continue;
          for (let i = 0; i < v.tokens.length; i++) {
            if (!v.tokens[i].strongs.length) continue; out.words++;
            const p = A.peopleAt(v, i); if (p.men.length) out.answered++; if (!p.men.length && p.left.length) out.unsure++;
            for (const m of p.men) { const h = A.whoAnswerHtml(v, m, A.cleanWord(v.tokens[i].text)); const txt = h.replace(/<[^>]+>/g, '|'); if (BAD.test(h.replace(/\|/g, ''))) bad.push([book.name, ch, vs, v.tokens[i].text, h.slice(0, 200)]); if (rnd() < 0.0009) out.samples.push(`${book.usfm} ${ch}:${vs} "${v.tokens[i].text}" -> ${txt.replace(/\|[\s|]*/g, ' | ').slice(0, 190)}`); }
          }
          if (rnd() < 0.05) { const i = Math.floor(rnd() * v.tokens.length); if (v.tokens[i].strongs.length) { const h = await A.meaningHtml(book.name, ch, +vs, v.tokens, i, v.at.map((x) => v.words[x] || null)); if (h) out.meanings++; if (/mean_|undefined|NaN|\[object|\{/.test(h)) bad.push(['meaning', book.name, ch, vs, h.slice(0, 200)]); } }
        }
      }
      return { out, bad: bad.slice(0, 25), nbad: bad.length };
    }, [lang, N]);
    console.log(lang, JSON.stringify({ ...r.out, samples: undefined })); r.out.samples.slice(0, 26).forEach((s) => console.log('   ', s)); ok(!r.nbad, lang + ': nothing broken', [r.nbad, r.bad]);
  }
  await a.done(); finish();
})().catch((e) => { console.error(e); finish(); process.exit(1); });
