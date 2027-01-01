# Berea

A study Bible for the phone. Read, mark up, look into the Greek and Hebrew, see who "he" is, read what scholars said, and study together with a group. Free, no account, no ads.

The name is from Acts 17:11. The Bereans "searched the scriptures daily, whether those things were so."

This is **version 2.3.2** (December 2026). The number is at the foot of **☰ Berea**.

## New in 2.3.2

- **The King James and Strong's save themselves** the first time you open Berea with a connection. A bar shows the progress; keep Berea open until it finishes.
- A new Home Screen icon on iPhone starts empty. To move your notes and prayers to it, save a backup in the old one and restore it in the new one.

## New in 2.3.1

- The short web address now opens this Berea. Before, it opened an old copy left in `index.html`.

## New in 2.3

- **Bigger writing boxes** for notes, prayers, answers and outline text, with your phone's spell check.
- **Check grammar** under each box.
- You can now change the words of a prayer request after adding it.

## New in 2.2

- **A new icon**, and the gold Bible at the top of **☰ Berea**.
- **Ready-made tabs:** 14 Old Testament passages beside the places the New Testament quotes them. Tap **+ tab**.
- **Notes** in Journal lists every note and highlight, with search.

## New in 2.1

- **Opens with no signal.** The page, its typefaces and the study connection now live on your phone.
- **An Update bar** shows when a newer version is waiting and you still have the old one open.
- **Studies say what's wrong:** a wrong code, or two phones that can't reach each other.
- **A backup reminder** in Journal, at most once a month.

## New in 2.0

- **Who is "he"?** Tap a word in Strong's view. Berea names the person, shows where the passage names them, and gives the meaning of the word in that verse.
- **Study this verse:** notes, people, scholars, parallel passages and the background of the book, one tap from any verse.
- **Notes under the text,** like a printed study Bible.
- **Follow a person** through a chapter: every "he", "him" and "his" that means them lights up.
- **Bible dictionary** in Search › Topics.
- **Studies come back** after a long break in the connection. Berea keeps trying for half an hour.

**Fixed:**

- The WEB was a different edition, the World Messianic Bible, and 21 books were missing. It is now the World English Bible, all 66 books. Download it again after updating. Your highlights and notes stay.
- Jumping to a verse now scrolls to it.
- The gap above the pinned chapter title is gone.
- The word index builds itself after a tagged Bible is downloaded.
- Verse numbers no longer stick to copied text or memory verses.
- An AI outline that was cut off partway now imports as far as it goes, and says so.
- Outline buttons no longer cover the text.

## Setting it up

1. Put these in the root of your GitHub repository: `index.html`, `berea.html`, `sw.js`, `manifest.webmanifest`, `.nojekyll`, `icon.png` (square, 180×180, no transparency), and the `art`, `data` and `vendor` folders. `tools`, `tests` and `PROJECT.md` are for working on Berea.
2. On GitHub, open **Settings › Pages** and choose your main branch, root folder.
3. Open `https://<your-name>.github.io/<repository>/berea.html`.
4. On iPhone, open it in Safari, tap Share, then **Add to Home Screen**.

**First thing to do in the app:** open **☰ Berea › Translations** and download the KJV or WEB. Then, further down, the Hebrew and Greek dictionaries and the tap-a-word text.

## Using it

The bottom bar has **Read, Compare, Search, Study** and **Journal**. Downloads, help and backup are under **☰ Berea**.

### Read

- Tap the reference at the top to jump to any chapter. Swipe left or right for the next or previous one.
- Tap a verse to highlight it (four colors), write a note, keep it in a tab, copy it, find cross-references, or add it to your memory verses. Highlights and notes belong to the verse, so they show in every translation.
- **🔊** reads aloud: the phone's own voice in any translation, or a person reading the King James. That recording needs a connection and starts at the beginning of its file, which can be some chapters earlier.
- **Strong's** links the words to the Greek and Hebrew. **Notes** opens study notes under the text; drag the bar to make room. The small **i** beside the title tells you what the chapter covers.

### Who is "he"?

Switch on **Strong's** and tap a word. You see who it points to and where the passage names them, what the word means in this verse, the Strong's entry, and every verse that uses it. Tap the name to read about the person. **Show Jesus through this chapter** lights up every place he is meant.

Where readers have long disagreed, Berea shows more than one view. In Matthew 3:16 most take "he saw" as Jesus; John Gill and Albert Barnes took it as John the Baptist. When Berea can't tell who a word points to, it says so.

### Study this verse

The first button in every verse's menu. The arrows at the top move from verse to verse.

| Page | What's on it |
|---|---|
| **Notes** | Study Bible notes, an overview of the passage, dictionary articles |
| **Who** | The verse with one color per person, who is speaking, who else is named |
| **Scholars** | Matthew Henry, Jamieson-Fausset-Brown, Adam Clarke, John Gill, John Calvin, and Keil & Delitzsch on the Old Testament |
| **Parallels** | The same event or words elsewhere, and a button to open them side by side |
| **Book** | Who wrote it, when and why |

Tap any reference inside a note to read it, set it beside your verse, or open its chapter.

### Compare and tabs

**Compare** shows one chapter in two translations, like facing pages. A **tab** holds passages that belong together, such as Matthew 27:46 and Psalm 22:1. Two sit side by side; more become a list. Tap a reference to read it in full, or × to take it out of the tab.

**+ tab** offers the chapter you're reading, or a ready-made set such as Born of a virgin (Isaiah 7:14 beside Matthew 1:22-23).

### Search

- **Verses:** the text of the Bibles on your phone.
- **Tabs:** your saved tabs.
- **Topics:** dictionary articles, and Nave's verse lists once downloaded.
- **Words:** every verse that uses one Greek or Hebrew word.

**‹ Back to** at the top of the page returns you to your results.

### Study together

Tap **Start a Study** and send the link. Whoever opens it is in.

- The leader's chapter moves everyone who follows. Anyone can take the lead or switch **Follow along** off.
- Sharing highlights and notes is off until you switch it on.
- Share an outline and step through it; the group moves with you.
- If the person who started it drops out, someone else's phone takes over. If you drop out, Berea keeps trying for half an hour and gets you back in.

### Journal

Prayer list and timer, reading plans, memory verses, and an outline builder. **Notes** lists everything you've written or highlighted, in Bible order, with search. **Import from AI** writes a prompt for ChatGPT or Claude and turns the reply into an outline. Verse text always comes from Berea, never from the AI.

**Writing boxes** use your phone's spell check and grow as you type. **Check grammar** needs a connection and sends the words in that box to [LanguageTool](https://languagetool.org), a free checking service, so Berea asks first. It can miss things, such as a real word in the wrong place.

### Without a connection

Open Berea once with a connection, and after that it opens without one. Everything you downloaded works too: Bibles, dictionaries, notes, people. Scholars you haven't opened before, the King James recording and group studies still need a connection. **☰ Berea › Study library** downloads the study material ahead of time (about 15 MB in three parts).

### Backup

Your tabs, highlights, notes, prayers, plans, memory verses and outlines are only on your phone. Save a backup now and then under **☰ Berea › Backup & restore**. Restoring adds to what you have. The AI key is never in the file. If there's writing on the phone with no recent backup, **Journal** reminds you.

### Spanish

**☰ Berea › Language / Idioma.** In Spanish: the menus, reading, the verse menu, the study pages, notes, dictionary, names and word meanings. Still in English: the scholars, the older help pages, the apologetics essays, much of ☰ Berea, and parts of Journal. The tap-a-word text is the King James.

## If something goes wrong

- **"The study files weren't found":** the `data` folder isn't next to `berea.html` in the repository.
- **The old version still shows:** wait ten minutes, close Berea fully and open it again. If a bar says **A newer Berea is ready**, tap **Update**.
- **It won't open with no signal:** open it once with a connection, give it a few seconds, then try again.
- **"GitHub is asking us to slow down":** wait a few minutes and tap **Continue**. It picks up where it stopped.
- **Someone can't join a study:** the Study page says why. A wrong code, or the leader not having Berea open, shows as **No study is open with that code**. If the phones can't reach each other, put them on the same Wi-Fi. Some mobile networks, offices and schools block direct connections.
- **Search finds nothing:** it only searches Bibles on your phone. Download one first.
- **The old icon still shows:** your iPhone keeps it until you remove Berea from the Home Screen and add it again. Removing it can erase your notes, so save a backup first and check the file is in Files.
- **The icon is missing:** `icon.png` must be square without transparency. Remove Berea from the Home Screen and add it again.
- **Your highlights are gone:** Safari cleared its storage. Restore a backup.

## Where everything comes from

| What | Source | Licence |
|---|---|---|
| KJV | [aruljohn/Bible-kjv](https://github.com/aruljohn/Bible-kjv) | Public domain |
| WEB | [TehShrike/world-english-bible](https://github.com/TehShrike/world-english-bible) | Public domain |
| Reina-Valera 1909 | [aruljohn/Reina-Valera](https://github.com/aruljohn/Reina-Valera) | Public domain |
| ASV, BBE, Darby, YLT | [bible-api.com](https://bible-api.com/), a chapter at a time | Public domain |
| Tap-a-word KJV and ASV | [bolls.life](https://bolls.life/) | Public domain |
| Who's who | [MACULA Greek](https://github.com/Clear-Bible/macula-greek) and [Hebrew](https://github.com/Clear-Bible/macula-hebrew), Biblica; [ACAI](https://github.com/BibleAquifer/ACAI), Mission Mutual | CC BY 4.0; CC BY-SA 4.0 |
| Word meanings, parallels | [United Bible Societies](https://github.com/ubsicap/ubs-open-license) | CC BY-SA 4.0 |
| Study notes, themes, profiles, book introductions | [Aquifer Open Study Notes](https://github.com/BibleAquifer/AquiferOpenStudyNotes), from Tyndale Open Study Notes | CC BY-SA 4.0 |
| Bible dictionary | [Aquifer Open Bible Dictionary](https://github.com/BibleAquifer/AquiferOpenBibleDictionary), from Tyndale Open Bible Dictionary | CC BY-SA 4.0 |
| Passage overviews | [Biblica Study Notes](https://github.com/BibleAquifer/BiblicaStudyNotes) | CC BY-SA 4.0 |
| Scholars | [Free Use Bible API](https://bible.helloao.org) | Public domain |
| Strong's dictionaries | [openscriptures/strongs](https://github.com/openscriptures/strongs) | Public domain |
| Cross-references | [openbible.info](https://www.openbible.info/labs/cross-references/) | CC BY |
| Nave's Topical Bible | [BradyStephenson/bible-data](https://github.com/BradyStephenson/bible-data) | CC BY 4.0 |
| King James recording | [LibriVox, Michael Armenta](https://librivox.org/bible-complete-king-james-version/) | Public domain |
| Study connections | [PeerJS](https://github.com/peers/peerjs) 1.5.5, in `vendor/` | MIT |
| Typefaces | Fraunces, Source Serif 4 and Inter, from [Fontsource](https://fontsource.org), in `vendor/fonts/` | SIL Open Font License |

The full credits are in the app under **Where the study material comes from**, and in `data/README.md`. Keep them if you pass Berea on.

**Why no NIV, NKJV or Reina-Valera 1960?** They are under copyright and can't be put in a free app. The plan in `PROJECT.md` has a modern translation that can, and what it takes to add the NIV through a licensed service.
