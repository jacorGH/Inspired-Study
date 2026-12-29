# Shared loaders for the "who is this" data.
import json, glob, os, csv, collections, re
USFM = 'GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV'.split()
NUM = {u: i + 1 for i, u in enumerate(USFM)}
def load_entities(S):
    ents = {}
    for kind in ('people', 'deities', 'groups', 'places'):
        for f in glob.glob(f'{S}/src/acai/json/{kind}/*.json'):
            d = json.load(open(f, encoding='utf-8')); ents[d['id']] = d
    return ents
def word_links(ents):
    x = collections.defaultdict(set); ps = collections.defaultdict(set)
    for e in ents.values():
        if e.get('primary_id') != e['id']: continue
        for fld in ('explicit_instances', 'pronominal_referents', 'subject_referents'):
            for ed, lst in (e.get(fld) or {}).items():
                for grp in lst:
                    for w in grp: (x if fld == 'explicit_instances' else ps)[w].add(e['id'])
    return x, ps
def load_greek(S):
    rows = list(csv.DictReader(open(f'{S}/src/macula-greek/sblgnt.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in rows:
        r['id'] = r['xml:id']; m = re.match(r'(\w+) (\d+):(\d+)!(\d+)', r['ref'])
        r['b'], r['c'], r['v'], r['w'] = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        r['ptr'] = (r['subjref'] or r['referent']).replace(';', ' ').split()
    return rows
def load_hebrew(S):
    out = []
    for f in sorted(glob.glob(f'{S}/src/macula-hebrew/json/*.json')):
        for r in json.load(open(f, encoding='utf-8')):
            r['id'] = r['xml:id']; m = re.match(r'(\w+) (\d+):(\d+)!(\d+)', r['ref'])
            r['b'], r['c'], r['v'], r['w'] = m.group(1).upper(), int(m.group(2)), int(m.group(3)), int(m.group(4))
            r['ptr'] = ['o' + p for p in (r.get('subjref') or r.get('participantref') or '').replace(';', ' ').split()]
            out.append(r)
    return out
class Resolver:
    def __init__(self, rows, x, ps):
        self.by = {r['id']: r for r in rows}; self.x = x; self.ps = ps; self.memo = {}; self.generic = None
    # Returns a list of ('e', entityId, sourceWordId) or ('w', wordId)
    def target(self, wid, depth=0, seen=None):
        seen = seen or set()
        if wid in seen or depth > 12: return []
        seen = seen | {wid}
        if wid in self.x: return [('e', e, wid) for e in sorted(self.x[wid])]
        r = self.by.get(wid)
        if r is None: return []
        if r['ptr'] and not (len(r['ptr']) == 1 and r['ptr'][0] == wid):
            out = []
            for p in r['ptr']:
                for a in self.target(p, depth + 1, seen):
                    if a not in out: out.append(a)
            if out: return out
        if wid in self.ps:
            # a noun the text itself uses ("a leper", "a lawyer") says more than the data's generic label
            if depth and self.generic and all(e in self.generic for e in self.ps[wid]) and (r.get('class') in ('noun', 'adj', 'num') or (r.get('class') == 'pron' and r.get('type') == 'indefinite')): return [('w', wid)]
            return [('e', e, None) for e in sorted(self.ps[wid])]
        return [('w', wid)]
    def mention(self, r):
        out = []
        for p in r['ptr']:
            for a in self.target(p):
                if a not in out: out.append(a)
        if not out and r['id'] in self.ps: out = [('e', e, None) for e in sorted(self.ps[r['id']])]
        return out
