const fs = require("fs"); const S = process.argv[2];
eval(fs.readFileSync(S + "/build/who_engine.js", "utf8") + fs.readFileSync(S + "/build/who_data.js", "utf8") + ";globalThis.matchWhoWord=matchWhoWord;globalThis.parseWhoVerse=parseWhoVerse;");
const D = { nt: JSON.parse(fs.readFileSync(S + "/build/data/who-nt.json")), ot: JSON.parse(fs.readFileSync(S + "/build/data/who-ot.json")) };
const prim = JSON.parse(fs.readFileSync(S + "/work/eidx.json"));
const gold = JSON.parse(fs.readFileSync(S + "/work/gold.json"));
const NT = new Set("MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split(" "));
const name = (d, r) => r[0] === "e" || r[0] === "g" ? "e:" + prim[parseInt(r.slice(1).split(/[.:]/)[0], 36)] : r[0] === "s" ? "s:" + d.st[parseInt(r.slice(1), 36)] : "w:" + d.np[parseInt(r.slice(1), 36)].split("|")[0];
const st = {}; const bad = [], missNum = {};
for (const o of gold) {
  const t = NT.has(o.b) ? "nt" : "ot", d = D[t], s = st[t] = st[t] || { answers: 0, right: 0, wrong: 0, silent: 0, noneButSaid: 0, noneSilent: 0 };
  const line = (d.c[o.b + "." + o.c] || "").split("\n").find((l) => l.startsWith(o.v + "="));
  const words = line ? parseWhoVerse(line.slice(String(o.v).length + 1)) : [];
  o.t.forEach((tok, i) => {
    const g = o.g[i]; if (g === null || !tok.strongs.length) return;
    const w = matchWhoWord(o.t, i, words, t === "nt");
    const got = w ? [...new Set(w.men.flatMap((m) => m.refs.map((r) => name(d, r))))].sort().join(",") : "";
    const want = [...new Set(g.flat().map((x) => x.replace(/^g:/, "e:")))].sort().join(",");
    if (want) { s.answers++; if (!got) { s.silent++; const k = tok.strongs.join("+"); missNum[k] = (missNum[k] || 0) + 1; } else if (got === want || g.flat().every((x) => got.includes(x.replace(/^g:/, "e:")))) s.right++; else { s.wrong++; bad.push([o.b + " " + o.c + ":" + o.v, tok.text, tok.strongs.join("+"), "got " + got, "want " + want]); } }
    else if (got) s.noneButSaid++; else s.noneSilent++;
  });
}
for (const k in st) { const s = st[k]; console.log(k, s, "correct when it answers:", (100 * s.right / (s.right + s.wrong)).toFixed(2) + "%", "answered:", (100 * (s.right + s.wrong) / s.answers).toFixed(1) + "%", "extra on words with no pointer:", (100 * s.noneButSaid / (s.noneButSaid + s.noneSilent)).toFixed(2) + "%"); }
console.log("silent numbers", Object.entries(missNum).sort((a, b) => b[1] - a[1]).slice(0, 40).map((x) => x.join(":")).join(" "));
const show = parseInt(process.argv[3] || "14", 10); for (let i = 0; i < show; i++) console.log(bad[Math.floor(i * bad.length / show)]);
