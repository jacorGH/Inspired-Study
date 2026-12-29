"""Two checks that need no answer key.
 A  a plural word pointing only to one person, in a verse where that same person is a singular 'he' ("he said unto them" - both Jesus?)
 B  a verb and the plain object pronoun right after it pointing to the same person ("he said to him")"""
import sys, pickle, collections, re
S = sys.argv[1]; sys.path.insert(0, S + '/work'); show = int(sys.argv[2]) if len(sys.argv) > 2 else 40; only = sys.argv[3] if len(sys.argv) > 3 else ''
import importlib.util
spec = importlib.util.spec_from_file_location('bw', f'{S}/work/build_who.py'); bw = importlib.util.module_from_spec(spec); spec.loader.exec_module(bw)
b = pickle.load(open(S + '/work/who.pkl', 'rb')); per = lambda f: f[0] if f[:1] in '0123' and f[:1] else ''; num = lambda f: (f[1:2] if per(f) else f[:1])
name = lambda x: bw.lab(x[1]) if x[0] in 'eg' else x[1]
for t, cls in (('nt', bw.Greek), ('ot', bw.Hebrew)):
    T = cls(); greek = t == 'nt'; V = collections.defaultdict(list)
    for w, k, f, refs in b[t][1]: r = T.by[w]; V[r['b'], r['c'], r['v']].append((r, k, f, refs))
    A = []; B = []
    for key, ms in V.items():
        solo = {}
        for r, k, f, refs in ms:
            if len(refs) == 1 and refs[0][0] == 'e' and refs[0][1].startswith(('person:', 'deity:')) and num(f) == 's' and per(f) in ('3', '1'): solo.setdefault(refs[0][1], r)
        for r, k, f, refs in ms:
            if len(refs) == 1 and refs[0][0] == 'e' and refs[0][1] in solo and num(f) == 'p' and per(f) in ('3', '2', '0'): A.append((key, bw.clean(r.get('gloss')), f, name(refs[0])))
        for i, (r, k, f, refs) in enumerate(ms[1:], 1):
            pr, pk, pf, prefs = ms[i - 1]
            if k != 'p' or pk != 'v' or per(f) != '3' or not refs or len(refs) != 1 or len(prefs) != 1: continue
            if greek and (r['lemma'] != 'αὐτός' or r['case'] not in ('dative', 'accusative') or r['w'] - pr['w'] > 2 or r['type'] != 'personal'): continue
            if greek and (pr['mood'] in ('participle', 'infinitive')): continue
            if not greek and not (r.get('pos') == 'suffix' and r['id'][:12] != pr['id'][:12] and r['w'] - pr['w'] == 1 and any(q.get('class') == 'prep' or q.get('class') == 'om' for q in T.wordg[r['id'][:12]]) and per(pf) == '3'): continue
            if refs[0][:2] == prefs[0][:2] and refs[0][0] in 'ewg': B.append((key, bw.clean(pr.get('gloss')) + ' / ' + bw.clean(r.get('gloss')), pf + ' ' + f, name(refs[0])))
    print(t, 'A:', len(A), ' B:', len(B))
    if only in ('', 'A'):
        g = collections.Counter((k[0], k[1], n) for k, _, _, n in A); print('  A by chapter:', g.most_common(show))
    if only in ('', 'B'):
        for x in B[:: max(1, len(B) // show)]: print('  B', *x)
