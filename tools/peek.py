import sys, pickle, re
S=sys.argv[1]; sys.path.insert(0,S+'/work')
import importlib.util
spec=importlib.util.spec_from_file_location('bw',f'{S}/work/build_who.py'); bw=importlib.util.module_from_spec(spec); spec.loader.exec_module(bw)
b=pickle.load(open(S+'/work/who.pkl','rb')); name=lambda x: bw.lab(x[1]) if x[0] in 'eg' else x[1]
T={'nt':bw.Greek(),'ot':bw.Hebrew()}; 
for q in sys.argv[2:]:
    bk,c,vv=q.split('.'); a,z=(vv.split('-')+[vv])[:2]; t='nt' if bw.NUM[bk]>39 else 'ot'
    print('==',q)
    for w,k,f,refs in b[t][1]:
        r=T[t].by[w]
        if r['b']==bk and r['c']==int(c) and int(a)<=r['v']<=int(z): print(f"  {r['v']:>3} {w} {k}{f:<4} {bw.clean(r.get('gloss'))[:26]:<26} -> {' + '.join(name(x) for x in refs)[:70]}")
