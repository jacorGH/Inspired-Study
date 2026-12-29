"""Builds the 'who is this?' tables from MACULA (CC BY 4.0) + ACAI (CC BY-SA 4.0).
Intermediate result: work/who.pkl  ->  list of mention dicts + phrase table."""
import sys; sys.path.insert(0, sys.argv[1] + '/work')
from common import *
import pickle
S = sys.argv[1]
ents = load_entities(S); X, PS = word_links(ents)
lab = lambda i: ents[i]['localizations']['eng']['preferred_label']
GENERIC = {i for i, e in ents.items() if 'Generic' in i or i in ('deity:Angel','person:Messenger','deity:Voice','person:BlindMan','person:Widow','person:Leper','person:Lookout','person:Horseman','person:Centurion','person:Scribe','person:Fool','person:Informant','person:Relative','person:Herdsman','person:ShipCaptain','person:Sluggard','person:Drunkard','group:Lepers','person:FortuneTeller','group:Singers','group:Watchmen','group:TaxCollectors','person:HealedInvalid')}
GENERIC |= {i for i, e in ents.items() if i in ('group:ReligiousOfficials','person:ReligiousOfficial','group:MilitaryMembers','person:MilitaryMember','group:Messengers','group:Angels','group:Demons','person:GenericOfficial','group:GenericOfficials')}
GX = {w: set(es) for w, es in X.items()}
for w in list(X):
    X[w] = {e for e in X[w] if e not in GENERIC}
    if not X[w]: del X[w]
SPEAKER = collections.defaultdict(set)
for i, e in ents.items():
    if e.get('primary_id') != i or i in GENERIC: continue
    for lst in (e.get('speeches') or {}).values():
        for sp in lst:
            if sp.get('quote_type') in ('Normal', 'Dialogue', 'Implicit', None):
                for w in sp['words']: SPEAKER[w].add(i)
import unicodedata
nf = lambda t: unicodedata.normalize('NFC', t or '')
EPIST = set('ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD'.split())
WRITER = {'1JN':'person:John.2','2JN':'person:John.2','3JN':'person:John.2'}

J = 'person:Jesus.2'
# Titles whose bearer the surrounding verses state outright (checked by hand).
MANUAL = [(('MAT',3,11),'ἔρχομαι',J), (('MRK',1,7),'ἰσχυρός',J), (('LUK',3,16),'ἰσχυρός',J), (('JHN',1,15),'ἔρχομαι',J), (('JHN',1,27),'ἔρχομαι',J), (('JHN',1,30),'ἀνήρ',J),
  (('JHN',1,1),'λόγος',J), (('JHN',1,14),'λόγος',J), (('JHN',1,29),'ἀμνός',J), (('JHN',1,36),'ἀμνός',J), (('ACT',3,15),'ἀρχηγός',J), (('ACT',5,31),'ἀρχηγός',J), (('HEB',8,1),'ἀρχιερεύς',J), (('HEB',4,15),'ἀρχιερεύς',J),
  (('1JN',2,1),'παράκλητος',J), (('REV',5,6),'ἀρνίον',J), (('REV',5,8),'ἀρνίον',J), (('REV',5,12),'ἀρνίον',J), (('REV',5,13),'ἀρνίον',J), (('REV',7,17),'ἀρνίον',J), (('REV',14,1),'ἀρνίον',J), (('REV',17,14),'ἀρνίον',J), (('REV',19,7),'ἀρνίον',J), (('REV',21,14),'ἀρνίον',J), (('REV',21,23),'ἀρνίον',J), (('REV',21,27),'ἀρνίον',J)]
def bare(t): return ''.join(c for c in unicodedata.normalize('NFD', (t or '').lower()) if not unicodedata.combining(c))
def pick(es, r, src):
    """Several entities on one word: choose the sense that fits a person/subject."""
    es = [e for e in es]
    if len(es) > 1:
        g = [e for e in es if e.startswith('group:')]; p = [e for e in es if e.startswith('person:')]; l = [e for e in es if e.startswith('place:')]
        if g and (p or l) and len(g) == 1 and len(p) <= 1: es = g
    out = []
    for e in es:
        if e == 'person:Israel' and src is not None and src['b'] != 'GEN' and re.search('ישראל|ισραηλ', bare(src.get('stronglemma') or src.get('lemma'))): e = 'group:Israel'
        if e not in out: out.append(e)
    return out

# ---------- Greek ----------
def clean(g):
    g = re.sub(r'\([^)]*\)', ' ', g or '')
    g = re.sub(r'[\[\]{}<>~]', '', g or '').replace('.', ' ').replace('_', ' ').strip()
    return re.sub(r'\s+', ' ', g)
PM = {'us':'our','me':'my','you':'your','him':'his','her':'her','them':'their','it':'its'}
def polish(t):
    t = re.sub(r'\s+', ' ', t or '').strip(' ,;:.?!·*')
    t = re.sub(r'^those (?:O you|are those|those|the) who', 'those who', t); t = re.sub(r'^the one (?:the )?one who', 'the one who', t)
    t = re.sub(r'^(\w+) (a|an|the) (\w+)$', lambda m: f'{m.group(2)} {m.group(1)} {m.group(3)}' if m.group(1).lower() in ('great','blessed','large','whole','good','evil','young','old','holy','new','rich','poor','strong') else m.group(0), t)
    t = re.sub(r' (of|out of|in|the|a)$', '', t)
    t = re.sub(r'\b(\w+)( \1\b)+', r'\1', t)
    t = re.sub(r'\b(?:the )?(\w+) of (us|me|you|him|her|them|it)\b', lambda m: PM[m.group(2)] + ' ' + m.group(1), t)
    t = re.sub(r"(’s|'s)$", '', t); t = re.sub(r"s[’']$", 's', t)
    t = re.sub(r'\bof LORD\b', 'of the LORD', t); t = re.sub(r'\bof the God\b', 'of God', t)
    t = re.sub(r'^(as|when|to|in|with|by|for|from|of|and|but|or|that|unto|upon|on) (?=[A-Za-z])', '', t, flags=re.I)
    t = re.sub(r'\b(the|a|an) (the|a|an)\b', r'\2', t)
    return t.strip()
POSS = {'of him':'his','of them':'their','of her':'her','of me':'my','of us':'our','of you':'your','his':'his','their':'their','her':'her','my':'my','our':'our','your':'your','of it':'its','its':'its','of himself':'his own'}

class Base:
    def __init__(self, rows):
        self.rows = rows; self.by = {r['id']: r for r in rows}
        for r in rows:
            es = X.get(r['id'])
            if not es: continue
            if bare(r.get('lemma')) in ('ναζαρηνος', 'ναζωραιος') and r.get('number') == 'singular': X[r['id']] = {J}; continue
            if r.get('type') == 'common' and any(e.startswith('place:') for e in es):
                X[r['id']] = {e for e in es if not e.startswith('place:')}
                if not X[r['id']]: del X[r['id']]
        self.R = Resolver(rows, X, PS); self.R.generic = GENERIC; self.alias = {}
        self.verse = collections.defaultdict(list)
        for r in rows: self.verse[r['b'], r['c'], r['v']].append(r)
    def refs(self, r):
        """[('e', entity, srcRow|None) | ('w', row)] for a mention"""
        out = []; gen = []
        for a in self.R.mention(r):
            hop = 0; said = None
            while a[0] == 'w' and a[1] in self.alias and hop < 4:
                if len(self.alias[a[1]]) > 3: said = a[1]
                a = self.alias[a[1]]; hop += 1
            if a[0] == 'e' and said:
                if ('E', a[1], None, said) not in out: out.append(('E', a[1], None, said))
                continue
            if a[0] == 'e':
                src = self.by.get(a[2]) if a[2] else None
                # one person named by nation ("the Philistine", "a Samaritan"), not the whole nation
                one = src is not None and a[1].startswith(('group:', 'place:')) and src.get('number') == 'singular' and (src.get('type') == 'gentilic' or (src.get('morph') and re.search(r'-[NGDAV]S[MF]', src['morph']) and a[1].startswith('group:')))
                if one and (r.get('number') or 'singular') == 'singular': out.append(('w', src)); continue
                if a[1] in GENERIC:
                    (gen if src is None else out).append(('w', src) if src is not None else ('g', a[1])); continue
                out.append(('E', a[1], src))
            else: out.append(('w', self.by[a[1]]))
        # collapse entity alternatives that came from the same source word
        res = []; seen = set(); bysrc = collections.OrderedDict()
        for a in out:
            if a[0] == 'E' and len(a) > 3: bysrc.setdefault('t' + a[3], []).append(a)
            elif a[0] == 'E': bysrc.setdefault(a[2]['id'] if a[2] else 'none', []).append(a)
            else: bysrc.setdefault('w' + a[1]['id'], []).append(a)
        for k, lst in bysrc.items():
            if lst[0][0] == 'E' and len(lst[0]) > 3:
                if ('e', lst[0][1]) not in seen: seen.add(('e', lst[0][1])); res.append(('e', lst[0][1], None, self.by[lst[0][3]]))
            elif lst[0][0] == 'E':
                for e in pick([a[1] for a in lst], r, lst[0][2]):
                    if ('e', e) not in seen: seen.add(('e', e)); res.append(('e', e, lst[0][2]))
            else:
                q = lst[0][1]
                if ('w', q['id']) not in seen: seen.add(('w', q['id'])); res.append(('w', q))
        if not res:
            for a in gen:
                if a not in res: res.append(a)
        return res

class Greek(Base):
    def __init__(self):
        super().__init__(load_greek(S)); self.make_alias()
    def make_alias(self):
        for r in self.rows:
            # titles: "Son [of God]" 12.15 and "Son of Man" 9.3
            if r['lemma'] == 'υἱός' and r['number'] == 'singular' and re.search(r'\b(12\.15|9\.3)\b', r['ln'] or ''):
                self.alias[r['id']] = ('e', 'person:Jesus.2', None, 'title')
        for ref, lem, ent in MANUAL:
            hit = [r for r in self.verse[ref] if r['lemma'] == lem]
            assert hit, (ref, lem)
            for r in hit: self.alias[r['id']] = ('e', ent, None, 'title')
        for key, vs in self.verse.items():
            for i, r in enumerate(vs):
                if r['class'] != 'noun' or r['type'] != 'common' or r['number'] != 'singular' or r['gender'] not in ('masculine', 'feminine') or r['id'] in self.alias or r['id'] in X: continue
                for q in vs[i+1:i+5]:
                    if q['type'] == 'proper' and q['id'] in X and q['number'] != 'plural':
                        es = [e for e in X[q['id']] if e.startswith('person:')]
                        if len(es) == 1 and (q['case'] or r['case']) == r['case'] and r['case'] != 'genitive': self.alias[r['id']] = ('e', es[0], q['id'])
                        break
                    if q['class'] in ('verb', 'conj', 'prep', 'noun', 'ptcl') and q['type'] != 'proper': break
                    if re.search(r'[.;·]', vs[vs.index(q)-1]['after'] or ''): break
        for key, vs in self.verse.items():
            for i, r in enumerate(vs):
                if r['lemma'] != 'ὄνομα': continue
                isp = lambda q: q['type'] == 'proper' and q['id'] in X and any(e.startswith('person:') for e in X[q['id']])
                name = (vs[i-1] if i and isp(vs[i-1]) and vs[i-1]['case'] != 'genitive' else next((q for q in vs[i+1:i+(3 if r['case'] == 'dative' else 5)] if isp(q) and q['case'] != 'genitive'), None))
                if r['case'] == 'dative' and (i and vs[i-1]['class'] in ('prep', 'det')) and not (i and isp(vs[i-1])): name = None
                if not name: continue
                ent = next(e for e in sorted(X[name['id']]) if e.startswith('person:'))
                tgt = None
                if r['case'] == 'dative':      # "a man by name Ananias"
                    nc = name['case'] or 'nominative'
                    if r['b'] == 'ACT' and r['c'] == 9 and r['v'] == 11: continue
                    cand = [q for q in reversed(vs[max(0, i-8):i]) if q['class'] in ('noun', 'pron', 'adj') and q['type'] not in ('proper', 'personal', 'possessive') and q['lemma'] != 'ὄνομα' and q['number'] == 'singular']
                    prep = lambda q: any(z['class'] == 'prep' for z in vs[max(0, vs.index(q)-2):vs.index(q)])
                    tgt = next((q for q in cand if q['case'] == nc and q['class'] == 'noun' and not prep(q)), None) or next((q for q in cand if q['case'] == nc and not prep(q)), None) or next((q for q in cand if q['type'] == 'indefinite' and not prep(q)), None)
                    if tgt is not None and tgt['class'] == 'pron' and tgt['type'] != 'indefinite': tgt = None
                else:                           # "his name was ..."
                    pr = next((q for q in vs[max(0, i-2):i+4] if q['class'] == 'pron' and q['ptr']), None)
                    if pr: tgt = self.by.get(pr['ptr'][0])
                if tgt is not None and tgt['class'] in ('noun', 'pron', 'adj') and tgt['type'] != 'proper' and tgt['number'] == 'singular':
                    self.alias[tgt['id']] = ('e', ent, name['id'])
                    # "τις ἀνήρ": both words of the noun phrase
                    for q in vs[max(0, i-6):i]:
                        if q['class'] in ('noun','pron','adj') and q['type'] in ('common','indefinite','') and q['case'] == tgt['case'] and q['number'] == 'singular' and q is not tgt and abs(q['w'] - tgt['w']) <= 1:
                            self.alias[q['id']] = ('e', ent, name['id'])
    def kjvnum(self, r):
        n = r['strong'] or ''
        if r['lemma'] == 'ὁράω' and n in ('3708', '1492'): n = '1492' if re.match(r'^(εἶδ|ἴδ|ἰδ|εἴδ)', r['normalized']) else '3708'
        return [n] if n and n != '3588' else []
    def phrase(self, q):
        vs = self.verse[q['b'], q['c'], q['v']]; i = vs.index(q)
        g = clean(q['gloss']) or clean(q['english'])
        if q['class'] == 'verb':
            w = g.lower()
            k = i + 1; extra = []; stop = lambda a: bool(re.search(r'[,.;·:—)]', a or ''))
            if not stop(q['after']):
                while k < len(vs) and len(extra) < 5:
                    p = vs[k]
                    if p['class'] == 'verb' or p['class'] == 'conj': break
                    gg = clean(p['gloss'])
                    if gg and gg != '-': extra.append(gg)
                    if stop(p['after']): break
                    k += 1
                while extra and extra[-1].lower() in ('the','of','of the','in','to','and','from','on','with','a','by','for','at','not','upon','into'): extra.pop()
            neg = 'not ' if i and vs[i-1]['lemma'] in ('μή', 'οὐ') else ''
            if extra: w = w + ' ' + ' '.join(extra)
            w = re.sub(r'\bthe (\w+) (this|that|these|those)\b', r'\2 \1', neg + w)
            pl = q['number'] == 'plural'
            if re.search(r'ing\b', w) and not re.match(r'(is|are|was|were|having|being)\b', w): return ('those ' if pl else 'the one ') + w
            if re.match(r'(having|being)\b', w): return ('those ' if pl else 'the one ') + w
            if re.match(r'(is|are|was|were|has|have|had|does|do|did|will|came|comes)\b', w): return ('those who ' if pl else 'the one who ') + w
            if q['voice'] == 'passive' or q['mood'] != 'participle': return ('those ' if pl else 'the one ') + w
            return ('those who ' if pl else 'the one who ') + w
        left = []; det = False
        j = i - 1
        while j >= 0 and j >= i - 3:
            p = vs[j]
            if p['class'] == 'det' and p['case'] == q['case'] and p['number'] == q['number']: det = True; break
            if p['class'] == 'adj' and p['case'] == q['case'] and p['number'] == q['number'] and clean(p['gloss']) not in ('', '-') and p['type'] != 'possessive' and not re.match(r'(in|of|to) ', clean(p['gloss'])): left.insert(0, clean(p['gloss'])); j -= 1; continue
            break
        right = []; j = i + 1
        poss = ''
        while j < len(vs) and j <= i + 6 and q['class'] in ('noun', 'adj', 'num', 'pron'):
            p = vs[j]
            if p['case'] == 'genitive' and p['class'] in ('noun', 'det', 'adj', 'pron') and (q['case'] != 'genitive' or p['class'] == 'pron' or right):
                gg = clean(p['gloss'])
                if p['class'] == 'pron' and not right:
                    poss = POSS.get(gg.lower(), ''); break
                if p['class'] == 'pron': break
                if gg and gg != '-': right.append(gg)
                j += 1; continue
            if right and p['lemma'] == 'καί' and j + 1 < len(vs) and vs[j+1]['case'] == 'genitive': right.append('and'); j += 1; continue
            break
        while right and right[-1].lower() in ('and', 'the', 'of', 'of the'): right.pop()
        core = ' '.join(left + [g])
        if right:
            rt = ' '.join(right)
            if not re.match(r'(of|from)\b', rt, re.I): rt = 'of ' + rt
            core += ' ' + rt
        low = core.lower()
        if poss and not low.startswith(poss): core = poss + ' ' + re.sub(r'^(the|a|an) ', '', core)
        elif det and not re.match(r'(the|a|an|his|her|their|my|your|our|this|that|these|those|one|all|some|many)\b', low) and q['class'] in ('noun', 'adj', 'num'): core = 'the ' + core
        return core
    def label(self, q, r):
        """special wording for addressees and writers"""
        ph = polish(self.phrase(q))
        if q['class'] == 'pron' and q['lemma'] == 'ἐγώ':
            if q['number'] == 'singular':
                if q['b'] in WRITER: return ('e', WRITER[q['b']], None)
                return ('s', 'the writer')
            return ('s', 'the writer and his readers' if q['b'] in EPIST else 'the speaker and those with him')
        if q['class'] == 'pron' and q['lemma'] == 'σύ': return ('s', 'the reader' if q['number'] == 'singular' else 'the readers') if q['b'] in EPIST else ('s', 'the person being spoken to')
        if q['case'] == 'vocative' and q['lemma'] in ('ἀδελφός','ἀγαπητός','τέκνον','τεκνίον','παιδίον','ποιμήν','νεανίσκος','πατήρ') and q['b'] in EPIST and q['number'] == 'plural':
            return ('w', 'the readers (“%s”)' % clean(q['gloss']).lower(), q)
        return ('w', ph, q)

class Hebrew(Base):
    def __init__(self):
        saved = f'{S}/work/heb.pkl'      # reading 929 chapters takes a while, so the first run keeps the result
        if not os.path.exists(saved): pickle.dump(load_hebrew(S), open(saved, 'wb'))
        super().__init__(pickle.load(open(saved, 'rb')))
        self.wordg = collections.defaultdict(list)
        for r in self.rows: self.wordg[r['id'][:12]].append(r)
        self.make_alias(); self.appos()
    def make_alias(self):
        for key, vs in self.verse.items():
            for i, r in enumerate(vs):
                if bare(r.get('stronglemma')) != 'שם' or r.get('class') != 'noun': continue
                if r.get('number') == 'plural' or any(q.get('class') == 'prep' for q in self.wordg[r['id'][:12]]): continue
                suf = next((q for q in self.wordg[r['id'][:12]] if q.get('class') == 'pron' and q['ptr']), None)
                if not suf or (r['b'], r['c']) == ('ISA', 7): continue
                isp = lambda q: q.get('type') == 'proper' and q['id'] in X and any(e.startswith('person:') for e in X[q['id']])
                first = vs.index(self.wordg[r['id'][:12]][0])
                name = vs[first-1] if first and isp(vs[first-1]) and self.wordg[r['id'][:12]][0].get('class') != 'cj' else next((q for q in vs[i+1:i+5] if isp(q) and q['w'] - r['w'] <= 1 and not any(z.get('class') == 'prep' for z in self.wordg[q['id'][:12]])), None)
                if not name: continue
                if name is vs[first-1] and first >= 2 and bare(vs[first-2].get('stronglemma')) == 'בן': continue
                ent = next(e for e in sorted(X[name['id']]) if e.startswith('person:'))
                t = self.by.get(suf['ptr'][0])
                if t is not None and (t.get('number') == 'plural' or re.search(r'pillar|place|city|altar|well|mount|name|river|tree|stone', t.get('english') or '')): continue
                if t is not None and t.get('class') == 'noun' and t.get('type') == 'common' and t['id'] not in X and abs(t['v'] - r['v']) <= 1 and t['c'] == r['c']:
                    self.alias[t['id']] = ('e', ent, name['id'])
    def appos(self):
        for key, vs in self.verse.items():
            for i, r in enumerate(vs):
                if r.get('class') != 'noun' or r.get('type') != 'common' or r.get('number') != 'singular' or (r.get('state') == 'construct' and not any(z.get('pos') == 'suffix' for z in self.wordg[r['id'][:12]])) or r['id'] in X or r['id'] in self.alias: continue
                w = self.wordg[r['id'][:12]]; j = vs.index(w[-1]) + 1
                if j >= len(vs): continue
                nx = self.wordg[vs[j]['id'][:12]]
                if len(nx) == 2 and nx[0].get('class') == 'prep' and w[0].get('class') == 'prep' or (len(nx) == 1 and nx[0].get('class') == 'prep' and j + 1 < len(vs)):
                    if len(nx) == 1: nx = self.wordg[vs[j+1]['id'][:12]] if any(q.get('class') == 'prep' for q in w) or (i and vs[i-1].get('class') == 'prep') else nx
                    else: nx = nx[1:]
                if len(nx) == 1 and nx[0].get('type') == 'proper' and nx[0]['id'] in X and nx[0]['w'] - r['w'] in (1, 2):
                    es = [e for e in X[nx[0]['id']] if e.startswith('person:')]
                    if len(es) == 1 and r.get('english') and re.search(r'king|servant|father|brother|son|daughter|wife|husband|mother|sister|priest|prophet|master|lord|governor|commander|uncle|maid|queen|prince', r['english']): self.alias[r['id']] = ('e', es[0], nx[0]['id'])
    PSEUDO = re.compile(r'^(19\d\d|20[45]\d|29[67]\d|35\d\d|36\d\d|39\d\d|51\d\d|52\d\d|18\d\d)[a-z]$')
    def nums(self, wid):
        out = []
        for q in self.wordg[wid]:
            if q.get('class') in ('cj', 'art') : continue
            n = q.get('strongnumberx', '')
            if q.get('pos') == 'suffix' or not n: continue
            m = re.match(r'0*(\d+)', n)
            if m and int(m.group(1)) <= 8674 and q.get('pos') != 'suffix':
                k = m.group(1)
                if q.get('class') == 'prep' and len(self.wordg[wid]) > 1 and n in ('3807a', '0871a', '3509b', '2050b'): continue
                if k not in out: out.append(k)
        return out
    def wgloss(self, q):
        return ' '.join(clean(p.get('gloss')) for p in self.wordg[q['id'][:12]] if p.get('class') not in ('cj', 'prep') and p.get('gloss')).strip()
    def phrase(self, q, depth=0):
        ws = self.wordg[q['id'][:12]]; e = clean(q.get('english') or '').strip()
        pron = re.compile(r'^(my|your|his|her|their|our|its|i|you|he|she|they|we|it|him|them|me|us|who|whose|a|an|the|et)$', re.I)
        if not e or pron.match(e):
            g = [w for w in self.wgloss(q).split(' ')]
            e = ' '.join(w for w in g if not pron.match(w)) or self.wgloss(q)
        pl = q.get('number') == 'plural'
        if q.get('class') == 'verb':
            g = self.wgloss(q)
            suf = next((p for p in ws if p.get('pos') == 'suffix' and p.get('english')), None)
            g = re.sub(r'^(the )?(one|ones|those|they|he|she|people|person|man|men)?\s*(who|that|which)\s+(is|are|was|were)?\s*', lambda m: ('those who ' if pl else 'the one who ') + ((m.group(4) + ' ') if m.group(4) else ''), g)
            if re.match(r'(those who|the one who)', g): return g
            if re.search(r'(ers|ors|ants|ents|ies|men|kings|priests|dead|wicked|poor|rulers|judges|shepherds|enemies|er|or|ant|ent|king|shepherd|seer|judge|enemy|maker|keeper)\b( of)?$', g): return re.sub(r' of$', '', g if re.match(r'(the|my|your|his|her|our|their|a|an) ', g) else 'the ' + g)
            if re.search(r'ing\b', g): return ('those ' if pl else 'the one ') + g
            return ('those who ' if pl else 'the one who ') + g if re.match(r'\w+s?$', g) and 'passive' not in (q.get('type') or '') else ('those ' if pl else 'the one ') + g
        art = any(p.get('class') == 'art' for p in ws)
        suf = next((p for p in ws if p.get('pos') == 'suffix' and p.get('english')), None)
        vs = self.verse[q['b'], q['c'], q['v']]
        out = re.sub(r'^of ', '', re.sub(r"(’s|'s)$", '', e))
        if q.get('state') == 'construct' and not suf and depth < 3:
            i = vs.index(ws[-1]); nx = vs[i+1:i+8]
            if nx:
                w2 = self.wordg[nx[0]['id'][:12]]
                nn = next((p for p in w2 if p.get('class') in ('noun', 'adj', 'num') and p.get('pos') != 'suffix'), None)
                if nn is not None:
                    tail = re.sub(r'^of ', '', self.phrase(nn, depth + 1))
                    if tail: out = f"{out} {tail}" if out.endswith(' of') else f"{out} of {tail}"
                    if nn.get('type') == 'proper' or re.match(r'(the|my|his|her|your|their|our)\b', tail): art = True
        out = re.sub(r' of$', '', out)
        if suf:
            sf = clean(suf['english']).lower(); own = POSS.get(sf, {'him':'his','them':'their','me':'my','you':'your','us':'our','it':'its','i':'my','he':'his','she':'her','they':'their','we':'our','whose':'his','whom':'his'}.get(sf, sf))
            return out if out.lower().startswith(own + ' ') else f"{own} {out}"
        if art and q.get('type') != 'proper' and not re.match(r'(the|all|every|this|that)\b', out): return 'the ' + out
        if not art and depth == 0 and q.get('type') == 'common' and not pl and not re.match(r'(a|an|the)\b', out) and re.search(r'(^|[ .\]])an?\.', ' ' + (q.get('gloss') or '')):
            return ('an ' if re.match(r'[aeiou]', out, re.I) else 'a ') + out
        return out
    def label(self, q, r):
        if q.get('class') == 'pron':
            p, pl = q.get('person'), q.get('number') == 'plural'; b = q['b']
            if p == 'first': return ('s', {'PSA': ('the psalmist and his people' if pl else 'the psalmist'), 'LAM': ('the people of Jerusalem' if pl else 'the writer'), 'PRO': 'the teacher'}.get(b, 'the speaker and those with him' if pl else 'the speaker'))
            if p == 'second': return ('s', 'the people being spoken to' if pl else 'the person being spoken to')
            return ('s', 'people not named here' if pl else 'someone not named here')
        return ('w', polish(self.phrase(q)), q)

SPEAK_G = set('λέγω φημί ἀποκρίνομαι λαλέω κράζω φωνέω ἐρωτάω ἐπερωτάω εἶπον βοάω παρακαλέω'.split())
SPEAK_H = set('אמר דבר ענה קרא שאל צוה'.split())
def addressees(T, greek):
    """'Rabbi', 'my lord', 'my daughter' -> whoever the speech is addressed to, when the text says so."""
    n = 0
    order = T.rows; pos = {r['id']: i for i, r in enumerate(order)}
    want = set()
    for r in order:
        for p in r['ptr']:
            q = T.by.get(p)
            if q is None or q['id'] in T.alias or q['id'] in X: continue
            if greek:
                if q['case'] == 'vocative' and q['class'] in ('noun', 'adj') and q['number'] == 'singular': want.add(q['id'])
            elif q.get('class') == 'noun' and q.get('type') == 'common' and q.get('number') == 'singular' and bare(q.get('stronglemma')) in ('בת', 'אדון', 'בן', 'אב', 'אח', 'אם'):
                suf = next((z for z in T.wordg[q['id'][:12]] if z.get('pos') == 'suffix'), None)
                if suf is not None and suf.get('person') == 'first': want.add(q['id'])
    if not greek: want = set()   # Hebrew does not mark direct address; phrases.py names these by hand
    for wid in want:
        q = T.by[wid]; i = pos[wid]; best = None
        if (q['b'], q['c'], q['v']) in (('1CO', 15, 36), ('ROM', 9, 20), ('REV', 18, 20)): continue
        for j in range(i - 1, max(-1, i - 60), -1):
            z = order[j]
            if z['b'] != q['b'] or z['c'] != q['c'] or q['v'] - z['v'] > 1: break
            lem = z['lemma'] if greek else bare(z.get('stronglemma'))
            if z['class' if greek else 'class'] == 'verb' and lem in (SPEAK_G if greek else SPEAK_H):
                spk = T.R.mention(z) if z['ptr'] else []
                for k in range(j + 1, min(i, j + 9)):
                    y = order[k]
                    if greek: ok = (y['case'] == 'dative' and (y['class'] == 'pron' or y['id'] in X)) or (y['case'] == 'accusative' and k > 0 and order[k-1]['lemma'] == 'πρός' and (y['class'] == 'pron' or y['id'] in X))
                    else: ok = (y.get('pos') == 'suffix' and T.wordg[y['id'][:12]][0]['id'] != y['id'] and any(w.get('class') == 'prep' for w in T.wordg[y['id'][:12]])) or (y['id'] in X and y.get('type') == 'proper' and (order[k-1].get('class') == 'prep'))
                    if not ok: continue
                    if (y.get('number') or 'singular') != 'singular': break
                    res = T.R.target(y['id'])
                    es = [a for a in res if a[0] == 'e' and a[1] not in GENERIC]
                    if len(es) == 1 and (not spk or es[0][1] not in [a[1] for a in spk]): best = es[0]
                    elif len(res) == 1 and res[0][0] == 'w' and res[0][1] != wid: best = T.alias.get(res[0][1], res[0])
                    break
                break
        if best and best[1] != wid:
            T.alias[wid] = (best[0], best[1], None, 'address') if best[0] == 'e' else best; n += 1
            if os.environ.get('ADDR'): print('ADDR', q['ref'], T.phrase(q), '=>', best[1] if best[0] == 'e' else 'W ' + T.phrase(T.by[best[1]]))
    print('addressees resolved', n, 'of', len(want))

OWN = {'ἐμός':'1s','σός':'2s','ἡμέτερος':'1p','ὑμέτερος':'2p','ἴδιος':'3'}
def feats(r, greek):
    if greek and r['lemma'] in OWN: return OWN[r['lemma']]
    p = {'first':'1','second':'2','third':'3'}.get(r.get('person') or '', '')
    if not greek and p == '1' and r.get('number') == 'plural' and re.search(r'\bhim\b', clean(r.get('gloss')) + ' ' + clean(r.get('english'))): return '3sm'
    if not greek and p == '1' and r.get('number') == 'plural' and re.fullmatch(r'me|my|i|mine', (clean(r.get('gloss')) or clean(r.get('english'))).lower()): return '1s'
    if greek and r['class'] in ('pron', 'adj') and not p:
        m = re.match(r'[PFKS]-([123])', r['morph'] or '')
        p = m.group(1) if m else {'ἐγώ':'1','κἀγώ':'1','ἐμός':'1','ἐμαυτοῦ':'1','ἡμέτερος':'1','σύ':'2','σός':'2','σεαυτοῦ':'2','ὑμέτερος':'2'}.get(r['lemma'], '3')
        if r['lemma'] == 'ἑαυτοῦ' and r.get('number') == 'plural' and p == '3': p = '0'
    n = {'singular':'s','plural':'p','dual':'p'}.get(r.get('number') or '', '')
    g = {'masculine':'m','feminine':'f','neuter':'n'}.get(r.get('gender') or '', '')
    return p + n + g

exec(open(f'{S}/work/tidy_who.py', encoding='utf-8').read())
exec(open(f'{S}/work/roles.py', encoding='utf-8').read())
if __name__ == '__main__':
    out = {}
    for name, cls in (('nt', Greek), ('ot', Hebrew)):
        T = cls(); greek = name == 'nt'; M = []
        if os.environ.get('ALIAS'):
            for w, a in sorted(T.alias.items()):
                q = T.by[w]
                if q['type' if greek else 'type'] in ('common', '', 'indefinite') if greek else True:
                    if greek and q['lemma'] == 'υἱός': continue
                    print('ALIAS', q['ref'].split('!')[0], clean(q.get('gloss')), '=>', lab(a[1]))
        addressees(T, greek)
        for r in T.rows:
            if not (r['ptr'] or r['id'] in PS) or r['id'] in X and not r['ptr']: continue
            k = 'v' if r['class'] == 'verb' else 'p'
            if r['class'] in ('noun', 'num', 'adj', 'adv') and not (r['class'] == 'adj' and greek): continue
            if greek and r['class'] == 'det' and clean(r['gloss']) in ('', '-', 'the'): continue
            refs = []
            for a in T.refs(r):
                if a[0] == 'g' and a[1] in ('person:GenericPerson','group:GenericGroup','person:GenericMale','person:GenericFemale'): continue
                if a[0] == 'w':
                    q = a[1]
                    if q['id'] == r['id']: continue
                    if q['class'] == 'verb' and not (q['mood'] == 'participle' if greek else 'participle' in (q.get('type') or '')): continue
                    if q['class'] in ('conj','prep','ptcl','adv','intj','cj','det','art','rel','adv','cond','neg','ptcl','om'): continue
                    if greek and r['class'] == 'pron' and r['type'] in ('demonstrative','relative') and r['gender'] == 'neuter' and q['gender'] != 'neuter': continue
                if a[0] == 'e' and greek and r['class'] in ('pron','adj') and r['type'] == 'demonstrative' and r['gender'] == 'neuter': continue
                if a[0] == 'w':
                    a = T.label(a[1], r)
                    if a[0] == 'e': a = ('e', a[1], None)
                    elif not a[1]: continue
                    if a[0] == 's' and a[1] in ('the psalmist', 'the speaker', 'the writer') and SPEAKER.get(r['id']) and len(SPEAKER[r['id']]) == 1: a = ('e', next(iter(SPEAKER[r['id']])), None)
                if a not in refs: refs.append(a)
            # "a voice from heaven saying, This is MY beloved Son" -> the speaker the data names
            if feats(r, greek).startswith('1') and len(refs) == 1 and refs[0][0] == 'w' and bare(refs[0][2].get('stronglemma') or refs[0][2].get('lemma')) in ('φωνη', 'קול'):
                sp = SPEAKER.get(r['id'])
                if sp and len(sp) == 1: refs = [('e', next(iter(sp)), None)]
            if greek and r['b'] in EPIST and any(a[0] == 's' for a in refs) and len(refs) > 1:
                refs = [a for a in refs if a[0] == 's'][:1] if any(a[1].startswith('the writer and') for a in refs if a[0] == 's') else refs
            if greek and r['b'] in WRITER: refs = [('s', 'the writer (traditionally the apostle John)') if a[0] == 'e' and a[1] == WRITER[r['b']] and a[2] is None and len(a) < 4 else a for a in refs]
            if greek and r['b'] in WRITER and len(refs) > 1 and any(a[0] == 's' for a in refs) and any(a[0] == 'w' and a[1].startswith('the readers') for a in refs): refs = [('s', 'the writer and his readers')]
            f = feats(r, greek)
            if refs and all(a[0] == 'g' for a in refs):
                near = role_word(T, r, {a[1] for a in refs}, greek)
                if near is not None and near['id'] == r['id']: continue
                if near is not None: refs = [('w', polish(T.phrase(near)), near)]
            refs, f = tidy(T, r, k, f, refs, greek)
            refs = fix_role(T, r, f, refs)
            if not refs: continue
            M.append({'r': r, 'k': k, 'refs': refs, 'f': f})
        print(name, 'mentions', len(M), collections.Counter(m['k'] for m in M), 'refs', collections.Counter(a[0] for m in M for a in m['refs']))
        out[name] = (T, M)
    used = {a for a, _ in FIXED}; print('role corrections', len(FIXED), 'words;', 'never used:', [(k, x[0], x[1], x[2] and x[2].pattern) for k, l in FIXES.items() for x in l if id(x[3]) not in used]); print('noun not found:', *MISSED, sep='\n   ')
    pickle.dump({k: (v[0].__class__.__name__, [(m['r']['id'], m['k'], m['f'], [(a[0], a[1], (a[2]['id'] if len(a) > 2 and a[2] is not None else None), (polish(v[0].phrase(a[3])) if len(a) > 3 and a[3] is not None else None), (a[3]['id'] if len(a) > 3 and a[3] is not None else None)) for a in m['refs']]) for m in v[1]]) for k, v in out.items()}, open(f'{S}/work/who.pkl', 'wb'))
    # samples
    def show(T, M, key):
        for m in M:
            r = m['r']
            if (r['b'], r['c']) != key: continue
            s = []
            for a in m['refs']:
                if a[0] == 'e': s.append(lab(a[1]) + (f" [{a[2]['ref'].split('!')[0][4:]}]" if a[2] is not None else '') + (f" [as '{T.phrase(a[3])}' {a[3]['ref'].split('!')[0][4:]}]" if len(a) > 3 and a[3] is not None else ''))
                elif a[0] == 'w': s.append(f"{a[1]} [{a[2]['ref'].split('!')[0][4:]}]")
                elif a[0] == 'g': s.append('~' + lab(a[1]))
                else: s.append('*' + a[1])
            print(f"  {r['c']}:{r['v']:<3} {m['k']}{m['f']:<4} {clean(r.get('gloss')):<26} {'; '.join(s)}")
    for t, key in [(a.split(':')[0], (a.split(':')[1], int(a.split(':')[2]))) for a in sys.argv[2:]]:
        print('==', key); 
        import io, contextlib
        b = io.StringIO()
        with contextlib.redirect_stdout(b): show(*out[t], key)
        print('\n'.join(b.getvalue().split('\n')[:int(os.environ.get('N','40'))]))
