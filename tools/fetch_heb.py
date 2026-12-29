# Downloads the Hebrew word data chapter by chapter and keeps only the fields needed.
import re, os, sys, time, json, urllib.request, concurrent.futures as cf
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
RAW = 'https://raw.githubusercontent.com/Clear-Bible/macula-hebrew/' + sys.argv[2] + '/WLC/lowfat'
B = '01-Gen:50 02-Exo:40 03-Lev:27 04-Num:36 05-Deu:34 06-Jos:24 07-Jdg:21 08-Rut:4 09-1Sa:31 10-2Sa:24 11-1Ki:22 12-2Ki:25 13-1Ch:29 14-2Ch:36 15-Ezr:10 16-Neh:13 17-Est:10 18-Job:42 19-Psa:150 20-Pro:31 21-Ecc:12 22-Sng:8 23-Isa:66 24-Jer:52 25-Lam:5 26-Ezk:48 27-Dan:12 28-HOS:14 29-Jol:4 30-Amo:9 31-Oba:1 32-Jon:4 33-Mic:7 34-Nam:3 35-Hab:3 36-Zep:3 37-Hag:2 38-Zec:14 39-Mal:3'.split()
KEEP = ('xml:id','ref','class','type','morph','pos','gloss','english','lemma','stronglemma','strongnumberx','greekstrong','person','number','gender','state','stem','role','frame','subjref','participantref','unicode','after','sdbh','lexdomain')
wre = re.compile(r'<w\s([^>]*)>([^<]*)</w>')
are = re.compile(r'([\w:]+)="([^"]*)"')
def get(job):
    nm, ch = job
    p = os.path.join(out, f'{nm}-{ch:03d}.json')
    if os.path.exists(p) and os.path.getsize(p) > 100: return 'have'
    url = f'{RAW}/{nm}-{ch:03d}-lowfat.xml'; err = ''
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=90) as r: t = r.read().decode('utf-8')
            rows = []
            for m in wre.finditer(t):
                a = dict(are.findall(m.group(1)))
                row = {k2: a[k2] for k2 in KEEP if a.get(k2)}
                row['text'] = m.group(2)
                rows.append(row)
            rows.sort(key=lambda r: r['xml:id'])
            json.dump(rows, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
            return 'ok'
        except Exception as e:
            err = str(e)
            if '404' in err: break
            time.sleep(2 * (k + 1))
    return f'FAIL {nm}-{ch:03d}: {err}'
jobs = [(b.split(':')[0], c) for b in B for c in range(1, int(b.split(':')[1]) + 1)]
done = {}; t0 = time.time()
with cf.ThreadPoolExecutor(5) as ex:
    for i, r in enumerate(ex.map(get, jobs)):
        k = r if r in ('ok', 'have') else 'fail'; done[k] = done.get(k, 0) + 1
        if k == 'fail': print(r, flush=True)
        if i % 100 == 99: print(i + 1, done, round(time.time() - t0), 's', flush=True)
print('DONE', done, round(time.time() - t0), 's')
