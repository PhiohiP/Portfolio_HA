# Take-offs and landings seen in open ADS-B data at chosen airports, plus thinned tracks near Brussels and Bali. No aircraft address is kept; the callsign is used only for matching weeks.
import sys,tarfile,io,gzip,orjson,json,pickle,os
import importlib.util as iu; sp=iu.spec_from_file_location('lj','../../langit-jakarta/analysis/extract.py'); lj=iu.module_from_spec(sp); sp.loader.exec_module(lj)
Join=lj.Join
import numpy as np
AP={'BRU':(50.9014,4.4844,180),'BER':(52.3667,13.5033,160),'LHR':(51.4700,-.4543,80),'DUB':(53.4213,-6.2701,240),'AMS':(52.3086,4.7639,-10),'FRA':(50.0333,8.5706,360),'DPS':(-8.7482,115.1672,14)}
TR={'BRU':60,'DPS':80}
def run(day,inst='prod-0'):
    f=f'd/{day}.pkl'
    if os.path.exists(f): return
    y=day.replace('-','.'); T=f"v{y}-planes-readsb-{inst}"; U=f'https://github.com/adsblol/globe_history_{day[:4]}/releases/download/{T}/{T}.tar.'
    dep={k:[] for k in AP}; arr={k:[] for k in AP}; trk={k:[] for k in TR}; n=0
    tar=tarfile.open(fileobj=io.BufferedReader(Join([U+x for x in('aa','ab','ac')]),1<<22),mode='r|')
    for m in tar:
        if not m.isfile() or 'trace_full' not in m.name: continue
        raw=tar.extractfile(m).read(); raw=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
        if not raw: continue
        n+=1; j=orjson.loads(raw); P=j['trace']
        if not P: continue
        t0=j['timestamp']%86400; L=np.array([(p[1] or 0,p[2] or 0) for p in P]); cs=None
        for k,(la,lo,el) in AP.items():
            d=np.hypot((L[:,0]-la)*110.9,(L[:,1]-lo)*111.3*np.cos(np.radians(la))); R=max(25,TR.get(k,0)); I=np.nonzero(d<R)[0]
            if len(I)<3: continue
            if cs is None:
                cs=[]; c=''
                for p in P:
                    if p[8] and p[8].get('flight'): c=p[8]['flight'].strip()
                    cs.append(c)
            low=hi=None; dl=al=-1e9; pts=[]; hc=''
            for i in I:
                p=P[i]; a=-1 if p[3]=='ground' else p[3]
                if a is None: continue
                t=p[0]; q=d[i]
                if q<7 and (a==-1 or a<el*3.281*0+el+900):
                    if hi is not None and t-hi<900 and t-al>1800 and (low is None or t-low>420): al=t; arr[k].append((round(t0+t),cs[i],j.get('t','')))
                    low=t; lc=cs[i]
                elif 3<q<25 and a>el+2200:
                    if low is not None and t-low<420 and t-dl>1800 and (hi is None or hi<low): dl=t; dep[k].append((round(t0+low),cs[i] or lc,j.get('t','')))
                    hi=t
                if k in TR and (not pts or t-pts[-1][0]>=(4 if q<8 else 12)): pts.append((t,P[i][1],P[i][2],a,p[4]))
            if k in TR and len(pts)>5: trk[k].append((j.get('t',''),t0,pts))
    pickle.dump((dep,arr,trk),open(f,'wb')); print(day,n,{k:(len(dep[k]),len(arr[k])) for k in AP},{k:len(v) for k,v in trk.items()},flush=True)
for d in sys.argv[1:]:
    try: run(d)
    except Exception as e: print(d,'GAGAL',repr(e),flush=True)
