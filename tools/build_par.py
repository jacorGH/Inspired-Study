import sys; sys.path.insert(0, sys.argv[1] + '/work')
from common import *
import gzip
S = sys.argv[1]; OUT = f'{S}/build/data'
d = json.load(open(f'{S}/src/vrs/ca_eng.json', encoding='utf-8'))['mappedVerses']; VM = {}
def exp(t):
    t = re.sub(r'(\d)[a-z]\b', r'\1', t); b, r = t.split(' '); c, v = r.split(':'); a, _, z = v.partition('-'); return b, int(c), list(range(int(a), int(z or a) + 1))
for e, o in d.items():
    if NUM.get(e.split(' ')[0], 99) > 39: continue
    be, ce, ve = exp(e); bo, co, vo = exp(o)
    for a, q in zip(ve, vo): VM[bo, co, q] = (ce, a)
x = open(f'{S}/src/ubs/ParallelPassages.xml', encoding='utf-8-sig').read()
G = []; odd = collections.Counter()
for p in re.findall(r'<Passage>(.*?)</Passage>', x, re.S):
    g = []
    for lang, codes, ref in re.findall(r'<Verse (HEB|GRK)="([^"]*)">([^<]+)</Verse>', p):
        m = re.fullmatch(r'(\w+) (\d+):(\d+)(?:-(?:(\d+):)?(\d+))?', ref.strip())
        if not m or m.group(1) not in NUM: odd[ref] += 1; continue
        b, c, v1, c2, v2 = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), int(m.group(5) or m.group(3))
        if c2 and int(c2) != c: v2 = v1
        if NUM[b] <= 39: (c, a), (cz, z) = VM.get((b, c, v1), (c, v1)), VM.get((b, c, v2), (c, v2)); a, z = (max(a, 1), max(z, 1)) if cz == c else (max(a, 1), max(a, 1))
        else: a, z = v1, v2
        sim = sum(1 for k in codes if k in '25') / max(1, len(codes))
        g.append((NUM[b], c, a, z, sim))
    if len(g) > 1: G.append(g)
print(len(G), 'groups; unread', odd.most_common(5))
def hits(b, c, v): return [' | '.join(f"{USFM[q[0]-1]} {q[1]}:{q[2]}" + (f"-{q[3]}" if q[3] != q[2] else '') for q in g) for g in G if any(q[0] == NUM[b] and q[1] == c and q[2] <= v <= q[3] for q in g)]
for r in (('MAT',3,16),('MAT',3,17),('PSA',22,1),('MAT',27,46),('ISA',53,7),('GEN',14,18),('MAT',14,19),('JHN',12,13),('1CO',11,24),('LUK',4,18),('MRK',1,10),('JOL',2,28)): print(r, hits(*r))
js = [ '|'.join(f"{q[0]}.{q[1]}.{q[2]}" + (f"-{q[3]}" if q[3] != q[2] else '') for q in g) for g in G]
json.dump({'v': 1, 'g': js}, open(f'{OUT}/parallels.json', 'w'), separators=(',', ':'))
raw = open(f'{OUT}/parallels.json', 'rb').read(); print('raw KB', len(raw)//1024, 'gz KB', len(gzip.compress(raw))//1024)
