# Downloads every ACAI person/deity/group/place record, a few at a time.
import re, os, sys, time, urllib.request, urllib.parse, concurrent.futures as cf
base = sys.argv[1]
out = os.path.join(base, 'json')
RAW = 'https://raw.githubusercontent.com/BibleAquifer/ACAI/' + sys.argv[2]
jobs = []
for kind in ('people', 'deities', 'groups', 'places'):
    idx = open(os.path.join(base, kind + '_index.md'), encoding='utf-8').read()
    names = re.findall(r'\]\((.+?)\.md\)', idx)
    os.makedirs(os.path.join(out, kind), exist_ok=True)
    for n in names: jobs.append((kind, n))
print(len(jobs), 'records', flush=True)
def get(job):
    kind, n = job
    p = os.path.join(out, kind, n.replace('/', '_') + '.json')
    if os.path.exists(p) and os.path.getsize(p) > 50: return 'have'
    url = f'{RAW}/{kind}/json/{urllib.parse.quote(urllib.parse.unquote(n))}.json'
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: b = r.read()
            open(p, 'wb').write(b); return 'ok'
        except Exception as e:
            err = str(e); time.sleep(1.5 * (k + 1))
    return f'FAIL {kind}/{n}: {err}'
done = {}
t = time.time()
with cf.ThreadPoolExecutor(6) as ex:
    for i, r in enumerate(ex.map(get, jobs)):
        k = r if r in ('ok', 'have') else 'fail'
        done[k] = done.get(k, 0) + 1
        if k == 'fail' and done[k] <= 20: print(r, flush=True)
        if i % 1000 == 999: print(i + 1, done, round(time.time() - t), 's', flush=True)
print('DONE', done, round(time.time() - t), 's')
