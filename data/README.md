# Berea's study data

These nine files answer "who is this?", "what does this word mean here?" and "where else is this said?". The app reads them from this folder and keeps a copy on the phone.

**Licence:** everything in this folder is shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). You may copy it, change it and pass it on, also commercially, if you keep the credits below, say what you changed, and use the same licence. The rest of Berea is not covered by this file.

None of the people or organizations named here reviewed Berea or endorse it.

## What each file holds

| File | What it holds |
|---|---|
| `who-nt.json`, `who-ot.json` | For every pronoun and verb: the person, group or thing it points to |
| `people.json` | 4,697 people, groups and places: name and short description in English and Spanish, family, roles, map position |
| `words-nt.json`, `words-ot.json` | The meaning of each Greek and Hebrew word, verse by verse (English) |
| `words-nt-es.json`, `words-ot-es.json` | The same in Spanish |
| `dictionary.json` | Which dictionary articles and themes discuss which verse (the articles load from their own source) |
| `parallels.json` | Passages that tell the same event or quote the same words |

## Where it comes from

**MACULA Greek and Hebrew**, © 2022–2024 [Biblica, Inc.](https://www.biblica.com), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Which word points to whom, word forms, and word-for-word glosses.
- MACULA Greek Linguistic Datasets, available at https://github.com/Clear-Bible/macula-greek/
- MACULA Hebrew Linguistic Datasets, available at https://github.com/Clear-Bible/macula-hebrew/
- The glosses inside them are the Berean Interlinear Bible (public domain) and the Cherith Glosses, © 2022–2023 Cherith Analytics, CC BY 4.0.

**ACAI**, © 2025 [Mission Mutual](https://missionmutual.org), CC BY-SA 4.0. People, groups, places and deities: names, descriptions, families, and where each is mentioned. https://github.com/BibleAquifer/ACAI

**UBS Dictionary of the Greek New Testament** © United Bible Societies 2023, adapted from the Semantic Dictionary of Biblical Greek © United Bible Societies 2018–2023, and **UBS Dictionary of Biblical Hebrew** © United Bible Societies 2026, adapted from the Semantic Dictionary of Biblical Hebrew © 2000–2026 United Bible Societies. CC BY-SA 4.0. https://github.com/ubsicap/ubs-open-license

**UBS Parallel Passage Database**, © 2023 United Bible Societies, CC BY-SA 4.0. Same address.

**Aquifer Open Bible Dictionary**, **Open Study Notes: Themes** and **Profiles**, © 2026 Mission Mutual, adapted from the Tyndale Open Bible Dictionary and Tyndale Open Study Notes, © 2023 Tyndale House Publishers. CC BY-SA 4.0. Titles, first lines and verse references only. https://github.com/BibleAquifer

**Verse numbering** (Hebrew to English): Copenhagen Alliance, [versification specification](https://github.com/Copenhagen-Alliance/versification-specification), CC BY-SA 4.0.

## What Berea changed

- Joined the sources by word and by verse, moved Hebrew verse numbers to the English ones, and packed the result small.
- Where MACULA has no pointer, or ACAI names only a role ("priests", "a disciple"), followed the sentence to the nearest name. About 1,400 words were corrected by hand after reading the verse (`tools/roles.py`).
- Reworded several hundred word-for-word phrases into plain English (`tools/phrases.py`), and gave people with the same name labels that tell them apart (`tools/names.py`).
- Added 29 "Readers differ here" notes in the app itself. Those are Berea's own wording, not the sources'.

Mistakes in any of this are Berea's, not the sources'.

## How good it is

Checked against a separate word-by-word edition of the King James that Berea does not use or include:

- When Berea names someone for a tapped word, it agrees with the source data 99.8% of the time.
- In 45 New Testament and 45 Old Testament words picked at random and read by eye, all 90 names fit the verse. An earlier sample had 3 wrong out of 160, since fixed.
- The meaning shown for a word is the right one for its verse more than 99.8% of the time. Where a verse uses one word in two senses and Berea can't tell which, it shows both.

## Making the files again

`bash tools/rebuild.sh /tmp/berea-build` downloads the exact versions used here and rebuilds all nine. When a file changes, raise `DATA_VERSION` in `berea.html`, or phones keep the old copy.
