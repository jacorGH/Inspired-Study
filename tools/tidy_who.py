# Clean-up rules and hand corrections for the who-is-this tables. Each line says what was wrong.
LORD = 'deity:Lord'
def find(T, b, c, v, pat, n=0):
    """n-th row of a verse whose gloss or English matches pat"""
    hit = [q for q in T.verse[b, c, v] if re.search(pat, clean(q.get('gloss')) + ' | ' + clean(q.get('english') or ''), re.I)]
    assert len(hit) > n, (b, c, v, pat, [clean(q.get('gloss')) for q in T.verse[b, c, v]])
    return hit[n]
E = lambda i, row=None: lambda T: [('e', i, row(T) if row else None)]
W = lambda text, b, c, v, pat, n=0: lambda T: [('w', text, find(T, b, c, v, pat, n))]
STR = lambda text: lambda T: [('s', text)]
DROP = lambda T: []
G17 = W('those the Father gave him', 'JHN', 17, 6, r'\bmen\b')
# (book, chapter, verse) -> [(regex on the mention's gloss, or None for all, only when it now points at ..., replacement)]
HAND = {
 # the text: "Jesus said not unto him, He shall not die" - spoken to Peter (21:22)
 ('JHN',21,23): [(r'^to him$', None, E('person:Peter'))],
 # Habakkuk 2:3-4, where the LORD is speaking
 ('HEB',10,38): [(r'^of (Mine|Me)$', None, E(LORD))],
 ('REV',22,16): [(r'^I$', None, E(J))],
 # "unto the Son he saith, Thy throne..."
 ('HEB',1,8): [(r'^(of You|your)$', None, lambda T: [('e', J, None, find(T, 'HEB', 1, 8, r'\bSon\b'))])],
 ('HEB',1,9): [('P2', LORD, lambda T: [('e', J, None, find(T, 'HEB', 1, 8, r'\bSon\b'))])],
 ('HEB',1,10): [('P2', LORD, lambda T: [('e', J, None, find(T, 'HEB', 1, 8, r'\bSon\b'))])],
 ('HEB',1,11): [('P2', LORD, lambda T: [('e', J, None, find(T, 'HEB', 1, 8, r'\bSon\b'))])],
 ('HEB',1,12): [('P2', LORD, lambda T: [('e', J, None, find(T, 'HEB', 1, 8, r'\bSon\b'))])],
 ('MAT',8,30): [(r'^them$', None, W('the two men possessed by demons', 'MAT', 8, 28, r'possessed'))],
 ('MRK',16,11): [(r'they$', J, W('those who had been with him', 'MRK', 16, 10, r'(having )?been'))],
 ('LUK',7,5): [(r'^of us$', None, W('the elders of the Jews', 'LUK', 7, 3, r'elders'))],
 ('ACT',22,9): [(r'they hear', None, W('those who were with him', 'ACT', 22, 9, r'being'))],
 ('ACT',26,12): [(r'^which$', None, DROP)],
 ('EPH',6,9): [('PL', J, W('masters', 'EPH', 6, 9, r'masters'))],
 ('LUK',17,30): [(r'^to these$', None, DROP)],
 ('MAT',21,5): [(r'^Say$', None, DROP)],
 ('LUK',4,21): [(r'^this$', None, DROP)],
 ('ROM',8,30): [(r'these', LORD, W('those God foreknew', 'ROM', 8, 29, r'foreknew'))],
 ('ACT',10,32): [(r'^(He|who)$', None, E('person:Peter'))],
 ('ACT',21,37): [(None, 'person:Paul', E('person:Paul'))],
 ('ACT',21,38): [(r'you', 'person:Paul', E('person:Paul'))],
 # "My house shall be called..." quotes Isaiah 56:7
 ('MRK',11,17): [(r'^of Me$', None, E(LORD))], ('LUK',19,46): [(r'^of Me$', None, E(LORD))],
 ('2CO',5,9): [(r'^to Him$', None, E(J))], ('2CO',12,9): [(r'^He said$', None, E(J)), (r'^of Me$', None, E(J))],
 ('LUK',6,16): [(r'^who$', None, E('person:Judas.2'))],
 ('2CO',8,20): [(r'^anyone$', None, DROP)], ('MAT',27,61): [(r'^other$', None, DROP)], ('MAT',28,1): [(r'^other$', None, DROP)], ('GAL',2,10): [(r'^that$', None, DROP)],
 ('1CO',4,5): [(r'^to each$', None, DROP)], ('PHP',3,16): [(r'^same$', None, DROP)], ('COL',1,29): [(r'^this$', None, DROP)], ('2CO',1,12): [(r'^this$', None, DROP)],
 ('ACT',27,34): [(r'you', None, STR('everyone on the ship'))],
 # Old Testament (Hebrew verse numbers)
 # Pharaoh's own words
 ('GEN',45,18): [(r'^(to me|me|I will give.*|I)$', 'person:Joseph.10', E('person:Pharaoh.4'))],
 ('GEN',5,2): [('PL', 'person:Adam', W('male and female', 'GEN', 5, 2, r'\bmale\b'))],
 ('GEN',36,30): [(None, 'person:Hori', W('the Horites', 'GEN', 36, 29, r'Horites'))],
 ('JDG',9,4): [(r'^they (went|followed)|^$', 'person:Abimelech.2', W('worthless and reckless men', 'JDG', 9, 4, r'^men|worthless'))],
 ('1SA',30,17): [(r'next day', None, DROP)],
 ('2SA',16,1): [(None, 'person:Ziba', None)],
 ('JOB',22,21): [(r'^by them$', None, DROP)],
 ('PSA',90,5): [('PL', 'person:Moses', W('human beings', 'PSA', 90, 3, r'humankind|humanity|man\b|mortal'))],
 # "they shall mourn for him": the one just called pierced
 ('ZEC',12,10): [('SM', None, W('the one they pierced', 'ZEC', 12, 10, r'pierced'))],
 ('PSA',32,9): [(r'^be$', None, DROP)], ('PSA',150,2): [(None, LORD, None)],
}
def tidy(T, r, k, f, refs, greek):
    b, c, v = r['b'], r['c'], r['v']; g = clean(r.get('gloss')) or clean(r.get('english')); lem = r.get('lemma') if greek else r.get('stronglemma')
    ents_ = [a[1] for a in refs if a[0] == 'e']; per = f[:1] if f[:1] in ('0', '1', '2', '3') else ''; num = f[1:2] if per else f[:1]
    vs = T.verse[b, c, v]; i = vs.index(r)
    if greek:
        # "Behold", "privately / apart", "it is written", "it came to pass": no person stands behind these words
        if lem in ('ἰδού', 'ἴδε') or (lem in ('ἴδιος', 'μόνος') and i and vs[i-1]['lemma'] == 'κατά'): return [], f
        if lem == 'γράφω' and r['person'] == 'third' and r['number'] == 'singular' and r['voice'] == 'passive': return [], f
        if k == 'v' and per == '3' and re.match(r'it\b', g, re.I) and ents_ and lem in ('γίνομαι', 'εἰμί', 'δεῖ', 'ἔξεστιν', 'ἔξεστι', 'συμφέρω', 'πρέπω', 'δοκέω', 'συμβαίνω'): return [], f
        # "them which thou gavest me": the pointer had landed on the giver
        if b == 'JHN' and c in (17, 18) and per in '03' and num == 'p' and ents_ == [LORD]: return G17(T), f
        if b == 'ROM' and per == '1' and num == 'p' and ents_ == ['person:Paul'] and len(refs) == 1: refs = refs + [('w', 'the readers (“brothers”)', find(T, 'ROM', 7, 4, r'brothers'))]
        four = [a for a in refs if a[0] == 'e' and a[1].endswith('LivingCreature')]
        if len(four) == 4: refs = [('w', 'the four living creatures', find(T, 'REV', 4, 6, r'living creatures'))] + [a for a in refs if a not in four]
    else:
        # other gods are not God; a plural verb or pronoun shows which is meant
        if per in ('2', '3') and num == 'p' and LORD in ents_:
            new = []
            for a in refs:
                if a[:2] != ('e', LORD): new.append(a); continue
                q = a[2] if len(a) > 2 else None
                if q is None: continue
                ph = polish(T.phrase(q))
                if re.search(r'\bgods\b', ph + ' ' + clean(q.get('gloss')) + ' ' + clean(q.get('english') or ''), re.I): new.append(('w', ph if re.search('gods', ph, re.I) else 'the gods', q))
            refs = new
    # the same word counted twice: "a Samaritan" and "Samaria"
    wid = {a[2]['id'] for a in refs if a[0] == 'w'}
    refs = [a for a in refs if not (a[0] == 'e' and len(a) > 2 and a[2] is not None and a[2]['id'] in wid)] or refs
    ws = [a for a in refs if a[0] == 'w']
    if greek:
        # "the Jesus": a name the people data missed
        out = []
        for a in refs:
            if a[0] == 'w' and a[2]['lemma'] == 'Ἰησοῦς' and b in ('MAT', 'MRK', 'LUK', 'JHN', 'ACT'): a = ('e', J, a[2])
            if a not in out and not (a[0] == 'e' and a[1] in [x[1] for x in out if x[0] == 'e']): out.append(a)
        refs = out
    # a gentilic singular: keep the person, drop the nation or its founder
    if num == 's' and any(re.match(r'(an?|the) ', a[1]) and a[2].get('number') == 'singular' for a in ws):
        keep = [a for a in refs if not (a[0] == 'e' and a[1].startswith(('place:', 'group:')))]
        if keep: refs = keep
    for pat, only, new in HAND.get((b, c, v), []):
        if pat == 'PL':
            if num != 'p': continue
        elif pat == 'SM':
            if f[:3] != '3sm': continue
        elif pat == 'P2':
            if per != '2' and not re.search(r'\byour?\b', g, re.I): continue
        elif pat is not None and not re.search(pat, g, re.I): continue
        if only and only not in ents_: continue
        if new is None: refs = []
        else: refs = new(T)
        break
    return refs, f

ROLE = {}
def role_word(T, r, gens, greek):
    """the nearest noun in the chapter that the people data ties to the same unnamed role ("a leper", "a lawyer")"""
    if T not in ROLE:
        t = ROLE[T] = collections.defaultdict(list)
        for n, q in enumerate(T.rows):
            q['n'] = n
            g = PS.get(q['id'], set()) | GX.get(q['id'], set())
            g = {x for x in g if x in GENERIC}
            if not g: continue
            # A name can sit inside the same phrase as a role ("they answered Jesus"). It is never the role's own noun.
            if q.get('type') == 'proper' or q['id'] in X: continue
            c = q.get('class')
            if c in ('noun', 'adj', 'num') or (c == 'verb' and re.match(r'(the|an?) \w', clean(q.get('gloss')) or '')):
                if c == 'num' or greek and c == 'adj' and q['lemma'] in ('εἷς', 'ἄλλος', 'ἕτερος', 'πᾶς', 'πολύς', 'ὅλος', 'μόνος', 'ἴδιος', 'δύο'): continue
                for x in g: t[q['b'], q['c'], x].append(q)
    hit = [q for x in gens for q in ROLE[T].get((r['b'], r['c'], x), [])]
    before = [q for q in hit if q['n'] <= r['n']]; after = [q for q in hit if q['n'] > r['n'] and q['v'] - r['v'] <= 1]
    if before: return max(before, key=lambda q: q['n'])
    return min(after, key=lambda q: q['n']) if after else None
