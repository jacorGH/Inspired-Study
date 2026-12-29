# Validation only: word-linked KJV used to grade the matcher. Nothing from it is shipped.
import sys, os, urllib.request, concurrent.futures as cf, time
S = sys.argv[1]; out = f'{S}/src/gold'; os.makedirs(out, exist_ok=True)
names = 'Genesis:50 Exodus:40 Leviticus:27 Numbers:36 Deuteronomy:34 Joshua:24 Judges:21 Ruth:4 1Samuel:31 2Samuel:24 1Kings:22 2Kings:25 1Chronicles:29 2Chronicles:36 Ezra:10 Nehemiah:13 Esther:10 Job:42 Psalms:150 Proverbs:31 Ecclesiastes:12 SongofSolomon:8 Isaiah:66 Jeremiah:52 Lamentations:5 Ezekiel:48 Daniel:12 Hosea:14 Joel:3 Amos:9 Obadiah:1 Jonah:4 Micah:7 Nahum:3 Habakkuk:3 Zephaniah:3 Haggai:2 Zechariah:14 Malachi:4 Matthew:28 Mark:16 Luke:24 John:21 Acts:28 Romans:16 1Corinthians:16 2Corinthians:13 Galatians:6 Ephesians:6 Philippians:4 Colossians:4 1Thessalonians:5 2Thessalonians:3 1Timothy:6 2Timothy:4 Titus:3 Philemon:1 Hebrews:13 James:5 1Peter:5 2Peter:3 1John:5 2John:1 3John:1 Jude:1 Revelation:22'.split()
jobs = []
for i, n in enumerate(names):
    nm, k = n.split(':')
    for c in range(1, int(k) + 1):
        if i >= 39 or c % 3 == 1: jobs.append((i + 1, nm, c))
def get(j):
    i, nm, c = j; p = f'{out}/{i:02d}-{c:03d}.xml'
    if os.path.exists(p) and os.path.getsize(p) > 200: return 'have'
    u = f'https://raw.githubusercontent.com/DannyCarlton/xmlBible.org/master/KJVs/{i:02d}-{nm}/chapter-{c:03d}.xml'
    for k in range(3):
        try: open(p, 'wb').write(urllib.request.urlopen(u, timeout=60).read()); return 'ok'
        except Exception as e: err = str(e); time.sleep(1 + k)
    return f'{i} {nm} {c} {err}'
with cf.ThreadPoolExecutor(6) as ex: r = list(ex.map(get, jobs))
bad = [x for x in r if x not in ('ok', 'have')]
print(len(jobs), 'chapters; problems', bad[:8])
