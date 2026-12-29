// Prints a random sample of "who is this?" answers beside their verses, for reading by eye.
const fs = require('fs'), S = process.argv[2], N = +(process.argv[3] || 60), SEED = +(process.argv[4] || 1), PART = process.argv[5] || 'nt';
const D = require('path').resolve(__dirname, '..') + '/', eng = fs.readFileSync(D + 'tools/who_engine.js', 'utf8') + fs.readFileSync(D + 'tools/who_data.js', 'utf8');
const { matchWhoWord, whoInToken, parseWhoVerse } = new Function(eng + 'return { matchWhoWord, whoInToken, parseWhoVerse };')();
const usfm = [...fs.readFileSync(D + 'berea.html', 'utf8').match(/const BOOKS = \[([\s\S]*?)\n  \];/)[1].matchAll(/usfm: "(\w+)"/g)].map((m) => m[1]);
const who = JSON.parse(fs.readFileSync(D + `data/who-${PART}.json`)), P = JSON.parse(fs.readFileSync(D + 'data/people.json')).e, rows = JSON.parse(fs.readFileSync((process.env.BEREA_TEST || '/tmp/berea-test') + '/tagged-kjv.json')).filter((r) => (r.book > 39) === (PART === 'nt'));
let seed = SEED * 7919 + 13; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
const name = (ref, f) => { const h = ref.split('~')[0], i = parseInt(h.slice(1), 36), pl = (/^[0123]/.test(f) ? f[1] : f[0]) === 'p'; return h[0] === 's' ? who.st[i] : h[0] === 'n' ? who.np[i].split('|').slice(0, 2).join(' @') : P[i][3] + (pl && P[i][1] === 'p' ? ' & those with' : '') + (h[0] === 'g' ? ' (general)' : ''); };
const tok = (t) => { const out = []; let last = 0, m; const re = /<S>(\d+)<\/S>/g; while ((m = re.exec(t))) { const c = t.slice(last, m.index).trim(); if (c) out.push({ text: c, strongs: ['X' + m[1]] }); else if (out.length) out[out.length - 1].strongs.push('X' + m[1]); last = re.lastIndex; } const z = t.slice(last).trim(); if (z) out.push({ text: z, strongs: [] }); return out; };
let n = 0;
while (n < N) {
  const r = rows[Math.floor(rnd() * rows.length)], line = ('\n' + (who.c[usfm[r.book - 1] + '.' + r.chapter] || '')).split('\n' + r.verse + '=')[1]; if (!line) continue;
  const T = tok(r.text).map((x) => ({ text: x.text, strongs: x.strongs.map((s) => s.replace('X', PART === 'nt' ? 'G' : 'H')) })), W = parseWhoVerse(line.split('\n')[0]), cand = T.map((x, i) => i).filter((i) => T[i].strongs.length); if (!cand.length) continue;
  const i = cand[Math.floor(rnd() * cand.length)], a = whoInToken(T, i, W, PART === 'nt'); if (!a.men.length) continue;
  n++; console.log(`${n}. ${usfm[r.book - 1]} ${r.chapter}:${r.verse}  ${T.map((x, k) => (k === i ? '[[' + x.text + ']]' : x.text)).join(' ')}\n     => ${a.men.map((m) => (m.say || '-') + ' = ' + m.refs.map((q) => name(q, m.f)).join(' + ')).join(' ; ')}`);
}
