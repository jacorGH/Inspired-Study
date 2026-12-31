# Checks that need no browser: syntax, ids, missing strings, both languages.   python3 check.py [folder]
import re, subprocess, collections, sys, os, tempfile
P=(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))+'/berea.html'
T=os.path.join(tempfile.mkdtemp(),'app.js')
s=open(P,encoding='utf-8').read()
ok=True
def bad(*a):
    global ok; ok=False; print('  PROBLEM:',*a)
scripts=re.findall(r'<script>(.*?)</script>',s,re.S)
assert len(scripts)==1
js=scripts[0]
open(T,'w',encoding='utf-8').write(js)
r=subprocess.run(['node','--check',T],capture_output=True,text=True)
print('syntax', 'ok' if r.returncode==0 else r.stderr[:1500]); ok&=r.returncode==0
html=s.split('<script>')[0]+s.split('</script>')[-1]
# escapes shown literally
for m in re.finditer(r'\\u[0-9a-fA-F{]',html): bad('literal \\u in HTML', html[max(0,m.start()-40):m.start()+20])
# top-level duplicate declarations
decl=re.findall(r'^  (?:async )?function\s+(\w+)|^  (?:const|let|class)\s+(\w+)',js,re.M)
names=[a or b for a,b in decl]
for n,c in collections.Counter(names).items():
    if c>1: bad('declared twice', n, c)
# ids
ids=re.findall(r'\bid="([^"$]+)"',html)
for n,c in collections.Counter(ids).items():
    if c>1: bad('duplicate id', n)
allids=set(re.findall(r'\bid="([^"$]+)"',s))|set(re.findall(r'\.id = "(\w+)"',s))
for i in sorted(set(re.findall(r'\$\("#([\w-]+)"\)',js))|set(re.findall(r'\$\$?\("#([\w-]+)[ "\.]',js))):
    if i not in allids and not i.endswith('-') and not i.startswith('help-body-'): bad('selector without element', i)
# css
css=re.search(r'<style>(.*?)</style>',s,re.S).group(1)
if css.count('{')!=css.count('}'): bad('css braces', css.count('{'),css.count('}'))
# tag balance in static html
void={'meta','link','br','img','input','hr','source'}
stack=[]
body=re.sub(r'<!--.*?-->','',html,flags=re.S); body=re.sub(r'<style>.*?</style>','',body,flags=re.S)
for m in re.finditer(r'<(/?)([a-zA-Z][\w-]*)([^>]*?)(/?)>',body):
    c,t,_,sc=m.groups(); t=t.lower()
    if t in void or sc: continue
    if not c: stack.append(t)
    else:
        if not stack or stack[-1]!=t: bad('tag mismatch', t, stack[-3:]); break
        stack.pop()
if stack: bad('unclosed', stack)
# strings: both languages, and every key used exists
def keys(block):
    block=re.sub(r'"(?:[^"\\]|\\.)*"','""',block)
    return set(re.findall(r'(?:^|[,{\s])([a-z][a-z0-9_]*):\s*""',block))
en=set(); es=set()
m=re.search(r'const STRINGS = \{\s*en: \{(.*?)\n    \},\s*es: \{(.*?)\n    \},\s*\};',js,re.S); en|=keys(m.group(1)); es|=keys(m.group(2))
m=re.search(r'Object\.assign\(STRINGS\.en, \{(.*?)\n  \}\);',js,re.S); en|=keys(m.group(1))
m=re.search(r'Object\.assign\(STRINGS\.es, \{(.*?)\n  \}\);',js,re.S); es|=keys(m.group(1))
if en^es: bad('only in one language', sorted(en^es))
# the {gaps} in a string are the same in both languages
def gaps(blocks): return {k:sorted(set(re.findall(r'\{(\w+)\}',v))) for b in blocks for k,v in re.findall(r'(?:^|[,{\s])([a-z][a-z0-9_]*):\s*"((?:[^"\\]|\\.)*)"',b)}
S0=re.search(r'const STRINGS = \{\s*en: \{(.*?)\n    \},\s*es: \{(.*?)\n    \},\s*\};',js,re.S)
ge=gaps([S0.group(1),re.search(r'Object\.assign\(STRINGS\.en, \{(.*?)\n  \}\);',js,re.S).group(1)]); gs=gaps([S0.group(2),re.search(r'Object\.assign\(STRINGS\.es, \{(.*?)\n  \}\);',js,re.S).group(1)])
for k in ge:
    if k in gs and ge[k]!=gs[k]: bad('gaps differ', k, ge[k], gs[k])
used=set(re.findall(r'\bt\("([a-z0-9_]+)"\)',js))|set(re.findall(r'\bmsg\("([a-z0-9_]+)"',js))|set(re.findall(r'data-i18n(?:-placeholder|-label)?="([a-z0-9_]+)"',s))
for k in sorted(k for k in used-en if not k.endswith('_')): bad('string missing', k)
lit=set(re.findall(r'"([a-z][a-z0-9_]*)"',js))
print('possibly unused strings:', sorted(k for k in en if k not in used and k not in lit and not re.match(r'(guide|pack|verb|fam|why|credit|par|person|sch)_',k)))
print('unused among prefixed:', sorted(k for k in en if k not in used and k not in lit and re.match(r'(guide|pack|verb|fam|why|credit|par|person|sch)_',k)))
# t shadowed where t() is called
for m in re.finditer(r'\((?:t|[^()]*,\s*t|t\s*,[^()]*)\)\s*=>\s*(.{0,400})',js):
    if re.search(r'(?<![\w.])t\("',m.group(1).split('\n')[0]): bad('t() inside an arrow whose parameter is t', js[m.start():m.start()+90])
# the offline copy: same version, every file there, and everything the page loads is in it
here=os.path.dirname(os.path.abspath(P)); sw=open(here+'/sw.js',encoding='utf-8').read()
av=re.search(r'const APP_VERSION = "([\d.]+)"',js).group(1); sv=re.search(r'const VERSION = "([\d.]+)"',sw).group(1)
if av!=sv: bad('sw.js VERSION is',sv,'but the app is',av)
kept=re.findall(r'"([^"]+)"',re.search(r'const FILES = \[(.*?)\];',sw,re.S).group(1))
for f in kept:
    if not os.path.isfile(here+'/'+f): bad('sw.js keeps a file that is not there', f)
for f in sorted(set(re.findall(r'(?:src="|url\()((?:vendor|art)/[^")]+)',s))):
    if f not in kept: bad('the page loads a file sw.js does not keep', f)
import json; json.load(open(here+'/manifest.webmanifest',encoding='utf-8'))
node=subprocess.run(['node','--check',here+'/sw.js'],capture_output=True,text=True)
if node.returncode: bad('sw.js syntax', node.stderr[:300])
print('OK' if ok else 'NOT OK', len(names),'top-level names', len(en),'strings')
sys.exit(0 if ok else 1)
