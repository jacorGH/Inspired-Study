# Berea: project notes

For whoever works on Berea next, person or AI. Read this first. The guide for people who use the app is `README.md`.

## This project

- **Name and repository:** Berea, published from `jacorGH/Inspired-Study` at https://jacorgh.github.io/Inspired-Study/. The app is `berea.html`; the name comes from Acts 17:11.
- **What it is:** a study Bible for the phone that also works for groups. Free, no account, no server.
- **Size:** in daily use. Version 2.3.2, December 31, 2026.
- **Feels like:** a printed study Bible, with facing pages, notes at the foot of the page and cross-references in reach.
- **Modes:** alone, or a live group study over PeerJS where everyone connects to everyone.
- **Look:** cream pages, burgundy cover, gold lines. Fraunces for titles, Source Serif for scripture, Inter for buttons.
- **Store-bound:** no.
- **Different from the usual standards:** the app stays in one HTML file, because that is what Jacob asked for at the start. `sw.js` and `vendor/` sit beside it so it opens with no signal. The repository has a GPLv3 `LICENSE` file.

## The plan

In this order. Each step is one release.

### Step 1 (2.1): done December 29, 2026, except one item

Berea opens with no signal, shows an Update bar, says why a study won't connect, and reminds about backups. The invite button was already there (Share and Copy link on the Study page). The app stays one file.

**Still open: the fallback server for studies.** Without one, some phones on mobile data can't reach each other. Jacob has a server for his games. Its login would be readable in Berea's public file, so **ask him before adding it.** Add `?relay=1` to test it from one phone.

### 2.2: done December 31, 2026

Jacob's new icon (teal B with cross and bookmark), his gold Bible picture at the top of ☰ Berea, 14 ready-made Old Testament in the New tabs (`OT_IN_NT`), and a searchable Notes list in Journal.

### 2.3: done December 31, 2026

Bigger writing boxes with spell check (`setupWriting`), a **Check grammar** button (`checkGrammar`, LanguageTool's free public service: only on a tap, asks the first time, must keep the visible link, about 20 checks a minute, no guarantees), a big box in place of the one-line pop-ups for outline text and answers (`askText`), and prayer requests can be reworded. iOS 27 also proofreads as you type on Apple Intelligence iPhones.

### 2.3.2: done December 31, 2026

The King James, both Strong's dictionaries, the tagged King James and the word index save themselves (`autoSave`), because a newly added Home Screen icon starts with empty storage on iPhone. Jacob wants the zip named `Berea.zip`.

### Step 2 (2.4): a modern Bible that is free to use

1. **Add the Berean Standard Bible (BSB).** Modern English, close to the NIV in tone, and public domain (CC0), so it can be downloaded in full. It's on GitHub where Berea already gets its notes: `BibleAquifer/BereanStandardBible`, in USFM, with word links to the Greek and Hebrew (CC BY-SA 4.0, made by machine, so check a sample first). With those links, tapping "he saw" would work in modern English too.
2. **Look for a chapter-by-chapter reading of it.** The King James recording comes in 127 long files, so it can't start at the chapter on screen. Check the licence before using one.
3. **NIV and NKJV** can only come through a licensed service. Looked up December 28, 2026: [API.Bible](https://care.api.bible/article/378-comparing-api-bible-plans) has a free plan for non-commercial apps, 5,000 requests a month, with up to 3 copyrighted Bibles. Saved text has to be refreshed every 30 days, the copyright line has to be shown, and it counts which verses are read. Its pages don't say whether NIV and NKJV are on the free plan. **First step is Jacob's:** make a free account and look under Plan. The key would be entered in the app like the AI key, never put in the file.

### Step 3 (2.5): finish the Spanish

1. Still in English: the older help pages, the apologetics essays, much of ☰ Berea, the Listen sheet and parts of Journal.
2. People without a name ("the children of Israel", "the man born blind") are shown in English. Translate the few hundred most common in `tools/phrases.py`.
3. **Spanish and English line by line**, one under the other, for learning. Both texts are already on the phone.
4. Tapping words in the Reina-Valera needs a 1909 text with Strong's numbers that is free to reuse. SwordSearcher and Accordance have one, but neither says it may be reused. Ask first.

### Step 4 (2.6): deeper and closer to a printed study Bible

1. **Maps.** 1,051 places already have their position in `people.json`. A simple map could show the places in a chapter with no connection.
2. **"Add to outline"** on study notes, scholars and people, so a lesson can be put together while reading.
3. **Study pages in a group:** when the leader opens a note or a person, it opens for everyone who follows.
4. More "Readers differ here" notes. There are 29.

### Not planned

Accounts, ads, analytics, or anything that needs a server of our own.

## What's in the repository

| File | What it is |
|---|---|
| `berea.html` | The whole app: styles, page, code |
| `index.html` | What the short address opens. Only sends you on to `berea.html` |
| `sw.js` | The copy that opens with no signal. Its `VERSION` must match `APP_VERSION` |
| `manifest.webmanifest`, `.nojekyll` | Home Screen details; tells GitHub to publish files as they are |
| `vendor/` | PeerJS 1.5.5 and the three typefaces, with their licences |
| `icon.png` | Home Screen icon, 180×180 |
| `art/` | The picture at the top of ☰ Berea |
| `data/` | Study tables the app reads. Sources and licences in `data/README.md` |
| `tools/` | Scripts that make `data/`. Only needed to change that data |
| `tests/` | Checks to run before a release |
| `README.md` | For people using Berea. Keep it in step with the `HELP` list in the app |

### Finding things in berea.html

Search for these:

| Looking for | Search for |
|---|---|
| Version number | `APP_VERSION` |
| Text shown on screen, both languages | `const STRINGS`, `Object.assign(STRINGS.en`, `Object.assign(STRINGS.es` |
| Help pages | `HELP = [` |
| Where Bibles are downloaded from | `const TRANSLATIONS` |
| "Who is this?": matching words to people | `function whoInToken`, `function matchWhoWord` |
| "Who is this?": the wording | `function describe`, `function quoteWords` |
| "Readers differ here" notes | `const READERS` |
| Word meanings | `function sensesHere` |
| Study sheet and its pages | `PAGES`, `function openGuide`, `function fillPart` |
| Scholars | `SCHOLAR_API` |
| Study notes and dictionary | `AQUIFER` |
| Notes under the text | `#notesPane`, `function fillNotesPane` |
| Study sessions | `const mesh`, `function joinStudy`, `function waitToRejoin` |
| Database | `DB_VERSION`, `onupgradeneeded` |
| Opening with no signal, Update bar | `function keepOffline`, `sw.js` |
| Why a study won't connect | `mesh.problem`, `function noSuchStudy` |
| Backup reminder | `function renderBackupNudge` |
| Writing boxes, grammar | `function setupWriting`, `GRAMMAR_API` |

## Recipes

**Correct a wrong "who is this?"**
1. `bash tools/rebuild.sh /tmp/berea-build` once, to fetch the sources.
2. `python3 tools/peek.py /tmp/berea-build MAT.18.8-9` shows every word and who it points to. Old Testament verses use Hebrew numbering here.
3. Wrong person: add a `fix(...)` line in `tools/roles.py`. Awkward wording: add a line in `tools/phrases.py`.
4. `bash tools/rebuild.sh /tmp/berea-build again`, then copy `/tmp/berea-build/build/data/*.json` over `data/`.
5. Raise `DATA_VERSION` in `berea.html`, or phones keep the old copy.

**Add a "Readers differ here" note:** add a line to `READERS`: book, chapter, first verse, last verse, kind, English, Spanish. Name who holds which view.

**Add or rename a file the page loads:** add it to `FILES` in `sw.js`, or it won't be there with no signal.

**Add text to the screen:** add the same key to the English and the Spanish block, then use `t("key")` or `msg("key", { name })`. Never name a variable `t` where `t()` is used. Never write `\u00f1` in the HTML part, only in the script part.

**Add a translation:** a new entry in `TRANSLATIONS`. Only texts that are free to redistribute.

**Release:** raise `APP_VERSION` and `VERSION` in `sw.js` (the check fails if they differ), run `bash tests/run.sh`, look at the pictures it makes, update `README.md`, `HELP` and this file.

## Decisions, and why

- **Scholars' data instead of AI for "who is he?".** It comes from people who annotated the Greek and Hebrew by hand, works offline, and can be checked. When it has no answer Berea says so.
- **Both views where readers disagree.** Matthew 3:16 says Jesus saw the Spirit, and also that Gill and Barnes read it as John.
- **The King James for tapping words**, because it is the free text with a number on nearly every word.
- **Study files load when first opened** and then stay on the phone. All of it is about 15 MB.
- **Only free texts.** Every source is public domain, CC BY or CC BY-SA. A word-linked King James under the GPL was used to check the answers and is not included.
- **Grammar checking sends text away only when asked.** Prayers are private, so nothing is sent while typing.
- **No IP addresses are stored.** The room code is enough to get back into a study.

## Mistakes already made

- The app at the short address was `index.html`, while releases 2.1 to 2.3 went to `berea.html`, so Jacob saw no updates. Before a release, look at the real repository and open the real address.
- The "WEB" download was really the World Messianic Bible (Yeshua, Yochanan), and 21 of its books failed. Check a new source by reading a known verse from it.
- A sticky header leaves a gap if the box around it has padding at the top, or if anything above it has a `transform`.
- Safari ignores `speak()` and `prompt()` unless they run directly from the tap, not after waiting for something.
- Read from the database before opening a write transaction, or Safari closes it early.
- A tap area bigger than its button can cover its neighbours.
- "They" in Matthew 21 pointed to Jesus for 119 words, because a role was matched to the nearest name. `tools/logic.py` finds that kind of contradiction.
- The word for "whose" was dropped ("the children" for "the children of Heth"). `tests/list_answers.js` writes out every answer the app gives. Read it after any change to the wording.
- Two tests could not fail. Break something on purpose once and see that they notice.
- `page.waitForFunction` with an `async` function returns at once. Ask again in a loop instead.
- Several of Jacob's apps share one web address on GitHub Pages. Only ever delete caches that start `berea-app-`.
- Markdown files here must not contain two opening curly brackets in a row. GitHub Pages tries to run them and the site stops updating.

## Not tested

- **The real LanguageTool service.** The test machine can't reach it, so a stand-in answers in the documented format.
- **The Scholars page with the real site.** The test machine can't reach bible.helloao.org. It was tested with stand-in text in the format that site documents.
- **On a real iPhone:** the page staying shifted up after the keyboard closes, and the strip below the bottom bar. Both have a fix that only an iPhone can confirm.
- **Studies between real phones over the internet.** Dropping out, getting back in, a new host taking over and the three connection messages were tested with two simulated phones.
- **Opening with no signal and the Update bar on an iPhone.** Tested in Chromium with a real web server switched off.
- The tagged King James and the live ASV, BBE, Darby and YLT come from sites the test machine can't reach either. Nothing about them changed.
