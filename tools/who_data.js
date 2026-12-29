  // One verse of the "who" table -> [{nums, gl, men:[{k, f, refs}]}]
  function parseWhoVerse(line) {
    const words = [];
    for (const rec of line.split(";")) {
      const [nums, kf, gl, refs] = rec.split("|");
      const men = { k: kf[0], f: kf.slice(1), refs: refs.split(",") };
      if (gl === "^" && words.length) words[words.length - 1].men.push(men);
      else words.push({ nums: nums ? nums.split(",") : [], gl, men: [men] });
    }
    return words;
  }
