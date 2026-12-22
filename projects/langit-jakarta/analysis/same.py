# Which records in two neighbouring archive days are the same aircraft. Addresses are only compared in memory; the output holds running numbers.
import sys,tarfile,io,gzip,orjson,pickle
from math import hypot
from extract import Join,xy
def ids(day):
    y=day.replace('-','.'); T=f"v{y}-planes-readsb-prod-0"; U=f'https://github.com/adsblol/globe_history_2026/releases/download/{T}/{T}.tar.'; out=[]
    tar=tarfile.open(fileobj=io.BufferedReader(Join([U+x for x in('aa','ab','ac')]),1<<22),mode='r|')
    for m in tar:
        if not m.isfile() or 'trace_full' not in m.name: continue
        raw=tar.extractfile(m).read(); raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
        if not raw: continue
        j=orjson.loads(raw); n=0
        for p in j['trace']:
            if -7.9<p[1]<-4.3 and 104.9<p[2]<108.4 and hypot(*xy(p[1],p[2]))<=185: n+=1
        if n>5: out.append((m.name.rsplit('_',1)[1],j.get('t',''),n))
    return out
a,b=sys.argv[1:]; A,B=ids(a),ids(b)
for d,L in((a,A),(b,B)):
    K=pickle.load(open(f'tracks/{d}.pkl','rb')); assert len(K)==len(L) and all(k[0]==l[1] and len(k[1])==l[2] for k,l in zip(K,L)),d
num={}; N=lambda L:[num.setdefault(h,len(num)) for h,_,_ in L]; r={a:N(A),b:N(B)}
pickle.dump(r,open(f'same_{b}.pkl','wb')); print(a,b,len(A),len(B),'same aircraft',len(set(r[a])&set(r[b])),flush=True)
