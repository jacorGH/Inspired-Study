"""people.json (ACAI people, groups, places + dictionary links) and dictionary.json (article index);
adds 'named in this verse' and 'speaking in this verse' tables to the who files."""
import sys; sys.path.insert(0, sys.argv[1] + '/work')
from common import *
import gzip, unicodedata
S = sys.argv[1]; OUT = f'{S}/build/data'
ents = load_entities(S); prim = json.load(open(f'{S}/work/eidx.json')); EIDX = {i: n for n, i in enumerate(prim)}
import importlib.util
spec = importlib.util.spec_from_file_location('pw', f'{S}/work/pack_who.py')
src = open(f'{S}/work/pack_who.py', encoding='utf-8').read(); ns = {}
exec(src[src.index('def b36'):src.index('import importlib')], {**globals(), 'json': json, 're': re, 'NUM': NUM, 'S': S}, ns)
b36 = ns['b36']
d = json.load(open(f'{S}/src/vrs/ca_eng.json', encoding='utf-8'))['mappedVerses']; VM = {}
def exp(t):
    t = re.sub(r'(\d)[a-z]\b', r'\1', t); b, r = t.split(' '); c, v = r.split(':'); a, _, z = v.partition('-'); return b, int(c), list(range(int(a), int(z or a) + 1))
for e, o in d.items():
    if NUM.get(e.split(' ')[0], 99) > 39: continue
    be, ce, ve = exp(e); bo, co, vo = exp(o)
    for a, q in zip(ve, vo): VM[NUM[bo], co, q] = (ce, a)
def eng(b, c, v): return VM.get((b, c, v), (c, v)) if b <= 39 else (c, v)
A = f'{S}/src/aquifer/all'
def load(repo, l):
    out = []
    for f in sorted(glob.glob(f'{A}/{repo}/{l}/*.json')):
        for a in json.load(open(f, encoding='utf-8')): a['file'] = os.path.basename(f)[:3]; out.append(a)
    return out
nk = lambda t: re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(c)).replace(' the ', ' '))
txt = lambda a: re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', a['content'])).strip()
en = load('AquiferOpenBibleDictionary', 'eng'); es = {a['reference_id']: a for a in load('AquiferOpenBibleDictionary', 'spa')}
pro = {'eng': load('AquiferOpenStudyNotesProfiles', 'eng'), 'spa': {a['reference_id']: a for a in load('AquiferOpenStudyNotesProfiles', 'spa')}}
idx = []; byent = collections.defaultdict(list)
for a in sorted(en, key=lambda a: a['index_reference']):
    s = es.get(a['reference_id']); n = len(idx)
    idx.append([a['title'], int(a['file']), int(a['content_id']), s['title'] if s else 0, int(s['file']) if s else 0, int(s['content_id']) if s else 0])
    for x in a['associations'].get('acai') or []: byent[x['id']].append((x['confidence'], n, len(txt(a)), a['title']))
bytitle = collections.defaultdict(list)
for n, r in enumerate(idx): bytitle[nk(re.sub(r' \((person|place)\)$', '', r[0], flags=re.I))].append(n)
prof = {}
for a in pro['eng']:
    s = pro['spa'].get(a['reference_id']); prof[nk(a['title'])] = [int(a['file']), int(a['content_id']), int(s['file']) if s else 0, int(s['content_id']) if s else 0]
OVER = {'deity:Lord': ('God (the LORD)', 'Dios (Jehová)', 'The God of Israel. In the King James, “LORD” in capitals stands for his personal name, YHWH.', 'El Dios de Israel. En la Reina-Valera, «Jehová» traduce su nombre propio, YHWH.'),
        'person:Israel': ('Jacob (Israel)', 'Jacob (Israel)', None, None),
        'person:Joseph.4': (None, None, 'The husband of Mary and the adoptive father of Jesus, from the family of David (Matthew 1:16-25).', 'El esposo de María y padre adoptivo de Jesús, de la familia de David (Mateo 1:16-25).')}
# A bare "Father: Joseph" beside Jesus would say what the text denies (Matthew 1:18-25). The descriptions tell it in words.
NOTKIN = {('person:Jesus.2', 'father', 'person:Joseph.4'), ('person:Joseph.4', 'offspring', 'person:Jesus.2')}
rows = []; art = 0; pr = 0; named = collections.defaultdict(lambda: collections.defaultdict(list)); nrefs = 0
for i in prim:
    e = ents[i]; L = e['localizations']; le, ls = L['eng'], L.get('spa') or {}
    labs = [le['preferred_label']] + (le.get('alternate_labels') or [])
    keys = {nk(re.sub(r'[()]', '', x)) for x in labs[:3]}; base = nk(re.sub(r' \(.*', '', labs[0]))
    best = None
    for conf, n, ln, title in byent.get(i, []):
        tk = nk(re.sub(r' \((person|place)\)$', '', title, flags=re.I)); sc = conf + (1.2 if tk in keys else 0.5 if tk == base else 0) + (0.3 if ln > 500 else 0) - (0.6 if ln < 120 else 0)
        if best is None or sc > best[0]: best = (sc, n)
    if best is None or best[0] < 1.2:
        for k in keys:
            if k in bytitle: best = (1.5, bytitle[k][0]); break
    n = best[1] if best and best[0] >= 0.75 else -1; art += n >= 0
    if i == 'deity:Lord': n = next(k for k, r in enumerate(idx) if r[0] == 'God, Being and Attributes of')
    if i == 'person:Jesus.2': n = next(k for k, r in enumerate(idx) if r[0] == 'Jesus Christ')
    p = next((prof[k] for k in [nk(re.sub(r'[()]', '', x)) for x in labs] if k in prof), None) if e['type'] in ('person', 'deity', 'group') else None
    if p and e['type'] == 'person' and base not in [nk(x) for x in ([labs[0]] + labs)] and nk(re.sub(r'[()]', '', labs[0])) not in prof: p = None
    pr += bool(p)
    ds = lambda q: (q.get('descriptions') or [{}])[0].get('description', '')
    o = OVER.get(i, (None,) * 4)
    ref = collections.OrderedDict()
    for r in sorted(set(e.get('references') or [])):
        b, c, v = int(r[:2]), int(r[2:5]), int(r[5:8])
        if b > 66: continue
        c, v = eng(b, c, v)
        if v == 0: continue
        ref.setdefault(b, collections.OrderedDict()).setdefault(c, [])
        if v not in ref[b][c]: ref[b][c].append(v); nrefs += 1; named[f'{USFM[b-1]}.{c}'][v].append(EIDX[i])
    rs = ';'.join(f"{b} " + ' '.join(f"{c}:{','.join(map(str, sorted(vs)))}" for c, vs in sorted(cs.items())) for b, cs in ref.items())
    rel = lambda k: [EIDX[ents[x]['primary_id']] for x in ([e.get(k)] if isinstance(e.get(k), str) else e.get(k) or []) if x in ents and ents[x]['primary_id'] in EIDX and ents[x]['primary_id'] != i and (i, k, ents[x]['primary_id']) not in NOTKIN]
    geo = e.get('geocoordinates') or {}; g = next((geo[k] for k in ('biblica-maps', 'vizbible', 'obi', 'recogito') if geo.get(k)), None)
    rows.append([i.split(':')[1], {'person': 'p', 'deity': 'd', 'group': 'g', 'place': 'l'}[e['type']], {'male': 'm', 'female': 'f'}.get(e.get('gender'), ''), o[0] or labs[0], o[1] or ls.get('preferred_label', ''), o[2] or ds(le), o[3] or ds(ls), rs,
                 [rel('father'), rel('mother'), rel('partners'), rel('offspring'), rel('siblings')] if e['type'] == 'person' else 0, e.get('roles') or 0, n, p or 0, [round(float(g['lat']), 4), round(float(g['lon']), 4)] if g else 0])
exec(open(f'{S}/work/names.py', encoding='utf-8').read())
ABB = ('Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth 1_Samuel 2_Samuel 1_Kings 2_Kings 1_Chronicles 2_Chronicles Ezra Nehemiah Esther Job Psalm Proverbs Ecclesiastes Song Isaiah Jeremiah Lamentations Ezekiel Daniel Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai Zechariah Malachi Matthew Mark Luke John Acts Romans 1_Corinthians 2_Corinthians Galatians Ephesians Philippians Colossians 1_Thessalonians 2_Thessalonians 1_Timothy 2_Timothy Titus Philemon Hebrews James 1_Peter 2_Peter 1_John 2_John 3_John Jude Revelation'.replace('_', '\u00a0').split(' '),
       'Génesis Éxodo Levítico Números Deuteronomio Josué Jueces Rut 1_Samuel 2_Samuel 1_Reyes 2_Reyes 1_Crónicas 2_Crónicas Esdras Nehemías Ester Job Salmo Proverbios Eclesiastés Cantares Isaías Jeremías Lamentaciones Ezequiel Daniel Oseas Joel Amós Abdías Jonás Miqueas Nahúm Habacuc Sofonías Hageo Zacarías Malaquías Mateo Marcos Lucas Juan Hechos Romanos 1_Corintios 2_Corintios Gálatas Efesios Filipenses Colosenses 1_Tesalonicenses 2_Tesalonicenses 1_Timoteo 2_Timoteo Tito Filemón Hebreos Santiago 1_Pedro 2_Pedro 1_Juan 2_Juan 3_Juan Judas Apocalipsis'.replace('_', '\u00a0').split(' '))
finish(rows, prim, ABB)
json.dump({'v': 1, 'e': rows}, open(f'{OUT}/people.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump({'v': 1, 'a': idx}, open(f'{OUT}/dictionary.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# speakers per verse
import runpy
import importlib.util as iu
sp2 = iu.spec_from_file_location('bw', f'{S}/work/build_who.py'); bw = iu.module_from_spec(sp2); sp2.loader.exec_module(bw)
GEN = bw.GENERIC
inst = collections.defaultdict(lambda: collections.defaultdict(list))
for cls in (bw.Greek, bw.Hebrew):
    T = cls(); greek = cls is bw.Greek
    for r in T.rows:
        es = [e for e in sorted(bw.X.get(r['id'], ())) if e in EIDX]
        if not es: continue
        if not greek and 'deity:Lord' in es and re.search(r'\bgods?\b', bw.clean(r.get('gloss')) + ' ' + bw.clean(r.get('english'))): es.remove('deity:Lord')
        es = [e for e in bw.pick(es, r, r) if e in EIDX]
        num = (T.kjvnum(r) if greek else [x.lstrip('0') for x in re.findall(r'^\d+', r.get('strongnumberx') or '')]) or ['']
        c, v = (r['c'], r['v']) if greek else eng(NUM[r['b']], r['c'], r['v'])
        for e in es: inst[f"{r['b']}.{c}"][v].append((num[0], EIDX[e]))
sp = collections.defaultdict(lambda: collections.defaultdict(dict))
for i in prim:
    for lst in (ents[i].get('speeches') or {}).values():
        for s in lst:
            if s.get('quote_type') not in ('Normal', 'Dialogue', 'Implicit', None): continue
            for w in s['words']:
                b, c, v = int(w[1:3]), int(w[3:6]), int(w[6:9]); pos = int(w[9:12]); c, v = eng(b, c, v)
                if v == 0: continue
                q = sp[f'{USFM[b-1]}.{c}'][v]; q[i] = min(q.get(i, 999), pos)
for t in ('nt', 'ot'):
    p = f'{OUT}/who-{t}.json'; D = json.load(open(p, encoding='utf-8')); nt = t == 'nt'; D['n'] = {}; D['s'] = {}
    for k in sorted(named):
        if (NUM[k.split('.')[0]] > 39) != nt: continue
        o = []
        for v in sorted(set(named[k]) | set(inst[k])):
            seq = inst[k].get(v, []); many = {n for n, e in seq if len({e2 for n2, e2 in seq if n2 == n}) > 1}; out = []
            for n, e in seq:
                if (n, e) in out and n not in many: continue
                out.append((n, e))
            have = {e for n, e in out}
            toks = [b36(e) + (':' + n if n else '') for n, e in out] + [b36(e) for e in sorted(named[k].get(v, [])) if e not in have and prim[e] not in GEN]
            if toks: o.append(f"{v}={','.join(toks)}")
        D['n'][k] = ';'.join(o)
    for k in sorted(sp):
        if (NUM[k.split('.')[0]] > 39) != nt: continue
        o = []
        for v, q in sorted(sp[k].items()):
            if k == 'ACT.4' and v == 7: q = {('person:Annas' if i == 'person:Ananias.3' else i): x for i, x in q.items()}
            real = [i for i in sorted(q, key=q.get) if i not in GEN]; use = real or sorted(q, key=q.get)
            o.append(f"{v}={','.join(b36(EIDX[i]) for i in use)}")
        D['s'][k] = ';'.join(o)
    json.dump(D, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('entities', len(rows), 'with article', art, 'with profile', pr, 'refs', nrefs)
for f in ('people', 'dictionary', 'who-nt', 'who-ot'):
    raw = open(f'{OUT}/{f}.json', 'rb').read(); print(f, 'raw KB', len(raw) // 1024, 'gz KB', len(gzip.compress(raw)) // 1024)
def show(i): r = rows[EIDX[i]]; print(r[3], '|', r[4], '|', r[5][:90], '|', r[7][:90], '|', r[8] and [[rows[x][3] for x in g] for g in r[8]], r[9], idx[r[10]][0] if r[10] >= 0 else None, r[11], r[12])
for i in ('person:John', 'person:John.2', 'person:Jesus.2', 'person:Melchizedek', 'person:Judas', 'person:James', 'place:Bethlehem', 'group:Pharisee', 'person:David', 'person:Israel', 'person:Mary', 'person:Herod'): 
    if i in EIDX: show(i)
D = json.load(open(f'{OUT}/who-nt.json')); print(D['n']['MAT.3'][:300]); print(D['n']['MAT.27'][-900:])
print([(r[3], r[4]) for i, r in zip(prim, rows) if r[3].split(' (')[0] in ('Pharaoh','Judas','James','Mary','Simon','Zechariah','Er','Hanoch','Elam','Egypt','Israel','The people of Israel')])
import collections as co; print('labels still shared', [(k, n) for k, n in co.Counter(r[3] for r in rows).items() if n > 1][:20], [(k, n) for k, n in co.Counter(r[4] for r in rows).items() if n > 1][:20])
