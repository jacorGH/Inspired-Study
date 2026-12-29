"""dictionary.json: index of the Bible dictionary (English + Spanish), theme articles, and which articles discuss each verse."""
import sys; sys.path.insert(0, sys.argv[1] + '/work')
from common import *
import gzip, math
S = sys.argv[1]; OUT = f'{S}/build/data'; A = f'{S}/src/aquifer/all'
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
def b36(n):
    s = ''
    while True:
        s = B36[n % 36] + s; n //= 36
        if not n: return s
def load(repo, l):
    out = []
    for f in sorted(glob.glob(f'{A}/{repo}/{l}/*.json')):
        for a in json.load(open(f, encoding='utf-8')): a['file'] = int(os.path.basename(f)[:3]); out.append(a)
    return out
txt = lambda a: re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', a['content'])).strip()
en = sorted(load('AquiferOpenBibleDictionary', 'eng'), key=lambda a: a['index_reference']); es = {a['reference_id']: a for a in load('AquiferOpenBibleDictionary', 'spa')}
th = sorted(load('AquiferOpenStudyNotesThemes', 'eng'), key=lambda a: a['index_reference'])
idx = []; stub = 0
for a in en:
    s = es.get(a['reference_id']); short = len(txt(a)) < 90; stub += short
    idx.append([a['title'], a['file'], int(a['content_id'])] + ([s['title'], s['file'], int(s['content_id'])] if s else [0, 0, 0]) + ([1] if short else []))
themes = [[a['title'], a['file'], int(a['content_id'])] for a in th]
SKIPT = re.compile(r'^(The )?(Book|Gospel|Letter|First Letter|Second Letter|Third Letter|Song|Acts|Epistle)s? (of|to|from)\b|, Book of$|^Bible\b|^Chronology|^Prophecy$|^Old Testament|^New Testament|Quotations', re.I)
by = collections.defaultdict(lambda: collections.defaultdict(float))
for kind, arts in (('a', en), ('t', th)):
    for n, a in enumerate(arts):
        if kind == 'a' and (SKIPT.search(a['title']) or len(txt(a)) < 90): continue
        ps = a['associations'].get('passage') or []; tot = len(ps); chap = collections.Counter(p['start_ref'][:5] for p in ps); seen = set()
        for p in ps:
            s, e = p['start_ref'], p['end_ref']
            if s[:5] != e[:5] or int(s[5:]) == 0 or not 1 <= int(s[:2]) <= 66: continue
            span = int(e[5:]) - int(s[5:]) + 1
            if span > 12: continue
            w = (chap[s[:5]] ** 0.5) / (tot + 3) ** 0.55 / span ** 0.35 * (1.25 if kind == 't' else 1)
            for v in range(int(s[5:]), int(e[5:]) + 1): by[s[:5]][(int(s[:2]), v, kind + b36(n))] = max(by[s[:5]].get((int(s[:2]), v, kind + b36(n)), 0), w)
C = {}; links = 0; verses = 0
for ch in sorted(by):
    vs = collections.defaultdict(list)
    for (b, v, k), w in by[ch].items(): vs[v].append((w, k))
    out = []
    for v in sorted(vs):
        top = [k for w, k in sorted(vs[v], key=lambda x: (-x[0], x[1]))][:12]; links += len(top); verses += 1; out.append(f"{v}={','.join(top)}")
    C[f"{USFM[int(ch[:2]) - 1]}.{int(ch[2:])}"] = ';'.join(out)
json.dump({'v': 1, 'a': idx, 't': themes, 'c': C}, open(f'{OUT}/dictionary.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
raw = open(f'{OUT}/dictionary.json', 'rb').read(); print('articles', len(idx), 'stubs', stub, 'themes', len(themes), 'verses', verses, 'links', links, 'raw KB', len(raw) // 1024, 'gz KB', len(gzip.compress(raw)) // 1024)
def show(k, v):
    for x in C.get(k, '').split(';'):
        if x.split('=')[0] == str(v): print(k, v, [(idx if y[0] == 'a' else themes)[int(y[1:], 36)][0] + ('*' if y[0] == 't' else '') for y in x.split('=')[1].split(',')])
for k, v in (('MAT.3', 16), ('GEN.1', 1), ('JHN.3', 16), ('RUT.1', 16), ('PSA.23', 1), ('LUK.10', 33), ('ROM.8', 28), ('GEN.14', 18), ('JHN.4', 9), ('ISA.53', 5), ('MAT.27', 46), ('1CO.11', 24), ('DAN.9', 27), ('MRK.5', 9)): show(k, v)
