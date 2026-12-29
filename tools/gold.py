"""Answer key for grading only: links each KJV word group to our mentions through an independent word alignment."""
import sys; sys.path.insert(0, sys.argv[1] + '/work')
from common import *
import pickle, difflib, unicodedata, html
S = sys.argv[1]
import importlib.util
spec = importlib.util.spec_from_file_location('bw', f'{S}/work/build_who.py'); bw = importlib.util.module_from_spec(spec); spec.loader.exec_module(bw)
packed = pickle.load(open(f'{S}/work/who.pkl', 'rb')); prim = json.load(open(f'{S}/work/eidx.json')); EIDX = {i: n for n, i in enumerate(prim)}
spec2 = importlib.util.spec_from_file_location('pw', f'{S}/work/pack_who.py')
bare = bw.bare
def norm(t): return re.sub(r'[^\u0370-\u03ff\u05d0-\u05ea]', '', bare(html.unescape(t)).replace('ς', 'σ'))
VMi = {}
d = json.load(open(f'{S}/src/vrs/ca_eng.json', encoding='utf-8'))['mappedVerses']
def exp(t):
    t = re.sub(r'(\d)[a-z]\b', r'\1', t); b, r = t.split(' '); c, v = r.split(':'); a, _, z = v.partition('-'); return b, int(c), list(range(int(a), int(z or a) + 1))
for e, o in d.items():
    if NUM.get(e.split(' ')[0], 99) > 39: continue
    be, ce, ve = exp(e); bo, co, vo = exp(o)
    for a, q in zip(ve, vo): VMi.setdefault((bo, ce, a), []).append((co, q))
MID = json.load(open(f'{S}/work/mid.json', encoding='utf-8'))
out = []; stat = collections.Counter()
for name, cls in (('nt', bw.Greek), ('ot', bw.Hebrew)):
    T = cls(); greek = name == 'nt'; M = collections.defaultdict(list)
    for wid, k, f, refs in packed[name][1]: M[wid].append(MID.get(wid, []))
    for fn in sorted(glob.glob(f'{S}/src/gold/*.xml')):
        bi, c = int(os.path.basename(fn)[:2]), int(os.path.basename(fn)[3:6]); b = USFM[bi - 1]
        if (bi > 39) != greek: continue
        x = open(fn, encoding='utf-8').read()
        for vm in re.finditer(r'<verse num="(\d+)">(.*?)</verse>', x, re.S):
            v = int(vm.group(1))
            rows = T.verse[b, c, v] if greek else sum((T.verse[b, cc, vv] for cc, vv in (VMi.get((b, c, v)) or [(c, v)])), [])
            if not rows: stat['noverse'] += 1; continue
            # original words in our data, one per written word
            if greek: ours = [(norm(r['text']), [r['id']]) for r in rows]
            else:
                g = collections.OrderedDict()
                for r in rows: g.setdefault(r['id'][:12], []).append(r)
                ours = [(norm(''.join(q.get('unicode') or q['text'] for q in ws)), [q['id'] for q in ws]) for ws in g.values()]
            theirs = {}
            for om in re.finditer(r'<orig ow="(\d+)"[^>]*>(.*?)</orig>', vm.group(2), re.S): theirs[int(om.group(1))] = norm(re.sub('<[^>]+>', '', om.group(2)))
            ks = sorted(theirs); sm = difflib.SequenceMatcher(None, [theirs[k] for k in ks], [o[0] for o in ours], autojunk=False); link = {}
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
                    for q in range(i2 - i1): link[ks[i1 + q]] = ours[j1 + q][1]
            toks = []; gold = []; pend = []; lo = []; loose = []
            for pm in re.finditer(r'<phrase([^>]*)>(.*?)</phrase>', vm.group(2), re.S):
                at = dict(re.findall(r'(\w+)="([^"]*)"', pm.group(1))); words = [html.unescape(re.sub('<[^>]+>', '', w)) for w in re.findall(r'<word[^>]*>(.*?)</word>', pm.group(2), re.S)]
                if at.get('type') in ('orig-only', 'cam-only'): continue
                if at.get('type') or not at.get('strongs'):
                    pend += words
                    for om in re.finditer(r'<orig ow="(\d+)"', pm.group(2)):
                        for i in link.get(int(om.group(1)), []): lo += M.get(i, [])
                    continue
                nums = [n for n in (at.get('strongs'), at.get('strongs2')) if n and n != 'G3588']
                ids = []
                for om in re.finditer(r'<orig ow="(\d+)"', pm.group(2)): ids += link.get(int(om.group(1)), [])
                ans = []
                for i in ids: ans += M.get(i, [])
                toks.append({'text': ' '.join(pend + words), 'strongs': [re.sub(r'([HG])0*(\d+).*', r'\1\2', n) for n in nums]}); gold.append(ans if ids else None); loose.append(lo); pend = []; lo = []
            if pend: toks.append({'text': ' '.join(pend), 'strongs': []}); gold.append(None); loose.append(lo)
            if toks: out.append({'b': b, 'c': c, 'v': v, 't': toks, 'g': gold, 'l': loose}); stat[name] += 1
json.dump(out, open(f'{S}/work/gold.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(stat, 'tokens with an answer', sum(1 for o in out for g in o['g'] if g))
for o in out:
    if (o['b'], o['c'], o['v']) in (('MAT', 3, 16), ('MAT', 3, 15), ('GEN', 13, 8)): print(o['b'], o['c'], o['v'], [(t['text'], t['strongs'], g) for t, g in zip(o['t'], o['g'])])
