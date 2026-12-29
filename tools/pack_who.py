"""Packs who.pkl into compact JSON with English verse numbers."""
import sys; sys.path.insert(0, sys.argv[1] + '/work')
from common import *
import pickle
S = sys.argv[1]; OUT = f'{S}/build/data'; os.makedirs(OUT, exist_ok=True)
ents = load_entities(S)
prim = [i for i, e in ents.items() if e.get('primary_id') == i]
kind = {'person': 'p', 'deity': 'd', 'group': 'g', 'place': 'l'}
prim.sort(key=lambda i: (-len(ents[i].get('references') or []), i))
EIDX = {i: n for n, i in enumerate(prim)}
json.dump(prim, open(f'{S}/work/eidx.json', 'w'))
def b36(n):
    s = ''
    while True:
        n, r = divmod(n, 36); s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if n == 0: return s
def versemap():
    d = json.load(open(f'{S}/src/vrs/ca_eng.json', encoding='utf-8'))['mappedVerses']; m = {}
    def exp(t):
        t = re.sub(r'(\d)[a-z]\b', r'\1', t); b, r = t.split(' '); c, v = r.split(':'); a, _, z = v.partition('-'); return b, int(c), list(range(int(a), int(z or a) + 1))
    for eng, org in d.items():
        if NUM.get(eng.split(' ')[0], 99) > 39: continue
        be, ce, ve = exp(eng); bo, co, vo = exp(org)
        for a, o in zip(ve, vo): m[bo, co, o] = (ce, a)
    return m
VM = versemap()
def eng(b, c, v): return VM.get((b, c, v), (c, v))
exec(open(f'{S}/work/phrases.py', encoding='utf-8').read())
import importlib.util
spec = importlib.util.spec_from_file_location('bw', f'{S}/work/build_who.py'); bw = importlib.util.module_from_spec(spec); spec.loader.exec_module(bw)
packed = pickle.load(open(f'{S}/work/who.pkl', 'rb'))
# 'thy servant' is the speaker, except where it plainly names someone else
SELFNOT = {('2KI',4,1), ('1KI',8,24), ('1KI',8,25), ('1KI',8,26), ('2CH',6,15), ('2CH',6,16), ('2CH',6,17), ('GEN',24,14), ('EXO',5,15), ('1SA',22,15)}
for name, cls in (('nt', bw.Greek), ('ot', bw.Hebrew)):
    T = cls(); greek = name == 'nt'; M = packed[name][1]
    NPL = []; HOST = globals().setdefault("HOST", {}); np = {}; st = {}; ch = collections.OrderedDict(); prevw = None; cnt = 0
    for wid, k, f, refs in M:
        r = T.by[wid]; c, v = (r['c'], r['v']) if greek else eng(r['b'], r['c'], r['v'])
        rr = []
        for a in refs:
            if a[0] == 'e':
                q = T.by.get(a[2]) if a[2] else None; loc = ''
                if q is not None and a[1] in EIDX:
                    qc, qv = (q['c'], q['v']) if greek else eng(q['b'], q['c'], q['v'])
                    loc = f'.{v - qv}' if (q['b'], qc) == (r['b'], c) else f':{qc}:{qv}'
                if a[4]:
                    q = T.by[a[4]]; qc, qv = (q['c'], q['v']) if greek else eng(q['b'], q['c'], q['v'])
                    num = (T.kjvnum(q) if greek else T.nums(q['id'][:12])) or ['']
                    loc = '~' + b36(np.setdefault((a[3], qc, qv, num[-1] if not greek else num[0], r['b']), len(np)))
                rr.append('e' + b36(EIDX[a[1]]) + loc)
            elif a[0] == 'g': rr.append('g' + b36(EIDX[a[1]]))
            elif a[0] == 's': rr.append('s' + b36(st.setdefault(a[1], len(st))))
            else:
                q = T.by[a[2]]; qc, qv = (q['c'], q['v']) if greek else eng(q['b'], q['c'], q['v'])
                num = (T.kjvnum(q) if greek else T.nums(q['id'][:12])) or ['']; num = num[-1] if not greek else num[0]
                how = ('n', a[1], True) if a[1] in bw.CRAFTED else better(r['b'], qc, qv, a[1])
                sp = bw.SPEAKER.get(q['id'], set())
                if how[0] == 'n' and re.fullmatch(r"your (servant|maidservant|slave|maid|handmaid)", a[1]) and len(sp) == 1 and not greek and (r['b'], qc, qv) not in SELFNOT and next(iter(sp)) in EIDX and next(iter(sp)) not in bw.GENERIC and next(iter(sp)) != 'deity:Lord': how = ('e', next(iter(sp)), a[1])
                if how[0] == 'e':
                    ref = 'e' + b36(EIDX[how[1]]) + '~' + b36(np.setdefault((how[2], qc, qv, '', r['b']), len(np)))
                    if not any(x.split('~')[0].split('.')[0].split(':')[0] == ref.split('~')[0] for x in rr): rr.append(ref)
                    continue
                key = (how[1], qc, qv, '' if how[2] else num, r['b'])
                rr.append('n' + b36(np.setdefault(key, len(np))))
        invs = list(st)
        for kk in list(np)[len(NPL):]: NPL.append(kk[0])
        HOST[wid] = [('e:' + prim[int(x[1:].split('~')[0].split('.')[0].split(':')[0], 36)]) if x[0] in 'eg' else 's:' + invs[int(x[1:], 36)] if x[0] == 's' else 'w:' + NPL[int(x[1:], 36)] for x in rr]
        if greek:
            nums = T.kjvnum(r); gl = bw.clean(r['gloss']) or bw.clean(r['english']); same = False
            if k == 'p': k2 = {'nominative': 'i', 'genitive': 'h'}.get(r['case'], 'o')
            else: k2 = 'v'
            if r['type'] == 'relative': k2 = 'r'
            if r['lemma'] in bw.OWN: k2 = 'h'
        else:
            w12 = wid[:12]; same = w12 == prevw; prevw = w12; ws = T.wordg[w12]
            nums = T.nums(w12); gl = re.sub(r'^(and|or|but|then|so) ', '', re.sub(r'\s+', ' ', ' '.join(bw.clean(q.get('gloss')) for q in ws)).strip())
            if k == 'v': k2 = 'v'
            elif r.get('pos') != 'suffix': k2 = 'i'
            else: k2 = 'h' if any(q.get('class') in ('noun', 'num', 'adj') for q in ws) else 'o'
        rec = f"{'' if same else ','.join(nums)}|{k2}{f}|{'^' if same else gl}|{','.join(rr)}"
        ch.setdefault(f"{r['b']}.{c}", collections.OrderedDict()).setdefault(v, []).append(rec); cnt += 1
    for x in rr: pass
    data = {'v': 1, 'np': ['|'.join([a, f'{c}:{v}', n]) for (a, c, v, n, b) in np], 'st': list(st),
            'c': {k: '\n'.join(f"{v}={';'.join(x)}" for v, x in sorted(vs.items())) for k, vs in ch.items()}}
    json.dump(data, open(f'{OUT}/who-{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    import gzip
    raw = open(f'{OUT}/who-{name}.json', 'rb').read()
    print(name, 'mentions', cnt, 'phrases', len(np), 'strings', st, 'chapters', len(ch), 'raw KB', len(raw) // 1024, 'gz KB', len(gzip.compress(raw)) // 1024)
    print('  ', data['c']['MAT.3' if greek else 'GEN.14'].split('\n')[-1][:700])
unused = [r[6] for r in R if r[6] not in USED]
print('name rules', len(R), 'used', len(USED), 'unused', len(unused)); print('\n'.join('   unused: ' + u for u in unused))
json.dump(HOST, open(f'{S}/work/mid.json', 'w', encoding='utf-8'), ensure_ascii=False)
