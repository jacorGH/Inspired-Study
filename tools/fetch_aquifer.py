# Downloads the study notes, dictionary, themes, profiles and book introductions (Aquifer), English and Spanish.
import sys, os, json, urllib.request, concurrent.futures as cf, time
S = sys.argv[1]; B = 'https://raw.githubusercontent.com/BibleAquifer'
def get(url, p):
    for k in range(4):
        try:
            b = urllib.request.urlopen(url, timeout=120).read(); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b); return len(b)
        except Exception as e: err = str(e); time.sleep(1 + k)
    return err
jobs = []
for repo, tag in (('AquiferOpenBibleDictionary','v2026-12-18'),('AquiferOpenStudyNotesProfiles','v2026-10-23'),('AquiferOpenStudyNotesThemes','v2026-09-18'),('AquiferOpenStudyNotesBookIntros','v2026-09-18'),('AquiferOpenStudyNotesBookIntroSummaries','v2026-09-18'),('AquiferOpenStudyNotes','v2026-12-17'),('BiblicaStudyNotes','v2026-11-02'),('BiblicaStudyNotesKeyTerms','v2026-11-02')):
    for l in ('eng','spa'):
        p = f'{S}/src/aquifer/meta_{repo}_{l}.json'
        get(f'{B}/{repo}/{tag}/{l}/metadata.json', p)
        try: d = json.load(open(p, encoding='utf-8'))
        except Exception as e: print('not offered in', l + ':', repo); continue
        for k in d['scripture_burrito']['ingredients']:
            if k.startswith('json/'): jobs.append((f'{B}/{repo}/{tag}/{l}/{k}', f'{S}/src/aquifer/all/{repo}/{l}/{k[5:]}'))
print(len(jobs), 'files')
with cf.ThreadPoolExecutor(6) as ex: res = list(ex.map(lambda j: get(*j), jobs))
bad = [(j[0], r) for j, r in zip(jobs, res) if not isinstance(r, int)]
print('ok', len(jobs) - len(bad), 'bad', bad[:10], 'MB', round(sum(r for r in res if isinstance(r, int)) / 1e6, 1))
