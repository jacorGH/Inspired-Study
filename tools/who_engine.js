  /* ---- pronouns the reader sees, and who/how many they can stand for ---- */
  const PRONOUNS = {
    i: ["1s", "v"], me: ["1s", "o"], my: ["1s", "h"], mine: ["1s", "h"], myself: ["1s", "o"],
    we: ["1p", "v"], us: ["1p", "o"], our: ["1p", "h"], ours: ["1p", "h"], ourselves: ["1p", "o"],
    thou: ["2s", "v"], thee: ["2s", "o"], thy: ["2s", "h"], thine: ["2s", "h"], thyself: ["2s", "o"],
    ye: ["2p", "v"], you: ["2p", "o"], your: ["2p", "h"], yours: ["2p", "h"], yourselves: ["2p", "o"], yourself: ["2s", "o"],
    he: ["3sm", "v"], him: ["3sm", "o"], his: ["3sm", "h"], himself: ["3sm", "o"],
    she: ["3sf", "v"], her: ["3sf", "h"], hers: ["3sf", "h"], herself: ["3sf", "o"],
    it: ["3sn", "v"], its: ["3sn", "h"], itself: ["3sn", "o"], thereof: ["3sn", "h"],
    they: ["3p", "v"], them: ["3p", "o"], their: ["3p", "h"], theirs: ["3p", "h"], themselves: ["3p", "o"],
  };
  // Modern and tagged texts number a few verbs differently; these pairs are the same word.
  const SAME_WORD = {
    nt: [["3708", "1492", "2400", "3700"], ["3004", "2036", "4483", "2046", "4280"], ["1510", "2076", "2258", "5600", "1488", "2070", "2075", "5607", "1511", "2071", "1526", "2252", "2468", "1498"],
      ["846", "848", "1438", "5023", "5124", "3778"], ["3450", "3427", "3165", "1473", "1691", "1698", "1700", "2504"], ["4675", "4671", "4571", "4771"], ["2257", "2254", "2248", "2249"], ["5216", "5213", "5209", "5210"],
      ["3778", "5026", "5129", "5127", "5125", "5130", "5128", "5025", "5023", "5124"], ["3739", "3748"], ["565", "2064"], ["1097", "1492"], ["1325", "3860"]],
    ot: [["3212", "1980"], ["7125", "7122", "7121"], ["3240", "5117"], ["582", "376"], ["1121", "1248"], ["3205", "3211"], ["3318", "3329"], ["7896", "7760"], ["3335", "6696"], ["2421", "2425"], ["7563", "7561"], ["1961", "1933"]],
  };
  function pronounsIn(text) {
    const out = [];
    for (const w of String(text).toLowerCase().replace(/[\u2019']s\b/g, "").match(/[a-z]+/g) || []) if (PRONOUNS[w]) out.push({ w, f: PRONOUNS[w][0], role: PRONOUNS[w][1] });
    return out;
  }
  // How well does pronoun p fit mention m? Negative means it can't be the same one.
  function pronounFit(p, m) {
    const f = m.f; // e.g. "3sm", "v3s" already split: person+number+gender
    if (!f || !/^[0123]/.test(f)) { // a participle or infinitive: number and gender at most
      if (m.k !== "v") return -1;
      if (!f || p.role !== "v") return 0;
      if (p.f[1] !== f[0]) return -0.5;
      return p.f[2] && f[1] && p.f[2] !== f[1] && p.f[2] !== "n" && f[1] !== "n" ? -0.5 : 1.5;
    }
    if (f[0] !== "0" && p.f[0] !== f[0]) return -4;
    if (f[1] && p.f[1] !== f[1]) return f[0] === "2" ? -1 : -3;
    let s = 3;
    if (p.f[2] && f[2] && f[2] !== "c") s += p.f[2] === f[2] ? 1 : (p.f[2] === "n" || f[2] === "n" || p.w === "it" || p.w === "his" || p.w === "their") ? -1 : -4;
    if (p.role === m.k || (p.role === "o" && m.k === "i") || (p.role === "v" && m.k === "i") || (p.role === "h" && p.w === "her" && m.k === "o")) s += 1;
    return s;
  }
  function wordFit(tokenPronouns, word) {
    if (!tokenPronouns.length) return word.men.some((m) => m.k === "v" || m.k === "r") ? 0 : -1.5;
    let best = -9;
    for (const m of word.men) for (const p of tokenPronouns) best = Math.max(best, pronounFit(p, m));
    return best;
  }
  const stripNum = (n) => String(n).replace(/^[HG]0*/i, "");
  function numberTie(tokenNums, wordNums, nt) { // 1 same number, 0.5 same word under another number, 0 unrelated
    let best = 0;
    for (const a of tokenNums) for (const b of wordNums) {
      if (a === b) return 1;
      if (SAME_WORD[nt ? "nt" : "ot"].some((g) => g.includes(a) && g.includes(b))) best = 0.5;
    }
    return best;
  }

  // tokens: the tagged verse as shown on screen. words: that verse's entries from the
  // "who" table, in original-language order. Returns the entry for tokens[idx], or null.
  function matchWhoWord(tokens, idx, words, nt) {
    const T = tokens.map((t) => (t.strongs || []).map(stripNum));
    if (!T[idx].length) return null;
    // Everything linked to this word by number, directly or through a shared neighbour.
    const ts = new Set([idx]), wsIdx = new Set();
    for (let grow = true; grow;) {
      grow = false;
      words.forEach((w, b) => { if (!wsIdx.has(b) && [...ts].some((a) => numberTie(T[a], w.nums, nt))) { wsIdx.add(b); grow = true; } });
      T.forEach((nums, a) => { if (!ts.has(a) && nums.length && [...wsIdx].some((b) => numberTie(nums, words[b].nums, nt))) { ts.add(a); grow = true; } });
    }
    const A = [...ts].sort((x, y) => x - y), B = [...wsIdx].sort((x, y) => x - y);
    if (!B.length) return null;
    const pr = A.map((a) => pronounsIn(tokens[a].text)), n = A.length, m = B.length;
    const pos = (i, len) => (len > 1 ? i / (len - 1) : 0.5);
    const score = (a, b) => {
      const tie = numberTie(T[A[a]], words[B[b]].nums, nt);
      if (!tie) return -99;
      let fit = wordFit(pr[a], words[B[b]]);
      if (!nt && fit < -1) fit = -1; // tagged Old Testament chunks often carry the previous word's "him"
      return fit + (tie === 1 ? 0 : -1) - 0.6 * Math.abs(pos(a, n) - pos(b, m)) * Math.max(n, m, 2);
    };
    const pairs = [], used = new Set(), pick = {};
    for (let a = 0; a < n; a++) for (let b = 0; b < m; b++) pairs.push([score(a, b), a, b]);
    pairs.sort((x, y) => y[0] - x[0] || Math.abs(x[1] - x[2]) - Math.abs(y[1] - y[2]));
    const floor = n === m ? -6.5 : -3.2;
    for (const [s, a, b] of pairs) { if (s < floor || pick[a] !== undefined || used.has(b)) continue; pick[a] = b; used.add(b); }
    const me = A.indexOf(idx);
    if (pick[me] !== undefined) return words[B[pick[me]]];
    // More English words than original ones: share an answer only if every fitting candidate agrees.
    const fits = B.filter((b, i) => score(me, i) > 0.5), same = new Set(fits.map((b) => words[b].men.map((x) => x.refs.map((r) => r.split(/[.:]/)[0]).join()).join("/")));
    return fits.length && same.size === 1 ? words[fits[0]] : null;
  }

  // Everyone the tapped English words point to: [{say, k, f, refs, gl, nums}].
  // "say" is the English pronoun, or "" when only the verb form shows the person.
  function whoInToken(tokens, idx, words, nt) {
    const at = tokens.map((_, i) => words.indexOf(matchWhoWord(tokens, i, words, nt)));
    const used = new Set(at.filter((i) => i >= 0)), main = at[idx] >= 0 ? words[at[idx]] : null;
    const left = pronounsIn(tokens[idx].text), out = [];
    const take = (word, m, least) => {
      let best = -1, top = least;
      left.forEach((p, i) => { const s = pronounFit(p, m); if (s > top || (s === top && best < 0)) { top = s; best = i; } });
      const say = best < 0 ? "" : left.splice(best, 1)[0].w;
      if (!say && (m.k === "h" || m.k === "o")) return; // "my" that English leaves out, as in "the Lord GOD"
      out.push({ say, k: m.k, f: m.f, refs: m.refs, gl: word.gl, nums: word.nums });
    };
    if (main) for (const m of main.men) take(main, m, 1);
    if (left.length) {
      // "unto him", "between me": words English folds into its neighbour. Take the unused
      // original words that sit between this word's neighbours, in order.
      let lo = -1, hi = words.length;
      at.forEach((w, i) => { if (w < 0) return; if (i < idx) lo = Math.max(lo, w); if (i > idx) hi = Math.min(hi, w); });
      const free = words.map((_, i) => i).filter((i) => !used.has(i));
      for (const p of left.slice()) {
        if (p.f[2] === "n") continue; // "it" is too loose to place this way
        // Same person and number isn't enough here: "he" is never the object ("on him"), and
        // "him" is never what the scholars gloss as "it".
        // "His" can come from "to him" or "for him", but not from "with him" or "on him".
        const wrong = (m, gl) => (p.role === "v" && m.k === "o") || (/^(he|him)$/.test(p.w) && /\bit\b/i.test(gl))
          || (m.k === "o" && /^(his|their|its|my|mine|thy|thine|your|our)$/.test(p.w) && !/\b(to|for|of|belongs?|belonging|sake|his|their|its|my|your|our)\b/i.test(gl))
          || (/in place of/i.test(gl) && !/stead|place|room/i.test(tokens[idx].text));
        const fits = free.map((i) => ({ i, m: words[i].men.find((m) => m.k !== "v" && !wrong(m, words[i].gl) && pronounFit(p, m) >= 3) })).filter((x) => x.m);
        const near = fits.filter((x) => x.i > lo && x.i < hi), pool = near.length ? near : fits;
        if (!pool.length) continue;
        const same = new Set(pool.map((x) => x.m.refs.map((r) => r.split(/[.:]/)[0]).join())).size === 1;
        if (!near.length && !same) continue;
        const hit = pool[0]; free.splice(free.indexOf(hit.i), 1); left.splice(left.indexOf(p), 1);
        out.push({ say: p.w, k: hit.m.k, f: hit.m.f, refs: hit.m.refs, gl: words[hit.i].gl, nums: words[hit.i].nums, far: !near.length });
      }
    }
    return { men: out, left: left.map((p) => p.w), word: main };
  }
