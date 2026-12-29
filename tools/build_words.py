"""words-nt/ot.json: UBS dictionary senses keyed by Strong's number, each with the verses it applies to (CC BY-SA 4.0)."""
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
    for a, q in zip(ve, vo): VM[NUM[bo], co, q] = (ce, a)
ABB = 'Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev'.split()
def tidy(t):
    t = re.sub(r'\{N:[^}]*\}', '', t or '')
    t = re.sub(r'\{L:([^<}]*)<[^>]*>\}', r'\1', t); t = re.sub(r'\{[LAD]:([^<}]*)(?:<[^>]*>)?\}', r'\1', t)
    def sr(m):
        x = m.group(1); b, c, v = int(x[:3]), int(x[3:6]), int(x[6:9])
        if b <= 39: c, v = VM.get((b, c, v), (c, v))
        return f'{ABB[b-1]} {c}:{v}' if 1 <= b <= 66 else ''
    t = re.sub(r'\{S:(\d+)(?:-\d+)?\}', sr, t); t = re.sub(r'\[[a-z]\]', '', t)
    t = re.sub(r'\|[a-z]([^|]*)\|[a-z]?\*', r'\1', t); t = re.sub(r'\{([^{}:]*)\}', r'\1', t); t = t.replace('\\', '')
    t = re.sub(r'\s*;?\s*[◄►≈]\s*', '; ', t); t = re.sub(r'(^|; |: )=\s*', r'\1', t); t = re.sub(r'\s+', ' ', t).strip(' ;')
    return re.sub(r'\s+([,;.)])', r'\1', t)
def gloss(m, es=False):
    # "to go > to act" is the dictionary's shorthand for a literal sense and what it came to mean
    g = tidy(', '.join(m.get('Glosses') or []))
    if g.startswith('[Glos'): g = ''
    return re.sub(r'\s*>\s*', ', es decir, ' if es else ', meaning ', g)
SKIP = {'nt': {'3588', '2532', '1161', '846'}, 'ot': {'853'}}
for tag, t in (('gk', 'nt'), ('hb', 'ot')):
    en = json.load(open(f'{S}/src/ubs/{tag}_en.json', encoding='utf-8-sig')); es = json.load(open(f'{S}/src/ubs/{tag}_es.json', encoding='utf-8-sig'))
    ses = {m['LEXID']: (m['LEXSenses'] or [{}])[0] for e in es for bf in e['BaseForms'] for m in bf['LEXMeanings'] or []}
    W = collections.defaultdict(list); E = collections.defaultdict(list); kept = 0; names = 0
    for e in en:
        nums = []
        for x in e['StrongCodes'] or []:
            m = re.match(r'[GHA]0*(\d+)', x)
            if m and m.group(1) not in nums: nums.append(m.group(1))
        nums = [n for n in nums if n not in SKIP[t]]
        if not nums: continue
        sens = []; sensEs = []
        for bf in e['BaseForms']:
            for m in bf['LEXMeanings'] or []:
                codes = [x['DomainCode'] for x in m['LEXDomains'] or []]; dom = [x['Domain'] for x in m['LEXDomains'] or []]
                if any(x.startswith('Names of') for x in dom): names += 1; continue
                s = (m['LEXSenses'] or [{}])[0]; q = ses.get(m['LEXID'], {})
                refs = []
                for r in m['LEXReferences'] or []:
                    b, c, v, w = int(r[:3]), int(r[3:6]), int(r[6:9]), int(r[11:14])
                    if b > 66: continue
                    if b <= 39: c, v = VM.get((b, c, v), (c, v))
                    refs.append((b, c, v, w))
                sens.append([gloss(s), tidy(s.get('DefinitionShort') or s.get('DefinitionLong')), refs]); sensEs.append([gloss(q, True), tidy(q.get('DefinitionShort') or q.get('DefinitionLong'))])
        if not sens: continue
        # which occurrence in the verse, only where two senses share a verse
        occ = collections.defaultdict(list)
        for k, x in enumerate(sens):
            for (b, c, v, w) in x[2]: occ[b, c, v].append((w, k))
        mark = {}
        for key, lst in occ.items():
            if len({k for w, k in lst}) > 1:
                for n, (w, k) in enumerate(sorted(lst)): mark.setdefault((key, k), []).append('abcdefghijklmnopqrstuvwxyz'[min(n, 25)])
        out = []
        for k, x in enumerate(sens):
            bk = collections.OrderedDict()
            for (b, c, v) in sorted({(b, c, v) for b, c, v, w in x[2]}): bk.setdefault(b, collections.OrderedDict()).setdefault(c, []).append(f"{v}{''.join(mark.get(((b, c, v), k), []))}")
            out.append([x[0], x[1], ';'.join(f"{b} " + ' '.join(f"{c}:{','.join(vs)}" for c, vs in cs.items()) for b, cs in bk.items())]); kept += 1
        for n in nums: W[n].append([e['Lemma'], out]); E[n].append(sensEs)
    json.dump({'v': 1, 'w': W}, open(f'{OUT}/words-{t}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'v': 1, 'w': E}, open(f'{OUT}/words-{t}-es.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for f in (f'words-{t}', f'words-{t}-es'):
        raw = open(f'{OUT}/{f}.json', 'rb').read(); print(f, 'raw KB', len(raw) // 1024, 'gz KB', len(gzip.compress(raw)) // 1024)
    print(t, 'numbers', len(W), 'senses', kept, 'names left out', names)
    for n in (('1492', '3708', '26', '4151') if t == 'nt' else ('2617', '7307', '5315')):
        for L, o in W[n]: print(n, L, [(a, b[:150], r[:60]) for a, b, r in o][:5])
        print('   ES', E[n][0][:2])
